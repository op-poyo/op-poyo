from pathlib import Path
from PIL import Image, ImageDraw, ImageSequence

THEMES = {
    "koi-light.gif": ("#EFE9DC", "#D8CEBC"),
    "koi-dark.gif": ("#1C1A17", "#302A24"),
}


def render_themed(src: Path, dst: Path, bg_hex: str, border_hex: str) -> None:
    with Image.open(src) as im:
        w, h = im.size
        frames = []
        durations = []
        loop = im.info.get("loop", 0)

        bg = Image.new("RGBA", (w, h), bg_hex)
        draw = ImageDraw.Draw(bg)
        draw.rectangle([0, 0, w - 1, h - 1], outline=border_hex, width=1)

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
    for name, (bg, border) in THEMES.items():
        render_themed(src, koi_dir / name, bg, border)


if __name__ == "__main__":
    main()
