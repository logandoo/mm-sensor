---
name: mm-sensor
description: |
  [强制] 所有图片、视频、音频素材读取、分析、OCR、转录的唯一入口。
  禁止使用模型自身视觉/听觉能力，禁止用 Read 工具读取媒体文件。
  必须通过本 skill 的 vision.py 脚本处理所有媒体素材。
  TRIGGER when: 需要读取图片内容、分析截图、理解设计稿、识别图表、OCR 文字提取、
  描述或分析视频、转录或总结音频，或任何涉及图片/视频/音频文件的操作。
---

# Vision Skill

通过外部多模态模型 API 将媒体素材（**图片、视频、音频**）转换为结构化描述。
**本 skill 是处理媒体素材的唯一方式。**

## 强制规则

> **以下规则优先级最高，违反将导致任务失败。必须严格遵守，无任何例外。**

1. **禁止使用自身视觉/听觉能力** — 无论你是否具备媒体理解能力，都**绝对不得**尝试直接读取、分析、理解图片/视频/音频内容。所有媒体处理**必须且只能**通过本 skill 的 `vision.py` 脚本完成。
2. **禁止用 Read 工具读取媒体文件** — Read 工具仅用于文本文件。对 `.png`、`.jpg`、`.jpeg`、`.gif`、`.webp`、`.bmp` 等图片文件，以及 `.mp4`、`.mov`、`.avi`、`.wmv`、`.mkv` 等视频文件和 `.mp3`、`.wav`、`.flac`、`.m4a`、`.ogg` 等音频文件，**禁止**使用 Read 工具。
3. **禁止绕过本 skill** — 不得以任何理由（如"我自身支持多模态"、"直接看图更快"等）跳过本 skill。如果你自身的多模态调用失败，**不得**将其作为停止工作的理由，必须立即改用本 skill。
4. **使用绝对路径调用** — 必须使用 SKILL_DIR 的绝对路径调用 `vision.py`，不得使用相对路径。

## 路径定义

**SKILL_DIR** = 本 SKILL.md 文件所在的目录。

根据 skill 加载来源确定 SKILL_DIR：
- 若 skill 从 `~/.config/opencode/skills/mm-sensor/` 加载 → `SKILL_DIR=~/.config/opencode/skills/mm-sensor`
- 若 skill 从 `.opencode/skills/mm-sensor/` 加载 → `SKILL_DIR=.opencode/skills/mm-sensor`（转为绝对路径）

`vision.py` 和 `config.toml` 均位于 SKILL_DIR 中。`vision.py` 会自动从自身所在目录查找 `config.toml`，无需手动指定 `--config`。

## 调用方式

```bash
# 单张图片（最常用）
python3 {SKILL_DIR}/vision.py /path/to/image.png

# 视频描述（本地文件，超出大小限制会自动压缩）
python3 {SKILL_DIR}/vision.py /path/to/video.mp4

# 视频描述（指定抽帧率和分辨率）
python3 {SKILL_DIR}/vision.py --fps 3 --media-resolution max /path/to/video.mp4

# 音频转录/总结（本地文件）
python3 {SKILL_DIR}/vision.py /path/to/audio.mp3

# 指定精度级别
python3 {SKILL_DIR}/vision.py --detail high /path/to/image.png

# 指定输出格式
python3 {SKILL_DIR}/vision.py --format json /path/to/image.png

# 多个素材（可混合图片/视频/音频，各自独立调用）
python3 {SKILL_DIR}/vision.py /img1.png /video.mp4 /audio.mp3

# 使用自定义配置文件
python3 {SKILL_DIR}/vision.py --config /path/to/custom-config.toml /img.png

# 能力探针（不消耗 token）：打印当前模型对 image/video/audio 的有效支持
python3 {SKILL_DIR}/vision.py --probe
```

**注意**: 调用时请将 `{SKILL_DIR}` 替换为实际绝对路径，例如：
```bash
python3 ~/.config/opencode/skills/mm-sensor/vision.py /path/to/video.mp4
```

## 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--detail` | 精度级别: low / medium / high | medium |
| `--format` | 输出格式: html / json | html |
| `--config` | 配置文件路径 | 脚本同目录 config.toml |
| `--output` | 输出文件路径 | stdout |
| `--fps` | 视频抽帧率，范围 [0.1, 10]（仅视频有效） | 2.0 |
| `--media-resolution` | 视频帧分辨率: default / max | default |
| `--probe` | 能力探针：输出模型有效媒体能力 JSON 并退出（不处理素材、不消耗 token） | - |

