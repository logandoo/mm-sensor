# mm-sensor 描述规范

本文档定义了视觉模型输出的 HTML 和 JSON 格式规范，覆盖**图片、视频、音频**三类素材。

---

## 〇、素材类型

| 素材类型 | 说明 | 输出标记 |
|----------|------|----------|
| `image` | 图片（截图、照片、图表、设计稿等） | `data-media-type="image"` / `images` 数组 |
| `video` | 视频（演示、录屏、宣传片等） | `data-media-type="video"` / `videos` 数组 |
| `audio` | 音频（语音、音乐、录音等） | `data-media-type="audio"` / `audios` 数组 |

---

## 一、精度级别

### 1.1 Low（概览级）

**用途**：快速了解图片主要内容

**包含信息**：
- 图片类型（截图、照片、图表、图标等）
- 主要内容区域划分
- 关键文本内容
- 整体布局类型

**不包含信息**：
- 精确样式
- 详细位置
- 完整文本

### 1.2 Medium（结构级）

**用途**：理解页面结构和元素关系

**包含信息**：
- 图片类型和整体布局
- 各区域的元素类型
- 元素间的位置关系
- 主要样式（背景色、文字色）
- 所有可见文本

**不包含信息**：
- 精确像素值
- 复杂样式细节

### 1.3 High（详细级）

**用途**：精确还原设计

**包含信息**：
- 完整元素层级结构
- 精确样式（字号、边距、圆角、阴影）
- 所有可见文本
- 交互元素状态
- 颜色、字体、间距详情
- 分辨率和色彩模式

---

## 二、HTML 输出规范

### 2.1 基本结构

```html
<div class="vision-description" 
     data-media-type="image"
     data-detail="high"
     data-source="/path/to/image.png"
     data-timestamp="2024-01-01T12:00:00Z">
  
  <header class="image-metadata">
    <!-- 元信息 -->
  </header>
  
  <main class="content-structure">
    <!-- 内容结构 -->
  </main>
  
  <footer class="visual-details">
    <!-- 视觉细节 -->
  </footer>
</div>
```

`data-media-type` 可选值：`image`（默认，兼容旧版）、`video`、`audio`。
其他可选属性：`data-model`（模型名）、`data-quality`（retried/refused）、`data-processing`（tiling）、`data-fallback`（video-to-image 等）。
降级/质量警告以 `<aside class="fallback-warning">` / `<aside class="quality-warning">` 块置于 `<main>` 之前，调用方应优先读取警告。
视频素材的内容结构通常按时间线分段组织；音频素材的内容结构按说话人/主题分段组织。

### 2.2 元信息（header）

```html
<header class="image-metadata">
  <span class="image-type" data-value="screenshot">截图</span>
  <span class="resolution" data-width="1920" data-height="1080">1920x1080</span>
  <span class="color-scheme" data-value="light">浅色模式</span>
  <span class="file-size" data-bytes="1024000">1.0 MB</span>
</header>
```

**字段说明**：

| 字段 | 说明 | 可选值 |
|------|------|--------|
| image-type | 图片类型 | screenshot, photo, diagram, chart, icon, illustration |
| resolution | 分辨率 | WxH 格式 |
| color-scheme | 色彩模式 | light, dark, mixed |
| file-size | 文件大小 | 自动格式化 |

### 2.3 内容结构（main）

#### 布局容器

```html
<main class="content-structure">
  <!-- 导航区域 -->
  <nav data-position="top" data-style="...">
    <ul>
      <li>菜单项</li>
    </ul>
  </nav>
  
  <!-- 主内容区 -->
  <section data-layout="grid" data-columns="2" data-style="...">
    <article class="card" data-style="...">
      <h2>标题</h2>
      <p>内容</p>
    </article>
  </section>
  
  <!-- 侧边栏 -->
  <aside data-position="right" data-style="...">
    <!-- 侧边内容 -->
  </aside>
  
  <!-- 底部区域 -->
  <footer data-position="bottom" data-style="...">
    <!-- 底部内容 -->
  </footer>
</main>
```

**布局属性**：

| 属性 | 说明 | 可选值 |
|------|------|--------|
| data-layout | 布局方式 | grid, flexbox, block, absolute |
| data-columns | 列数 | 1, 2, 3, ... |
| data-position | 位置 | top, bottom, left, right, center |

#### 常用元素

