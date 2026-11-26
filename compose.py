#!/usr/bin/env python3
"""Compose the 26 November 2026 front page for news-image-20261126.

The page is drawn from scratch with Pillow: three generated lead
illustrations sit in the top row, ten smaller scenes are drawn with
shapes, and every word on the page is typeset here so the text stays
crisp. Running this file rewrites entry.png next to it.
"""

from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT = HERE / "entry.png"

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 22
INNER_W = PAGE_W - 2 * MARGIN

PAPER = (244, 239, 226)
INK = (26, 24, 21)
SOFT_INK = (74, 68, 58)
RULE = (120, 110, 92)
ACCENT = (176, 42, 30)
PANEL_BG = (250, 247, 239)
MAP_BG = (232, 236, 228)
LAND = (176, 186, 164)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
SERIF = str(FONT_DIR / "DejaVuSerif.ttf")
SANS_BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")
SANS = str(FONT_DIR / "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


REGION_COLORS = {
    "N. America": (38, 84, 124),
    "S. America": (64, 128, 84),
    "Europe": (92, 72, 140),
    "Middle East": (178, 96, 32),
    "Africa": (150, 48, 44),
    "S. Asia": (196, 120, 24),
    "E. Asia": (36, 110, 110),
    "SE Asia": (70, 140, 60),
    "Oceania": (44, 120, 160),
    "World": (96, 96, 96),
}

# Each story: place, region, field, headline, summary, source, tag,
# scene kind for the small panels, and a map position for stories 1-13.
STORIES = [
    dict(place="Washington", region="N. America", field="TRADE",
         head="Asia pushes back as new US tariffs land",
         body="Washington's duties on 14 partners drew warnings from Beijing and pressure to seal deals.",
         source="Reuters", tag="CONFIRMED", scene="port", pin=(0.16, 0.34)),
    dict(place="Cairo", region="Africa", field="DISASTER",
         head="Cairo mourns 31 killed in tanker fire",
         body="Lawmakers demanded answers Thursday after the overnight Ring Road blaze killed 31 and injured 21.",
         source="Reuters", tag="OFFICIAL", scene="fire", pin=(0.535, 0.415)),
    dict(place="Gaza", region="Middle East", field="WAR",
         head="Gaza strikes kill nine as threat grows",
         body="Overnight strikes killed nine, medics said; Israel threatened mass displacement.",
         source="AP", tag="REPORTED", scene="coast", pin=(0.56, 0.345)),
    dict(place="Kyiv", region="Europe", field="WAR",
         head="Russian missiles strike Kyiv overnight",
         body="Ballistic missiles wounded seven, the mayor said.",
         source="AP", tag="REPORTED", scene="skyline", pin=(0.585, 0.23)),
    dict(place="Brussels", region="Europe", field="POLITICS",
         head="EU leaders clash over budget, Ukraine loan",
         body="Two-day summit split over budget and Ukraine aid.",
         source="AP", tag="CONFIRMED", scene="columns", pin=(0.475, 0.225)),
    dict(place="Pyongyang", region="E. Asia", field="SECURITY",
         head="Kim urges wider tactical nuclear use",
         body="Kim called for tactical nukes across more missions.",
         source="KCNA", tag="OFFICIAL", scene="rocket", pin=(0.795, 0.30)),
    dict(place="Mumbai", region="S. Asia", field="POLITICS",
         head="India marks Constitution Day, 26/11 tribute",
         body="18 years since the Mumbai attacks; Constitution Day claims traded.",
         source="PTI", tag="CONFIRMED", scene="candles", pin=(0.69, 0.46)),
    dict(place="New York", region="N. America", field="CULTURE",
         head="Storm grounds Macy's 100th parade",
         body="60 mph gusts moved the centennial parade to Saturday.",
         source="Reuters", tag="CONFIRMED", scene="balloon", pin=(0.20, 0.32)),
    dict(place="Geneva", region="Europe", field="SPORT",
         head="Gukesh and Sindarov draw Game 3",
         body="Match level at 1.5-1.5 after a long third game.",
         source="FIDE", tag="CONFIRMED", scene="chess", pin=(0.50, 0.30)),
    dict(place="Jeddah", region="Middle East", field="WAR",
         head="Houthis claim attacks on Saudi ports",
         body="Claims on Jeddah and Jazan; coalition noted a Jazan hit.",
         source="Coalition", tag="CLAIM", scene="port", pin=(0.585, 0.45)),
    dict(place="Kuwait", region="Middle East", field="WAR",
         head="Two Italians killed in Kuwait, Italy says",
         body="Rome said technicians died in an Iranian drone attack.",
         source="Reuters", tag="REPORTED", scene="drone", pin=(0.615, 0.365)),
    dict(place="Kyoto", region="E. Asia", field="ECONOMY",
         head="Asia agrees cross-border payments push",
         body="China, Japan, Korea and ASEAN set up a payments group.",
         source="Reuters", tag="CONFIRMED", scene="phones", pin=(0.825, 0.35)),
    dict(place="Myanmar", region="SE Asia", field="LAW",
         head="Myanmar rejects parts of ICJ ruling",
         body="Leader will not comply with orders deemed inappropriate.",
         source="Al Jazeera", tag="REPORTED", scene="scales", pin=(0.725, 0.44)),
    dict(place="Kyiv", region="Europe", field="WAR",
         head="Ukraine says North Korea halted KN-23 shipments",
         source="Kyiv intelligence", tag="CLAIM"),
    dict(place="Zaporizhia", region="Europe", field="WAR",
         head="Drone attack kills five in Zaporizhia",
         source="Officials", tag="REPORTED"),
    dict(place="Ibiza", region="Europe", field="DISASTER",
         head="Diesel tanker sinks off Ibiza, one dead",
         source="Rescue officials", tag="REPORTED"),
    dict(place="Brussels", region="Europe", field="POLITICS",
         head="Farmers protest EU subsidy cuts in Brussels",
         source="Euronews", tag="CONFIRMED"),
    dict(place="Madrid", region="Europe", field="POLITICS",
         head="Spain campaigns toward Sunday snap vote",
         source="AP", tag="CONFIRMED"),
    dict(place="Amsterdam", region="Europe", field="TECH",
         head="Dutch groups ask court to halt Meta glasses",
         source="Reuters", tag="CONFIRMED"),
    dict(place="Hanoi", region="SE Asia", field="TRADE",
         head="Pacific bloc and ASEAN meet in Hanoi",
         source="Reuters", tag="CONFIRMED"),
    dict(place="Singapore", region="SE Asia", field="TECH",
         head="FT reports Nvidia halted AI server shipments",
         source="FT", tag="REPORTED"),
    dict(place="Hanoi", region="SE Asia", field="TRADE",
         head="Vietnam seeks US trade deal as tariffs loom",
         source="Reuters", tag="CONFIRMED"),
    dict(place="Ituri", region="Africa", field="HEALTH",
         head="Fighting disrupts Congo Ebola response",
         source="AP", tag="REPORTED"),
    dict(place="Lusaka", region="Africa", field="HEALTH",
         head="Zambia gets first generic HIV-prevention shots",
         source="Global Fund", tag="REPORTED"),
    dict(place="London", region="Europe", field="SECURITY",
         head="UK sanctions Houthis over Red Sea attacks",
         source="UK government", tag="OFFICIAL"),
    dict(place="Washington", region="World", field="SPACE",
         head="US approves a million orbital data satellites",
         source="BBC", tag="REPORTED"),
    dict(place="Iowa", region="N. America", field="SAFETY",
         head="US Army detonates explosives stockpile in Iowa",
         source="AP", tag="CONFIRMED"),
    dict(place="Toronto", region="N. America", field="EDUCATION",
         head="Canada student curbs test talent push",
         source="Reuters", tag="CONFIRMED"),
    dict(place="Kashiwa", region="E. Asia", field="TECH",
         head="Japan data-centre boom meets local revolt",
         source="Reuters", tag="CONFIRMED"),
    dict(place="Beijing", region="E. Asia", field="SECURITY",
         head="China tells Japan to stop stirring sea disputes",
         source="Reuters", tag="OFFICIAL"),
    dict(place="Islamabad", region="S. Asia", field="SECURITY",
         head="Pakistan, Saudi, Turkey plan defence talks",
         source="Reuters", tag="REPORTED"),
    dict(place="Bogota", region="S. America", field="CLIMATE",
         head="Amazon summit opens in Bogota amid violence",
         source="Summit officials", tag="REPORTED"),
    dict(place="Detroit", region="N. America", field="SPORT",
         head="NFL stages Thanksgiving tripleheader",
         source="NFL", tag="CONFIRMED"),
    dict(place="Honiara", region="Oceania", field="SECURITY",
         head="Solomons opposition attacks Australia pact",
         source="AAP", tag="REPORTED"),
]

TIMELINE = [
    ("10:02 UTC", "Zaporizhia strike"),
    ("12:28 UTC", "Gaza threat reported"),
    ("14:00 UTC", "Chess Game 3, Geneva"),
    ("18:00 UTC", "NFL opener kicks off"),
]

DATE_CHECK = [
    "Nvidia reinstates Jensen Huang (23 Nov)",
    "COP31 ends without a deal (22 Nov)",
    "Shenzhou-24 mission launch (25 Nov)",
    "Bangladesh garment wage rise (25 Nov)",
]

LEAD_ART = ["lead-tariffs.webp", "lead-cairo.webp", "lead-gaza.webp"]


def wrap(draw, text, fnt, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, xy, text, fnt, fill, max_width, line_gap=3, max_lines=None):
    x, y = xy
    lines = wrap(draw, text, fnt, max_width)
    if max_lines is not None:
        lines = lines[:max_lines]
    step = fnt.size + line_gap
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def fit_image(path, w, h):
    img = Image.open(path).convert("RGB")
    scale = max(w / img.width, h / img.height)
    resized = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1),
                         Image.LANCZOS)
    left = (resized.width - w) // 2
    top = (resized.height - h) // 2
    return resized.crop((left, top, left + w, top + h))


