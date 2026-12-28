<p align="center">
  <img src="mark/svg/os-mark-adaptive.svg" alt="OS Optics / OpenSci Logo" width="96">
</p>

<h1 align="center">os-optics-logo</h1>

<p align="center">
  <strong>OS Optics / OpenSci 官方品牌 Logo 公共素材库（暂定主标 #06 · 双束准直光环）</strong><br>
  Official public brand mark, icon, lockup, social banner &amp; hardware laser-etch asset kit for the OpenSci / OS Optics ecosystem.
</p>

<p align="center">
  <a href="https://opensci-optics.com/">Website</a> ·
  <a href="https://github.com/JunLin615/os-optics">os-optics</a> ·
  <a href="https://github.com/JunLin615/os-optics-kit">os-optics-kit</a> ·
  <a href="https://github.com/JunLin615/os-optics-lens">os-optics-lens</a> ·
  <a href="manifest.json">manifest.json</a>
</p>

---

## 设计说明 / About the Mark

- **当前状态**：暂定方案 `#06`（代号 `NEW-4` · **双束准直光环 / Collimated Dual-Ray Aperture**）。
- **核心构造**：上下对称开放圆弧构筑光学光阑，中央两条水平错位准直光束交错推进——隐喻光学物理中的**斯涅耳横向光束位移**与**开源软件设计 → 真实硬件交付**的两段精密接力闭环。
- **工程特性**：`mark/` 与 `hardware/` 下的 SVG 均已展平。Favicon 和组合标志 SVG 使用 `transform` 定位图形。单色几何矢量支持 `16px` Favicon、浅/暗色模式自适应、以及黑色阳极氧化铝光机件单色激光镭雕。

---

## 快速预览 / Quick Preview

| 浅色主标（Light） | 暗色反白（Dark） | 工程蓝（Brand Blue） | 暗底 App 图标 |
| :---: | :---: | :---: | :---: |
| <img src="mark/png/solid-white/os-mark-on-white-256.png" width="96" alt="Black on White"> | <img src="mark/png/solid-dark/os-mark-on-dark-256.png" width="96" alt="White on Dark"> | <img src="mark/svg/os-mark-brand-blue.svg" width="84" alt="Brand Blue"> | <img src="icons/app-icon-dark-1024x1024.png" width="96" alt="Dark App Icon"> |

### 横版字标组合 / Horizontal Lockups

<p>
  <img src="lockups/png/os-optics-horizontal-black-transparent-2400w.png" height="52" alt="OS Optics Horizontal Lockup">&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="lockups/png/opensci-horizontal-black-transparent-2400w.png" height="52" alt="OpenSci Horizontal Lockup">&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="lockups/png/kaifang-guangxue-horizontal-black-transparent-2400w.png" height="52" alt="开放光学 横版字标">
</p>

### 社交预览图 / Social Preview (`1280×640`)

| Light | Dark |
| :---: | :---: |
| <img src="social/github-social-preview-1280x640-light.png" width="420" alt="GitHub Social Preview Light"> | <img src="social/github-social-preview-1280x640-dark.png" width="420" alt="GitHub Social Preview Dark"> |

---

## 目录索引 / Directory Structure

| 目录 | 包含内容 | 适用场景 |
| :--- | :--- | :--- |
| [`mark/svg/`](mark/svg/) | `black` / `white` / `ink` (`#0F172A`) / `brand-blue` (`#2F66E6`) / `currentColor` / **`adaptive`**（随系统浅暗色自动切换） | 官网、GitHub README、React/Astro 组件、PPT 矢量插入 |
| [`mark/png/`](mark/png/) | `transparent/`（64px–2048px 黑/白/工程蓝透明底）、`solid-white/`、`solid-dark/` | 公众号、知乎、小红书、文档配图、免抠贴图 |
| [`icons/`](icons/) | `favicon.svg`、`favicon-dark.svg`、`favicon.ico`（16–256 多分辨率）、`apple-touch-icon-180x180.png`、PWA `192/512`、App 图标与各平台 `1024×1024` 浅/暗色头像 | 网站图标、桌面中台 App、GitHub/知乎/B站/小红书/X 头像 |
| [`lockups/`](lockups/) | `OS Optics`、`OpenSci`、`开放光学` 横版与竖版字标组合（SVG + `2400w`/`1600w` 透明高清 PNG） | 官网导航、路演 PPT、海报页眉页脚、对外文档 |
| [`social/`](social/) | GitHub `1280×640` 仓库封面、OG `1200×630` 分享图、浅/暗底半透明角标水印（`1024w`） | GitHub Repo Settings、X/微信分享卡片、3D 渲染与分析图角标 |
| [`hardware/`](hardware/) | `os-mark-laser-etch-fill.svg`、`os-mark-laser-etch-outline.svg`（0.4pt 轮廓线）、`300 DPI` 纯黑白商标图样 | 铝制光机镜架激光镭雕、丝印、CAD 导入、第 9/42 类商标检索与申报 |
| [`manifest.json`](manifest.json) | 全部资产的机读索引（含路径、尺寸、用途与 Raw 直链） | 供 AI 智能体与自动化脚本直接检索调用 |

---

## 跨仓库 / 智能体直接引用示例

### GitHub README（浅/暗色自动适配）

```html
<p align="center">
  <a href="https://opensci-optics.com/">
    <img src="https://raw.githubusercontent.com/JunLin615/os-optics-logo/main/mark/svg/os-mark-adaptive.svg" alt="OS Optics" width="84">
  </a>
</p>
```

### 品牌基础色值（对齐 `opensci-optics.com`）

| Token | Hex | 说明 |
| :--- | :--- | :--- |
| Pure Black | `#000000` | 单色印刷、商标申报、极简主标 |
| Dark Surface | `#09090B` | 暗色 App 图标、暗黑模式画布底色 |
| Ink 900 | `#0F172A` | 官网正文与导航深石板灰 |
| Brand Blue 600 | `#2F66E6` | 官网精密工程蓝点缀色 |
| Pure White | `#FFFFFF` | 纯白底 / 暗色反白主标 |

---

## 本地重生成

所有资产均由 [`scripts/build_assets.py`](scripts/build_assets.py) 确定性生成（依赖 `Pillow`）：

```bash
python scripts/build_assets.py  # Windows 仅有 py 启动器时用 py -3 scripts/build_assets.py
```

修改素材前请先阅读 / Before changing assets, read [CONTRIBUTING.md](CONTRIBUTING.md)（本地检查与 CI 约定 / local checks and CI policy）。
