"""
Reproducible build script for OS Optics / OpenSci Brand Logo Asset Kit (Provisional Mark #06 / NEW-4).
Generates transform-free SVGs, high-DPI transparent & solid PNGs, multi-res ICO favicons,
app/social icons, CN/EN lockups, GitHub/OG social banners, watermarks, hardware laser-etch SVGs,
CNIPA trademark 300-DPI PNGs, and a machine-readable manifest.json.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RAW_BASE = "https://raw.githubusercontent.com/JunLin615/os-optics-logo/main"

# Exact transform-free master geometry of Mark #06 (NEW-4: Collimated Dual-Ray Aperture)
# ViewBox: 0 0 100 100 (centered at 50,50; clean optical bounds x:[10..90], y:[9..91])
PATHS_FLAT = [
    "M 87.957 34.5 A 41 41 0 0 0 12.043 34.5 L 22.004 34.5 A 32 32 0 0 1 77.996 34.5 Z",
    "M 12.043 65.5 A 41 41 0 0 0 87.957 65.5 L 77.996 65.5 A 32 32 0 0 1 22.004 65.5 Z",
    "M 10 40.25 H 62 V 47.75 H 10 Z",
    "M 38 52.25 H 90 V 59.75 H 38 Z",
]

FONT_DIR = Path(r"C:\Windows\Fonts")
F_CN_BOLD = str(FONT_DIR / "msyhbd.ttc")
F_CN_REG = str(FONT_DIR / "msyh.ttc")
F_EN_BOLD = str(FONT_DIR / "segoeuib.ttf") if (FONT_DIR / "segoeuib.ttf").exists() else F_CN_BOLD
F_EN_REG = str(FONT_DIR / "segoeui.ttf") if (FONT_DIR / "segoeui.ttf").exists() else F_CN_REG
F_MONO = str(FONT_DIR / "consola.ttf") if (FONT_DIR / "consola.ttf").exists() else F_EN_REG

MANIFEST_ENTRIES: list[dict] = []


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def register(rel_path: str, category: str, fmt: str, variant: str, usage: str, width: int | None = None, height: int | None = None):
    rel_posix = rel_path.replace("\\", "/")
    entry = {
        "path": rel_posix,
        "raw_url": f"{RAW_BASE}/{rel_posix}",
        "category": category,
        "format": fmt,
        "variant": variant,
        "usage": usage,
    }
    if width and height:
        entry["width"] = width
        entry["height"] = height
    MANIFEST_ENTRIES.append(entry)


def write_text(rel_path: str, content: str, category: str, fmt: str, variant: str, usage: str):
    p = ROOT / rel_path
    ensure_dir(p.parent)
    p.write_text(content.rstrip() + "\n", encoding="utf-8", newline="\n")
    register(rel_path, category, fmt, variant, usage)


def save_png(img: Image.Image, rel_path: str, category: str, variant: str, usage: str, dpi: tuple[int, int] | None = None):
    p = ROOT / rel_path
    ensure_dir(p.parent)
    kwargs = {"optimize": True}
    if dpi:
        kwargs["dpi"] = dpi
    img.save(p, "PNG", **kwargs)
    register(rel_path, category, "png", variant, usage, img.width, img.height)


# ------------------------------------------------------------
# Exact Pure-Vector RGBA Rasterizer (4x supersampled)
# ------------------------------------------------------------
def svg_arc_to_pts(x0, y0, rx, ry, large_arc, sweep, x1, y1, steps=96):
    r = rx
    dx = (x1 - x0) / 2.0
    dy = (y1 - y0) / 2.0
    d2 = dx * dx + dy * dy
    if d2 == 0:
        return [(x1, y1)]
    r = max(r, math.sqrt(d2))
    h = math.sqrt(max(0.0, r * r - d2))
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    ux, uy = -dy / math.sqrt(d2), dx / math.sqrt(d2)
    sign = 1.0 if (large_arc != sweep) else -1.0
    cx = mx + sign * h * ux
    cy = my + sign * h * uy
    a0 = math.atan2(y0 - cy, x0 - cx)
    a1 = math.atan2(y1 - cy, x1 - cx)
    da = a1 - a0
    if sweep == 1 and da < 0:
        da += 2 * math.pi
    elif sweep == 0 and da > 0:
        da -= 2 * math.pi
    return [(cx + r * math.cos(a0 + da * i / steps), cy + r * math.sin(a0 + da * i / steps)) for i in range(1, steps + 1)]


def parse_path_pts(d: str):
    tokens = re.findall(r"[MLHVAZ]|-?\d+(?:\.\d+)?", d)
    pts = []
    i = 0
    cmd = None
    cx, cy = 0.0, 0.0
    sx, sy = 0.0, 0.0
    while i < len(tokens):
        if tokens[i] in "MLHVAZ":
            cmd = tokens[i]
            i += 1
            if cmd == "Z":
                pts.append((sx, sy))
                cx, cy = sx, sy
                continue
        if cmd == "M":
            cx, cy = float(tokens[i]), float(tokens[i + 1])
            sx, sy = cx, cy
            pts.append((cx, cy))
            i += 2
            cmd = "L"
        elif cmd == "L":
            cx, cy = float(tokens[i]), float(tokens[i + 1])
            pts.append((cx, cy))
            i += 2
        elif cmd == "H":
            cx = float(tokens[i])
            pts.append((cx, cy))
            i += 1
        elif cmd == "V":
            cy = float(tokens[i])
            pts.append((cx, cy))
            i += 1
        elif cmd == "A":
            rx, ry, _rot, la, sw, x1, y1 = map(float, tokens[i : i + 7])
            i += 7
            pts.extend(svg_arc_to_pts(cx, cy, rx, ry, int(la), int(sw), x1, y1))
            cx, cy = x1, y1
    return pts


FLAT_POLYS = [parse_path_pts(p) for p in PATHS_FLAT]


def render_mark_rgba(size: int, color=(0, 0, 0, 255), padding_ratio: float = 0.0) -> Image.Image:
    """Render Mark #06 on transparent RGBA canvas of size x size."""
    ss = 4 if size <= 512 else (3 if size <= 1024 else 2)
    S = size * ss
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pad = S * padding_ratio
    inner = S - 2 * pad
    scale = inner / 100.0
    for poly in FLAT_POLYS:
        draw.polygon([(pad + x * scale, pad + y * scale) for x, y in poly], fill=color)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def svg_paths_block(indent="  ", fill_attr: str | None = None, stroke_attr: str | None = None) -> str:
    lines = []
    for d in PATHS_FLAT:
        extra = ""
        if fill_attr:
            extra += f' fill="{fill_attr}"'
        if stroke_attr:
            extra += f" {stroke_attr}"
        lines.append(f'{indent}<path d="{d}"{extra}/>')
    return "\n".join(lines)


