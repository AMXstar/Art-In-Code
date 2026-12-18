import math
import random
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

W, H = 736, 952
MAX_WIDTH, MAX_HEIGHT = 480, 620

COLS = 260
CW, CH = 5, 7
ROWS = round(COLS * CW * H / (CH * W))

FPS = 30
SPEED = 1.0

CHARS = ".:;+=*#%@"

YELLOW = "#ffcf00"
CREAM = "#fff0d8"
BLACK = "#1e180e"
GREEN = "#006b42"


def find_font(names):
    roots = [
        Path("C:/Windows/Fonts"),
        Path("/usr/share/fonts/truetype/noto"),
        Path("/usr/share/fonts/truetype/dejavu")
    ]

    for name in names:
        for root in roots:
            p = root / name

            if p.is_file():
                return str(p)

    raise RuntimeError("Required font not found")


ARABIC = find_font([
    "NotoSansArabic-Bold.ttf",
    "tahomabd.ttf",
    "arialbd.ttf",
    "DejaVuSans-Bold.ttf"
])

MONO = find_font([
    "consolab.ttf",
    "DejaVuSansMono-Bold.ttf",
    "courbd.ttf"
])

MONO_FONT = ImageFont.truetype(MONO, 8)

RAQM = features.check("raqm")


def layer():
    return Image.new("RGBA", (W, H))


def path(draw, start, commands, fill, outline=None):
    pts = [start]

    for command in commands:

        if len(command) == 2:
            pts.append(command)

        else:
            x0, y0 = pts[-1]

            x1, y1, x2, y2, x3, y3 = command

            for i in range(1, 31):

                t = i / 30
                s = 1 - t

                pts.append((
                    s**3*x0
                    + 3*s*s*t*x1
                    + 3*s*t*t*x2
                    + t**3*x3,

                    s**3*y0
                    + 3*s*s*t*y1
                    + 3*s*t*t*y2
                    + t**3*y3
                ))

    draw.polygon(pts, fill=fill)

    if outline:
        draw.line(
            pts + [pts[0]],
            fill=outline,
            width=3,
            joint="curve"
        )


def star(draw, x, y, r, fill, outline="#644171", n=5):

    pts = []

    for i in range(n * 2):

        a = i * math.pi / n - math.pi / 2

        s = r if i % 2 == 0 else r * .43

        pts.append((
            x + s * math.cos(a),
            y + s * math.sin(a)
        ))

    draw.polygon(
        pts,
        fill=fill,
        outline=outline,
        width=2
    )


def text(draw, x, y, value, size, color=BLACK, max_width=None):

    font = ImageFont.truetype(ARABIC, size)

    options = {"direction": "rtl"} if RAQM else {}

    if not RAQM:

        import arabic_reshaper
        from bidi.algorithm import get_display

        value = get_display(
            arabic_reshaper.reshape(value)
        )

    box = draw.textbbox(
        (0, 0),
        value,
        font=font,
        **options
    )

    while max_width and box[2] - box[0] > max_width and size > 9:

        size -= 1

        font = ImageFont.truetype(ARABIC, size)

        box = draw.textbbox(
            (0, 0),
            value,
            font=font,
            **options
        )

    draw.text(
        (
            x - (box[2] + box[0]) / 2,
            y - (box[3] + box[1]) / 2
        ),
        value,
        font=font,
        fill=color,
        **options
    )


