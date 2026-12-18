import math
import pygame
import numpy as np
from pathlib import Path

FPS = 30
COLS = 150
FONT_SIZE = 12
SPEED = 0.8

BACKGROUND = (2, 3, 10)
CHARS = " .,:;irsXA253hMHGS#9B&@"

pygame.init()

font = pygame.font.SysFont("consolas", FONT_SIZE)

CELL_W = font.size("M")[0]
CELL_H = font.get_linesize()

image_path = Path(__file__).parent / "images" / "starryNight.jpg"

if not image_path.exists():
    pygame.quit()
    raise FileNotFoundError("starryNight.jpg not found")

image = pygame.image.load(str(image_path))

aspect = image.get_width() / image.get_height()

ROWS = round(COLS * CELL_W / (aspect * CELL_H))

WIDTH = COLS * CELL_W
HEIGHT = ROWS * CELL_H

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Starry Night - ASCII")

clock = pygame.time.Clock()

image = pygame.transform.smoothscale(
    image, (COLS, ROWS)
)

original = pygame.surfarray.array3d(image)
original = original.transpose(1, 0, 2).astype(np.float32)

Y, X = np.mgrid[0:ROWS, 0:COLS]

X = X.astype(np.float32)
Y = Y.astype(np.float32)

U = X / COLS
V = Y / ROWS

SWIRLS = [
    (.48, .34, .22, 1.0),
    (.69, .46, .13, -.8),
    (.33, .53, .14, .6),
    (.89, .17, .12, .5)
]

red = original[:, :, 0]
green = original[:, :, 1]
blue = original[:, :, 2]

brightness = (
    red * .299
    + green * .587
    + blue * .114
)

sky_mask = np.clip(
    (.73 - V) * 12, 0, 1
)

sky_mask *= np.clip(
    (brightness - 22) / 65, 0, 1
)

swirl_fields = []

for cx, cy, radius, strength in SWIRLS:

    dx = U - cx
    dy = V - cy

    distance = np.sqrt(dx * dx + dy * dy)

    weight = np.exp(
        -(distance / radius) ** 2
    )

    swirl_fields.append(
        (dx, dy, weight, strength)
    )


def sample_image(x, y):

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

    for i, (dx, dy, weight, strength) in enumerate(
        swirl_fields
    ):

        angle = (
            .18
            * np.sin(t * .65 + i * .9)
            * weight
            * strength
            * sky_mask
        )

        c = np.cos(angle)
        s = np.sin(angle)

        u += dx * (c - 1) - dy * s
        v += dx * s + dy * (c - 1)

    u += (
        .007
        * np.sin(V * 22 + U * 9 - t)
        * sky_mask
    )

    v += (
        .004
        * np.cos(U * 19 - t * .7)
        * sky_mask
    )

    colors = sample_image(
        u * COLS,
        v * ROWS
    )

    yellow = (
        (colors[:, :, 0] > 120)
        & (colors[:, :, 1] > 95)
        & (colors[:, :, 0] > colors[:, :, 2] * 1.2)
        & (V < .65)
    )

    pulse = (
        1
        + .14 * np.sin(
            t * 2 + U * 17 + V * 12
        )
    )

    colors[yellow] *= pulse[yellow, None]

    colors = np.clip(
        colors * 1.35, 0, 255
    )

    return colors


glyph_cache = {}


def get_glyph(char, color):

    key = (char, color)

    if key not in glyph_cache:

        glyph_cache[key] = font.render(
            char, True, color
        ).convert_alpha()

    return glyph_cache[key]


def render_ascii(colors):

    luminance = (
        colors[:, :, 0] * .299
        + colors[:, :, 1] * .587
        + colors[:, :, 2] * .114
    )

    gy, gx = np.gradient(luminance)

    direction = (
        np.arctan2(gy, gx) + math.pi / 2
    ) % math.pi

    orientation = (
        np.rint(direction / (math.pi / 4))
        .astype(int) % 4
    )

    edges = np.sqrt(gx * gx + gy * gy)

    levels = np.clip(
        (luminance / 255) ** .75
        * (len(CHARS) - 1),
        0,
        len(CHARS) - 1
    ).astype(int)

    palette = np.clip(
        colors / 16, 0, 15
    ).astype(int) * 16

    strokes = ("-", "\\", "|", "/")

    screen.fill(BACKGROUND)

    items = []

    for y in range(ROWS):

        for x in range(COLS):

            level = levels[y, x]

            if level == 0:
                continue

            if edges[y, x] > 22 and luminance[y, x] < 180:

                char = strokes[orientation[y, x]]

            else:

                char = CHARS[level]

            color = tuple(
                int(c) for c in palette[y, x]
            )

            glyph = get_glyph(char, color)

            items.append((
                glyph,
                (x * CELL_W, y * CELL_H)
            ))

    screen.blits(items, doreturn=False)


def render_painting(colors):

    pixels = colors.astype(np.uint8)
    pixels = pixels.transpose(1, 0, 2)

    surface = pygame.surfarray.make_surface(pixels)

    surface = pygame.transform.smoothscale(
        surface,
        (WIDTH, HEIGHT)
    )

    screen.blit(surface, (0, 0))


running = True
paused = False
ascii_mode = True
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

    if not paused:
        t += dt * SPEED

    colors = animate(t)

    if ascii_mode:

        render_ascii(colors)

    else:

        render_painting(colors)

    pygame.display.flip()

pygame.quit()