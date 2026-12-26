# 对标视频复刻 · 宝藏团七七

把一条参考片和自己的素材交给 AI，借它的叙事、剪法，或者两者一起借。AI 看完两边的素材后，在一次对话里给出具体建议。九个维度的剪辑风格卡留在工作记录里，需要时可以让 AI 完整展示。

想把参考片的思路写成自己的脚本？到[宝藏团官网](https://baozangtuan.cn/?utm_source=github&utm_medium=opensource&utm_campaign=adapt-reference-video&utm_content=readme)试用柒灵 AI，或了解母婴、家居博主的线下实战课。

**第一次用，先跑通 4 秒测试片。** 这个仓库附带取帧、剪辑单检查和基础剪辑工具，能按剪辑单生成 MP4 和外挂 SRT。多轨包装、逐字花字和可编辑工程需要配合剪辑软件。

[安装与使用指南（Mac / Windows）](references/安装与使用.md) · [下载 ZIP](https://github.com/baozangtuan77/baozangtuan77-adapt-reference-video/archive/refs/heads/main.zip) · [完整 Skill](SKILL.md) · [剪辑单格式](references/剪辑风格卡与剪辑单.md)

## 装到当前项目

用能读本机文件、运行命令的助手。已装 Node.js 和 Git 时，在项目根目录选一条。没有这些工具，按指南解压 ZIP 即可。

```sh
# Codex
npx skills add baozangtuan77/baozangtuan77-adapt-reference-video -a codex

# Claude Code
npx skills add baozangtuan77/baozangtuan77-adapt-reference-video -a claude-code

# OpenClaw
npx skills add baozangtuan77/baozangtuan77-adapt-reference-video -a openclaw
```

## 装好后，直接把这段发给助手

> 用对标视频复刻检查本机的 Python、FFmpeg 和 ffprobe，先跑自带的 4 秒测试片，告诉我文件在哪。先别读我的素材，不要改系统配置。缺工具时给我对应的安装方法。

测试通过后，按需要选一句。

| 你要做的事 | 可以直接发给助手 |
|---|---|
| 内容复刻 | 参考这条片子的开头和故事推进，换成我的经历。先找能证明结尾的素材，缺镜头给补拍建议。 |
| 剪辑复刻 | 第一条是参考，第二条是我定稿的口播。稿子、顺序、原声都保留。用我的补拍镜头，先做一段能听到原声的样片。 |
| 完整复刻 | 参考片和我的素材分开放了。根据我们拍到的内容，推荐最适合的结构和剪法。我们一次定方向，先看样段，确认后再做整片。 |

[同一批素材怎样剪出三种版本](references/examples.md)

成品涉及客户、学生或私人内容时，先确认助手和转写工具能接触哪些文件。仓库内的 Python 工具在本机处理，助手本身的传输行为取决于你使用的产品和设置。

**整片定稿后，助手会主动提醒你清理旧样段、试剪切片、返修预览和缓存。** 定稿本身不授权删除。先核对终片、工程和原件，详见[定稿后清理空间](references/安装与使用.md#整片定稿后清理空间)。

## 关于作者

本 Skill 可独立免费使用。

[MIT 许可](LICENSE)涵盖本仓库内容。请另行确认素材和外部工具的授权。
