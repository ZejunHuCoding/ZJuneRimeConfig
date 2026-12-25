# ZJuneRimeConfig

Windows 小狼毫和 macOS 鼠须管共用一份雾凇拼音配置。默认方案为雾凇拼音，备用方案为朙月全拼。两端都横排显示 9 个候选，关闭自动加空格，使用月光主题。

[雾凇拼音 1b6b7d8](https://github.com/iDvel/rime-ice/tree/1b6b7d8f02889df9a7fb17e6597bcb4b3835c8f9) 固定于 2026-12-23。Windows 用[小狼毫 0.18.0](https://github.com/rime/weasel/releases/tag/0.18.0) 和 librime 1.18.0 验证。Mac 主题按[鼠须管 1.1.2](https://github.com/rime/squirrel/releases/tag/1.1.2) 的配置格式编写，在 Windows 的 librime 上通过编译检查，尚未在 Mac 真机验证。

## 同步范围

| 范围 | 文件和行为 |
| --- | --- |
| 两端共用 | `default.custom.yaml` 控制方案和候选数。雾凇、朙月全拼各自的补丁都引用 `zj_custom_phrase.txt`。 |
| 两端共用 | 同一版中英文词典、Emoji、农历、英文拼写和拆字规则。`lua/zj_cn_en_spacer.lua` 默认停用。 |
| Windows | `weasel.custom.yaml` 保留原来的 zjMoonlight 主题、字体和布局。 |
| macOS | `squirrel.custom.yaml` 使用相同的配色和横排布局。字体按 macOS 调整，颜色转换为鼠须管的 ABGR 格式。 |
| 设备各自维护 | 学习词库、词频、`*.userdb*`、`sync/`、`installation.yaml`、`user.yaml` 和 `build/`。两端候选排序可能略有差异。 |

固定短语随配置更新。此仓库公开，`zj_custom_phrase.txt` 含已有的邮箱快捷输入。请勿把新的隐私内容、密码或学习词库提交到这里。脚本只从仓库向本机应用配置，不上传任何本机文件。

## 第一次使用

准备好 Git 和 Python 3.9 或更高版本，无需安装第三方 Python 包。将仓库和输入法用户目录分开存放。如果已有仓库，直接进入该目录并执行 `git pull --ff-only`。

### macOS

输入法默认用户目录为 `~/Library/Rime`。在终端执行以下命令查看差异。

```sh
git clone https://github.com/ZejunHuCoding/ZJuneRimeConfig.git ~/Documents/ZJuneRimeConfig
cd ~/Documents/ZJuneRimeConfig
python3 sync_rime.py
```

确认拟替换的文件后执行 `python3 sync_rime.py --apply`。写入成功后，在鼠须管菜单中选择「重新部署」，也可执行以下命令。

```sh
"/Library/Input Methods/Squirrel.app/Contents/MacOS/Squirrel" --reload
```

### Windows

脚本优先从小狼毫注册表读取自定义用户目录，未设置时使用 `%APPDATA%\Rime`。在独立的仓库目录用 PowerShell 运行。

```powershell
git pull --ff-only
python sync_rime.py
```

核对后执行 `python sync_rime.py --apply`。写入成功后从小狼毫托盘菜单选择「重新部署」。

## 遇到差异时

- **只看差异**。不加 `--apply` 时不会下载或改动任何文件。首次安装可能列出较多雾凇文件。写入前，脚本会在用户目录旁的 `RimeBackups` 下备份将被替换的文件，记录新增项及上次应用的文件校验值。
- **保留本机外观**。在预览和写入两步都加 `--keep-ui`，可保留已有的前端配置和主题。
- **本机另有修改**。如果脚本提示冲突，会在写入前停止。先对比同名文件，把想保留的设置合并到仓库副本。确认采用仓库副本后才使用 `--apply --replace-local`。若旧的 `custom_phrase.txt` 含本机独有的短语，请先合并到本机的 `zj_custom_phrase.txt` 副本，并留意公开范围。切换后，两个方案都读新文件。
- **离线安装**。提前下载[指定提交的源码 ZIP](https://github.com/iDvel/rime-ice/archive/1b6b7d8f02889df9a7fb17e6597bcb4b3835c8f9.zip)，加 `--ice-zip <文件路径>`。需要不同的用户目录时可加 `--target <目录路径>`。
- **恢复**。按备份目录的 `changes.txt` 找到替换项，将原文件按相对路径复制回用户目录。只移走清单中标记为新增且确认不再需要的文件，然后重新部署。

## 日常维护

1. 修改配置前先拉取仓库。在仓库内编辑对应的共享文件或平台主题，预览、应用，再重新部署。仅将想公开的文件提交到 GitHub。
2. 另一台电脑需要同步时，运行 `git pull --ff-only`，再执行预览、应用和重新部署。没有配置变动就无需操作。
3. 如果两边都要更新雾凇，先核对新版与本仓库兼容文件的差异，再一起更新 `rime-ice.lock.json` 中的提交和文件 SHA-256。常规同步按清单取文件，不自动跟随上游最新提交。
4. 验证两种方案的固定短语，再用雾凇测试 `nihao`、`hello`、`pingguo`、`rq`、`nl` 和 `uUriyue`。需要同步学习词库时，另行使用 [Rime 的用户资料同步](https://github.com/rime/home/wiki/UserGuide#同步用戶資料)。

## 文件来源和兼容处理

- `zj_custom_phrase.txt` 基于雾凇的短语模板。`lua/zj_cn_en_spacer.lua` 为个人脚本。两个原文件名留给上游。Rime 按固定文件名加载 `*.custom.yaml`，保留这些文件名。
- `opencc/emoji.json` 来自[雾凇原版](https://github.com/iDvel/rime-ice/blob/1b6b7d8f02889df9a7fb17e6597bcb4b3835c8f9/opencc/emoji.json)。本仓库显式指定 `match_policy: short_circuit`。同步脚本优先使用仓库的兼容版本。
- 英文方案的 `melt_eng.schema.yaml`、`melt_eng_common.yaml`、`melt_eng_algebra.yaml` 需配套使用。拆字方案的 `radical_pinyin.schema.yaml` 和 `radical_pinyin_algebra.yaml` 也需配套使用。分开存放拼写规则可以避免循环引用警告。
- 上述雾凇派生文件于 2026-12-25 调整，遵循上游的 [GPL-3.0-only 许可](LICENSE.rime-ice)。
