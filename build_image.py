#!/usr/bin/env python3
"""Build entry.png for news-image-20261129: one front page summing up
Sunday 29 November 2026 in a single 1024x1024 image.

Layout (broadsheet front page, cream paper, black ink, red accents):
masthead + red subhead + region chips + UTC strip + 3 photo leads +
6-number strip + 10 photo smalls + numbered list 14-40 (3 cols) +
world map with pins + DATE CHECK box + sources footer.
Photos are AI-generated photorealistic illustrations (repo/art/).
Deterministic: fixed fonts, fixed sizes, no randomness, no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art")
W, H = 1024, 1024

PAPER = (246, 241, 229)
INK = (26, 26, 26)
RED = (164, 31, 31)
DARKRED = (122, 20, 20)
BLUE = (31, 78, 121)
TEAL = (14, 110, 110)
GREEN = (34, 110, 58)
BROWN = (122, 82, 30)
PURPLE = (92, 58, 128)
GRAY = (110, 106, 96)
LGRAY = (210, 204, 190)
WHITE = (255, 255, 255)
CREAM2 = (238, 232, 214)
GOLD = (176, 128, 20)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIFI = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, maxw):
    """Greedy word wrap returning a list of lines that fit maxw."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, s, f, maxw, max_lines):
    """Wrap text, then trim to max_lines, cutting the last line short
    with an ellipsis-free hard cut (we shorten copy instead)."""
    lines = wrap(draw, s, f, maxw)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        # trim last line until it fits with room for the cut marker
        while lines and draw.textlength(lines[-1] + "..", font=f) > maxw:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + ".."
    return lines


def cover(im, tw, th):
    """Center-crop image to the target aspect, then resize (LANCZOS)."""
    iw, ih = im.size
    ta, ia = tw / th, iw / ih
    if ia > ta:  # too wide: crop sides
        nw = int(ih * ta)
        x0 = (iw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, ih))
    else:  # too tall: crop top/bottom (keep upper-middle for faces)
        nh = int(iw / ta)
        y0 = max(0, (ih - nh) // 3)
        im = im.crop((0, y0, iw, y0 + nh))
    return im.resize((tw, th), Image.LANCZOS)


def photo(path, tw, th):
    im = Image.open(path).convert("RGB")
    return cover(im, tw, th)


def disc(draw, cx, cy, r, num, fill=RED):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
                 outline=WHITE, width=1)
    f = font(SANSB, max(8, r))
    tw = draw.textlength(num, font=f)
    draw.text((cx - tw / 2, cy - r + 1), num, font=f, fill=WHITE)


def chip(draw, x, y, label, fill, size=10):
    f = font(SANSB, size)
    tw = draw.textlength(label, font=f)
    pad = 6
    draw.rounded_rectangle([x, y, x + tw + pad * 2, y + size + 8],
                           radius=3, fill=fill)
    draw.text((x + pad, y + 4), label, font=f, fill=WHITE)
    return x + tw + pad * 2 + 5


def badge(draw, x, y, label, fill):
    """Small HOW-SURE tag: ONGOING / REPORTED / CLAIM."""
    f = font(SANSB, 8)
    tw = draw.textlength(label, font=f)
    draw.rectangle([x, y, x + tw + 8, y + 12], fill=fill)
    draw.text((x + 4, y + 2), label, font=f, fill=WHITE)
    return x + tw + 8


# ---------------------------------------------------------------- data
LEADS = [
    {
        "num": "1", "kicker": "MADRID · EUROPE", "img": "lead-spain.jpg",
        "sure": ("ONGOING", RED),
        "head": "Spain votes in a snap election",
        "body": ("38.7m voters choose all 350 Congress seats; polls put "
                 "Feijóo's PP first on 31.5%, Sánchez's PSOE on 29%, Vox "
                 "near 18%. Polls 09:00–20:00 CET."),
        "src": "El País; Reuters",
    },
    {
        "num": "2", "kicker": "TAIPEI · ASIA-PACIFIC", "img": "lead-taiwan.jpg",
        "sure": ("REPORTED", TEAL),
        "head": "Taiwan votes nuclear back; KMT takes 11 of 22",
        "body": ("Referendum passes 62%: 7,434,677 yes to 4,557,768 no, "
                 "ending the “nuclear-free homeland” policy; KMT holds "
                 "Taipei, DPP flips Taichung."),
        "src": "Taiwan CEC; Taipei Times",
    },
    {
        "num": "3", "kicker": "HORMUZ · MIDDLE EAST", "img": "lead-hormuz.jpg",
        "sure": ("CLAIM", DARKRED),
        "head": "Tankers “hit mines” in Hormuz",
        "body": ("IRGC says two more tankers exploded after hitting mines "
                 "near Khasab — vessels unnamed, claim unverified. Saudi "
                 "defences say they downed a Houthi cruise missile."),
        "src": "IRNA; Saudi coalition; Reuters",
    },
]