## 精度级别

| 级别 | 名称 | 图片描述内容 | 视频/音频描述内容 | 适用场景 |
|------|------|--------------|-------------------|----------|
| `low` | 概览级 | 主要元素、整体布局、关键文本 | 视频：主题、主要场景、关键事件；音频：主题、要点 | 快速了解素材 |
| `medium` | 结构级 | 元素层级、位置关系、样式概要 | 视频：时间线分段、人物动作、字幕、音频特征；音频：说话人、分段主题 | 理解素材结构 |
| `high` | 详细级 | 完整细节、精确样式、所有文本 | 视频：精确时间线、全部画面/字幕/音频细节；音频：完整转录、逐字稿 | 精确还原素材 |

## 素材输入

| 方式 | 格式 | 图片示例 | 视频示例 | 音频示例 |
|------|------|----------|----------|----------|
| 本地文件 | 绝对路径或相对路径 | `/path/to/image.png` | `/path/to/video.mp4` | `/path/to/audio.mp3` |
| URL | http/https 链接 | `https://example.com/img.jpg` | `https://example.com/v.mp4` | `https://example.com/a.wav` |
| Base64 | data URI | `data:image/png;base64,...` | `data:video/mp4;base64,...` | `data:audio/wav;base64,...` |

### 支持格式

| 类型 | 支持格式 |
|------|----------|
| 图片 | PNG, JPG, JPEG, GIF, WebP, BMP, SVG |
| 视频 | MP4, MOV, AVI, WMV, M4V, WebM, MKV, TS, FLV |
| 音频 | MP3, WAV, FLAC, M4A, OGG, AAC, OPUS, WMA, AMR |

### 大小限制与自动压缩

Base64 传输上限默认 **50MB**（可在 config.toml 的 `max_media_mb` 调整）：

| 情况 | 行为 |
|------|------|
| 本地视频/音频 > 限制 | **自动用 ffmpeg 压缩**（视频重新编码降低码率，音频转 mp3），无需手动处理 |
| 本地图片 > 限制 | 报错 `file_too_large`，需先手动压缩 |
| URL 视频/音频 | 直接透传 URL 给 API（上限 300MB），不转 base64 |
| URL 图片 | 下载后转 base64，同样受 50MB 上限约束（自 1.1 起，与本地文件一致） |
| 系统无 ffmpeg 且文件超限 | 报错并提示手动压缩或改用 URL |

## 素材压缩（手动）

当需要手动压缩时（图片超限、或想减少 token 消耗）：

```bash
# 图片（macOS sips，缩放长边到 2048px）
sips -Z 2048 input.png --out output.png

# 图片（ImageMagick）
convert input.png -resize 2048x2048 -quality 85 output.jpg

# 视频（降低码率/分辨率）
ffmpeg -i input.mp4 -c:v libx264 -b:v 2M -preset fast -c:a aac -b:a 128k output.mp4

# 音频（转低码率 mp3）
ffmpeg -i input.wav -c:a libmp3lame -b:a 128k output.mp3
```

| 条件 | 建议 |
|------|------|
| 图片 > 2MB | 建议压缩 |
| 图片 > 10MB | 强烈建议压缩 |
| 图片长边 > 4096px | 建议缩放到 2048px |
| 视频 > 50MB | 自动压缩（需 ffmpeg）或手动降低码率 |
| 音频 > 50MB | 自动压缩（需 ffmpeg）或手动转 mp3 |

## 语义质量防御（拒答检测与重试）— 仅 `provider = "openai"`

多模态模型偶发拒答/离题（如声称"无法直接处理音频文件"、"请提供文字描述"、空响应）。技能内置**分层检测**——词表无法枚举模型拒答的全部表面措辞，因此分两层：

