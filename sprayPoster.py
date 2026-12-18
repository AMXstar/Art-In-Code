import random
from pathlib import Path

import numpy as np
import pygame

from CHARS import CHARS

MAX_WIDTH, MAX_HEIGHT = 460, 595
FPS = 30
SPEED = 1.0
SCALE = 4
FONT_SIZE = 9

BG = (254, 252, 223)

pygame.init()

path = Path(__file__).parent / "images" / "sprayPoster.png"

image = pygame.image.load(str(path))

ratio = image.get_width() / image.get_height()

dw, dh = pygame.display.get_desktop_sizes()[0]

width = max(1, int(min(
    MAX_WIDTH,
    MAX_HEIGHT * ratio,
    dw * .85,
    dh * .78 * ratio
)))

height = round(width / ratio)

screen = pygame.display.set_mode((width, height))

pygame.display.set_caption("Anti Brain Rot | ASCII")

clock = pygame.time.Clock()

font = pygame.font.SysFont(
    "consolas", FONT_SIZE, bold=True
)

cw = font.size("M")[0]
ch = font.get_linesize()

cols = max(2, width * SCALE // cw)
rows = max(2, height * SCALE // ch)

canvas = pygame.Surface(
    (cols * cw, rows * ch)
)

small = pygame.transform.smoothscale(
    image, (cols, rows)
)

original = pygame.surfarray.array3d(small)

original = original.transpose(
    1, 0, 2
).astype(float)

cache = {}

rng = random.Random(67)


def glyph(char, color):

    key = char, color

    if key not in cache:

        cache[key] = font.render(
            char, True, color
        ).convert_alpha()

    return cache[key]


def prepare():

    background = []
    bottle = []
    text = []
    mist = []

    for y in range(rows):

        for x in range(cols):

            rgb = original[y, x]

            u = x / (cols - 1)
            v = y / (rows - 1)

            diff = np.linalg.norm(rgb - BG)

            lum = float(
                rgb @ np.array([.299, .587, .114])
            )

            sat = float(
                rgb.max() - rgb.min()
            )

            pos = (x * cw, y * ch)

            jitter = rng.uniform(-.025, .025)

            if diff < 22:

                background.append((
                    v + jitter,
                    glyph(".", (232, 229, 196)),
                    pos
                ))

                continue

            level = int(
                np.clip(diff / 200, 0, 1)
                * (len(CHARS) - 1)
            )

            if sat > 40:

                level = max(level, 5)

            if lum < 130:

                level = max(level, 7)

            color = np.clip(
                (rgb - lum) * 1.67 + lum,
                0,
                255
            )

            color = tuple(
                int(c) for c in color * .49
            )

            char = CHARS[level]

            in_label = (
                .27 < u < .76
                and .52 < v < .90
            )

            in_tag = (
                .53 < u < .75
                and .30 < v < .43
            )

            if lum < 130 and (in_label or in_tag):

                char = "@"

                color = (0,0,0)

                text.append((
                    v + jitter,
                    glyph(char, color),
                    pos
                ))

            elif u < .255 and v < .26:

                mist.append((
                    1 - u + jitter,
                    glyph(char, color),
                    pos
                ))

            else:

                bottle.append((
                    v + jitter,
                    glyph(char, color),
                    pos
                ))

    return [
        sorted(group, key=lambda item: item[0])

        for group in (
            background,
            bottle,
            text,
            mist
        )
    ]


groups = prepare()

stages = [
    (0, 1.2),
    (1.2, 7.3),
    (8.5, 2.0),
    (10.5, 2.5)
]

counts = [0] * len(groups)

canvas.fill(BG)


def draw(t):

    for i, (start, duration) in enumerate(stages):

        progress = max(
            0.0,
            min(1.0, (t - start) / duration)
        )

        end = int(
            len(groups[i]) * progress
        )

        items = [
            (surface, pos)

            for _, surface, pos
            in groups[i][counts[i]:end]
        ]

        if items:

            canvas.blits(
                items,
                doreturn=False
            )

        counts[i] = end

    scaled = pygame.transform.smoothscale(
        canvas,
        (width, height)
    )

    screen.blit(scaled, (0, 0))


t = 0.0

running = True
paused = False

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

                counts[:] = [0] * len(groups)

                canvas.fill(BG)

                paused = False

    if not paused:

        t += dt * SPEED

    draw(t)

    pygame.display.flip()

pygame.quit()