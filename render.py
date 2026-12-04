#!/usr/bin/env python3
"""Render the one-image newspaper for Thursday 3 December 2026.

Draws a dense 1024x1024 broadsheet: giant date masthead, region pills,
a UTC timeline, three illustrated leads, a numbers box, ten story cards,
a dotted world map, 24 further stories grouped by region, a HOW SURE
legend and a two-part DATE CHECK. Story illustrations are glossy 3D
renders stored in assets/. Output: entry.png (deterministic).
"""
from PIL import Image, ImageDraw, ImageFont, ImageOps
import glob
import os
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
M = 14  # page margin
CW = W - 2 * M

FD = "/usr/share/fonts/truetype/dejavu"
FL = "/usr/share/fonts/truetype/liberation"

def F(name, size):
    return ImageFont.truetype(name, int(round(size)))

SERIF_B = lambda s: F(f"{FD}/DejaVuSerif-Bold.ttf", s)
SANS = lambda s: F(f"{FD}/DejaVuSans.ttf", s)
SANS_B = lambda s: F(f"{FD}/DejaVuSans-Bold.ttf", s)
SANS_O = lambda s: F(f"{FL}/LiberationSans-Italic.ttf", s)
SERIF_I = lambda s: F(f"{FL}/LiberationSerif-Italic.ttf", s)
SERIF_BI = lambda s: F(f"{FL}/LiberationSerif-BoldItalic.ttf", s)

INK = (26, 24, 22)
PAPER = (250, 247, 240)
RED = (176, 32, 40)
GREY = (96, 92, 86)
RULE = (60, 56, 50)

REGIONS = {
    "E. EUROPE": (176, 58, 46),
    "EUROPE": (46, 95, 163),
    "MIDDLE EAST": (199, 123, 41),
    "AFRICA": (46, 139, 87),
    "EAST ASIA": (125, 60, 152),
    "SE ASIA": (20, 143, 119),
    "SOUTH ASIA": (202, 111, 30),
    "OCEANIA": (36, 113, 163),
    "N. AMERICA": (26, 82, 118),
    "LATIN AMERICA": (160, 128, 16),
    "WORLD": (97, 106, 107),
}

STATUS = {
    "OFFICIAL": (27, 94, 52),
    "REPORTED": (36, 82, 150),
    "ON RECORD": (110, 54, 140),
    "CLAIM": (196, 84, 16),
}

# n, region, field, city, headline, deck, why, datatag, status, source, asset, pin(lon,lat)
LEADS = [
    (1, "E. EUROPE", "War & strikes", "KYIV",
     "Russian drones hit Kyiv mall on third day of daytime strikes",
     "A strike on a shopping centre in Obolon killed at least five on Thursday morning. "
     "The UN counts 33 dead and 217 hurt across Kyiv, Kharkiv and Zaporizhzhia in three days.",
     "Moscow's winter plan: make daily life untenable.",
     "33 KILLED IN 3 DAYS", "OFFICIAL", "UN HRMMU · Kyiv Independent",
     "lead1-kyiv", (30.5, 50.4)),
    (2, "MIDDLE EAST", "Maritime security", "STRAIT OF HORMUZ",
     "Iran says tanker hit a mine and burned; no one can verify it",
     "The IRGC said a tanker on an 'unauthorised' route exploded under US air cover. "
     "No ship was named and maritime agencies did not corroborate it. Brent still fell 2.5%.",
     "A fifth of the world's oil passes this strait.",
     "151 SHIP INCIDENTS", "CLAIM", "IRGC via Reuters · Al Jazeera",
     "lead2-hormuz", (56.5, 26.5)),
    (3, "WORLD", "Markets", "GLOBAL MARKETS",
     "Bitcoin slides 12% as encryption scare empties crypto",
     "An NSA-backed call to move to post-quantum encryption sent Bitcoin to $52,452, "
     "a two-year low. Gold jumped 2% to about $3,733 as money ran for cover.",
     "AI fear moved from valuations to security itself.",
     "$52,452 · -12%", "REPORTED", "CoinDesk · WSJ",
     "lead3-bitcoin", (-74.0, 40.7)),
]