def make_art():

    bg = layer()

    d = ImageDraw.Draw(bg)

    d.rectangle(
        (0, 0, W, H),
        fill=YELLOW
    )

    d.polygon(
        [
            (538, 805),
            (736, 812),
            (736, 858),
            (535, 877)
        ],
        fill="#f4b700"
    )

    body = layer()

    d = ImageDraw.Draw(body)

    path(
        d,
        (162, 359),
        [
            (283, 318),
            (323, 320),
            (323, 275, 345, 252, 379, 252),
            (570, 252),
            (613, 252, 617, 283, 618, 365),
            (644, 395, 658, 420, 658, 460),
            (659, 813),
            (659, 850, 642, 870, 603, 870),
            (198, 870),
            (157, 870, 138, 849, 138, 812),
            (136, 455),
            (135, 418, 147, 386, 162, 359)
        ],
        "#f57c0c",
        "#d95a07"
    )

    d.rounded_rectangle(
        (365, 302, 562, 365),
        radius=29,
        fill=YELLOW
    )

    d.arc(
        (148, 379, 220, 548),
        110,
        260,
        fill="#ffad36",
        width=4
    )

    d.arc(
        (150, 770, 230, 856),
        85,
        175,
        fill="#ffb54a",
        width=3
    )

    for i in range(7):

        x = 390 + i * 23

        d.rounded_rectangle(
            (x, 243, x + 25, 306),
            radius=12,
            fill="#ef519c"
        )

        d.rounded_rectangle(
            (x + 3, 250, x + 8, 294),
            radius=3,
            fill="#ff93c3"
        )

    path(
        d,
        (35, 98),
        [
            (133, 137),
            (161, 158, 180, 192, 200, 224),
            (238, 283),
            (164, 318),
            (115, 190),
            (35, 141)
        ],
        "#4b91bc",
        "#34668f"
    )

    d.ellipse(
        (30, 98, 44, 141),
        fill="#145e90"
    )

    d.polygon(
        [
            (83, 118),
            (101, 126),
            (88, 169),
            (72, 162)
        ],
        fill="#9bc549"
    )

    d.polygon(
        [
            (119, 136),
            (142, 145),
            (120, 185),
            (102, 176)
        ],
        fill="#a8cc57"
    )

    d.polygon(
        [
            (145, 266),
            (218, 237),
            (232, 258),
            (154, 291)
        ],
        fill="#9bc549"
    )

    cap = [
        (139, 312),
        (151, 299),
        (251, 267),
        (270, 272),
        (291, 320),
        (156, 374)
    ]

    d.polygon(
        cap,
        fill="#6e558d",
        outline="#d9bf95",
        width=4
    )

    for i in range(10):

        x = 151 + i * 12
        y = 313 - i * 3.5

        d.line(
            (x, y, x + 17, y + 48),
            fill="#e5ce9d",
            width=2
        )

    d.line(
        (157, 373, 290, 322),
        fill="#e84a25",
        width=7
    )

    label = layer()

    d = ImageDraw.Draw(label)

    d.rounded_rectangle(
        (178, 438, 617, 825),
        radius=37,
        fill="#e9bd39"
    )

    path(
        d,
        (189, 540),
        [
            (190, 503, 323, 451, 413, 442),
            (540, 440),
            (599, 460, 613, 529, 613, 584),
            (613, 785),
            (613, 813, 597, 824, 569, 825),
            (215, 825),
            (195, 825, 189, 803, 189, 778)
        ],
        CREAM
    )

    d.ellipse(
        (215, 525, 585, 681),
        fill="#81b842",
        outline="#eff4bb",
        width=4
    )

    d.arc(
        (226, 535, 573, 670),
        185,
        355,
        fill="#e9efb7",
        width=2
    )

    d.rounded_rectangle(
        (496, 438, 590, 501),
        radius=15,
        fill="#518cb5"
    )

    d.rounded_rectangle(
        (177, 490, 192, 730),
        radius=7,
        fill="#e86caa",
        outline="#6b395e",
        width=2
    )

    for y in range(509, 720, 15):

        d.line(
            (179, y, 189, y),
            fill="#803052",
            width=2
        )

    for x, y, r in [
        (325, 490, 10),
        (359, 470, 11),
        (400, 467, 14),
        (440, 470, 11),
        (475, 490, 10)
    ]:

        star(
            d, x, y, r,
            "#8291d6"
        )

    for side in (-1, 1):

        x = 400 + side * 168

        path(
            d,
            (x, 652),
            [
                (
                    x + side * 27, 610,
                    x + side * 8, 579,
                    x - side * 2, 557
                ),
                (
                    x + side * 48, 605,
                    x + side * 42, 650,
                    x, 679
                ),
                (
                    x - side * 42, 716,
                    x - side * 94, 688,
                    x - side * 120, 680
                ),
                (
                    x - side * 57, 688,
                    x - side * 5, 678,
                    x, 652
                )
            ],
            "#f5aa20",
            "#e65c24"
        )

    for x in (305, 408, 510):

        d.polygon(
            [
                (x, 642),
                (x - 27, 686),
                (x + 27, 686)
            ],
            fill="#76539f"
        )

    d.rounded_rectangle(
        (309, 763, 491, 809),
        radius=2,
        fill="#f8d65c",
        outline="#58440c",
        width=2
    )

    d.ellipse(
        (559, 708, 643, 757),
        fill="#d92287"
    )

    d.ellipse(
        (586, 666, 635, 716),
        fill="#ffe34d",
        outline=BLACK,
        width=2
    )

    d.line(
        (601, 681, 604, 690),
        fill=BLACK,
        width=2
    )

    d.line(
        (618, 677, 621, 687),
        fill=BLACK,
        width=2
    )

    d.arc(
        (601, 682, 625, 703),
        15,
        165,
        fill=BLACK,
        width=2
    )

    star(
        d,
        192,
        765,
        35,
        "#fff8c9",
        BLACK,
        7
    )

    for x in (240, 262, 284):

        path(
            d,
            (x, 759),
            [
                (
                    x - 17, 784,
                    x - 4, 792,
                    x + 4, 786
                ),
                (
                    x + 14, 779,
                    x + 3, 765,
                    x, 759
                )
            ],
            "#3ab1cb",
            "#236577"
        )

    rng = random.Random(7)

    x = 518

    while x < 600:

        bar = rng.randint(2, 5)

        d.rectangle(
            (x, 773, x + bar, 810),
            fill=BLACK
        )

        x += bar + rng.randint(2, 4)

    d.polygon(
        [
            (252, 507),
            (266, 518),
            (288, 480),
            (300, 488),
            (269, 532),
            (246, 520)
        ],
        fill="#86bc42",
        outline="#396e3a",
        width=2
    )

    path(
        d,
        (208, 476),
        [
            (214, 452, 237, 475, 239, 472),
            (235, 450, 264, 445, 263, 477),
            (264, 495, 254, 511, 250, 524),
            (223, 513, 210, 499, 208, 476)
        ],
        "#f38fc8",
        "#843c6e"
    )

    words = layer()

    d = ImageDraw.Draw(words)

    text(
        d, 543, 455,
        "سريع",
        22,
        "#ffffff"
    )

    text(
        d, 543, 478,
        "الاشتعال",
        22,
        "#ffffff"
    )

    text(
        d, 400, 489,
        "مرخص من الهيئة",
        14
    )

    text(
        d, 400, 504,
        "الرسمية للإبداع والفنون",
        14
    )

    text(
        d, 400, 591,
        "وقود الإبداع",
        60,
        GREEN,
        338
    )

    for x, symbol in [
        (305, "×"),
        (408, "♥"),
        (510, "؟")
    ]:

        text(
            d, x, 672,
            symbol,
            26,
            "#ff89bf"
        )

    for x, a, b in [
        (305, "يقضي على", "الاستسلام"),
        (408, "يساعد في", "حب التعلم"),
        (510, "يزيد الفضول", "بنسبة 100٪")
    ]:

        text(
            d, x, 706,
            a,
            17,
            BLACK,
            105
        )

        text(
            d, x, 726,
            b,
            17,
            BLACK,
            105
        )

    text(
        d, 236, 488,
        "100٪",
        16,
        "#713456"
    )

    text(
        d, 192, 765,
        "قوة",
        18
    )

    text(
        d, 601, 733,
        "فعال جداً",
        18,
        "#fff4c8",
        76
    )

    text(
        d, 257, 803,
        "مليون لتر",
        19
    )

    text(
        d, 400, 780,
        "تحذير: كثرة استخدام وقود الإبداع",
        13,
        BLACK,
        175
    )

    text(
        d, 400, 795,
        "قد يعرضك للحرق الدماغي",
        13,
        BLACK,
        175
    )

    return [bg, body, label, words]