**表单元素**：
```html
<form>
  <div class="form-group">
    <label data-style="font-size: 14px; color: #666;">用户名</label>
    <input type="text" 
           placeholder="请输入用户名" 
           data-style="border: 1px solid #ccc; padding: 8px;"/>
  </div>
  <button data-style="background: #007bff; color: white; padding: 10px 20px;">
    登录
  </button>
</form>
```

**卡片元素**：
```html
<article class="card" data-style="background: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
  <img src="..." alt="..." data-style="width: 100%; height: 200px; object-fit: cover;"/>
  <div class="card-body">
    <h3 data-style="font-size: 18px; font-weight: 600;">卡片标题</h3>
    <p data-style="font-size: 14px; color: #666;">卡片内容</p>
  </div>
</article>
```

**列表元素**：
```html
<ul data-style="list-style: none; padding: 0;">
  <li data-style="padding: 10px; border-bottom: 1px solid #eee;">列表项 1</li>
  <li data-style="padding: 10px; border-bottom: 1px solid #eee;">列表项 2</li>
</ul>
```

**表格元素**：
```html
<table data-style="width: 100%; border-collapse: collapse;">
  <thead>
    <tr data-style="background: #f5f5f5;">
      <th data-style="padding: 12px; text-align: left;">表头 1</th>
      <th data-style="padding: 12px; text-align: left;">表头 2</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td data-style="padding: 12px; border-bottom: 1px solid #eee;">内容 1</td>
      <td data-style="padding: 12px; border-bottom: 1px solid #eee;">内容 2</td>
    </tr>
  </tbody>
</table>
```

### 2.4 视觉细节（footer）

```html
<footer class="visual-details">
  <!-- 颜色信息 -->
  <div class="colors">
    <span class="primary-color" data-hex="#007bff" data-name="primary">主色</span>
    <span class="secondary-color" data-hex="#6c757d" data-name="secondary">辅色</span>
    <span class="background-color" data-hex="#f5f5f5" data-name="background">背景色</span>
    <span class="text-color" data-hex="#333333" data-name="text">文字色</span>
  </div>
  
  <!-- 字体信息 -->
  <div class="typography">
    <span class="font-family" data-value="Segoe UI, sans-serif">主字体</span>
    <span class="font-sizes" data-values="12px,14px,16px,24px">字号</span>
    <span class="font-weights" data-values="400,500,600,700">字重</span>
  </div>
  
  <!-- 间距信息 -->
  <div class="spacing">
    <span class="margins" data-values="8px,16px,24px">外边距</span>
    <span class="paddings" data-values="8px,12px,16px,24px">内边距</span>
    <span class="gaps" data-values="8px,16px">间距</span>
  </div>
  
  <!-- 圆角信息 -->
  <div class="borders">
    <span class="border-radius" data-values="4px,8px,12px,50%">圆角</span>
    <span class="border-width" data-values="1px,2px">边框宽度</span>
  </div>
  
  <!-- 阴影信息 -->
  <div class="effects">
    <span class="box-shadow" data-value="0 2px 4px rgba(0,0,0,0.1)">阴影</span>
    <span class="opacity" data-values="0.5,0.8,1">透明度</span>
  </div>
</footer>
```

### 2.5 完整示例

#### Low 精度

```html
<div class="vision-description" data-detail="low" data-source="/path/to/image.png">
  <header class="image-metadata">
    <span class="image-type">截图</span>
    <span class="context">登录页面</span>
  </header>
  <main class="content-structure">
    <section data-region="header">顶部导航栏，包含 Logo 和菜单</section>
    <section data-region="main">居中的登录表单，包含用户名和密码输入框</section>
    <section data-region="footer">底部版权信息</section>
  </main>
</div>
```

#### Medium 精度

```html
<div class="vision-description" data-detail="medium" data-source="/path/to/image.png">
  <header class="image-metadata">
    <span class="image-type">截图</span>
    <span class="resolution">1920x1080</span>
    <span class="color-scheme">浅色模式</span>
  </header>
  <main class="content-structure">
    <nav data-position="top" data-style="background: #333; color: white; height: 60px;">
      <ul style="display: flex; gap: 20px;">
        <li>首页</li>
        <li>产品</li>
        <li>关于</li>
      </ul>
    </nav>
    <section data-layout="centered" data-style="min-height: calc(100vh - 120px); background: #f5f5f5;">
      <div data-style="background: white; padding: 40px; border-radius: 8px; width: 400px;">
        <h1 data-style="font-size: 24px; text-align: center;">用户登录</h1>
        <form>
          <input type="text" placeholder="用户名" data-style="border: 1px solid #ccc; padding: 10px;"/>
          <input type="password" placeholder="密码" data-style="border: 1px solid #ccc; padding: 10px;"/>
          <button data-style="background: #007bff; color: white; padding: 10px; width: 100%;">登录</button>
        </form>
      </div>
    </section>
  </main>
</div>
```