def number_badge(draw, x, y, number, color):
    r = 11
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=color)
    fnt = font(SANS_BOLD, 12)
    label = str(number)
    tw = draw.textlength(label, font=fnt)
    draw.text((x + r - tw / 2, y + 4), label, font=fnt, fill=(255, 255, 255))


def tag_chip(draw, x, y, tag):
    fnt = font(SANS_BOLD, 8)
    w = int(draw.textlength(tag, font=fnt)) + 8
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=3, outline=SOFT_INK, width=1)
    draw.text((x + 4, y + 2), tag, font=fnt, fill=SOFT_INK)
    return w


def scene_skyline(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(52, 58, 74))
    for i, hgt in enumerate([26, 38, 20, 44, 30, 24, 36, 22]):
        bx = x0 + 8 + i * ((x1 - x0 - 16) // 8)
        draw.rectangle([bx, y1 - hgt, bx + 14, y1], fill=(30, 33, 44))
        for wy in range(y1 - hgt + 4, y1 - 4, 7):
            draw.rectangle([bx + 3, wy, bx + 6, wy + 3], fill=(232, 196, 110))
    draw.line([x0 + 20, y0 + 8, x0 + 52, y0 + 24], fill=(240, 170, 80), width=2)
    draw.ellipse([x0 + 50, y0 + 22, x0 + 60, y0 + 32], fill=(240, 140, 60))


def scene_columns(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(214, 208, 190))
    draw.polygon([(x0 + 18, y0 + 16), ((x0 + x1) // 2, y0 + 4), (x1 - 18, y0 + 16)],
                 fill=(96, 86, 66))
    for i in range(6):
        cx = x0 + 24 + i * ((x1 - x0 - 48) // 5)
        draw.rectangle([cx - 4, y0 + 18, cx + 4, y1 - 8], fill=(120, 110, 88))
    draw.rectangle([x0 + 14, y1 - 8, x1 - 14, y1 - 4], fill=(96, 86, 66))


def scene_rocket(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(36, 44, 66))
    cx = (x0 + x1) // 2
    draw.polygon([(cx, y0 + 4), (cx - 8, y0 + 22), (cx + 8, y0 + 22)], fill=(220, 220, 214))
    draw.rectangle([cx - 8, y0 + 22, cx + 8, y1 - 12], fill=(200, 200, 194))
    draw.polygon([(cx - 8, y1 - 16), (cx - 16, y1 - 6), (cx - 8, y1 - 6)], fill=(176, 42, 30))
    draw.polygon([(cx + 8, y1 - 16), (cx + 16, y1 - 6), (cx + 8, y1 - 6)], fill=(176, 42, 30))
    draw.polygon([(cx - 4, y1 - 10), (cx, y1 - 2), (cx + 4, y1 - 10)], fill=(240, 170, 60))
    for sx, sy in [(x0 + 16, y0 + 10), (x1 - 22, y0 + 14), (x0 + 30, y0 + 24)]:
        draw.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))


def scene_candles(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(64, 44, 40))
    for i in range(7):
        cx = x0 + 18 + i * ((x1 - x0 - 36) // 6)
        draw.rectangle([cx - 3, y1 - 16, cx + 3, y1 - 4], fill=(238, 230, 210))
        draw.ellipse([cx - 3, y1 - 24, cx + 3, y1 - 15], fill=(244, 176, 64))


def scene_balloon(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(96, 116, 140))
    cx = (x0 + x1) // 2
    draw.ellipse([cx - 26, y0 + 6, cx + 26, y0 + 34], fill=(222, 200, 120))
    draw.ellipse([cx - 7, y0 + 18, cx - 2, y0 + 23], fill=(40, 40, 40))
    draw.ellipse([cx + 3, y0 + 18, cx + 8, y0 + 23], fill=(40, 40, 40))
    for i in range(5):
        lx = x0 + 10 + i * 34
        draw.line([lx, y1 - 8, lx + 14, y1 - 14], fill=(200, 216, 232), width=2)


def scene_chess(draw, box):
    x0, y0, x1, y1 = box
    cols = 10
    rows = 3
    cell_w = (x1 - x0) / cols
    cell_h = (y1 - y0) / rows
    for r in range(rows):
        for c in range(cols):
            shade = (238, 232, 214) if (r + c) % 2 == 0 else (70, 96, 70)
            draw.rectangle([x0 + c * cell_w, y0 + r * cell_h,
                            x0 + (c + 1) * cell_w, y0 + (r + 1) * cell_h], fill=shade)
    draw.rectangle(box, outline=(60, 60, 60), width=1)


def scene_port(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(206, 216, 220))
    draw.rectangle([x0, y1 - 12, x1, y1], fill=(84, 110, 128))
    for i, col in enumerate([(176, 42, 30), (38, 84, 124), (64, 128, 84), (196, 120, 24)]):
        bx = x0 + 12 + i * 30
        draw.rectangle([bx, y1 - 24, bx + 26, y1 - 12], fill=col)
    draw.line([x1 - 30, y1 - 12, x1 - 30, y0 + 8], fill=(60, 60, 60), width=3)
    draw.line([x1 - 30, y0 + 8, x1 - 58, y0 + 8], fill=(60, 60, 60), width=3)


def scene_drone(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(190, 200, 206))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    draw.ellipse([cx - 12, cy - 5, cx + 12, cy + 5], fill=(60, 64, 70))
    for dx, dy in [(-18, -10), (18, -10), (-18, 10), (18, 10)]:
        draw.line([cx, cy, cx + dx, cy + dy], fill=(60, 64, 70), width=2)
        draw.ellipse([cx + dx - 6, cy + dy - 2, cx + dx + 6, cy + dy + 2],
                     outline=(60, 64, 70), width=1)
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(150, 140, 110))


def scene_phones(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(226, 232, 224))
    for i in range(3):
        bx = x0 + 22 + i * 44
        draw.rounded_rectangle([bx, y0 + 8, bx + 20, y1 - 6], radius=3,
                               outline=(50, 70, 60), width=2)
        draw.ellipse([bx + 7, y0 + 14, bx + 13, y0 + 20], fill=(70, 140, 60))
    draw.line([x0 + 42, y0 + 18, x0 + 66, y0 + 18], fill=(50, 70, 60), width=1)
    draw.line([x0 + 86, y0 + 18, x0 + 110, y0 + 18], fill=(50, 70, 60), width=1)


def scene_scales(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(232, 226, 208))
    cx = (x0 + x1) // 2
    draw.line([cx, y0 + 6, cx, y1 - 6], fill=(90, 76, 50), width=3)
    draw.line([cx - 34, y0 + 12, cx + 34, y0 + 12], fill=(90, 76, 50), width=2)
    for px in (cx - 34, cx + 34):
        draw.line([px, y0 + 12, px - 9, y0 + 26], fill=(90, 76, 50), width=1)
        draw.line([px, y0 + 12, px + 9, y0 + 26], fill=(90, 76, 50), width=1)
        draw.arc([px - 11, y0 + 20, px + 11, y0 + 32], start=0, end=180,
                 fill=(90, 76, 50), width=2)
    draw.rectangle([cx - 14, y1 - 6, cx + 14, y1 - 3], fill=(90, 76, 50))


SCENES = {
    "skyline": scene_skyline,
    "columns": scene_columns,
    "rocket": scene_rocket,
    "candles": scene_candles,
    "balloon": scene_balloon,
    "chess": scene_chess,
    "port": scene_port,
    "drone": scene_drone,
    "phones": scene_phones,
    "scales": scene_scales,
}


def draw_map(draw, box, stories):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=MAP_BG, outline=RULE, width=1)
    w = x1 - x0
    h = y1 - y0

    def pt(fx, fy):
        return (x0 + fx * w, y0 + fy * h)

    land = [
        [(0.04, 0.30), (0.10, 0.18), (0.22, 0.14), (0.28, 0.22), (0.26, 0.34),
         (0.20, 0.44), (0.14, 0.40), (0.06, 0.40)],
        [(0.20, 0.50), (0.27, 0.48), (0.30, 0.58), (0.26, 0.74), (0.22, 0.80),
         (0.19, 0.62)],
        [(0.44, 0.24), (0.50, 0.18), (0.57, 0.20), (0.58, 0.28), (0.52, 0.32),
         (0.46, 0.30)],
        [(0.47, 0.36), (0.56, 0.34), (0.61, 0.44), (0.58, 0.62), (0.52, 0.72),
         (0.48, 0.56)],
        [(0.58, 0.16), (0.72, 0.10), (0.86, 0.14), (0.88, 0.28), (0.80, 0.38),
         (0.70, 0.40), (0.62, 0.32), (0.58, 0.24)],
        [(0.66, 0.42), (0.72, 0.40), (0.74, 0.50), (0.68, 0.54)],
        [(0.80, 0.62), (0.90, 0.60), (0.92, 0.70), (0.82, 0.74)],
    ]
    for shape in land:
        draw.polygon([pt(fx, fy) for fx, fy in shape], fill=LAND)
    for idx, story in enumerate(stories, start=1):
        if "pin" not in story:
            continue
        px, py = pt(*story["pin"])
        color = REGION_COLORS[story["region"]]
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=color,
                     outline=(255, 255, 255), width=1)
        fnt = font(SANS_BOLD, 9)
        label = str(idx)
        tw = draw.textlength(label, font=fnt)
        draw.text((px - tw / 2, py - 5), label, font=fnt, fill=(255, 255, 255))


