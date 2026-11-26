#!/usr/bin/env python3
"""Pixel-art Arabic explainer: how to withdraw cash from an ATM.

Re-uses the motion system of the reference clip (ref_pack):
  slow zoom-in on the opening shot -> punch-in zoom-through -> close-up ->
  push-up transition into the main "map" view -> camera holds / drifts / pans
  between parts while two-line typewriter labels with a callout line explain
  each step -> push-down back to the opening shot, zoom out, big title ->
  dimmed end card.

Output: 720x1280, 30 fps, H.264 + AAC (procedural chiptune + SFX).
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "output"
os.makedirs(OUT_DIR, exist_ok=True)
W, H, FPS = 720, 1280, 30
DUR = 31.0
WW, WH = 360, 640  # world size for every scene

FD = "/usr/share/fonts/truetype/noto/"
KUFI = FD + "NotoKufiArabic-Bold.ttf"
SANS = FD + "NotoSansArabic-Bold.ttf"
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]


def is_ar(s):
    return any("؀" <= c <= "ۿ" for c in s)


# ---------------------------------------------------------------- easing ----
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lin(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else 1.0


def e_io(p):
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def e_in(p):
    return p ** 3


def e_out(p):
    return 1 - (1 - p) ** 3


EASE = {"io": e_io, "in": e_in, "out": e_out, "lin": lambda p: p}


def mix(a, b, p):
    return a + (b - a) * p


# ---------------------------------------------------------------- camera ----
class Cam:
    """Keyframes (t, cx, cy, vw, ease_into_this_key). vw = view width in world px."""

    def __init__(self, keys):
        self.k = keys

    def at(self, t):
        k = self.k
        if t <= k[0][0]:
            return k[0][1:4]
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                p = EASE[b[4]](lin(t, a[0], b[0]))
                return tuple(mix(a[i], b[i], p) for i in (1, 2, 3))
        return k[-1][1:4]


def shoot(world, cam, bg=(14, 18, 22)):
    cx, cy, vw = cam
    s = vw / W
    x0, y0 = cx - vw / 2, cy - vw * H / W / 2
    canvas = Image.new("RGB", (WW + 2000, WH + 2000), bg)
    canvas.paste(world, (1000, 1000))
    return canvas.transform((W, H), Image.AFFINE, (s, 0, x0 + 1000, 0, s, y0 + 1000), Image.NEAREST)


def to_screen(cam, wx, wy):
    cx, cy, vw = cam
    k = W / vw
    return (wx - (cx - vw / 2)) * k, (wy - (cy - vw * H / W / 2)) * k


# ------------------------------------------------------------ pixel bits ----
def bevel(d, box, base, lite, dark, b=2):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=base)
    d.rectangle((x0, y0, x1, y0 + b - 1), fill=lite)
    d.rectangle((x0, y0, x0 + b - 1, y1), fill=lite)
    d.rectangle((x0, y1 - b + 1, x1, y1), fill=dark)
    d.rectangle((x1 - b + 1, y0, x1, y1), fill=dark)


def wtext(img, xy, s, size, fill, anchor="mm", path=None, aa=False):
    """Text drawn in world space (pixelated later by the camera)."""
    d = ImageDraw.Draw(img)
    d.fontmode = "L" if aa else "1"
    path = path or (SANS if is_ar(s) else LATIN)
    kw = {"direction": "rtl", "language": "ar"} if is_ar(s) else {}
    d.text(xy, s, font=font(path, size), fill=fill, anchor=anchor, **kw)


def brick_wall(d, box, c1, c2, mortar, bw=24, bh=12):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=mortar)
    row = 0
    for y in range(y0, y1, bh):
        off = (bw // 2) if row % 2 else 0
        for x in range(x0 - off, x1, bw):
            c = c1 if ((x // bw + row) % 3) else c2
            d.rectangle((max(x, x0), y, min(x + bw - 3, x1), min(y + bh - 3, y1)), fill=c)
        row += 1


# ============================================================ SCENE: STREET ==
S0_ATM = (236, 286, 334, 478)
S0_SLOT = (300, 404)


def street_base():
    im = Image.new("RGB", (WW, WH))
    d = ImageDraw.Draw(im)
    sky = [(120, 200, 220), (138, 210, 226), (156, 220, 230), (176, 228, 234)]
    for i, c in enumerate(sky):
        d.rectangle((0, i * 30, WW, i * 30 + 30), fill=c)
    for cx, cy in ((60, 40), (250, 70)):
        for dx, dy, r in ((0, 0, 14), (16, -6, 16), (34, 2, 12)):
            d.rectangle((cx + dx - r, cy + dy - r // 2, cx + dx + r, cy + dy + r // 2), fill=(245, 250, 250))
    # building
    brick_wall(d, (0, 110, WW, 560), (226, 196, 150), (214, 182, 136), (190, 160, 118))
    d.rectangle((0, 110, WW, 134), fill=(120, 84, 60))
    d.rectangle((0, 134, WW, 140), fill=(90, 60, 44))
    # sign board
    bevel(d, (50, 152, 310, 206), (28, 92, 72), (60, 140, 110), (14, 54, 42), 3)
    wtext(im, (180, 177), "البنك", 34, (250, 214, 90), path=KUFI)
    # window
    bevel(d, (16, 236, 112, 372), (70, 60, 52), (110, 96, 84), (40, 34, 30), 4)
    d.rectangle((24, 244, 104, 364), fill=(150, 210, 230))
    d.rectangle((24, 244, 104, 256), fill=(200, 236, 246))
    d.line((64, 244, 64, 364), fill=(70, 60, 52), width=4)
    d.line((24, 304, 104, 304), fill=(70, 60, 52), width=4)
    # door
    bevel(d, (124, 318, 218, 560), (70, 60, 52), (110, 96, 84), (40, 34, 30), 4)
    d.rectangle((132, 328, 210, 560), fill=(120, 180, 205))
    d.rectangle((132, 328, 210, 340), fill=(180, 222, 238))
    d.line((171, 328, 171, 560), fill=(70, 60, 52), width=4)
    d.rectangle((160, 440, 166, 470), fill=(230, 200, 90))
    d.rectangle((176, 440, 182, 470), fill=(230, 200, 90))
    # ATM recess
    x0, y0, x1, y1 = S0_ATM
    bevel(d, (x0 - 8, y0 - 8, x1 + 8, y1 + 8), (96, 100, 108), (140, 146, 156), (60, 62, 70), 4)
    bevel(d, (x0, y0, x1, y1), (196, 204, 212), (232, 238, 244), (140, 146, 156), 3)
    d.rectangle((x0, y0, x1, y0 + 20), fill=(28, 92, 72))
    wtext(im, ((x0 + x1) // 2, y0 + 10), "صراف آلي", 12, (250, 214, 90))
    bevel(d, (x0 + 10, y0 + 30, x1 - 10, y0 + 88), (40, 44, 52), (70, 74, 82), (20, 22, 26), 3)
    d.rectangle((x0 + 16, y0 + 36, x1 - 16, y0 + 82), fill=(40, 110, 200))
    d.rectangle((x0 + 16, y0 + 36, x1 - 16, y0 + 42), fill=(80, 150, 230))
    for r in range(3):
        for c in range(3):
            d.rectangle((x0 + 12 + c * 14, y0 + 104 + r * 12, x0 + 22 + c * 14, y0 + 112 + r * 12), fill=(80, 84, 92))
    d.rectangle((S0_SLOT[0] - 16, S0_SLOT[1] - 3, S0_SLOT[0] + 16, S0_SLOT[1] + 3), fill=(30, 32, 36))
    d.rectangle((S0_SLOT[0] - 16, S0_SLOT[1] + 4, S0_SLOT[0] + 16, S0_SLOT[1] + 5), fill=(80, 230, 120))
    d.rectangle((x0 + 14, y1 - 36, x1 - 14, y1 - 24), fill=(30, 32, 36))
    # pavement
    d.rectangle((0, 560, WW, WH), fill=(168, 168, 172))
    for x in range(0, WW, 40):
        d.line((x, 560, x - 30, WH), fill=(140, 140, 146), width=2)
    for y in (588, 620):
        d.line((0, y, WW, y), fill=(140, 140, 146), width=2)
    d.rectangle((0, 556, WW, 562), fill=(120, 120, 126))
    return im


SKIN, SKIN_D, SKIN_L = (224, 168, 124), (186, 128, 92), (240, 196, 156)


def draw_hand(im, holding, dx=0, dy=0):
    d = ImageDraw.Draw(im)
    # forearm from the lower-left corner
    arm = [(-10, 660), (-10, 590), (60, 520), (110, 552), (50, 660)]
    d.polygon([(x + dx, y + dy) for x, y in arm], fill=SKIN)
    d.line([(x + dx, y + dy) for x, y in arm[1:4]], fill=SKIN_L, width=4)
    d.line([(x + dx, y + dy) for x, y in arm[3:5]], fill=SKIN_D, width=4)
    if holding == "card":
        c = (64 + dx, 470 + dy, 160 + dx, 528 + dy)
        bevel(d, c, (40, 96, 200), (100, 150, 240), (20, 56, 130), 3)
        d.rectangle((c[0] + 12, c[1] + 18, c[0] + 30, c[1] + 32), fill=(230, 190, 80))
        d.rectangle((c[0] + 8, c[1] + 42, c[2] - 8, c[1] + 46), fill=(170, 200, 250))
    else:  # cash fan
        for i, ang in enumerate((-14, -4, 6)):
            b = Image.new("RGBA", (100, 52), (0, 0, 0, 0))
            bd = ImageDraw.Draw(b)
            bevel(bd, (0, 0, 99, 51), (110, 180, 110), (160, 220, 150), (60, 120, 70), 3)
            bd.ellipse((36, 12, 62, 38), outline=(50, 110, 60), width=3)
            wtext(b, (82, 14), "500", 11, (40, 90, 50), path=SANS)
            b = b.rotate(ang, expand=True, resample=Image.NEAREST)
            im.paste(b, (58 + dx + i * 6, 452 + dy - i * 8), b)
    # fist / thumb over the object
    d.ellipse((52 + dx, 500 + dy, 104 + dx, 552 + dy), fill=SKIN)
    d.ellipse((60 + dx, 504 + dy, 84 + dx, 518 + dy), fill=SKIN_L)
    d.rectangle((84 + dx, 494 + dy, 112 + dx, 506 + dy), fill=SKIN)
    d.rectangle((108 + dx, 494 + dy, 114 + dx, 506 + dy), fill=(250, 220, 210))
    for i in range(3):
        d.line((60 + dx + i * 12, 538 + dy, 70 + dx + i * 12, 546 + dy), fill=SKIN_D, width=2)


STREET = street_base()


def street_world(holding, t_local=0.0):
    im = STREET.copy()
    d = ImageDraw.Draw(im)
    # blinking screen cursor in the small ATM
    if int(t_local * 3) % 2 == 0:
        x0, y0 = S0_ATM[0], S0_ATM[1]
        d.rectangle((x0 + 40, y0 + 64, x0 + 58, y0 + 68), fill=(230, 240, 255))
    dx = int(10 * math.sin(t_local * 2))
    dy = int(-6 * lin(t_local, 0, 2))
    draw_hand(im, holding, dx, dy)
    return im


# ============================================================== SCENE: CARD ==
def card_world(t):
    im = Image.new("RGB", (WW, WH), (22, 44, 50))
    d = ImageDraw.Draw(im)
    for x in range(0, WW, 30):
        d.line((x, 0, x, WH), fill=(30, 58, 64), width=2)
    for y in range(0, WH, 30):
        d.line((0, y, WW, y), fill=(30, 58, 64), width=2)
    d.rounded_rectangle((36, 240, 330, 430), 14, fill=(10, 20, 26))  # shadow
    d.rounded_rectangle((26, 226, 320, 416), 14, fill=(36, 92, 196))
    d.polygon([(150, 226), (230, 226), (120, 416), (40, 416)], fill=(52, 112, 214))
    d.rounded_rectangle((26, 226, 320, 416), 14, outline=(110, 160, 240), width=3)
    # chip
    bevel(d, (56, 286, 108, 326), (232, 190, 80), (255, 230, 140), (170, 130, 40), 3)
    for y in (298, 312):
        d.line((56, y, 108, y), fill=(170, 130, 40), width=2)
    d.line((82, 286, 82, 326), fill=(170, 130, 40), width=2)
    # contactless arcs
    for r in (8, 14, 20):
        d.arc((270 - r, 300 - r, 270 + r, 300 + r), -60, 60, fill=(220, 235, 255), width=3)
    wtext(im, (300, 250), "بطاقة الصراف", 15, (230, 240, 255), anchor="rm")
    wtext(im, (173, 362), "**** **** **** 1234", 18, (240, 246, 255))
    wtext(im, (60, 396), "12/29", 13, (200, 220, 250), anchor="lm")
    # sparkle
    p = (t * 1.4) % 1
    sx, sy = 120 + p * 160, 250 + p * 40
    a = int(255 * math.sin(p * math.pi))
    if a > 40:
        d.line((sx - 8, sy, sx + 8, sy), fill=(255, 255, 255), width=3)
        d.line((sx, sy - 8, sx, sy + 8), fill=(255, 255, 255), width=3)
    return im


# =============================================================== SCENE: ATM ==
SCR = (72, 107, 288, 253)
SIDE_Y = [137, 167, 197, 227]
SLOT = (230, 300, 310, 312)       # card slot opening
RCPT = (238, 380, 302, 388)       # receipt slot
DISP = (90, 470, 270, 486)        # cash dispenser slot
KEYS = {}                          # label -> box


def atm_base():
    im = Image.new("RGB", (WW, WH))
    d = ImageDraw.Draw(im)
    brick_wall(d, (0, 0, WW, WH), (204, 200, 192), (192, 188, 180), (170, 166, 160), 30, 14)
    # recess + body
    bevel(d, (18, 26, 342, WH), (90, 94, 102), (130, 136, 146), (56, 58, 66), 6)
    bevel(d, (30, 38, 330, WH), (186, 196, 206), (226, 234, 242), (130, 138, 150), 4)
    d.rectangle((30, 38, 330, 80), fill=(28, 92, 72))
    d.rectangle((30, 78, 330, 82), fill=(18, 60, 46))
    wtext(im, (180, 58), "صراف آلي", 22, (250, 214, 90), path=KUFI)
    # screen bezel
    bevel(d, (58, 93, 302, 267), (44, 48, 56), (80, 84, 94), (22, 24, 28), 4)
    # side buttons
    for y in SIDE_Y:
        for x0 in (40, 306):
            bevel(d, (x0, y - 8, x0 + 14, y + 8), (140, 146, 156), (200, 206, 214), (90, 94, 102), 2)
            d.line((x0 + (14 if x0 < 100 else 0), y, x0 + (18 if x0 < 100 else -4), y), fill=(90, 94, 102), width=2)
    # keypad
    bevel(d, (54, 284, 208, 440), (150, 158, 170), (196, 204, 214), (110, 116, 128), 3)
    labels = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"]
    for i, lab in enumerate(labels):
        r, c = divmod(i, 3)
        box = (64 + c * 34, 294 + r * 36, 92 + c * 34, 322 + r * 36)
        KEYS[lab] = box
    for lab, col in (("cancel", (200, 60, 60)), ("clear", (230, 190, 60)), ("enter", (60, 170, 90))):
        i = ["cancel", "clear", "enter"].index(lab)
        KEYS[lab] = (170, 294 + i * 48, 200, 332 + i * 48)
    # card reader
    bevel(d, (222, 284, 318, 340), (60, 64, 72), (100, 104, 114), (30, 32, 36), 4)
    d.rectangle(SLOT, fill=(12, 12, 14))
    wtext(im, (270, 330), "البطاقة", 11, (220, 224, 230))
    # receipt
    bevel(d, (226, 364, 314, 404), (60, 64, 72), (100, 104, 114), (30, 32, 36), 4)
    d.rectangle(RCPT, fill=(12, 12, 14))
    wtext(im, (270, 396), "الإيصال", 11, (220, 224, 230))
    # privacy shield over keypad
    d.polygon([(48, 280), (214, 280), (204, 270), (58, 270)], fill=(110, 116, 128))
    # dispenser
    bevel(d, (70, 456, 290, 512), (60, 64, 72), (100, 104, 114), (30, 32, 36), 4)
    d.rectangle(DISP, fill=(12, 12, 14))
    wtext(im, (180, 500), "النقود", 11, (220, 224, 230))
    # lower panel
    bevel(d, (54, 530, 306, 620), (172, 182, 194), (206, 214, 224), (130, 138, 150), 3)
    for y in range(546, 610, 12):
        d.line((70, y, 290, y), fill=(150, 158, 170), width=2)
    return im


ATM = atm_base()

# event times (global seconds)
T = dict(
    s1=4.8, card_in=(5.7, 6.6), lang=7.0, lang_press=8.5,
    pin=9.0, pin_keys=[9.85, 10.2, 10.55, 10.9], pin_enter=11.4,
    menu=11.9, menu_press=13.5, amt=13.9, amt_press=15.35,
    proc=15.9, eject=(17.15, 17.7), take_card=19.0,
    cash=(19.7, 20.35), take_cash=21.4, rcpt=(21.65, 22.3),
)


def press_active(t, tp, dur=0.28):
    return tp <= t < tp + dur


def draw_key(d, lab, pressed, lit=False):
    x0, y0, x1, y1 = KEYS[lab]
    if lab in ("cancel", "clear", "enter"):
        base = {"cancel": (200, 60, 60), "clear": (230, 190, 60), "enter": (60, 170, 90)}[lab]
    else:
        base = (240, 244, 248)
    if pressed:
        base = tuple(int(c * 0.75) for c in base)
        y0 += 2
        y1 += 2
    if lit:
        base = (255, 236, 120)
    lite = tuple(min(255, c + 40) for c in base)
    dark = tuple(int(c * 0.6) for c in base)
    bevel(d, (x0, y0, x1, y1), base, lite, dark, 3)
    return (x0, y0, x1, y1)


def screen_state(t):
    if t < 6.65:
        return "idle"
    if t < T["lang"]:
        return "wait"
    if t < T["pin"]:
        return "lang"
    if t < T["menu"]:
        return "pin"
    if t < T["amt"]:
        return "menu"
    if t < T["proc"]:
        return "amt"
    if t < T["eject"][0]:
        return "proc"
    if t < T["take_card"]:
        return "takecard"
    if t < T["take_cash"]:
        return "takecash"
    return "thanks"


MENU_ITEMS = {
    "lang": ("اختر اللغة", ["العربية", None, None, None], ["English", None, None, None]),
    "menu": ("اختر الخدمة", ["سحب نقدي", "الاستعلام عن الرصيد", None, None],
             ["كشف حساب", "تحويل", None, None]),
    "amt": ("اختر المبلغ بالريال", ["100", "200", "مبلغ آخر", None], ["500", "1000", "إلغاء", None]),
}
PRESS = {"lang": ("R", 0, T["lang_press"]), "menu": ("R", 0, T["menu_press"]),
         "amt": ("L", 0, T["amt_press"])}


def draw_screen(im, t):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = SCR
    d.rectangle(SCR, fill=(30, 86, 176))
    for y in range(y0, y1, 4):
        d.line((x0, y, x1, y), fill=(34, 92, 184))
    d.rectangle((x0, y0, x1, y0 + 22), fill=(20, 60, 130))
    st = screen_state(t)
    white, yel = (240, 246, 255), (255, 214, 90)
    cx = (x0 + x1) // 2
    if st == "idle":
        wtext(im, (cx, y0 + 11), "أهلًا بك", 14, yel)
        wtext(im, (cx, 175), "أدخل بطاقتك", 20, white)
        if int(t * 2.5) % 2 == 0:
            d.polygon([(cx - 10, 205), (cx + 10, 205), (cx, 218)], fill=yel)
    elif st == "wait":
        wtext(im, (cx, 175), "يرجى الانتظار", 18, white)
    elif st in MENU_ITEMS:
        title, right, left = MENU_ITEMS[st]
        wtext(im, (cx, y0 + 11), title, 14, yel)
        side, row, tp = PRESS[st]
        for i, y in enumerate(SIDE_Y):
            for s, items in (("R", right), ("L", left)):
                it = items[i]
                if not it:
                    continue
                hot = s == side and i == row and t >= tp
                if hot and (t - tp) < 0.45 and int((t - tp) * 12) % 2:
                    hot = False
                col = (20, 40, 90) if hot else white
                if hot:
                    w = font(SANS if is_ar(it) else LATIN, 13).getlength(it) + 12
                    bx = (x1 - 4 - w, y - 9, x1 - 4, y + 9) if s == "R" else (x0 + 4, y - 9, x0 + 4 + w, y + 9)
                    d.rectangle(bx, fill=yel)
                if s == "R":
                    d.polygon([(x1 - 3, y), (x1 - 8, y - 4), (x1 - 8, y + 4)], fill=yel)
                    wtext(im, (x1 - 10, y), it, 13, col, anchor="rm")
                else:
                    d.polygon([(x0 + 3, y), (x0 + 8, y - 4), (x0 + 8, y + 4)], fill=yel)
                    wtext(im, (x0 + 10, y), it, 13, col, anchor="lm")
    elif st == "pin":
        wtext(im, (cx, y0 + 11), "أدخل الرقم السري", 14, yel)
        n = sum(1 for k in T["pin_keys"] if t >= k)
        bevel(d, (cx - 60, 160, cx + 60, 196), (240, 246, 255), (255, 255, 255), (170, 180, 200), 2)
        for i in range(4):
            if i < n:
                d.ellipse((cx - 44 + i * 26, 171, cx - 30 + i * 26, 185), fill=(20, 40, 90))
            elif i == n and int(t * 3) % 2 == 0:
                d.rectangle((cx - 44 + i * 26, 182, cx - 30 + i * 26, 185), fill=(20, 40, 90))
        wtext(im, (cx, 225), "ثم اضغط «إدخال»", 13, white)
    elif st == "proc":
        wtext(im, (cx, y0 + 11), "سحب نقدي: 500 ريال", 14, yel)
        wtext(im, (cx, 160), "جارٍ تنفيذ العملية", 17, white)
        k = int(t * 8) % 8
        for i in range(8):
            a = 2 * math.pi * i / 8
            col = yel if i == k else (90, 140, 210)
            px, py = cx + 18 * math.cos(a), 208 + 18 * math.sin(a)
            d.rectangle((px - 3, py - 3, px + 3, py + 3), fill=col)
    elif st == "takecard":
        wtext(im, (cx, 170), "فضلًا استلم بطاقتك", 18, white)
        d.polygon([(cx + 60, 205), (cx + 80, 205), (cx + 70, 220)], fill=yel)
    elif st == "takecash":
        wtext(im, (cx, 170), "فضلًا استلم النقود", 18, white)
        d.polygon([(cx - 10, 205), (cx + 10, 205), (cx, 220)], fill=yel)
    else:
        wtext(im, (cx, 165), "شكرًا لك", 22, yel, path=KUFI)
        wtext(im, (cx, 205), "لا تنسَ إيصالك", 14, white)


def draw_card_below(im, slot, length, x_pad=8, chip=True):
    """Card sticking out of the slot downwards by `length` px (clipped at slot)."""
    if length <= 0:
        return
    d = ImageDraw.Draw(im)
    x0, sy = slot[0] + x_pad, slot[3]
    x1 = slot[2] - x_pad
    top = sy
    bot = sy + length
    d.rectangle((x0, top, x1, bot), fill=(40, 96, 200))
    d.rectangle((x0, top, x0 + 2, bot), fill=(100, 150, 240))
    d.rectangle((x1 - 2, top, x1, bot), fill=(20, 56, 130))
    # chip near the far end (top) -> shows "chip side up, inserted first"
    cy = bot - 70 + 14
    if chip and cy > top + 2:
        d.rectangle((x0 + 10, cy, x0 + 26, min(cy + 12, bot)), fill=(232, 190, 80))
    if bot - 4 > top:
        d.rectangle((x0, bot - 3, x1, bot), fill=(20, 56, 130))


def atm_world(t):
    im = ATM.copy()
    d = ImageDraw.Draw(im)
    draw_screen(im, t)
    # side-button press flash
    st = screen_state(t)
    for k, (side, row, tp) in PRESS.items():
        if st == k and press_active(t, tp):
            x0 = 306 if side == "R" else 40
            y = SIDE_Y[row]
            bevel(d, (x0, y - 6, x0 + 14, y + 10), (255, 214, 90), (255, 240, 170), (190, 150, 40), 2)
    # keypad
    pin_seq = ["2", "5", "8", "0"]
    for lab in KEYS:
        pressed = False
        for tp, k in zip(T["pin_keys"], pin_seq):
            if k == lab and press_active(t, tp, 0.22):
                pressed = True
        if lab == "enter" and press_active(t, T["pin_enter"], 0.3):
            pressed = True
        draw_key(d, lab, pressed)
    for lab in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"):
        x0, y0, x1, y1 = KEYS[lab]
        wtext(im, ((x0 + x1) // 2, (y0 + y1) // 2 - 1), lab, 15, (40, 44, 52))
    for lab, s in (("cancel", "إلغاء"), ("clear", "تصحيح"), ("enter", "إدخال")):
        x0, y0, x1, y1 = KEYS[lab]
        wtext(im, ((x0 + x1) // 2, (y0 + y1) // 2), s, 10, (255, 255, 255))
    # card slot light
    want_card = (T["s1"] <= t < T["card_in"][1]) or (T["eject"][0] <= t < T["take_card"])
    on = want_card and int(t * 4) % 2 == 0
    d.rectangle((SLOT[0], SLOT[3] + 2, SLOT[2], SLOT[3] + 4), fill=(90, 240, 130) if on else (40, 90, 60))
    # card insert: slides up into slot
    a, b = T["card_in"]
    if t < b:
        L = 140 * (1 - e_in(lin(t, a, b))) if t >= a else 140 + 160 * (1 - e_out(lin(t, T["s1"], a)))
        draw_card_below(im, SLOT, int(L))
    # card eject / take
    a, b = T["eject"]
    if a <= t < T["take_card"] + 0.4:
        L = 70 * e_out(lin(t, a, b))
        if t >= T["take_card"]:
            L = 70 + 200 * e_in(lin(t, T["take_card"], T["take_card"] + 0.4))
            # pulled away: draw detached card moving down
            dy = int(L - 70)
            d.rectangle((SLOT[0] + 8, SLOT[3] + dy, SLOT[2] - 8, SLOT[3] + 70 + dy), fill=(40, 96, 200))
            d.rectangle((SLOT[0] + 18, SLOT[3] + 56 + dy, SLOT[0] + 34, SLOT[3] + 68 + dy), fill=(232, 190, 80))
        else:
            draw_card_below(im, SLOT, int(L), chip=False)
            # chip at the outer end when coming back out
            if L > 20:
                d.rectangle((SLOT[0] + 18, SLOT[3] + L - 16, SLOT[0] + 34, SLOT[3] + L - 4), fill=(232, 190, 80))
    # dispenser
    a, b = T["cash"]
    lit = (a - 0.3 <= t < T["take_cash"]) and int(t * 4) % 2 == 0
    d.rectangle((DISP[0], DISP[3] + 2, DISP[2], DISP[3] + 4), fill=(90, 240, 130) if lit else (40, 90, 60))
    if a <= t < T["take_cash"] + 0.4:
        L = 64 * e_out(lin(t, a, b))
        dy = 0
        if t >= T["take_cash"]:
            dy = int(220 * e_in(lin(t, T["take_cash"], T["take_cash"] + 0.4)))
        for i in range(4):
            off = i * 3
            bx0, bx1 = DISP[0] + 18 + off, DISP[2] - 18 - (3 * 3 - off)
            top, bot = DISP[3] - 4 + dy, DISP[3] + L - i * 2 + dy
            if bot > top:
                d.rectangle((bx0, top, bx1, bot), fill=(110 + i * 8, 180, 110 + i * 4))
                d.rectangle((bx0, bot - 2, bx1, bot), fill=(60, 120, 70))
        if L > 30:
            cxm = (DISP[0] + DISP[2]) // 2
            d.ellipse((cxm - 14, DISP[3] + L - 34 + dy, cxm + 14, DISP[3] + L - 8 + dy), outline=(50, 110, 60), width=3)
            wtext(im, (DISP[2] - 40, DISP[3] + L - 14 + dy), "500", 12, (40, 90, 50))
    # receipt
    a, b = T["rcpt"]
    if t >= a:
        L = int(80 * lin(t, a, b))
        x0, x1 = RCPT[0] + 6, RCPT[2] - 6
        d.rectangle((x0, RCPT[3], x1, RCPT[3] + L), fill=(250, 250, 244))
        for y in range(RCPT[3] + 8, RCPT[3] + L - 4, 8):
            d.line((x0 + 6, y, x1 - 6 - (y % 16), y), fill=(150, 150, 150), width=2)
    return im


# ------------------------------------------------------------- labels ------
class Label:
    def __init__(self, t0, t1, l1, l2, target, rise=230, below=False):
        self.t0, self.t1, self.l1, self.l2 = t0, t1, l1, l2
        self.target, self.rise, self.below = target, rise, below


F1, F2 = font(SANS, 42), font(SANS, 34)
CPS = 40  # typewriter speed, chars / s


def draw_label(img, lab, cam, t):
    if not (lab.t0 <= t < lab.t1):
        return []
    d = ImageDraw.Draw(img)
    tx, ty = to_screen(cam, *lab.target)
    n = int((t - lab.t0) * CPS)
    s1 = lab.l1[:n]
    s2 = lab.l2[: max(0, n - len(lab.l1) - 3)]
    w1 = F1.getlength(lab.l1, direction="rtl")
    w2 = F2.getlength(lab.l2, direction="rtl") if lab.l2 else 0
    wbox = max(w1, w2)
    hbox = 64 + (56 if lab.l2 else 0)
    R = clamp(tx + 70, 40 + wbox, W - 34)
    top = ty + lab.rise if lab.below else ty - lab.rise - hbox
    top = clamp(top, 150, H - 150 - hbox)
    kw = dict(direction="rtl", language="ar", anchor="ra", stroke_width=5, stroke_fill=(10, 12, 16))
    # callout line grows from the label to the target
    p = e_out(lin(t, lab.t0 + 0.05, lab.t0 + 0.4))
    lx = clamp(tx, R - wbox + 16, R - 16)
    ly = top + hbox + 6 if ty > top else top - 8
    ex, ey = mix(lx, tx, p), mix(ly, ty, p)
    d.line((lx, ly, ex, ey), fill=(10, 12, 16), width=7)
    d.line((lx, ly, ex, ey), fill=(255, 255, 255), width=3)
    if p > 0.95:
        r = 9 + (2 if int(t * 4) % 2 else 0)
        d.rectangle((tx - r, ty - r, tx + r, ty + r), outline=(10, 12, 16), width=6)
        d.rectangle((tx - r, ty - r, tx + r, ty + r), outline=(255, 255, 255), width=3)
    if s1:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((R - wbox - 18, top - 8, R + 18, top + hbox + 4), 12,
                                             fill=(8, 12, 16, 150))
        img.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(img)
        d.text((R, top), s1, font=F1, fill=(255, 255, 255), **kw)
    if s2:
        d.text((R, top + 66), s2, font=F2, fill=(255, 214, 90), **kw)
    # return typing events for SFX bookkeeping
    return []


def big_title(img, text, t, t0, y, size=74, color=(255, 255, 255)):
    if t < t0:
        return
    d = ImageDraw.Draw(img)
    n = int((t - t0) * 18) + 1
    f = font(KUFI, size)
    full_w = f.getlength(text, direction="rtl")
    R = W / 2 + full_w / 2
    d.text((R, y), text[:n], font=f, fill=color, anchor="rm", direction="rtl", language="ar",
           stroke_width=8, stroke_fill=(10, 12, 16))


# -------------------------------------------------------- scene timelines ---
cam_s0 = Cam([
    (0.0, 180, 320, 360, "lin"),
    (2.0, 236, 370, 318, "lin"),   # slow creep toward the ATM
    (2.95, S0_SLOT[0], S0_SLOT[1], 44, "in"),   # punch-in (zoom-through)
])
cam_card = Cam([
    (2.8, 82, 306, 120, "lin"),
    (3.7, 170, 330, 300, "out"),
    (4.8, 175, 330, 312, "lin"),
])
FULL = (180, 330, 352)
SCREEN = (180, 190, 270)
KEYPAD = (150, 300, 270)
SLOTV = (262, 330, 210)
DISPV = (180, 470, 270)
RCPTV = (250, 400, 230)
cam_s1 = Cam([
    (4.8, *FULL, "lin"),
    (6.8, 236, 320, 300, "io"),       # slow zoom toward the slot
    (7.3, *SCREEN, "io"),
    (8.9, 182, 186, 258, "lin"),
    (9.4, *KEYPAD, "io"),
    (11.6, 146, 304, 252, "lin"),
    (12.1, *SCREEN, "io"),
    (15.75, 182, 186, 250, "lin"),
    (16.15, 180, 180, 168, "in"),      # punch-in on "processing"
    (16.9, 180, 180, 164, "lin"),
    (17.3, *SLOTV, "io"),              # fast sideways push to the slot
    (19.0, 264, 334, 200, "lin"),
    (19.6, *DISPV, "io"),              # zoom out + pan down
    (21.4, 180, 474, 260, "lin"),
    (21.8, *RCPTV, "io"),
    (23.6, 252, 404, 222, "lin"),
])
cam_s0_end = Cam([
    (23.2, S0_SLOT[0] - 20, S0_SLOT[1] - 10, 110, "lin"),
    (25.0, 180, 320, 360, "out"),      # zoom back out to the opening shot
    (26.0, 180, 320, 360, "lin"),
])

LABELS_CARD = [Label(3.05, 4.8, "جهّز بطاقتك", "وتأكّد أنك تتذكر رقمك السري", (82, 306), rise=150)]
LABELS_S1 = [
    Label(5.45, 7.0, "١. أدخل البطاقة", "الشريحة للأعلى والسهم للداخل", (270, 306), rise=210),
    Label(7.45, 8.95, "٢. اختر اللغة", "اضغط الزر بجانب «العربية»", (313, SIDE_Y[0]), rise=200, below=True),
    Label(9.5, 11.85, "٣. أدخل الرقم السري", "وغطِّ لوحة المفاتيح بيدك", (115, 350), rise=170, below=True),
    Label(12.25, 13.85, "٤. اختر «سحب نقدي»", "من قائمة الخدمات", (313, SIDE_Y[0]), rise=200, below=True),
    Label(14.05, 15.85, "٥. اختر المبلغ", "أو اضغط «مبلغ آخر» واكتبه", (47, SIDE_Y[0]), rise=200, below=True),
    Label(17.45, 19.05, "٦. استرجع بطاقتك", "لا تتركها في الجهاز", (270, 350), rise=240),
    Label(19.85, 21.45, "٧. خذ النقود", "وعُدّها قبل أن تغادر", (180, 520), rise=250),
    Label(21.95, 23.2, "٨. خذ الإيصال", "واحتفظ به للمراجعة", (270, 440), rise=250),
]


def render_scene_card(t):
    cam = cam_card.at(t)
    f = shoot(card_world(t), cam)
    for lab in LABELS_CARD:
        draw_label(f, lab, cam, t)
    return f


def render_s0(t, holding, cam):
    return shoot(street_world(holding, t if holding == "card" else 2.0), cam)


def render_s1(t):
    cam = cam_s1.at(t)
    f = shoot(atm_world(t), cam)
    for lab in LABELS_S1:
        draw_label(f, lab, cam, t)
    return f


def push(old, new, p, up=True):
    out = Image.new("RGB", (W, H))
    off = int(e_io(p) * H)
    if up:
        out.paste(old, (0, -off))
        out.paste(new, (0, H - off))
        seam = H - off
    else:
        out.paste(old, (0, off))
        out.paste(new, (0, off - H))
        seam = off
    d = ImageDraw.Draw(out)
    d.rectangle((0, seam - 3, W, seam + 3), fill=(190, 240, 230))
    return out


END_BG = None


def end_card(t):
    global END_BG
    if END_BG is None:
        bg = shoot(street_world("cash", 2.0), (180, 320, 360))
        END_BG = Image.blend(bg, Image.new("RGB", (W, H), (8, 14, 16)), 0.72)
    f = END_BG.copy()
    d = ImageDraw.Draw(f)
    tl = t - 26.0
    # pixel lock icon, colour pulses like the reference end-card logo
    hue = (math.sin(tl * 3) + 1) / 2
    col = (int(mix(255, 120, hue)), int(mix(214, 230, hue)), int(mix(90, 140, hue)))
    s = 1 + 0.06 * math.sin(tl * 6)
    cx, cy = W / 2, 560
    r = 70 * s
    d.rounded_rectangle((cx - r, cy - r * 0.55, cx + r, cy + r * 0.95), 10, fill=col, outline=(10, 12, 16), width=6)
    d.arc((cx - r * 0.62, cy - r * 1.35, cx + r * 0.62, cy + r * 0.1), 180, 360, fill=col, width=int(16 * s))
    d.rectangle((cx - 8, cy + 4, cx + 8, cy + 42), fill=(10, 12, 16))
    if tl > 0.15:
        big_title(f, "سحب النقود من الصراف", t, 26.15, 300, 56)
        big_title(f, "في ٨ خطوات", t, 26.6, 380, 56, (255, 214, 90))
    if tl > 1.2:
        big_title(f, "لا تشارك رقمك السري", t, 27.2, 760, 46)
        big_title(f, "مع أي شخص", t, 27.6, 830, 46)
    if t > DUR - 0.6:
        f = Image.blend(f, Image.new("RGB", (W, H), (0, 0, 0)), lin(t, DUR - 0.6, DUR))
    return f


def frame(t):
    if t < 2.8:
        return render_s0(t, "card", cam_s0.at(t))
    if t < 3.0:
        a = render_s0(t, "card", cam_s0.at(t))
        b = render_scene_card(t)
        return Image.blend(a, b, lin(t, 2.8, 3.0))
    if t < 4.8:
        return render_scene_card(t)
    if t < 5.25:
        return push(render_scene_card(t), render_s1(t), lin(t, 4.8, 5.25), up=True)
    if t < 23.2:
        return render_s1(t)
    if t < 23.6:
        new = render_s0(t, "cash", cam_s0_end.at(t))
        return push(render_s1(t), new, lin(t, 23.2, 23.6), up=False)
    if t < 26.0:
        f = render_s0(t, "cash", cam_s0_end.at(t))
        big_title(f, "تمّ السحب بنجاح", t, 24.3, 120)
        return f
    return end_card(t)


# ================================================================== AUDIO ===
SR = 44100


def audio():
    n = int(DUR * SR)
    mus = np.zeros(n)
    sfx = np.zeros(n)
    bpm = 132
    beat = 60 / bpm

    def note_hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def add(buf, t0, sig):
        i = int(t0 * SR)
        if i >= n:
            return
        j = min(n, i + len(sig))
        buf[i:j] += sig[: j - i]

    def sq(f, d, duty=0.25, vol=0.2):
        tt = np.arange(int(d * SR)) / SR
        w = np.where((tt * f) % 1 < duty, 1.0, -1.0)
        env = np.minimum(1, tt / 0.005) * np.exp(-tt * 3.0)
        return w * env * vol

    def tri(f, d, vol=0.3):
        tt = np.arange(int(d * SR)) / SR
        w = 2 * np.abs(2 * ((tt * f) % 1) - 1) - 1
        env = np.minimum(1, tt / 0.005) * np.clip(1 - tt / d, 0, 1)
        return w * env * vol

    def noise(d, vol=0.1, decay=40):
        tt = np.arange(int(d * SR)) / SR
        return np.random.uniform(-1, 1, len(tt)) * np.exp(-tt * decay) * vol

    # C  Am  F  G   (two bars each chord = 8 beats)
    prog = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [57, 60, 65]), (43, [55, 59, 62])]
    melody = [72, 76, 79, 76, 74, 72, 74, 76, 72, 69, 72, 76, 74, 72, 71, 74]
    end_music = 26.0
    t, step = 0.0, 0
    while t < end_music:
        bar = int(t / (beat * 4))
        root, chord = prog[(bar // 1) % 4]
        if step % 2 == 0:
            add(mus, t, tri(note_hz(root), beat / 2 * 0.9, 0.28))
        add(mus, t, sq(note_hz(chord[step % 3] + 12), beat / 4 * 0.9, 0.125, 0.05))
        if step % 4 == 0:
            m = melody[(step // 4) % len(melody)]
            add(mus, t, sq(note_hz(m), beat * 0.9, 0.5, 0.07))
            kick = np.sin(2 * np.pi * np.cumsum(np.linspace(150, 45, int(0.12 * SR))) / SR)
            add(mus, t, kick * np.exp(-np.arange(len(kick)) / SR * 25) * 0.35)
        if step % 2 == 1:
            add(mus, t, noise(0.04, 0.05, 90))
        t += beat / 4
        step += 1
    # final sting + end-card pad
    for i, m in enumerate([72, 76, 79, 84]):
        add(mus, 24.3 + i * 0.09, sq(note_hz(m), 0.6, 0.5, 0.08))
    for m in (48, 60, 64, 67):
        tt = np.arange(int(4.6 * SR)) / SR
        w = np.where((tt * note_hz(m)) % 1 < 0.5, 1.0, -1.0) * 0.04
        add(mus, 26.0, w * np.minimum(1, tt / 0.3) * np.clip(1 - tt / 4.6, 0, 1))

    # ---- SFX
    def whoosh(t0, d=0.35, vol=0.25):
        tt = np.arange(int(d * SR)) / SR
        nz = np.random.uniform(-1, 1, len(tt))
        k = np.ones(8) / 8
        nz = np.convolve(nz, k, "same")
        env = np.sin(np.pi * tt / d) ** 2
        add(sfx, t0, nz * env * vol)

    def beep(t0, f=1400, d=0.08, vol=0.12):
        add(sfx, t0, sq(f, d, 0.5, vol))

    for tw in (2.0, 4.8, 15.75, 16.9, 19.0, 23.2):
        whoosh(tw)
    for k in T["pin_keys"]:
        beep(k)
    beep(T["pin_enter"], 1800, 0.12)
    for tp in (T["lang_press"], T["menu_press"], T["amt_press"]):
        beep(tp, 1200)
    whoosh(T["card_in"][0], 0.8, 0.12)
    whoosh(T["eject"][0], 0.6, 0.12)
    for i in range(int((T["cash"][1] - T["cash"][0]) / 0.035)):
        add(sfx, T["cash"][0] + i * 0.035, noise(0.03, 0.12, 120))
    rc = T["rcpt"]
    tt = np.arange(int((rc[1] - rc[0]) * SR)) / SR
    add(sfx, rc[0], np.sign(np.sin(2 * np.pi * 220 * tt)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * tt))) * 0.04)
    # typewriter blips while labels type
    for lab in LABELS_CARD + LABELS_S1:
        chars = len(lab.l1) + len(lab.l2) + 3
        for i in range(0, chars, 2):
            tb = lab.t0 + i / CPS
            if tb < lab.t1:
                beep(tb, 900 + 200 * (i % 3), 0.025, 0.03)
    for tb in np.arange(24.3, 24.3 + 16 / 18, 1 / 18):
        beep(float(tb), 1000, 0.025, 0.03)

    mix_ = mus * 0.8 + sfx
    fade = np.ones(n)
    fo = int(0.8 * SR)
    fade[-fo:] = np.linspace(1, 0, fo)
    mix_ *= fade
    mix_ /= max(1e-6, np.abs(mix_).max()) / 0.85
    pcm = (mix_ * 32767).astype(np.int16)
    path = os.path.join(OUT_DIR, "audio.wav")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return path


def main():
    if os.environ.get("PREVIEW"):
        for ts in os.environ["PREVIEW"].split(","):
            frame(float(ts)).save(os.path.join(OUT_DIR, f"preview_{float(ts):05.2f}.png"))
        return
    wav = audio()
    out = os.path.join(OUT_DIR, "atm_withdrawal_ar.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int(DUR * FPS)
    for i in range(nf):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0:
            print(f"frame {i}/{nf}", flush=True)
    p.stdin.close()
    p.wait()
    print("wrote", out)


if __name__ == "__main__":
    main()
