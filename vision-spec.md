# mm-sensor Description Specification

This document defines the HTML and JSON output format produced by the vision model, covering **images, videos, and audio** three asset types.

---

## 0. Asset types

| Asset type | Description | Output marker |
|------------|-------------|---------------|
| `image` | Images (screenshots, photos, diagrams, design mockups, etc.) | `data-media-type="image"` / `images` array |
| `video` | Videos (demos, screen recordings, promos, etc.) | `data-media-type="video"` / `videos` array |
| `audio` | Audio (speech, music, recordings, etc.) | `data-media-type="audio"` / `audios` array |

---

## 1. Detail levels

### 1.1 Low (overview)

**Purpose**: quickly understand the main content of an image

**Included**:
- Image type (screenshot, photo, diagram, icon, etc.)
- Main content area division
- Key text content
- Overall layout type

**Not included**:
- Precise styles
- Detailed positions
- Full text

### 1.2 Medium (structure)

**Purpose**: understand the page structure and element relationships

**Included**:
- Image type and overall layout
- Element types of each region
- Positional relationships between elements
- Main styles (background color, text color)
- All visible text

**Not included**:
- Exact pixel values
- Complex style details

### 1.3 High (detailed)

**Purpose**: precisely reproduce the design

**Included**:
- Complete element hierarchy
- Precise styles (font size, margins, border radius, shadows)
- All visible text
- Interactive element states
- Color, font, and spacing details
- Resolution and color scheme

---

## 2. HTML output specification

### 2.1 Basic structure

```html
<div class="vision-description" 
     data-media-type="image"
     data-detail="high"
     data-source="/path/to/image.png"
     data-timestamp="2024-01-01T12:00:00Z">
  
  <header class="image-metadata">
    <!-- metadata -->
  </header>
  
  <main class="content-structure">
    <!-- content structure -->
  </main>
  
  <footer class="visual-details">
    <!-- visual details -->
  </footer>
</div>
```

`data-media-type` values: `image` (default, backward compatible), `video`, `audio`.
Other optional attributes: `data-model` (model name), `data-quality` (retried/refused), `data-processing` (tiling), `data-fallback` (video-to-image, etc.).
Fallback/quality warnings are placed in `<aside class="fallback-warning">` / `<aside class="quality-warning">` blocks before `<main>`; callers should read the warnings first.
Video content structure is usually segmented along a timeline; audio content structure is segmented by speaker/topic.

### 2.2 Metadata (header)

```html
<header class="image-metadata">
  <span class="image-type" data-value="screenshot">Screenshot</span>
  <span class="resolution" data-width="1920" data-height="1080">1920x1080</span>
  <span class="color-scheme" data-value="light">Light mode</span>
  <span class="file-size" data-bytes="1024000">1.0 MB</span>
</header>
```

**Field description**:

| Field | Description | Values |
|-------|-------------|--------|
| image-type | Image type | screenshot, photo, diagram, chart, icon, illustration |
| resolution | Resolution | WxH format |
| color-scheme | Color scheme | light, dark, mixed |
| file-size | File size | auto-formatted |

### 2.3 Content structure (main)

#### Layout containers

```html
<main class="content-structure">
  <!-- navigation region -->
  <nav data-position="top" data-style="...">
    <ul>
      <li>Menu item</li>
    </ul>
  </nav>
  
  <!-- main content region -->
  <section data-layout="grid" data-columns="2" data-style="...">
    <article class="card" data-style="...">
      <h2>Title</h2>
      <p>Content</p>
    </article>
  </section>
  
  <!-- sidebar -->
  <aside data-position="right" data-style="...">
    <!-- sidebar content -->
  </aside>
  
  <!-- bottom region -->
  <footer data-position="bottom" data-style="...">
    <!-- bottom content -->
  </footer>
</main>
```

**Layout attributes**:

| Attribute | Description | Values |
|-----------|-------------|--------|
| data-layout | Layout method | grid, flexbox, block, absolute |
| data-columns | Column count | 1, 2, 3, ... |
| data-position | Position | top, bottom, left, right, center |

#### Common elements

**Form elements**:
```html
<form>
  <div class="form-group">
    <label data-style="font-size: 14px; color: #666;">Username</label>
    <input type="text" 
           placeholder="Enter username" 
           data-style="border: 1px solid #ccc; padding: 8px;"/>
  </div>
  <button data-style="background: #007bff; color: white; padding: 10px 20px;">
    Log In
  </button>
</form>
```

