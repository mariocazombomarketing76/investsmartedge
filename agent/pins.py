"""Pinterest pin renderer (template v3). 1000x1500 JPEG, two variants: A (dark) and B (light).
Needs agent/assets/fonts/Montserrat-VF.ttf (bundled, OFL). Icons are drawn with PIL, no network, no AI images."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "assets", "fonts", "Montserrat-VF.ttf")
W, H = 1000, 1500
GOLD = (245, 190, 60)
NAVY = (11, 27, 58)
WHITE = (255, 255, 255)
CREAM = (248, 244, 233)
GREEN = (10, 110, 85)
TEMPLATE_VERSION = "v3"

BG = {  # tag -> (top, bottom) for the dark variant
    "Personal Finance": ((4, 40, 36), (9, 96, 82)),
    "Investing Basics": ((9, 22, 58), (20, 58, 132)),
}


def f(size, weight=800):
    ft = ImageFont.truetype(FONT, size)
    try:
        ft.set_variation_by_axes([weight])
    except Exception:
        pass
    return ft


def wrap(d, text, ft, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=ft) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, maxw, maxh, start, weight=800, minsize=54, spacing=1.18):
    size = start
    while True:
        ft = f(size, weight)
        lines = wrap(d, text, ft, maxw)
        widest = max(d.textlength(l, font=ft) for l in lines)
        if (len(lines) * size * spacing <= maxh and widest <= maxw) or size <= minsize:
            return ft, lines
        size -= 4


def centered(d, lines, ft, y, fill, spacing=1.18, cx=W // 2):
    for ln in lines:
        w = d.textlength(ln, font=ft)
        d.text((cx - w / 2, y), ln, font=ft, fill=fill)
        y += int(ft.size * spacing)
    return y


# ------------------------------------------------------------------ icons
def icon(d, name, cx, cy, s, fg, acc):
    """Draw a simple flat icon centred at cx,cy with half-size s."""
    w = max(8, s // 12)
    if name in ("chart", "trend_down"):
        bars = [0.35, 0.55, 0.75, 1.0] if name == "chart" else [1.0, 0.75, 0.55, 0.35]
        bw = s * 0.34
        for i, hgt in enumerate(bars):
            x0 = cx - s + i * (bw + s * 0.14) + s * 0.1
            d.rounded_rectangle([x0, cy + s * 0.8 - 1.6 * s * hgt, x0 + bw, cy + s * 0.8], radius=8, fill=fg if i % 2 == 0 else acc)
    elif name == "pie":
        box = [cx - s, cy - s, cx + s, cy + s]
        d.pieslice(box, -90, 40, fill=fg)
        d.pieslice(box, 40, 170, fill=(80, 190, 170))
        d.pieslice(box, 170, 270, fill=WHITE)
        d.pieslice([cx - s * 0.42, cy - s * 0.42, cx + s * 0.42, cy + s * 0.42], 0, 360, fill=acc if acc != WHITE else (20, 50, 100)) if False else None
    elif name == "coins":
        for i in range(4):
            y = cy + s * 0.6 - i * s * 0.38
            d.ellipse([cx - s * 0.85, y - s * 0.3, cx + s * 0.85, y + s * 0.3], fill=fg if i % 2 == 0 else acc, outline=(255, 255, 255), width=4)
        d.text((cx - s * 0.14, cy - s * 1.25), "$", font=f(int(s * 0.9), 800), fill=fg)
    elif name == "shield":
        pts = [(cx, cy - s), (cx + s * 0.9, cy - s * 0.65), (cx + s * 0.8, cy + s * 0.2), (cx, cy + s), (cx - s * 0.8, cy + s * 0.2), (cx - s * 0.9, cy - s * 0.65)]
        d.polygon(pts, fill=fg)
        d.line([(cx - s * 0.4, cy), (cx - s * 0.08, cy + s * 0.35), (cx + s * 0.48, cy - s * 0.3)], fill=acc, width=w + 6, joint="curve")
    elif name == "calendar":
        d.rounded_rectangle([cx - s, cy - s * 0.8, cx + s, cy + s], radius=22, fill=WHITE if fg != WHITE else (230, 230, 230))
        d.rounded_rectangle([cx - s, cy - s * 0.8, cx + s, cy - s * 0.3], radius=22, fill=fg)
        d.rectangle([cx - s, cy - s * 0.5, cx + s, cy - s * 0.3], fill=fg)
        for r in range(3):
            for c in range(4):
                x = cx - s * 0.78 + c * s * 0.52
                y = cy - s * 0.12 + r * s * 0.38
                d.rounded_rectangle([x, y, x + s * 0.3, y + s * 0.24], radius=5, fill=acc if (r, c) == (1, 2) else (205, 210, 220))
        d.rounded_rectangle([cx - s * 0.55, cy - s * 1.0, cx - s * 0.4, cy - s * 0.6], radius=6, fill=acc)
        d.rounded_rectangle([cx + s * 0.4, cy - s * 1.0, cx + s * 0.55, cy - s * 0.6], radius=6, fill=acc)
    elif name == "document":
        d.rounded_rectangle([cx - s * 0.75, cy - s, cx + s * 0.75, cy + s], radius=18, fill=WHITE)
        for i in range(5):
            ww = s * (1.1 if i != 0 else 0.7)
            d.rounded_rectangle([cx - s * 0.55, cy - s * 0.7 + i * s * 0.32, cx - s * 0.55 + ww, cy - s * 0.58 + i * s * 0.32], radius=5, fill=acc if i in (0, 4) else (190, 197, 210))
        d.ellipse([cx + s * 0.25, cy + s * 0.45, cx + s * 0.95, cy + s * 1.15], fill=fg)
        d.text((cx + s * 0.47, cy + s * 0.5), "$", font=f(int(s * 0.5), 800), fill=NAVY)
    elif name == "cross":
        d.rounded_rectangle([cx - s * 0.32, cy - s, cx + s * 0.32, cy + s], radius=14, fill=fg)
        d.rounded_rectangle([cx - s, cy - s * 0.32, cx + s, cy + s * 0.32], radius=14, fill=fg)
        d.ellipse([cx + s * 0.35, cy + s * 0.35, cx + s * 1.1, cy + s * 1.1], fill=WHITE, outline=NAVY, width=5)
        d.text((cx + s * 0.58, cy + s * 0.4), "$", font=f(int(s * 0.55), 800), fill=NAVY)
    elif name == "target":
        for k, col in enumerate([fg, WHITE, fg, WHITE, acc]):
            r = s * (1 - 0.2 * k)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        d.line([(cx, cy), (cx + s * 0.9, cy - s * 0.9)], fill=acc, width=w + 4)
    elif name == "magnifier":
        r = s * 0.7
        d.ellipse([cx - s * 0.9, cy - s * 0.9, cx - s * 0.9 + 2 * r, cy - s * 0.9 + 2 * r], outline=fg, width=w + 6)
        d.line([(cx + s * 0.35, cy + s * 0.35), (cx + s * 0.95, cy + s * 0.95)], fill=fg, width=w + 14)
        d.line([(cx - s * 0.55, cy - s * 0.1), (cx - s * 0.3, cy - s * 0.35), (cx - s * 0.05, cy - s * 0.2), (cx + s * 0.2, cy - s * 0.5)], fill=acc, width=w + 2, joint="curve")
    elif name == "percent":
        d.ellipse([cx - s * 0.95, cy - s * 0.95, cx - s * 0.25, cy - s * 0.25], fill=fg)
        d.ellipse([cx + s * 0.25, cy + s * 0.25, cx + s * 0.95, cy + s * 0.95], fill=fg)
        d.line([(cx + s * 0.85, cy - s * 0.95), (cx - s * 0.85, cy + s * 0.95)], fill=acc, width=w + 10)
    elif name == "gauge":
        box = [cx - s, cy - s, cx + s, cy + s]
        d.arc(box, 180, 240, fill=(235, 90, 70), width=w + 18)
        d.arc(box, 240, 300, fill=fg, width=w + 18)
        d.arc(box, 300, 360, fill=(80, 200, 120), width=w + 18)
        d.line([(cx, cy), (cx + s * 0.6, cy - s * 0.55)], fill=acc, width=w + 6)
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=acc)
    else:
        icon(d, "chart", cx, cy, s, fg, acc)


# ------------------------------------------------------------------ renderers
def brand(d, x, y, dark):
    a = WHITE if dark else NAVY
    ft = f(40, 800)
    d.text((x, y), "Invest", font=ft, fill=a)
    x1 = x + d.textlength("Invest", font=ft)
    d.text((x1, y), "Smart", font=ft, fill=GOLD if dark else GREEN)
    x2 = x1 + d.textlength("Smart", font=ft)
    d.text((x2, y), "Edge", font=ft, fill=a)


def button(d, text, y, dark):
    ft, lines = fit(d, text, 640, 70, 46, 800, 34)
    bw, bh = 760, 128
    x0 = (W - bw) // 2
    d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=64, fill=GOLD if dark else NAVY)
    tw = d.textlength(lines[0] + "  \u2192", font=ft)
    d.text(((W - tw) / 2, y + (bh - ft.size) / 2 - 6), lines[0] + "  \u2192", font=ft, fill=NAVY if dark else WHITE)


def render(variant, hook, sub, cta, icon_name, tag, out):
    dark = variant == "A"
    im = Image.new("RGB", (W, H), CREAM if not dark else NAVY)
    d = ImageDraw.Draw(im)
    if dark:
        c1, c2 = BG.get(tag, BG["Investing Basics"])
        for y in range(H):
            t = y / H
            d.line([(0, y), (W, y)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
        brand(d, 70, 64, True)
        # icon medallion
        cx, cy, R = W // 2, 380, 200
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=GOLD, width=8)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.ellipse([cx - R + 14, cy - R + 14, cx + R - 14, cy + R - 14], fill=(255, 255, 255, 34))
        im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
        icon(d, icon_name, cx, cy, 112, GOLD, WHITE)
        ft, lines = fit(d, hook, 840, 440, 104, 800)
        y = centered(d, lines, ft, 640, WHITE)
        sf, sl = fit(d, sub, 840, 90, 42, 600, 28, 1.25)
        centered(d, sl, sf, y + 22, GOLD, 1.25)
        button(d, cta, 1232, True)
        t = "investsmartedge.com"; tf = f(34, 600)
        d.text(((W - d.textlength(t, font=tf)) / 2, 1400), t, font=tf, fill=(220, 232, 240))
    else:
        d.rectangle([0, 0, W, 20], fill=GREEN)
        brand(d, 70, 70, False)
        ft, lines = fit(d, hook, 840, 400, 100, 800)
        d.rectangle([70, 190, 84, 190 + len(lines) * int(ft.size * 1.18)], fill=GOLD)
        y = 190
        for ln in lines:
            d.text((112, y), ln, font=ft, fill=NAVY); y += int(ft.size * 1.18)
        sf, sl = fit(d, sub, 800, 130, 42, 600, 32, 1.25)
        for ln in sl:
            d.text((112, y + 20), ln, font=sf, fill=GREEN); y += int(sf.size * 1.25)
        cx, cy, R = W // 2, 1000, 200
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=GREEN)
        d.ellipse([cx - R + 22, cy - R + 22, cx + R - 22, cy + R - 22], outline=GOLD, width=6)
        icon(d, icon_name, cx, cy, 112, GOLD, WHITE)
        button(d, cta, 1232, False)
        t = "investsmartedge.com"; tf = f(34, 600)
        d.text(((W - d.textlength(t, font=tf)) / 2, 1400), t, font=tf, fill=(70, 85, 110))
    im.save(out, "JPEG", quality=88, optimize=True, progressive=True)
