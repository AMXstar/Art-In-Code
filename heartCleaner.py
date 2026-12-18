import math
import random
from pathlib import Path
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

W, H = 736, 966
MAX_WIDTH, MAX_HEIGHT = 480, 630

COLS, CW, CH = 220, 5, 7
ROWS = round(COLS * CW * H / (CH * W))

SIZE = (COLS * CW, ROWS * CH)

FPS = 30
SPEED = 1.0

BG = "#e8ead9"
INK = "#000000"
PINK = "#ef78b4"
BLUE = "#448db8"
CREAM = "#fff0dc"


def find_font(names):
    roots = [
        "C:/Windows/Fonts",
        "/usr/share/fonts/truetype/noto",
        "/usr/share/fonts/truetype/dejavu"
    ]

    for name in names:
        for root in roots:
            p = Path(root) / name

            if p.is_file():
                return str(p)

    raise RuntimeError("Font not found")


ARABIC = find_font([
    "tahomabd.ttf",
    "arialbd.ttf",
    "NotoSansArabic-Bold.ttf",
    "DejaVuSans-Bold.ttf"
])

HEAVY = find_font([
    "tahomabd.ttf",
    "arialbd.ttf",
    "NotoSansArabic-Black.ttf",
    "DejaVuSans-Bold.ttf"
])

MONO = ImageFont.truetype(
    find_font([
        "consolab.ttf",
        "courbd.ttf",
        "DejaVuSansMono-Bold.ttf"
    ]),
    8
)

RAQM = features.check("raqm")


def layer():
    return Image.new("RGBA", (W, H))


def shape(d, start, commands, fill, outline=None, width=2):
    pts = [start]

    for cmd in commands:

        if len(cmd) == 2:
            pts.append(cmd)

        else:
            x, y = pts[-1]
            a, b, c, e, f, g = cmd

            for i in range(1, 33):

                t = i / 32
                s = 1 - t

                pts.append((
                    s**3*x
                    + 3*s*s*t*a
                    + 3*s*t*t*c
                    + t**3*f,

                    s**3*y
                    + 3*s*s*t*b
                    + 3*s*t*t*e
                    + t**3*g
                ))

    d.polygon(pts, fill=fill)

    if outline:

        d.line(
            pts + [pts[0]],
            fill=outline,
            width=width,
            joint="curve"
        )


def text(d, x, y, value, size,
         color=INK, limit=400, heavy=False):

    opts = {"direction": "rtl"} if RAQM else {}

    if not RAQM:

        import arabic_reshaper
        from bidi.algorithm import get_display

        value = get_display(
            arabic_reshaper.reshape(value)
        )

    while True:

        font = ImageFont.truetype(
            HEAVY if heavy else ARABIC,
            size
        )

        b = d.textbbox(
            (0, 0),
            value,
            font=font,
            **opts
        )

        if b[2] - b[0] <= limit or size <= 10:
            break

        size -= 1

    d.text(
        (
            x - (b[0] + b[2]) / 2,
            y - (b[1] + b[3]) / 2
        ),
        value,
        font=font,
        fill=color,
        **opts
    )


def star(d, x, y, r, color, n=4):

    pts = []

    for i in range(2*n):

        a = i * math.pi / n - math.pi / 2

        q = r if i % 2 == 0 else r * .38

        pts.append((
            x + q * math.cos(a),
            y + q * math.sin(a)
        ))

    d.polygon(
        pts,
        fill=color,
        outline="#604a2d",
        width=2
    )


def flower(d, x, y, r):

    for i in range(6):

        a = i * math.tau / 6

        pts = []

        for j in range(40):

            t = j * math.tau / 40

            u = r * (.55 + .48 * math.cos(t))

            v = r * .27 * math.sin(t)

            pts.append((
                x + u*math.cos(a) - v*math.sin(a),
                y + u*math.sin(a) + v*math.cos(a)
            ))

        d.polygon(
            pts,
            fill="#f582c6",
            outline="#743551",
            width=2
        )

    d.ellipse(
        (
            x - r*.32,
            y - r*.32,
            x + r*.32,
            y + r*.32
        ),
        fill="#ffdc39",
        outline="#76520b",
        width=2
    )


