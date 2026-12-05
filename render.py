#!/usr/bin/env python3
"""Render the news-image-20261204 newspaper collage (deterministic, PIL only).

Usage: python3 render.py a   -> cand-a.png
       python3 render.py b   -> cand-b.png
No randomness, no timestamps, no network. Output is 1024x1024 PNG.
"""
import sys
import hashlib
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (178, 34, 34)
DARK = (28, 32, 44)
GOLD = (184, 134, 11)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, max_w, leading=None):
    if leading is None:
        leading = fnt.size + 4
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


REGION_COLORS = {
    "ASIA": (178, 34, 34), "EUROPE": (30, 90, 160), "AFRICA": (34, 120, 60),
    "AMERICAS": (200, 110, 10), "MIDEAST": (110, 60, 140), "WORLD": (60, 60, 60),
}

BRIEFS = [
    ("EUROPE", "Sarov nuclear fire kills 5", "Blaze at Russia's top research centre."),
    ("EUROPE", "Germany summons envoy", "Russian strikes hit Kyiv embassy."),
    ("EUROPE", "Estonia shuts Russia border", "Crossings closed for six months."),
    ("EUROPE", "Norway ousts Nobel chair", "First sitting chair not reappointed."),
    ("EUROPE", "Spain's right wins", "PP-Vox end eight years of Sanchez."),
    ("EUROPE", "El Nino runs into 2027", "WMO warns of prolonged extremes."),
    ("MIDEAST", "Gaza camps flood", "Winter rains swamp displaced families."),
    ("MIDEAST", "Peacekeepers for Gaza", "Israel approves pilot force."),
    ("MIDEAST", "Grenade hits Lebanon troops", "Three soldiers hurt in protests."),
    ("MIDEAST", "Syria rejects Assad debts", "Damascus won't pay Russia, Iran."),
    ("MIDEAST", "Vance in Gulf on Iran", "US envoy meets Qatar, UAE officials."),
    ("MIDEAST", "UN: crimes in Lebanon", "Report faults Israel, Hezbollah."),
    ("ASIA", "Papua unrest kills 62", "Police report deaths in Indonesia."),
    ("ASIA", "India passes women's quota", "Parliament approves reservation."),
    ("ASIA", "Cheetah cubs at Kuno", "Four cubs lift India's total to 66."),
    ("ASIA", "China jails US researcher", "Min Zin jailed before summit."),
    ("ASIA", "Joshua Wong appeals", "Hong Kong activist fights 10-year term."),
    ("ASIA", "RBI hikes rate to 6%", "Repo up 50 points to tame prices."),
    ("AMERICAS", "Fort Hood execution today", "Army sets firing squad for Hasan."),
    ("AMERICAS", "Bolton jailed 6 months", "Ex-Trump adviser mishandled secrets."),
    ("AMERICAS", "Huang grilled in Senate", "Nvidia chief quizzed on AI chips."),
    ("AMERICAS", "Gonzalez back in Venezuela", "Exiled leader returns after 2 years."),
    ("WORLD", "Chess: Sindarov leads", "Game 9 drawn; Gukesh trails by two."),
    ("WORLD", "UN seeks $2.8bn for Horn", "Appeal to fight hunger, famine risk."),
]

HEROES = [
    ("KYIV UNDER FIRE",
     "Russian strikes kill 25 in Kyiv and damage the German embassy; "
     "Berlin summons Moscow's envoy in protest.", "kyiv"),
    ("KIM'S BEIJING FINALE",
     "Kim Jong Un wraps up his first state visit to China: talks and "
     "banquet with Xi Jinping, 21-gun salute.", "train"),
    ("BITCOIN BELOW $50K",
     "Bitcoin slides under $50,000 as encryption-security fears grip "
     "crypto; fear gauge hits a record low.", "bitcoin"),
]