CARDS = [
    (4, "MIDDLE EAST", "Humanitarian crisis", "GAZA",
     "Storm floods 22,500 tents; hospitals run out of fuel",
     "A five-year-old drowned in Khan Younis. WHO: 25 of 40 health facilities have under 3 days of fuel.",
     "22,500 TENTS", "REPORTED", "CARE · WHO", "card4-gaza", (34.3, 31.4)),
    (5, "MIDDLE EAST", "Air & missile defence", "RIYADH",
     "Houthi missile debris hits office tower",
     "Saudi defences intercepted a cruise missile over the capital; falling debris wounded four in Olaya.",
     "4 WOUNDED", "OFFICIAL", "Reuters · Saudi Civil Defence", "card5-riyadh", (46.7, 24.6)),
    (6, "MIDDLE EAST", "Elections & government", "JERUSALEM",
     "Eisenkot races Sunday deadline to oust Netanyahu",
     "The change bloc holds 48 of 120 Knesset seats and needs 61. A Bennett revolt "
     "collapsed within hours; the mandate expires Sunday.",
     "48 OF 61", "REPORTED", "Reuters", "card6-knesset", (35.2, 31.8)),
    (7, "EAST ASIA", "Military tension", "TOKYO",
     "Japan scrambles jets as China patrols East China Sea",
     "Tokyo scrambled fighters after spotting a Chinese H-6 bomber and two Y-9 spy planes.",
     "H-6 + 2xY-9", "ON RECORD", "Reuters", "card7-jets", (128.0, 30.0)),
    (8, "N. AMERICA", "Technology & AI", "WASHINGTON",
     "Nvidia's Huang admits chips are being smuggled",
     "Testifying to the Senate Banking Committee, Jensen Huang said he believes Nvidia chips reach China illegally.",
     "CHIPS SMUGGLED", "ON RECORD", "CNBC · Reuters", "card8-senate-chip", (-77.0, 38.9)),
    (9, "SE ASIA", "Civil unrest", "PAPUA",
     "Papua riot death toll rises to 10, officials say",
     "Riots after independence-anniversary protests spread across Papua. Prabowo ordered order restored.",
     "10 DEAD", "OFFICIAL", "Reuters", "card9-papua", (140.7, -2.5)),
    (10, "SE ASIA", "Diplomacy & investment", "BALI",
     "Prabowo opens New Asia Forum, chasing $30bn",
     "Indonesia's inaugural forum in Nusa Dua aims to mobilise up to $30 billion in investment.",
     "$30BN TARGET", "OFFICIAL", "ANTARA", "card10-bali", (115.2, -8.4)),
    (11, "N. AMERICA", "Climate policy", "OTTAWA",
     "Carney concedes Canada will miss 2030 climate target",
     "Emissions are on track to fall about 25% by 2030, not the pledged 40-45%. "
     "The same day, Bill C-39 to fast-track major projects passed 169-153.",
     "169-153", "ON RECORD", "CBC · BBC", "card11-ottawa", (-75.7, 45.4)),
    (12, "AFRICA", "Humanitarian crisis", "NYALA, SUDAN",
     "Drone strike hits UN guesthouse in Darfur",
     "A drone hit a humanitarian guesthouse overnight with UN and NGO staff inside.",
     "15.4M NEED SHELTER", "REPORTED", "EEPA · UNHCR", "card12-nyala", (24.9, 12.0)),
    (13, "EUROPE", "Institutions", "OSLO",
     "Nobel Peace Prize chair ousted, first time in 125 years",
     "Norway's Labour Party declined to renominate Jorgen Watne Frydnes a week before the ceremony.",
     "1ST IN 125 YRS", "REPORTED", "CNN · NRK", "card13-nobel", (10.7, 59.9)),
]

