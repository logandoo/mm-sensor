---
name: mm-sensor
description: |
  [MANDATORY] The single entry point for reading, analyzing, OCR-ing, and transcribing
  all image, video, and audio media. Forbidden to use the model's own vision/audio
  abilities or the Read tool on media files; all media must be processed through this
  skill's vision.py script.
  TRIGGER when: reading image content, analyzing screenshots, understanding design
  mockups, recognizing charts, extracting text via OCR, describing or analyzing videos,
  transcribing or summarizing audio, or any operation involving image/video/audio files.
---

# Vision Skill

Converts media assets (**images, videos, audio**) into structured descriptions via an external multimodal model API.
**This skill is the only way to process media assets.**

## Mandatory Rules

> **The rules below have the highest priority. Violating them fails the task. No exceptions, ever.**

1. **Never use your own vision/audio abilities** — regardless of whether you have media comprehension capabilities, you are **absolutely forbidden** from directly reading, analyzing, or understanding image/video/audio content. All media processing **must, and only**, go through this skill's `vision.py` script.
2. **Never read media files with the Read tool** — the Read tool is for text files only. It is **forbidden** for image files (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.bmp`, etc.), video files (`.mp4`, `.mov`, `.avi`, `.wmv`, `.mkv`, etc.), and audio files (`.mp3`, `.wav`, `.flac`, `.m4a`, `.ogg`, etc.).
3. **Never bypass this skill** — do not skip it for any reason (e.g., "I support multimodal natively", "faster to look at the image directly"). If your own multimodal calls fail, that is **not** a valid reason to stop working — switch to this skill immediately.
4. **Always call with an absolute path** — `vision.py` must be invoked with the absolute path of SKILL_DIR, never a relative path.

## Path Definitions

**SKILL_DIR** = the directory containing this SKILL.md file.

SKILL_DIR is determined by where the skill was loaded from:
- Loaded from `~/.config/opencode/skills/mm-sensor/` → `SKILL_DIR=~/.config/opencode/skills/mm-sensor`
- Loaded from `.opencode/skills/mm-sensor/` → `SKILL_DIR=.opencode/skills/mm-sensor` (resolve to absolute path)

`vision.py` and `config.toml` both live in SKILL_DIR. `vision.py` automatically looks up `config.toml` in its own directory — no need to pass `--config` manually.

## Usage

```bash
# Single image (most common)
python3 {SKILL_DIR}/vision.py /path/to/image.png

# Video description (local file; auto-compressed if over the size limit)
python3 {SKILL_DIR}/vision.py /path/to/video.mp4

# Video description (custom frame rate and resolution)
python3 {SKILL_DIR}/vision.py --fps 3 --media-resolution max /path/to/video.mp4

# Audio transcription/summary (local file)
python3 {SKILL_DIR}/vision.py /path/to/audio.mp3

# Specify detail level
python3 {SKILL_DIR}/vision.py --detail high /path/to/image.png

# Specify output format
python3 {SKILL_DIR}/vision.py --format json /path/to/image.png

# Multiple assets (images/videos/audio can be mixed; each handled independently)
python3 {SKILL_DIR}/vision.py /img1.png /video.mp4 /audio.mp3

# Custom config file
python3 {SKILL_DIR}/vision.py --config /path/to/custom-config.toml /img.png

# Capability probe (no tokens consumed): prints effective media support of the current model
python3 {SKILL_DIR}/vision.py --probe
```

**Note**: replace `{SKILL_DIR}` with the actual absolute path, e.g.:
```bash
python3 ~/.config/opencode/skills/mm-sensor/vision.py /path/to/video.mp4
```

## Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--detail` | Detail level: low / medium / high | medium |
| `--format` | Output format: html / json | html |
| `--config` | Path to the config file | config.toml in the script directory |
| `--output` | Output file path | stdout |
| `--fps` | Video frame rate, range [0.1, 10] (video only) | 2.0 |
| `--media-resolution` | Video frame resolution: default / max | default |
| `--probe` | Capability probe: prints the model's effective media capabilities as JSON and exits (no media processing, no tokens) | - |

## Detail Levels

| Level | Name | Image description content | Video/audio description content | Use case |
|-------|------|---------------------------|---------------------------------|----------|
| `low` | Overview | Main elements, overall layout, key text | Video: topic, main scenes, key events; Audio: topic, key points | Quickly get to know the asset |
| `medium` | Structure | Element hierarchy, positional relationships, style summary | Video: timeline segments, people's actions, subtitles, audio characteristics; Audio: speakers, per-segment topics | Understand the asset's structure |
| `high` | Detailed | Full detail, precise styles, all text | Video: precise timeline, all visual/subtitle/audio detail; Audio: full transcription, verbatim transcript | Faithfully reproduce the asset |

## Media Input

| Way | Format | Image example | Video example | Audio example |
|-----|--------|---------------|---------------|---------------|
| Local file | Absolute or relative path | `/path/to/image.png` | `/path/to/video.mp4` | `/path/to/audio.mp3` |
| URL | http/https link | `https://example.com/img.jpg` | `https://example.com/v.mp4` | `https://example.com/a.wav` |
| Base64 | data URI | `data:image/png;base64,...` | `data:video/mp4;base64,...` | `data:audio/wav;base64,...` |

### Supported formats

| Type | Supported formats |
|------|-------------------|
| Image | PNG, JPG, JPEG, GIF, WebP, BMP, SVG |
| Video | MP4, MOV, AVI, WMV, M4V, WebM, MKV, TS, FLV |
| Audio | MP3, WAV, FLAC, M4A, OGG, AAC, OPUS, WMA, AMR |

### Size limits and auto-compression

The Base64 transfer limit defaults to **50MB** (adjustable via `max_media_mb` in config.toml):

| Situation | Behavior |
|-----------|----------|
| Local video/audio > limit | **Automatically compressed with ffmpeg** (video re-encoded at lower bitrate, audio converted to mp3); no manual work needed |
| Local image > limit | Errors with `file_too_large`; compress manually first |
| URL video/audio | URL passed through directly to the API (300MB limit), not converted to base64 |
| URL image | Downloaded and converted to base64; subject to the same 50MB limit (since 1.1, same as local files) |
| No ffmpeg on the system and file over limit | Errors and suggests manual compression or using a URL |

## Manual compression

When you need to compress manually (image over limit, or to reduce token consumption):

```bash
# Image (macOS sips, scale longest side to 2048px)
sips -Z 2048 input.png --out output.png

# Image (ImageMagick)
convert input.png -resize 2048x2048 -quality 85 output.jpg

# Video (lower bitrate/resolution)
ffmpeg -i input.mp4 -c:v libx264 -b:v 2M -preset fast -c:a aac -b:a 128k output.mp4

# Audio (convert to low-bitrate mp3)
ffmpeg -i input.wav -c:a libmp3lame -b:a 128k output.mp3
```

| Condition | Suggestion |
|-----------|------------|
| Image > 2MB | Consider compressing |
| Image > 10MB | Strongly consider compressing |
| Image longest side > 4096px | Consider scaling to 2048px |
| Video > 50MB | Auto-compressed (needs ffmpeg) or manually lower the bitrate |
| Audio > 50MB | Auto-compressed (needs ffmpeg) or manually convert to mp3 |

## Semantic quality defense (refusal detection & retry) — `provider = "openai"` only

Multimodal models occasionally refuse or go off-topic (e.g., claiming "I cannot process audio files directly", "please provide a text description", or empty responses). The skill has built-in **layered detection** — no word list can enumerate every surface phrasing a refusal can take, so there are two tiers:

- **Tier 1 refusal patterns**: bilingual (Chinese/English) refusal regexes with high precision on common phrasings (media-perception verbs like "cannot view/hear" are strong signals; capability self-declarations like "as a text-only model"; generic terms like "cannot access/not received/unable to process" require a media object qualifier to avoid false positives on legitimate descriptions of error pages/chat screenshots). Includes quotation protection: **reported speech / UI copy** like `they said: I cannot see...` or `the page shows... image failed to load` does not count as a refusal
- **Tier 2 structural signal (wording-independent)**: a response with **instructional phrasing** ("please provide / you can try...") but no **content evidence** (descriptive markers such as duration/frame/button/tone — bare media nouns excluded, since refusal text almost always names the media noun) → treated as an off-topic/refusal variant, catching new tricks not in the word list. Only the first 400 characters of the response are checked (refusals/instructions only appear at the start)
- **Auto-retry**: either tier hits → retry once with a strong-instruction prompt ("describe the media content directly, do not refuse or ask for information"); on success it is marked `quality="retried"` (at most 1 retry; combined with lazy fallback, at most 3 API calls)
- **Still refusing**: marked `quality="refused"`, HTML output carries a visible quality warning block, JSON output carries the quality field — the caller knows the content is untrustworthy
- **Limits**: generic hallucination (inventing details that don't exist) has no ground truth and cannot be auto-detected — needs manual/keyword verification; empty content (reasoning only) is a max_tokens configuration issue, consider increasing it. The Tier 2 structural signal is an approximate heuristic: minimal descriptions containing evidence words (e.g., "the image shows a cat") pass; terse descriptions without evidence words may trigger one harmless retry

## Long-screenshot tiling — `provider = "openai"` only

High-resolution long screenshots / extreme-aspect-ratio images (height > 4000px, or height/width > 4 and height > 3000px) automatically trigger tiling:

- ffmpeg scales (width ≤ 2048, never upscales) → slices 2048px-tall strips from top to bottom (128px overlap to avoid cutting elements across slices) → describes the whole image as multiple tiles in a single call
- Max 9 tiles; beyond that it errors with `file_too_large` and suggests manual segmentation
- Output marked with `processing.method="tiling"` (JSON) or `data-processing="tiling"` (HTML)
- Only local files and URL images trigger; Base64 data URI input is not tiled

## Output traceability

Every output carries a `model` field (JSON) / `data-model` (HTML), so the caller knows which model produced the description and can judge trustworthiness. **Note**: VLM output is generative — repeated calls on the same asset may differ. `high` detail aims for best-effort fidelity, not pixel-perfect accuracy; for important scenarios, cross-check against the original asset.

## Model capabilities & fallback

**Capability probe**: `python3 {SKILL_DIR}/vision.py --probe` prints the effective capabilities of the current configuration as JSON (no tokens consumed), letting callers (e.g., vibeweaver) decide how to capture and verify media:

```json
{
  "provider": "openai",
  "model_name": "gpt-4o",
  "media_capabilities": ["image", "video", "audio"],
  "config_path": "/path/to/config.toml",
  "error": null
}
```

- `media_capabilities` empty/omitted = `["image", "video", "audio"]` (backward compatible)
- Config errors (e.g., `media_capabilities` written as a string) → `error` non-empty and exit 2
- Supports `--config` to probe any config file; the probe uses the same parsing logic as `process_media`

**Probe mechanism**: model capabilities are declared via `media_capabilities` in config.toml (no token-costly active probing; error signals from OpenAI-compatible gateways are unreliable). Empty = assumed to support all three (backward compatible).

**Fallback paths** (`provider = "openai"` only):

| Media type | Model capability | Behavior |
|------------|------------------|----------|
| Video | No video, but image supported | **Automatic frame-sampling fallback**: ffmpeg samples 9 evenly spaced frames as images, described in chronological order via multi-image mode (output marked `fallback: video→image`) |
| Video | Neither video nor image | Errors with `model_no_capability` |
| Audio | No audio | **Skipped with a notice** (not an error): outputs a `skipped` marker + suggestion (HTML `data-skipped="model_no_audio_capability"` / JSON `skipped` field); the call succeeds and other assets are unaffected. Audio is an optional incremental signal with no image fallback — callers only need to know it's missing, no retry needed |
| Image | No image | Errors with `model_no_capability` |

**Lazy fallback**: even without declared capability, if a direct video request is rejected by the API with an error resembling "modal not supported" (e.g., not support / invalid video / only allow), it automatically retries once via frame sampling (`fallback.trigger = "api-error-fallback"`). Non-modal errors (rate limits, auth, generic "bad request" phrasing) do not trigger fallback, avoiding masking real errors.

**Output markers**: HTML output contains `data-fallback="video-to-image"` and a visible fallback warning block (explaining lost information); JSON output contains a `fallback` field (`from` / `to` / `method` / `trigger` / `limitation`). **Fallback results can be significantly incomplete** — frame-sampled descriptions lose the audio track, dialogue, and motion. For important scenarios, use a video-capable model or verify manually.

```toml
# Image-only models (e.g., llava, qwen-vl, etc.):
[vision]
provider = "openai"
media_capabilities = ["image"]
```

## Configuring the model

Edit `{SKILL_DIR}/config.toml`:

```toml
[vision]
provider = "openai"                              # openai | anthropic
base_url = "https://api.openai.com/v1"           # OpenAI-compatible API endpoint
api_key = "sk-xxx"                               # API key (env var supported: ${ENV_VAR})
model_name = "gpt-4o"                            # Multimodal model supporting media input
max_tokens = 16384
temperature = 0.1
timeout = 300
max_media_mb = 50                                # Base64 size limit (MB); oversized files auto-compress
fps = 2.0                                        # Video frame rate [0.1, 10]
media_resolution = "default"                     # Video frame resolution: default | max
# media_capabilities = ["image", "video", "audio"]  # Declared model capabilities (empty = all); image-only: ["image"]
# image_detail = "medium"                        # Image detail param (unsupported by some OpenAI-compatible gateways; not sent by default)
# system_prompt = "You are a helpful assistant." # Optional system prompt
```

**Note**: joint image/video/audio understanding requires a model that natively supports those modalities; some gateways reject non-standard fields like `image_detail`, so it is left empty by default and not sent.

Anthropic is also supported (images only):

```toml
[vision]
provider = "anthropic"
base_url = "https://api.anthropic.com"
api_key = "sk-ant-xxx"
model_name = "claude-3-5-sonnet-20241022"
```

API keys support environment variable references: `api_key = "${MY_API_KEY}"`

## Output formats

### HTML format (default)

Outputs semantic HTML with metadata attributes including `data-media-type` (image/video/audio), `data-source`, `data-detail`, `data-timestamp`. See [vision-spec.md](vision-spec.md) for details.

### JSON format

Outputs structured JSON with `version`, `timestamp`, `images` / `videos` / `audios` arrays and an `errors` array. See [vision-spec.md](vision-spec.md) for details.

## Error handling

Failed calls output an error message (the script never crashes); the caller decides what to do next.

| Type | Description |
|------|-------------|
| `file_not_found` | File does not exist |
| `invalid_url` | URL not reachable |
| `api_error` | API call failed |
| `timeout` | Request timed out |
| `recognition_failed` | Model could not recognize the asset |
| `file_too_large` | File exceeds the size limit (and cannot be auto-compressed) |
| `invalid_format` | Unsupported asset format |
| `model_no_capability` | Model does not support this media type and there is no fallback path — only when images are unsupported, or video lacks both video+image capability (audio unsupported produces a `skipped` notice instead of this error) |

**Skipped notice (not an error)**: when audio hits `model_no_audio_capability`, a `skipped` marker is output instead of an error — HTML contains a visible notice block with `data-skipped="model_no_audio_capability"`, JSON contains a `skipped` field in the corresponding array entry (`reason` / `limitation` / `suggestion`), the `errors` array is empty, and the script exits 0. Callers (e.g., vibeweaver) treat audio as "skipped" accordingly; other assets are unaffected.

## Typical workflow examples

When the user asks "look at what's in this screenshot":

```
1. Determine SKILL_DIR (absolute path of the directory containing this SKILL.md)
2. Run: python3 {SKILL_DIR}/vision.py /path/to/screenshot.png
3. Parse the output and answer the user's question
```

When the user asks "what does this video/audio say":

```
1. Determine SKILL_DIR (absolute path of the directory containing this SKILL.md)
2. Run: python3 {SKILL_DIR}/vision.py /path/to/video.mp4
   or: python3 {SKILL_DIR}/vision.py /path/to/audio.mp3
3. Parse the output and answer the user's question
```

When the Read tool encounters a media file path reference (e.g., `img src="logo.png"`, `<video src="demo.mp4">` in code):

```
1. Determine the absolute path of the media file
2. Run: python3 {SKILL_DIR}/vision.py --detail low /path/to/logo.png
3. Continue working with the output
```
