# -*- coding: utf-8 -*-
"""Три минималистичных концепта лого Rekurson для аватара kwork (>=400x400).

Палитра бренда (из avatar_lead_bot.svg): тёмный градиент #212630->#12151b,
оранжевый акцент #f5a623. Аватар kwork кропается в КРУГ — значимое держим в
центральной зоне, углы уйдут под обрезку.

Рендер с супер-сэмплингом S=4 (3200px) -> LANCZOS -> 800x800.
Запуск: python make_logo.py  (из папки brand)
"""
from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
FONT_BOLD = "C:/Users/MSI/AppData/Local/CapCut/User Data/Resources/Font/SystemFont/CapCutSansText-Bold.otf"

SIZE = 800
S = 4
W = SIZE * S

ORANGE = (245, 166, 35)
DARK_TOP = (0x21, 0x26, 0x30)
DARK_BOT = (0x12, 0x15, 0x1b)
LIGHT = (0xf2, 0xf4, 0xf7)
WARM = (0xf7, 0xd2, 0x82)   # тёплый светло-янтарный вместо белого (внутренний контур)


def gradient_bg():
    """Диагональный тёмный градиент на весь квадрат."""
    bg = Image.new("RGB", (W, W))
    px = bg.load()
    # диагональ 0,0 -> 1,1
    for y in range(W):
        for x in range(W):
            t = (x + y) / (2 * (W - 1))
            r = int(DARK_TOP[0] + (DARK_BOT[0] - DARK_TOP[0]) * t)
            g = int(DARK_TOP[1] + (DARK_BOT[1] - DARK_TOP[1]) * t)
            b = int(DARK_TOP[2] + (DARK_BOT[2] - DARK_TOP[2]) * t)
            px[x, y] = (r, g, b)
    return bg


def gradient_bg_fast():
    """То же, но построчно по диагонали через горизонтальный градиент + поворотную
    аппроксимацию — быстрее попиксельного. Используем вертикальный градиент
    (визуально близко, диагональ не критична)."""
    base = Image.new("RGB", (1, W))
    px = base.load()
    for y in range(W):
        t = y / (W - 1)
        px[0, y] = (
            int(DARK_TOP[0] + (DARK_BOT[0] - DARK_TOP[0]) * t),
            int(DARK_TOP[1] + (DARK_BOT[1] - DARK_TOP[1]) * t),
            int(DARK_TOP[2] + (DARK_BOT[2] - DARK_TOP[2]) * t),
        )
    return base.resize((W, W))


def finish(img, name):
    out = img.resize((SIZE, SIZE), Image.LANCZOS)
    p = OUT / f"logo_{name}.png"
    out.save(p)
    print(f"logo_{name}.png  {SIZE}x{SIZE}")


def rounded(draw, box, radius, **kw):
    draw.rounded_rectangle(box, radius=radius, **kw)


# ---------- Концепт A: монограмма R ----------
def concept_A():
    img = gradient_bg_fast()
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_BOLD, int(W * 0.62))
    bb = d.textbbox((0, 0), "R", font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) / 2 - bb[0]
    y = (W - th) / 2 - bb[1]
    d.text((x, y), "R", font=font, fill=ORANGE)
    finish(img, "A_моно")


# ---------- Концепт B: рекурсия — вложенные квадраты ----------
def concept_B():
    img = gradient_bg_fast()
    d = ImageDraw.Draw(img)
    cx = cy = W / 2
    n = 6
    half0 = W * 0.34
    lw = int(W * 0.018)
    for i in range(n):
        k = 1 - i * 0.16          # уменьшение
        ang = i * 12              # поворот -> спираль вглубь
        half = half0 * k
        rad = half * 0.32
        # рисуем повёрнутый скруглённый квадрат на отдельном слое
        layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        box = (cx - half, cy - half, cx + half, cy + half)
        # цвет от оранжевого к светлому вглубь
        t = i / (n - 1)
        col = tuple(int(ORANGE[j] + (LIGHT[j] - ORANGE[j]) * t) for j in range(3))
        ld.rounded_rectangle(box, radius=rad, outline=col + (255,), width=lw)
        layer = layer.rotate(ang, resample=Image.BICUBIC, center=(cx, cy))
        img.paste(layer, (0, 0), layer)
    finish(img, "B_рекурсия")


# ---------- Концепт C: вложенные шевроны (код/рекурсивный вызов) ----------
def concept_C():
    img = gradient_bg_fast()
    d = ImageDraw.Draw(img)
    cx = cy = W / 2
    lw = int(W * 0.05)
    n = 3
    span = W * 0.17
    step = W * 0.13
    group_shift = span * 0.5 + step   # центрируем всю тройку вокруг cx
    for i in range(n):
        t = i / (n - 1)
        col = tuple(int(ORANGE[j] + (LIGHT[j] - ORANGE[j]) * t * 0.55) for j in range(3))
        x0 = cx + i * step - group_shift        # вершина шеврона
        d.line(
            [(x0, cy - span), (x0 + span, cy), (x0, cy + span)],
            fill=col, width=lw, joint="curve",
        )
    finish(img, "C_шеврон")