# n, region, field, city, headline
LIST = [
    (14, "E. EUROPE", "War & strikes", "NIZHNEKAMSK", "Ukraine strikes Taneco refinery in Tatarstan, Kyiv says"),
    (15, "E. EUROPE", "Human rights", "KYIV", "12 children and teenagers returned from occupied territory"),
    (16, "E. EUROPE", "Disinformation", "MOSCOW", "Russia summons UK and French envoys over fake Burnham-Macron call"),
    (17, "EUROPE", "Deterrence", "PARIS", "Denmark and France sign nuclear-deterrence declaration"),
    (18, "EUROPE", "Industrial policy", "BRUSSELS", "EU splits over which partners count as 'Made in Europe'"),
    (19, "EUROPE", "Diplomacy & investment", "LUGANO", "OSCE's 57 ministers meet to elect 2027 chairmanship"),
    (20, "MIDDLE EAST", "Air & missile defence", "TEL AVIV", "Israel tests Arrow-4 missile defence, eyes serial production"),
    (21, "MIDDLE EAST", "Energy threats", "TEHRAN", "Iran's forces chief: hit our energy and 'no infrastructure will remain'"),
    (22, "AFRICA", "Diplomacy & investment", "MOSCOW", "Sudan briefs Russia on alleged UAE-Ethiopia backing for RSF (CLAIM)"),
    (23, "AFRICA", "Elections & government", "ADDIS ABABA", "Regional councils approve amendment clearing Abiy's path to presidency"),
    (24, "AFRICA", "War & strikes", "SOUTH KIVU", "Kabila's FRN announces offensive as rebels gain ground in DR Congo"),
    (25, "EAST ASIA", "Technology & AI", "BEIJING", "China's AI labs race to distil Google's Gemini 4 models"),
    (26, "EAST ASIA", "Technology & AI", "MIDDLE EAST", "Nvidia chips trained Chinese satellite AI that targeted US bases, CNBC finds"),
    (27, "SOUTH ASIA", "Markets", "MUMBAI", "India's central bank raises main rate half a point to 6%"),
    (28, "SOUTH ASIA", "Terrorism", "BANNU", "Roadside bomb kills three schoolchildren riding home"),
    (29, "SOUTH ASIA", "Sport", "DUBAI", "Pakistan offers to revive bilateral cricket with India"),
    (30, "OCEANIA", "Extreme weather", "SUVA", "Tropical system Xavier re-forms northeast of Fiji"),
    (31, "OCEANIA", "Polar science", "ANTARCTICA", "Icebreaker Polar Star sails for McMurdo, 71st Deep Freeze"),
    (32, "N. AMERICA", "Courts & rights", "WASHINGTON", "Supreme Court conservatives sceptical of AR-15 bans"),
    (33, "N. AMERICA", "Transparency", "WASHINGTON", "Epstein Files Act II sent to Trump after 419-4 House vote"),
    (34, "LATIN AMERICA", "Intervention & security", "CARREFOUR, HAITI", "Haitian and Salvadoran troops secure power plant and coast-guard HQ"),
    (35, "LATIN AMERICA", "Exile politics", "CARACAS", "Edmundo Gonzalez announces return from exile to Venezuela"),
    (36, "WORLD", "Technology & AI", "MOUNTAIN VIEW", "Google launches Gemini 4 Live: 0.39-second voice replies, 70+ languages"),
    (37, "WORLD", "Music & culture", "GLOBAL", "Bad Bunny tops Spotify Wrapped for a record fifth time, 19.5bn streams"),
]

NUMBERS = [
    ("33 / 217", "killed / injured in 3 days (1)"),
    ("151", "ship incidents, Hormuz war (2)"),
    ("$52,452", "Bitcoin after -12% day (3)"),
    ("22,500", "Gaza tents flooded (4)"),
    ("48 of 61", "seats held vs needed (6)"),
    ("169-153", "Bill C-39 vote (11)"),
]