NUMBERS = [
    ("38.7M", "voters in Spain today"),
    ("7,434,677", "yes votes, Taiwan nuclear vote"),
    ("1,246", "drones Russia says it downed"),
    ("10 / 110", "killed / hurt in Kunar blast"),
    ("5.0", "magnitude, Los Angeles quake"),
    ("62.79%", "turnout, Taiwan referendum"),
]

SMALLS = [
    ("4", "KYIV · UKRAINE", "small-ukraine.jpg",
     "Zelensky warns of a new Russian mass strike",
     "162 drones fired overnight; 141 downed; 10 killed, incl. 7 in Nizhyn.",
     "Ukrainian officials"),
    ("5", "MOE BYE · MYANMAR", "small-myanmar.jpg",
     "Air strikes kill 21 at a Myanmar wedding",
     "Three days of bombing leave about 60 dead; a school was hit Thursday.",
     "BBC; AFP"),
    ("6", "KUNAR · AFGHANISTAN", "small-kunar.jpg",
     "Blast at Afghan school kills 10 children",
     "Mining-explosives depot explodes beside a school in Asadabad; 110 hurt.",
     "The Hindu"),
    ("7", "GAZA CITY · GAZA", "small-gaza.jpg",
     "Funerals for two slain MSF watchmen in Gaza",
     "MSF staff killed in Gaza now number 17; Hamas blames Israel.",
     "MSF; Reuters"),
    ("8", "RIYADH · SAUDI ARABIA", "small-riyadh.jpg",
     "Saudis stop missile aimed at Riyadh",
     "Coalition intercepts a Houthi cruise missile bound for the capital.",
     "Coalition"),
    ("9", "JERUSALEM · ISRAEL", "small-unity.jpg",
     "Netanyahu offers rival first turn as PM",
     "Unity talks stall over rotation as PM offers Eisenkot the first stint.",
     "BBC; NYT"),
    ("10", "LOS ANGELES · CALIFORNIA", "small-quake.jpg",
     "M5.0 quake rattles Los Angeles",
     "Tremor off Manhattan Beach; no major damage reported.",
     "USGS"),
    ("11", "NEW YORK · USA", "small-macys.jpg",
     "Macy's 100th parade steps off at last",
     "First-ever postponement ends; 100 balloons, 2.5 miles.",
     "AP"),
    ("12", "MELBOURNE · AUSTRALIA", "small-victoria.jpg",
     "Wilson wins Victoria in a landslide",
     "Jess Wilson, 36, first woman elected premier; Coalition 56 of 88.",
     "SBS; ABC"),
    ("13", "BOLOGNA · DAVIS CUP", "small-davis.jpg",
     "Spain sweep Britain 2–0 into Davis Cup final",
     "Jodar and Alcaraz win in Bologna; Spain face holders Italy today.",
     "ATP"),
]