def main():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)
    total = len(STORIES)
    region_counts = Counter(s["region"] for s in STORIES)
    source_count = len({s["source"] for s in STORIES})

    # Masthead
    y = 14
    draw.line([MARGIN, y, PAGE_W - MARGIN, y], fill=INK, width=3)
    y = centered(draw, PAGE_W / 2, y + 6, "THE WORLD IN ONE DAY",
                 font(SERIF_BOLD, 42), INK)
    y = centered(draw, PAGE_W / 2, y + 2, "THURSDAY 26 NOVEMBER 2026",
                 font(SANS_BOLD, 19), ACCENT)
    y = centered(draw, PAGE_W / 2, y + 4,
                 "Tariffs shake Asia, Cairo mourns 31, and Gaza faces a new displacement threat.",
                 font(SERIF, 13), SOFT_INK)
    stats = f"{total} STORIES  ·  {len(region_counts)} REGIONS  ·  {source_count} SOURCES"
    y = centered(draw, PAGE_W / 2, y + 5, stats, font(SANS_BOLD, 12), INK)
    y += 8
    draw.line([MARGIN, y, PAGE_W - MARGIN, y], fill=RULE, width=1)

    # Region chips
    y += 6
    chip_font = font(SANS_BOLD, 9)
    chip_x = MARGIN
    ordered_regions = sorted(region_counts.items(), key=lambda kv: -kv[1])
    for region, count in ordered_regions:
        label = f"{region.upper()} {count}"
        chip_w = int(draw.textlength(label, font=chip_font)) + 12
        if chip_x + chip_w > PAGE_W - MARGIN:
            break
        draw.rounded_rectangle([chip_x, y, chip_x + chip_w, y + 16], radius=4,
                               fill=REGION_COLORS[region])
        draw.text((chip_x + 6, y + 3), label, font=chip_font, fill=(255, 255, 255))
        chip_x += chip_w + 5
    y += 24

    # Lead row
    lead_top = y
    lead_h = 192
    lead_w = (INNER_W - 16) // 3
    for i in range(3):
        story = STORIES[i]
        x = MARGIN + i * (lead_w + 8)
        draw.rectangle([x, lead_top, x + lead_w, lead_top + lead_h],
                       fill=PANEL_BG, outline=RULE, width=1)
        art = fit_image(ASSETS / LEAD_ART[i], lead_w - 2, 94)
        page.paste(art, (x + 1, lead_top + 1))
        draw = ImageDraw.Draw(page)
        number_badge(draw, x + 6, lead_top + 6, i + 1, REGION_COLORS[story["region"]])
        ty = lead_top + 100
        kicker = f"{story['place'].upper()} · {story['field']}"
        draw.text((x + 8, ty), kicker, font=font(SANS_BOLD, 9),
                  fill=REGION_COLORS[story["region"]])
        ty = draw_wrapped(draw, (x + 8, ty + 13), story["head"], font(SERIF_BOLD, 16),
                          INK, lead_w - 16, line_gap=1, max_lines=2)
        ty = draw_wrapped(draw, (x + 8, ty + 2), story["body"], font(SANS, 11),
                          SOFT_INK, lead_w - 16, line_gap=2, max_lines=3)
        draw.text((x + 8, lead_top + lead_h - 16), story["source"],
                  font=font(SANS, 9), fill=SOFT_INK)
        tag_chip(draw, x + lead_w - 66, lead_top + lead_h - 17, story["tag"])
    y = lead_top + lead_h + 10

    # Small panels: two rows of five
    small_w = (INNER_W - 32) // 5
    small_h = 126
    for row in range(2):
        for col in range(5):
            idx = 3 + row * 5 + col
            story = STORIES[idx]
            x = MARGIN + col * (small_w + 8)
            top = y + row * (small_h + 8)
            draw.rectangle([x, top, x + small_w, top + small_h],
                           fill=PANEL_BG, outline=RULE, width=1)
            scene_box = (x + 1, top + 1, x + small_w - 1, top + 48)
            SCENES[story["scene"]](draw, scene_box)
            number_badge(draw, x + 5, top + 5, idx + 1, REGION_COLORS[story["region"]])
            ty = top + 52
            draw.text((x + 7, ty), story["place"].upper(), font=font(SANS_BOLD, 8),
                      fill=REGION_COLORS[story["region"]])
            ty = draw_wrapped(draw, (x + 7, ty + 11), story["head"], font(SANS_BOLD, 11),
                              INK, small_w - 14, line_gap=1, max_lines=3)
            draw_wrapped(draw, (x + 7, ty + 1), story["body"], font(SANS, 9),
                         SOFT_INK, small_w - 14, line_gap=1, max_lines=2)
            draw.text((x + 7, top + small_h - 14), story["source"],
                      font=font(SANS, 8), fill=SOFT_INK)
    y = y + 2 * small_h + 8 + 10

    # Timeline strip
    draw.line([MARGIN, y, PAGE_W - MARGIN, y], fill=RULE, width=1)
    y += 5
    draw.text((MARGIN, y), "THE DAY IN UTC", font=font(SANS_BOLD, 11), fill=ACCENT)
    tx = MARGIN + 118
    for when, what in TIMELINE:
        draw.text((tx, y), when, font=font(SANS_BOLD, 10), fill=INK)
        tx += int(draw.textlength(when, font=font(SANS_BOLD, 10))) + 5
        draw.text((tx, y), what, font=font(SANS, 10), fill=SOFT_INK)
        tx += int(draw.textlength(what, font=font(SANS, 10))) + 16
    y += 22
    draw.line([MARGIN, y, PAGE_W - MARGIN, y], fill=RULE, width=1)
    y += 8

    # Map and also-list
    bottom_top = y
    map_w = 330
    map_h = 192
    draw.text((MARGIN, bottom_top), "WHERE IT HAPPENED — PINS 1-13",
              font=font(SANS_BOLD, 10), fill=INK)
    draw_map(draw, (MARGIN, bottom_top + 16, MARGIN + map_w, bottom_top + 16 + map_h),
             STORIES[:13])

    also_x = MARGIN + map_w + 14
    also_w = PAGE_W - MARGIN - also_x
    draw.text((also_x, bottom_top), f"ALSO ON THURSDAY — STORIES 14-{total}",
              font=font(SANS_BOLD, 10), fill=INK)
    also = STORIES[13:]
    col_w = (also_w - 10) // 2
    per_col = (len(also) + 1) // 2
    for j, story in enumerate(also):
        col = 0 if j < per_col else 1
        row = j if col == 0 else j - per_col
        lx = also_x + col * (col_w + 10)
        ly = bottom_top + 18 + row * 19
        num = 14 + j
        color = REGION_COLORS[story["region"]]
        draw.ellipse([lx, ly + 1, lx + 13, ly + 14], fill=color)
        nf = font(SANS_BOLD, 8)
        tw = draw.textlength(str(num), font=nf)
        draw.text((lx + 6.5 - tw / 2, ly + 3), str(num), font=nf, fill=(255, 255, 255))
        line = f"{story['place']}: {story['head']}"
        draw_wrapped(draw, (lx + 17, ly), line, font(SANS, 10), INK, col_w - 17,
                     line_gap=0, max_lines=2)
    y = bottom_top + 16 + map_h + 10

    # Date-check box
    draw.rounded_rectangle([MARGIN, y, PAGE_W - MARGIN, y + 52], radius=5,
                           outline=ACCENT, width=1)
    draw.text((MARGIN + 10, y + 7), "DATE CHECK — NOT 26 NOVEMBER",
              font=font(SANS_BOLD, 10), fill=ACCENT)
    check_line = "  ·  ".join(DATE_CHECK)
    draw_wrapped(draw, (MARGIN + 10, y + 24), check_line, font(SANS, 10),
                 SOFT_INK, INNER_W - 20, line_gap=2, max_lines=2)
    y += 60

    # Footer
    draw.line([MARGIN, y, PAGE_W - MARGIN, y], fill=RULE, width=1)
    y = centered(draw, PAGE_W / 2, y + 5,
                 "Every story here happened or was first reported on Thursday 26 November 2026.",
                 font(SERIF, 11), INK)
    y = centered(draw, PAGE_W / 2, y + 3,
                 "Sources are named on each story. Scenes are illustrations, not photographs.",
                 font(SANS, 9), SOFT_INK)
    centered(draw, PAGE_W / 2, y + 3,
             "OFFICIAL = government or institution · CONFIRMED = wire or two sources · REPORTED = one named outlet · CLAIM = one side's account",
             font(SANS, 7), SOFT_INK)

    page.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} stories={total} regions={len(region_counts)} sources={source_count}")


if __name__ == "__main__":
    main()
