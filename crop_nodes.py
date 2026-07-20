# -*- coding: utf-8 -*-
"""Нарезка узлов схемы кейса 1 из скриншотов телефона в showcase/nodes/.

Узлы схемы — это вырезанные полосы (по координатам Y, ширина полная) из полных
скриншотов бота заявок. Координаты привязаны к КОНКРЕТНОЙ съёмке (кадры 590x1280,
съёмка 21.07). При пересъёмке кадров координаты подобрать заново: границы бабла
удобно искать по яркости столбца у левого края (см. историю в чате).

Запуск: python showcase/crop_nodes.py   (из папки Portfolio)
"""
from pathlib import Path

from PIL import Image

PORTFOLIO = Path(__file__).resolve().parent.parent
SCREENS = PORTFOLIO / "tg-lead-bot" / "screens"
OUT = PORTFOLIO / "showcase" / "nodes"
OUT.mkdir(parents=True, exist_ok=True)

# (исходный кадр, y0, y1, имя узла)
CROPS = [
    ("01_описание_бота.jpg",        162,  608, "lead_01_описание"),       # карточка «Что умеет» + иллюстрация
    ("02_заявка_доспрос_сводка.jpg", 495,  665, "lead_02_свободный_текст"),  # реплика клиента + ответ бота
    ("02_заявка_доспрос_сводка.jpg", 862, 1170, "lead_03_сводка"),        # «Проверьте заявку» + кнопки
    ("03_заявка_отправлена.jpg",    1055, 1175, "lead_04_отправлено"),    # «Заявка отправлена»
]

for src, y0, y1, name in CROPS:
    im = Image.open(SCREENS / src)
    im.crop((0, y0, im.width, y1)).save(OUT / f"{name}.jpg", quality=90)
    print(f"{name}.jpg  {im.width}x{y1 - y0}  из {src}")