def leaf(d, x, y, angle, r=20):

    a = math.radians(angle)

    pts = []

    for i in range(40):

        t = i * math.tau / 40

        u = r * math.cos(t)
        v = r * .38 * math.sin(t)

        pts.append((
            x + u*math.cos(a) - v*math.sin(a),
            y + u*math.sin(a) + v*math.cos(a)
        ))

    d.polygon(
        pts,
        fill="#9bce45",
        outline="#406e20",
        width=2
    )

    d.line(
        (
            x - r*.7*math.cos(a),
            y - r*.7*math.sin(a),
            x + r*.7*math.cos(a),
            y + r*.7*math.sin(a)
        ),
        fill="#406e20",
        width=1
    )


def heart(d, x, y, s):

    shape(
        d,
        (x, y + s*.85),
        [
            (
                x-s*1.1, y+s*.05,
                x-s*.95, y-s*.8,
                x-s*.48, y-s*.65
            ),
            (
                x-s*.1, y-s*.78,
                x, y-s*.35,
                x, y-s*.18
            ),
            (
                x+s*.35, y-s*1.1,
                x+s*1.1, y-s*.7,
                x+s*.85, y
            ),
            (
                x+s*.7, y+s*.35,
                x+s*.2, y+s*.7,
                x, y+s*.85
            )
        ],
        "#f68aca",
        "#793b63"
    )


def shield(d, x, y):

    pts = [
        (x-41, y+10),
        (x-20, y+6),
        (x, y-8),
        (x+20, y+6),
        (x+41, y+10)
    ]

    shape(
        d,
        pts[0],
        pts[1:] + [
            (
                x+35, y+45,
                x+22, y+70,
                x, y+75
            ),
            (
                x-23, y+70,
                x-35, y+45,
                x-41, y+10
            )
        ],
        "#f17cc4",
        "#663b6b",
        2
    )

    shape(
        d,
        (x-33, y+16),
        [
            (x-15, y+12),
            (x, y+1),
            (x+15, y+12),
            (x+33, y+16),
            (
                x+26, y+46,
                x+16, y+61,
                x, y+66
            ),
            (
                x-17, y+61,
                x-26, y+46,
                x-33, y+16
            )
        ],
        "#389caa",
        "#fff0dc",
        2
    )