**Card elements**:
```html
<article class="card" data-style="background: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
  <img src="..." alt="..." data-style="width: 100%; height: 200px; object-fit: cover;"/>
  <div class="card-body">
    <h3 data-style="font-size: 18px; font-weight: 600;">Card title</h3>
    <p data-style="font-size: 14px; color: #666;">Card content</p>
  </div>
</article>
```

**List elements**:
```html
<ul data-style="list-style: none; padding: 0;">
  <li data-style="padding: 10px; border-bottom: 1px solid #eee;">List item 1</li>
  <li data-style="padding: 10px; border-bottom: 1px solid #eee;">List item 2</li>
</ul>
```

**Table elements**:
```html
<table data-style="width: 100%; border-collapse: collapse;">
  <thead>
    <tr data-style="background: #f5f5f5;">
      <th data-style="padding: 12px; text-align: left;">Header 1</th>
      <th data-style="padding: 12px; text-align: left;">Header 2</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td data-style="padding: 12px; border-bottom: 1px solid #eee;">Content 1</td>
      <td data-style="padding: 12px; border-bottom: 1px solid #eee;">Content 2</td>
    </tr>
  </tbody>
</table>
```

### 2.4 Visual details (footer)

```html
<footer class="visual-details">
  <!-- color information -->
  <div class="colors">
    <span class="primary-color" data-hex="#007bff" data-name="primary">Primary</span>
    <span class="secondary-color" data-hex="#6c757d" data-name="secondary">Secondary</span>
    <span class="background-color" data-hex="#f5f5f5" data-name="background">Background</span>
    <span class="text-color" data-hex="#333333" data-name="text">Text</span>
  </div>
  
  <!-- font information -->
  <div class="typography">
    <span class="font-family" data-value="Segoe UI, sans-serif">Primary font</span>
    <span class="font-sizes" data-values="12px,14px,16px,24px">Font sizes</span>
    <span class="font-weights" data-values="400,500,600,700">Font weights</span>
  </div>
  
  <!-- spacing information -->
  <div class="spacing">
    <span class="margins" data-values="8px,16px,24px">Margins</span>
    <span class="paddings" data-values="8px,12px,16px,24px">Paddings</span>
    <span class="gaps" data-values="8px,16px">Gaps</span>
  </div>
  
  <!-- border-radius information -->
  <div class="borders">
    <span class="border-radius" data-values="4px,8px,12px,50%">Border radius</span>
    <span class="border-width" data-values="1px,2px">Border width</span>
  </div>
  
  <!-- shadow information -->
  <div class="effects">
    <span class="box-shadow" data-value="0 2px 4px rgba(0,0,0,0.1)">Shadow</span>
    <span class="opacity" data-values="0.5,0.8,1">Opacity</span>
  </div>
</footer>
```

### 2.5 Complete examples

#### Low detail

```html
<div class="vision-description" data-detail="low" data-source="/path/to/image.png">
  <header class="image-metadata">
    <span class="image-type">Screenshot</span>
    <span class="context">Login page</span>
  </header>
  <main class="content-structure">
    <section data-region="header">Top navigation bar with logo and menu</section>
    <section data-region="main">Centered login form with username and password inputs</section>
    <section data-region="footer">Footer copyright information</section>
  </main>
</div>
```

#### Medium detail

```html
<div class="vision-description" data-detail="medium" data-source="/path/to/image.png">
  <header class="image-metadata">
    <span class="image-type">Screenshot</span>
    <span class="resolution">1920x1080</span>
    <span class="color-scheme">Light mode</span>
  </header>
  <main class="content-structure">
    <nav data-position="top" data-style="background: #333; color: white; height: 60px;">
      <ul style="display: flex; gap: 20px;">
        <li>Home</li>
        <li>Products</li>
        <li>About</li>
      </ul>
    </nav>
    <section data-layout="centered" data-style="min-height: calc(100vh - 120px); background: #f5f5f5;">
      <div data-style="background: white; padding: 40px; border-radius: 8px; width: 400px;">
        <h1 data-style="font-size: 24px; text-align: center;">User Login</h1>
        <form>
          <input type="text" placeholder="Username" data-style="border: 1px solid #ccc; padding: 10px;"/>
          <input type="password" placeholder="Password" data-style="border: 1px solid #ccc; padding: 10px;"/>
          <button data-style="background: #007bff; color: white; padding: 10px; width: 100%;">Log In</button>
        </form>
      </div>
    </section>
  </main>
</div>
```

#### High detail