def scene_train(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(135, 180, 210))
    d.ellipse([x + w - 52, y + 10, x + w - 12, y + 50], fill=(250, 200, 60))
    for i, bh in enumerate([52, 78, 64, 90, 58]):
        bx = x + 8 + i * 30
        d.rectangle([bx, y + h - 58 - bh, bx + 24, y + h - 58], fill=(90, 100, 120))
        for wy in range(3):
            d.rectangle([bx + 4, y + h - 50 - bh + wy * 12, bx + 20,
                         y + h - 42 - bh + wy * 12], fill=(250, 220, 120))
    d.rectangle([x, y + h - 58, x + w, y + h - 52], fill=(70, 70, 70))
    d.rectangle([x + 12, y + h - 50, x + w - 12, y + h - 22], fill=(178, 34, 34))
    d.rectangle([x + 12, y + h - 50, x + w - 12, y + h - 44], fill=(120, 20, 20))
    for i in range(6):
        wx = x + 24 + i * 44
        d.rectangle([wx, y + h - 40, wx + 30, y + h - 28], fill=(200, 230, 245))
    for i in range(4):
        cx = x + 40 + i * 70
        d.ellipse([cx, y + h - 22, cx + 18, y + h - 6], fill=(30, 30, 30))
    d.line([x, y + h - 4, x + w, y + h - 4], fill=(50, 50, 50), width=3)


def scene_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 244, 220))
    d.rectangle([x, y, x + w, y + 26], fill=(30, 60, 110))
    d.text((x + 8, y + 5), "SEISMOGRAPH  M7.5  ALEUTIAN IS.", font=font(SANS_B, 13),
           fill=(255, 255, 255))
    pts = []
    px, py = x + 10, y + 95
    spikes = [0, 6, -8, 26, -46, 60, -70, 44, -20, 10, -6, 4, 0, -3, 2, 0]
    for i, s in enumerate(spikes):
        pts.append((px + i * 18, py - s))
    d.line(pts, fill=(178, 34, 34), width=3)
    for i in range(5):
        d.line([x + 8, y + 40 + i * 22, x + w - 8, y + 40 + i * 22],
               fill=(220, 210, 190), width=1)
    wy = y + h - 34
    for i in range(3):
        d.arc([x - 20 + i * 90, wy - 8, x + 70 + i * 90, wy + 34],
              start=180, end=360, fill=(20, 90, 160), width=4)
    d.rectangle([x, wy + 12, x + w, y + h], fill=(20, 90, 160))
    d.text((x + 8, wy + 16), "TSUNAMI WARNING ISSUED - LATER LIFTED",
           font=font(SANS_B, 12), fill=(255, 255, 255))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 48))
    for sx, sy in [(20, 18), (70, 34), (130, 14), (190, 30), (240, 16), (280, 36)]:
        d.ellipse([x + sx, y + sy, x + sx + 4, y + sy + 4], fill=(255, 240, 180))
    d.ellipse([x + w - 60, y + 12, x + w - 20, y + 52], fill=(230, 225, 200))
    d.rectangle([x + 20, y + h - 78, x + w - 20, y + h - 20], fill=(200, 190, 170))
    d.polygon([(x + 14, y + h - 78), (x + w // 2, y + h - 118),
               (x + w - 14, y + h - 78)], fill=(150, 40, 40))
    for i in range(5):
        cx = x + 34 + i * 52
        d.rectangle([cx, y + h - 74, cx + 16, y + h - 24], fill=(120, 115, 105))
    d.rectangle([x + w // 2 - 14, y + h - 62, x + w // 2 + 14, y + h - 24],
                fill=(60, 50, 45))
    d.polygon([(x + w - 70, y + h - 20), (x + w - 40, y + h - 70),
               (x + w - 10, y + h - 20)], fill=(240, 140, 40))
    d.polygon([(x + w - 58, y + h - 20), (x + w - 40, y + h - 52),
               (x + w - 22, y + h - 20)], fill=(250, 200, 60))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(15, 15, 25))


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 20, 28))
    d.ellipse([x + 14, y + 12, x + 66, y + 64], fill=(240, 170, 30))
    d.text((x + 40, y + 20), "B", font=font(SANS_B, 34), fill=(16, 20, 28),
           anchor="mm")
    d.text((x + 76, y + 16), "BITCOIN", font=font(SANS_B, 18),
           fill=(255, 255, 255))
    d.text((x + 76, y + 38), "BELOW $50,000", font=font(SANS_B, 22),
           fill=(240, 90, 60))
    for i in range(6):
        d.line([x + 8, y + 78 + i * 12, x + w - 8, y + 78 + i * 12],
               fill=(50, 58, 72), width=1)
    pts = [(x + 10, y + 82), (x + 60, y + 88), (x + 110, y + 80),
           (x + 150, y + 96), (x + 190, y + 104), (x + 230, y + 128),
           (x + 270, y + 138)]
    d.line(pts, fill=(240, 90, 60), width=4)
    d.ellipse([pts[-1][0] - 6, pts[-1][1] - 6, pts[-1][0] + 6,
               pts[-1][1] + 6], fill=(240, 90, 60))
    d.text((x + 10, y + h - 24), "-14% ON SECURITY FEARS",
           font=font(SANS_B, 13), fill=(240, 200, 90))


