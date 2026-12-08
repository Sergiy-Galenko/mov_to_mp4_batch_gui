# -*- coding: utf-8 -*-
"""
Практична робота №7 "Створення об'єктів мультимедіа".
Автор: Бутенко Артем, 10-Г клас.

Генерує три файли у папці призначення:
  * AUDIO.mp3  - пункт 1: власний голосовий запис (m4a) конвертується у mp3;
  * VIDEO.mp4  - пункт 2: запис екрана (набір імені у Блокноті);
  * ANIMATION.gif - пункт 3а: побуквенна поява та зникнення ПРІЗВИЩА та ІМЕНІ.
"""
import glob
import os
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"d:\GIGABYTE\Desktop\информатика"
AUTHOR = "Бутенко Артем"
AUTHOR_UPPER = "БУТЕНКО АРТЕМ"

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\tahoma.ttf",
    r"C:\Windows\Fonts\verdana.ttf",
]


def find_font():
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("Не знайдено шрифт із підтримкою кирилиці")


FONT_PATH = find_font()


# ---------------------------------------------------------------------------
# Пункт 1. AUDIO.mp3
# ---------------------------------------------------------------------------
def make_audio(out_path: str) -> None:
    """Пункт 1: беремо власний голосовий запис (m4a) із папки та конвертуємо у mp3."""
    sources = [
        p for p in glob.glob(os.path.join(OUT_DIR, "*.m4a"))
        if os.path.abspath(p) != os.path.abspath(out_path)
    ]
    if not sources:
        raise FileNotFoundError("У папці не знайдено голосового запису (*.m4a)")
    src = max(sources, key=os.path.getmtime)
    cmd = [
        "ffmpeg", "-y", "-i", src,
        "-codec:a", "libmp3lame", "-b:a", "192k",
        out_path,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)
    print(f"[AUDIO] створено: {out_path} (з {os.path.basename(src)})")


# ---------------------------------------------------------------------------
# Пункт 2. VIDEO.mp4 - імітація запису екрана з набором імені у Блокноті
# ---------------------------------------------------------------------------
def _draw_notepad(text: str, cursor_on: bool) -> Image.Image:
    W, H = 800, 500
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    title_font = ImageFont.truetype(FONT_PATH, 16)
    menu_font = ImageFont.truetype(FONT_PATH, 15)
    text_font = ImageFont.truetype(FONT_PATH, 26)

    # Заголовок вікна
    d.rectangle([0, 0, W, 34], fill=(240, 240, 240))
    d.line([0, 34, W, 34], fill=(200, 200, 200))
    d.text((12, 8), "Безіменний — Блокнот", font=title_font, fill=(30, 30, 30))
    # Кнопки вікна
    for i, sym in enumerate(["\u2013", "\u25A1", "\u2715"]):
        bx = W - 40 - i * 40
        d.text((bx, 6), sym, font=title_font, fill=(60, 60, 60))

    # Рядок меню
    d.rectangle([0, 35, W, 62], fill=(250, 250, 250))
    d.text((12, 40), "Файл    Редагування    Формат    Вигляд    Довідка",
           font=menu_font, fill=(40, 40, 40))
    d.line([0, 62, W, 62], fill=(220, 220, 220))

    # Поле тексту
    x0, y0 = 16, 78
    d.text((x0, y0), text, font=text_font, fill=(0, 0, 0))

    # Курсор
    if cursor_on:
        bbox = d.textbbox((x0, y0), text, font=text_font)
        cx = bbox[2] + 2 if text else x0
        d.line([cx, y0 + 2, cx, y0 + 30], fill=(0, 0, 0), width=2)

    return img


def make_video(out_path: str) -> None:
    fps = 12
    tmp = tempfile.mkdtemp(prefix="pw7_video_")
    try:
        frames = []
        # Фаза набору тексту
        for i in range(len(AUTHOR) + 1):
            partial = AUTHOR[:i]
            for blink in range(2):
                frames.append(_draw_notepad(partial, cursor_on=(blink == 0)))
        # Пауза з готовим текстом (курсор блимає)
        for _ in range(10):
            for blink in range(2):
                frames.append(_draw_notepad(AUTHOR, cursor_on=(blink == 0)))

        for idx, frame in enumerate(frames):
            frame.save(os.path.join(tmp, f"f_{idx:04d}.png"))

        cmd = [
            "ffmpeg", "-y", "-framerate", str(fps),
            "-i", os.path.join(tmp, "f_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-vf", "scale=800:500",
            out_path,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        print(f"[VIDEO] створено: {out_path}")
    finally:
        shiftrm = shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------------------
# Пункт 3а. ANIMATION.gif - побуквенна поява та зникнення ПРІЗВИЩА та ІМЕНІ
# ---------------------------------------------------------------------------
def make_gif(out_path: str) -> None:
    W, H = 480, 160
    bg = (255, 255, 255)
    fg = (20, 40, 120)
    font = ImageFont.truetype(FONT_PATH, 44)

    def render(visible_text: str) -> Image.Image:
        img = Image.new("RGB", (W, H), bg)
        d = ImageDraw.Draw(img)
        bbox = d.textbbox((0, 0), AUTHOR_UPPER, font=font)
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        x = (W - width) // 2
        y = (H - height) // 2 - bbox[1]
        d.text((x, y), visible_text, font=font, fill=fg)
        return img

    frames = []
    durations = []
    hold = 120  # мс на кадр

    # Поява побуквенно
    for i in range(1, len(AUTHOR_UPPER) + 1):
        frames.append(render(AUTHOR_UPPER[:i]))
        durations.append(hold)
    # Пауза з повним текстом
    for _ in range(6):
        frames.append(render(AUTHOR_UPPER))
        durations.append(hold)
    # Зникнення побуквенно (з кінця)
    for i in range(len(AUTHOR_UPPER) - 1, -1, -1):
        frames.append(render(AUTHOR_UPPER[:i]))
        durations.append(hold)
    # Пауза з порожнім екраном
    for _ in range(3):
        frames.append(render(""))
        durations.append(hold)

    # Квантування палітри для малого розміру
    pal_frames = [f.convert("P", palette=Image.ADAPTIVE, colors=32) for f in frames]
    pal_frames[0].save(
        out_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
        disposal=2,
    )
    size_kb = os.path.getsize(out_path) / 1024
    print(f"[GIF] створено: {out_path} ({size_kb:.1f} КБ)")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    audio = os.path.join(OUT_DIR, "AUDIO.mp3")
    video = os.path.join(OUT_DIR, "VIDEO.mp4")
    gif = os.path.join(OUT_DIR, "ANIMATION.gif")

    make_audio(audio)
    make_video(video)
    make_gif(gif)
    print("Done")


if __name__ == "__main__":
    main()