def make_mark_svg(fill: str, title: str = "OS Optics") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="none" role="img" aria-label="{title}">\n'
        f"  <title>{title}</title>\n"
        f'  <g fill="{fill}">\n'
        f'{svg_paths_block("    ")}\n'
        f"  </g>\n"
        f"</svg>"
    )


def make_adaptive_mark_svg(title: str = "OS Optics") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="none" role="img" aria-label="{title}">\n'
        f"  <title>{title}</title>\n"
        f"  <style>\n"
        f"    .os-mark {{ fill: #09090b; }}\n"
        f"    @media (prefers-color-scheme: dark) {{\n"
        f"      .os-mark {{ fill: #fafafa; }}\n"
        f"    }}\n"
        f"  </style>\n"
        f'  <g class="os-mark">\n'
        f'{svg_paths_block("    ")}\n'
        f"  </g>\n"
        f"</svg>"
    )


def make_favicon_svg(bg: str, fg: str, border: str | None = None) -> str:
    rect = f'  <rect x="2" y="2" width="96" height="96" rx="22" fill="{bg}"'
    if border:
        rect += f' stroke="{border}" stroke-width="2"'
    rect += "/>"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="none">\n'
        "  <title>OS Optics</title>\n"
        f"{rect}\n"
        f'  <g transform="translate(15 15) scale(0.70)" fill="{fg}">\n'
        f'{svg_paths_block("    ")}\n'
        "  </g>\n"
        "</svg>"
    )