def make_art():

    bg = layer()

    d = ImageDraw.Draw(bg)

    d.rectangle(
        (0, 0, W, H),
        fill=BG
    )

    d.polygon(
        [
            (570, 836),
            (736, 851),
            (736, 891),
            (570, 910)
        ],
        fill="#d8d6ad"
    )

    body = layer()

    d = ImageDraw.Draw(body)

    shape(
        d,
        (82, 208),
        [
            (650, 208),
            (654, 265),
            (647, 282),
            (646, 790),
            (661, 841, 629, 902, 594, 908),
            (151, 908),
            (102, 908, 75, 871, 80, 805),
            (85, 790),
            (83, 283),
            (80, 271)
        ],
        BLUE
    )

    shape(
        d,
        (82, 208),
        [
            (82, 169, 82, 142, 105, 136),
            (246, 136),
            (269, 103, 282, 60, 307, 60),
            (558, 60),
            (607, 60, 615, 120, 650, 208)
        ],
        PINK
    )

    d.rounded_rectangle(
        (312, 94, 552, 173),
        radius=38,
        fill="#c45a99"
    )

    d.rounded_rectangle(
        (325, 94, 552, 172),
        radius=37,
        fill=BG
    )

    d.rounded_rectangle(
        (103, 57, 217, 121),
        radius=9,
        fill="#a9d345",
        outline="#628f22",
        width=2
    )

    for x in range(111, 216, 10):

        d.line(
            (x, 64, x, 115),
            fill="#578b20",
            width=2
        )

    d.rounded_rectangle(
        (98, 113, 221, 135),
        radius=4,
        fill="#f6c52b",
        outline="#c67e20",
        width=2
    )

    d.line(
        (85, 283, 649, 283),
        fill="#26577c",
        width=2
    )

    d.line(
        (84, 793, 645, 793),
        fill="#26577c",
        width=2
    )

    arr = np.array(body)

    rng = np.random.default_rng(67)

    mask = (
        (arr[:, :, 3] > 0)
        & (
            (
                (arr[:, :, 2] > arr[:, :, 0])
                & (arr[:, :, 0] < 160)
            )
            |
            (
                (arr[:, :, 0] > 200)
                & (arr[:, :, 1] < 160)
            )
        )
    )

    noise = rng.normal(0, 7, (H, W))

    rgb = arr[:, :, :3].astype(float)

    rgb[mask] += noise[mask, None]

    arr[:, :, :3] = np.clip(
        rgb, 0, 255
    ).astype(np.uint8)

    body = Image.fromarray(arr)

    label = layer()

    d = ImageDraw.Draw(label)

    d.rounded_rectangle(
        (156, 308, 572, 768),
        radius=15,
        fill=CREAM,
        outline="#bc9978",
        width=2
    )

    for x in range(251, 531, 29):

        d.pieslice(
            (x, 292, x+29, 325),
            0,
            180,
            fill="#f69a37",
            outline="#804515",
            width=1
        )

    shape(
        d,
        (156, 677),
        [
            (215, 667, 254, 727, 333, 730),
            (440, 740, 494, 659, 571, 666),
            (571, 751),
            (570, 763, 565, 768, 556, 768),
            (171, 768),
            (156, 766, 156, 759, 156, 751)
        ],
        "#ec269f",
        "#97216f"
    )

    heart(d, 206, 312, 42)

    heart(d, 213, 687, 22)

    star(
        d, 199, 368, 26,
        "#ffdf32", 7
    )

    for x, y, r in [
        (527, 295, 20),
        (548, 341, 18),
        (156, 561, 19),
        (187, 586, 19)
    ]:

        star(d, x, y, r, "#fffdf7")

    flower(d, 157, 462, 28)
    flower(d, 555, 429, 27)
    flower(d, 353, 746, 34)

    for x, y, a in [
        (261, 278, -65),
        (286, 284, -28),
        (570, 374, -45),
        (587, 412, -24),
        (163, 624, -12),
        (175, 649, -55),
        (411, 767, 32)
    ]:

        leaf(d, x, y, a, 18)

    d.ellipse(
        (524, 550, 619, 609),
        fill="#a3d843",
        outline="#577d24",
        width=2
    )

    d.ellipse(
        (548, 507, 601, 559),
        fill="#ffe13d",
        outline="#76530a",
        width=2
    )

    d.line(
        (562, 522, 568, 534),
        fill=INK,
        width=2
    )

    d.line(
        (580, 520, 585, 532),
        fill=INK,
        width=2
    )

    d.arc(
        (562, 521, 590, 548),
        5,
        155,
        fill=INK,
        width=2
    )

    for x in (258, 358, 459):

        shield(d, x, 570)

    words = layer()

    d = ImageDraw.Draw(words)

    text(
        d, 365, 405,
        "مطهر",
        105,
        INK,
        345,
        True
    )

    text(
        d, 355, 502,
        "القلوب",
        112,
        INK,
        360,
        True
    )

    text(
        d, 205, 308,
        "100٪",
        21,
        "#632e53",
        62
    )

    text(
        d, 211, 331,
        "حب",
        18,
        "#632e53",
        50
    )

    text(
        d, 198, 369,
        "قوة",
        17,
        INK,
        35
    )

    text(
        d, 571, 579,
        "فعال جداً",
        23,
        "#385c14",
        89
    )

    badges = [
        (
            258,
            [
                "٣ مرات",
                "أقوى من",
                "الصراخ"
            ]
        ),
        (
            358,
            [
                "أفضل",
                "تركيبة في",
                "العالم"
            ]
        ),
        (
            459,
            [
                "يقضي على",
                "٩٩٪ من",
                "السلبية"
            ]
        )
    ]

    for x, lines in badges:

        for i, line in enumerate(lines):

            text(
                d,
                x,
                592 + i*16,
                line,
                15,
                "#ffffff",
                65
            )

    description = [
        "يساعد على إزالة بقايا التعلق، آثار",
        "الكلام الجارح، والذكريات غير",
        "المرغوب فيها"
    ]

    for i, line in enumerate(description):

        text(
            d,
            355,
            665 + i*17,
            line,
            17,
            "#20170f",
            335
        )

    text(
        d, 503, 730,
        "5 لتر",
        53,
        "#ffffff",
        126,
        True
    )

    footer = [
        "مناسب للقلوب",
        "الحساسة، المتعبة،",
        "والمحتاجة إلى إعادة ضبط"
    ]

    for i, line in enumerate(footer):

        text(
            d,
            221,
            723 + i*13,
            line,
            12,
            "#ffffff",
            118
        )

    return [
        bg,
        body,
        label,
        words
    ]


