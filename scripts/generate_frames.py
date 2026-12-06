import json
import math
import os
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("build/frames")


def load_font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "arialbd.ttf" if bold else "arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - pow(1 - t, 3)


def draw_wrapped_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int, x: int, y: int, fill, line_gap: int = 10):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    cursor_y = y
    for line in lines:
        draw.text((x, cursor_y), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        cursor_y += (bbox[3] - bbox[1]) + line_gap
    return cursor_y


def main():
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with open("scenes.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    fps = int(config.get("fps", 30))
    width = int(config.get("width", 1080))
    height = int(config.get("height", 1920))
    scenes = config.get("scenes", [])

    font_badge = load_font(28, bold=True)
    font_title = load_font(68, bold=True)
    font_sub = load_font(36, bold=False)
    font_card_title = load_font(42, bold=True)
    font_card_body = load_font(34, bold=False)

    total_frames = sum(int(s.get("duration", 3) * fps) for s in scenes)
    global_frame = 0

    for scene_idx, scene in enumerate(scenes):
        duration = float(scene.get("duration", 3))
        num_frames = max(1, int(duration * fps))

        for local_frame in range(num_frames):
            progress = local_frame / max(1, num_frames - 1)
            anim_in = ease_out_cubic(min(1.0, local_frame / max(1, int(fps * 0.6))))
            pulse = 0.5 + 0.5 * math.sin(local_frame * 0.12)

            img = Image.new("RGB", (width, height), "#0b1120")
            draw = ImageDraw.Draw(img)

            # Acento decorativo sutil superior
            accent_y = int(120 + pulse * 14)
            draw.rounded_rectangle([80, accent_y, 340, accent_y + 52], radius=26, fill="#1d4ed8")
            draw.text((106, accent_y + 10), scene.get("badge", f"ESCENA {scene_idx + 1}"), font=font_badge, fill="#f8fafc")

            # Título animado hacia arriba
            title_y = int(260 + (1 - anim_in) * 50)
            next_y = draw_wrapped_text(
                draw,
                scene.get("title", ""),
                font_title,
                width - 160,
                80,
                title_y,
                "#f8fafc",
                line_gap=14,
            )

            # Subtítulo
            sub_y = next_y + 20
            sub_end_y = draw_wrapped_text(
                draw,
                scene.get("subtitle", ""),
                font_sub,
                width - 160,
                80,
                sub_y,
                "#94a3b8",
                line_gap=10,
            )

            # Tarjeta animada que entra desde la derecha
            card_left = int(80 + (1 - anim_in) * 220)
            card_right = width - 80 + int((1 - anim_in) * 220)
            card_top = max(sub_end_y + 60, 650)
            card_bottom = card_top + 520

            draw.rounded_rectangle(
                [card_left, card_top, card_right, card_bottom],
                radius=32,
                fill="#1e293b",
                outline="#38bdf8",
                width=3,
            )

            draw.text((card_left + 44, card_top + 44), scene.get("card_title", ""), font=font_card_title, fill="#38bdf8")
            draw_wrapped_text(
                draw,
                scene.get("card_body", ""),
                font_card_body,
                (card_right - card_left) - 88,
                card_left + 44,
                card_top + 125,
                "#e2e8f0",
                line_gap=14,
            )

            # Barra de progreso inferior del video completo
            bar_y = height - 90
            draw.rounded_rectangle([80, bar_y, width - 80, bar_y + 14], radius=7, fill="#1e293b")
            total_pct = (global_frame + 1) / max(1, total_frames)
            fill_w = max(20, int((width - 160) * total_pct))
            draw.rounded_rectangle([80, bar_y, 80 + fill_w, bar_y + 14], radius=7, fill="#22c55e")

            filename = OUT_DIR / f"frame_{global_frame:05d}.png"
            img.save(filename)
            global_frame += 1

    print(f"Generados {global_frame} frames en {OUT_DIR}")


if __name__ == "__main__":
    main()
