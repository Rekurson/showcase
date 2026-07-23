# -*- coding: utf-8 -*-
"""Обложки кворков Rekurson для kwork. Брендовая гамма, крупный читаемый текст,
без контактов/водяных знаков/кислотных цветов (требования модерации kwork).

Размер 1200x800 (горизонтальная карточка ленты). Супер-сэмплинг S=2.
Запуск: python covers.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(__file__).resolve().parent
_FD = "C:/Users/MSI/AppData/Local/CapCut/User Data/Resources/Font/SystemFont"
FB = f"{_FD}/CapCutSansText-Bold.otf"     # только латиница (для «R»/«Rekurson»)
NOTO = f"{_FD}/NotoSans-Regular.ttf"      # кириллица; жирность — через stroke_width

W, H = 1200, 800
S = 2
w, h = W * S, H * S

ORANGE = (245, 166, 35)
WARM = (0xf7, 0xd2, 0x82)
DARK_TOP = (0x25, 0x2b, 0x36)
DARK_BOT = (0x11, 0x14, 0x1a)
LIGHT = (0xf2, 0xf4, 0xf7)
MUTED = (0x8a, 0x97, 0xa8)
CARD = (0x2b, 0x31, 0x3a)


def bg():
    row = Image.new("RGB", (1, h))
    px = row.load()
    for y in range(h):
        t = y / (h - 1)
        px[0, y] = tuple(int(DARK_TOP[j] + (DARK_BOT[j] - DARK_TOP[j]) * t) for j in range(3))
    return row.resize((w, h))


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


def brand_badge(img, d, x, y):
    """Мини-значок Rekurson (2 квадрата + R) + подпись, для угла обложки."""
    sz = h * 0.052
    lw = max(int(sz * 0.10), 2)
    for i in range(2):
        half = sz * (1 - i * 0.22)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        col = ORANGE if i == 0 else WARM
        ld.rounded_rectangle((x - half, y - half, x + half, y + half),
                             radius=half * 0.32, outline=col + (255,), width=lw)
        layer = layer.rotate(i * 12, resample=Image.BICUBIC, center=(x, y))
        img.paste(layer, (0, 0), layer)
    fr = font(FB, sz * 0.9)
    bb = d.textbbox((0, 0), "R", font=fr)
    d.text((x - (bb[2] - bb[0]) / 2 - bb[0], y - (bb[3] - bb[1]) / 2 - bb[1]),
           "R", font=fr, fill=ORANGE)
    ft = font(FB, sz * 1.15)
    d.text((x + sz + h * 0.02, y - font(FB, sz * 1.15).size * 0.62),
           "Rekurson", font=ft, fill=LIGHT)


def chat_illustration(img, d, cx, cy):
    """Стилизованный чат: входящий пузырь, ответ бота, знак «готово»."""
    bw = w * 0.30
    # входящий (серый) — вопрос клиента
    x0, y0 = cx - bw * 0.55, cy - h * 0.26
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + h * 0.15), radius=h * 0.03, fill=CARD)
    for k, frac in enumerate([0.72, 0.5]):
        yy = y0 + h * 0.045 + k * h * 0.045
        d.rounded_rectangle((x0 + w * 0.02, yy, x0 + w * 0.02 + bw * frac, yy + h * 0.022),
                            radius=h * 0.011, fill=MUTED)
    # ответ бота (оранжевый) — со сдвигом вправо
    x1, y1 = cx - bw * 0.15, cy + h * 0.02
    d.rounded_rectangle((x1, y1, x1 + bw, y1 + h * 0.17), radius=h * 0.03, fill=ORANGE)
    for k, frac in enumerate([0.8, 0.62, 0.4]):
        yy = y1 + h * 0.04 + k * h * 0.042
        d.rounded_rectangle((x1 + w * 0.02, yy, x1 + w * 0.02 + bw * frac, yy + h * 0.02),
                            radius=h * 0.01, fill=(0x1b, 0x1f, 0x26))
    # кружок «готово» с галочкой
    r = h * 0.075
    ccx, ccy = x1 + bw + w * 0.005, y1 + h * 0.17 + r * 0.2
    d.ellipse((ccx - r, ccy - r, ccx + r, ccy + r), fill=WARM)
    d.line([(ccx - r * 0.42, ccy + r * 0.02), (ccx - r * 0.08, ccy + r * 0.38),
            (ccx + r * 0.45, ccy - r * 0.35)],
           fill=(0x1b, 0x1f, 0x26), width=int(r * 0.22), joint="curve")


def robot_illustration(img, d, cx, cy):
    """Минималистичный робот-иконка: голова, антенна, глаза, рот-решётка."""
    hw, hh = w * 0.115, h * 0.155
    lw = max(int(h * 0.011), 3)
    # антенна
    d.line([(cx, cy - hh - h * 0.065), (cx, cy - hh + lw)], fill=ORANGE, width=lw)
    r = h * 0.021
    d.ellipse((cx - r, cy - hh - h * 0.065 - r, cx + r, cy - hh - h * 0.065 + r), fill=ORANGE)
    # уши
    ew = w * 0.022
    d.rounded_rectangle((cx - hw - ew, cy - h * 0.035, cx - hw + lw, cy + h * 0.035),
                        radius=ew * 0.4, fill=WARM)
    d.rounded_rectangle((cx + hw - lw, cy - h * 0.035, cx + hw + ew, cy + h * 0.035),
                        radius=ew * 0.4, fill=WARM)
    # голова
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=h * 0.05,
                        fill=CARD, outline=ORANGE, width=lw)
    # глаза с тёмным зрачком
    er, ex = h * 0.031, w * 0.05
    for sx in (-ex, ex):
        d.ellipse((cx + sx - er, cy - h * 0.05 - er, cx + sx + er, cy - h * 0.05 + er), fill=ORANGE)
        pr = er * 0.42
        d.ellipse((cx + sx - pr, cy - h * 0.05 - pr, cx + sx + pr, cy - h * 0.05 + pr),
                  fill=(0x1b, 0x1f, 0x26))
    # рот-решётка
    mw, mh, my = w * 0.10, h * 0.032, cy + h * 0.055
    d.rounded_rectangle((cx - mw / 2, my, cx + mw / 2, my + mh), radius=mh * 0.4,
                        fill=(0x1b, 0x1f, 0x26))
    for i in range(1, 5):
        xx = cx - mw / 2 + mw * i / 5
        d.line([(xx, my), (xx, my + mh)], fill=CARD, width=max(int(lw * 0.6), 2))


def shaded_sphere(R, base, light=(-0.45, -0.55, 0.7)):
    """Псевдо-3D шар: диффуз (Ламберт) + блик + мягкий край. Возвращает RGBA."""
    R = int(R)
    D = 2 * R
    ys, xs = np.mgrid[0:D, 0:D]
    x = (xs - R + 0.5) / R
    y = (ys - R + 0.5) / R
    r2 = x * x + y * y
    z = np.sqrt(np.clip(1 - r2, 0, 1))
    L = np.array(light, float)
    L /= np.linalg.norm(L)
    ndl = x * L[0] + y * L[1] + z * L[2]
    dif = np.clip(ndl, 0, 1)
    shade = 0.28 + 0.72 * dif
    rz = 2 * ndl * z - L[2]                 # specular (reflect·view)
    spec = np.clip(rz, 0, 1) ** 28
    base = np.array(base, float)
    col = np.clip(base[None, None, :] * shade[..., None] + 255 * spec[..., None] * 0.55, 0, 255)
    rr = np.sqrt(r2)
    alpha = np.clip((1 - rr) * R, 0, 1) * 255
    rgba = np.zeros((D, D, 4))
    rgba[..., :3] = col
    rgba[..., 3] = alpha
    return Image.fromarray(rgba.astype("uint8"), "RGBA")


def _ellipsoid(Rx, Ry, base, light=(-0.45, -0.55, 0.7)):
    """Обтекаемый овалоид с 3D-шейдингом (растянутая по вертикали сфера)."""
    s = shaded_sphere(max(Rx, Ry), base, light)
    return s.resize((int(2 * Rx), int(2 * Ry)), Image.LANCZOS)


def robot3d(img, cx, cy, R):
    """Футуристичный робот-ассистент: обтекаемая капсула, визор-забрало,
    компактные светящиеся глаза, боковые сенсорные модули (без антенны)."""
    Rx, Ry = R * 0.90, R * 1.10
    # контактная тень
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - Rx * 0.85, cy + Ry * 0.72, cx + Rx * 0.85, cy + Ry * 1.05),
                               fill=(0, 0, 0, 130))
    img.paste(sh, (0, 0), sh.filter(ImageFilter.GaussianBlur(R * 0.10)))
    # боковые сенсорные модули (за головой, выглядывают по бокам)
    mr = R * 0.30
    mod = _ellipsoid(mr * 0.7, mr, (198, 128, 30))
    for sx in (-1, 1):
        mx = cx + sx * Rx * 0.92
        img.paste(mod, (int(mx - mr * 0.7), int(cy - mr + R * 0.04)), mod)
        # светящийся индикатор на модуле
        gl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse((mx - R * 0.07, cy + R * 0.04 - R * 0.07,
                                    mx + R * 0.07, cy + R * 0.04 + R * 0.07),
                                   fill=(255, 210, 120, 220))
        img.paste(gl, (0, 0), gl.filter(ImageFilter.GaussianBlur(R * 0.03)))
    # голова-капсула (овалоид)
    head = _ellipsoid(Rx, Ry, ORANGE)
    img.paste(head, (int(cx - Rx), int(cy - Ry)), head)
    # мягкий верхний блик (глянец капсулы)
    hl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse((cx - Rx * 0.55, cy - Ry * 0.75, cx - Rx * 0.05, cy - Ry * 0.30),
                               fill=(255, 255, 255, 60))
    img.paste(hl, (0, 0), hl.filter(ImageFilter.GaussianBlur(R * 0.06)))
    # визор-забрало: тонкая тёмная обтекаемая капсула
    vw, vh = Rx * 0.74, R * 0.24
    vy = cy - R * 0.06
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx - vw, vy - vh, cx + vw, vy + vh), radius=vh, fill=(0x11, 0x15, 0x1c))
    # свечение рамки визора
    rim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle((cx - vw, vy - vh, cx + vw, vy + vh), radius=vh,
                                          outline=(255, 200, 110, 150), width=max(int(R * 0.022), 2))
    img.paste(rim, (0, 0), rim.filter(ImageFilter.GaussianBlur(R * 0.02)))
    # неоновое свечение глаз
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ex_off = vw * 0.46
    for sx in (-ex_off, ex_off):
        gd.ellipse((cx + sx - R * 0.16, vy - R * 0.16, cx + sx + R * 0.16, vy + R * 0.16),
                   fill=(255, 190, 90, 150))
    img.paste(glow, (0, 0), glow.filter(ImageFilter.GaussianBlur(R * 0.05)))
    # компактные глаза (мягкие вертикальные овалы) с бликом
    d = ImageDraw.Draw(img)
    ew, eh = R * 0.085, R * 0.135
    for sx in (-ex_off, ex_off):
        ex = cx + sx
        d.ellipse((ex - ew, vy - eh, ex + ew, vy + eh), fill=(255, 224, 150))
        d.ellipse((ex - ew * 0.5, vy - eh * 0.75, ex + ew * 0.1, vy - eh * 0.15),
                  fill=(255, 255, 255))


def phone_mockup(img, d, cx, cy):
    """Мокап телефона с перепиской бот↔клиент — «живой продукт», премиальнее клипарта."""
    pw, ph = w * 0.255, h * 0.80
    x0, y0 = cx - pw / 2, cy - ph / 2
    # мягкая тень
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((x0 + h * 0.02, y0 + h * 0.03, x0 + pw + h * 0.02, y0 + ph + h * 0.03),
                         radius=pw * 0.13, fill=(0, 0, 0, 150))
    sh = sh.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(h * 0.02))
    img.paste(sh, (0, 0), sh)
    # корпус
    d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=pw * 0.13, fill=(0x2c, 0x32, 0x3c))
    m = pw * 0.035
    sx0, sy0, sx1, sy1 = x0 + m, y0 + m, x0 + pw - m, y0 + ph - m
    sw = sx1 - sx0
    d.rounded_rectangle((sx0, sy0, sx1, sy1), radius=pw * 0.10, fill=(0x13, 0x16, 0x1c))
    # шапка чата
    hh = ph * 0.085
    d.rounded_rectangle((sx0, sy0, sx1, sy0 + hh + pw * 0.10), radius=pw * 0.10, fill=(0x20, 0x25, 0x2e))
    d.rectangle((sx0, sy0 + hh, sx1, sy0 + hh + 2), fill=(0x20, 0x25, 0x2e))
    av = hh * 0.34
    acx, acy = sx0 + sw * 0.13, sy0 + hh * 0.55
    d.ellipse((acx - av, acy - av, acx + av, acy + av), fill=ORANGE)
    frr = font(FB, av * 1.2)
    bbr = d.textbbox((0, 0), "R", font=frr)
    d.text((acx - (bbr[2] - bbr[0]) / 2 - bbr[0], acy - (bbr[3] - bbr[1]) / 2 - bbr[1]),
           "R", font=frr, fill=(0x1b, 0x1f, 0x26))
    fn = font(NOTO, hh * 0.30)
    d.text((acx + av + sw * 0.04, acy - hh * 0.30), "Бот поддержки", font=fn, fill=LIGHT)
    fo = font(NOTO, hh * 0.22)
    d.ellipse((acx + av + sw * 0.04, acy + hh * 0.06, acx + av + sw * 0.04 + hh * 0.12,
               acy + hh * 0.06 + hh * 0.12), fill=(0x4a, 0xd2, 0x95))
    d.text((acx + av + sw * 0.04 + hh * 0.20, acy + hh * 0.0), "онлайн", font=fo, fill=(0x8a, 0x97, 0xa8))

    # пузыри
    def bubble(text, top, right, fill, txtcol):
        fbub = font(NOTO, ph * 0.026)
        maxw = sw * 0.66
        lines = wrap(d, text, fbub, maxw - sw * 0.06)
        tw = max(d.textlength(ln, font=fbub) for ln in lines)
        bw = tw + sw * 0.06
        bhh = len(lines) * fbub.size * 1.3 + sw * 0.05
        bx = sx1 - sw * 0.04 - bw if right else sx0 + sw * 0.04
        r = pw * 0.06
        d.rounded_rectangle((bx, top, bx + bw, top + bhh), radius=r, fill=fill)
        yy = top + sw * 0.025
        for ln in lines:
            d.text((bx + sw * 0.03, yy), ln, font=fbub, fill=txtcol)
            yy += fbub.size * 1.3
        return top + bhh

    yb = sy0 + hh + pw * 0.16
    yb = bubble("Здравствуйте! Как оформить возврат?", yb, True, (0x2b, 0x31, 0x3a), LIGHT) + ph * 0.03
    yb = bubble("По закону — 14 дней с момента получения. Оформить заявку на возврат?", yb, False, ORANGE, (0x1b, 0x1f, 0x26)) + ph * 0.03
    yb = bubble("Да, оформите", yb, True, (0x2b, 0x31, 0x3a), LIGHT) + ph * 0.03
    yb = bubble("Готово! Заявка №1024 создана, инструкция отправлена.", yb, False, ORANGE, (0x1b, 0x1f, 0x26)) + ph * 0.03
    # строка ввода
    iby = sy1 - ph * 0.075
    d.rounded_rectangle((sx0 + sw * 0.04, iby, sx1 - sw * 0.04, iby + ph * 0.045),
                        radius=ph * 0.025, fill=(0x22, 0x27, 0x30))
    fi = font(NOTO, ph * 0.022)
    d.text((sx0 + sw * 0.08, iby + ph * 0.010), "Сообщение…", font=fi, fill=(0x6a, 0x74, 0x82))


def cover(title, subtitle, badge_text, name, platform=None, robot=False, phone=False):
    img = bg()
    d = ImageDraw.Draw(img)
    left = w * 0.06
    max_w = w * 0.52
    # заголовок (Noto + обводка = псевдо-жирный)
    ft = font(NOTO, h * 0.105)
    sw = max(int(ft.size * 0.035), 2)
    lines = wrap(d, title, ft, max_w)
    y = h * 0.16
    for ln in lines:
        d.text((left, y), ln, font=ft, fill=ORANGE, stroke_width=sw, stroke_fill=ORANGE)
        y += ft.size * 1.12
    # подзаголовок
    y += h * 0.03
    fs = font(NOTO, h * 0.05)
    for ln in wrap(d, subtitle, fs, max_w):
        d.text((left, y), ln, font=fs, fill=LIGHT)
        y += fs.size * 1.3
    # плашка-оффер (оранжевая, заливка)
    y += h * 0.04
    fb = font(NOTO, h * 0.048)
    bsw = max(int(fb.size * 0.03), 1)
    tw = d.textlength(badge_text, font=fb)
    pad = h * 0.028
    bh = fb.size + pad * 1.6
    d.rounded_rectangle((left, y, left + tw + pad * 2, y + bh), radius=h * 0.02, fill=ORANGE)
    d.text((left + pad, y + pad * 0.6), badge_text, font=fb, fill=(0x1b, 0x1f, 0x26),
           stroke_width=bsw, stroke_fill=(0x1b, 0x1f, 0x26))
    # плашка платформы (контурная) справа от оффера
    if platform:
        px = left + tw + pad * 2 + w * 0.02
        pw = d.textlength(platform, font=fb)
        d.rounded_rectangle((px, y, px + pw + pad * 2, y + bh), radius=h * 0.02,
                            outline=ORANGE, width=max(int(h * 0.006), 2))
        d.text((px + pad, y + pad * 0.6), platform, font=fb, fill=ORANGE)
    # иллюстрация справа
    if phone:
        if robot:                       # робот выглядывает ИЗ-ЗА телефона — рисуем первым
            robot3d(img, w * 0.635, h * 0.40, h * 0.150)
        phone_mockup(img, d, w * 0.80, h * 0.50)
    elif robot:
        robot_illustration(img, d, w * 0.76, h * 0.44)
    else:
        chat_illustration(img, d, w * 0.72, h * 0.42)
    # бренд в углу
    brand_badge(img, d, w * 0.10, h * 0.90)
    out = img.resize((W, H), Image.LANCZOS)
    out.save(OUT / f"{name}.png")
    print(f"{name}.png  {W}x{H}")


if __name__ == "__main__":
    cover("AI-бот поддержки",
          "Отвечает клиентам 24/7 по вашей базе знаний. Не выдумывает — зовёт оператора.",
          "Демо до оплаты",
          "cover_kwork1",
          platform="Telegram",
          phone=True,
          robot=True)
    print("готово")
