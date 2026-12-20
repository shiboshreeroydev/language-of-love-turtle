#!/usr/bin/env python3
"""
Language of Love - a rose made of "I love you" in 117 languages.

Built with Python's built-in turtle module only.  No pip installs needed.

Run it:
    python language_of_love_turtle.py

Controls:
    SPACE        pause / resume
    R            restart
    LEFT / RIGHT seek -1s / +1s
    F            fullscreen on/off
    S            save the current frame as an EPS image
    ESC          quit

What happens (25 seconds, same flow as the reference video):
    1. Thousands of sentences streak in and form a pink rose bud
       with a green stem and leaves.  The counter climbs to 22,186.
    2. The bud blooms open while the camera orbits above it.
    3. The camera dives into the petals - giant phrases in many
       languages drift past - then pulls back through the stem.
    4. The full bloomed rose rotates, and the final quote fades in:
       "Love has no language, yet every language knows how to
        express it."
    The code editor panel at the bottom scrolls through
    languageData.json the whole time.

Performance note: calling turtle.write() + clear() thousands of times
per frame freezes Tk.  So the moving sentences are persistent text
items on turtle's own canvas (screen.getcanvas()), created once and
only repositioned each frame.  Everything else - the screen, the
panels, the window chrome - is drawn with a normal Turtle pen.
"""

import argparse
import math
import random
import time
import turtle
import tkinter.font as tkfont
from dataclasses import dataclass, field

# ----------------------------------------------------------------------
# Data: "I love you" in 117 languages
# ----------------------------------------------------------------------

LANGUAGES = [
    ('English', 'I Love You'),
    ('Spanish', 'Te amo'),
    ('French', "Je t'aime"),
    ('German', 'Ich liebe dich'),
    ('Italian', 'Ti amo'),
    ('Portuguese', 'Eu te amo'),
    ('Dutch', 'Ik hou van je'),
    ('Russian', 'Я тебя люблю'),
    ('Ukrainian', 'Я тебе кохаю'),
    ('Polish', 'Kocham cię'),
    ('Czech', 'Miluji tě'),
    ('Slovak', 'Ľúbim ťa'),
    ('Hungarian', 'Szeretlek'),
    ('Romanian', 'Te iubesc'),
    ('Bulgarian', 'Обичам те'),
    ('Serbian', 'Волим те'),
    ('Croatian', 'Volim te'),
    ('Bosnian', 'Volim te'),
    ('Slovenian', 'Ljubim te'),
    ('Macedonian', 'Те сакам'),
    ('Albanian', 'Të dua'),
    ('Greek', "Σ' αγαπώ"),
    ('Turkish', 'Seni seviyorum'),
    ('Azerbaijani', 'Mən səni sevirəm'),
    ('Kazakh', 'Мен сені сүйемін'),
    ('Kyrgyz', 'Мен сени сүйөм'),
    ('Uzbek', 'Men seni sevaman'),
    ('Tajik', 'Ман туро дӯст медорам'),
    ('Turkmen', 'Men seni söýýärin'),
    ('Mongolian', 'Би чамд хайртай'),
    ('Persian', 'دوستت دارم'),
    ('Arabic', 'أحبك'),
    ('Hebrew', 'אני אוהב אותך'),
    ('Urdu', 'میں تم سے محبت کرتا ہوں'),
    ('Hindi', 'मैं तुमसे प्यार करता हूँ'),
    ('Bengali', 'আমি তোমাকে ভালোবাসি'),
    ('Punjabi', 'ਮੈਂ ਤੈਨੂੰ ਪਿਆਰ ਕਰਦਾ ਹਾਂ'),
    ('Gujarati', 'હું તને પ્રેમ કરું છું'),
    ('Marathi', 'मी तुझ्यावर प्रेम करतो'),
    ('Nepali', 'म तिमीलाई माया गर्छु'),
    ('Sinhala', 'මම ඔයාට ආදරෙයි'),
    ('Tamil', 'நான் உன்னை காதலிக்கிறேன்'),
    ('Telugu', 'నేను నిన్ను ప్రేమిస్తున్నాను'),
    ('Kannada', 'ನಾನು ನಿನ್ನನ್ನು ಪ್ರೀತಿಸುತ್ತೇನೆ'),
    ('Malayalam', 'ഞാൻ നിന്നെ സ്നേഹിക്കുന്നു'),
    ('Odia', 'ମୁଁ ତୁମକୁ ଭଲପାଏ'),
    ('Assamese', 'মই তোমাক ভাল পাওঁ'),
    ('Pashto', 'زه تا سره مینه لرم'),
    ('Kurdish', 'Ez ji te hez dikim'),
    ('Armenian', 'Ես քեզ սիրում եմ'),
    ('Georgian', 'მიყვარხარ'),
    ('Amharic', 'እወድሻለሁ'),
    ('Somali', 'Waan ku jeclahay'),
    ('Swahili', 'Nakupenda'),
    ('Hausa', 'Ina son ka'),
    ('Yoruba', 'Mo nifẹ rẹ'),
    ('Igbo', "A hụrụ m gị n'anya"),
    ('Zulu', 'Ngiyakuthanda'),
    ('Xhosa', 'Ndiyakuthanda'),
    ('Shona', 'Ndinokuda'),
    ('Sesotho', 'Ke a o rata'),
    ('Malagasy', 'Tiako ianao'),
    ('Chinese (Simplified)', '我爱你'),
    ('Chinese (Traditional)', '我愛你'),
    ('Japanese', '愛してる'),
    ('Korean', '사랑해'),
    ('Vietnamese', 'Anh yêu em'),
    ('Thai', 'ฉันรักคุณ'),
    ('Lao', 'ຂ້ອຍຮັກເຈົ້າ'),
    ('Khmer', 'ខ្ញុំស្រឡាញ់អ្នក'),
    ('Burmese', 'မင်းကိုချစ်တယ်'),
    ('Malay', 'Aku cinta padamu'),
    ('Indonesian', 'Aku cinta kamu'),
    ('Filipino', 'Mahal kita'),
    ('Cebuano', 'Gihigugma tika'),
    ('Javanese', 'Aku tresna kowe'),
    ('Sundanese', 'Abdi bogoh ka anjeun'),
    ('Samoan', 'Ou te alofa ia te oe'),
    ('Tongan', 'ʻOku ou ʻofa atu'),
    ('Fijian', 'Au domoni iko'),
    ('Hawaiian', 'Aloha wau iā ʻoe'),
    ('Maori', 'Aroha ana ahau ki a koe'),
    ('Tahitian', 'Ua here vau ia oe'),
    ('Irish', 'Tá grá agam duit'),
    ('Welsh', "Rwy'n dy garu di"),
    ('Scottish Gaelic', 'Tha gaol agam ort'),
    ('Icelandic', 'Ég elska þig'),
    ('Norwegian', 'Jeg elsker deg'),
    ('Danish', 'Jeg elsker dig'),
    ('Swedish', 'Jag älskar dig'),
    ('Finnish', 'Minä rakastan sinua'),
    ('Estonian', 'Ma armastan sind'),
    ('Latvian', 'Es tevi mīlu'),
    ('Lithuanian', 'Aš tave myliu'),
    ('Belarusian', 'Я цябе кахаю'),
    ('Catalan', "T'estimo"),
    ('Galician', 'Quérote'),
    ('Basque', 'Maite zaitut'),
    ('Maltese', 'Inħobbok'),
    ('Esperanto', 'Mi amas vin'),
    ('Latin', 'Te amo'),
    ('Haitian Creole', 'Mwen renmen ou'),
    ('Quechua', 'Munakuyki'),
    ('Guarani', 'Rohayhu'),
    ('Nahuatl', 'Ni mitz tlazohtla'),
    ('Yucatec Maya', "In k'aatech"),
    ('Cherokee', 'ᎬᎨᏳᎢ'),
    ('Navajo', "Ayóó'áníínísh'ní"),
    ('Inuktitut', 'ᓇᓕᒋᕙᒋᑦ'),
    ('Greenlandic', 'Asavakkit'),
    ('Northern Sami', 'Mun ráhkistan du'),
    ('Frisian', 'Ik hâld fan dy'),
    ('Luxembourgish', 'Ech hunn dech gär'),
    ('Afrikaans', 'Ek is lief vir jou'),
    ('Scots', 'Ah loove ye'),
    ('Corsican', 'Ti tengu caru'),
    ('Sicilian', 'Ti amu'),
]