#### High 精度

```html
<div class="vision-description" data-detail="high" data-source="/path/to/image.png">
  <header class="image-metadata">
    <span class="image-type">截图</span>
    <span class="resolution" data-width="1920" data-height="1080">1920x1080</span>
    <span class="color-scheme">浅色模式</span>
    <span class="font-family">Segoe UI, sans-serif</span>
  </header>
  <main class="content-structure">
    <nav data-position="top" 
         data-style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                     height: 60px; 
                     display: flex; 
                     align-items: center; 
                     padding: 0 20px;
                     box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
      <div class="logo" data-style="font-size: 20px; font-weight: 700; color: white;">Logo</div>
      <ul style="display: flex; gap: 24px; list-style: none; margin-left: auto;">
        <li data-style="color: white; font-size: 14px; font-weight: 500; cursor: pointer;">首页</li>
        <li data-style="color: white; font-size: 14px; font-weight: 500; cursor: pointer;">产品</li>
        <li data-style="color: white; font-size: 14px; font-weight: 500; cursor: pointer;">关于</li>
      </ul>
    </nav>
    <section data-layout="flexbox" 
             data-style="display: flex; 
                         justify-content: center; 
                         align-items: center; 
                         min-height: calc(100vh - 60px);
                         background: #f5f5f5;
                         padding: 40px;">
      <div data-style="background: white; 
                       border-radius: 12px; 
                       padding: 48px; 
                       width: 420px;
                       box-shadow: 0 4px 6px rgba(0,0,0,0.05), 0 10px 15px rgba(0,0,0,0.1);">
        <h1 data-style="font-size: 28px; 
                        font-weight: 700; 
                        color: #1a1a1a; 
                        margin-bottom: 32px;
                        text-align: center;
                        letter-spacing: -0.5px;">用户登录</h1>
        <form>
          <div data-style="margin-bottom: 20px;">
            <label data-style="display: block; 
                               font-size: 14px; 
                               font-weight: 500;
                               color: #374151; 
                               margin-bottom: 8px;">用户名</label>
            <input type="text" 
                   placeholder="请输入用户名" 
                   data-style="width: 100%; 
                               padding: 12px 16px; 
                               border: 1px solid #d1d5db; 
                               border-radius: 8px;
                               font-size: 14px;
                               color: #1a1a1a;
                               background: #fff;
                               transition: border-color 0.2s, box-shadow 0.2s;
                               box-sizing: border-box;
                               outline: none;"/>
          </div>
          <div data-style="margin-bottom: 24px;">
            <label data-style="display: block; 
                               font-size: 14px; 
                               font-weight: 500;
                               color: #374151; 
                               margin-bottom: 8px;">密码</label>
            <input type="password" 
                   placeholder="请输入密码" 
                   data-style="width: 100%; 
                               padding: 12px 16px; 
                               border: 1px solid #d1d5db; 
                               border-radius: 8px;
                               font-size: 14px;
                               color: #1a1a1a;
                               background: #fff;
                               transition: border-color 0.2s, box-shadow 0.2s;
                               box-sizing: border-box;
                               outline: none;"/>
          </div>
          <button data-style="width: 100%; 
                              padding: 12px 24px; 
                              background: #4f46e5; 
                              color: white; 
                              border: none; 
                              border-radius: 8px;
                              font-size: 16px;
                              font-weight: 600;
                              cursor: pointer;
                              transition: background 0.2s, transform 0.1s;
                              margin-top: 8px;">登录</button>
        </form>
        <p data-style="text-align: center; 
                       font-size: 14px; 
                       color: #6b7280; 
                       margin-top: 24px;">
          还没有账号？<a data-style="color: #4f46e5; text-decoration: none; font-weight: 500;">立即注册</a>
        </p>
      </div>
    </section>
  </main>
  <footer class="visual-details">
    <div class="colors">
      <span data-hex="#4f46e5" data-name="primary">主色</span>
      <span data-hex="#1a1a1a" data-name="heading">标题色</span>
      <span data-hex="#374151" data-name="text">文字色</span>
      <span data-hex="#6b7280" data-name="muted">次要文字色</span>
      <span data-hex="#f5f5f5" data-name="background">背景色</span>
      <span data-hex="#ffffff" data-name="surface">卡片背景色</span>
      <span data-hex="#d1d5db" data-name="border">边框色</span>
    </div>
    <div class="typography">
      <span data-family="Segoe UI, sans-serif">主字体</span>
      <span data-sizes="14px,16px,20px,28px">字号</span>
      <span data-weights="400,500,600,700">字重</span>
      <span data-line-heights="1.5,1.75">行高</span>
    </div>
    <div class="spacing">
      <span data-margins="8px,20px,24px,32px">外边距</span>
      <span data-paddings="12px,16px,24px,48px">内边距</span>
    </div>
    <div class="borders">
      <span data-radius="8px,12px">圆角</span>
      <span data-width="1px">边框宽度</span>
    </div>
    <div class="effects">
      <span data-shadow="0 4px 6px rgba(0,0,0,0.05), 0 10px 15px rgba(0,0,0,0.1)">阴影</span>
    </div>
  </footer>
</div>
```

