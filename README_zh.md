# mm-sensor

> 模型现在都很强了，但是不是每个模型都能看图—看片和听声音就更别提了—对，小鲸鱼，说的就是你。

## 这是什么

mm-sensor 是一个 agent skill：把**图片、视频、音频**交给外部多模态模型，换回结构化的文字描述，然后……就没有然后了。剩下的活由调用的 AI 接着干。

它解决一个很实在的问题：**没视觉能力的大模型，啥也看不到**—是的，glm，deepseek，说的就是你俩。


## 核心能力：看图、看片、听声

### 图片

截图、照片、图表、设计稿、图标、SVG……通吃。自动识别布局、元素层级、文本内容、配色，`high` 精度下连圆角、字号、边距都给你报出来。支持 PNG、JPG、JPEG、GIF、WebP、BMP、SVG。

### 视频

MP4、MOV、AVI、WMV、M4V、WebM、MKV、TS、FLV 都行。按时间线分段描述：场景、人物、动作、字幕、画面细节，一样不落。文件超出大小限制？ffmpeg 自动压缩，你唯一要做的事是假装没看见。

### 音频

MP3、WAV、FLAC、M4A、OGG、AAC、OPUS……转录、总结、按说话人分段。语音转写质量是实打实测出来的——电影对白几乎一字不差。

## 精度三档

| 档位 | 干法 | 适合 |
|------|------|------|
| `low` | 扫一眼：主要元素、整体布局、关键文本 | 就想知道个大概 |
| `medium`（默认） | 认真看：元素层级、位置关系、样式概要、时间线分段 | 理解素材结构 |
| `high` | 拿放大镜：完整细节、精确样式、全部文本 | 精确还原设计稿 |

## 用法速查

```bash
# 看一张图（最常见的用法）
python3 ~/.config/opencode/skills/mm-sensor/vision.py /path/to/screenshot.png

# 看视频（自动抽帧，超限自动压缩）
python3 ~/.config/opencode/skills/mm-sensor/vision.py /path/to/demo.mp4

# 听音频（转录 + 总结）
python3 ~/.config/opencode/skills/mm-sensor/vision.py /path/to/meeting.mp3

# 高清模式看设计稿
python3 ~/.config/opencode/skills/mm-sensor/vision.py --detail high /path/to/mockup.png

# 想要 JSON 而不是 HTML
python3 ~/.config/opencode/skills/mm-sensor/vision.py --format json /path/to/image.png

# 多个素材一次搞定（可混搭）
python3 ~/.config/opencode/skills/mm-sensor/vision.py /img1.png /video.mp4 /audio.mp3

# 能力探针：看看当前模型到底支持什么（不消耗 token）
python3 ~/.config/opencode/skills/mm-sensor/vision.py --probe
```

调用时把 `~/.config/opencode/skills/mm-sensor/` 换成 skill 实际所在目录的绝对路径。

## 防赖皮机制（本 skill 的精华部分）

### 拒答检测与自动重试

模型偶尔会犯轴，所以内置了两层检测。词表层：用正则认领经典话术——"无法查看""无法听到"这种媒体感知动词是强信号，"我是纯文本模型"这种能力自陈也跑不掉；同时加了限定，防止误伤"页面显示图片加载失败"之类的正常描述。结构层：凡是指令性措辞（"请提供……"）却拿不出半点内容证据的，一律按摆烂处理。逮到就换一副更严厉的嘴脸重试一次，再不行，就在输出里挂上可见的质量警告牌：**这段内容不可信**，你自己掂量。

当然，如果有人觉得正则不可靠，完全可以自行换成 agentic 的监测。这会显著提高 token 消耗，但能更好地应对模型的"我不想干"。当然也会消耗更长的时间进行判断。
### 长图切片

超过 4000px 高的截图，普通工具一般来说搞不定，描述出来会糊成一片。这里会自动切成一条条 2048px 高的条带（每条带 128px 重叠，防止元素被拦腰斩断），一次调用整体描述。上限 9 片，再多就报错让你自己动手。

### 超限自动压缩

视频、音频超过 50MB？ffmpeg 自动压缩——视频重新编码降码率，音频转 mp3。全程无感，等你反应过来，结果已经出来了。

### 能力降级与懒降级

模型不支持视频？自动均匀抽 9 帧，变成"连环画"再描述，并老实标注：**这是降级结果，音轨、对话和运动信息都丢了。** 模型不支持音频？跳过并明确提示，不硬来也不装死。还有一手"懒降级"：哪怕配置上写着支持，API 一旦报"模态不支持"类错误，也会自动换抽帧方式重试一次——但限流、鉴权这类真实错误不会触发，防止把真问题盖住。

### 输出可溯源

每次输出都带 `model` 字段：这句话是哪个模型说的，你自己掂量可信度。VLM 输出天生带生成性，同一素材两次调用可能有出入——`high` 精度尽力还原但不保证像素级准确，重要场合请结合原始素材核对。

## 写给写前端的人

如果日常是开发 web 前端应用，一般来说**图片描述基本就够用了。** 验证页面渲染对不对、核对设计稿、看截图里的报错——一张图全解决，没必要为了视频和音频多烧 token。

而且图片这条链路是**打磨得最多**的：至少我自己用的时候，主要也就用图片能力，个人认为效果不错，帮我实际完成了 3-4 个真实项目。

## 配置

编辑 `config.toml`。默认配置是小米 MiMo Token Plan（`mimo-v2.5`，原生全模态模型，图片/视频/音频联合理解）。

