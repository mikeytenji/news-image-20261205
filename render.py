#!/usr/bin/env python3
"""Render the THE WORLD TODAY newspaper collage (1024x1024, deterministic).

Usage: python3 render.py a  -> writes cand-a.png
PIL only, no network, no timestamps, no randomness.
"""
import hashlib
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (178, 34, 34)
NAVY = (28, 32, 44)
GOLD = (184, 134, 11)
GREY = (60, 60, 60)
OUTLINE = (120, 110, 95)
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    try:
        return ImageFont.truetype(str(Path(FONT_DIR) / name), size)
    except OSError:
        return ImageFont.load_default()


def serif_bold(size):
    return load_font("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return load_font("DejaVuSerif.ttf", size)


def sans_bold(size):
    return load_font("DejaVuSans-Bold.ttf", size)


def sans(size):
    return load_font("DejaVuSans.ttf", size)


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, font, fill, max_width, spacing=4):
    lines = wrap_text(draw, text, font, max_width)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + spacing
    return y


def centred(draw, cx, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)


# ---------------------------------------------------------------- scenes
def scene_kyiv(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(12, 16, 32))
    for sx, sy in [(18, 14), (52, 30), (96, 10), (150, 26), (210, 12), (250, 34)]:
        draw.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(230, 230, 210))
    draw.ellipse([x + w - 52, y + 10, x + w - 16, y + 46], fill=(235, 228, 190))
    # ground
    draw.rectangle([x, y + h - 22, x + w, y + h], fill=(24, 24, 28))
    # building
    bx, by = x + 48, y + 62
    bw, bh = 150, h - 22 - 62
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(210, 190, 150))
    draw.polygon([(bx - 8, by), (bx + bw // 2, by - 30), (bx + bw + 8, by)],
                 fill=(150, 40, 35))
    for wx in (bx + 18, bx + 68, bx + 118):
        draw.rectangle([wx, by + 16, wx + 24, by + 44], fill=(30, 30, 40))
    draw.rectangle([bx + bw // 2 - 14, by + bh - 34, bx + bw // 2 + 14, by + bh],
                   fill=(30, 30, 40))
    # flame triangle bottom right
    fx = x + w - 78
    draw.polygon([(fx, y + h - 24), (fx + 34, y + h - 24), (fx + 17, y + h - 78)],
                 fill=(230, 120, 20))
    draw.polygon([(fx + 8, y + h - 24), (fx + 26, y + h - 24), (fx + 17, y + h - 58)],
                 fill=(240, 200, 40))


def scene_beijing(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(180, 210, 230))
    draw.ellipse([x + w - 58, y + 8, x + w - 14, y + 52], fill=(240, 200, 60))
    bars = [(0, 62, 52, 96), (58, 40, 46, 118), (110, 70, 56, 88),
            (172, 48, 48, 110), (226, 66, 50, 92)]
    for bx, by, bw, bh in bars:
        draw.rectangle([x + bx, y + h - 34 - bh, x + bx + bw, y + h - 34],
                       fill=(110, 125, 145))
        for wy in range(0, bh - 12, 16):
            for wx in range(6, bw - 8, 14):
                draw.rectangle([x + bx + wx, y + h - 34 - bh + 8 + wy,
                                x + bx + wx + 6, y + h - 34 - bh + 14 + wy],
                               fill=(240, 210, 90))
    # rail + train
    draw.rectangle([x, y + h - 34, x + w, y + h - 30], fill=(70, 70, 75))
    draw.rectangle([x + 14, y + h - 62, x + w - 14, y + h - 34], fill=(178, 34, 34))
    for wx in range(x + 28, x + w - 30, 34):
        draw.rectangle([wx, y + h - 56, wx + 20, y + h - 42], fill=(235, 235, 220))
    for cx in (x + 52, x + 150, x + 248):
        draw.ellipse([cx, y + h - 30, cx + 16, y + h - 14], fill=(25, 25, 28))


def scene_bitcoin(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(15, 15, 18))
    for gy in range(y + 18, y + h - 18, 18):
        draw.line([(x + 10, gy), (x + w - 10, gy)], fill=(45, 45, 52), width=1)
    draw.ellipse([x + 14, y + 12, x + 62, y + 60], fill=GOLD)
    draw.text((x + 26, y + 14), "B", font=serif_bold(34), fill=(20, 20, 20))
    draw.text((x + 74, y + 16), "BITCOIN", font=sans_bold(22), fill=(245, 245, 245))
    draw.text((x + 74, y + 44), "BELOW $50,000", font=sans_bold(19), fill=(220, 60, 50))
    pts = [(x + 16, y + 78), (x + 80, y + 84), (x + 140, y + 76),
           (x + 200, y + 96), (x + 260, y + 110), (x + w - 18, y + 122)]
    draw.line(pts, fill=(220, 50, 40), width=4)
    draw.ellipse([pts[-1][0] - 6, pts[-1][1] - 6, pts[-1][0] + 6, pts[-1][1] + 6],
                 fill=(220, 50, 40))
    draw.text((x + 14, y + h - 28), "-14% ON SECURITY FEARS",
              font=sans_bold(14), fill=GOLD)


# ---------------------------------------------------------------- briefs
REGION_COLOURS = {
    "ASIA": (178, 34, 34),
    "EUROPE": (40, 80, 160),
    "AFRICA": (30, 130, 70),
    "AMERICAS": (210, 110, 20),
    "MIDEAST": (120, 60, 150),
    "WORLD": (70, 70, 70),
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


def draw_panel(draw, x, y, w, h, scene, headline, deck):
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                   outline=OUTLINE, width=2)
    scene_h = int(h * 0.52)
    scene(draw, x + 2, y + 2, w - 4, scene_h - 2)
    ty = y + scene_h + 10
    draw_wrapped(draw, x + 10, ty, headline, sans_bold(21), INK, w - 20, spacing=2)
    draw_wrapped(draw, x + 10, ty + 30, deck, sans(13), GREY, w - 20, spacing=2)


def draw_map_band(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(225, 235, 240),
                   outline=INK, width=2)
    draw.text((x + 12, y + 8), "THE WORLD AT A GLANCE",
              font=sans_bold(15), fill=INK)
    blobs = [
        # (colour, polygon points, pin centre)
        ((90, 130, 170), [(55, 452), (120, 432), (185, 438), (215, 458),
                          (200, 488), (140, 492), (80, 486), (55, 468)], (135, 462)),
        ((230, 130, 60), [(222, 505), (255, 498), (275, 508), (262, 525),
                          (235, 525), (220, 516)], (248, 512)),
        ((60, 110, 190), [(478, 438), (520, 428), (560, 438), (552, 462),
                          (510, 466), (480, 458)], (518, 447)),
        ((40, 150, 80), [(482, 486), (525, 478), (562, 490), (548, 522),
                          (505, 525), (480, 508)], (520, 502)),
        ((200, 60, 60), [(585, 442), (660, 428), (760, 432), (850, 440),
                         (895, 462), (870, 488), (760, 490), (650, 488),
                         (590, 470)], (735, 460)),
        ((140, 90, 180), [(835, 510), (875, 502), (910, 512), (895, 525),
                          (850, 525), (832, 518)], (872, 514)),
    ]
    for colour, poly, (px, py) in blobs:
        draw.polygon(poly, fill=colour)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                     outline=(255, 255, 255), width=2)


def draw_markets(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=RED)
    text = ("BITCOIN BELOW $50,000 \u00b7 RBI HIKES RATE TO 6% \u00b7 "
            "EL NINO RUNS INTO 2027 \u00b7 SPAIN'S RIGHT WINS")
    size = 16
    while size > 9:
        font = sans_bold(size)
        if draw.textlength(text, font=font) <= w - 16:
            break
        size -= 1
    font = sans_bold(size)
    centred(draw, x + w // 2, y + (h - size) // 2 - 2, text, font, (255, 255, 255))


def draw_briefs(draw, x0, y0):
    cell_w, cell_h = 248, 60
    for i, (region, lead, deck) in enumerate(BRIEFS):
        col, row = i % 4, i // 4
        cx = x0 + col * cell_w
        cy = y0 + row * cell_h
        colour = REGION_COLOURS[region]
        draw.rectangle([cx, cy + 2, cx + 9, cy + 11], fill=colour)
        draw.text((cx + 14, cy), region, font=sans_bold(10), fill=colour)
        draw_wrapped(draw, cx, cy + 15, lead, sans_bold(12), INK, 200, spacing=1)
        draw_wrapped(draw, cx, cy + 32, deck, sans(11), GREY, 200, spacing=1)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    # masthead
    draw.rectangle([16, 16, 1008, 108], fill=NAVY)
    centred(draw, 512, 26, "THE WORLD TODAY", serif_bold(46), (255, 255, 255))
    centred(draw, 512, 82, "SATURDAY 5 DECEMBER 2026 \u00b7 30 STORIES \u00b7 6 REGIONS",
            sans_bold(17), GOLD)
    draw.rectangle([16, 112, 1008, 114], fill=RED)
    # hero row
    panels = [
        (scene_kyiv, "KYIV UNDER FIRE",
         "Russian strikes kill 25 in Kyiv and damage the German embassy; "
         "Berlin summons Moscow's envoy in protest."),
        (scene_beijing, "KIM'S BEIJING FINALE",
         "Kim Jong Un wraps up his first state visit to China: talks and "
         "banquet with Xi Jinping, 21-gun salute."),
        (scene_bitcoin, "BITCOIN BELOW $50K",
         "Bitcoin slides under $50,000 as encryption-security fears grip "
         "crypto; fear gauge hits a record low."),
    ]
    for i, (scene, headline, deck) in enumerate(panels):
        draw_panel(draw, 16 + i * 327, 122, 317, 268, scene, headline, deck)
    # world map band
    draw_map_band(draw, 16, 400, 992, 128)
    # markets strip
    draw_markets(draw, 16, 536, 992, 36)
    # section header
    draw.text((16, 582), "MORE FROM AROUND THE WORLD",
              font=sans_bold(15), fill=INK)
    draw.rectangle([16, 604, 1008, 605], fill=INK)
    # briefs grid
    draw_briefs(draw, 16, 612)
    # footer
    draw.rectangle([16, 976, 1008, 1008], fill=NAVY)
    centred(draw, 512, 984, "SATURDAY 5 DECEMBER 2026 \u2014 THE WORLD TODAY",
            sans_bold(14), (255, 255, 255))
    return img


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "a"
    img = render()
    out = Path(f"cand-{tag}.png")
    img.save(out, format="PNG", optimize=True)
    data = out.read_bytes()
    print(out.name)
    print(len(data))
    print(hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