TOTAL_SENTENCES = 22186
TOTAL_LANGUAGES = 117
DURATION = 25.0

WIDTH, HEIGHT = 540, 960          # 9:16 portrait, like the video
SCENE_TOP, SCENE_BOTTOM = 32, 645

PINK = ["#4d0a24", "#7a1038", "#9c1e50", "#bd3568", "#d8558a",
        "#ea84ab", "#f5aec8", "#fcd0de", "#fff0f6"]
GREEN = ["#07331c", "#0e5c34", "#178a4c", "#2fbf71", "#5fe39a",
         "#9df2c4", "#d2ffe6"]

# Petal layers, outermost first:
# (petals, sentences, length, width, base_r, base_y, bud angle, bloom angle)
PETAL_LAYERS = [
    (21, 330, 1.68, 0.85, 0.45, -0.08, 0.48, 1.35),
    (17, 300, 1.74, 0.75, 0.36, 0.00, 0.38, 1.15),
    (13, 260, 1.72, 0.62, 0.27, 0.14, 0.28, 0.90),
    (9, 220, 1.62, 0.50, 0.18, 0.28, 0.16, 0.55),
]
# Dark petal-body fills per layer (the sentences sit on top of these)
PETAL_FILLS = ["#9c1e50", "#bd3568", "#d8558a", "#ea84ab"]
PETAL_OUTLINES = ["#5e0d2c", "#6e1034", "#7f143c", "#901847"]
# Leaves: (base_y, phi, length)
LEAF_DEFS = [(-1.20, 0.55, 0.38), (-1.50, 2.85, 0.33)]

# Counter keyframes measured from the reference video (seconds, sentences)
COUNT_KEYS = [(0.0, 0), (0.7, 4258), (1.0, 7016), (2.0, 12550),
              (3.0, 16868), (4.1, 20739), (5.1, 21574), (6.1, 21939),
              (7.1, 22024), (8.1, 22102), (9.2, 22167),
              (10.2, TOTAL_SENTENCES), (DURATION, TOTAL_SENTENCES)]

# Camera keyframes: (t, azimuth deg, elevation deg, scale px/unit,
#                    screen centre y, world focus y)
CAMERA_KEYS = [
    (0.0, -28, 6, 112, 340, 0.05),
    (1.5, -16, 5, 122, 338, 0.10),
    (3.0, 0, 4, 145, 345, 0.20),
    (4.8, 14, 7, 146, 342, 0.18),
    (6.2, 32, 20, 138, 338, 0.00),
    (7.8, 52, 38, 130, 348, -0.05),
    (9.2, 68, 40, 140, 352, -0.05),
    (10.4, 82, 26, 260, 345, 0.20),
    (12.5, 98, 18, 300, 342, 0.25),
    (14.2, 112, 12, 230, 342, -0.20),
    (15.4, 124, 8, 195, 345, -1.00),
    (16.8, 138, 12, 132, 340, -0.20),
    (18.5, 154, 30, 132, 342, -0.05),
    (20.5, 172, 34, 140, 360, 0.00),
    (22.2, 188, 30, 138, 358, 0.00),
    (23.2, 196, 22, 130, 345, -0.05),
    (24.2, 202, 12, 124, 335, -0.10),
    (25.0, 204, 10, 124, 335, -0.10),
]

BLOOM_KEYS = [(0.0, 0.0), (4.8, 0.02), (6.2, 0.45), (7.5, 0.85),
              (8.8, 1.0), (DURATION, 1.0)]

HERO_PHRASES = [
    # text, x, y, size, angle, colour
    ("আমি তোমাকে ভালোবাসি", 300, 215, 46, -2, "#c9f7dc"),
    ("I Love You", 150, 300, 48, -3, "#a9efc6"),
    ("Eu te amo", 415, 360, 44, 2, "#c9f7dc"),
    ("Ich liebe dich", 112, 455, 36, 3, "#a9efc6"),
    ("Men seni söýýärin", 405, 478, 34, -3, "#c9f7dc"),
    ("Je t'aime", 430, 130, 36, -6, "#8fe6b6"),
    ("Te amo", 95, 575, 42, 4, "#a9efc6"),
    ("Seni seviyorum", 382, 605, 34, -3, "#8fe6b6"),
    ("사랑해", 470, 300, 44, 0, "#c9f7dc"),
    ("我爱你", 55, 410, 44, 0, "#c9f7dc"),
    ("Mahal kita", 250, 110, 34, 3, "#8fe6b6"),
    ("Nakupenda", 235, 558, 34, -2, "#a9efc6"),
    ("Maite zaitut", 408, 508, 36, 2, "#a9efc6"),
    ("Волим те", 130, 640, 44, 0, "#c9f7dc"),
]


# ----------------------------------------------------------------------
# Small maths helpers
# ----------------------------------------------------------------------

def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def lerp(a, b, f):
    return a + (b - a) * f


def smoothstep(f):
    f = clamp(f)
    return f * f * (3.0 - 2.0 * f)


def ease_out_cubic(f):
    f = clamp(f)
    return 1.0 - (1.0 - f) ** 3