---

## 三、JSON 输出规范

### 3.1 顶层结构

```json
{
  "version": "1.1",
  "timestamp": "2024-01-01T12:00:00Z",
  "images": [],
  "videos": [],
  "audios": [],
  "errors": []
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| version | string | 规范版本 |
| timestamp | string | ISO 8601 格式时间戳 |
| images | array | 图片描述数组 |
| videos | array | 视频描述数组 |
| audios | array | 音频描述数组 |
| errors | array | 错误信息数组 |

### 3.2 媒体对象（通用）

```json
{
  "source": "/path/to/video.mp4",
  "detail_level": "high",
  "media_type": "video",
  "description": "…",
  "fps": 2.0,
  "media_resolution": "default"
}
```

| 字段 | 类型 | 适用类型 | 说明 |
|------|------|----------|------|
| source | string | 全部 | 素材来源（路径/URL/data URI） |
| detail_level | string | 全部 | low / medium / high |
| media_type | string | 全部 | image / video / audio |
| description | string | 全部 | 模型生成的结构化描述 |
| model | string | 全部 | 生成描述的模型名称（可追溯性） |
| quality | string | 全部（仅 openai provider 产出） | 可选: retried（拒答后重试成功）/ refused（仍拒答，内容不可信） |
| processing | object | image（仅 openai） | 长图切片标记: {method:"tiling", slices:N} |
| fallback | object | video（仅 openai） | 降级标记: {from,to,method,trigger?,limitation} |
| fps | float | video | 抽帧率 [0.1, 10] |
| media_resolution | string | video | default / max |
| format | string | audio | 音频文件 MIME 类型（如 audio/mp4、audio/mpeg） |
| metadata / structure / text_content / colors / typography / spacing / borders / effects | object | image | 见 3.3~3.11（图片专用） |

> **可复现性声明**：VLM 输出具有生成性，同一素材多次调用描述可能存在差异；`high` 精度旨在尽力还原，不保证像素级精确。模型可能偶发拒答（声称无法处理素材）——此时 `quality="refused"` 会被标记，调用方应视为不可信输出。

### 3.3 metadata 对象

```json
{
  "type": "screenshot",
  "resolution": {
    "width": 1920,
    "height": 1080
  },
  "color_scheme": "light",
  "file_size": 1024000,
  "format": "png"
}
```

**type 可选值**：
- `screenshot`: 截图
- `photo`: 照片
- `diagram`: 图表
- `chart`: 数据图表
- `icon`: 图标
- `illustration`: 插图
- `ui_design`: UI 设计稿
- `wireframe`: 线框图

### 3.4 structure 对象

```json
{
  "layout": "flexbox",
  "regions": [
    {
      "type": "navigation",
      "position": "top",
      "style": {},
      "children": []
    },
    {
      "type": "main",
      "position": "center",
      "style": {},
      "children": []
    }
  ]
}
```

**region.type 可选值**：
- `navigation`: 导航
- `header`: 页头
- `main`: 主内容
- `sidebar`: 侧边栏
- `footer`: 页脚
- `section`: 区域
- `article`: 文章
- `card`: 卡片
- `form`: 表单
- `modal`: 弹窗

### 3.5 元素对象

```json
{
  "type": "button",
  "text": "登录",
  "style": {
    "background": "#4f46e5",
    "color": "#ffffff",
    "padding": "12px 24px",
    "border_radius": "8px",
    "font_size": "16px",
    "font_weight": "600"
  },
  "attributes": {
    "placeholder": "",
    "disabled": false
  }
}
```

**element.type 可选值**：
- `heading`: 标题
- `paragraph`: 段落
- `button`: 按钮
- `input`: 输入框
- `select`: 下拉框
- `checkbox`: 复选框
- `radio`: 单选框
- `link`: 链接
- `image`: 图片
- `icon`: 图标
- `list`: 列表
- `table`: 表格
- `form`: 表单
- `text`: 文本

### 3.6 text_content 数组

```json
[
  {
    "text": "用户登录",
    "type": "heading",
    "level": 1,
    "position": {
      "x": 100,
      "y": 50,
      "width": 200,
      "height": 40
    }
  },
  {
    "text": "请输入用户名",
    "type": "placeholder",
    "position": {
      "x": 100,
      "y": 120,
      "width": 300,
      "height": 44
    }
  }
]
```

### 3.7 colors 对象

```json
{
  "primary": "#4f46e5",
  "secondary": "#6b7280",
  "background": "#f5f5f5",
  "surface": "#ffffff",
  "text": "#1a1a1a",
  "text_secondary": "#6b7280",
  "border": "#d1d5db",
  "error": "#ef4444",
  "success": "#10b981",
  "warning": "#f59e0b"
}
```

### 3.8 typography 对象

```json
{
  "font_family": ["Segoe UI", "sans-serif"],
  "font_sizes": ["14px", "16px", "20px", "28px"],
  "font_weights": [400, 500, 600, 700],
  "line_heights": [1.5, 1.75],
  "letter_spacings": ["-0.5px", "normal"]
}
```

### 3.9 spacing 对象

```json
{
  "margins": ["8px", "20px", "24px", "32px"],
  "paddings": ["12px", "16px", "24px", "48px"],
  "gaps": ["8px", "16px", "24px"]
}
```

### 3.10 borders 对象

```json
{
  "radius": ["8px", "12px"],
  "width": ["1px"],
  "style": ["solid"],
  "color": ["#d1d5db"]
}
```

### 3.11 effects 对象

```json
{
  "box_shadow": ["0 4px 6px rgba(0,0,0,0.05)", "0 10px 15px rgba(0,0,0,0.1)"],
  "opacity": [1],
  "transform": [],
  "transition": ["border-color 0.2s", "box-shadow 0.2s"]
}
```

### 3.12 完整示例

#### Low 精度

```json
{
  "version": "1.1",
  "timestamp": "2024-01-01T12:00:00Z",
  "images": [
    {
      "source": "/path/to/image.png",
      "detail_level": "low",
      "metadata": {
        "type": "screenshot"
      },
      "structure": {
        "regions": [
          {
            "type": "navigation",
            "description": "顶部导航栏，包含 Logo 和菜单"
          },
          {
            "type": "main",
            "description": "居中的登录表单"
          },
          {
            "type": "footer",
            "description": "底部版权信息"
          }
        ]
      },
      "text_content": [
        "用户登录",
        "用户名",
        "密码",
        "登录"
      ]
    }
  ],
  "videos": [],
  "audios": [],
  "errors": []
}
```

#### Medium 精度

```json
{
  "version": "1.1",
  "timestamp": "2024-01-01T12:00:00Z",
  "images": [
    {
      "source": "/path/to/image.png",
      "detail_level": "medium",
      "metadata": {
        "type": "screenshot",
        "resolution": {
          "width": 1920,
          "height": 1080
        },
        "color_scheme": "light"
      },
      "structure": {
        "layout": "flexbox",
        "regions": [
          {
            "type": "navigation",
            "position": "top",
            "style": {
              "background": "#333333",
              "color": "#ffffff",
              "height": "60px"
            },
            "children": [
              {
                "type": "list",
                "items": ["首页", "产品", "关于"]
              }
            ]
          },
          {
            "type": "main",
            "position": "center",
            "style": {
              "background": "#f5f5f5",
              "min_height": "calc(100vh - 120px)"
            },
            "children": [
              {
                "type": "card",
                "style": {
                  "background": "#ffffff",
                  "padding": "40px",
                  "border_radius": "8px",
                  "width": "400px"
                },
                "children": [
                  {
                    "type": "heading",
                    "level": 1,
                    "text": "用户登录"
                  },
                  {
                    "type": "form",
                    "children": [
                      {
                        "type": "input",
                        "input_type": "text",
                        "placeholder": "用户名"
                      },
                      {
                        "type": "input",
                        "input_type": "password",
                        "placeholder": "密码"
                      },
                      {
                        "type": "button",
                        "text": "登录"
                      }
                    ]
                  }
                ]
              }
            ]
          }
        ]
      },
      "text_content": [
        {
          "text": "首页",
          "type": "link"
        },
        {
          "text": "产品",
          "type": "link"
        },
        {
          "text": "关于",
          "type": "link"
        },
        {
          "text": "用户登录",
          "type": "heading"
        },
        {
          "text": "用户名",
          "type": "label"
        },
        {
          "text": "密码",
          "type": "label"
        },
        {
          "text": "登录",
          "type": "button"
        }
      ],
      "colors": {
        "primary": "#007bff",
        "background": "#f5f5f5",
        "surface": "#ffffff",
        "text": "#333333"
      }
    }
  ],
  "videos": [],
  "audios": [],
  "errors": []
}
```

#### High 精度

```json
{
  "version": "1.1",
  "timestamp": "2024-01-01T12:00:00Z",
  "images": [
    {
      "source": "/path/to/image.png",
      "detail_level": "high",
      "metadata": {
        "type": "screenshot",
        "resolution": {
          "width": 1920,
          "height": 1080
        },
        "color_scheme": "light",
        "file_size": 1024000,
        "format": "png"
      },
      "structure": {
        "layout": "flexbox",
        "regions": [
          {
            "type": "navigation",
            "position": "top",
            "style": {
              "background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
              "height": "60px",
              "display": "flex",
              "align_items": "center",
              "padding": "0 20px",
              "box_shadow": "0 2px 4px rgba(0,0,0,0.1)"
            },
            "children": [
              {
                "type": "text",
                "text": "Logo",
                "style": {
                  "font_size": "20px",
                  "font_weight": "700",
                  "color": "#ffffff"
                }
              },
              {
                "type": "list",
                "style": {
                  "display": "flex",
                  "gap": "24px",
                  "list_style": "none",
                  "margin_left": "auto"
                },
                "items": [
                  {
                    "text": "首页",
                    "style": {
                      "color": "#ffffff",
                      "font_size": "14px",
                      "font_weight": "500"
                    }
                  },
                  {
                    "text": "产品",
                    "style": {
                      "color": "#ffffff",
                      "font_size": "14px",
                      "font_weight": "500"
                    }
                  },
                  {
                    "text": "关于",
                    "style": {
                      "color": "#ffffff",
                      "font_size": "14px",
                      "font_weight": "500"
                    }
                  }
                ]
              }
            ]
          },
          {
            "type": "main",
            "position": "center",
            "style": {
              "display": "flex",
              "justify_content": "center",
              "align_items": "center",
              "min_height": "calc(100vh - 60px)",
              "background": "#f5f5f5",
              "padding": "40px"
            },
            "children": [
              {
                "type": "card",
                "style": {
                  "background": "#ffffff",
                  "border_radius": "12px",
                  "padding": "48px",
                  "width": "420px",
                  "box_shadow": "0 4px 6px rgba(0,0,0,0.05), 0 10px 15px rgba(0,0,0,0.1)"
                },
                "children": [
                  {
                    "type": "heading",
                    "level": 1,
                    "text": "用户登录",
                    "style": {
                      "font_size": "28px",
                      "font_weight": "700",
                      "color": "#1a1a1a",
                      "margin_bottom": "32px",
                      "text_align": "center",
                      "letter_spacing": "-0.5px"
                    }
                  },
                  {
                    "type": "form",
                    "children": [
                      {
                        "type": "form_group",
                        "style": {
                          "margin_bottom": "20px"
                        },
                        "children": [
                          {
                            "type": "label",
                            "text": "用户名",
                            "style": {
                              "display": "block",
                              "font_size": "14px",
                              "font_weight": "500",
                              "color": "#374151",
                              "margin_bottom": "8px"
                            }
                          },
                          {
                            "type": "input",
                            "input_type": "text",
                            "placeholder": "请输入用户名",
                            "style": {
                              "width": "100%",
                              "padding": "12px 16px",
                              "border": "1px solid #d1d5db",
                              "border_radius": "8px",
                              "font_size": "14px",
                              "color": "#1a1a1a",
                              "background": "#ffffff",
                              "box_sizing": "border-box"
                            }
                          }
                        ]
                      },
                      {
                        "type": "form_group",
                        "style": {
                          "margin_bottom": "24px"
                        },
                        "children": [
                          {
                            "type": "label",
                            "text": "密码",
                            "style": {
                              "display": "block",
                              "font_size": "14px",
                              "font_weight": "500",
                              "color": "#374151",
                              "margin_bottom": "8px"
                            }
                          },
                          {
                            "type": "input",
                            "input_type": "password",
                            "placeholder": "请输入密码",
                            "style": {
                              "width": "100%",
                              "padding": "12px 16px",
                              "border": "1px solid #d1d5db",
                              "border_radius": "8px",
                              "font_size": "14px",
                              "color": "#1a1a1a",
                              "background": "#ffffff",
                              "box_sizing": "border-box"
                            }
                          }
                        ]
                      },
                      {
                        "type": "button",
                        "text": "登录",
                        "style": {
                          "width": "100%",
                          "padding": "12px 24px",
                          "background": "#4f46e5",
                          "color": "#ffffff",
                          "border": "none",
                          "border_radius": "8px",
                          "font_size": "16px",
                          "font_weight": "600",
                          "cursor": "pointer",
                          "margin_top": "8px"
                        }
                      }
                    ]
                  },
                  {
                    "type": "text",
                    "text": "还没有账号？立即注册",
                    "style": {
                      "text_align": "center",
                      "font_size": "14px",
                      "color": "#6b7280",
                      "margin_top": "24px"
                    }
                  }
                ]
              }
            ]
          }
        ]
      },
      "text_content": [
        {
          "text": "Logo",
          "type": "text",
          "position": { "x": 20, "y": 20, "width": 60, "height": 24 }
        },
        {
          "text": "首页",
          "type": "link",
          "position": { "x": 1600, "y": 22, "width": 40, "height": 20 }
        },
        {
          "text": "产品",
          "type": "link",
          "position": { "x": 1660, "y": 22, "width": 40, "height": 20 }
        },
        {
          "text": "关于",
          "type": "link",
          "position": { "x": 1720, "y": 22, "width": 40, "height": 20 }
        },
        {
          "text": "用户登录",
          "type": "heading",
          "position": { "x": 750, "y": 300, "width": 420, "height": 36 }
        },
        {
          "text": "用户名",
          "type": "label",
          "position": { "x": 750, "y": 360, "width": 420, "height": 20 }
        },
        {
          "text": "请输入用户名",
          "type": "placeholder",
          "position": { "x": 750, "y": 388, "width": 420, "height": 48 }
        },
        {
          "text": "密码",
          "type": "label",
          "position": { "x": 750, "y": 456, "width": 420, "height": 20 }
        },
        {
          "text": "请输入密码",
          "type": "placeholder",
          "position": { "x": 750, "y": 484, "width": 420, "height": 48 }
        },
        {
          "text": "登录",
          "type": "button",
          "position": { "x": 750, "y": 560, "width": 420, "height": 48 }
        },
        {
          "text": "还没有账号？立即注册",
          "type": "text",
          "position": { "x": 750, "y": 632, "width": 420, "height": 20 }
        }
      ],
      "colors": {
        "primary": "#4f46e5",
        "secondary": "#6b7280",
        "background": "#f5f5f5",
        "surface": "#ffffff",
        "text": "#1a1a1a",
        "text_secondary": "#6b7280",
        "border": "#d1d5db"
      },
      "typography": {
        "font_family": ["Segoe UI", "sans-serif"],
        "font_sizes": ["14px", "16px", "20px", "28px"],
        "font_weights": [400, 500, 600, 700],
        "line_heights": [1.5, 1.75],
        "letter_spacings": ["-0.5px", "normal"]
      },
      "spacing": {
        "margins": ["8px", "20px", "24px", "32px"],
        "paddings": ["12px", "16px", "24px", "48px"],
        "gaps": ["24px"]
      },
      "borders": {
        "radius": ["8px", "12px"],
        "width": ["1px"],
        "style": ["solid"],
        "color": ["#d1d5db"]
      },
      "effects": {
        "box_shadow": [
          "0 2px 4px rgba(0,0,0,0.1)",
          "0 4px 6px rgba(0,0,0,0.05)",
          "0 10px 15px rgba(0,0,0,0.1)"
        ],
        "transition": ["border-color 0.2s", "box-shadow 0.2s"]
      }
    }
  ],
  "videos": [],
  "audios": [],
  "errors": []
}
```

---

## 四、错误对象

```json
{
  "source": "/path/to/image.png",
  "error_type": "file_not_found",
  "error_message": "文件不存在: /path/to/image.png",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

**error_type 可选值**：
- `file_not_found`: 文件不存在
- `invalid_url`: URL 无法访问
- `api_error`: API 调用失败
- `timeout`: 请求超时
- `recognition_failed`: 模型无法识别素材
- `invalid_format`: 不支持的素材格式
- `file_too_large`: 文件过大（含长图切片超上限）
- `model_no_capability`: 模型不支持该素材类型且无降级路径

---

## 五、Prompt 模板

### 5.1 Low 精度 Prompt

```
请用中文简要描述这张图片的主要内容。

要求：
1. 说明图片类型（截图、照片、图表等）
2. 描述主要内容区域和布局
3. 列出关键文本内容
4. 使用简洁的描述，不需要详细样式信息

请使用结构化的方式描述。
```

### 5.2 Medium 精度 Prompt

```
请用中文详细描述这张图片的结构。

要求：
1. 说明图片类型和整体布局
2. 描述各区域的元素类型和位置关系
3. 列出主要样式信息（背景色、文字色等）
4. 列出所有可见的文本内容
5. 使用结构化的描述方式

请使用结构化的描述方式。
```

### 5.3 High 精度 Prompt

```
请用中文精确描述这张图片的所有细节。

要求：
1. 说明图片类型、分辨率、色彩模式
2. 描述完整的元素层级结构
3. 列出精确的样式信息（字号、边距、圆角、阴影等）
4. 列出所有可见的文本内容
5. 描述交互元素（按钮、输入框等）的状态
6. 列出颜色、字体、间距的详细信息
7. 尽可能精确地描述所有视觉细节

请使用结构化的描述方式。
```

### 5.4 视频 Low 精度 Prompt

```
请用中文简要描述这个视频的主要内容。

要求：
1. 说明视频类型（演示视频、录屏、宣传片、监控录像等）
2. 概述视频的主题和主要场景
3. 按时间顺序列出关键事件或动作
4. 如有字幕或画面文本，列出关键文字
5. 使用简洁的结构化描述
```

### 5.5 视频 Medium 精度 Prompt

```
请用中文详细描述这个视频的内容结构。

要求：
1. 说明视频类型、时长、画面风格
2. 按时间线分段描述场景（每段注明起止时间、场景内容、人物/物体、动作）
3. 描述主要人物或物体的外观和位置变化
4. 列出所有可见的文本内容（字幕、标题、UI 文字等）
5. 描述音频特征（背景音乐、旁白、对话、音效）
6. 说明镜头语言（景别、角度、运动、转场）
7. 使用结构化描述方式
```

### 5.6 视频 High 精度 Prompt

```
请用中文精确描述这个视频的所有细节。

要求：
1. 说明视频类型、时长、分辨率、帧率、画面比例
2. 按时间线精确分段（起止时间精确到秒），描述每个片段的完整内容
3. 描述所有人物（外貌、衣着、表情、动作）和物体
4. 完整列出所有字幕、旁白、对话和画面文本
5. 描述镜头语言（景别、角度、运动、转场方式）
6. 描述画面风格（色调、光线、特效）
7. 描述音频细节（音轨内容、音量变化、背景声）
8. 尽可能精确地还原所有时序细节
```

### 5.7 音频 Low 精度 Prompt

```
请用中文简要描述这个音频的主要内容。

要求：
1. 说明音频类型（语音、音乐、播客、会议录音等）
2. 概述主题和要点
3. 如为语音，列出主要说话内容和结论
4. 使用简洁的结构化描述
```

### 5.8 音频 Medium 精度 Prompt

```
请用中文详细描述这个音频的内容。

要求：
1. 说明音频类型、时长
2. 如为语音：说明说话人数量、语言，按内容分段总结主题和要点
3. 如为音乐：描述风格、节奏、乐器、人声
4. 描述背景音、音效等环境信息
5. 列出关键信息（数字、名称、结论等）
6. 使用结构化描述方式
```

### 5.9 音频 High 精度 Prompt

```
请用中文精确描述这个音频的所有细节。

要求：
1. 说明音频类型、时长
2. 如为语音：区分说话人，尽量完整转录（逐字稿），标注语气和停顿，指出关键信息
3. 如为音乐：描述结构（前奏、主歌、副歌等）、乐器、节奏型
4. 描述所有可听到的声音元素及其大致出现时间
5. 尽可能精确地还原所有音频内容
```
