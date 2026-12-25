#!/usr/bin/env python3
"""Preview or apply a pinned Rime Ice configuration. No credentials, uploads or deletions."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from datetime import datetime

ROOT = Path(__file__).resolve().parent
SHARED = (
    "default.custom.yaml", "rime_ice.custom.yaml", "luna_quanpin.custom.yaml",
    "zj_custom_phrase.txt", "lua/zj_cn_en_spacer.lua", "opencc/emoji.json",
    "melt_eng.schema.yaml", "melt_eng_algebra.yaml", "melt_eng_common.yaml",
    "radical_pinyin.schema.yaml", "radical_pinyin_algebra.yaml",
)
# Only restore the upstream originals over exact copies of the previous public files.
LEGACY = {
    "custom_phrase.txt": "113603a99866791d0128b4a34d5ffd2c915f4da92d20e0c62df6f44454c99b2d",
    "lua/cn_en_spacer.lua": "481e4901f9718d5fc5bda360423c5677e7086816653ea1ded1214b249ce9d7e4",
}


def default_dir():
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Rime"
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Rime\Weasel") as key:
                value = winreg.QueryValueEx(key, "RimeUserDir")[0]
                if value:
                    return Path(os.path.expandvars(value))
        except FileNotFoundError:
            pass
        return Path(os.environ["APPDATA"]) / "Rime"
    raise SystemExit("请用 --target 指定 Rime 用户目录。")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return path.read_bytes() if path.exists() else None


def fetch(commit, wanted, local_zip):
    if not wanted:
        return {}
    if not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError("无效的雾凇版本")
    url = "https://codeload.github.com/iDvel/rime-ice/zip/" + commit
    print("读取并校验雾凇拼音", commit[:8])
    archive = local_zip
    if not archive:
        with urllib.request.urlopen(url, timeout=120) as response:
            archive = io.BytesIO(response.read())
    result = {}
    with zipfile.ZipFile(archive) as z:
        for name, expected in wanted.items():
            data = z.read("rime-ice-" + commit + "/" + name)
            if digest(data) != expected:
                raise ValueError("文件校验失败 " + name)
            result[name] = data
    return result


def install(target, plan, previous, state_path, tracked):
    root = target.parent / "RimeBackups"
    root.mkdir(mode=0o700, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-%H%M%S-"), dir=root))
    print("备份目录", folder)
    for name in plan:
        if previous[name] is not None:
            dest = folder / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target / name, dest)
            if read(dest) != previous[name]:
                raise RuntimeError("备份时文件发生变化，已停止 " + name)
    (folder / "changes.txt").write_text(
        "".join(("新增 " if previous[n] is None else "替换 ") + n + "\n" for n in plan),
        encoding="utf-8")
    for name in plan:
        if read(target / name) != previous[name]:
            raise RuntimeError("本地文件已变化，请重新检查 " + name)
    # Keep each file on the same filesystem for atomic replacement. Activate patches last.
    for name in sorted(plan, key=lambda n: n.endswith(".custom.yaml")):
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
            temp.write(plan[name])
        os.replace(temp.name, path)
        if read(path) != plan[name]:
            raise RuntimeError("写入校验失败 " + name)
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as temp:
        temp.write(json.dumps(tracked, indent=2, sort_keys=True).encode())
    os.replace(temp.name, state_path)
    print("已更新", len(plan), "个文件。请在输入法菜单中选择「重新部署」。")


def main():
    parser = argparse.ArgumentParser(description="检查 Rime 配置差异，默认只读。")
    parser.add_argument("--target", type=Path, help="自定义 Rime 用户目录")
    parser.add_argument("--apply", action="store_true", help="备份后写入有差异的配置")
    parser.add_argument("--keep-ui", action="store_true", help="保留本机的前端和主题设置")
    parser.add_argument("--ice-zip", type=Path, help="使用指定提交的 GitHub 源码 ZIP 离线安装")
    parser.add_argument("--replace-local", action="store_true", help="已核对差异，允许用仓库版替换本机改动")
    args = parser.parse_args()
    target = (args.target or default_dir()).expanduser().resolve()
    if target == ROOT or ROOT in target.parents or target in ROOT.parents or target == Path.home():
        raise SystemExit("请将本仓库与 Rime 用户文件夹分开放置。")
    frontend = {"darwin": "squirrel", "win32": "weasel"}.get(sys.platform)
    lock = json.loads((ROOT / "rime-ice.lock.json").read_text(encoding="utf-8"))
    upstream = dict(lock["files"])
    personal = list(SHARED)
    for ui in ("weasel", "squirrel"):
        if args.keep_ui or ui != frontend:
            upstream.pop(ui + ".yaml", None)
        else:
            personal.append(ui + ".custom.yaml")
    print("用户目录", target, "| 雾凇", lock["commit"][:8], "| 前端", frontend)
    state_path = target.parent / "RimeBackups" / (target.name + "-zj-last.json")
    last = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {}
    tracked = last.copy()
    conflicts = set()
    kept = set()
    previous, plan, wanted = {}, {}, {}
    for name in sorted(set(upstream) | set(personal)):
        if not re.fullmatch(r"[\w.-]+(?:/[\w.-]+)*", name) or ".." in name:
            raise ValueError("清单路径无效 " + name)
        path = target / name
        if path.resolve() != path or path.is_symlink():
            raise ValueError("检测到链接，请先检查 " + name)
        data = read(path)
        if name in personal:
            new = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
            tracked[name] = digest(new)
            if data is not None and data.replace(b"\r\n", b"\n") == new:
                continue
            if data is not None and digest(data.replace(b"\r\n", b"\n")) != last.get(name):
                conflicts.add(name)
            plan[name] = new
        else:
            if data is not None:
                if digest(data) == upstream[name]:
                    tracked[name] = upstream[name]
                    continue
                if name in LEGACY and digest(data.replace(b"\r\n", b"\n")) != LEGACY[name]:
                    print("保留旧文件，请核对个人内容是否已合并到对应的 zj_ 文件", name)
                    kept.add(name)
                    if name == "custom_phrase.txt" and not (target / "zj_custom_phrase.txt").exists():
                        conflicts.add(name)
                    continue
                if name == "LICENSE" or (name.startswith("lua/cold_word_drop/") and name.endswith("_words.lua")):
                    print("保留本地文件", name)
                    kept.add(name)
                    continue
                if name in last and digest(data) != last[name] and name not in LEGACY:
                    conflicts.add(name)
            tracked[name] = upstream[name]
            wanted[name] = upstream[name]
        previous[name] = data
        print("新增" if data is None else "替换", name)
    if conflicts:
        print("需核对本机已有内容或改动：", ", ".join(sorted(conflicts)))
        if args.apply and not args.replace_local:
            raise SystemExit("尚未写入。先合并需要保留的内容，确认采用仓库版本后加 --replace-local。")
    if not previous:
        print("除上述保留项外，未发现差异。" if kept else "受管理的文件已一致。")
    elif not args.apply:
        print("预览完成。确认以上", len(previous), "项后，加 --apply 备份并写入。")
    else:
        plan.update(fetch(lock["commit"], wanted, args.ice_zip))
        install(target, plan, previous, state_path, tracked)


if __name__ == "__main__":
    main()