def interp_keys(keys, t):
    """Smooth interpolation over (time, value...) keyframes."""
    if t <= keys[0][0]:
        return keys[0][1:]
    if t >= keys[-1][0]:
        return keys[-1][1:]
    for (t0, *v0), (t1, *v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            f = smoothstep((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            return tuple(lerp(a, b, f) for a, b in zip(v0, v1))
    return keys[-1][1:]


def sentences_at(t):
    return int(round(interp_keys(COUNT_KEYS, t)[0]))


def bloom_at(t):
    return interp_keys(BLOOM_KEYS, t)[0]


def px(font):
    """Tk font tuple with the size in pixels instead of points."""
    return (font[0], -abs(font[1])) + font[2:]


def mix_colour(hex_a, hex_b, f):
    a = tuple(int(hex_a[i:i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(hex_b[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(int(lerp(x, y, f)) for x, y in zip(a, b))


# ----------------------------------------------------------------------
# Font choice per script (uses whatever the OS already has)
# ----------------------------------------------------------------------

_SCRIPT_FONTS = [
    ((0x0980, 0x09FF), ["Nirmala UI", "Noto Serif Bengali", "Noto Sans Bengali", "Vrinda"]),
    ((0x0900, 0x097F), ["Nirmala UI", "Noto Serif Devanagari", "Mangal"]),
    ((0x0A00, 0x0A7F), ["Nirmala UI", "Noto Serif Gurmukhi", "Raavi"]),
    ((0x0A80, 0x0AFF), ["Nirmala UI", "Noto Serif Gujarati", "Shruti"]),
    ((0x0B00, 0x0B7F), ["Nirmala UI", "Noto Serif Oriya", "Kalinga"]),
    ((0x0B80, 0x0BFF), ["Nirmala UI", "Noto Serif Tamil", "Latha"]),
    ((0x0C00, 0x0C7F), ["Nirmala UI", "Noto Serif Telugu", "Gautami"]),
    ((0x0C80, 0x0CFF), ["Nirmala UI", "Noto Serif Kannada", "Tunga"]),
    ((0x0D00, 0x0D7F), ["Nirmala UI", "Noto Serif Malayalam", "Kartika"]),
    ((0x0D80, 0x0DFF), ["Nirmala UI", "Noto Serif Sinhala", "Iskoola Pota"]),
    ((0x0600, 0x06FF), ["Noto Naskh Arabic", "Traditional Arabic", "Segoe UI", "Noto Sans Arabic"]),
    ((0x0590, 0x05FF), ["Noto Serif Hebrew", "David", "Segoe UI"]),
    ((0x0530, 0x058F), ["Noto Serif Armenian", "Sylfaen", "Segoe UI"]),
    ((0x10A0, 0x10FF), ["Noto Serif Georgian", "Sylfaen", "Segoe UI"]),
    ((0x1200, 0x137F), ["Noto Serif Ethiopic", "Ebrima", "Segoe UI"]),
    ((0x0E00, 0x0E7F), ["Leelawadee UI", "Noto Serif Thai", "Tahoma"]),
    ((0x0E80, 0x0EFF), ["Leelawadee UI", "Noto Serif Lao", "DokChampa"]),
    ((0x1780, 0x17FF), ["Leelawadee UI", "Noto Serif Khmer", "DaunPenh"]),
    ((0x1000, 0x109F), ["Myanmar Text", "Noto Serif Myanmar", "Padauk"]),
    ((0x4E00, 0x9FFF), ["Microsoft YaHei", "Noto Serif CJK SC", "SimSun"]),
    ((0x3040, 0x30FF), ["Yu Mincho", "Noto Serif CJK JP", "MS Mincho"]),
    ((0xAC00, 0xD7AF), ["Malgun Gothic", "Noto Serif CJK KR", "Batang"]),
    ((0x13A0, 0x13FF), ["Gadugi", "Noto Sans Cherokee", "Segoe UI"]),
    ((0x1400, 0x167F), ["Gadugi", "Noto Sans Canadian Aboriginal", "Segoe UI"]),
]
_SERIF = ["Georgia", "Noto Serif", "DejaVu Serif", "Times New Roman", "serif"]
_SANS = ["Segoe UI", "Noto Sans", "DejaVu Sans", "Arial", "sans-serif"]
_MONO = ["Consolas", "Noto Sans Mono", "DejaVu Sans Mono", "Courier New", "monospace"]


class Fonts:
    def __init__(self):
        self.available = set(tkfont.families())
        self._cache = {}

    def _pick(self, candidates):
        for name in candidates:
            if name in self.available:
                return name
        return candidates[-1]

    def family_for(self, text):
        for ch in text:
            code = ord(ch)
            if code < 0x250:
                continue
            for (lo, hi), candidates in _SCRIPT_FONTS:
                if lo <= code <= hi:
                    return self._pick(candidates)
            break
        return self._pick(_SERIF)

    def serif(self):
        return self._pick(_SERIF)

    def sans(self):
        return self._pick(_SANS)

    def mono(self):
        return self._pick(_MONO)


# ----------------------------------------------------------------------
# Particles: one visible sentence each
# ----------------------------------------------------------------------

@dataclass
class Particle:
    kind: str                 # petal / centre / stem / leaf / sepal
    text: str
    u: float = 0.0            # along the petal / stem / leaf
    v: float = 0.0            # across it, -1..1
    phi: float = 0.0          # angle around the flower axis
    length: float = 1.0
    width: float = 0.6
    base_r: float = 0.0
    base_y: float = 0.0
    bud_angle: float = 0.3    # radians from vertical, closed
    bloom_angle: float = 1.2  # radians from vertical, open
    colour: int = 4           # index into PINK or GREEN
    size: float = 8.0
    threshold: float = 0.0    # sentence-progress at which it flies in
    phase: float = 0.0
    scatter: tuple = (0.0, 0.0, 0.0)
    item: int = -1
    dome_theta: float = 0.0
    dome_phi: float = 0.0
    cos_phi: float = 1.0
    sin_phi: float = 0.0
    half_w: float = 0.0
    last_font: tuple = field(default=())
    last_fill: str = ""
    last_state: str = ""
    last_angle: float = 999.0


def build_particles(density=1.0, seed=11722186):
    rng = random.Random(seed)
    particles = []

    def scatter():
        return (rng.uniform(-2.2, 2.2), rng.uniform(-1.6, 2.0),
                rng.uniform(-1.0, 1.0))

    def phrase():
        return LANGUAGES[rng.randrange(len(LANGUAGES))][1]

    def add(kind, count, **kw):
        for _ in range(max(1, int(count * density))):
            p = Particle(kind=kind, text=phrase(), scatter=scatter(),
                         phase=rng.uniform(0, math.tau), **kw)
            particles.append(p)
            yield p

    # Stem first (drawn underneath), then leaves and sepals.
    for p in add("stem", 36):
        p.u = rng.random()
        p.phi = rng.uniform(0, math.tau)
        p.colour = rng.randint(1, 3)
        p.size = rng.uniform(5.5, 6.5)
        p.threshold = 0.45 * rng.random() ** 1.4

    for base_y, phi, leaf_length in LEAF_DEFS:
        for p in add("leaf", 4):
            p.u = rng.random() ** 0.8
            p.v = rng.uniform(-1, 1)
            p.phi = phi + rng.uniform(-0.08, 0.08)
            p.base_y = base_y
            p.length = leaf_length
            p.colour = rng.randint(1, 3)
            p.size = rng.uniform(5.5, 6.5)
            p.threshold = 0.55 * rng.random() ** 1.4

    for i in range(5):
        for p in add("sepal", 7):
            p.u = rng.random()
            p.v = rng.uniform(-1, 1)
            p.phi = i * math.tau / 5 + 0.3 + rng.uniform(-0.05, 0.05)
            p.length, p.width = 0.40, 0.16
            p.base_r, p.base_y = 0.16, -0.04
            p.bud_angle, p.bloom_angle = 0.50, 1.70
            p.colour = rng.randint(1, 4)
            p.size = rng.uniform(5.5, 6.5)
            p.threshold = 0.6 * rng.random() ** 1.4

    # Petal layers, outermost first so inner layers draw on top.
    for layer_no, (petals, count, length, width, base_r, base_y,
                   bud, bloom) in enumerate(PETAL_LAYERS):
        offset = layer_no * 0.55
        for p in add("petal", count):
            petal = rng.randrange(petals)
            p.u = rng.random()
            p.v = rng.uniform(-1, 1)
            p.phi = offset + petal * math.tau / petals + rng.uniform(-0.03, 0.03)
            p.length = length * rng.uniform(0.85, 1.15)
            p.width = width
            p.base_r, p.base_y = base_r, base_y
            p.bud_angle = bud + rng.uniform(-0.08, 0.08)
            p.bloom_angle = bloom + rng.uniform(-0.14, 0.14)
            # Deep pink at the base, pale at the tip.
            p.colour = max(1, min(6, int(2 + p.u * 3.5 + rng.uniform(-1, 1.4))))
            p.size = rng.uniform(5.0, 6.2)
            p.threshold = 0.78 * rng.random() ** 1.55
            theta_lo, theta_hi = [(1.30, 1.95), (0.90, 1.55),
                                  (0.50, 1.10), (0.14, 0.72)][layer_no]
            p.dome_theta = rng.uniform(theta_lo, theta_hi)
            p.dome_phi = p.phi + rng.gauss(0, 0.16)

    for p in add("centre", 130):
        p.u = math.sqrt(rng.random())          # radius fraction
        p.phi = rng.uniform(0, math.tau)
        p.colour = rng.randint(2, 6)
        p.size = rng.uniform(5.5, 6.5)
        p.threshold = 0.7 * rng.random()
        p.dome_theta = rng.uniform(0.0, 0.34)
        p.dome_phi = rng.uniform(0, math.tau)

    for p in particles:
        p.cos_phi, p.sin_phi = math.cos(p.phi), math.sin(p.phi)
        if p.kind in ("petal", "sepal"):
            p.half_w = (p.width * 0.62
                        * math.sin(math.pi * (0.08 + 0.84 * p.u)) ** 0.55)
        elif p.kind == "leaf":
            p.half_w = p.length * 0.24 * math.sin(
                math.pi * clamp(p.u, 0.02, 0.98)) ** 0.8
    return particles


def dome_target(p):
    """Point on the bloomed rose dome (a peony-like head)."""
    theta = p.dome_theta + 0.07 * math.sin(p.dome_phi * 3
                                           - p.dome_theta * 5)
    wave = 1.0 + 0.09 * math.sin(p.dome_phi * 9 + theta * 4 + p.phase)
    r = 1.65 * math.sin(theta) * wave
    y = 0.05 + 1.15 * math.cos(theta) \
        + 0.09 * math.sin(p.dome_phi * 13 + theta * 6)
    return (r * math.cos(p.dome_phi), y, r * math.sin(p.dome_phi))


def particle_target(p, bloom):
    """Where the sentence belongs on the flower, in 3D (y is up)."""
    if p.kind in ("petal", "centre") and bloom > 0.02:
        bud = particle_target(p, 0.0)
        dome = dome_target(p)
        f = smoothstep((bloom - 0.02) / 0.92)
        return tuple(lerp(a, b, f) for a, b in zip(bud, dome))
    if p.kind in ("petal", "sepal"):
        theta0 = lerp(p.bud_angle, p.bloom_angle, bloom)
        bend = lerp(-0.40, 0.55, bloom) if p.kind == "petal" else 0.5
        theta_tip = theta0 + bend * p.u
        across = p.v * p.half_w
        if abs(bend) < 0.05:
            arc_r = p.u * math.sin(theta0) \
                + bend * p.u * p.u * 0.5 * math.cos(theta0)
            arc_y = p.u * math.cos(theta0) \
                - bend * p.u * p.u * 0.5 * math.sin(theta0)
        else:
            arc_r = (math.cos(theta0) - math.cos(theta_tip)) / bend
            arc_y = (math.sin(theta_tip) - math.sin(theta0)) / bend
        r = (p.base_r * (0.55 + 0.45 * bloom)
             + p.length * arc_r
             - p.v * p.v * 0.16 * p.u
             + 0.06 * math.sin(p.v * 6 + p.phase) * p.u ** 3 * bloom)
        y = (p.base_y + p.length * arc_y
             + p.v * p.v * (0.10 + 0.18 * bloom) * p.u
             + 0.04 * math.sin(p.phi * 7 + p.v * 4 + p.phase)
             * p.u ** 3 * bloom)
        x = r * p.cos_phi - across * p.sin_phi
        z = r * p.sin_phi + across * p.cos_phi
        return x, y, z

    if p.kind == "centre":
        r = 0.42 * p.u * (0.35 + 0.65 * bloom)
        phi = p.phi + bloom * 0.5
        y = 0.22 + 0.30 * (1 - p.u) * bloom - 0.18 * (1 - bloom)
        return r * math.cos(phi), y, r * math.sin(phi)

    if p.kind == "stem":
        y = lerp(-1.95, -0.05, p.u)
        curve = 0.08 * math.sin((y + 1.95) * 1.2) - 0.04
        return (curve + 0.035 * math.cos(p.phi), y,
                0.035 * math.sin(p.phi))

    # leaf
    r = 0.08 + p.u * p.length
    across = p.v * p.half_w
    y = p.base_y + 0.18 * p.u - 0.22 * p.u * p.u + 0.08 * p.v * p.v
    x = r * p.cos_phi - across * p.sin_phi
    z = r * p.sin_phi + across * p.cos_phi
    return x, y, z


# ----------------------------------------------------------------------
# The app
# ----------------------------------------------------------------------

class LanguageOfLove:
    def __init__(self, density=1.0, scale=None, start_at=0.0):
        self.screen = turtle.Screen()
        self.screen.title("Language_of_Love - Python turtle")
        self.screen.bgcolor("#030305")
        root = self.screen.getcanvas().winfo_toplevel()
        if scale is None:
            scale = min(1.0, (root.winfo_screenheight() - 90) / HEIGHT,
                        (root.winfo_screenwidth() - 40) / WIDTH)
            scale = max(0.45, scale)
        self.screen.setup(int(WIDTH * scale), int(HEIGHT * scale))
        # Screen coordinates: (0,0) top-left, y grows downwards.
        self.screen.setworldcoordinates(0, HEIGHT, WIDTH, 0)
        self.screen.tracer(0)
        self.canvas = self.screen.getcanvas()
        self.root = root
        self.fonts = Fonts()
        self.pen = turtle.Turtle(visible=False)
        self.pen.speed(0)
        self.pen.penup()

        self.particles = build_particles(density)
        self.playing = True
        self.offset = start_at          # animation time at last resume
        self.resumed_at = time.monotonic()
        self.frame = 0
        self._last_count = -1
        self._last_code_line = -1
        self._last_phase = ""
        self._last_second = -1
        self._streaks_shown = 0
        self._measure_cache = {}
        self._font_cache = {}

        self._formation_bucket = -1
        self._build_scene()
        self._build_surfaces()
        self._build_particles(("stem", "leaf", "sepal"))
        self._build_petal_surfaces()
        self._build_particles(("petal", "centre"))
        self._build_foreground()
        self._build_overlays()
        self._bind_keys()
        self.render(start_at)

    # -- construction --------------------------------------------------

    def _rect(self, x0, y0, x1, y1, fill, outline=""):
        return self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill,
                                            outline=outline)

    def _text(self, x, y, text, font, fill, anchor="nw"):
        return self.canvas.create_text(x, y, text=text, font=px(font),
                                       fill=fill, anchor=anchor)

    def _build_scene(self):
        self._rect(0, 0, WIDTH, HEIGHT, "#030305")
        rng = random.Random(42)
        self.stars = []
        for _ in range(80):
            x, y = rng.uniform(4, WIDTH - 4), rng.uniform(40, SCENE_BOTTOM)
            r = rng.uniform(0.6, 1.6)
            item = self.canvas.create_oval(x - r, y - r, x + r, y + r,
                                           fill="#3a3f4a", outline="")
            self.stars.append(item)
        # Soft glows behind the flower and the stem.
        self.glow_flower = self.canvas.create_oval(
            0, 0, 0, 0, fill="#030305", outline="")
        self.glow_stem = self.canvas.create_oval(
            0, 0, 0, 0, fill="#030305", outline="")
    def _build_surfaces(self):
        """Petal bodies, mesh, stem and leaves under the sentences.

        The reference flower is thousands of fine sentences; on turtle
        the sentences alone look coarse, so each petal also gets a dark
        shaded body with a fine wireframe mesh.  Together they read as
        a real rose instead of a pink blob.
        """
        self.surfaces = []      # (template, item, fill, outline)
        self.mesh = []          # (template, item, colour, fixed_v or fixed_u)
        # Stem backbone + highlight
        self.stem_line = self.canvas.create_line(
            0, 0, 0, 0, fill="#0e5c34", width=5, smooth=True,
            capstyle="round")
        self.stem_highlight = self.canvas.create_line(
            0, 0, 0, 0, fill="#5fe39a", width=1, smooth=True)
        # Leaves: dark body, mint outline, centre vein
        for base_y, phi, length in LEAF_DEFS:
            template = Particle(kind="leaf", text="", base_y=base_y,
                                phi=phi, length=length)
            template.cos_phi = math.cos(phi)
            template.sin_phi = math.sin(phi)
            item = self.canvas.create_polygon(
                0, 0, 0, 0, 0, 0, fill="#178a4c", outline="#2fbf71",
                width=1, stipple="gray12")
            vein = self.canvas.create_line(0, 0, 0, 0, fill="#2fbf71",
                                           width=1, smooth=True)
            self.surfaces.append((template, item, "#178a4c", "#2fbf71"))
            self.mesh.append((template, vein, "#2fbf71", ("v", 0.0)))
        # Sepals under the bud
        for i in range(5):
            template = Particle(
                kind="sepal", text="", phi=i * math.tau / 5 + 0.3,
                length=0.40, width=0.16, base_r=0.16, base_y=-0.04,
                bud_angle=0.50, bloom_angle=1.70, phase=i * 1.3)
            template.cos_phi = math.cos(template.phi)
            template.sin_phi = math.sin(template.phi)
            item = self.canvas.create_polygon(
                0, 0, 0, 0, 0, 0, fill="", outline="#0a4527",
                width=1)
            self.surfaces.append((template, item, "#030305", "#0a4527"))
    def _build_petal_surfaces(self):
        # Petal bodies + wireframe mesh, outermost layer first
        for layer_no, (petals, _count, length, width, base_r, base_y,
                       bud, bloom_angle) in enumerate(PETAL_LAYERS):
            offset = layer_no * 0.55
            for petal in range(petals):
                phi = offset + petal * math.tau / petals
                jitter = random.Random(9000 + layer_no * 100 + petal)
                template = Particle(
                    kind="petal", text="", phi=phi,
                    length=length * jitter.uniform(0.88, 1.12),
                    width=width, base_r=base_r, base_y=base_y,
                    bud_angle=bud + jitter.uniform(-0.06, 0.06),
                    bloom_angle=bloom_angle + jitter.uniform(-0.12, 0.12),
                    phase=petal * 2.39996 + layer_no)
                template.cos_phi = math.cos(phi)
                template.sin_phi = math.sin(phi)
                item = self.canvas.create_polygon(
                    0, 0, 0, 0, 0, 0, fill=PETAL_FILLS[layer_no],
                    outline=PETAL_OUTLINES[layer_no], width=1,
                    stipple="gray25")
                self.surfaces.append(
                    (template, item, PETAL_FILLS[layer_no],
                     PETAL_OUTLINES[layer_no]))
                mesh_colour = PETAL_OUTLINES[layer_no]
                for fixed_v in (-0.66, -0.33, 0.0, 0.33, 0.66):
                    line = self.canvas.create_line(
                        0, 0, 0, 0, fill=mesh_colour, width=1,
                        smooth=True)
                    self.mesh.append((template, line, mesh_colour,
                                      ("v", fixed_v)))
                pass
        self.dome_patches = []
        band_colours = ["#ea84ab", "#d8558a", "#bd3568", "#9c1e50"]
        theta_bands = [(0.0, 0.45), (0.45, 0.90), (0.90, 1.35),
                       (1.35, 1.92)]
        for band, (theta0, theta1) in enumerate(theta_bands):
            for sector in range(24):
                phi0 = sector * math.tau / 24
                phi1 = (sector + 1) * math.tau / 24
                item = self.canvas.create_polygon(
                    0, 0, 0, 0, 0, 0, fill=band_colours[band],
                    outline="", stipple="gray75", state="hidden")
                self.dome_patches.append(
                    (item, theta0, theta1, phi0, phi1, band_colours[band]))
        self._dome_dummy = Particle(kind="petal", text="", phase=0.7)
        self.dome_lines = []
        for sector in range(24):
            item = self.canvas.create_line(
                0, 0, 0, 0, fill="#d8558a", width=1, smooth=True,
                state="hidden")
            self.dome_lines.append((item, "phi", sector * math.tau / 24))
        for theta in (0.3, 0.6, 0.9, 1.2, 1.5, 1.8):
            item = self.canvas.create_line(
                0, 0, 0, 0, fill="#bd3568", width=1, smooth=True,
                state="hidden")
            self.dome_lines.append((item, "theta", theta))
        self.centre_dome = self.canvas.create_oval(
            0, 0, 0, 0, fill="#bd3568", outline="", state="hidden",
            stipple="gray25")
        # Spiral heart of the rose + the green centre dot from the video
        self.spiral = self.canvas.create_line(
            0, 0, 0, 0, fill="#fbb6ce", width=2, smooth=True,
            state="hidden")
        self.centre_dot = self.canvas.create_oval(
            0, 0, 0, 0, fill="#5fe39a", outline="", state="hidden")

    def _build_particles(self, kinds):
        for p in self.particles:
            if p.kind not in kinds:
                continue
            family = self.fonts.family_for(p.text)
            p.item = self.canvas.create_text(
                -200, -200, text=p.text, anchor="center",
                font=(family, -int(p.size)), fill="#ff93bc")
            p.last_font = (family, int(p.size))
    def _build_foreground(self):
        self.streaks = [self.canvas.create_line(0, 0, 0, 0, fill="#e7548c",
                                                width=1)
                        for _ in range(420)]
        # Dimmer used during the petal close-up, hero phrases above it.
        self.dimmer = self._rect(0, SCENE_TOP, WIDTH, SCENE_BOTTOM,
                                 "#000000")
        self.canvas.itemconfig(self.dimmer, stipple="gray50",
                               state="hidden")
        self.heroes = []
        for text, x, y, size, angle, colour in HERO_PHRASES:
            item = self.canvas.create_text(
                x, y, text=text, anchor="center", angle=angle,
                font=(self.fonts.family_for(text), -size), fill=colour,
                state="hidden")
            self.heroes.append((item, x, y, colour))
        quote_font = (self.fonts.serif(), 16, "italic")
        self.quote1 = self._text(WIDTH / 2, 572,
                                 "Love has no language, yet every",
                                 quote_font, "#030305", anchor="center")
        self.quote2 = self._text(WIDTH / 2, 598,
                                 "language knows how to express it.",
                                 quote_font, "#030305", anchor="center")

    def _build_overlays(self):
        """Window chrome, counters, caption and the code editor.

        Drawn after the particles so stray sentences slide underneath.
        """
        sans, mono = self.fonts.sans(), self.fonts.mono()
        # Top bar
        self._rect(0, 0, WIDTH, SCENE_TOP, "#0b0d12")
        for i, colour in enumerate(("#ff5f57", "#febc2e", "#28c840")):
            x = 20 + i * 18
            self.canvas.create_oval(x - 5, 11, x + 5, 21, fill=colour,
                                    outline="")
        self._text(WIDTH / 2, 16, "Language_of_Love  —  Python · turtle",
                   (sans, 10), "#9aa3b2", anchor="center")
        self._text(WIDTH - 14, 16, "app.py", (mono, 9), "#5b6472",
                   anchor="e")
        # Counters
        self._text(20, 48, "sentences", (sans, 10), "#8b93a3")
        self.count_item = self._text(20, 62, "0", (sans, 20, "bold"),
                                     "#ffffff")
        self._text(20, 100, "languages", (sans, 10), "#8b93a3")
        self._text(20, 114, "117", (sans, 15, "bold"), "#ffffff")
        self._text(54, 118, "/ 117", (sans, 10), "#5b6472")
        # Phase strip
        self._rect(0, 618, WIDTH, 645, "#030305")
        self.phase_dots, self.phase_labels = {}, {}
        x = 92
        for name in ("bud", "stem", "bloom", "quote"):
            dot = self.canvas.create_oval(x - 4, 627, x + 4, 635,
                                          fill="#3a3f4a", outline="")
            label = self._text(x + 9, 631, name, (sans, 10), "#5b6472",
                               anchor="w")
            self.phase_dots[name] = dot
            self.phase_labels[name] = label
            x += 82
        self.time_item = self._text(WIDTH - 16, 631, "00:00", (mono, 10),
                                    "#8b93a3", anchor="e")
        # Caption
        self._rect(0, 645, WIDTH, 722, "#030305")
        self._text(WIDTH / 2, 666,
                   "pov: i wrote “i love you” 22,000 times...",
                   (sans, 17, "bold"), "#ffffff", anchor="center")
        self._text(WIDTH / 2, 692, "in 117 languages",
                   (sans, 17, "bold"), "#ffffff", anchor="center")
        # Code editor
        self._rect(0, 722, WIDTH, HEIGHT, "#0b0d12")
        self._rect(0, 722, WIDTH, 723, "#1c2029")
        tabs = [("languageData.json", True), ("petalCoordinates.py", False),
                ("wordShaders.py", False)]
        x = 12
        for name, active in tabs:
            w = 12 + len(name) * 6.2
            if active:
                self._rect(x - 6, 730, x + w, 754, "#161a23")
            self._text(x, 742, name, (mono, 10),
                       "#e6edf3" if active else "#6b7484", anchor="w")
            x += w + 18
        self.code_rows = []
        for row in range(11):
            y = 770 + row * 16
            num = self._text(34, y, "", (mono, 9), "#454e5e", anchor="e")
            parts = [self._text(46, y, "", (mono, 9), colour, anchor="w")
                     for colour in ("#8be9c9", "#f2c6d8", "#8be9c9",
                                    "#d7f9e3", "#8b93a3")]
            self.code_rows.append((num, parts))
        self._rect(0, HEIGHT - 24, WIDTH, HEIGHT, "#0e2a1a")
        self.status_item = self._text(
            14, HEIGHT - 12, "● Live JSON   UTF-8   Ln 1, Col 1",
            (mono, 9), "#7ee2ae", anchor="w")
        self._text(WIDTH - 14, HEIGHT - 12, "SPACE pause · R restart",
                   (mono, 9), "#4d7a61", anchor="e")
        self.replay_item = self._text(
            WIDTH / 2, 612, "press R to replay", (sans, 11), "#030305",
            anchor="center")

    def _bind_keys(self):
        self.screen.listen()
        self.screen.onkey(self.toggle_pause, "space")
        self.screen.onkey(self.restart, "r")
        self.screen.onkey(lambda: self.seek(-1.0), "Left")
        self.screen.onkey(lambda: self.seek(1.0), "Right")
        self.screen.onkey(self.toggle_fullscreen, "f")
        self.screen.onkey(self.save_frame, "s")
        self.screen.onkey(self.quit, "Escape")

    # -- controls --------------------------------------------------------

    def now(self):
        if self.playing:
            return min(DURATION, self.offset
                       + time.monotonic() - self.resumed_at)
        return self.offset

    def toggle_pause(self):
        if self.playing:
            self.offset = self.now()
            self.playing = False
        else:
            if self.offset >= DURATION:
                self.offset = 0.0
            self.resumed_at = time.monotonic()
            self.playing = True

    def restart(self):
        self.offset = 0.0
        self.resumed_at = time.monotonic()
        self.playing = True
        self.render(0.0)

    def seek(self, delta):
        self.offset = clamp(self.now() + delta, 0.0, DURATION)
        self.resumed_at = time.monotonic()
        self.render(self.offset)

    def toggle_fullscreen(self):
        state = bool(self.root.attributes("-fullscreen"))
        self.root.attributes("-fullscreen", not state)

    def save_frame(self):
        name = "language_of_love_%05.2fs.eps" % self.now()
        self.canvas.postscript(file=name, colormode="color")
        print("Saved", name)

    def quit(self):
        self.root.destroy()

    # -- rendering -------------------------------------------------------

    def render(self, t):
        self.frame += 1
        count = sentences_at(t)
        progress = count / TOTAL_SENTENCES
        bloom = bloom_at(t)
        az, el, scale, cy, focus_y = interp_keys(CAMERA_KEYS, t)
        az, el = math.radians(az), math.radians(el)
        cos_az, sin_az = math.cos(az), math.sin(az)
        cos_el, sin_el = math.cos(el), math.sin(el)
        cx = WIDTH / 2
        fade_in = smoothstep(t / 0.6)
        zoom = scale / 124.0

        # Glows follow the flower.
        rx, ry = 120 + 95 * bloom, 150 + 40 * bloom
        self.canvas.coords(self.glow_flower, cx - rx, cy - ry - 60,
                           cx + rx, cy + ry - 60)
        self.canvas.coords(self.glow_stem, cx - 62, cy + 40,
                           cx + 62, cy + 300)
        if self.frame % 6 == 0:
            for i, star in enumerate(self.stars):
                if (i + self.frame // 6) % 5 == 0:
                    self.canvas.itemconfig(
                        star, fill="#6b7280" if (i % 2) else "#2c3038")

        self._render_surfaces(t, bloom, progress, az, cos_az, sin_az,
                              cos_el, sin_el, scale, cy, focus_y)

        streak_no = 0
        for index, p in enumerate(self.particles):
            tx, ty, tz = particle_target(p, bloom)
            appear = smoothstep((progress - p.threshold) / 0.09)
            if appear <= 0.0:
                x = p.scatter[0] + 0.06 * math.sin(t * 1.7 + p.phase)
                y = p.scatter[1] + 0.04 * math.cos(t * 1.3 + p.phase)
                z = p.scatter[2]
                alpha = 0.16 * fade_in
            else:
                f = ease_out_cubic(appear)
                swirl = math.sin(f * math.pi) * 0.35
                x = lerp(p.scatter[0], tx, f) + swirl * math.cos(p.phase)
                y = lerp(p.scatter[1], ty, f) + swirl * 0.4
                z = lerp(p.scatter[2], tz, f)
                alpha = (0.25 + 0.75 * f) * fade_in
            if p.kind == "centre":
                alpha *= smoothstep((bloom - 0.15) / 0.5)

            # Orbit camera: rotate around Y, then tilt for elevation.
            x1 = x * cos_az + z * sin_az
            z1 = -x * sin_az + z * cos_az
            y_rel = y - focus_y
            y2 = y_rel * cos_el - z1 * sin_el
            depth = y_rel * sin_el + z1 * cos_el
            persp = 7.0 / max(2.5, 7.0 - depth)
            sx = cx + x1 * scale * persp
            sy = cy - y2 * scale * persp

            if sx < -110 or sx > WIDTH + 110 or sy < 18 or sy > 660 \
                    or alpha < 0.03:
                if p.last_state != "hidden":
                    self.canvas.itemconfig(p.item, state="hidden")
                    p.last_state = "hidden"
                continue
            if p.last_state != "normal":
                self.canvas.itemconfig(p.item, state="normal")
                p.last_state = "normal"
            self.canvas.coords(p.item, sx, sy)

            palette = PINK if p.kind in ("petal", "centre") else GREEN
            shade = p.colour if appear > 0 else 1
            if depth < -0.7:
                shade -= 2
            elif depth > 0.7:
                shade += 1
            if alpha < 0.35:
                shade -= 3
            elif alpha < 0.65:
                shade -= 1
            fill = palette[max(0, min(len(palette) - 1, shade))]
            if fill != p.last_fill and (self.frame + index) % 2 == 0:
                self.canvas.itemconfig(p.item, fill=fill)
                p.last_fill = fill

            size = int(max(5, min(15, round(p.size * persp * zoom))))
            if size != p.last_font[1] and (self.frame + index) % 3 == 0:
                family = p.last_font[0]
                self.canvas.itemconfig(p.item, font=(family, -size))
                p.last_font = (family, size)

            # Horizontal streaks while sentences are still flying in.
            if appear < 1.0 and streak_no < len(self.streaks) \
                    and index % 4 == 0:
                item = self.streaks[streak_no]
                streak_no += 1
                tail = 90 * (1 - appear) * (1 - progress * 0.6)
                self.canvas.coords(item, sx - tail, sy, sx, sy)
                self.canvas.itemconfig(
                    item, fill=fill, state="normal")
        for item in self.streaks[streak_no:self._streaks_shown]:
            self.canvas.itemconfig(item, state="hidden")
        self._streaks_shown = streak_no

        self._render_heroes(t)
        self._render_quote(t)
        self._render_ui(t, count)
        self.screen.update()

    def _project(self, x, y, z, cos_az, sin_az, cos_el, sin_el,
                 scale, cy, focus_y):
        x1 = x * cos_az + z * sin_az
        z1 = -x * sin_az + z * cos_az
        y_rel = y - focus_y
        y2 = y_rel * cos_el - z1 * sin_el
        depth = y_rel * sin_el + z1 * cos_el
        persp = 7.0 / max(2.5, 7.0 - depth)
        return (WIDTH / 2 + x1 * scale * persp,
                cy - y2 * scale * persp)

    def _surface_point(self, template, u, v, bloom, camera):
        template.u, template.v = u, v
        if template.kind in ("petal", "sepal"):
            template.half_w = (template.width * 0.62
                               * math.sin(math.pi * (0.08 + 0.84 * u))
                               ** 0.55)
        elif template.kind == "leaf":
            template.half_w = template.length * 0.24 * math.sin(
                math.pi * clamp(u, 0.02, 0.98)) ** 0.8
        x, y, z = particle_target(template, bloom)
        return self._project(x, y, z, *camera)

    def _render_surfaces(self, t, bloom, progress, az, cos_az, sin_az,
                         cos_el, sin_el, scale, cy, focus_y):
        camera = (cos_az, sin_az, cos_el, sin_el, scale, cy, focus_y)
        formation = smoothstep((progress - 0.04) / 0.55)
        bucket = int(formation * 20)
        recolour = bucket != self._formation_bucket
        if recolour:
            self._formation_bucket = bucket

        # Stem backbone follows its curve
        stem_points, highlight_points = [], []
        for i in range(13):
            y = lerp(-1.95, -0.05, i / 12)
            curve = 0.08 * math.sin((y + 1.95) * 1.2) - 0.04
            stem_points.extend(self._project(curve, y, 0, *camera))
            highlight_points.extend(
                self._project(curve + 0.035, y, 0.02, *camera))
        self.canvas.coords(self.stem_line, *stem_points)
        self.canvas.coords(self.stem_highlight, *highlight_points)
        if recolour:
            self.canvas.itemconfig(
                self.stem_line, width=max(2, int(scale / 34)),
                fill=mix_colour("#030305", "#0e5c34", formation))
            self.canvas.itemconfig(
                self.stem_highlight,
                fill=mix_colour("#030305", "#5fe39a", formation))

        u_steps = (0.0, 0.25, 0.5, 0.75, 0.92, 1.0)
        for surf_index, (template, item, fill, outline) in \
                enumerate(self.surfaces):
            points = []
            for u in u_steps:
                points.extend(self._surface_point(template, u, 1.0,
                                                  bloom, camera))
            for tip_u, tip_v in ((1.0, 0.62), (1.01, 0.0), (1.0, -0.62)):
                points.extend(self._surface_point(template, tip_u, tip_v,
                                                  bloom, camera))
            for u in reversed(u_steps):
                points.extend(self._surface_point(template, u, -1.0,
                                                  bloom, camera))
            self.canvas.coords(item, *points)
            if recolour or (self.frame + surf_index) % 6 == 0:
                depth = math.sin(template.phi - az) * 0.5 + 0.5
                shade = formation * (0.45 + 0.55 * depth) * (1 - bloom * 0.82)
                self.canvas.itemconfig(
                    item,
                    fill=mix_colour("#030305", fill, shade),
                    outline=mix_colour("#030305", outline, shade))

        # Fine wireframe mesh over the petals and leaves
        v_steps = (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)
        for index, (template, item, colour, fixed) in enumerate(self.mesh):
            if (self.frame + index) % 3 != 0 and self.frame > 2:
                continue        # half the mesh per frame is plenty
            points = []
            if fixed[0] == "v":
                for u in u_steps:
                    points.extend(self._surface_point(
                        template, u, fixed[1], bloom, camera))
            else:
                for v in v_steps:
                    points.extend(self._surface_point(
                        template, fixed[1], v, bloom, camera))
            self.canvas.coords(item, *points)
            if recolour:
                self.canvas.itemconfig(
                    item, fill=mix_colour("#030305", colour,
                                          formation * 0.65 * (1 - bloom * 0.75)))

        # Stippled dome patches fill the rose head under the sentences
        if bloom > 0.05:
            dummy = self._dome_dummy
            for index, (item, theta0, theta1, phi0, phi1, colour) in \
                    enumerate(self.dome_patches):
                points = []
                for theta, phi in ((theta0, phi0), (theta0, phi1),
                                   (theta1, phi1), (theta1, phi0)):
                    dummy.dome_theta, dummy.dome_phi = theta, phi
                    points.extend(self._project(*dome_target(dummy),
                                                *camera))
                self.canvas.coords(item, *points)
                if recolour or (self.frame + index) % 6 == 0:
                    depth = math.sin((phi0 + phi1) / 2 - az) * 0.5 + 0.5
                    shade = formation * bloom * (0.32 + 0.68 * depth)
                    self.canvas.itemconfig(
                        item, state="normal",
                        fill=mix_colour("#030305", colour, shade))
            for item, kind, fixed in self.dome_lines:
                points = []
                if kind == "phi":
                    for i in range(15):
                        dummy.dome_theta = i / 14 * 1.92
                        dummy.dome_phi = fixed
                        points.extend(self._project(
                            *dome_target(dummy), *camera))
                    depth = math.sin(fixed - az) * 0.5 + 0.5
                    colour = mix_colour("#030305", "#ea84ab",
                                        formation * bloom
                                        * (0.25 + 0.75 * depth))
                else:
                    for i in range(37):
                        dummy.dome_theta = fixed
                        dummy.dome_phi = i / 36 * math.tau
                        points.extend(self._project(
                            *dome_target(dummy), *camera))
                    colour = mix_colour("#030305", "#d8558a",
                                        formation * bloom * 0.8)
                self.canvas.coords(item, *points)
                if recolour or self.frame % 6 == 0:
                    self.canvas.itemconfig(item, state="normal",
                                           fill=colour)
        elif self.frame <= 2:
            for item, *_ in self.dome_patches:
                self.canvas.itemconfig(item, state="hidden")
            for item, *_ in self.dome_lines:
                self.canvas.itemconfig(item, state="hidden")

        if False:
            dome_x, dome_y = self._project(0, 0.18, 0, *camera)
            rx, ry = scale * 0.62, scale * 0.44
            self.canvas.coords(self.centre_dome, dome_x - rx, dome_y - ry,
                               dome_x + rx, dome_y + ry)
            self.canvas.itemconfig(
                self.centre_dome, state="normal",
                fill=mix_colour("#030305", "#bd3568", formation))
        else:
            self.canvas.itemconfig(self.centre_dome, state="hidden")

        # Spiral heart + green centre dot once the rose opens
        if bloom > 0.25:
            points = []
            for i in range(41):
                f = i / 40
                angle = f * math.tau * 2.2 + bloom * 0.5
                r = 0.02 + 0.20 * f * (0.35 + 0.65 * bloom)
                y = 1.14 - 0.10 * f
                points.extend(self._project(r * math.cos(angle), y,
                                            r * math.sin(angle), *camera))
            self.canvas.coords(self.spiral, *points)
            self.canvas.itemconfig(self.spiral, state="normal")
        else:
            self.canvas.itemconfig(self.spiral, state="hidden")
        if bloom > 0.6 and t < 17:
            cx, cy_dot = self._project(0, 1.02, 0, *camera)
            r = 3 + 3 * bloom
            self.canvas.coords(self.centre_dot, cx - r, cy_dot - r,
                               cx + r, cy_dot + r)
            self.canvas.itemconfig(self.centre_dot, state="normal")
        else:
            self.canvas.itemconfig(self.centre_dot, state="hidden")

    def _render_heroes(self, t):
        envelope = smoothstep((t - 10.6) / 0.9) \
            * (1 - smoothstep((t - 13.9) / 0.9))
        if envelope <= 0.01:
            if getattr(self, "_heroes_on", False):
                self.canvas.itemconfig(self.dimmer, state="hidden")
                for item, *_ in self.heroes:
                    self.canvas.itemconfig(item, state="hidden")
                self._heroes_on = False
            return
        self._heroes_on = True
        self.canvas.itemconfig(self.dimmer, state="normal")
        drift = (t - 10.6) / 4.2
        for i, (item, x, y, colour) in enumerate(self.heroes):
            zoom = 0.92 + 0.22 * drift
            sx = WIDTH / 2 + (x - WIDTH / 2) * zoom
            sy = 340 + (y - 340) * zoom - 14 * drift
            self.canvas.coords(item, sx, sy)
            self.canvas.itemconfig(
                item, state="normal",
                fill=mix_colour("#030305", colour, envelope))

    def _render_quote(self, t):
        f = smoothstep((t - 23.4) / 1.0)
        state = "normal" if f > 0 else "hidden"
        colour = mix_colour("#030305", "#f5f7fa", f)
        self.canvas.itemconfig(self.quote1, fill=colour, state=state)
        self.canvas.itemconfig(self.quote2, fill=colour, state=state)
        self.canvas.itemconfig(
            self.replay_item, fill="#8b93a3",
            state="normal" if t >= DURATION else "hidden")

    def _render_ui(self, t, count):
        if count != self._last_count:
            self._last_count = count
            self.canvas.itemconfig(self.count_item,
                                   text="{:,}".format(count))
            # The "/ 22,186" sits right after the number.
            if not hasattr(self, "_count_font"):
                self._count_font = tkfont.Font(
                    family=self.fonts.sans(), size=-20, weight="bold")
            width = self._count_font.measure("{:,}".format(count))
            if not hasattr(self, "count_total"):
                self.count_total = self._text(
                    0, 74, "/ 22,186", (self.fonts.sans(), 11), "#5b6472")
            self.canvas.coords(self.count_total, 26 + width, 70)

        second = int(t)
        if second != self._last_second:
            self._last_second = second
            self.canvas.itemconfig(
                self.time_item,
                text="00:%02d" % second)

        if t < 5.2:
            phase = "bud"
        elif 14.8 <= t < 16.8:
            phase = "stem"
        elif t < 23.2:
            phase = "bloom"
        else:
            phase = "quote"
        if phase != self._last_phase:
            self._last_phase = phase
            for name, dot in self.phase_dots.items():
                active = name == phase
                self.canvas.itemconfig(
                    dot, fill="#ff6fa5" if active else "#3a3f4a")
                self.canvas.itemconfig(
                    self.phase_labels[name],
                    fill="#ffffff" if active else "#5b6472")

        self._render_code(t, count)

    def _measure(self, family, text):
        key = (family, text)
        width = self._measure_cache.get(key)
        if width is None:
            font = self._font_cache.get(family)
            if font is None:
                font = tkfont.Font(family=family, size=-9)
                self._font_cache[family] = font
            width = font.measure(text)
            self._measure_cache[key] = width
        return width

    def _render_code(self, t, count):
        # Scroll through the 117 JSON entries over the whole video.
        scroll = interp_keys(
            [(0.0, 0), (5.0, 40), (9.0, 80), (12.0, 98), (15.0, 108),
             (18.0, 112), (DURATION, TOTAL_LANGUAGES)], t)[0]
        first = int(scroll)
        if first == self._last_code_line:
            return
        self._last_code_line = first
        mono = self.fonts.mono()
        for row, (num, parts) in enumerate(self.code_rows):
            index = first + row
            y = 770 + row * 16
            self.canvas.itemconfig(num, text=str(index + 2))
            if index < TOTAL_LANGUAGES:
                language, phrase = LANGUAGES[index]
                segments = ['  { "language": ', '"%s"' % language,
                            ', "text": ', '"%s"' % phrase, " },"]
                families = [mono, self.fonts.family_for(language), mono,
                            self.fonts.family_for(phrase), mono]
            elif index == TOTAL_LANGUAGES:
                segments = ["  // 117 languages → 22,186 sentences",
                            "", "", "", ""]
                families = [mono] * 5
            elif index == TOTAL_LANGUAGES + 1:
                segments = ["  // → one flower 🌹", "", "", "", ""]
                families = [mono] * 5
            else:
                segments = [""] * 5
                families = [mono] * 5
            x = 46
            for item, segment, family in zip(parts, segments, families):
                self.canvas.itemconfig(item, text=segment,
                                       font=(family, -9))
                self.canvas.coords(item, x, y)
                x += self._measure(family, segment)
        self.canvas.itemconfig(
            self.status_item,
            text="● Live JSON   UTF-8   Ln %d, Col 1" % (first + 2))

    # -- main loop ---------------------------------------------------------

    def run(self):
        def tick():
            t = self.now()
            self.render(t)
            if t >= DURATION:
                self.playing = False
                self.offset = DURATION
            self.screen.ontimer(tick, 33)
        tick()
        self.screen.mainloop()


def self_test():
    assert len(LANGUAGES) == TOTAL_LANGUAGES, len(LANGUAGES)
    assert len({name for name, _ in LANGUAGES}) == TOTAL_LANGUAGES
    counts = [sentences_at(t / 10) for t in range(251)]
    assert counts == sorted(counts), "counter must never go backwards"
    assert counts[-1] == TOTAL_SENTENCES
    assert bloom_at(0) == 0.0 and bloom_at(DURATION) == 1.0
    particles = build_particles()
    kinds = {p.kind for p in particles}
    assert kinds == {"petal", "centre", "stem", "leaf", "sepal"}, kinds
    for p in particles[::37]:
        for bloom in (0.0, 0.5, 1.0):
            x, y, z = particle_target(p, bloom)
            assert all(math.isfinite(v) for v in (x, y, z))
    print("self-test OK: %d languages, %d visible sentences, "
          "counter ends at %s" % (len(LANGUAGES), len(particles),
                                  "{:,}".format(TOTAL_SENTENCES)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--density", type=float, default=1.0,
                        help="sentence density, e.g. 0.6 for slow PCs")
    parser.add_argument("--scale", type=float, default=None,
                        help="window scale (default: fit your screen)")
    parser.add_argument("--start-at", type=float, default=0.0,
                        help="start the animation at this second")
    parser.add_argument("--self-test", action="store_true",
                        help="check the data and maths, then exit")
    parser.add_argument("--render-frame", type=float, default=None,
                        metavar="SECONDS",
                        help="render one frame to an EPS file and exit")
    parser.add_argument("--output", default="language_of_love_frame.eps")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    app = LanguageOfLove(density=args.density, scale=args.scale,
                         start_at=clamp(args.start_at, 0, DURATION))
    if args.render_frame is not None:
        app.render(clamp(args.render_frame, 0, DURATION))
        app.canvas.postscript(file=args.output, colormode="color")
        print("Wrote", args.output)
        app.quit()
        return
    app.run()


if __name__ == "__main__":
    main()
