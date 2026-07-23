# -*- coding: utf-8 -*-
"""Сборка финальной обложки кворка: сгенерированная 3D-сцена (фон) + наша типографика.

Гибрид: робота/сцену генерит нейросеть-генератор изображений, макет и текст —
этот скрипт. Текст рисуется на слое 2x и уменьшается LANCZOS (гладкие края),
фон при этом не пересжимается.

Запуск: python compose_cover.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
_FD = "C:/Users/MSI/AppData/Local/CapCut/User Data/Resources/Font/SystemFont"
FB = f"{_FD}/CapCutSansText-Bold.otf"     # латиница (R / Rekurson)
NOTO = f"{_FD}/NotoSans-Regular.ttf"      # кириллица (жирность — stroke_width)

ORANGE = (245, 166, 35)
WARM = (0xf7, 0xd2, 0x82)
LIGHT = (0xf2, 0xf4, 0xf7)
DARKTXT = (0x1b, 0x1f, 0x26)

S = 2  # супер-сэмплинг слоя с текстом


def font(path, px):
    return ImageFont.truetype(path, int(px))


def wrap(d, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        test = (cur + " " + wd).strip()
        if d.textlength(test, font=fnt) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def brand_badge(d, x, y, sz):
    """Значок Rekurson (2 квадрата + R) + надпись."""
    lw = max(int(sz * 0.11), 2)
    for i in range(2):
        half = sz * (1 - i * 0.22)
        col = ORANGE if i == 0 else WARM
        d.rounded_rectangle((x - half, y - half, x + half, y + half),
                            radius=half * 0.32, outline=col, width=lw)
    fr = font(FB, sz * 0.95)
    bb = d.textbbox((0, 0), "R", font=fr)
    d.text((x - (bb[2] - bb[0]) / 2 - bb[0], y - (bb[3] - bb[1]) / 2 - bb[1]),
           "R", font=fr, fill=ORANGE)
    ft = font(FB, sz * 1.20)
    bt = d.textbbox((0, 0), "Rekurson", font=ft)
    d.text((x + sz + sz * 0.55, y - (bt[3] - bt[1]) / 2 - bt[1]), "Rekurson", font=ft, fill=LIGHT)


def compose(bg_path, title, subtitle, badge_text, platform, out_name):
    bg = Image.open(bg_path).convert("RGB")
    W, H = bg.size
    w, h = W * S, H * S

    # мягкое затемнение слева — гарантирует читаемость текста поверх сцены
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sp = shade.load()
    for x in range(int(W * 0.62)):
        a = int(120 * (1 - x / (W * 0.62)) ** 1.4)
        for y in range(H):
            sp[x, y] = (5, 7, 10, a)
    bg.paste(shade, (0, 0), shade)

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    left = w * 0.055
    max_w = w * 0.38

    # --- адаптивная раскладка: подбираем кегль, чтобы блок влез над брендом ---
    bsz = h * 0.061                       # размер бренд-значка
    top, bottom = h * 0.11, h * 0.78      # рабочая зона текста (ниже — бренд)
    gap1, gap2 = h * 0.025, h * 0.035
    scale = 1.0
    for _ in range(10):
        ft = font(NOTO, h * 0.098 * scale)
        fs = font(NOTO, h * 0.043 * scale)
        fb = font(NOTO, h * 0.042 * scale)
        pad = h * 0.024 * scale
        t_lines = wrap(d, title, ft, max_w)
        s_lines = wrap(d, subtitle, fs, max_w)
        bh = fb.size + pad * 1.6
        total = (len(t_lines) * ft.size * 1.12 + gap1
                 + len(s_lines) * fs.size * 1.32 + gap2 + bh)
        if total <= bottom - top:
            break
        scale *= 0.93
    y = top + ((bottom - top) - total) / 2   # центрируем блок по вертикали

    # заголовок
    sw = max(int(ft.size * 0.035), 2)
    for ln in t_lines:
        d.text((left, y), ln, font=ft, fill=ORANGE, stroke_width=sw, stroke_fill=ORANGE)
        y += ft.size * 1.12

    # подзаголовок
    y += gap1
    for ln in s_lines:
        d.text((left, y), ln, font=fs, fill=LIGHT)
        y += fs.size * 1.32

    # плашки: оффер (заливка) + платформа (контур)
    y += gap2
    bsw = max(int(fb.size * 0.03), 1)
    tw = d.textlength(badge_text, font=fb)
    d.rounded_rectangle((left, y, left + tw + pad * 2, y + bh), radius=h * 0.018, fill=ORANGE)
    d.text((left + pad, y + pad * 0.6), badge_text, font=fb, fill=DARKTXT,
           stroke_width=bsw, stroke_fill=DARKTXT)
    if platform:
        px = left + tw + pad * 2 + w * 0.018
        pw = d.textlength(platform, font=fb)
        d.rounded_rectangle((px, y, px + pw + pad * 2, y + bh), radius=h * 0.018,
                            outline=ORANGE, width=max(int(h * 0.005), 2))
        d.text((px + pad, y + pad * 0.6), platform, font=fb, fill=ORANGE)

    # бренд внизу (крупнее — по правке Романа 21.07)
    brand_badge(d, left + bsz, h * 0.872, bsz)

    ov = ov.resize((W, H), Image.LANCZOS)
    bg.paste(ov, (0, 0), ov)
    p = OUT / f"{out_name}.png"
    bg.save(p)
    print(f"{out_name}.png  {W}x{H}")


if __name__ == "__main__":
    # Кворк 1 — Telegram-бот поддержки
    # «Telegram» вынесен в заголовок (правка 23.07): на витрине покупатель видит обложку,
    # а «AI-бот» не читается как «бот в Telegram». Плашки-платформы по-прежнему нет —
    # она перекрывала иконку в сцене. Подзаголовок укорочен: прежний (78 знаков) не влезал
    # в max_w и рвался на «Не / выдумывает».
    compose(OUT / "gen_robot_kwork1.jpg",
            "Telegram-бот поддержки",
            "Отвечает клиентам 24/7 по вашей базе знаний, а чего не знает — передаёт оператору.",
            "Демо до оплаты",
            None,
            "cover_kwork1_final")
    # Кворк 2 — бот приёма заявок (пока на той же сцене; заменить, когда будет своя)
    compose(OUT / "gen_robot_kwork1.jpg",
            "Telegram-бот заявок",
            "Клиент пишет как удобно — ИИ соберёт имя, телефон и задачу в таблицу.",
            "Демо до оплаты",
            None,
            "cover_kwork2_final")
    # Кворк 4 — автоматизация под ключ
    compose(OUT / "gen_robot_kwork1.jpg",
            "Автоматизация под ключ",
            "Боты, таблицы, парсинг, интеграции. Опишите процесс — верну вам часы.",
            "Оценка бесплатно",
            None,
            "cover_kwork4_final")
    # Кворк 3 — мониторинг цен
    compose(OUT / "gen_robot_kwork1.jpg",
            "Мониторинг цен",
            "Конкурент изменил цену — алерт в Telegram. История замеров в таблице.",
            "Демо до оплаты",
            None,
            "cover_kwork3_final")
    # Кворк 5 — парсинг сайтов
    compose(OUT / "gen_robot_kwork1.jpg",
            "Парсинг сайтов",
            "Товары, объявления, новости, контакты — соберу в готовую таблицу.",
            "Демо до оплаты",
            None,
            "cover_kwork5_final")
    print("готово")
