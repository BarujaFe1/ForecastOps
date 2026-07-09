"""Generate demo seed CSV and placeholder PNG assets for ForecastOps."""

from __future__ import annotations

import math
import random
import struct
import zlib
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"
ASSETS = ROOT / "assets"
SHOTS = ASSETS / "screenshots"


def write_demo_csv() -> None:
    SEED.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    start = date(2024, 1, 1)
    rows = ["date,sku,units_sold,revenue,stock_on_hand,promo_flag,weekday"]
    sku = "SKU-DEMO-01"
    stock = 420
    for i in range(365):
        d = start + timedelta(days=i)
        wd = d.weekday()
        season = 18 + 6 * math.sin(2 * math.pi * i / 365)
        weekly = {0: 0.9, 1: 0.95, 2: 1.0, 3: 1.05, 4: 1.2, 5: 1.35, 6: 1.15}[wd]
        promo = 1 if (i % 28 in (5, 6) or i in (180, 181, 330, 331)) else 0
        noise = rng.gauss(0, 3.5)
        units = max(0, round(season * weekly * (1.35 if promo else 1.0) + noise))
        price = 42.5 if not promo else 36.0
        revenue = round(units * price, 2)
        stock = max(0, stock + rng.randint(0, 25) - units)
        if stock < 40:
            stock += 80
        rows.append(
            f"{d.isoformat()},{sku},{units},{revenue},{stock},{promo},{d.strftime('%A')}"
        )
    (SEED / "daily_sales_demo.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print("demo csv rows", len(rows) - 1)


def png(path: Path, w: int, h: int, paint) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            r, g, b = paint(x, y, w, h)
            raw.extend((r & 255, g & 255, b & 255))
    data = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def lerp(a: float, b: float, t: float) -> int:
    return int(a + (b - a) * t)


def clamp(v: float, lo: int = 0, hi: int = 255) -> int:
    return max(lo, min(hi, int(v)))


def icon_paint(x: int, y: int, w: int, h: int):
    cx, cy = w / 2, h / 2
    dx, dy = x - cx, y - cy
    dist = (dx * dx + dy * dy) ** 0.5
    t = dist / (w * 0.7)
    r = lerp(8, 20, t)
    g = lerp(45, 120, 1 - min(t, 1))
    b = lerp(70, 160, 1 - min(t, 1))
    for i, bh in enumerate((0.35, 0.55, 0.42, 0.72, 0.6)):
        bx0 = int(w * (0.28 + i * 0.09))
        bx1 = bx0 + int(w * 0.06)
        by1 = int(h * 0.72)
        by0 = int(by1 - h * bh)
        if bx0 <= x <= bx1 and by0 <= y <= by1:
            return (120, 230, 200)
    if 0.55 * w < x < 0.82 * w and 0.28 * h < y < 0.55 * h:
        yy = (y - 0.28 * h) / (0.27 * h)
        mid = 0.68 * w
        spread = (0.02 + 0.12 * yy) * w
        if abs(x - mid) < spread:
            return (lerp(r, 180, 0.5), lerp(g, 240, 0.4), lerp(b, 220, 0.3))
    if 210 < dist < 230:
        return (180, 245, 230)
    return (r, g, b)


def hero_paint(x: int, y: int, w: int, h: int):
    t = x / w
    r = lerp(6, 18, t)
    g = lerp(28, 70, y / h)
    b = lerp(48, 110, t)
    base = int(h * 0.62)
    series_y = base - int(40 * math.sin(x / 55.0) + 18 * math.sin(x / 17.0) + x * 0.02)
    if abs(y - series_y) < 28 + int(12 * (x / w)):
        return (clamp(r + 20), clamp(g + 70), clamp(b + 60))
    if abs(y - series_y) < 3:
        return (140, 245, 210)
    if x % 80 == 0 or y % 60 == 0:
        return (clamp(r + 10), clamp(g + 18), clamp(b + 25))
    if x < w * 0.22 and 40 < y < h - 40:
        return (clamp(r + 8), clamp(g + 25), clamp(b + 35))
    return (r, g, b)


def arch_paint(x: int, y: int, w: int, h: int):
    r, g, b = 10, 24, 40
    boxes = [
        (0.05, 0.35, 0.16, 0.30),
        (0.28, 0.35, 0.16, 0.30),
        (0.51, 0.35, 0.16, 0.30),
        (0.74, 0.35, 0.16, 0.30),
    ]
    for bx, by, bw, bh in boxes:
        x0, x1 = int(bx * w), int((bx + bw) * w)
        y0, y1 = int(by * h), int((by + bh) * h)
        if x0 <= x <= x1 and y0 <= y <= y1:
            if x0 + 3 <= x <= x1 - 3 and y0 + 3 <= y <= y1 - 3:
                return (18, 70, 90)
            return (90, 210, 180)
    if int(h * 0.48) <= y <= int(h * 0.52) and (
        int(0.21 * w) <= x <= int(0.28 * w)
        or int(0.44 * w) <= x <= int(0.51 * w)
        or int(0.67 * w) <= x <= int(0.74 * w)
    ):
        return (140, 230, 200)
    if y < 40 or y > h - 40:
        return (8, 18, 30)
    return (r, g, b)


def social_paint(x: int, y: int, w: int, h: int):
    t = x / w
    r = lerp(8, 22, t)
    g = lerp(35, 90, y / h)
    b = lerp(55, 120, t)
    series_y = int(h * 0.55) - int(30 * math.sin(x / 40.0))
    if abs(y - series_y) < 20:
        return (100, 220, 190)
    if abs(y - series_y) < 2:
        return (200, 255, 235)
    if x < 80:
        return (12, 50, 70)
    return (r, g, b)


def make_shot(name: str, base: tuple[int, int, int]) -> None:
    br, bg, bb = base

    def paint(x: int, y: int, w: int, h: int):
        r = br + (x * 20) // w
        g = bg + (y * 30) // h
        b = bb + ((x + y) * 15) // (w + h)
        if y < 48:
            return (clamp(r + 10), clamp(g + 20), clamp(b + 25))
        if 70 < y < 180 and 40 < x < w - 40:
            return (clamp(r + 25), clamp(g + 55), clamp(b + 45))
        if 210 < y < 520 and 40 < x < int(w * 0.62):
            sy = 360 - int(40 * math.sin(x / 35.0))
            if abs(y - sy) < 18:
                return (110, 230, 200)
            return (clamp(r + 8), clamp(g + 18), clamp(b + 22))
        if 210 < y < 520 and int(w * 0.66) < x < w - 40:
            return (clamp(r + 18), clamp(g + 35), clamp(b + 30))
        return (clamp(r), clamp(g), clamp(b))

    png(SHOTS / name, 1400, 860, paint)


def main() -> None:
    write_demo_csv()
    png(ASSETS / "icon.png", 512, 512, icon_paint)
    png(ASSETS / "hero-cover.png", 1600, 900, hero_paint)
    png(ASSETS / "architecture-pipeline.png", 1400, 700, arch_paint)
    png(ASSETS / "social-preview.png", 1280, 640, social_paint)
    shots = [
        ("01-forecast-cockpit.png", (12, 40, 60)),
        ("02-backtesting-board.png", (14, 48, 70)),
        ("03-model-comparison.png", (16, 55, 78)),
        ("04-interval-fan-chart.png", (10, 36, 58)),
        ("05-scenario-simulator.png", (18, 60, 82)),
        ("06-recommendation-cards.png", (12, 44, 66)),
        ("07-executive-memo.png", (20, 50, 72)),
        ("08-pdf-action-plan.png", (15, 42, 64)),
    ]
    for name, base in shots:
        make_shot(name, base)
    print("assets written")
    for p in sorted(ASSETS.rglob("*.png")):
        print(p.relative_to(ROOT), p.stat().st_size)


if __name__ == "__main__":
    main()