# ---------- Концепт BR: спираль квадратов + буква R в центре ----------
def concept_BR(n_squares, r_frac, name):
    """n_squares внешних квадратов по спирали, в центре — оранжевая R.
    r_frac — высота R в долях W."""
    img = gradient_bg_fast()
    cx = cy = W / 2
    half0 = W * 0.36
    lw = int(W * 0.020)
    for i in range(n_squares):
        k = 1 - i * 0.16
        ang = i * 12
        half = half0 * k
        rad = half * 0.32
        layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        box = (cx - half, cy - half, cx + half, cy + half)
        t = i / max(n_squares - 1, 1)
        col = tuple(int(ORANGE[j] + (WARM[j] - ORANGE[j]) * t) for j in range(3))
        ld.rounded_rectangle(box, radius=rad, outline=col + (255,), width=lw)
        layer = layer.rotate(ang, resample=Image.BICUBIC, center=(cx, cy))
        img.paste(layer, (0, 0), layer)
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_BOLD, int(W * r_frac))
    bb = d.textbbox((0, 0), "R", font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) / 2 - bb[0]
    y = (W - th) / 2 - bb[1]
    d.text((x, y), "R", font=font, fill=ORANGE)
    finish(img, name)


# ---------- Горизонтальный wordmark: значок + «Rekurson» ----------
def concept_wordmark():
    """Для шапки/обложки/витрины (НЕ круглый аватар). 1600x480."""
    Sw, Hh = 1600, 480
    ws, hs = Sw * S, Hh * S
    # фон
    row = Image.new("RGB", (1, hs))
    px = row.load()
    for y in range(hs):
        t = y / (hs - 1)
        px[0, y] = tuple(int(DARK_TOP[j] + (DARK_BOT[j] - DARK_TOP[j]) * t) for j in range(3))
    img = row.resize((ws, hs))
    d = ImageDraw.Draw(img)
    # значок слева: 2 квадрата + R
    icx, icy = hs * 0.62, hs / 2
    half0 = hs * 0.34
    lw = int(hs * 0.030)
    for i in range(3):
        k = 1 - i * 0.18
        ang = i * 12
        half = half0 * k
        layer = Image.new("RGBA", (ws, hs), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        box = (icx - half, icy - half, icx + half, icy + half)
        t = i / 2
        col = tuple(int(ORANGE[j] + (WARM[j] - ORANGE[j]) * t) for j in range(3))
        ld.rounded_rectangle(box, radius=half * 0.32, outline=col + (255,), width=lw)
        layer = layer.rotate(ang, resample=Image.BICUBIC, center=(icx, icy))
        img.paste(layer, (0, 0), layer)
    fr = ImageFont.truetype(FONT_BOLD, int(hs * 0.26))
    bb = d.textbbox((0, 0), "R", font=fr)
    d.text((icx - (bb[2] - bb[0]) / 2 - bb[0], icy - (bb[3] - bb[1]) / 2 - bb[1]),
           "R", font=fr, fill=ORANGE)
    # надпись
    ft = ImageFont.truetype(FONT_BOLD, int(hs * 0.42))
    tb = d.textbbox((0, 0), "Rekurson", font=ft)
    tx = icx + half0 + hs * 0.20
    ty = (hs - (tb[3] - tb[1])) / 2 - tb[1]
    d.text((tx, ty), "Rekurson", font=ft, fill=LIGHT)
    out = img.resize((Sw, Hh), Image.LANCZOS)
    out.save(OUT / "logo_wordmark.png")
    print(f"logo_wordmark.png  {Sw}x{Hh}")


def concept_banner(Sw, Hh, name):
    """Широкая обложка Sw x Hh: значок (3 квадрата + R) слева + «Rekurson».
    Пропорции под требование kwork (>=1920x226)."""
    ws, hs = Sw * S, Hh * S
    row = Image.new("RGB", (1, hs))
    px = row.load()
    for y in range(hs):
        t = y / (hs - 1)
        px[0, y] = tuple(int(DARK_TOP[j] + (DARK_BOT[j] - DARK_TOP[j]) * t) for j in range(3))
    img = row.resize((ws, hs))
    d = ImageDraw.Draw(img)
    # значок слева, вписан по высоте
    half0 = hs * 0.36
    icx, icy = hs * 0.62, hs / 2
    lw = max(int(hs * 0.028), 2)
    for i in range(3):
        k = 1 - i * 0.18
        half = half0 * k
        layer = Image.new("RGBA", (ws, hs), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        box = (icx - half, icy - half, icx + half, icy + half)
        t = i / 2
        col = tuple(int(ORANGE[j] + (WARM[j] - ORANGE[j]) * t) for j in range(3))
        ld.rounded_rectangle(box, radius=half * 0.32, outline=col + (255,), width=lw)
        layer = layer.rotate(i * 12, resample=Image.BICUBIC, center=(icx, icy))
        img.paste(layer, (0, 0), layer)
    fr = ImageFont.truetype(FONT_BOLD, int(hs * 0.30))
    bb = d.textbbox((0, 0), "R", font=fr)
    d.text((icx - (bb[2] - bb[0]) / 2 - bb[0], icy - (bb[3] - bb[1]) / 2 - bb[1]),
           "R", font=fr, fill=ORANGE)
    ft = ImageFont.truetype(FONT_BOLD, int(hs * 0.46))
    tb = d.textbbox((0, 0), "Rekurson", font=ft)
    d.text((icx + half0 + hs * 0.30, (hs - (tb[3] - tb[1])) / 2 - tb[1]),
           "Rekurson", font=ft, fill=LIGHT)
    out = img.resize((Sw, Hh), Image.LANCZOS)
    out.save(OUT / f"{name}.png")
    print(f"{name}.png  {Sw}x{Hh}")


if __name__ == "__main__":
    concept_A()
    concept_B()
    concept_C()
    concept_BR(3, 0.40, "BR3_R")
    concept_BR(4, 0.30, "BR4_R")
    concept_wordmark()
    concept_banner(1920, 226, "banner_kwork")   # ровно под минимум kwork, без обрезки
    print("готово")