SCENES = {"train": scene_train, "quake": scene_quake, "kyiv": scene_kyiv,
          "bitcoin": scene_bitcoin}


def hero_panel(d, x, y, w, h, title, deck, kind, head_size=21):
    d.rectangle([x, y, x + w, y + h], outline=(120, 110, 95), width=2)
    sh = int(h * 0.52)
    SCENES[kind](d, x + 2, y + 2, w - 4, sh - 4)
    ty = y + sh + 8
    text_block(d, x + 10, ty, title, font(SANS_B, head_size), INK, w - 20,
               leading=head_size + 4)
    nlines = len(wrap(d, title, font(SANS_B, head_size), w - 20))
    dy = ty + nlines * (head_size + 4) + 4
    text_block(d, x + 10, dy, deck, font(SANS, 13), (60, 60, 60), w - 20, leading=17)


def masthead(d):
    d.rectangle([16, 16, 1008, 108], fill=DARK)
    d.text((512, 30), "THE WORLD TODAY", font=font(SERIF_B, 46),
           fill=(255, 255, 255), anchor="ma")
    d.text((512, 82), "SATURDAY 5 DECEMBER 2026  ·  30 STORIES  ·  6 REGIONS",
           font=font(SANS_B, 17), fill=(240, 200, 90), anchor="ma")
    d.line([16, 112, 1008, 112], fill=RED, width=3)


def map_band(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 235, 240), outline=(120, 110, 95),
                width=2)
    d.text((x + 12, y + 8), "THE WORLD AT A GLANCE", font=font(SANS_B, 15), fill=INK)
    blobs = [
        ("N AMERICA 5", [(50, 12), (130, 6), (180, 18), (172, 52), (118, 60),
                         (60, 50)], (70, 130, 180)),
        ("S AMERICA 2", [(185, 76), (225, 74), (238, 92), (212, 100), (188, 88)],
         (200, 110, 10)),
        ("EUROPE 8", [(440, 8), (500, 4), (520, 22), (492, 38), (448, 30)],
         (30, 90, 160)),
        ("AFRICA 2", [(448, 56), (505, 54), (522, 78), (498, 98), (462, 88),
                      (442, 70)], (34, 120, 60)),
        ("ASIA 8", [(545, 6), (700, 2), (820, 10), (858, 34), (800, 58),
                    (680, 62), (560, 50), (542, 26)], (178, 34, 34)),
        ("OCEANIA 1", [(795, 80), (858, 78), (872, 90), (828, 98), (792, 90)],
         (110, 60, 140)),
    ]
    ox, oy = x + 20, y + 26
    for label, pts, col in blobs:
        poly = [(ox + px, oy + py) for px, py in pts]
        d.polygon(poly, fill=col)
        cx = sum(p[0] for p in poly) // len(poly)
        cy = sum(p[1] for p in poly) // len(poly)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(220, 30, 30),
                  outline=(255, 255, 255), width=2)


