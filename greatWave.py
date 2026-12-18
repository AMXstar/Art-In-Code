import math
from pathlib import Path

import pygame
import numpy as np

FPS = 30
COLS = 165
FONT_SIZE = 11
SPEED = 0.95

BACKGROUND = (3, 5, 10)
CHARS = " .,:;irsXA253hMHGS#9B&@"

pygame.init()

font = pygame.font.SysFont("consolas", FONT_SIZE)

CELL_W = font.size("M")[0]
CELL_H = font.get_linesize()

image_path = Path(__file__).parent / "images" / "greatWave.jpg"

if not image_path.exists():
    pygame.quit()
    raise FileNotFoundError("greatWave.jpg not found")

image = pygame.image.load(str(image_path))

aspect = image.get_width() / image.get_height()

ROWS = round(COLS * CELL_W / (aspect * CELL_H))

WIDTH = COLS * CELL_W
HEIGHT = ROWS * CELL_H

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("The Great Wave - ASCII")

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

water_mask = (
    (blue > red * 1.05)
    & (blue > green * 0.90)
    & (brightness > 25)
).astype(np.float32)

foam_mask = (
    (brightness > 125)
    & (blue > 70)
    & (V < 0.80)
).astype(np.float32)

sky_mask = (
    (V < 0.48)
    & (brightness > 50)
).astype(np.float32)

shore_mask = (
    (V > 0.62)
    & (red > 65)
    & (green > 60)
    & (blue < 150)
).astype(np.float32)

boat_mask = (
    (red > 65)
    & (green > 55)
    & (blue < 105)
    & (V > 0.42)
    & (V < 0.85)
).astype(np.float32)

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

water_mask = blur_mask(water_mask, 2)
foam_mask = blur_mask(foam_mask, 1)
sky_mask = blur_mask(sky_mask, 1)
shore_mask = blur_mask(shore_mask, 1)
boat_mask = blur_mask(boat_mask, 1)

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
        0.010 * np.sin(U * 24 - t * 2.0 + V * 10)
        + 0.006 * np.sin(U * 42 + t * 1.4)
        + 0.004 * np.cos(V * 28 - t * 1.6)
    ) * water_mask

    wave_dy = (
        0.006 * np.cos(U * 18 - t * 1.7 + V * 7)
        + 0.003 * np.sin(U * 30 + t * 1.2)
    ) * water_mask

    foam_dx = (
        0.008 * np.sin(U * 35 - t * 2.6 + V * 15)
    ) * foam_mask

    foam_dy = (
        -0.004 * np.cos(U * 20 + t * 2.3)
        + 0.002 * np.sin(V * 22 - t * 1.8)
    ) * foam_mask

    sky_dx = (
        0.003 * np.sin(U * 12 + V * 9 - t * 0.8)
    ) * sky_mask

    sky_dy = (
        0.002 * np.cos(U * 9 - t * 0.6)
    ) * sky_mask

    shore_dx = (
        0.0015 * np.sin(U * 14 + t * 0.5)
    ) * shore_mask

    boat_dx = (
        0.0025 * np.sin(t * 1.3 + U * 19)
    ) * boat_mask

    boat_dy = (
        0.0020 * np.cos(t * 1.1 + U * 13)
    ) * boat_mask

    u += wave_dx + foam_dx + sky_dx + shore_dx + boat_dx
    v += wave_dy + foam_dy + sky_dy + boat_dy

    colors = sample_image(u * COLS, v * ROWS)

    foam_glow = (
        1
        + 0.18 * np.sin(t * 2.8 + U * 30 + V * 20)
    )

    water_glow = (
        1
        + 0.08 * np.sin(t * 1.6 + U * 15 + V * 9)
    )

    sky_glow = (
        1
        + 0.04 * np.sin(t * 0.9 + U * 8)
    )

    foam_idx = foam_mask > 0.16
    water_idx = water_mask > 0.16
    sky_idx = sky_mask > 0.16

    colors[foam_idx] *= foam_glow[foam_idx, None]
    colors[water_idx] *= water_glow[water_idx, None]
    colors[sky_idx] *= sky_glow[sky_idx, None]

    colors = np.clip(colors * 1.16, 0, 255)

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
        (luminance / 255) ** 0.80 * (len(CHARS) - 1),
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

            if edges[y, x] > 20 and luminance[y, x] < 205:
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