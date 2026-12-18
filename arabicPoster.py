import math

from pathlib import Path

import pygame

import numpy as np

FPS = 30
COLS = 180
FONT_SIZE = 10
SPEED = 0.65


BACKGROUND = (5, 0, 7)
CHARS = " .,:;irsXA253hMHGS#9B&@"

pygame.init()


font = pygame.font.SysFont(
    "consolas", FONT_SIZE, bold=True
)

CW = font.size("M")[0]

CH = font.get_linesize()

path = Path(__file__).parent / "images" / "arabicPoster.png"


if not path.exists():
    raise FileNotFoundError("arabicPoster.png not found")

image = pygame.image.load(str(path))

aspect = image.get_width() / image.get_height()

ROWS = max(2, round(COLS * CW / (aspect * CH)))


WIDTH = COLS * CW

HEIGHT = ROWS * CH


screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("Arabic ASCII Art")

clock = pygame.time.Clock()


image = pygame.transform.smoothscale(
    image, (COLS, ROWS)
)

original = pygame.surfarray.array3d(image)

original = original.transpose(1, 0, 2).astype(np.float32)

Y, X = np.mgrid[0:ROWS, 0:COLS]

X = X.astype(np.float32)

Y = Y.astype(np.float32)

U = X / (COLS - 1)

V = Y / (ROWS - 1)

brightness = (
    original[:, :, 0] * .299
    + original[:, :, 1] * .587
    + original[:, :, 2] * .114
)


ink = np.clip(
    (100 - brightness) / 75,
    0, 1
)

paper = 1 - ink

cache = {}


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def sample(x, y):

    x = np.clip(x, 0, COLS - 1)
    y = np.clip(y, 0, ROWS - 1)

    x0 = x.astype(int)
    y0 = y.astype(int)

    x1 = np.minimum(x0 + 1, COLS - 1)
    y1 = np.minimum(y0 + 1, ROWS - 1)

    wx = (x - x0)[..., None]
    wy = (y - y0)[..., None]

    top = (
        original[y0, x0] * (1 - wx)
        + original[y0, x1] * wx
    )

    bottom = (
        original[y1, x0] * (1 - wx)
        + original[y1, x1] * wx
    )

    return top * (1 - wy) + bottom * wy


def animate(t):

    u = U.copy()
    v = V.copy()

    u += (
        .0025
        * np.sin(V * 25 + t)
        * paper
    )

    v += (
        .0015
        * np.cos(U * 20 - t * .8)
        * paper
    )

    colors = sample(
        u * (COLS - 1),
        v * (ROWS - 1)
    )

    glow = (
        1 + .12 * np.sin(
            t * 1.3 + U * 8 + V * 5
        ) * paper
    )

    colors *= glow[..., None]

    sweep = np.exp(
        -((V - ((t * .12) % 1.4 - .2)) / .08)**2
    )

    colors[:, :, 0] += 30 * sweep * paper
    colors[:, :, 1] += 8 * sweep * paper
    colors[:, :, 2] += 35 * sweep * paper

    colors[:, :, 0] *= 1.25
    colors[:, :, 1] *= .85
    colors[:, :, 2] *= 1.25

    reveal = smooth(
        (t * .35 - V * .8) * 3
    )

    colors *= reveal[..., None]

    return np.clip(colors, 0, 255)


def glyph(char, color):

    key = char, color

    if key not in cache:

        cache[key] = font.render(
            char, True, color
        ).convert_alpha()

    return cache[key]


def render_ascii(colors, invert):

    luminance = (
        colors[:, :, 0] * .299
        + colors[:, :, 1] * .587
        + colors[:, :, 2] * .114
    )

    if invert:

        luminance = (255 - luminance) * ink

        colors = np.stack(
            (
                luminance,
                luminance * .42,
                luminance * .82
            ),
            axis=-1
        )

    levels = np.clip(
        (luminance / 255)**.72
        * (len(CHARS) - 1),
        0,
        len(CHARS) - 1
    ).astype(int)

    palette = np.clip(
        np.rint(colors / 12) * 12,
        0, 255
    ).astype(int)

    screen.fill(BACKGROUND)

    items = []

    ys, xs = np.nonzero(levels > 0)

    for y, x in zip(ys, xs):

        char = CHARS[levels[y, x]]

        color = tuple(
            int(c) for c in palette[y, x]
        )

        items.append((
            glyph(char, color),
            (int(x) * CW, int(y) * CH)
        ))

    screen.blits(items, doreturn=False)


def render_image(colors):

    surface = pygame.surfarray.make_surface(
        colors.astype(np.uint8).transpose(1, 0, 2)
    )

    surface = pygame.transform.smoothscale(
        surface, (WIDTH, HEIGHT)
    )

    screen.blit(surface, (0, 0))


running = True

paused = False

ascii_mode = True

invert = False

t = 0.0


while running:

    dt = min(clock.tick(FPS) / 1000, .1)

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

            elif event.key == pygame.K_a:
                ascii_mode = not ascii_mode

            elif event.key == pygame.K_i:
                invert = not invert

    if not paused:
        t += dt * SPEED

    colors = animate(t)

    if ascii_mode:
        render_ascii(colors, invert)

    else:
        render_image(colors)

    pygame.display.flip()


pygame.quit()