def make_horizontal_lockup_svg(word: str, mode: str) -> str:
    # Clean SVG lockup using system sans geometric stack (Inter / SF Pro / Segoe UI)
    w_box = 360 if word == "OpenSci" else 410
    if mode == "adaptive":
        style = (
            "  <style>\n"
            "    .os-fg { fill: #09090b; }\n"
            "    @media (prefers-color-scheme: dark) { .os-fg { fill: #fafafa; } }\n"
            "  </style>\n"
        )
        cls = ' class="os-fg"'
        fill_attr = ""
    else:
        style = ""
        cls = ""
        fill_attr = f' fill="{"#000000" if mode == "black" else "#FFFFFF"}"'

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w_box} 100" fill="none" role="img" aria-label="{word}">\n'
        f"  <title>{word}</title>\n"
        f"{style}"
        f'  <g transform="translate(8 10) scale(0.80)"{cls}{fill_attr}>\n'
        f'{svg_paths_block("    ")}\n'
        f"  </g>\n"
        f'  <text x="108" y="67"{cls}{fill_attr} font-family="Inter, -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, \'PingFang SC\', \'Microsoft YaHei\', sans-serif" font-size="52" font-weight="700" letter-spacing="-0.03em">{word}</text>\n'
        f"</svg>"
    )


def make_stacked_lockup_svg(word: str, mode: str) -> str:
    fill = "#000000" if mode == "black" else "#FFFFFF"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200" fill="none" role="img" aria-label="{word}">\n'
        f"  <title>{word}</title>\n"
        f'  <g transform="translate(65 18) scale(1.10)" fill="{fill}">\n'
        f'{svg_paths_block("    ")}\n'
        f"  </g>\n"
        f'  <text x="120" y="172" text-anchor="middle" fill="{fill}" font-family="Inter, -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, \'PingFang SC\', \'Microsoft YaHei\', sans-serif" font-size="34" font-weight="700" letter-spacing="-0.02em">{word}</text>\n'
        f"</svg>"
    )


