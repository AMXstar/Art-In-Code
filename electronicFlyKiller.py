import math
import random
from pathlib import Path
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

W, H = 735, 952
MAX_WIDTH, MAX_HEIGHT = 480, 625

COLS, CW, CH = 260, 5, 7
ROWS = round(COLS * CW * H / (CH * W))
SIZE = (COLS * CW, ROWS * CH)

FPS = 30
SPEED = 1.0

BG = "#fffce2"
WHITE = "#fff9df"
PURPLE = "#51429a"
ORANGE = "#ffae00"
BLUE = "#4b93bc"
PINK = "#e50978"
GREEN = "#a9cb43"
INK = "#382719"


def font_path(names):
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


ARABIC = font_path([
    "tahomabd.ttf",
    "arialbd.ttf",
    "NotoSansArabic-Bold.ttf",
    "DejaVuSans-Bold.ttf"
])

MONO = ImageFont.truetype(
    font_path([
        "consolab.ttf",
        "DejaVuSansMono-Bold.ttf"
    ]),
    8
)

RAQM = features.check("raqm")


def layer():
    return Image.new("RGBA", (W, H))


def text(d, value, box, size, color=WHITE):

    x1, y1, x2, y2 = box

    opts = {"direction": "rtl"} if RAQM else {}

    if not RAQM:

        import arabic_reshaper
        from bidi.algorithm import get_display

        value = get_display(
            arabic_reshaper.reshape(value)
        )

    while True:

        f = ImageFont.truetype(ARABIC, size)

        b = d.textbbox(
            (0, 0), value, font=f, **opts
        )

        if (
            b[2] - b[0] <= x2 - x1
            and b[3] - b[1] <= y2 - y1
        ) or size <= 8:

            break

        size -= 1

    d.text(
        (
            (x1 + x2 - b[0] - b[2]) / 2,
            (y1 + y2 - b[1] - b[3]) / 2
        ),
        value,
        font=f,
        fill=color,
        **opts
    )


def star(d, x, y, r, inner, n, fill, outline=INK):

    pts = []

    for i in range(n * 2):

        a = i * math.pi / n - math.pi / 2

        q = r if i % 2 == 0 else inner

        pts.append((
            x + q * math.cos(a),
            y + q * math.sin(a)
        ))

    d.polygon(
        pts,
        fill=fill,
        outline=outline,
        width=2
    )


def heart(d, x, y, s, fill, outline=None):

    pts = []

    for i in range(121):

        a = i * math.tau / 120

        px = 16 * math.sin(a)**3

        py = (
            13 * math.cos(a)
            - 5 * math.cos(2*a)
            - 2 * math.cos(3*a)
            - math.cos(4*a)
        )

        pts.append((
            x + px*s/32,
            y - py*s/32
        ))

    d.polygon(
        pts,
        fill=fill,
        outline=outline,
        width=2 if outline else 1
    )


def texture(im, seed, strength):

    a = np.array(im)

    rgb = a[:, :, :3].astype(np.float32)

    noise = np.random.default_rng(seed).normal(
        0, strength, (H, W, 1)
    )

    rgb += noise * (a[:, :, 3:4] > 0)

    a[:, :, :3] = np.clip(
        rgb, 0, 255
    ).astype(np.uint8)

    return Image.fromarray(a)


