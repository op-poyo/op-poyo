import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageSequence

THEMES = {
    "koi-light.gif": {
        "water_center": (219, 232, 217),
        "water_edge": (176, 199, 175),
        "ripple": (236, 244, 234, 95),
        "pad_fill": (106, 141, 104, 210),
        "pad_dark": (82, 114, 80, 220),
        "pad_vein": (150, 181, 146, 160),
        "pebble": (146, 127, 107, 155),
        "pebble_hi": (174, 155, 134, 135),
        "border": (175, 164, 144, 255),
    },
    "koi-dark.gif": {
        "water_center": (33, 49, 39),
        "water_edge": (20, 30, 24),
        "ripple": (62, 92, 72, 80),
        "pad_fill": (61, 94, 67, 215),
        "pad_dark": (45, 72, 51, 225),
        "pad_vein": (92, 130, 98, 140),
        "pebble": (76, 65, 55, 165),
        "pebble_hi": (98, 84, 72, 135),
        "border": (50, 64, 54, 255),
    },
}


def make_pond_bg(w: int, h: int, palette: dict) -> Image.Image:
    # Radial water gradient
    bg = Image.new("RGBA", (w, h))
    px = bg.load()
    cx, cy = w * 0.5, h * 0.5
    max_d = math.hypot(cx, cy)
    c0 = palette["water_center"]
    c1 = palette["water_edge"]
    for y in range(h):
        dy = (y - cy) * 1.15
        for x in range(w):
            t = min(1.0, math.hypot(x - cx, dy) / max_d)
            t = t * t
            r = int(c0[0] + (c1[0] - c0[0]) * t)
            g = int(c0[1] + (c1[1] - c0[1]) * t)
            b = int(c0[2] + (c1[2] - c0[2]) * t)
            px[x, y] = (r, g, b, 255)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Subtle pebbles near bottom-left and top-right edges
    pebbles = [
        (38, h - 26, 13, 8, False),
        (58, h - 18, 9, 6, True),
        (w - 48, 26, 12, 7, False),
        (w - 28, 36, 8, 5, True),
        (w - 66, h - 22, 10, 6, False),
    ]
    for x, y, rx, ry, hi in pebbles:
        col = palette["pebble_hi"] if hi else palette["pebble"]
        draw.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col)

    # Gentle water ripple rings
    ripples = [
        (w * 0.34, h * 0.44, 34),
        (w * 0.34, h * 0.44, 52),
        (w * 0.72, h * 0.58, 28),
        (w * 0.72, h * 0.58, 44),
    ]
    for x, y, rad in ripples:
        draw.ellipse([x - rad, y - rad * 0.85, x + rad, y + rad * 0.85], outline=palette["ripple"], width=1)

    # Minimal lily pads near corners (stay clear of the central swimming lane)
    pads = [
        (34, 32, 24, 35, False),
        (68, 22, 15, 115, True),
        (w - 38, h - 32, 26, 210, False),
        (w - 74, h - 20, 14, 295, True),
    ]
    for x, y, rad, notch_deg, dark in pads:
        fill = palette["pad_dark"] if dark else palette["pad_fill"]
        draw.pieslice(
            [x - rad, y - rad, x + rad, y + rad],
            start=notch_deg + 16,
            end=notch_deg + 344,
            fill=fill,
        )
        # Tiny vein line
        ang = math.radians(notch_deg + 180)
        draw.line(
            [x, y, x + math.cos(ang) * rad * 0.72, y + math.sin(ang) * rad * 0.72],
            fill=palette["pad_vein"],
            width=1,
        )

    # Subtle pond rim
    draw.rectangle([0, 0, w - 1, h - 1], outline=palette["border"], width=2)
    return Image.alpha_composite(bg, overlay)


def render_themed(src: Path, dst: Path, palette: dict) -> None:
    with Image.open(src) as im:
        w, h = im.size
        bg = make_pond_bg(w, h, palette)
        frames = []
        durations = []
        loop = im.info.get("loop", 0)

        for frame in ImageSequence.Iterator(im):
            rgba = frame.convert("RGBA")
            composed = Image.alpha_composite(bg, rgba)
            frames.append(composed.convert("P", palette=Image.Palette.ADAPTIVE, colors=256))
            durations.append(frame.info.get("duration", im.info.get("duration", 100)))

        frames[0].save(
            dst,
            save_all=True,
            append_images=frames[1:],
            duration=durations,
            loop=loop,
            optimize=True,
            disposal=2,
        )


def main() -> None:
    koi_dir = Path("koi")
    src = koi_dir / "koi.gif"
    for name, palette in THEMES.items():
        render_themed(src, koi_dir / name, palette)


if __name__ == "__main__":
    main()
