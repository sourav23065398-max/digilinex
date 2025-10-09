#!/usr/bin/env python3
import os
import sys
from datetime import datetime
from typing import Tuple

from PIL import Image, ImageDraw, ImageFont


def parse_args() -> Tuple[str, int, int, str]:
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "output", "generated.png"
    )
    width = int(os.getenv("IMG_WIDTH", "1024"))
    height = int(os.getenv("IMG_HEIGHT", "512"))
    text = os.getenv("IMG_TEXT", "Hello from AI")
    return out_path, width, height, text


def lerp(a: int, b: int, t: float) -> int:
    return int(a + (b - a) * t)


def create_vertical_gradient(width: int, height: int, top: Tuple[int, int, int], bottom: Tuple[int, int, int]) -> Image.Image:
    img = Image.new("RGB", (width, height))
    pixels = img.load()
    for y in range(height):
        t = y / max(1, height - 1)
        r = lerp(top[0], bottom[0], t)
        g = lerp(top[1], bottom[1], t)
        b = lerp(top[2], bottom[2], t)
        for x in range(width):
            pixels[x, y] = (r, g, b)
    return img


def draw_centered_text(img: Image.Image, text: str) -> None:
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", size=max(24, img.width // 18))
    except Exception:
        font = ImageFont.load_default()

    if hasattr(draw, "textbbox"):
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        text_w = right - left
        text_h = bottom - top
    else:
        text_w, text_h = draw.textsize(text, font=font)

    x = (img.width - text_w) // 2
    y = (img.height - text_h) // 2

    # Shadow for contrast
    shadow_offset = max(2, img.width // 200)
    draw.text((x + shadow_offset, y + shadow_offset), text, fill=(0, 0, 0), font=font)

    # Main text
    draw.text((x, y), text, fill=(255, 255, 255), font=font)

    # Timestamp footer
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    footer = f"Generated {timestamp}"
    if hasattr(draw, "textbbox"):
        f_left, f_top, f_right, f_bottom = draw.textbbox((0, 0), footer, font=font)
        f_w = f_right - f_left
        f_h = f_bottom - f_top
    else:
        f_w, f_h = draw.textsize(footer, font=font)

    padding = max(8, img.width // 100)
    rect_h = f_h + padding * 2
    draw.rectangle([(0, img.height - rect_h), (img.width, img.height)], fill=(0, 0, 0, 160))
    draw.text((img.width - f_w - padding, img.height - f_h - padding), footer, fill=(255, 255, 255), font=font)


def main() -> int:
    out_path, width, height, text = parse_args()

    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    # Palette
    top_color = (52, 152, 219)      # Belize Hole
    bottom_color = (231, 76, 60)    # Alizarin

    img = create_vertical_gradient(width, height, top_color, bottom_color)
    draw_centered_text(img, text)

    img.save(out_path, format="PNG")
    print(f"Wrote image: {out_path} ({width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