@lru_cache(maxsize=8192)
def tile(rgb, index):

    c = np.array(rgb, dtype=float)

    if index == 0:

        base = c

        ink = c * .93

        char = "."

    else:

        base = c

        ink = c * .65

        if c.max() < 100:

            ink = c * .15

        if c.min() > 225:

            ink = c * .89

        char = "#" if c.mean() < 145 else "+"

    im = Image.new(
        "RGB",
        (CW, CH),
        tuple(base.astype(int))
    )

    d = ImageDraw.Draw(im)

    b = d.textbbox(
        (0, 0),
        char,
        font=MONO
    )

    d.text(
        (
            (CW-b[2]-b[0])/2,
            (CH-b[3]-b[1])/2
        ),
        char,
        font=MONO,
        fill=tuple(ink.astype(int))
    )

    return im


def prepare():

    composite = layer()

    groups = []

    rng = random.Random(67)

    for i, part in enumerate(make_art()):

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

        ys, xs = np.nonzero(mask > 12)

        group = []

        for x, y in zip(xs, ys):

            rgb = tuple(
                int(c) for c in colors[y, x]
            )

            rank = (
                y / ROWS
                + rng.uniform(-.035, .035)
            )

            group.append((
                rank,
                tile(rgb, i),
                (
                    int(x) * CW,
                    int(y) * CH
                )
            ))

        groups.append(
            sorted(
                group,
                key=lambda v: v[0]
            )
        )

    return groups


STAGES = [
    (0, 2),
    (2, 6),
    (8, 5),
    (13, 5)
]


def advance(canvas, groups, counts, t):

    for i, (start, duration) in enumerate(STAGES):

        p = max(
            0,
            min(1, (t-start)/duration)
        )

        end = int(
            len(groups[i]) * p
        )

        for _, im, pos in groups[i][counts[i]:end]:

            canvas.paste(im, pos)

        counts[i] = end


def main():

    import pygame

    pygame.init()

    dw, dh = pygame.display.get_desktop_sizes()[0]

    width = max(
        1,
        int(min(
            MAX_WIDTH,
            MAX_HEIGHT * W / H,
            dw * .85,
            dh * .78 * W / H
        ))
    )

    height = round(width * H / W)

    screen = pygame.display.set_mode(
        (width, height)
    )

    pygame.display.set_caption(
        "Heart Cleaner | ASCII"
    )

    clock = pygame.time.Clock()

    groups = prepare()

    canvas = Image.new(
        "RGB",
        SIZE,
        "#191913"
    )

    counts = [0] * 4

    t = 0.0

    paused = False
    running = True

    while running:

        dt = min(
            clock.tick(FPS) / 1000,
            .1
        )

        for e in pygame.event.get():

            if e.type == pygame.QUIT:

                running = False

            elif e.type == pygame.KEYDOWN:

                if e.key == pygame.K_ESCAPE:

                    running = False

                elif e.key == pygame.K_SPACE:

                    paused = not paused

                elif e.key == pygame.K_r:

                    t = 0.0

                    paused = False

                    counts[:] = [0] * 4

                    canvas.paste(
                        "#191913",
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
            pygame.image.frombytes(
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