```html
<div class="vision-description" data-detail="high" data-source="/path/to/image.png">
  <header class="image-metadata">
    <span class="image-type">Screenshot</span>
    <span class="resolution" data-width="1920" data-height="1080">1920x1080</span>
    <span class="color-scheme">Light mode</span>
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
        <li data-style="color: white; font-size: 14px; font-weight: 500; cursor: pointer;">Home</li>
        <li data-style="color: white; font-size: 14px; font-weight: 500; cursor: pointer;">Products</li>
        <li data-style="color: white; font-size: 14px; font-weight: 500; cursor: pointer;">About</li>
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
                        letter-spacing: -0.5px;">User Login</h1>
        <form>
          <div data-style="margin-bottom: 20px;">
            <label data-style="display: block; 
                               font-size: 14px; 
                               font-weight: 500;
                               color: #374151; 
                               margin-bottom: 8px;">Username</label>
            <input type="text" 
                   placeholder="Enter username" 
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
                               margin-bottom: 8px;">Password</label>
            <input type="password" 
                   placeholder="Enter password" 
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
                              margin-top: 8px;">Log In</button>
        </form>
        <p data-style="text-align: center; 
                       font-size: 14px; 
                       color: #6b7280; 
                       margin-top: 24px;">
          No account yet? <a data-style="color: #4f46e5; text-decoration: none; font-weight: 500;">Sign up now</a>
        </p>
      </div>
    </section>
  </main>
  <footer class="visual-details">
    <div class="colors">
      <span data-hex="#4f46e5" data-name="primary">Primary</span>
      <span data-hex="#1a1a1a" data-name="heading">Heading</span>
      <span data-hex="#374151" data-name="text">Text</span>
      <span data-hex="#6b7280" data-name="muted">Muted text</span>
      <span data-hex="#f5f5f5" data-name="background">Background</span>
      <span data-hex="#ffffff" data-name="surface">Card background</span>
      <span data-hex="#d1d5db" data-name="border">Border</span>
    </div>
    <div class="typography">
      <span data-family="Segoe UI, sans-serif">Primary font</span>
      <span data-sizes="14px,16px,20px,28px">Font sizes</span>
      <span data-weights="400,500,600,700">Font weights</span>
      <span data-line-heights="1.5,1.75">Line heights</span>
    </div>
    <div class="spacing">
      <span data-margins="8px,20px,24px,32px">Margins</span>
      <span data-paddings="12px,16px,24px,48px">Paddings</span>
    </div>
    <div class="borders">
      <span data-radius="8px,12px">Border radius</span>
      <span data-width="1px">Border width</span>
    </div>
    <div class="effects">
      <span data-shadow="0 4px 6px rgba(0,0,0,0.05), 0 10px 15px rgba(0,0,0,0.1)">Shadow</span>
    </div>
  </footer>
</div>
```

---

## 3. JSON output specification

### 3.1 Top-level structure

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

| Field | Type | Description |
|-------|------|-------------|
| version | string | Specification version |
| timestamp | string | ISO 8601 timestamp |
| images | array | Image description array |
| videos | array | Video description array |
| audios | array | Audio description array |
| errors | array | Error information array |

### 3.2 Media object (common)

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

| Field | Type | Applies to | Description |
|-------|------|------------|-------------|
| source | string | all | Asset source (path/URL/data URI) |
| detail_level | string | all | low / medium / high |
| media_type | string | all | image / video / audio |
| description | string | all | Structured description generated by the model |
| model | string | all | Name of the model that generated the description (traceability) |
| quality | string | all (only produced by the openai provider) | Optional: retried (retry succeeded after refusal) / refused (still refused; content untrustworthy) |
| processing | object | image (openai only) | Long-image tiling marker: {method:"tiling", slices:N} |
| fallback | object | video (openai only) | Fallback marker: {from,to,method,trigger?,limitation} |
| fps | float | video | Frame rate [0.1, 10] |
| media_resolution | string | video | default / max |
| format | string | audio | Audio file MIME type (e.g., audio/mp4, audio/mpeg) |
| metadata / structure / text_content / colors / typography / spacing / borders / effects | object | image | See 3.3~3.11 (image-specific) |

> **Reproducibility statement**: VLM output is generative — repeated calls on the same asset may differ. `high` detail aims for best-effort fidelity, not pixel-perfect accuracy. Models may occasionally refuse (claiming they cannot process the asset) — in that case `quality="refused"` is marked and callers should treat the output as untrustworthy.

### 3.3 metadata object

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

**type values**:
- `screenshot`: screenshot
- `photo`: photo
- `diagram`: diagram
- `chart`: data chart
- `icon`: icon
- `illustration`: illustration
- `ui_design`: UI design mockup
- `wireframe`: wireframe

### 3.4 structure object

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