def make_art():

    bg = Image.new("RGBA", (W, H), BG)

    body = layer()
    d = ImageDraw.Draw(body)

    d.rounded_rectangle(
        (221, 216, 515, 870),
        36,
        fill=PURPLE
    )

    d.ellipse(
        (220, 841, 516, 885),
        fill=BLUE
    )

    d.ellipse(
        (220, 827, 516, 874),
        fill=PURPLE
    )

    d.pieslice(
        (238, 156, 507, 273),
        180,
        360,
        fill=GREEN
    )

    d.rectangle(
        (240, 202, 504, 217),
        fill=GREEN
    )

    d.rounded_rectangle(
        (230, 206, 515, 226),
        9,
        fill=BLUE
    )

    d.rounded_rectangle(
        (303, 146, 441, 164),
        8,
        fill="#f68b09"
    )

    for x in range(312, 441, 11):

        d.line(
            (x, 148, x, 163),
            fill="#ffd15a",
            width=2
        )

    d.rounded_rectangle(
        (336, 98, 409, 148),
        9,
        fill=PINK
    )

    d.ellipse(
        (330, 108, 346, 129),
        fill=WHITE
    )

    d.ellipse(
        (330, 114, 339, 124),
        fill=INK
    )

    body = texture(body, 5, 8)

    label = layer()
    d = ImageDraw.Draw(label)

    d.rounded_rectangle(
        (237, 222, 500, 597),
        36,
        fill=ORANGE
    )

    d.rectangle(
        (237, 222, 500, 262),
        fill=ORANGE
    )

    d.rounded_rectangle(
        (245, 226, 492, 589),
        30,
        outline="#ffd048",
        width=2
    )

    d.ellipse(
        (317, 251, 428, 360),
        fill=PINK,
        outline=INK,
        width=2
    )

    d.ellipse(
        (328, 262, 417, 349),
        fill=WHITE,
        outline=INK,
        width=2
    )

    d.ellipse(
        (361, 282, 375, 298),
        fill=INK
    )

    d.ellipse(
        (362, 294, 383, 326),
        fill=INK
    )

    d.ellipse(
        (344, 301, 370, 313),
        fill=INK
    )

    d.ellipse(
        (375, 300, 403, 317),
        fill=INK
    )

    for x, y in [
        (345, 279),
        (341, 298),
        (343, 326),
        (390, 278),
        (405, 296),
        (400, 333)
    ]:

        d.line(
            (371, 303, x, y),
            fill=INK,
            width=2
        )

    d.line(
        (336, 342, 411, 268),
        fill=INK,
        width=15
    )

    d.line(
        (336, 342, 411, 268),
        fill=PINK,
        width=11
    )

    d.ellipse(
        (398, 322, 469, 372),
        fill="#a6d94d",
        outline=INK,
        width=2
    )

    star(d, 293, 355, 26, 15, 7, "#ff9619")

    star(d, 283, 425, 19, 7, 4, WHITE)

    star(d, 455, 425, 19, 7, 4, WHITE)

    heart(
        d, 338, 594, 65,
        "#f594c8", INK
    )

    d.polygon(
        [
            (288, 619),
            (297, 614),
            (306, 619),
            (305, 629),
            (297, 637),
            (289, 629)
        ],
        outline=WHITE,
        width=2
    )

    d.line(
        (293, 625, 296, 629, 301, 621),
        fill=WHITE,
        width=2
    )

    heart(d, 375, 625, 21, WHITE)

    d.polygon(
        [
            (450, 610),
            (440, 626),
            (448, 626),
            (444, 640),
            (456, 621),
            (449, 621)
        ],
        fill=WHITE
    )

    d.polygon(
        [
            (300, 730),
            (344, 739),
            (342, 700),
            (378, 724),
            (396, 703),
            (404, 730),
            (418, 702),
            (429, 723),
            (455, 708),
            (451, 731),
            (495, 726),
            (466, 751),
            (486, 779),
            (434, 775),
            (407, 787),
            (387, 826),
            (369, 795),
            (315, 845),
            (327, 794),
            (283, 793),
            (321, 773)
        ],
        fill="#ff9408",
        outline=INK,
        width=2
    )

    for y, h in [
        (759, 3),
        (765, 2),
        (770, 5),
        (779, 3),
        (785, 2),
        (790, 4),
        (797, 3),
        (803, 6),
        (813, 2),
        (818, 5),
        (827, 3),
        (834, 7)
    ]:

        d.rectangle(
            (237, y, 273, y+h),
            fill=WHITE
        )

    d.ellipse(
        (409, 789, 471, 852),
        fill="#ffdf35",
        outline=INK,
        width=2
    )

    d.line(
        (434, 803, 430, 818),
        fill=INK,
        width=2
    )

    d.line(
        (452, 805, 449, 819),
        fill=INK,
        width=2
    )

    d.arc(
        (420, 807, 460, 840),
        10,
        165,
        fill=INK,
        width=2
    )

    d.polygon(
        [
            (453, 792),
            (468, 816),
            (457, 812)
        ],
        fill=WHITE,
        outline=INK
    )

    words = layer()
    d = ImageDraw.Draw(words)

    text(
        d, "فعال جداً",
        (403, 332, 464, 362),
        19, INK
    )

    text(
        d, "قوة",
        (278, 341, 308, 369),
        19, INK
    )

    text(
        d, "إبادة سريعة",
        (280, 378, 462, 407),
        25
    )

    text(
        d, "مبيد",
        (304, 409, 434, 452),
        58
    )

    text(
        d, "الذباب",
        (272, 455, 466, 503),
        64
    )

    text(
        d, "الإلكتروني",
        (254, 506, 484, 567),
        65
    )

    text(
        d, "100٪",
        (314, 580, 362, 600),
        19, INK
    )

    text(
        d, "حب",
        (322, 602, 354, 619),
        17, INK
    )

    for x, lines in [
        (297, ["يحافظ", "على", "المجتمع"]),
        (375, ["ينشر", "الحب", "بكثرة"]),
        (448, ["يقضي", "على", "الفتنة"])
    ]:

        for i, line in enumerate(lines):

            y = 642 + i * 18

            text(
                d, line,
                (x-35, y, x+35, y+18),
                20
            )

    text(
        d, "قل خيراً",
        (332, 734, 434, 759),
        26
    )

    text(
        d, "أو اصمت",
        (331, 761, 431, 789),
        25
    )

    text(
        d, "٣١٠ مل",
        (329, 832, 399, 854),
        23
    )

    mist = layer()
    d = ImageDraw.Draw(mist)

    d.polygon(
        [
            (0, 24),
            (333, 115),
            (333, 124),
            (0, 258)
        ],
        fill=BLUE
    )

    for y in (44, 86, 136, 192, 234):

        d.line(
            [
                (0, y),
                (110, y*.72+32),
                (220, (y+119)/2),
                (333, 119)
            ],
            fill="#d8eff3",
            width=2
        )

    return [
        bg,
        body,
        label,
        words,
        mist
    ]