def markets_strip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=RED)
    text = ("BITCOIN BELOW $50,000  ·  RBI HIKES RATE TO 6%  ·  "
            "EL NINO RUNS INTO 2027  ·  SPAIN'S RIGHT WINS")
    # Auto-fit: shrink the font until the full string fits inside the strip.
    size = 16
    fnt = font(SANS_B, size)
    max_w = w - 24
    while fnt.getlength(text) > max_w and size > 9:
        size -= 1
        fnt = font(SANS_B, size)
    d.text((x + w // 2, y + h // 2), text, font=fnt, fill=(255, 255, 255),
           anchor="mm")


def briefs_grid(d, x, y, cols, rows, cell_w, cell_h, items):
    for i, (region, lead, line) in enumerate(items):
        r, c = divmod(i, cols)
        bx = x + c * cell_w
        by = y + r * cell_h
        col = REGION_COLORS[region]
        d.rectangle([bx + 2, by + 4, bx + 12, by + 14], fill=col)
        d.text((bx + 17, by + 2), region, font=font(SANS_B, 10), fill=col)
        text_block(d, bx + 2, by + 17, lead, font(SANS_B, 12), INK, cell_w - 48,
                   leading=15)
        nlines = len(wrap(d, lead, font(SANS_B, 12), cell_w - 48))
        text_block(d, bx + 2, by + 17 + nlines * 15 + 1, line, font(SANS, 11),
                   (70, 70, 70), cell_w - 48, leading=14)


def footer(d):
    d.rectangle([16, 976, 1008, 1008], fill=DARK)
    d.text((512, 984), "SATURDAY 5 DECEMBER 2026  —  THE WORLD TODAY",
           font=font(SANS_B, 14), fill=(255, 255, 255), anchor="ma")


def render_a():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    masthead(d)
    hx, hy, hw, hh, gap = 16, 122, 317, 268, 10
    for i, (t, deck, kind) in enumerate(HEROES):
        hero_panel(d, hx + i * (hw + gap), hy, hw, hh, t, deck, kind, head_size=21)
    map_band(d, 16, 400, 992, 128)
    markets_strip(d, 16, 536, 992, 36)
    d.text((16, 582), "MORE FROM AROUND THE WORLD", font=font(SANS_B, 15), fill=INK)
    d.line([16, 604, 1008, 604], fill=INK, width=2)
    briefs_grid(d, 16, 612, 4, 6, 248, 60, BRIEFS)
    footer(d)
    return img


def render_b():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    masthead(d)
    # Big left hero: Kyiv strikes, large scene + headline + deck
    lx, ly, lw = 16, 122, 560, 
    lh = 300
    d.rectangle([lx, ly, lx + lw, ly + lh], outline=(120, 110, 95), width=2)
    scene_kyiv(d, lx + 2, ly + 2, lw - 4, 168)
    text_block(d, lx + 12, ly + 182, "KYIV UNDER FIRE",
               font(SANS_B, 30), INK, lw - 24, leading=34)
    text_block(d, lx + 12, ly + 224, HEROES[0][1], font(SANS, 15), (60, 60, 60),
               lw - 24, leading=19)
    # Two mini heroes below the big one
    my = ly + lh + 10
    hero_panel(d, lx, my, 275, 190, HEROES[1][0], HEROES[1][1], "train",
               head_size=17)
    hero_panel(d, lx + 285, my, 275, 190, HEROES[2][0], HEROES[2][1], "bitcoin",
               head_size=17)
    # Right column of briefs (12)
    rx = 592
    d.text((rx, 122), "THE DAY IN BRIEF", font=font(SANS_B, 16), fill=INK)
    d.line([rx, 144, 1008, 144], fill=INK, width=2)
    briefs_grid(d, rx, 152, 2, 6, 208, 78, BRIEFS[:12])
    # Bottom: map band + markets + briefs row
    map_band(d, 16, 636, 992, 128)
    markets_strip(d, 16, 772, 992, 36)
    d.text((16, 818), "MORE FROM AROUND THE WORLD", font=font(SANS_B, 15), fill=INK)
    d.line([16, 840, 1008, 840], fill=INK, width=2)
    briefs_grid(d, 16, 848, 6, 2, 165, 60, BRIEFS[12:])
    footer(d)
    return img


def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "a"
    img = render_a() if variant == "a" else render_b()
    out = "cand-%s.png" % variant
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print(out, len(data), "bytes, sha256:",
          hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