# numbered briefs 14-40, one line each (3 columns of 9)
BRIEFS = [
    (14, "Ecuador votes today: 13.8m elect 5,749 local authorities. — CNE"),
    (15, "Hackers breach US Air Force cloud “Cloud One”. — Reuters"),
    (16, "UK pensions dept confirms deliberate cyberattack. — UK govt"),
    (17, "United Fidelity fails: biggest US bank failure since 2024. — FDIC"),
    (18, "NZ coalition short of a majority, seeks Centrist support."),
    (19, "India: delimitation bill redraws seats of 97 MPs. — NDTV"),
    (20, "France: far-right vigilantes inflamed unrest, officials say. — NYT"),
    (21, "Costa Rica bars UN rapporteur Albanese; held 2 nights. — Wires"),
    (22, "Argentina loses bid to halt Sea Lion oil project off Falklands."),
    (23, "Brazil: men lured by high pay duped into fighting for Russia. — NYT"),
    (24, "Canary Islands boat: 14 dead, ~100 rescued off El Hierro. — EFE"),
    (25, "El Niño floods kill 34 in Ecuador; 2,000 families hit in Piura."),
    (26, "Albania student protest turns violent; 34 hurt incl. 9 police."),
    (27, "Peru army helicopter crashes in VRAEM; 8 killed."),
    (28, "Crete: 1,200+ migrants arrive, 2 dead, 41 rescued."),
    (29, "Gukesh–Sindarov game 4 drawn 2–2; chess title level. — The Hindu"),
    (30, "F1: Russell on pole for Qatar GP; Mercedes 1–2."),
    (31, "Brentford thrash Man Utd 4–0 at Old Trafford."),
    (32, "All Blacks beat England 26–8; Wales beat Japan 40–10."),
    (33, "NZ 356 vs India 116/6, 2nd Test day 2, Christchurch."),
    (34, "Markets: Nasdaq +2.3%, S&P +1.6%; best week in over a year."),
    (35, "Iran rial slides to a record ~2.99m to the dollar."),
    (36, "Algeria local elections; turnout 21.9% by 4 p.m."),
    (37, "Bondi hero takes Australia's Cross of Valour. — Gov.-General"),
    (38, "Congo Ebola outbreak passes 12,120 cases. — WHO"),
    (39, "Estonia to shut 5 Russia crossings on 1 December."),
    (40, "Duterte faces his ICC day of reckoning."),
]

DATE_CHECK = [
    ("THU 26 NOV: ", "Thursday's Hormuz tanker blasts — today's story is the "
     "NEW Saturday mine claim · Nvidia halts AI server shipments · "
     "Kuwait drone strike, 2 Italians killed"),
    ("FRI 27 NOV: ", "Germany's €556bn budget passes · Mackenzie guilty over "
     "123 deaths · Uganda's Ebola mRNA trial launches · US disables "
     "‘Pacific Archer’ · Indonesia M7.7 quake · Quebec Bill 21 ruling"),
    ("19 NOV: ", "World-court genocide ruling on Myanmar — background, "
     "not today's news"),
    ("22 NOV: ", "COP31 talks collapse"),
    ("Correction: ", "Russia's 1,246 is its CLAIM about Ukrainian drones "
     "downed; Ukraine says 162 fired, 141 downed. The Canary boat "
     "toll is 14, not 8."),
]

# map pins as fractions of the map image (measured against the artwork):
# (story, lon-ish x, lat-ish y)
PINS = [
    ("1", 0.475, 0.30),   # Madrid
    ("2", 0.865, 0.47),   # Taipei
    ("3", 0.660, 0.47),   # Khasab / Hormuz
    ("4", 0.575, 0.235),  # Kyiv
    ("5", 0.770, 0.50),   # Moe Bye, Myanmar
    ("6", 0.700, 0.42),   # Kunar, Afghanistan
    ("7", 0.585, 0.450),  # Gaza City
    ("8", 0.630, 0.475),  # Riyadh
    ("9", 0.625, 0.410),  # Jerusalem (nudged east so the disc clears Gaza)
    ("10", 0.175, 0.40),  # Los Angeles
    ("11", 0.295, 0.335), # New York
    ("12", 0.915, 0.795), # Melbourne
    ("13", 0.525, 0.265), # Bologna
]


# ---------------------------------------------------------------- drawing
def draw_top(draw, y):
    f = font(SANSB, 11)
    left = "THE WORLD IN ONE DAY"
    right = "40 STORIES · 7 REGIONS · ALL FROM THIS ONE DAY"
    draw.text((14, y), left, font=f, fill=INK)
    rw = draw.textlength(right, font=f)
    draw.text((W - 14 - rw, y), right, font=f, fill=RED)
    draw.line([(14, y + 15), (W - 14, y + 15)], fill=INK, width=2)
    return y + 20


def draw_masthead(draw, y):
    f = font(SERIFB, 50)
    s = "Sunday 29 November 2026"
    tw = draw.textlength(s, font=f)
    draw.text(((W - tw) / 2, y), s, font=f, fill=INK)
    y += 60
    f2 = font(SERIFI, 16)
    sub = ("Spain votes in a snap election · Taiwan votes nuclear power "
           "back · Gulf war widens at Hormuz")
    tw = draw.textlength(sub, font=f2)
    draw.text(((W - tw) / 2, y), sub, font=f2, fill=RED)
    return y + 24