# ------------------------------------------------------------
# PNG Lockup, App Icon, Avatar, Banner & Watermark Builders
# ------------------------------------------------------------
def build_horizontal_lockup_png(word: str, font_path: str, color=(0, 0, 0, 255), target_w=2400) -> Image.Image:
    # Supersampled clean horizontal lockup on transparent background
    H = 600
    fsize = 240 if any("\u4e00" <= ch <= "\u9fff" for ch in word) else 265
    fnt = ImageFont.truetype(font_path, fsize)
    tmp = Image.new("RGBA", (10, 10))
    td = ImageDraw.Draw(tmp)
    bbox = td.textbbox((0, 0), word, font=fnt)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    mark_sz = 380
    gap = 96
    pad_x = 120
    W = int(pad_x * 2 + mark_sz + gap + tw)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mark = render_mark_rgba(mark_sz, color=color)
    img.paste(mark, (pad_x, (H - mark_sz) // 2), mark)

    d = ImageDraw.Draw(img)
    text_x = pad_x + mark_sz + gap - bbox[0]
    text_y = (H - th) // 2 - bbox[1] - 4
    d.text((text_x, text_y), word, font=fnt, fill=color)

    # Scale smoothly to target_w preserving aspect ratio
    new_h = round(H * target_w / W)
    return img.resize((target_w, new_h), Image.Resampling.LANCZOS)


def build_stacked_lockup_png(word: str, font_path: str, color=(0, 0, 0, 255), target_w=1600) -> Image.Image:
    W, H = 1600, 1320
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mark_sz = 720
    mark = render_mark_rgba(mark_sz, color=color)
    img.paste(mark, ((W - mark_sz) // 2, 120), mark)

    fsize = 210 if any("\u4e00" <= ch <= "\u9fff" for ch in word) else 220
    fnt = ImageFont.truetype(font_path, fsize)
    d = ImageDraw.Draw(img)
    bbox = d.textbbox((0, 0), word, font=fnt)
    tw = bbox[2] - bbox[0]
    d.text(((W - tw) // 2 - bbox[0], 930 - bbox[1]), word, font=fnt, fill=color)
    if target_w != W:
        new_h = round(H * target_w / W)
        img = img.resize((target_w, new_h), Image.Resampling.LANCZOS)
    return img


def build_app_icon(size: int, bg_rgb, fg_rgba, radius_ratio: float = 0.225, border_rgba=None) -> Image.Image:
    ss = 2
    S = size * ss
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = int(S * radius_ratio)
    inset = int(S * 0.015) if border_rgba else 0
    d.rounded_rectangle(
        [inset, inset, S - 1 - inset, S - 1 - inset],
        radius=r,
        fill=bg_rgb + (255,),
        outline=border_rgba,
        width=max(2, S // 180) if border_rgba else 0,
    )
    mark_sz = int(S * 0.64)
    mark = render_mark_rgba(mark_sz, color=fg_rgba)
    img.paste(mark, ((S - mark_sz) // 2, (S - mark_sz) // 2), mark)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def build_square_avatar(size: int, bg_rgb, fg_rgba) -> Image.Image:
    img = Image.new("RGB", (size, size), bg_rgb)
    mark_sz = int(size * 0.62)
    mark = render_mark_rgba(mark_sz, color=fg_rgba)
    img.paste(mark, ((size - mark_sz) // 2, (size - mark_sz) // 2), mark)
    return img


def build_social_banner(width: int, height: int, dark: bool) -> Image.Image:
    bg = (9, 9, 11) if dark else (255, 255, 255)
    fg = (250, 250, 250) if dark else (9, 9, 11)
    muted = (161, 161, 170) if dark else (100, 116, 139)
    grid_col = (24, 24, 28) if dark else (241, 245, 249)
    accent = (79, 134, 247) if dark else (47, 102, 230)

    img = Image.new("RGB", (width, height), bg)
    d = ImageDraw.Draw(img)

    # Subtle optical precision grid
    step = 64
    for x in range(0, width, step):
        d.line([(x, 0), (x, height)], fill=grid_col, width=1)
    for y in range(0, height, step):
        d.line([(0, y), (width, y)], fill=grid_col, width=1)

    # Left-aligned editorial composition
    pad_x = int(width * 0.085)
    mark_sz = int(height * 0.34)
    mark = render_mark_rgba(mark_sz, color=fg + (255,))
    mark_y = int(height * 0.24)
    img.paste(mark, (pad_x, mark_y), mark)

    tx = pad_x + mark_sz + 48
    f_title = ImageFont.truetype(F_EN_BOLD, int(height * 0.14))
    f_sub = ImageFont.truetype(F_EN_REG, int(height * 0.043))
    f_cn = ImageFont.truetype(F_CN_REG, int(height * 0.038))
    f_mono = ImageFont.truetype(F_MONO, int(height * 0.033))

    d.text((tx, mark_y - 4), "OS Optics", font=f_title, fill=fg)
    d.text((tx + 4, mark_y + int(height * 0.215)), "Bringing general-purpose agents to optical engineering", font=f_sub, fill=muted)
    d.text((tx + 4, mark_y + int(height * 0.292)), "推动通用智能体全面介入光学工程  ·  MIT Open-Source Python Engine", font=f_cn, fill=muted)

    # Bottom crisp status pill bar
    bar_y = height - int(height * 0.16)
    d.rectangle([pad_x, bar_y, pad_x + 76, bar_y + 6], fill=accent)
    d.text((pad_x, bar_y + 22), "opensci-optics.com   ·   github.com/JunLin615/os-optics   ·   pip install os-optics", font=f_mono, fill=muted)
    return img


def build_watermark(dark_bg: bool, target_w=1024) -> Image.Image:
    # Subtle 55% opacity clean mark + OS Optics lockup for corner watermarking plots/renders
    col = (255, 255, 255, 148) if dark_bg else (15, 23, 42, 138)
    return build_horizontal_lockup_png("OS Optics", F_EN_BOLD, color=col, target_w=target_w)


def build_trademark_combo_300dpi() -> Image.Image:
    # Clean 300-DPI black on pure white horizontal combo for CNIPA trademark filing
    W, H = 2400, 1000
    img = Image.new("RGB", (W, H), (255, 255, 255))
    lockup = build_horizontal_lockup_png("OS Optics", F_EN_BOLD, color=(0, 0, 0, 255), target_w=2040)
    img.paste(lockup, ((W - lockup.width) // 2, (H - lockup.height) // 2), lockup)
    return img


def main():
    # 1. MARK SVGs
    write_text("mark/svg/os-mark-black.svg", make_mark_svg("#000000"), "mark", "svg", "black", "Pure black mark on transparent (default light backgrounds, print, docs)")
    write_text("mark/svg/os-mark-white.svg", make_mark_svg("#FFFFFF"), "mark", "svg", "white", "Pure white mark on transparent (dark UI, hero overlays, dark slides)")
    write_text("mark/svg/os-mark-ink.svg", make_mark_svg("#0F172A"), "mark", "svg", "ink-900", "Slate ink #0F172A matching opensci-optics.com typography")
    write_text("mark/svg/os-mark-brand-blue.svg", make_mark_svg("#2F66E6"), "mark", "svg", "brand-blue", "Engineering blue #2F66E6 matching opensci-optics.com brand-600")
    write_text("mark/svg/os-mark-currentcolor.svg", make_mark_svg("currentColor"), "mark", "svg", "currentColor", "CSS currentColor inline SVG for React / Astro / Vue / Tailwind components")
    write_text("mark/svg/os-mark-adaptive.svg", make_adaptive_mark_svg(), "mark", "svg", "adaptive-light-dark", "Auto-switches between dark and light via prefers-color-scheme (ideal for GitHub READMEs)")

    # 2. MARK PNGs (Transparent + Solid White + Solid Dark)
    for sz in (64, 128, 256, 512, 1024, 2048):
        save_png(render_mark_rgba(sz, (0, 0, 0, 255)), f"mark/png/transparent/os-mark-black-{sz}.png", "mark", f"black-transparent-{sz}", f"{sz}px black mark on transparent background")
        save_png(render_mark_rgba(sz, (255, 255, 255, 255)), f"mark/png/transparent/os-mark-white-{sz}.png", "mark", f"white-transparent-{sz}", f"{sz}px white mark on transparent background")
    for sz in (256, 512, 1024):
        save_png(render_mark_rgba(sz, (47, 102, 230, 255)), f"mark/png/transparent/os-mark-brand-blue-{sz}.png", "mark", f"brand-blue-transparent-{sz}", f"{sz}px engineering blue #2F66E6 mark on transparent background")

    for sz in (256, 512, 1024, 2048):
        # Solid white square with comfortable optical padding
        w_img = build_square_avatar(sz, (255, 255, 255), (0, 0, 0, 255))
        save_png(w_img, f"mark/png/solid-white/os-mark-on-white-{sz}.png", "mark", f"solid-white-{sz}", f"{sz}px black mark centered on pure white square")
        d_img = build_square_avatar(sz, (9, 9, 11), (250, 250, 250, 255))
        save_png(d_img, f"mark/png/solid-dark/os-mark-on-dark-{sz}.png", "mark", f"solid-dark-{sz}", f"{sz}px white mark centered on #09090B dark square")

    # 3. FAVICONS, APP ICONS & SOCIAL AVATARS
    write_text("icons/favicon.svg", make_favicon_svg("#FFFFFF", "#09090B", border="#E2E8F0"), "icons", "svg", "favicon-light", "Drop-in SVG favicon (light rounded tile)")
    write_text("icons/favicon-dark.svg", make_favicon_svg("#09090B", "#FAFAFA"), "icons", "svg", "favicon-dark", "Drop-in SVG favicon (dark rounded tile)")

    # Multi-resolution favicon.ico + standard PNG favicons
    fav_base = build_app_icon(512, (255, 255, 255), (9, 9, 11, 255), radius_ratio=0.22, border_rgba=(226, 232, 240, 255))
    ico_path = ROOT / "icons/favicon.ico"
    ensure_dir(ico_path.parent)
    fav_base.save(ico_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    register("icons/favicon.ico", "icons", "ico", "multi-res-ico", "Multi-resolution browser/Windows ICO (16/32/48/64/128/256)")

    for sz, fname, desc in [
        (16, "icons/favicon-16x16.png", "16x16 browser tab favicon PNG"),
        (32, "icons/favicon-32x32.png", "32x32 retina browser favicon PNG"),
        (180, "icons/apple-touch-icon-180x180.png", "180x180 iOS Apple Touch Icon (solid white)"),
        (192, "icons/icon-192x192.png", "192x192 Android / PWA icon"),
        (512, "icons/icon-512x512.png", "512x512 PWA / Web Manifest icon"),
    ]:
        if sz == 180:
            im = build_square_avatar(sz, (255, 255, 255), (9, 9, 11, 255))
        else:
            im = build_app_icon(sz, (255, 255, 255), (9, 9, 11, 255), radius_ratio=0.22, border_rgba=(226, 232, 240, 255))
        save_png(im, fname, "icons", f"icon-{sz}", desc)

    save_png(build_app_icon(1024, (9, 9, 11), (250, 250, 250, 255), radius_ratio=0.225), "icons/app-icon-dark-1024x1024.png", "icons", "app-icon-dark", "1024x1024 macOS/Windows/Workbench dark squircle app icon")
    save_png(build_app_icon(1024, (255, 255, 255), (9, 9, 11, 255), radius_ratio=0.225, border_rgba=(226, 232, 240, 255)), "icons/app-icon-light-1024x1024.png", "icons", "app-icon-light", "1024x1024 light squircle app icon")
    save_png(build_square_avatar(1024, (255, 255, 255), (9, 9, 11, 255)), "icons/avatar-light-1024x1024.png", "icons", "avatar-light", "1024x1024 light avatar for GitHub / Zhihu / WeChat / Xiaohongshu / X")
    save_png(build_square_avatar(1024, (9, 9, 11), (250, 250, 250, 255)), "icons/avatar-dark-1024x1024.png", "icons", "avatar-dark", "1024x1024 dark avatar for GitHub / X / Discord / developer profiles")

    # 4. BRAND LOCKUPS (SVGs + High-res Transparent PNGs: OS Optics / OpenSci / 开放光学)
    for slug, word in [("os-optics", "OS Optics"), ("opensci", "OpenSci")]:
        for mode in ("black", "white", "adaptive"):
            write_text(
                f"lockups/svg/{slug}-horizontal-{mode}.svg",
                make_horizontal_lockup_svg(word, mode),
                "lockups",
                "svg",
                f"{slug}-horizontal-{mode}",
                f"Horizontal vector lockup ({word}, {mode})",
            )
        for mode in ("black", "white"):
            write_text(
                f"lockups/svg/{slug}-stacked-{mode}.svg",
                make_stacked_lockup_svg(word, mode),
                "lockups",
                "svg",
                f"{slug}-stacked-{mode}",
                f"Stacked vertical vector lockup ({word}, {mode})",
            )

    lockup_specs = [
        ("os-optics", "OS Optics", F_EN_BOLD),
        ("opensci", "OpenSci", F_EN_BOLD),
        ("kaifang-guangxue", "开放光学", F_CN_BOLD),
    ]
    for slug, word, fpath in lockup_specs:
        for mode, col in [("black", (9, 9, 11, 255)), ("white", (250, 250, 250, 255))]:
            save_png(
                build_horizontal_lockup_png(word, fpath, color=col, target_w=2400),
                f"lockups/png/{slug}-horizontal-{mode}-transparent-2400w.png",
                "lockups",
                f"{slug}-horizontal-{mode}",
                f"2400px-wide horizontal transparent PNG lockup ({word}, {mode})",
            )
            save_png(
                build_stacked_lockup_png(word, fpath, color=col, target_w=1600),
                f"lockups/png/{slug}-stacked-{mode}-transparent-1600w.png",
                "lockups",
                f"{slug}-stacked-{mode}",
                f"1600px-wide stacked transparent PNG lockup ({word}, {mode})",
            )

    # 5. SOCIAL BANNERS & WATERMARKS
    save_png(build_social_banner(1280, 640, dark=False), "social/github-social-preview-1280x640-light.png", "social", "github-preview-light", "GitHub repository Social Preview card (1280x640, light)")
    save_png(build_social_banner(1280, 640, dark=True), "social/github-social-preview-1280x640-dark.png", "social", "github-preview-dark", "GitHub repository Social Preview card (1280x640, dark)")
    save_png(build_social_banner(1200, 630, dark=False), "social/og-banner-1200x630-light.png", "social", "og-light", "Open Graph / X / link share banner (1200x630, light)")
    save_png(build_social_banner(1200, 630, dark=True), "social/og-banner-1200x630-dark.png", "social", "og-dark", "Open Graph / X / link share banner (1200x630, dark)")
    save_png(build_watermark(dark_bg=False, target_w=1024), "social/watermark-light-bg-1024w.png", "social", "watermark-light-bg", "Semi-transparent corner watermark for light plots/figures/renders")
    save_png(build_watermark(dark_bg=True, target_w=1024), "social/watermark-dark-bg-1024w.png", "social", "watermark-dark-bg", "Semi-transparent corner watermark for dark plots/figures/renders")

    # 6. HARDWARE LASER-ETCH & TRADEMARK FILING
    laser_fill_svg = make_mark_svg("#000000", title="OS Optics Laser Etch Fill")
    laser_outline_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="none">\n'
        "  <title>OS Optics Laser Etch Outline (0.25mm Hairline)</title>\n"
        '  <g fill="none" stroke="#000000" stroke-width="0.4" stroke-linejoin="miter">\n'
        f'{svg_paths_block("    ")}\n'
        "  </g>\n"
        "</svg>"
    )
    write_text("hardware/os-mark-laser-etch-fill.svg", laser_fill_svg, "hardware", "svg", "laser-etch-fill", "Transform-free flattened filled vector SVG for anodized aluminum laser marking / silkscreen")
    write_text("hardware/os-mark-laser-etch-outline.svg", laser_outline_svg, "hardware", "svg", "laser-etch-outline", "Transform-free hairline contour SVG for CNC / laser engraver / CAD import")

    tm_mark = build_square_avatar(2000, (255, 255, 255), (0, 0, 0, 255))
    save_png(tm_mark, "hardware/os-mark-trademark-300dpi-2000px.png", "hardware", "trademark-mark-300dpi", "300-DPI pure black on pure white mark for CNIPA Class 9/42 trademark search & filing", dpi=(300, 300))
    save_png(build_trademark_combo_300dpi(), "hardware/os-optics-trademark-combo-300dpi.png", "hardware", "trademark-combo-300dpi", "300-DPI mark + OS Optics wordmark combo for Class 9/42 trademark filing", dpi=(300, 300))

    # 7. Machine-readable manifest.json
    manifest = {
        "schema_version": "1.0",
        "brand": "OS Optics / OpenSci",
        "mark_id": "06-NEW-4",
        "mark_name_zh": "双束准直光环（斯涅耳位移圆标）",
        "mark_name_en": "Collimated Dual-Ray Aperture",
        "status": "provisional",
        "repository": "https://github.com/JunLin615/os-optics-logo",
        "raw_base_url": RAW_BASE,
        "palette": {
            "pure_black": "#000000",
            "pure_white": "#FFFFFF",
            "ink_900": "#0F172A",
            "dark_bg": "#09090B",
            "brand_blue_600": "#2F66E6",
            "brand_blue_500": "#4F86F7",
        },
        "total_assets": len(MANIFEST_ENTRIES),
        "assets": MANIFEST_ENTRIES,
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Generated {len(MANIFEST_ENTRIES)} assets + manifest.json in {ROOT}")


if __name__ == "__main__":
    main()