SIZE = (
    COLS * CW,
    ROWS * CH
)


@lru_cache(maxsize=4096)
def tile(rgb, background=False):

    c = np.array(rgb, dtype=float)

    lum = c @ np.array([
        .299, .587, .114
    ])

    if background:

        base = c
        ink = c * .87

        char = ":"

    else:

        base = c * .73 + 255 * .27

        ink = c * .60

        if lum < 85:

            base = c * .90 + 255 * .10

            ink = c * .15

        if lum > 225:

            ink = c * .86

        char = CHARS[
            min(
                8,
                max(
                    4,
                    int((1 - lum / 255) * 8 + 2)
                )
            )
        ]

    im = Image.new(
        "RGB",
        (CW, CH),
        tuple(base.astype(int))
    )

    d = ImageDraw.Draw(im)

    b = d.textbbox(
        (0, 0),
        char,
        font=MONO_FONT
    )

    d.text(
        (
            (CW - b[2] - b[0]) / 2,
            (CH - b[3] - b[1]) / 2
        ),
        char,
        font=MONO_FONT,
        fill=tuple(ink.astype(int))
    )

    return im


def prepare():

    art = make_art()

    composite = layer()

    groups = []

    rng = random.Random(67)

    for index, part in enumerate(art):

        composite = Image.alpha_composite(
            composite,
            part
        )

        mask = np.asarray(
            part.getchannel("A").resize(
                (COLS, ROWS),
                Image.Resampling.BOX
            )
        )

        colors = np.asarray(
            composite.convert("RGB").resize(
                (COLS, ROWS),
                Image.Resampling.BOX
            )
        )

        ys, xs = np.nonzero(mask > 20)

        group = []

        for x, y in zip(xs, ys):

            rgb = tuple(
                int(c)
                for c in colors[y, x]
            )

            if index == 3 and max(rgb) < 105:

                rgb = (0, 0, 0)

            rank = (
                y / ROWS
                + rng.uniform(-.05, .05)
            )

            group.append((
                rank,
                tile(rgb, index == 0),
                (
                    int(x) * CW,
                    int(y) * CH
                )
            ))

        groups.append(
            sorted(
                group,
                key=lambda p: p[0]
            )
        )

    return groups