```toml
[vision]
provider = "openai"
base_url = "https://token-plan-cn.xiaomimimo.com/v1"
api_key = "tp-xxx"          # 支持 ${ENV_VAR} 环境变量引用
model_name = "mimo-v2.5"
max_tokens = 16384
temperature = 0.1
timeout = 300
max_media_mb = 50           # Base64 大小上限（MB），超出自动压缩
fps = 2.0                   # 视频抽帧率 [0.1, 10]
```

只有图片能力的模型（llava、qwen-vl 等）也能用：

```toml
[vision]
provider = "openai"
base_url = "http://localhost:11434/v1"
api_key = "ollama"
model_name = "llava"
media_capabilities = ["image"]   # 视频自动降级为抽帧描述，音频跳过并提示
```

Anthropic（仅图片）：把 `provider` 改成 `anthropic`，`model_name` 填 `claude-3-5-sonnet-20241022` 即可。

## 测试与可信度

- 所有测试都是**对着真实网关调用**做的经验性验证，不是拿假数据糊弄出来的花架子
- **基准 agent 是 opencode**：全部验收、回归与调优都在 opencode 环境下完成，其他 agent 的差异以 opencode 表现为准
- 覆盖：音频格式兼容（aac、opus 自动转 mp3）、URL 直传、detail 字段隔离、能力探针、拒答重试、长图切片……

## 部署到各 Agent

skill 的本质是一坨文件（`SKILL.md` + `vision.py` + `config.toml` + `vision-spec.md`），哪个 agent 支持 SKILL.md 约定，就能塞进哪个。三个主流 agent 的目录约定如下：

| Agent | 全局目录 | 项目目录 | 触发方式 |
|-------|----------|----------|----------|
| **opencode** | `~/.config/opencode/skills/mm-sensor/` | `.opencode/skills/mm-sensor/` | 由 skill 描述自动匹配加载 |
| **Claude Code** | `~/.claude/skills/mm-sensor/` | `.claude/skills/mm-sensor/` | 自动触发，或 `/mm-sensor` 手动调用 |
| **Codex** | `~/.agents/skills/mm-sensor/` | `.agents/skills/mm-sensor/` | 自动触发，`/skills` 选择，或 `$mm-sensor` 强制调用 |

### Opencode（基准 agent）

**Opencode 是本 skill 的开发、测试与调优基准。** 每一条验收、每一次拒答重试调参，都是在 opencode 环境下跑出来的。别的 agent 上遇到行为差异，以 opencode 的表现和文档为准。

```bash
./install.sh    # Linux / macOS，选 1 全局安装或 2 项目安装
install.bat     # Windows
```

装完在 `config.toml` 里填自己的 API key，重启 opencode 生效。

### Claude Code

```bash
# 全局（所有项目可用）
mkdir -p ~/.claude/skills
cp -r mm-sensor ~/.claude/skills/

# 或者只给某个项目用
cp -r mm-sensor /path/to/project/.claude/skills/
```

`SKILL.md` 自带 `name` 和 `description` frontmatter，符合 Agent Skills 规范，Claude Code 启动时自动发现。你可以让它按描述自己触发，也可以直接敲 `/mm-sensor` 手动调用。新开一个 `claude` 会话生效。

### Codex

Codex 的 skill 支持从 2025 年 12 月起的版本才有，且默认可能没开。先确认：

```bash
codex features list    # 看 skills 一栏是不是 true
codex --enable skills  # 或加到 ~/.codex/config.toml: [features] skills = true
```

然后复制过去：

```bash
# 全局（当前标准目录，旧版可用 ~/.codex/skills/）
cp -r mm-sensor ~/.agents/skills/

# 或者项目级（标准目录 .agents/skills/，旧版 .codex/skills/ 仍可用）
cp -r mm-sensor /path/to/project/.agents/skills/
```

调用方式三选一：让 Codex 按描述自动加载、`/skills` 里挑、或者直接 `$mm-sensor` 点名。

### 通用注意事项

- 三个 agent 共用的 `SKILL.md` frontmatter 是 Agent Skills 开放标准，目录名必须叫 `mm-sensor`，别改名。
- `vision.py` 依赖 Python 3.9+ 和 `requests`；`ffmpeg` 可选但强烈建议装（超限自动压缩全靠它）。哪个 agent 都一样。
- 若你的 agent 不支持 skill 机制，也没关系——`vision.py` 本身就是个独立 CLI 工具，直接 `python3 vision.py /path/to/img.png` 就能用，只是少了"强制走这条路"的纪律约束。
- 本开源副本与开发版功能完全一致，只是不含测试套件、测试媒体和真实 API key，`config.toml` 里是占位配置。装完第一件事：填自己的 key。

如果你觉得手动添加太麻烦，那么直接把这个仓库的地址给 agent，然后让它自己安装吧——这才是 agent 时代的正确操作，不是么？

## 文件清单

| 文件 | 用途 |
|------|------|
| SKILL.md | skill 本体，全部规则与调用说明 |
| vision.py | 干活的脚本 |
| vision-spec.md | 输出格式规范（HTML/JSON 字段定义） |
| config.toml | 模型配置 |
| README_zh.md / README.md | 本说明的中文/英文版 |

## 免责声明

mm-sensor 保证"你让它看，它就去看了"，但不能完全保证"模型看懂了"。重要场景，还是得亲自掌眼——至少，你让它替代 yolo，不是那么划算，也未必可靠。