TIMELINE = [
    ("03:42", "Tokyo reports China patrols"),
    ("06:56", "Kyiv mall strike reported"),
    ("10:30", "Gaza fuel warning issued"),
    ("12:31", "Bitcoin -11% in Europe"),
    ("20:17", "Haiti base secured"),
    ("22:01", "Ottawa passes Bill C-39"),
]

DATE_CHECK_EARLIER = [
    "Kharkiv bus station, 6 dead — 2 Dec",
    "Zaporizhzhia glide-bomb strike — 2 Dec",
    "Spain's PP-Vox majority won — 29 Nov",
    "UNHCR $1.587bn pledging day — 1 Dec",
]
DATE_CHECK_AHEAD = [
    "Eisenkot's coalition deadline — 6 Dec",
    "EU 'trusted partners' decision — 9 Dec",
    "Nobel Peace Prize ceremony — 10 Dec",
]

SOURCES = ("UN HRMMU · Kyiv Independent · Reuters · Al Jazeera · CoinDesk · WSJ · CARE · WHO · "
           "ANTARA · CBC · BBC · CNN · NRK · CNBC · EEPA · UNHCR · ISW/CTP · USNI News · AP · "
           "All times UTC")

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def tw(text, font):
    return d.textlength(text, font=font)

def wrap(text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(t, font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def draw_wrap(x, y, text, font, width, fill=INK, leading=None, max_lines=None):
    lines = wrap(text, font, width)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or int(font.size * 1.22)
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y

def asset_path(stem):
    hits = sorted(glob.glob(os.path.join(HERE, "assets", f"*{stem}*")))
    hits = [h for h in hits if h.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]
    return hits[0] if hits else None

def paste_cover(x, y, w, h, stem):
    x, y, w, h = int(x), int(y), int(w), int(h)
    p = asset_path(stem)
    if not p:
        d.rectangle([x, y, x + w, y + h], fill=(210, 205, 195))
        d.text((x + 6, y + h // 2 - 6), stem, font=SANS_B(11), fill=GREY)
        return
    im = Image.open(p).convert("RGB")
    im = ImageOps.fit(im, (w, h), Image.LANCZOS)
    img.paste(im, (x, y))
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=(120, 115, 105), width=1)

def chip(x, y, text, color, font=None):
    font = font or SANS_B(7)
    w = int(tw(text, font)) + 8
    d.rounded_rectangle([x, y, x + w, y + 11], radius=3, fill=color)
    d.text((x + 4, y + 1.5), text, font=font, fill=(255, 255, 255))
    return x + w

def num_badge(x, y, n, color):
    d.ellipse([x, y, x + 17, y + 17], fill=color)
    t = str(n)
    d.text((x + 8.5 - tw(t, SANS_B(9)) / 2, y + 3), t, font=SANS_B(9), fill=(255, 255, 255))

# ---------- header ----------
all_stories = LEADS + CARDS + LIST
region_counts = {}
for s in all_stories:
    region_counts[s[1]] = region_counts.get(s[1], 0) + 1
fields = {s[2] for s in all_stories}
total = len(all_stories)
assert sum(region_counts.values()) == total == 37, region_counts

y = 8
d.text((M, y), "THE DAY'S NEWS, WORLDWIDE", font=SANS_B(12), fill=INK)
right = f"{total} STORIES · {len(region_counts)} REGIONS · {len(fields)} FIELDS · EVERY ONE FROM THURSDAY 3 DECEMBER 2026"
d.text((W - M - tw(right, SANS_B(9.5)), y + 1), right, font=SANS_B(9.5), fill=GREY)
y += 18
d.line([M, y, W - M, y], fill=RULE, width=2)
y += 4
mast = "Thursday 3 December 2026"
mf = SERIF_B(46)
d.text(((W - tw(mast, mf)) / 2, y), mast, font=mf, fill=INK)
y += 56
strip = ("Kyiv mall hit on third day of daytime strikes  /  Tanker 'mine' claim in Hormuz  /  "
         "Bitcoin slides 12% on encryption scare")
sf = SERIF_BI(13)
for ln in wrap(strip, sf, CW - 40):
    d.text(((W - tw(ln, sf)) / 2, y), ln, font=sf, fill=RED)
    y += 16
y += 2
d.line([M, y, W - M, y], fill=RULE, width=1)
y += 6

# region pills, two rows
order = ["E. EUROPE", "EUROPE", "MIDDLE EAST", "AFRICA", "EAST ASIA", "SE ASIA",
         "SOUTH ASIA", "OCEANIA", "N. AMERICA", "LATIN AMERICA", "WORLD"]
rows = [order[:6], order[6:]]
for row in rows:
    x = M
    pw = CW // len(row)
    for i, r in enumerate(row):
        w = pw if i < len(row) - 1 else CW - pw * (len(row) - 1)
        d.rectangle([x, y, x + w - 3, y + 13], fill=REGIONS[r])
        label = f"{r} {region_counts[r]}"
        d.text((x + (w - 3 - tw(label, SANS_B(8))) / 2, y + 2), label,
               font=SANS_B(8), fill=(255, 255, 255))
        x += w
    y += 16
y += 2

# timeline
tl_y = y + 8
d.line([M + 6, tl_y, W - M - 6, tl_y], fill=RULE, width=1)
step = CW / len(TIMELINE)
for i, (t, label) in enumerate(TIMELINE):
    cx = M + step * i + step / 2
    d.ellipse([cx - 3, tl_y - 3, cx + 3, tl_y + 3], fill=RED)
    d.text((cx - tw(t, SANS_B(8.5)) / 2, tl_y - 13), t, font=SANS_B(8.5), fill=INK)
    for j, ln in enumerate(wrap(label, SANS(7.5), step - 8)):
        d.text((cx - tw(ln, SANS(7.5)) / 2, tl_y + 5 + j * 9), ln, font=SANS(7.5), fill=GREY)
y = tl_y + 26
d.line([M, y, W - M, y], fill=RULE, width=1)
y += 7

# ---------- leads + numbers ----------
leads_top = y
lead_w = 322
right_x = M + 2 * (lead_w + 8)
right_w = W - M - right_x

def draw_lead(x, y, w, story, img_h, head_size, deck_lines):
    n, region, _f, city, head, deck, why, tag, status, source, asset, _pin = story
    color = REGIONS[region]
    num_badge(x, y, n, color)
    d.text((x + 22, y + 2), f"{city} · {region}", font=SANS_B(8.5), fill=color)
    y += 21
    paste_cover(x, y, w, img_h, asset)
    y += img_h + 4
    y = draw_wrap(x, y, head, SERIF_B(head_size), w, leading=int(head_size * 1.12), max_lines=3)
    y += 1
    y = draw_wrap(x, y, deck, SANS(9), w, leading=11, max_lines=deck_lines)
    y += 1
    y = draw_wrap(x, y, "WHY IT MATTERS — " + why, SANS_O(8.5), w, fill=(90, 60, 20), leading=10.5, max_lines=2)
    y += 2
    x2 = chip(x, y, tag, color, SANS_B(7.5))
    x2 = chip(x2 + 4, y, status, STATUS[status])
    d.text((x2 + 5, y + 2), source, font=SANS(7), fill=GREY)
    return y + 14

end1 = draw_lead(M, leads_top, lead_w, LEADS[0], 118, 16, 4)
end2 = draw_lead(M + lead_w + 8, leads_top, lead_w, LEADS[1], 118, 16, 4)
end3 = draw_lead(right_x, leads_top, right_w, LEADS[2], 54, 13, 3)

# numbers box under lead 3: 3 columns x 2 rows
nb_y = end3 + 2
nb_h = max(end1, end2) - nb_y
d.rectangle([right_x, nb_y, right_x + right_w, nb_y + nb_h], outline=RULE, width=1)
d.rectangle([right_x, nb_y, right_x + right_w, nb_y + 15], fill=INK)
d.text((right_x + 6, nb_y + 2.5), "THE DAY IN NUMBERS", font=SANS_B(9), fill=(255, 255, 255))
col_w = right_w // 3
row_h = (nb_h - 17) // 2
for i, (num, label) in enumerate(NUMBERS):
    cx = right_x + (i % 3) * col_w + 6
    cy = nb_y + 18 + (i // 3) * row_h
    d.text((cx, cy), num, font=SERIF_B(13), fill=RED)
    draw_wrap(cx, cy + 15, label, SANS(6.6), col_w - 9, fill=GREY, leading=8, max_lines=2)

y = max(end1, end2, nb_y + nb_h) + 6
d.line([M, y, W - M, y], fill=RULE, width=1)
y += 6

# ---------- cards ----------
cards_top = y
card_w = (CW - 4 * 4) // 5
card_h = 122
for i, story in enumerate(CARDS):
    n, region, _f, city, head, deck, tag, status, source, asset, _pin = story
    color = REGIONS[region]
    x = M + (i % 5) * (card_w + 4)
    cy = cards_top + (i // 5) * (card_h + 5)
    d.rectangle([x, cy, x + card_w, cy + card_h], outline=(150, 144, 132), width=1)
    paste_cover(x + 3, cy + 3, card_w - 6, 40, asset)
    num_badge(x + 5, cy + 5, n, color)
    yy = cy + 46
    d.text((x + 5, yy), f"{city} · {region}", font=SANS_B(6.8), fill=color)
    yy += 9
    yy = draw_wrap(x + 5, yy, head, SANS_B(9.3), card_w - 10, leading=10.5, max_lines=2)
    by = cy + card_h - 14
    fit = max(1, int((by - 19 - yy) // 9))
    yy = draw_wrap(x + 5, yy, deck, SANS(7.4), card_w - 10, leading=8.8, max_lines=min(3, fit))
    x2 = chip(x + 5, by, tag, color, SANS_B(6.8))
    chip(x2 + 3, by, status, STATUS[status], SANS_B(6.2))
    src = source
    while tw(src, SANS(6)) > card_w - 10 and len(src) > 4:
        src = src[:-2]
    d.text((x + 5, by - 9), src, font=SANS(6), fill=GREY)

y = cards_top + 2 * card_h + 5 + 6
d.line([M, y, W - M, y], fill=RULE, width=1)
y += 6

# ---------- bottom: map | list | legend+datecheck ----------
bot_top = y
bot_h = H - 44 - bot_top
map_w = 238
list_x = M + map_w + 10
list_w = 560
side_x = list_x + list_w + 10
side_w = W - M - side_x

d.text((M, bot_top), "WHERE IT HAPPENED", font=SANS_B(10), fill=INK)
d.text((M, bot_top + 12), "pins = pictured stories 1-13", font=SANS_O(7.5), fill=GREY)

CONTINENTS = [
    [(-168,66),(-140,70),(-125,71),(-110,68),(-95,69),(-85,66),(-80,62),(-78,58),(-65,50),(-60,46),(-70,44),(-74,40),(-76,35),(-80,32),(-81,26),(-84,30),(-89,30),(-94,29),(-97,26),(-97,22),(-94,18),(-90,14),(-83,9),(-79,9),(-83,15),(-87,21),(-90,21),(-91,19),(-97,16),(-105,20),(-110,24),(-114,29),(-117,33),(-122,37),(-124,42),(-124,48),(-130,54),(-140,60),(-155,60),(-165,60)],
    [(-58,64),(-44,60),(-32,68),(-22,70),(-20,76),(-30,82),(-50,80),(-58,76)],
    [(-79,9),(-72,12),(-64,10),(-52,5),(-44,-3),(-35,-8),(-39,-13),(-40,-22),(-48,-28),(-52,-33),(-58,-39),(-65,-41),(-65,-45),(-67,-50),(-68,-54),(-71,-54),(-74,-50),(-73,-44),(-73,-37),(-70,-30),(-70,-20),(-70,-18),(-75,-15),(-79,-8),(-80,-4),(-80,1),(-77,4)],
    [(-17,15),(-10,29),(-6,35),(3,37),(10,37),(20,32),(30,31),(33,27),(35,24),(38,20),(40,15),(43,12),(48,11),(51,10),(48,5),(41,-2),(40,-10),(38,-18),(35,-24),(32,-29),(26,-34),(19,-35),(17,-32),(14,-22),(13,-12),(9,-1),(9,4),(-7,4),(-13,8)],
    [(-9,43),(-2,49),(0,51),(5,53),(8,55),(10,59),(18,56),(21,60),(25,60),(30,60),(28,66),(35,65),(45,68),(60,69),(75,72),(90,75),(105,77),(120,73),(135,72),(150,70),(165,69),(178,66),(170,60),(160,55),(156,51),(142,50),(140,40),(135,35),(129,33),(122,31),(120,25),(110,20),(108,15),(105,9),(100,6),(98,10),(94,17),(91,22),(88,22),(80,15),(77,8),(72,20),(66,25),(61,25),(57,27),(50,29),(48,30),(50,26),(55,24),(59,22),(55,17),(45,12),(43,12),(39,20),(35,28),(36,36),(30,36),(27,37),(23,36),(19,40),(12,44),(8,44),(3,43),(-2,37),(-9,37)],
    [(113,-22),(114,-28),(115,-34),(118,-35),(124,-33),(130,-32),(135,-35),(138,-36),(140,-38),(145,-38),(150,-37),(153,-32),(153,-27),(151,-24),(149,-20),(146,-19),(142,-11),(142,-17),(141,-13),(136,-12),(132,-11),(126,-14),(122,-17),(118,-20)],
]
BLOBS = [(-2,54,3,4.5),(138,37,3,4),(141.5,40.5,2.5,3),(102,0,4,2.5),(113,-1,4,2.5),
         (120,-2,3,2.5),(131,-3,3.5,2.5),(140,-4,4,2.5),(172,-41,2.5,3.5),(168,-46,2,3)]

mx, my = M, bot_top + 26
mw, mh = int(map_w), int(bot_h - 40)
def proj(lon, lat):
    return (mx + (lon + 180) / 360 * mw, my + (78 - lat) / 136 * mh)
mask = Image.new("L", (mw, mh), 0)
md = ImageDraw.Draw(mask)
for poly in CONTINENTS:
    pts = [((lon + 180) / 360 * mw, (78 - lat) / 136 * mh) for lon, lat in poly]
    md.polygon(pts, fill=255)
for lon, lat, rx, ry in BLOBS:
    cx, cy = (lon + 180) / 360 * mw, (78 - lat) / 136 * mh
    md.ellipse([cx - rx / 360 * mw, cy - ry / 136 * mh, cx + rx / 360 * mw, cy + ry / 136 * mh], fill=255)
mp = mask.load()
for gy in range(2, mh - 2, 4):
    for gx in range(2, mw - 2, 4):
        if mp[gx, gy]:
            d.ellipse([mx + gx - 1.3, my + gy - 1.3, mx + gx + 1.3, my + gy + 1.3], fill=(140, 160, 175))
for story in LEADS + CARDS:
    n = story[0]
    lon, lat = story[-1]
    px, py = proj(lon, lat)
    d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=(255, 255, 255), width=1)
    t = str(n)
    d.text((px - tw(t, SANS_B(7)) / 2, py - 4), t, font=SANS_B(7), fill=(255, 255, 255))
d.text((M, my + mh + 3), "Dots: land. Red pins: the 13 pictured stories.", font=SANS(7), fill=GREY)

# list, three sub-columns grouped by region
d.text((list_x, bot_top), "ALSO ON THURSDAY — 24 MORE STORIES", font=SANS_B(10), fill=INK)
sub_w = (list_w - 16) // 3
groups = {}
for s in LIST:
    groups.setdefault(s[1], []).append(s)
col_groups = [
    ["E. EUROPE", "EUROPE", "MIDDLE EAST"],
    ["AFRICA", "EAST ASIA", "SOUTH ASIA"],
    ["OCEANIA", "N. AMERICA", "LATIN AMERICA", "WORLD"],
]
for ci, col in enumerate(col_groups):
    x = list_x + ci * (sub_w + 8)
    yy = bot_top + 15
    for r in col:
        items = groups[r]
        d.rectangle([x, yy + 1, x + 8, yy + 8], fill=REGIONS[r])
        d.text((x + 11, yy), r, font=SANS_B(7.5), fill=REGIONS[r])
        yy += 10.5
        for n, _r, _f, city, head in items:
            line = f"{n}. {city} — {head}"
            lines = wrap(line, SANS(7.3), sub_w - 2)
            for ln in lines[:3]:
                d.text((x, yy), ln, font=SANS(7.3), fill=INK)
                yy += 8.8
            yy += 1.6
        yy += 2.5

# side: HOW SURE + DATE CHECK
sy = bot_top
d.text((side_x, sy), "HOW SURE", font=SANS_B(10), fill=INK)
sy += 14
legend = [
    ("OFFICIAL", "authority's own words/count"),
    ("REPORTED", "carried by a named outlet"),
    ("ON RECORD", "a named person said it"),
    ("CLAIM", "one side's word, unverified"),
]
cell_w = side_w // 2
for i, (name, desc) in enumerate(legend):
    cx = side_x + (i % 2) * cell_w
    cy = sy + (i // 2) * 32
    chip(cx, cy, name, STATUS[name], SANS_B(6.2))
    draw_wrap(cx, cy + 13, desc, SANS(6.4), cell_w - 4, fill=GREY, leading=7.8, max_lines=2)
sy += 66
d.line([side_x, sy, side_x + side_w, sy], fill=RULE, width=1)
sy += 6
d.text((side_x, sy), "DATE CHECK", font=SANS_B(10), fill=INK)
sy += 13
d.text((side_x, sy), "Left out — earlier day:", font=SANS_B(7.5), fill=RED)
sy += 10
for it in DATE_CHECK_EARLIER:
    sy = draw_wrap(side_x, sy, "• " + it, SANS(6.8), side_w, leading=8.2, max_lines=2) + 1
sy += 3
d.text((side_x, sy), "Left out — not yet happened:", font=SANS_B(7.5), fill=RED)
sy += 10
for it in DATE_CHECK_AHEAD:
    sy = draw_wrap(side_x, sy, "• " + it, SANS(6.8), side_w, leading=8.2, max_lines=2) + 1
sy += 3
sy = draw_wrap(side_x, sy, "Papua toll: officials said 10; some reports ran higher. "
               "We print the official count.", SANS_O(6.8), side_w, fill=GREY, leading=8.2, max_lines=3)

# ---------- footer ----------
fy = H - 40
d.line([M, fy, W - M, fy], fill=RULE, width=1)
fy += 4
fy = draw_wrap(M, fy, SOURCES, SANS(7), CW, fill=GREY, leading=8.5, max_lines=2)
last = "Every story dated Thursday 3 December 2026 (UTC) · Illustrations are 3D renders · One day, one page."
d.text(((W - tw(last, SANS_B(7.5))) / 2, fy + 1), last, font=SANS_B(7.5), fill=INK)

img.save(os.path.join(HERE, "entry.png"), optimize=True)
print("entry.png written:", os.path.getsize(os.path.join(HERE, "entry.png")), "bytes")
print("stories:", total, "regions:", len(region_counts), "fields:", len(fields))
print("region counts:", region_counts)
