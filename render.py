#!/usr/bin/env python3
"""Render the News Image 4 Dec 2026 front page (1024x1024 PNG).

Drawn at 2x and downscaled for crisp text. Deterministic: same bytes
on every run. All stories happened or were first reported on Friday
4 December 2026; rejected items sit in the DATE CHECK strip only.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
W = H = 1024 * S

NAVY = (20, 39, 61)
NAVY2 = (27, 52, 79)
CREAM = (246, 239, 224)
PAPER = (255, 253, 246)
INK = (26, 26, 26)
MUTED = (92, 86, 76)
RED = (179, 39, 30)
GOLD = (201, 162, 39)
LINE = (214, 203, 178)
GREEN = (31, 122, 63)
BLUE = (28, 84, 160)
AMBER = (176, 116, 16)
PURPLE = (106, 62, 150)

FONT_DIR = "/usr/share/fonts/truetype/noto"
SERIF_B = os.path.join(FONT_DIR, "NotoSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "NotoSerif-Regular.ttf")
SANS = os.path.join(FONT_DIR, "NotoSans-Regular.ttf")
SANS_B = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")
SANS_SB = os.path.join(FONT_DIR, "NotoSans-SemiBold.ttf")

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, int(size * S))
    return _cache[key]


def tw(draw, text, fnt):
    return draw.textlength(text, font=fnt) / S


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(draw, x, y, s, fnt, fill=INK, anchor="la"):
    draw.text((x * S, y * S), s, font=fnt, fill=fill, anchor=anchor)


def rect(draw, box, fill=None, outline=None, width=1, radius=0):
    x0, y0, x1, y1 = [v * S for v in box]
    if radius:
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius * S,
                               fill=fill, outline=outline,
                               width=max(1, int(width * S)))
    else:
        draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline,
                       width=max(1, int(width * S)))


def line(draw, pts, fill=INK, width=1):
    draw.line([(x * S, y * S) for x, y in pts], fill=fill,
              width=max(1, int(width * S)))


def poly(draw, pts, fill):
    draw.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def ellipse(draw, box, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = [v * S for v in box]
    draw.ellipse([x0, y0, x1, y1], fill=fill, outline=outline,
                 width=max(1, int(width * S)))


def pill(draw, x_right, y, label, color):
    fnt = font(SANS_B, 8.5)
    w = tw(draw, label, fnt) + 12
    rect(draw, (x_right - w, y, x_right, y + 14), fill=color, radius=3)
    text(draw, x_right - w / 2, y + 7, label, fnt,
         fill=(255, 255, 255), anchor="mm")
    return w


def badge(draw, x, y, num):
    ellipse(draw, (x, y, x + 20, y + 20), fill=RED)
    text(draw, x + 10, y + 10, str(num), font(SANS_B, 11),
         fill=(255, 255, 255), anchor="mm")


STATUS_COLORS = {
    "CONFIRMED": GREEN,
    "OFFICIAL": BLUE,
    "CLAIM": AMBER,
    "TODAY": PURPLE,
}


# ---------------------------------------------------------------- scenes
# Each scene draws inside box (x, y, w, h) and stays clipped by the caller.

def scene_kyiv(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(24, 34, 54))
    # skyline
    for i, (bx, bw, bh) in enumerate([
            (0.52, 0.10, 0.62), (0.64, 0.08, 0.80), (0.74, 0.11, 0.55),
            (0.87, 0.09, 0.72)]):
        rect(d, (x + bx * w, y + h - bh * h, x + (bx + bw) * w, y + h),
             fill=(38, 52, 78))
        for r in range(3):
            for c in range(2):
                wx = x + (bx + 0.015 + c * 0.035) * w
                wy = y + h - bh * h + 6 + r * 11
                if wy < y + h - 8:
                    rect(d, (wx, wy, wx + 4, wy + 5), fill=(240, 205, 120))
    # half-mast flag
    fx = x + 34
    line(d, [(fx, y + 6), (fx, y + h - 4)], fill=(200, 200, 200), width=1.6)
    rect(d, (fx + 1, y + 16, fx + 34, y + 24), fill=(0, 91, 187))
    rect(d, (fx + 1, y + 24, fx + 34, y + 32), fill=(255, 213, 0))
    text(d, fx + 42, y + 17, "13 candles, 13 lives", font(SANS_SB, 10),
         fill=(235, 230, 215))
    # candles row
    for i in range(13):
        cx = x + 36 + i * 13.5
        if cx > x + w - 14:
            break
        rect(d, (cx, y + h - 16, cx + 5, y + h - 4), fill=(245, 240, 225))
        ellipse(d, (cx + 0.8, y + h - 23, cx + 4.2, y + h - 16),
                fill=(255, 176, 66))


def scene_india(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(238, 245, 236))
    bx, bw = x + 26, 118
    poly(d, [(bx, y + 24), (bx + bw / 2, y + 7), (bx + bw, y + 24)],
         fill=(31, 110, 66))
    rect(d, (bx, y + 24, bx + bw, y + 28), fill=(31, 110, 66))
    for i in range(5):
        cx = bx + 8 + i * 24
        rect(d, (cx, y + 30, cx + 9, y + h - 12), fill=(31, 110, 66))
    rect(d, (bx - 3, y + h - 12, bx + bw + 3, y + h - 6), fill=(31, 110, 66))
    text(d, x + w - 16, y + 8, "6.00%", font(SERIF_B, 34), fill=RED,
         anchor="ra")
    # up arrow
    ax, ay = x + w - 152, y + 20
    line(d, [(ax, ay + 22), (ax + 16, ay + 4)], fill=RED, width=3.4)
    poly(d, [(ax + 7, ay + 2), (ax + 19, ay + 1), (ax + 18, ay + 13)],
         fill=RED)
    text(d, x + w - 16, y + h - 22, "was 5.50%", font(SANS_SB, 11),
         fill=MUTED, anchor="ra")


def scene_hormuz(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(250, 226, 198))
    rect(d, (x, y + h * 0.62, x + w, y + h), fill=(52, 96, 128))
    for i in range(6):
        wy = y + h * 0.70 + i * 4
        pts = [(x + 8 + j * 26, wy + (2 if j % 2 else -2))
               for j in range(int(w / 26))]
        line(d, pts, fill=(140, 185, 215), width=1.4)
    # tanker
    tx, ty = x + 40, y + h * 0.40
    poly(d, [(tx, ty), (tx + 190, ty), (tx + 172, ty + 20),
             (tx + 18, ty + 20)], fill=(34, 42, 54))
    rect(d, (tx + 128, ty - 17, tx + 152, ty), fill=(34, 42, 54))
    rect(d, (tx + 30, ty - 8, tx + 112, ty), fill=(70, 84, 102))
    text(d, tx + 140, ty - 14, "US", font(SANS_B, 8),
         fill=(255, 255, 255), anchor="mm")
    # flame
    fx, fy = tx + 52, ty - 10
    poly(d, [(fx, fy), (fx + 7, fy - 17), (fx + 13, fy - 4),
             (fx + 17, fy)], fill=(232, 116, 32))
    poly(d, [(fx + 5, fy), (fx + 9, fy - 10), (fx + 13, fy)],
         fill=(255, 196, 64))
    # mine
    mx, my = x + w - 62, y + h * 0.78
    for ang in range(0, 360, 45):
        dx = 11 * math.cos(math.radians(ang))
        dy = 11 * math.sin(math.radians(ang))
        line(d, [(mx, my), (mx + dx, my + dy)], fill=(20, 24, 30), width=2)
    ellipse(d, (mx - 7, my - 7, mx + 7, my + 7), fill=(20, 24, 30))
    pill(d, x + w - 8, y + 6, "UNVERIFIED CLAIM", AMBER)


def scene_train(d, x, y, w, h, body=(38, 96, 64), stripe=(255, 213, 0)):
    rect(d, (x, y, x + w, y + h), fill=(252, 238, 210))
    ellipse(d, (x + w - 34, y + 4, x + w - 12, y + 26), fill=(244, 178, 84))
    ty = y + h - 30
    rect(d, (x + 12, ty, x + w - 22, ty + 17), fill=body, radius=4)
    rect(d, (x + 12, ty + 12, x + w - 22, ty + 15), fill=stripe)
    for i in range(6):
        wx = x + 20 + i * 24
        if wx > x + w - 44:
            break
        rect(d, (wx, ty + 4, wx + 14, ty + 10), fill=(220, 236, 245))
    for i in range(4):
        cx = x + 30 + i * 38
        ellipse(d, (cx - 5, ty + 16, cx + 5, ty + 26), fill=(40, 40, 40))
    line(d, [(x + 6, ty + 27), (x + w - 6, ty + 27)], fill=(120, 100, 80),
         width=2)


def scene_court(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(240, 236, 224))
    bx, bw = x + 22, 104
    poly(d, [(bx, y + 16), (bx + bw / 2, y + 4), (bx + bw, y + 16)],
         fill=(150, 138, 112))
    for i in range(4):
        cx = bx + 8 + i * 26
        rect(d, (cx, y + 18, cx + 8, y + h - 8), fill=(170, 158, 130))
    rect(d, (bx - 3, y + h - 8, bx + bw + 3, y + h - 4),
         fill=(150, 138, 112))
    # gavel
    gx, gy = x + w - 52, y + 12
    rect(d, (gx, gy, gx + 30, gy + 11), fill=(122, 82, 48), radius=3)
    line(d, [(gx + 22, gy + 10), (gx + 36, gy + 26)],
         fill=(122, 82, 48), width=4)


def scene_missile(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(22, 32, 58))
    for sx, sy in [(30, 8), (70, 14), (120, 6), (160, 12)]:
        ellipse(d, (x + sx, y + sy, x + sx + 2.4, y + sy + 2.4),
                fill=(230, 230, 210))
    # incoming arc + burst
    pts = [(x + 16 + i * 9, y + h - 7 - i * 1.9 - (i * i) * 0.045)
           for i in range(12)]
    line(d, pts, fill=(240, 180, 90), width=2)
    bx, by = pts[-1]
    for ang in range(0, 360, 40):
        dx = 13 * math.cos(math.radians(ang))
        dy = 13 * math.sin(math.radians(ang))
        line(d, [(bx, by), (bx + dx, by + dy)], fill=(255, 150, 60),
             width=2.2)
    ellipse(d, (bx - 5, by - 5, bx + 5, by + 5), fill=(255, 210, 110))
    # skyline
    for i, (bx2, bh) in enumerate([(0.55, 0.45), (0.68, 0.62),
                                   (0.80, 0.40), (0.90, 0.55)]):
        rect(d, (x + bx2 * w, y + h - bh * h, x + (bx2 + 0.09) * w, y + h),
             fill=(44, 60, 92))


def scene_strike(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(238, 244, 238))
    # italian flag stripes
    rect(d, (x + 14, y + 6, x + 26, y + h - 6), fill=(0, 140, 69))
    rect(d, (x + 26, y + 6, x + 38, y + h - 6), fill=(250, 250, 246))
    rect(d, (x + 38, y + 6, x + 50, y + h - 6), fill=(205, 33, 42))
    # stopped train
    ty = y + h - 26
    rect(d, (x + 62, ty, x + w - 46, ty + 15), fill=(190, 44, 44), radius=4)
    for i in range(4):
        wx = x + 70 + i * 22
        if wx > x + w - 70:
            break
        rect(d, (wx, ty + 4, wx + 13, ty + 9), fill=(235, 242, 248))
    # no-entry sign
    cx, cy = x + w - 26, y + h / 2
    ellipse(d, (cx - 15, cy - 15, cx + 15, cy + 15), fill=(205, 33, 42))
    rect(d, (cx - 10, cy - 3.4, cx + 10, cy + 3.4), fill=(255, 255, 255))


def scene_heat(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(253, 236, 205))
    ellipse(d, (x + 18, y + 6, x + 46, y + 34), fill=(244, 150, 40))
    for ang in range(0, 360, 45):
        dx1 = 17 * math.cos(math.radians(ang))
        dy1 = 17 * math.sin(math.radians(ang))
        dx2 = 23 * math.cos(math.radians(ang))
        dy2 = 23 * math.sin(math.radians(ang))
        line(d, [(x + 32 + dx1, y + 20 + dy1), (x + 32 + dx2, y + 20 + dy2)],
             fill=(244, 150, 40), width=2.4)
    # thermometer
    tx = x + w - 74
    rect(d, (tx, y + 5, tx + 9, y + h - 14), fill=(255, 255, 255),
         outline=(190, 170, 150), width=1)
    rect(d, (tx + 2.4, y + 12, tx + 6.6, y + h - 12), fill=RED)
    ellipse(d, (tx - 3, y + h - 17, tx + 12, y + h - 2), fill=RED)
    text(d, x + w - 8, y + 10, "40°C+", font(SERIF_B, 17), fill=RED,
         anchor="ra")


def scene_chip(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(240, 238, 232))
    cx, cy = x + 34, y + h / 2
    for i in range(4):
        off = -15 + i * 10
        line(d, [(cx - 22, cy + off), (cx - 14, cy + off)],
             fill=(90, 90, 90), width=2.4)
        line(d, [(cx + 14, cy + off), (cx + 22, cy + off)],
             fill=(90, 90, 90), width=2.4)
        line(d, [(cx + off, cy - 22), (cx + off, cy - 14)],
             fill=(90, 90, 90), width=2.4)
        line(d, [(cx + off, cy + 14), (cx + off, cy + 22)],
             fill=(90, 90, 90), width=2.4)
    rect(d, (cx - 15, cy - 15, cx + 15, cy + 15), fill=(30, 34, 44),
         radius=3)
    text(d, cx, cy, "AI", font(SANS_B, 12), fill=(255, 255, 255),
         anchor="mm")
    # falling arrow
    pts = [(x + 78, y + 12), (x + 112, y + 20), (x + 132, y + 16),
           (x + w - 22, y + h - 12)]
    line(d, pts, fill=RED, width=3)
    ex, ey = pts[-1]
    poly(d, [(ex - 12, ey - 1), (ex, ey + 2), (ex - 3, ey - 11)], fill=RED)


def scene_chart_down(d, x, y, w, h, label="-5.01%"):
    rect(d, (x, y, x + w, y + h), fill=(235, 242, 250))
    pts = [(x + 14, y + h - 14), (x + 52, y + 16), (x + 92, y + 10),
           (x + 126, y + 24), (x + w - 58, y + h - 12)]
    line(d, pts, fill=(28, 84, 160), width=2.6)
    for px, py in pts:
        ellipse(d, (px - 2.6, py - 2.6, px + 2.6, py + 2.6),
                fill=(28, 84, 160))
    text(d, x + w - 8, y + h - 24, label, font(SERIF_B, 15), fill=RED,
         anchor="ra")


def scene_bars(d, x, y, w, h, label="-6K"):
    rect(d, (x, y, x + w, y + h), fill=(238, 242, 248))
    heights = [0.42, 0.55, 0.48, 0.66, 0.58, 0.16]
    bw = 15
    for i, frac in enumerate(heights):
        bx = x + 16 + i * (bw + 6)
        bh = frac * (h - 12)
        col = RED if i == len(heights) - 1 else (52, 96, 150)
        rect(d, (bx, y + h - 6 - bh, bx + bw, y + h - 6), fill=col)
    text(d, x + w - 8, y + 8, label, font(SERIF_B, 17), fill=RED,
         anchor="ra")


def scene_candle(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(44, 36, 58))
    cx = x + w / 2
    rect(d, (cx - 7, y + 20, cx + 7, y + h - 5), fill=(245, 240, 225))
    poly(d, [(cx - 5, y + 20), (cx, y + 5), (cx + 5, y + 20)],
         fill=(255, 176, 66))
    ellipse(d, (cx - 2.4, y + 11, cx + 2.4, y + 19), fill=(255, 224, 150))
    for i, off in enumerate([-58, -40, 40, 58]):
        sx = cx + off
        rect(d, (sx - 4, y + 27, sx + 4, y + h - 5), fill=(220, 212, 196))
        poly(d, [(sx - 3.4, y + 27), (sx, y + 16), (sx + 3.4, y + 27)],
             fill=(255, 176, 66))


def scene_summit(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=(238, 244, 240))
    # two flags: Brazil / Argentina colours, simplified
    fx = x + 34
    line(d, [(fx, y + 5), (fx, y + h - 5)], fill=(120, 120, 120), width=1.6)
    rect(d, (fx + 1, y + 6, fx + 34, y + 24), fill=(0, 151, 57))
    poly(d, [(fx + 17, y + 8), (fx + 31, y + 15), (fx + 17, y + 22),
             (fx + 3, y + 15)], fill=(255, 223, 0))
    gx = x + w - 70
    line(d, [(gx, y + 5), (gx, y + h - 5)], fill=(120, 120, 120), width=1.6)
    rect(d, (gx + 1, y + 6, gx + 34, y + 12), fill=(116, 172, 223))
    rect(d, (gx + 1, y + 12, gx + 34, y + 18), fill=(255, 255, 255))
    rect(d, (gx + 1, y + 18, gx + 34, y + 24), fill=(116, 172, 223))
    # table
    rect(d, (x + 52, y + h - 16, x + w - 52, y + h - 11),
         fill=(122, 82, 48))
    for tx in (x + 58, x + w - 64):
        rect(d, (tx, y + h - 11, tx + 5, y + h - 4), fill=(122, 82, 48))


LEADS = [
    dict(n=1, scene=scene_kyiv, kicker="UKRAINE · WAR",
         head="Kyiv holds a day of mourning for 13 killed",
         body="Flags at half-mast, entertainment cancelled, after "
              "Russian strikes on 2–3 Dec hit homes and an Obolon "
              "shopping centre.",
         why="13 civilians killed in two days of strikes on the capital.",
         src="Kyiv City Administration · Reuters", status="CONFIRMED"),
    dict(n=2, scene=scene_india, kicker="INDIA · ECONOMY",
         head="India surprises with a half-point rate hike",
         body="The Reserve Bank lifted its repo rate to 6%, more than "
              "most forecast, with inflation above its 6% ceiling.",
         why="Loans cost more for 1.4bn people; growth outlook raised "
             "to 7.5%.",
         src="RBI · Reuters · Business Standard", status="OFFICIAL"),
    dict(n=3, scene=scene_hormuz, kicker="IRAN · STRAIT OF HORMUZ",
         head="Iran says more tankers hit sea mines",
         body="Tehran claims three tankers struck mines since Thursday "
              "night; no ship named, not independently verified. "
              "CENTCOM says the transit lane is clear.",
         why="About a fifth of the world's oil sails through this strait.",
         src="IRGC · Reuters · CENTCOM", status="CLAIM"),
]

SMALL = [
    dict(n=4, scene=scene_train, kicker="N. KOREA · CHINA",
         head="Kim back home by train at dawn",
         body="Returns from his first state visit to China.",
         src="KCNA · Reuters", status="OFFICIAL"),
    dict(n=5, scene=scene_court, kicker="PHILIPPINES · POLITICS",
         head="Sara Duterte takes the stand",
         body="VP testifies at her own impeachment trial, Day 49.",
         src="Al Jazeera · Inquirer", status="CONFIRMED"),
    dict(n=6, scene=scene_missile, kicker="SAUDI ARABIA · YEMEN",
         head="Saudis down Houthi missile",
         body="Cruise missile aimed at Riyadh region intercepted, "
              "coalition says.",
         src="SPA · Reuters", status="OFFICIAL"),
    dict(n=7, scene=scene_strike, kicker="ITALY · LABOUR",
         head="24-hour general strike stops trains",
         body="Grassroots unions walk out; flights and ports hit, "
              "rallies in 11 cities.",
         src="Transport Ministry · Reuters", status="CONFIRMED"),
    dict(n=8, scene=scene_heat, kicker="AUSTRALIA · WEATHER",
         head="Sydney's first big heatwave",
         body="Total fire bans across Greater Sydney; west past 40°C.",
         src="BoM · Reuters", status="CONFIRMED"),
    dict(n=9, scene=scene_chip, kicker="UNITED STATES · TECH",
         head="AI stocks slide on OpenAI report",
         body="WSJ: revenue ~20% below internal goal, near $50bn "
              "annualised.",
         src="WSJ · Reuters", status="CONFIRMED"),
    dict(n=10, scene=scene_chart_down, kicker="S. KOREA · MARKETS",
         head="Kospi tumbles 5.01%",
         body="Closes at 5,241.55; Samsung -6.07%, SK hynix -6.28%.",
         src="Yonhap · Korea JoongAng", status="CONFIRMED"),
    dict(n=11, scene=scene_bars, kicker="UNITED STATES · JOBS",
         head="US payrolls shrink by 6,000",
         body="November jobs fall; forecast was +90,000. Jobless "
              "rate 4.0%.",
         src="BLS · Reuters", status="OFFICIAL"),
    dict(n=12, scene=scene_candle, kicker="UGANDA · CULTURE",
         head="Kampala's farewell to Chameleone",
         body="Requiem mass, then a free tribute concert at Lugogo.",
         src="Nation Uganda · New Vision", status="CONFIRMED"),
    dict(n=13, scene=scene_summit, kicker="URUGUAY · MERCOSUR",
         head="Mercosur summit in Montevideo",
         body="Lula and Milei at one table amid a feud; Argentina "
              "takes the presidency.",
         src="Reuters · MercoPress", status="CONFIRMED"),
]

BRIEFS = [
    ("CHESS", "Game 9 drawn; Sindarov leads 5½–3½", "FIDE"),
    ("US", "Bolton jailed 6 months, $2.25m fine", "AP"),
    ("PAPUA", "Police say 62 dead, 11,111 displaced", "Reuters"),
    ("AUSTRALIA", "Court: Woolworths misled on prices", "ACCC"),
    ("VENEZUELA", "González home after 27 months exile", "AP"),
    ("SPACE", "Falcon 9 lifts CHORUS pair, 12:55 UTC", "Spaceflight Now"),
    ("AUSTRALIA", "Monash IVF patient data copied", "AAP"),
    ("S. KOREA", "Yoon drone term cut to 23 years", "Reuters"),
    ("FOOTBALL", "Japan 2–1 Colombia, U-17 quarters", "FIFA"),
    ("GAMBIA", "Barrow seeks 3rd term; vote 5 Dec", "Al Jazeera"),
    ("S. ASIA", "Bangladesh urges Ganga talks", "The Hindu"),
    ("EUROPE", "~40 nations target shadow fleet", "Reuters"),
    ("S. AFRICA", "Storm warnings; gales on east coast", "SAWS"),
    ("FAITH", "Hanukkah first candle at sundown", "Hebcal"),
    ("AVIATION", "Korea fines 15 foreign airlines", "Yonhap"),
    ("FOOTBALL", "COSAFA U-17 opens in Maputo", "SAFA"),
    ("ICC", "Duterte Day 5: Alston testifies", "Inquirer"),
]

STATS = [
    ("13", "civilians mourned in Kyiv"),
    ("6.00%", "India repo, +0.50 pt"),
    ("-6K", "US November payrolls"),
    ("-5.01%", "Kospi close on Friday"),
    ("62", "dead in Papua, police say"),
    ("5½–3½", "Sindarov's chess lead"),
]


def draw_lead(d, card, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=PAPER, outline=LINE, width=1,
         radius=5)
    scene_h = 64
    card["scene"](d, x + 1, y + 1, w - 2, scene_h)
    badge(d, x + 7, y + 7, card["n"])
    cy = y + scene_h + 8
    text(d, x + 11, cy, card["kicker"], font(SANS_B, 10), fill=RED)
    cy += 14
    head_f = font(SERIF_B, 21)
    for ln in wrap(d, card["head"], head_f, w - 22)[:2]:
        text(d, x + 11, cy, ln, head_f)
        cy += 24
    body_f = font(SANS, 12)
    for ln in wrap(d, card["body"], body_f, w - 22)[:3]:
        text(d, x + 11, cy + 2, ln, body_f, fill=(52, 48, 42))
        cy += 15
    cy += 5
    why_f = font(SANS, 11)
    why_lines = wrap(d, "WHY IT MATTERS  " + card["why"], why_f, w - 34)[:2]
    box_h = 8 + len(why_lines) * 14
    rect(d, (x + 11, cy, x + w - 11, cy + box_h), fill=(250, 243, 226))
    rect(d, (x + 11, cy, x + 14.5, cy + box_h), fill=RED)
    wy = cy + 4
    for ln in why_lines:
        text(d, x + 20, wy, ln, why_f, fill=(70, 58, 40))
        wy += 14
    src_y = y + h - 19
    text(d, x + 11, src_y, card["src"], font(SANS, 10), fill=MUTED)
    pill(d, x + w - 10, src_y - 1, card["status"],
         STATUS_COLORS[card["status"]])


def draw_small(d, card, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=PAPER, outline=LINE, width=1,
         radius=5)
    scene_h = 40
    card["scene"](d, x + 1, y + 1, w - 2, scene_h)
    badge(d, x + 6, y + 6, card["n"])
    cy = y + scene_h + 5
    text(d, x + 9, cy, card["kicker"], font(SANS_B, 8.6), fill=RED)
    cy += 11
    head_f = font(SERIF_B, 15.5)
    for ln in wrap(d, card["head"], head_f, w - 18)[:3]:
        text(d, x + 9, cy, ln, head_f)
        cy += 17
    body_f = font(SANS, 10.6)
    for ln in wrap(d, card["body"], body_f, w - 18)[:3]:
        text(d, x + 9, cy + 1, ln, body_f, fill=(52, 48, 42))
        cy += 12.8
    src_y = y + h - 17
    text(d, x + 9, src_y, card["src"], font(SANS, 8.8), fill=MUTED)
    pill(d, x + w - 8, src_y - 1, card["status"],
         STATUS_COLORS[card["status"]])


CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69),
     (-85, 66), (-80, 62), (-78, 58), (-65, 50), (-55, 47), (-65, 44),
     (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-89, 29), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 14),
     (-83, 9), (-79, 9), (-86, 13), (-92, 15), (-97, 16), (-102, 18),
     (-105, 20), (-110, 24), (-114, 29), (-117, 33), (-122, 37),
     (-124, 42), (-124, 47), (-130, 54), (-140, 60), (-152, 60),
     (-162, 58), (-168, 66)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8),
     (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39),
     (-65, -41), (-65, -45), (-67, -50), (-68, -54), (-71, -54),
     (-74, -50), (-73, -44), (-73, -37), (-72, -30), (-70, -20),
     (-70, -18), (-75, -15), (-77, -12), (-80, -5), (-80, 1), (-77, 4),
     (-79, 9)],
    # Africa
    [(-17, 15), (-16, 21), (-13, 28), (-6, 35), (10, 37), (20, 32),
     (30, 31), (34, 28), (38, 22), (40, 15), (43, 12), (48, 11),
     (51, 12), (48, 5), (42, -2), (40, -10), (38, -18), (35, -24),
     (32, -29), (27, -34), (20, -35), (17, -32), (14, -22), (12, -15),
     (13, -8), (9, -1), (9, 4), (-7, 4), (-13, 8), (-17, 15)],
    # Europe
    [(-9, 43), (-2, 44), (-1, 46), (-5, 48), (0, 49), (2, 51),
     (5, 53), (8, 55), (8, 57), (12, 56), (18, 56), (21, 55),
     (24, 58), (28, 59), (30, 60), (28, 66), (32, 70), (45, 68),
     (55, 68), (60, 69), (60, 60), (50, 52), (40, 50), (32, 46),
     (28, 41), (23, 40), (22, 37), (19, 40), (15, 38), (16, 40),
     (12, 44), (7, 44), (3, 43), (3, 42), (0, 39), (-2, 37),
     (-6, 36), (-9, 37), (-9, 43)],
    # Asia
    [(60, 69), (75, 72), (95, 76), (115, 73), (140, 72), (160, 70),
     (178, 66), (170, 60), (158, 52), (142, 50), (140, 40), (129, 38),
     (126, 34), (122, 30), (118, 25), (110, 20), (108, 12), (104, 8),
     (100, 6), (98, 10), (94, 17), (92, 21), (88, 22), (80, 15),
     (77, 8), (72, 20), (66, 25), (61, 25), (57, 27), (52, 26),
     (50, 29), (48, 30), (44, 29), (42, 33), (36, 36), (30, 36),
     (27, 37), (30, 41), (36, 42), (40, 43), (47, 42), (50, 46),
     (55, 51), (60, 55), (60, 69)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (130, -32), (136, -35), (140, -38), (145, -38), (150, -37),
     (153, -30), (153, -25), (151, -20), (146, -19), (142, -11),
     (142, -14), (141, -17), (136, -15), (135, -12), (132, -11),
     (126, -14), (122, -17), (117, -20), (113, -22)],
]

PINS = [  # (number, lon, lat)
    (1, 33.0, 55.0), (2, 72.9, 18.0), (3, 60.0, 28.5), (4, 123.0, 42.0),
    (5, 122.0, 13.0), (6, 43.0, 23.0), (7, 2.0, 47.0), (8, 151.2, -33.9),
    (9, -122.1, 37.4), (10, 134.0, 33.0), (11, -77.0, 38.9),
    (12, 32.6, 0.3), (13, -56.2, -34.9),
]

PIN_KEY = ("1 Kyiv · 2 Mumbai · 3 Hormuz · 4 Pyongyang · 5 Manila · "
           "6 Riyadh · 7 Rome · 8 Sydney · 9 California · 10 Seoul · "
           "11 Washington · 12 Kampala · 13 Montevideo")


def draw_map(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=PAPER, outline=LINE, width=1,
         radius=5)
    text(d, x + 10, y + 7, "WHERE IT HAPPENED", font(SANS_B, 10.5),
         fill=RED)
    text(d, x + w - 10, y + 7, "PINS 1–13", font(SANS_B, 10.5),
         fill=MUTED, anchor="ra")
    mx, my, mw, mh = x + 8, y + 24, w - 16, h - 62
    rect(d, (mx, my, mx + mw, my + mh), fill=(232, 240, 244))

    def proj(lon, lat):
        px = mx + (lon + 180) / 360 * mw
        py = my + (78 - lat) / 138 * mh
        return px, py

    for cont in CONTINENTS:
        poly(d, [proj(lon, lat) for lon, lat in cont], fill=(216, 200, 164))
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        r = 7.5
        ellipse(d, (px - r, py - r, px + r, py + r), fill=RED,
                outline=(255, 255, 255), width=1.2)
        text(d, px, py, str(num), font(SANS_B, 8.6),
             fill=(255, 255, 255), anchor="mm")
    key_f = font(SANS, 8.8)
    ky = my + mh + 5
    for ln in wrap(d, PIN_KEY, key_f, w - 20)[:3]:
        text(d, x + 10, ky, ln, key_f, fill=MUTED)
        ky += 11.5


def draw_briefs(d, x, y, w, h):
    rect(d, (x, y, x + w, y + h), fill=NAVY, radius=5)
    text(d, x + 12, y + 8, "ALSO ON FRIDAY 4 DECEMBER · 17 MORE",
         font(SANS_B, 11.5), fill=(255, 214, 120))
    col_w = (w - 36) / 2
    rows = (len(BRIEFS) + 1) // 2
    line_h = (h - 34) / rows
    body_f = font(SANS, 10.4)
    for i, (region, txt, src) in enumerate(BRIEFS):
        col, row = divmod(i, rows)
        bx = x + 12 + col * (col_w + 12)
        by = y + 28 + row * line_h
        text(d, bx, by, str(14 + i), font(SANS_B, 10.8),
             fill=(255, 150, 130))
        label = region + "  "
        text(d, bx + 24, by, label, font(SANS_B, 10.8),
             fill=(255, 214, 120))
        rest = txt + " — " + src
        avail = col_w - 24 - tw(d, label, font(SANS_B, 10.8))
        while rest and tw(d, rest, body_f) > avail:
            rest = rest[:-2].rstrip() + "…"
            if len(rest) < 12:
                break
        text(d, bx + 24 + tw(d, label, font(SANS_B, 10.8)), by, rest,
             body_f, fill=(244, 240, 230))


def render(out_path):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 10
    inner = 1024 - 2 * M

    # masthead
    rect(d, (0, 0, 1024, 106), fill=NAVY)
    text(d, M + 2, 9, "THE WORLD IN ONE DAY", font(SANS_B, 12.5),
         fill=(255, 214, 120))
    text(d, 1024 - M - 2, 9, "30 STORIES · 6 CONTINENTS · TIMES UTC",
         font(SANS_B, 12), fill=(220, 228, 240), anchor="ra")
    text(d, M, 22, "Friday 4 December 2026", font(SERIF_B, 52),
         fill=(255, 255, 255))
    text(d, M + 2, 87,
         "Kyiv mourns its dead · India's surprise rate hike · Iran's "
         "mine claim · Sara Duterte takes the stand — each dated 4 Dec",
         font(SANS_SB, 13.5), fill=(235, 238, 245))

    # stat band
    sy, sh = 114, 50
    rect(d, (M, sy, M + inner, sy + sh), fill=PAPER, outline=LINE,
         width=1, radius=5)
    text(d, M + 10, sy + 9, "FRIDAY", font(SANS_B, 11), fill=RED)
    text(d, M + 10, sy + 24, "IN NUMBERS", font(SANS_B, 11), fill=RED)
    cell_w = (inner - 92) / 6
    for i, (num, label) in enumerate(STATS):
        cx = M + 92 + i * cell_w
        if i:
            line(d, [(cx - 6, sy + 8), (cx - 6, sy + sh - 8)], fill=LINE,
                 width=1)
        text(d, cx, sy + 5, num, font(SERIF_B, 25))
        lab_f = font(SANS, 9.6)
        ly = sy + 35
        for ln in wrap(d, label, lab_f, cell_w - 14)[:2]:
            text(d, cx, ly, ln, lab_f, fill=MUTED)
            ly += 11

    # lead row
    ly, lh, gap = 172, 246, 8
    lead_w = (inner - 2 * gap) / 3
    for i, card in enumerate(LEADS):
        draw_lead(d, card, M + i * (lead_w + gap), ly, lead_w, lh)

    # UTC timeline strip
    ty = ly + lh + 6
    rect(d, (M, ty, M + inner, ty + 18), fill=(250, 243, 226),
         outline=LINE, width=1, radius=4)
    text(d, M + inner / 2, ty + 4,
         "DAWN  Kim crosses home   ·   12:55 UTC  Falcon 9 launch   ·   "
         "13:30 UTC  US payrolls -6K   ·   AFTERNOON  Bolton jailed   "
         "·   SUNDOWN  Hanukkah candle",
         font(SANS_SB, 10.5), fill=(70, 58, 40), anchor="ma")

    # small rows
    small_w = (inner - 4 * gap) / 5
    for row in range(2):
        ry = 448 + row * (150 + gap)
        for col in range(5):
            card = SMALL[row * 5 + col]
            draw_small(d, card, M + col * (small_w + gap), ry,
                       small_w, 150)

    # map + briefs
    by, bh = 760, 176
    draw_map(d, M, by, 302, bh)
    draw_briefs(d, M + 310, by, inner - 310, bh)

    # date check strip
    dy = by + bh + 8
    rect(d, (M, dy, M + inner, dy + 30), fill=(250, 243, 226),
         outline=LINE, width=1, radius=4)
    text(d, M + 10, dy + 8, "DATE CHECK — not 4 December, so left out:",
         font(SANS_B, 11), fill=RED)
    dc = ("Europe €112bn (3 Dec) · England flu 3,834 (3 Dec) · Darfur "
          "drone (3 Dec) · Huang hearing (3 Dec) · NZ CPTPP chair "
          "(3 Dec) · UNESCO zellige (3 Dec)")
    text(d, M + 10 + tw(d, "DATE CHECK — not 4 December, so left out:  ",
                        font(SANS_B, 11)),
         dy + 8, dc, font(SANS, 11), fill=(70, 58, 40))

    # footer legend
    fy = dy + 38
    text(d, M + 2, fy,
         "Every story above happened or was first reported on Friday "
         "4 December 2026 (any time zone). Scenes are editorial "
         "illustrations, not photographs.",
         font(SANS, 10.5), fill=MUTED)
    lx = M + 2
    ly2 = fy + 17
    for label, meaning in [("CONFIRMED", "2+ outlets"),
                           ("OFFICIAL", "government or court record"),
                           ("CLAIM", "one side, unverified")]:
        w = pill(d, lx + tw(d, label, font(SANS_B, 8.5)) + 12, ly2 - 1,
                 label, STATUS_COLORS[label])
        lx += w + 6
        text(d, lx, ly2, meaning, font(SANS, 10.5), fill=MUTED)
        lx += tw(d, meaning, font(SANS, 10.5)) + 18

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save(out_path, format="PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    render(out)
    print(out, os.path.getsize(out))
