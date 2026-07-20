# -*- coding: utf-8 -*-
"""Собирает автономный index.html: {{IMG:путь}} -> data:URI.

Пути в шаблоне — относительно Portfolio/. Скриншоты-карточки ужимаются по ширине,
узлы схемы остаются в исходном разрешении (мелкий текст в пузырях).
Запуск: python showcase/build.py
"""
import base64
import io
import re
from pathlib import Path

from PIL import Image

PORTFOLIO = Path(__file__).resolve().parent.parent
SRC = PORTFOLIO / "showcase" / "index.src.html"
OUT = PORTFOLIO / "showcase" / "index.html"

MAX_W = 520          # карточки-скриншоты
MAX_W_NODES = 590    # узлы схемы — исходная ширина
JPEG_Q = 82


def encode(rel: str) -> str:
    path = PORTFOLIO / rel
    if not path.exists():
        raise FileNotFoundError(path)

    if path.suffix.lower() == ".png":
        return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()

    im = Image.open(path).convert("RGB")
    limit = MAX_W_NODES if "/nodes/" in rel else MAX_W
    if im.width > limit:
        im = im.resize((limit, round(im.height * limit / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=JPEG_Q, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


html = SRC.read_text(encoding="utf-8")
used = []


def sub(m: re.Match) -> str:
    rel = m.group(1)
    used.append(rel)
    return encode(rel)


html = re.sub(r"\{\{IMG:([^}]+)\}\}", sub, html)
OUT.write_text(html, encoding="utf-8")

print(f"вшито картинок: {len(used)}")
for r in used:
    print("  -", r)
print(f"{OUT.name}: {OUT.stat().st_size / 1024:.0f} КБ")