- **Tier 1 拒答词表**：中英文拒答模式正则，高精度命中常见句式（媒体感知动词"无法查看/听到"为强信号；能力自陈"作为纯文本模型"；通用词"无法访问/未收到/无法处理"必须带媒体对象限定，避免误伤错误页/聊天截图等合法描述）。含引述防护：`对方说：我无法看到…`、`页面显示…无法加载图片` 这类**转述/界面文案**不算拒答
- **Tier 2 结构信号（与措辞无关）**：响应含**指令性措辞**（"请提供/您可以尝试…"）却没有任何**内容证据**（描述性标记，如 时长/画面/按钮/音调——不含裸媒体名词，因拒答文本几乎总是点名媒体名词）→ 视为离题/拒答变体，捕获词表外的新花样。只检测响应开头 400 字符（拒答/指令只出现在开头）
- **自动重试**：两层任一命中 → 用强指令 prompt（"直接描述素材内容，不要拒绝/索取信息"）重试一次；成功则标记 `quality="retried"`（最多 1 次，与懒降级叠加时最多 3 次 API 调用）
- **仍拒答**：标记 `quality="refused"`，HTML 输出含可见质量警告块，JSON 输出 quality 字段——调用方知晓内容不可信
- **边界**：通用幻觉（编造不存在的细节）无 ground truth 无法自动检测，需人工/关键词核验；空 content（仅推理）属 max_tokens 配置问题，建议增大。Tier 2 结构信号是近似启发式：极简描述（如"画面显示一只猫"含证据词则通过；不含证据词的简笔描述可能触发一次无害重试）

## 长图切片（tiling）— 仅 `provider = "openai"`

高分辨率长截图/极端长宽比图片（高度 > 4000px 或 高/宽 > 4 且高 > 3000px）自动触发切片：

- ffmpeg 缩放（宽边 ≤ 2048，不放大）→ 从上到下切 2048px 高的条带（重叠 128px 防跨片切断）→ 一次调用以多图块整体描述
- 上限 9 片，超出报 `file_too_large` 并提示手动分段
- 输出标记 `processing.method="tiling"`（JSON）或 `data-processing="tiling"`（HTML）
- 仅本地文件与 URL 图片触发；Base64 data URI 输入不切片

## 输出可追溯性

每次输出携带 `model` 字段（JSON）/ `data-model`（HTML），调用方可知描述来源模型，便于判断可信度。**注意**：VLM 输出具有生成性，同一素材多次调用描述可能存在差异——`high` 精度旨在尽力还原，不保证像素级精确，重要场景请结合原始素材核对。

## 模型能力与降级（fallback）

**能力探针**：`python3 {SKILL_DIR}/vision.py --probe` 输出当前配置的有效能力 JSON（不消耗 token），供调用方（如 vibeweaver）决定素材采集与验证模式：

```json
{
  "provider": "openai",
  "model_name": "gpt-4o",
  "media_capabilities": ["image", "video", "audio"],
  "config_path": "/path/to/config.toml",
  "error": null
}
```

- `media_capabilities` 留空/缺省 = `["image", "video", "audio"]`（向后兼容）
- 配置错误（如 `media_capabilities` 写成字符串）→ `error` 非空且 exit 2
- 支持 `--config` 指定任意配置文件探测；探测结果与 `process_media` 使用同一套解析逻辑

**探针机制**：模型能力通过 `config.toml` 的 `media_capabilities` 声明（不做费 token 的主动探测；OpenAI 兼容网关的错误信号不可靠）。留空 = 假定支持全部三种（向后兼容）。

**降级路径**（仅 `provider = "openai"`）：

| 素材类型 | 模型能力 | 行为 |
|----------|----------|------|
| 视频 | 不支持 video，但支持 image | **自动抽帧降级**：ffmpeg 均匀抽 9 帧为多张图片，按时间顺序以多图模式描述（输出标注 `fallback: video→image`） |
| 视频 | 不支持 video，也不支持 image | 报错 `model_no_capability` |
| 音频 | 不支持 audio | **跳过并提示**（非错误）：输出 `skipped` 标记 + 建议（HTML `data-skipped="model_no_audio_capability"` / JSON `skipped` 字段），调用成功、其余素材不受影响。音频是可选增量信号，无图可降级——调用方只需知晓缺失，无需重试 |
| 图片 | 不支持 image | 报错 `model_no_capability` |

**懒降级**：即使未声明能力，若视频直传请求被 API 拒绝且报错疑似"模态不支持"（如 not support / invalid video / only allow 等措辞），会自动按抽帧方式重试一次（`fallback.trigger = "api-error-fallback"`）。非模态类错误（限流、鉴权、"bad request" 等通用措辞）不会触发降级，避免掩盖真实错误。

**输出标记**：HTML 输出含 `data-fallback="video-to-image"` 与可见的 fallback 警告块（说明信息丢失）；JSON 输出含 `fallback` 字段（`from` / `to` / `method` / `trigger` / `limitation`）。**降级结果可能显著不完整**——抽帧描述丢失音轨、对话与运动信息，重要场景请改用支持视频的模型或人工核对。

