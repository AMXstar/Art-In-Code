import math
from pathlib import Path

import pygame
import numpy as np

FPS = 30
COLS = 165
FONT_SIZE = 11
SPEED = 0.85

BACKGROUND = (2, 5, 15)
CHARS = " .,:;irsXA253hMHGS#9B&@"

pygame.init()

font = pygame.font.SysFont("consolas", FONT_SIZE)

CELL_W = font.size("M")[0]
CELL_H = font.get_linesize()

image_path = Path(__file__).parent / "images" / "starryNightRhone.jpg"

if not image_path.exists():
    pygame.quit()
    raise FileNotFoundError("starryNightRhone.jpg not found")

image = pygame.image.load(str(image_path))

aspect = image.get_width() / image.get_height()

ROWS = max(2, round(
    COLS * CELL_W / (aspect * CELL_H)
))

WIDTH = COLS * CELL_W
HEIGHT = ROWS * CELL_H

screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("Starry Night Over the Rhone")

clock = pygame.time.Clock()

image = pygame.transform.smoothscale(
    image, (COLS, ROWS)
)

original = pygame.surfarray.array3d(image)

original = original.transpose(
    1, 0, 2
).astype(np.float32)

Y, X = np.mgrid[0:ROWS, 0:COLS]

X = X.astype(np.float32)
Y = Y.astype(np.float32)

U = X / COLS
V = Y / ROWS

red = original[:, :, 0]
green = original[:, :, 1]
blue = original[:, :, 2]

brightness = (
    red * 0.299
    + green * 0.587
    + blue * 0.114
)

gold_mask = (
    (red > blue * 1.25)
    & (green > blue * 1.05)
    & (brightness > 90)
).astype(np.float32)

sky_mask = (
    (V < 0.45)
    & (blue > red * 0.85)
).astype(np.float32)

star_mask = gold_mask * (
    V < 0.38
).astype(np.float32)

water_mask = (
    np.clip((V - 0.40) * 12, 0, 1)
    * np.clip((0.87 - V) * 15, 0, 1)
)

reflection_mask = gold_mask * water_mask


def blur_mask(mask, rounds=2):

    result = mask.copy()

    for _ in range(rounds):

        p = np.pad(result, 1, mode="edge")

        result = sum(
            p[i:i + ROWS, j:j + COLS]
            for i in range(3)
            for j in range(3)
        ) / 9.0

    return np.clip(result, 0, 1)


sky_mask = blur_mask(sky_mask, 2)
star_mask = blur_mask(star_mask, 1)
water_mask = blur_mask(water_mask, 2)
reflection_mask = blur_mask(reflection_mask, 2)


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

    wave_dx = (
        0.009 * np.sin(V * 35 - t * 1.8 + U * 4)
        + 0.004 * np.sin(V * 65 + t * 2.1)
    ) * water_mask

    wave_dy = (
        0.003
        * np.cos(U * 18 + V * 25 - t * 1.2)
    ) * water_mask

    reflection_dx = (
        0.006
        * np.sin(V * 48 - t * 2.4)
    ) * reflection_mask

    reflection_dy = (
        0.004
        * np.cos(V * 30 + U * 10 - t * 1.6)
    ) * reflection_mask

    u += wave_dx + reflection_dx
    v += wave_dy + reflection_dy

    colors = sample_image(
        u * (COLS - 1),
        v * (ROWS - 1)
    )

    star_light = (
        1 + 0.24
        * np.sin(t * 1.8 + U * 35 + V * 21)
        * star_mask
    )

    colors *= star_light[..., None]

    reflection_light = (
        1 + 0.26
        * np.sin(V * 55 - t * 2.8 + U * 8)
        * reflection_mask
    )

    colors *= reflection_light[..., None]

    water_light = (
        1 + 0.07
        * np.sin(V * 32 - t * 1.5)
        * water_mask
    )

    colors *= water_light[..., None]

    sky_light = (
        1 + 0.025
        * np.sin(t * 0.65 + U * 9)
        * sky_mask
    )

    colors *= sky_light[..., None]

    colors[:, :, 0] += (
        14 * reflection_mask
    )

    colors[:, :, 1] += (
        9 * reflection_mask
    )

    colors[:, :, 2] += (
        9 * water_mask
    )

    return np.clip(colors * 1.18, 0, 255)


glyph_cache = {}


def get_glyph(char, color):

    key = char, color

    if key not in glyph_cache:

        glyph_cache[key] = font.render(
            char, True, color
        ).convert_alpha()

    return glyph_cache[key]


def render_ascii(colors):

    luminance = (
        colors[:, :, 0] * 0.299
        + colors[:, :, 1] * 0.587
        + colors[:, :, 2] * 0.114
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
        (luminance / 255) ** 0.72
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

            if (
                reflection_mask[y, x] > 0.25
                and luminance[y, x] > 100
            ):

                char = "="

            elif (
                star_mask[y, x] > 0.30
                and luminance[y, x] > 150
            ):

                char = "*"

            elif (
                edges[y, x] > 20
                and luminance[y, x] < 180
            ):

                char = strokes[
                    orientation[y, x]
                ]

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

    surface = pygame.surfarray.make_surface(
        pixels
    )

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

    dt = min(
        clock.tick(FPS) / 1000,
        0.1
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