@lru_cache(maxsize=8192)
def tile(rgb, stage):

    c = np.array(rgb, dtype=float)

    if stage == 0:

        base = c
        ink = c * .88
        char = "."

    else:

        base = c

        ink = (
            c * .48
            if c.mean() > 100
            else c * .22
        )

        if c.min() > 220:

            ink = c * .83

        char = (
            "#" if c.mean() < 150 else "+"
        )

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
            (CW-b[0]-b[2])/2,
            (CH-b[1]-b[3])/2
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

        ys, xs = np.nonzero(mask > 0)

        group = []

        for x, y in zip(xs, ys):

            rgb = tuple(
                int(v) for v in colors[y, x]
            )

            rank = (
                1-x/COLS
                if i == 4
                else y/ROWS
            )

            rank += rng.uniform(-.018, .018)

            group.append((
                rank,
                tile(rgb, i),
                (int(x)*CW, int(y)*CH)
            ))

        groups.append(
            sorted(group, key=lambda v: v[0])
        )

    return groups


STAGES = [
    (0, 2),
    (2, 6),
    (8, 5),
    (13, 5),
    (18, 2)
]


def advance(canvas, groups, counts, t):

    for i, (start, duration) in enumerate(STAGES):

        end = int(
            len(groups[i])
            * max(0, min(1, (t-start)/duration))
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
            MAX_HEIGHT*W/H,
            dw*.85,
            dh*.78*W/H
        ))
    )

    height = round(width*H/W)

    screen = pygame.display.set_mode(
        (width, height)
    )

    pygame.display.set_caption(
        "Electronic Fly Killer | ASCII"
    )

    clock = pygame.time.Clock()

    groups = prepare()

    canvas = Image.new(
        "RGB",
        SIZE,
        "#191610"
    )

    counts = [0] * len(groups)

    t = 0.0

    paused = False
    running = True

    while running:

        dt = min(
            clock.tick(FPS)/1000,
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

                    counts[:] = [0] * len(groups)

                    canvas.paste(
                        "#191610",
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