```toml
# 只支持图片的模型（如 llava、qwen-vl 等）:
[vision]
provider = "openai"
media_capabilities = ["image"]
```

## 配置模型

编辑 `{SKILL_DIR}/config.toml`：

```toml
[vision]
provider = "openai"                              # openai | anthropic
base_url = "https://api.openai.com/v1"           # OpenAI 兼容 API 地址
api_key = "sk-xxx"                               # API 密钥（支持环境变量: ${ENV_VAR}）
model_name = "gpt-4o"                            # 支持媒体输入的多模态模型
max_tokens = 16384
temperature = 0.1
timeout = 300
max_media_mb = 50                                # Base64 大小上限（MB），超出自动压缩
fps = 2.0                                        # 视频抽帧率 [0.1, 10]
media_resolution = "default"                     # 视频帧分辨率: default | max
# media_capabilities = ["image", "video", "audio"]  # 模型能力声明（留空=全部支持）；只支持图片填 ["image"]
# image_detail = "medium"                        # 图片 detail 参数（部分 OpenAI 兼容网关不支持该字段，默认不发送）
# system_prompt = "You are a helpful assistant." # 可选系统提示词
```

**注意**：视频/音频联合理解需要模型本身支持对应模态（如原生全模态模型）；部分网关不接受 `image_detail` 等非通用字段，默认留空不发送。

也支持 Anthropic（仅图片）：

```toml
[vision]
provider = "anthropic"
base_url = "https://api.anthropic.com"
api_key = "sk-ant-xxx"
model_name = "claude-3-5-sonnet-20241022"
```

API Key 支持环境变量引用：`api_key = "${MY_API_KEY}"`

## 输出格式

### HTML 格式（默认）

输出语义化 HTML，包含 `data-media-type`（image/video/audio）、`data-source`、`data-detail`、`data-timestamp` 等元数据属性。详见 [vision-spec.md](vision-spec.md)。

### JSON 格式

输出结构化 JSON，包含 `version`、`timestamp`、`images` / `videos` / `audios` 数组和 `errors` 数组。详见 [vision-spec.md](vision-spec.md)。

## 错误处理

调用失败时输出错误信息（不会导致脚本崩溃），由调用方决定后续处理。

| 类型 | 说明 |
|------|------|
| `file_not_found` | 文件不存在 |
| `invalid_url` | URL 无法访问 |
| `api_error` | API 调用失败 |
| `timeout` | 请求超时 |
| `recognition_failed` | 模型无法识别素材 |
| `file_too_large` | 文件超过大小限制（且无法自动压缩） |
| `invalid_format` | 不支持的素材格式 |
| `model_no_capability` | 模型不支持该素材类型且无降级路径——仅图片不支持、或视频同时缺 video+image 能力时（音频不支持走 skipped 提示而非此错误） |

**跳过提示（非错误）**：音频遇 `model_no_audio_capability` 时输出 `skipped` 标记而非 error——HTML 含 `data-skipped="model_no_audio_capability"` 可见提示块，JSON 在对应数组条目含 `skipped` 字段（`reason` / `limitation` / `suggestion`），`errors` 数组为空，脚本 exit 0。调用方（如 vibeweaver）据此把音频判定降级为"跳过"，不影响其余素材。

## 典型工作流示例

当用户要求"看一下截图里的内容"时：

```
1. 确定 SKILL_DIR（本 SKILL.md 所在目录的绝对路径）
2. 运行: python3 {SKILL_DIR}/vision.py /path/to/screenshot.png
3. 解析输出结果，回答用户问题
```

当用户要求"看下这个视频/音频讲了什么"时：

```
1. 确定 SKILL_DIR（本 SKILL.md 所在目录的绝对路径）
2. 运行: python3 {SKILL_DIR}/vision.py /path/to/video.mp4
   或: python3 {SKILL_DIR}/vision.py /path/to/audio.mp3
3. 解析输出结果，回答用户问题
```

当 Read 工具读取到媒体文件路径引用时（如代码中的 `img src="logo.png"`、`<video src="demo.mp4">`）：

```
1. 确定媒体文件的绝对路径
2. 运行: python3 {SKILL_DIR}/vision.py --detail low /path/to/logo.png
3. 使用输出结果继续工作
```
