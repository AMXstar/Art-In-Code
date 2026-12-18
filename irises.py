import math
from pathlib import Path

import pygame
import numpy as np

FPS = 30
COLS = 160
FONT_SIZE = 11
SPEED = 0.75

BACKGROUND = (4, 5, 12)
CHARS = " .,:;irsXA253hMHGS#9B&@"

pygame.init()

font = pygame.font.SysFont("consolas", FONT_SIZE)

CELL_W = font.size("M")[0]
CELL_H = font.get_linesize()

image_path = Path(__file__).parent / "images" / "irises.jpg"

if not image_path.exists():
    pygame.quit()
    raise FileNotFoundError("irises.jpg not found")

image = pygame.image.load(str(image_path))

aspect = image.get_width() / image.get_height()

ROWS = round(COLS * CELL_W / (aspect * CELL_H))

WIDTH = COLS * CELL_W
HEIGHT = ROWS * CELL_H

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Irises - ASCII")

clock = pygame.time.Clock()

image = pygame.transform.smoothscale(image, (COLS, ROWS))

original = pygame.surfarray.array3d(image)
original = original.transpose(1, 0, 2).astype(np.float32)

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

petal_mask = (
    (blue > green * 0.92)
    & (blue > red * 1.08)
    & (brightness > 40)
).astype(np.float32)

leaf_mask = (
    (green > red * 1.05)
    & (green > blue * 0.82)
    & (brightness > 35)
).astype(np.float32)

soil_mask = (
    (V > 0.62)
    & (red > 45)
    & (green > 35)
    & (blue < 120)
).astype(np.float32)

petal_mask *= np.clip((brightness - 30) / 120, 0, 1)
leaf_mask *= np.clip((brightness - 20) / 120, 0, 1)
soil_mask *= np.clip((brightness - 15) / 150, 0, 1)

def blur_mask(mask, rounds=2):
    result = mask.copy()

    for _ in range(rounds):
        result = (
            result
            + np.roll(result, 1, 0)
            + np.roll(result, -1, 0)
            + np.roll(result, 1, 1)
            + np.roll(result, -1, 1)
            + np.roll(np.roll(result, 1, 0), 1, 1)
            + np.roll(np.roll(result, 1, 0), -1, 1)
            + np.roll(np.roll(result, -1, 0), 1, 1)
            + np.roll(np.roll(result, -1, 0), -1, 1)
        ) / 9.0

    return np.clip(result, 0, 1)

petal_mask = blur_mask(petal_mask, 2)
leaf_mask = blur_mask(leaf_mask, 2)
soil_mask = blur_mask(soil_mask, 1)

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

    petal_dx = (
        0.010
        * np.sin(V * 20 + U * 11 + t * 1.0)
        + 0.006
        * np.sin(U * 32 - t * 1.35)
    ) * petal_mask

    petal_dy = (
        0.004
        * np.cos(U * 16 + V * 13 - t * 0.9)
    ) * petal_mask

    leaf_dx = (
        0.006
        * np.sin(V * 18 + t * 0.8 + U * 7)
    ) * leaf_mask

    leaf_dy = (
        0.003
        * np.cos(U * 10 - t * 0.7)
    ) * leaf_mask

    soil_dx = (
        0.0025
        * np.sin(U * 14 + t * 0.6)
    ) * soil_mask

    u += petal_dx + leaf_dx + soil_dx
    v += petal_dy + leaf_dy

    colors = sample_image(u * COLS, v * ROWS)

    bloom = (
        1
        + 0.12
        * np.sin(t * 1.5 + U * 18 + V * 9)
    )

    colors[petal_mask > 0.18] *= bloom[petal_mask > 0.18, None]

    greenshine = (
        1
        + 0.06
        * np.sin(t * 1.1 + U * 10 + V * 17)
    )

    colors[leaf_mask > 0.18] *= greenshine[leaf_mask > 0.18, None]

    colors = np.clip(colors * 1.18, 0, 255)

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
        (luminance / 255) ** 0.82 * (len(CHARS) - 1),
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

            if edges[y, x] > 20 and luminance[y, x] < 190:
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
    dt = min(clock.tick(FPS) / 1000, 0.1)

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