**region.type values**:
- `navigation`: navigation
- `header`: page header
- `main`: main content
- `sidebar`: sidebar
- `footer`: page footer
- `section`: section
- `article`: article
- `card`: card
- `form`: form
- `modal`: modal

### 3.5 Element object

```json
{
  "type": "button",
  "text": "Log In",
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

**element.type values**:
- `heading`: heading
- `paragraph`: paragraph
- `button`: button
- `input`: input
- `select`: select
- `checkbox`: checkbox
- `radio`: radio
- `link`: link
- `image`: image
- `icon`: icon
- `list`: list
- `table`: table
- `form`: form
- `text`: text

### 3.6 text_content array

```json
[
  {
    "text": "User Login",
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
    "text": "Enter username",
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

### 3.7 colors object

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

### 3.8 typography object

```json
{
  "font_family": ["Segoe UI", "sans-serif"],
  "font_sizes": ["14px", "16px", "20px", "28px"],
  "font_weights": [400, 500, 600, 700],
  "line_heights": [1.5, 1.75],
  "letter_spacings": ["-0.5px", "normal"]
}
```

### 3.9 spacing object

```json
{
  "margins": ["8px", "20px", "24px", "32px"],
  "paddings": ["12px", "16px", "24px", "48px"],
  "gaps": ["8px", "16px", "24px"]
}
```

### 3.10 borders object

```json
{
  "radius": ["8px", "12px"],
  "width": ["1px"],
  "style": ["solid"],
  "color": ["#d1d5db"]
}
```

### 3.11 effects object

```json
{
  "box_shadow": ["0 4px 6px rgba(0,0,0,0.05)", "0 10px 15px rgba(0,0,0,0.1)"],
  "opacity": [1],
  "transform": [],
  "transition": ["border-color 0.2s", "box-shadow 0.2s"]
}
```

### 3.12 Complete examples

#### Low detail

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
            "description": "Top navigation bar with logo and menu"
          },
          {
            "type": "main",
            "description": "Centered login form"
          },
          {
            "type": "footer",
            "description": "Footer copyright information"
          }
        ]
      },
      "text_content": [
        "User Login",
        "Username",
        "Password",
        "Log In"
      ]
    }
  ],
  "videos": [],
  "audios": [],
  "errors": []
}
```

#### Medium detail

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
                "items": ["Home", "Products", "About"]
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
                    "text": "User Login"
                  },
                  {
                    "type": "form",
                    "children": [
                      {
                        "type": "input",
                        "input_type": "text",
                        "placeholder": "Username"
                      },
                      {
                        "type": "input",
                        "input_type": "password",
                        "placeholder": "Password"
                      },
                      {
                        "type": "button",
                        "text": "Log In"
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
          "text": "Home",
          "type": "link"
        },
        {
          "text": "Products",
          "type": "link"
        },
        {
          "text": "About",
          "type": "link"
        },
        {
          "text": "User Login",
          "type": "heading"
        },
        {
          "text": "Username",
          "type": "label"
        },
        {
          "text": "Password",
          "type": "label"
        },
        {
          "text": "Log In",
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

#### High detail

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
                    "text": "Home",
                    "style": {
                      "color": "#ffffff",
                      "font_size": "14px",
                      "font_weight": "500"
                    }
                  },
                  {
                    "text": "Products",
                    "style": {
                      "color": "#ffffff",
                      "font_size": "14px",
                      "font_weight": "500"
                    }
                  },
                  {
                    "text": "About",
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
                    "text": "User Login",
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
                            "text": "Username",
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
                            "placeholder": "Enter username",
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
                            "text": "Password",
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
                            "placeholder": "Enter password",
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
                        "text": "Log In",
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
                    "text": "No account yet? Sign up now",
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
          "text": "Home",
          "type": "link",
          "position": { "x": 1600, "y": 22, "width": 40, "height": 20 }
        },
        {
          "text": "Products",
          "type": "link",
          "position": { "x": 1660, "y": 22, "width": 40, "height": 20 }
        },
        {
          "text": "About",
          "type": "link",
          "position": { "x": 1720, "y": 22, "width": 40, "height": 20 }
        },
        {
          "text": "User Login",
          "type": "heading",
          "position": { "x": 750, "y": 300, "width": 420, "height": 36 }
        },
        {
          "text": "Username",
          "type": "label",
          "position": { "x": 750, "y": 360, "width": 420, "height": 20 }
        },
        {
          "text": "Enter username",
          "type": "placeholder",
          "position": { "x": 750, "y": 388, "width": 420, "height": 48 }
        },
        {
          "text": "Password",
          "type": "label",
          "position": { "x": 750, "y": 456, "width": 420, "height": 20 }
        },
        {
          "text": "Enter password",
          "type": "placeholder",
          "position": { "x": 750, "y": 484, "width": 420, "height": 48 }
        },
        {
          "text": "Log In",
          "type": "button",
          "position": { "x": 750, "y": 560, "width": 420, "height": 48 }
        },
        {
          "text": "No account yet? Sign up now",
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

## 4. Error object

```json
{
  "source": "/path/to/image.png",
  "error_type": "file_not_found",
  "error_message": "File not found: /path/to/image.png",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

**error_type values**:
- `file_not_found`: file does not exist
- `invalid_url`: URL not reachable
- `api_error`: API call failed
- `timeout`: request timed out
- `recognition_failed`: model could not recognize the asset
- `invalid_format`: unsupported asset format
- `file_too_large`: file too large (including long-image tiling over the limit)
- `model_no_capability`: model does not support this media type and there is no fallback path

---

## 5. Prompt templates

> The prompts below are exactly what vision.py sends to the model. They instruct the model to produce **English** descriptions. Text content itself (UI labels, subtitles, dialogue) is always extracted verbatim in its original language.

### 5.1 Low detail — image

```
Describe the main content of this image briefly in English.

Requirements:
1. State the image type (screenshot, photo, diagram, etc.)
2. Describe the main content areas and layout
3. List key text content
4. Use a concise description; no detailed style information needed

Use a structured description.
```

### 5.2 Medium detail — image

```
Describe the structure of this image in detail in English.

Requirements:
1. State the image type and overall layout
2. Describe the element types and positional relationships of each area
3. List the main style information (background color, text color, etc.)
4. List all visible text content
5. Use a structured description

Use a structured description.
```

### 5.3 High detail — image

```
Describe all details of this image precisely in English.

Requirements:
1. State the image type, resolution, and color scheme
2. Describe the complete element hierarchy
3. List precise style information (font size, margins, border radius, shadows, etc.)
4. List all visible text content
5. Describe the state of interactive elements (buttons, inputs, etc.)
6. List detailed color, font, and spacing information
7. Describe all visual details as precisely as possible

Use a structured description.
```

### 5.4 Video — low detail

```
Describe this video briefly in English.

Requirements:
1. State the video type (demo, screen recording, promo, surveillance footage, etc.)
2. Summarize the topic and main scenes
3. List key events or actions in chronological order
4. If subtitles or on-screen text exist, list the key text
5. Use a concise structured description
```

### 5.5 Video — medium detail

```
Describe the content structure of this video in detail in English.

Requirements:
1. State the video type, duration, and visual style
2. Segment the scenes along a timeline (note start/end time, scene content, people/objects, actions for each segment)
3. Describe the appearance and position changes of main people or objects
4. List all visible text content (subtitles, titles, UI text, etc.)
5. Describe audio characteristics (background music, narration, dialogue, sound effects)
6. Explain the cinematography (shot size, angle, movement, transitions)
7. Use a structured description
```

### 5.6 Video — high detail

```
Describe all details of this video precisely in English.

Requirements:
1. State the video type, duration, resolution, frame rate, and aspect ratio
2. Segment precisely along the timeline (start/end to the second) and describe the full content of each segment
3. Describe all people (appearance, clothing, expressions, actions) and objects
4. List all subtitles, narration, dialogue, and on-screen text in full
5. Describe the cinematography (shot size, angle, movement, transitions)
6. Describe the visual style (color grading, lighting, effects)
7. Describe audio details (track content, volume changes, background sounds)
8. Reproduce all temporal details as precisely as possible
```

### 5.7 Audio — low detail

```
Describe this audio briefly in English.

Requirements:
1. State the audio type (speech, music, podcast, meeting recording, etc.)
2. Summarize the topic and key points
3. If it is speech, list the main spoken content and conclusions
4. Use a concise structured description
```

### 5.8 Audio — medium detail

```
Describe the content of this audio in detail in English.

Requirements:
1. State the audio type and duration
2. If speech: state the number of speakers and language, then summarize topics and key points by segment
3. If music: describe the style, rhythm, instruments, and vocals
4. Describe background sounds, sound effects, and other ambient information
5. List key information (numbers, names, conclusions, etc.)
6. Use a structured description
```

### 5.9 Audio — high detail

```
Describe all details of this audio precisely in English.

Requirements:
1. State the audio type and duration
2. If speech: distinguish speakers, transcribe as completely as possible (verbatim), note tone and pauses, and point out key information
3. If music: describe the structure (intro, verse, chorus, etc.), instruments, and rhythm patterns
4. Describe all audible sound elements and their approximate timing
5. Reproduce all audio content as precisely as possible
```
