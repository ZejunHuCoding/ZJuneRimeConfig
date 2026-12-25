# ZJuneRimeConfig

Windows 小狼毫的个人配置。默认使用雾凇拼音，也可切换到朙月拼音的「全拼」方案。候选窗采用 `zjMoonlight` 月光主题，横排，每页 9 个候选。雾凇启用用户词典和造句，自定义短语优先，不自动插入英文或中英文之间的空格。

## 已验证的版本

2026-12-25 使用 [小狼毫 0.18.0](https://github.com/rime/weasel/releases/tag/0.18.0)（librime 1.18.0）和 [雾凇拼音 1b6b7d8](https://github.com/iDvel/rime-ice/tree/1b6b7d8f02889df9a7fb17e6597bcb4b3835c8f9)（2026-12-23）部署并测试。

## 在另一台电脑上恢复

1. 安装小狼毫，从托盘菜单打开用户文件夹并备份。保留原有的用户词典、同步目录和本机信息。
2. 下载[对应版本的雾凇拼音](https://github.com/iDvel/rime-ice/archive/1b6b7d8f02889df9a7fb17e6597bcb4b3835c8f9.zip)，解压后将其中的 `cn_dicts`、`en_dicts`、`lua`、`opencc` 四个目录和根目录下的方案、词典、配置 YAML 文件复制到用户文件夹。跳过 `recipe.yaml`。确认 `lua/lunar.db` 已复制。
3. 把本仓库根目录下的所有 YAML 文件复制到用户文件夹，保留 `opencc/emoji.json` 的相对路径。将根目录的 `cn_en_spacer.lua` 放到用户文件夹的 `lua` 目录。该脚本默认停用。
4. 按需合并 `custom_phrase.txt`，短语与编码之间使用制表符。这个文件含有个人邮箱，使用前请替换成自己的内容。
5. 在小狼毫托盘菜单中选择「重新部署」。用 `nihao`、`hello`、`pingguo`、`rq`、`nl` 和 `uUriyue` 测试中文、英文、表情、日期、农历和部件拆字。

## 配置说明

- `default.custom.yaml` 顶部记录了方案选单在 2026 年 6 月生成时使用的版本。当前部署环境见上方「已验证的版本」。
- 英文方案的 `melt_eng.schema.yaml`、`melt_eng_common.yaml`、`melt_eng_algebra.yaml` 需配套使用。部件拆字方案的 `radical_pinyin.schema.yaml` 和 `radical_pinyin_algebra.yaml` 也需配套使用。将拼写规则单独存放可以避免同一方案内的循环引用警告。
- `opencc/emoji.json` 显式设置分组词典的匹配策略为 `short_circuit`，先查 `emoji.txt`，再查 `others.txt`。
- 更新雾凇时，先检查新版拼写规则和过滤器的变化。仅更新词库时，保留本仓库的 `opencc/emoji.json` 和个人短语。

以上两个方案及其拆分出的规则文件、Emoji 配置改自 [iDvel/rime-ice](https://github.com/iDvel/rime-ice/tree/1b6b7d8f02889df9a7fb17e6597bcb4b3835c8f9)，修改日期为 2026-12-25。这些文件遵循上游的 [GPL-3.0-only 许可](LICENSE.rime-ice)。