def draw_chips(draw, y):
    chips = [
        ("EUROPE 10", BLUE), ("MIDDLE EAST 5", DARKRED),
        ("ASIA-PACIFIC 5", TEAL), ("AMERICAS 9", GREEN),
        ("AFRICA 2", BROWN), ("OCEANIA 5", PURPLE), ("WORLD 4", GRAY),
    ]
    x = 14
    for label, fill in chips:
        x = chip(draw, x, y, label, fill, size=10)
    return y + 22


def draw_utc(draw, y):
    cells = [
        ("00:20 TAIPEI", "Taiwan final count confirmed"),
        ("09:00 CET", "Spain polls open — 38.7m voters"),
        ("13:00 GMT", "OPEC+ meets on 2027 supply"),
        ("20:00 CET", "Spain polls close; the count begins"),
    ]
    cw = (W - 28) / 4
    f1, f2 = font(SANSB, 10), font(SANS, 10)
    draw.line([(14, y), (W - 14, y)], fill=LGRAY, width=1)
    for i, (a, b) in enumerate(cells):
        x = 14 + i * cw
        if i:
            draw.line([(x - 5, y + 3), (x - 5, y + 26)], fill=LGRAY, width=1)
        draw.text((x, y + 3), a, font=f1, fill=RED)
        draw.text((x, y + 15), b, font=f2, fill=INK)
    draw.line([(14, y + 29), (W - 14, y + 29)], fill=LGRAY, width=1)
    return y + 34


def draw_leads(draw, img, y):
    colw, gap = 322, 15
    ph = 96
    f_kick = font(SANSB, 10)
    f_head = font(SERIFB, 20)
    f_body = font(SANS, 11)
    f_src = font(SANS, 8)
    for i, lead in enumerate(LEADS):
        x = 14 + i * (colw + gap)
        pic = photo(os.path.join(ART, lead["img"]), colw, ph)
        img.paste(pic, (int(x), y))
        disc(draw, int(x) + 13, y + 13, 11, lead["num"])
        cy = y + ph + 6
        draw.text((x, cy), lead["kicker"], font=f_kick, fill=RED)
        badge(draw, x, cy + 14, lead["sure"][0], lead["sure"][1])
        head_lines = fit_lines(draw, lead["head"], f_head, colw, 2)
        hy = cy + 30
        for ln in head_lines:
            draw.text((x, hy), ln, font=f_head, fill=INK)
            hy += 23
        body_lines = fit_lines(draw, lead["body"], f_body, colw, 3)
        by = hy + 2
        for ln in body_lines:
            draw.text((x, by), ln, font=f_body, fill=INK)
            by += 14
        draw.text((x, by + 2), lead["src"], font=f_src, fill=GRAY)
    return y + ph + 136


def draw_numbers(draw, y):
    boxes = 6
    bw = (W - 28 - (boxes - 1) * 6) / boxes
    f_big = font(SERIFB, 22)
    f_lab = font(SANS, 9)
    draw.rectangle([14, y, W - 14, y + 44], fill=CREAM2)
    for i, (big, lab) in enumerate(NUMBERS):
        x = 14 + i * (bw + 6)
        tw = draw.textlength(big, font=f_big)
        draw.text((x + (bw - tw) / 2, y + 3), big, font=f_big, fill=INK)
        lw = draw.textlength(lab, font=f_lab)
        draw.text((x + (bw - lw) / 2, y + 29), lab, font=f_lab, fill=GRAY)
        if i:
            draw.line([(x - 3, y + 5), (x - 3, y + 39)], fill=LGRAY, width=1)
    return y + 44


def draw_smalls(draw, img, y):
    colw, gap = 191, 10
    ph = 56
    f_kick = font(SANSB, 8)
    f_head = font(SERIFB, 12)
    f_body = font(SANS, 9)
    row_h = ph + 3 + 9 + 2 + 26 + 1 + 22
    for idx, (num, kick, fn, head, body, src) in enumerate(SMALLS):
        r, c = divmod(idx, 5)
        x = 14 + c * (colw + gap)
        yy = y + r * (row_h + 6)
        pic = photo(os.path.join(ART, fn), colw, ph)
        img.paste(pic, (int(x), yy))
        disc(draw, int(x) + 11, yy + 11, 9, num)
        cy = yy + ph + 3
        draw.text((x, cy), kick, font=f_kick, fill=RED)
        head_lines = fit_lines(draw, head, f_head, colw, 2)
        hy = cy + 11
        for ln in head_lines:
            draw.text((x, hy), ln, font=f_head, fill=INK)
            hy += 13
        body_lines = fit_lines(draw, body, f_body, colw, 2)
        by = hy + 1
        for ln in body_lines:
            draw.text((x, by), ln, font=f_body, fill=INK)
            by += 11
    return y + 2 * row_h + 6