STAGES = [
    (0, 2),
    (2, 7),
    (9, 5),
    (14, 5)
]


def advance(canvas, groups, counts, t):

    for i, (start, duration) in enumerate(STAGES):

        p = max(
            0,
            min(1, (t - start) / duration)
        )

        end = int(
            len(groups[i]) * p
        )

        for _, glyph, pos in groups[i][counts[i]:end]:

            canvas.paste(
                glyph,
                pos
            )

        counts[i] = end


def main():

    import pygame

    pygame.init()

    dw, dh = pygame.display.get_desktop_sizes()[0]

    width = int(min(
        MAX_WIDTH,
        MAX_HEIGHT * W / H,
        dw * .85,
        dh * .78 * W / H
    ))

    height = round(width * H / W)

    screen = pygame.display.set_mode(
        (width, height)
    )

    pygame.display.set_caption(
        "Creative Fuel | ASCII"
    )

    clock = pygame.time.Clock()

    groups = prepare()

    canvas = Image.new(
        "RGB",
        SIZE,
        "#221900"
    )

    counts = [0] * len(groups)

    t = 0.0
    paused = False
    running = True

    while running:

        dt = min(
            clock.tick(FPS) / 1000,
            .1
        )

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    running = False

                elif event.key == pygame.K_SPACE:

                    paused = not paused

                elif event.key == pygame.K_r:

                    t = 0.0

                    paused = False

                    counts[:] = [0] * len(groups)

                    canvas.paste(
                        "#221900",
                        (0, 0, *SIZE)
                    )

        if not paused:

            t += dt * SPEED

        advance(
            canvas,
            groups,
            counts,
            t
        )

        frame = canvas.resize(
            (width, height),
            Image.Resampling.LANCZOS
        )

        screen.blit(
            pygame.image.fromstring(
                frame.tobytes(),
                frame.size,
                "RGB"
            ),
            (0, 0)
        )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()