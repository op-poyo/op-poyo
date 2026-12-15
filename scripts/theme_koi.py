import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageSequence

THEMES = {
    "koi-light.gif": {
        "water_center": (186, 220, 238),
        "water_edge": (122, 168, 202),
        "ripple": (226, 242, 252, 110),
        "pad_fill": (84, 132, 92, 215),
        "pad_dark": (62, 104, 70, 225),
        "pad_vein": (134, 174, 138, 160),
        "pebble": (118, 128, 138, 155),
        "pebble_hi": (156, 166, 176, 135),
        "border": (128, 160, 186, 255),
    },
    "koi-dark.gif": {
        "water_center": (26, 52, 76),
        "water_edge": (14, 28, 44),
        "ripple": (68, 114, 152, 85),
        "pad_fill": (54, 96, 68, 220),
        "pad_dark": (38, 72, 50, 230),
        "pad_vein": (86, 134, 98, 145),
        "pebble": (58, 70, 84, 165),
        "pebble_hi": (84, 98, 114, 135),
        "border": (44, 70, 96, 255),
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