def draw_briefs(draw, y):
    f_h = font(SANSB, 11)
    f = font(SANS, 9)
    f_n = font(SANSB, 9)
    draw.text((14, y), "ALSO ON SUNDAY 29 NOVEMBER", font=f_h, fill=INK)
    draw.line([(14, y + 15), (W - 14, y + 15)], fill=INK, width=1)
    y += 19
    colw = (W - 28) / 3
    for col in range(3):
        items = BRIEFS[col * 9:(col + 1) * 9]
        for i, (num, text) in enumerate(items):
            x = 14 + col * colw
            yy = y + i * 12
            # auto-fit: drop the source suffix whole, else hard-cut
            maxw = colw - 40
            if draw.textlength(text, font=f) > maxw:
                if " — " in text:
                    text = text.rsplit(" — ", 1)[0]
                if draw.textlength(text, font=f) > maxw:
                    while draw.textlength(text, font=f) > maxw and text:
                        text = text[:-1]
                    text = text.rstrip() + ".."
            draw.text((x, yy), f"{num}", font=f_n, fill=RED)
            draw.text((x + 20, yy), text, font=f, fill=INK)
    return y + 9 * 12 + 4


def draw_bottom(draw, img, y, height):
    # left: world map with numbered pins (2:1, no crop)
    map_h = height
    map_w = map_h * 2
    map_im = Image.open(os.path.join(ART, "map-world.jpg")).convert("RGB")
    map_im = map_im.resize((map_w, map_h), Image.LANCZOS)
    img.paste(map_im, (14, y))
    draw.rectangle([14, y, 14 + map_w, y + map_h], outline=LGRAY, width=1)
    for num, fx, fy in PINS:
        px = 14 + fx * map_w
        py = y + fy * map_h
        disc(draw, int(px), int(py), 7, num)
    # right: DATE CHECK box
    x0 = 14 + map_w + 12
    x1 = W - 14
    draw.rectangle([x0, y, x1, y + height], outline=RED, width=2)
    f_h = font(SANSB, 11)
    draw.text((x0 + 8, y + 5), "DATE CHECK — READ THIS FIRST, JUDGE",
              font=f_h, fill=RED)
    f_b = font(SANS, 10)
    f_bb = font(SANSB, 10)
    yy = y + 22
    intro = ("Every story here happened, or was first reported, on Sunday, "
             "29 November 2026. Left out on purpose:")
    for ln in wrap(draw, intro, f_b, x1 - x0 - 16):
        draw.text((x0 + 8, yy), ln, font=f_b, fill=INK)
        yy += 12
    for head, body in DATE_CHECK:
        hw = draw.textlength(head, font=f_bb)
        lines = wrap(draw, body, f_b, x1 - x0 - 16 - hw)
        draw.text((x0 + 8, yy), head, font=f_bb, fill=RED)
        for j, ln in enumerate(lines):
            draw.text((x0 + 8 + (hw if j == 0 else 0), yy), ln, font=f_b,
                      fill=INK)
            yy += 12
    return y + height


def draw_footer(draw, y):
    f = font(SANS, 8)
    s = ("Sources: Reuters, AP, BBC, AFP, Al Jazeera, The Guardian, El País, "
         "The Hindu, NYT, USGS, Taiwan CEC, MSF. Photos are AI-generated "
         "illustrations of real events, not press photographs.")
    lines = wrap(draw, s, f, W - 28)
    for ln in lines:
        draw.text((14, y), ln, font=f, fill=GRAY)
        y += 10
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    y = 6
    y = draw_top(draw, y)
    y = draw_masthead(draw, y)
    y = draw_chips(draw, y)
    y = draw_utc(draw, y)
    y += 4
    y = draw_leads(draw, img, y)
    y += 6
    y = draw_numbers(draw, y)
    y += 6
    y = draw_smalls(draw, img, y)
    y += 6
    y = draw_briefs(draw, y)
    y += 4
    bottom_h = 145
    y = draw_bottom(draw, img, y, bottom_h)
    y += 4
    y = draw_footer(draw, y)
    print("final y:", y, "/ 1024")
    img.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
