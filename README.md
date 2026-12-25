# 对标视频复刻 · 宝藏团七七

看到一条好视频，你最想借的是讲故事的角度、镜头切换的节奏，还是从开头到结尾的整套做法？这个 Skill 帮你用自己的经历和素材做出一版，保留已经定下来的部分。

| 你手上有什么 | 选择 | 会先拿到什么 |
|---|---|---|
| 想讲的经历和参考片 | 内容复刻 | 开头、转折、证据和结尾，缺的画面会标出来 |
| 定稿、口播或粗剪 | 剪辑复刻 | 保留原稿的逐段剪辑单，标出在哪句话切镜、换字、让原声出来 |
| 原始素材和完整参考 | 完整复刻 | 内容方案、关键分镜和样段计划，按确认范围再制作 |

## 安装

已安装 Node.js、npx 和 Git 时，在项目目录按使用的工具选一条运行。安装后新开会话，输入「用对标视频复刻帮我看这条片」。也可以把本仓库链接发给助手，请它将 `adapt-reference-video` 安装到当前项目。

```sh
# Codex
npx skills add baozangtuan77/baozangtuan77-adapt-reference-video -a codex

# Claude Code
npx skills add baozangtuan77/baozangtuan77-adapt-reference-video -a claude-code

# OpenClaw
npx skills add baozangtuan77/baozangtuan77-adapt-reference-video -a openclaw
```

手动安装可下载 [ZIP](https://github.com/baozangtuan77/baozangtuan77-adapt-reference-video/archive/refs/heads/main.zip)，解压后把含 `SKILL.md` 的整层目录改名为 `adapt-reference-video`，放进项目的 `.agents/skills/`（Codex）、`.claude/skills/`（Claude Code）或工作区的 `skills/`（OpenClaw）。已有同名目录时先保留本地改动。

## 第一次使用

把能合法使用的参考片和自己的素材放在助手可读取的位置。可以先只发一句话。

> 这是我喜欢的参考片，这是我的素材。稿子别动，怎么剪比较好？

助手会挑出两条片里能对上的一段，讲清几种剪法的区别，再结合素材给出建议。比如同一个揉面镜头，轻度只借切到手部特写的时机，中度还跟着参考片安排何时回到人脸，深度会细到手停下、字幕出现、现场声收住的先后。你可以直接说「按你建议的来，但开头几秒连声音也跟紧一点」。样段会先验证观众有没有看清关键动作。

已经知道想怎么做，也可以直接说。

> 第一条是参考片，第二条是我的口播，旁边是补拍素材。我的稿子定了，只借它从人脸切到操作特写的剪法。先说哪三处最值得改，不要动工程。

> 这场课拍了老师示范、学员操作和课后采访。用完整复刻，先告诉我结尾能不能成立，再给我看一个有声样段。

只有截图时只能判断可见画面。识别声音、制作样段和导出成片取决于助手可用的媒体能力与剪辑工具。工具不足时会说明缺口并提供剪辑单。请确认助手和转写服务的数据使用范围，避免上传未授权素材。

查看[完整流程](SKILL.md)和[同一组素材的三种剪法与工作单](references/examples.md)。

## 本地取帧

可选。需 Python 3.9+ 和带 ffprobe 的 FFmpeg。在 Skill 目录运行，把文件名和起止秒数换成自己的。

```sh
python3 scripts/sample_frames.py "参考片.mp4" 6 10 --out "取帧"
```

脚本仅读取本地视频，在新子目录中输出区间 10%、50%、90% 附近的 PNG。文件名为请求的秒数，短区间可能得到重复画面。请在原片逐帧确认切点，连同声音判断节奏。也可直接用播放器检查，无需脚本。

## 关于作者

宝藏团七七为母婴、家居创作者提供付费社群和线下实战课，涵盖内容商业化与个人 AI 工作流搭建。详情见[宝藏团官网](https://baozangtuan.cn/)。本 Skill 可独立免费使用。

[MIT 许可](LICENSE)适用于本仓库内容。请另行确认素材授权。
