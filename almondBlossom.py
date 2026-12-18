import math
import random
from pathlib import Path

import pygame
import numpy as np

FPS = 30
COLS = 165
FONT_SIZE = 11
SPEED = 0.75

BACKGROUND = (2, 9, 13)
CHARS = " .,:;irsXA253hMHGS#9B&@"

pygame.init()

font = pygame.font.SysFont("consolas", FONT_SIZE)

CELL_W = font.size("M")[0]
CELL_H = font.get_linesize()

image_path = Path(__file__).parent / "images" / "almondBlossom.jpg"

if not image_path.exists():
    pygame.quit()
    raise FileNotFoundError("almondBlossom.jpg not found")

image = pygame.image.load(str(image_path))

aspect = image.get_width() / image.get_height()

ROWS = max(2, round(COLS * CELL_W / (aspect * CELL_H)))

WIDTH = COLS * CELL_W
HEIGHT = ROWS * CELL_H

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Almond Blossom")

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

red = original[:, :, 0]
green = original[:, :, 1]
blue = original[:, :, 2]

brightness = (
    red * 0.299
    + green * 0.587
    + blue * 0.114
)

flower_mask = (
    (brightness > 135)
    & (red > blue * 0.8)
    & (red > green * 0.85)
).astype(np.float32)

branch_mask = (
    (red > blue * 0.85)
    & (brightness < 150)
).astype(np.float32)

sky_mask = (
    (blue > red * 1.1)
    & (green > red * 1.1)
).astype(np.float32)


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


flower_mask = blur_mask(flower_mask, 2)
branch_mask = blur_mask(branch_mask, 2)
sky_mask = blur_mask(sky_mask, 2)

wind_mask = np.clip(
    flower_mask + branch_mask * 0.8,
    0, 1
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

    wind = (
        np.sin(t * 0.65 + V * 8)
        + 0.35 * np.sin(t * 1.4 + U * 12)
    )

    branch_dx = (
        0.009 * wind
        * (1 - V)
        * wind_mask
    )

    branch_dy = (
        0.004
        * np.cos(t * 0.7 + U * 9)
        * wind_mask
    )

    flower_dx = (
        0.003
        * np.sin(t * 1.3 + U * 18 + V * 12)
        * flower_mask
    )

    flower_dy = (
        0.003
        * np.cos(t * 1.1 + V * 15)
        * flower_mask
    )

    sky_dx = (
        0.0015
        * np.sin(t * 0.4 + V * 10)
        * sky_mask
    )

    u += branch_dx + flower_dx + sky_dx
    v += branch_dy + flower_dy

    colors = sample_image(
        u * COLS,
        v * ROWS
    )

    glow = (
        1 + 0.10
        * np.sin(t * 1.2 + U * 13 + V * 9)
        * flower_mask
    )

    colors *= glow[..., None]

    sky_light = (
        1 + 0.035
        * np.sin(t * 0.5 + U * 7)
        * sky_mask
    )

    colors *= sky_light[..., None]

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
        (luminance / 255) ** 0.80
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

            if edges[y, x] > 23 and luminance[y, x] < 190:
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


class Petal:

    def __init__(self):
        self.x = random.uniform(0, WIDTH)
        self.y = random.uniform(-HEIGHT, HEIGHT)

        self.size = random.uniform(3, 8)
        self.speed = random.uniform(12, 35)
        self.phase = random.uniform(0, math.tau)

        self.angle = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-40, 40)

        self.color = random.choice([
            (255, 238, 230),
            (255, 210, 222),
            (240, 218, 230),
            (255, 248, 218),
            (255, 225, 235)
        ])

    def update(self, dt, t):

        self.x += (
            13 * math.sin(t * 0.8 + self.phase)
            + 8
        ) * dt

        self.y += self.speed * dt

        self.angle += self.rotation_speed * dt

        if self.y > HEIGHT + 20:
            self.y = random.uniform(-150, -20)
            self.x = random.uniform(0, WIDTH)

        if self.x > WIDTH + 20:
            self.x = -20

        elif self.x < -20:
            self.x = WIDTH + 20

    def draw(self, surface, ascii_mode):

        if ascii_mode:
            char = random_chars[
                int(self.phase * 10) % len(random_chars)
            ]

            glyph = get_glyph(char, self.color)

            surface.blit(
                glyph,
                (int(self.x), int(self.y))
            )

        else:
            size = max(2, int(self.size * 3))

            petal_surface = pygame.Surface(
                (size, size),
                pygame.SRCALPHA
            )

            rect = pygame.Rect(
                size // 4,
                size // 8,
                max(1, size // 2),
                max(1, size * 3 // 4)
            )

            pygame.draw.ellipse(
                petal_surface,
                self.color,
                rect
            )

            pygame.draw.ellipse(
                petal_surface,
                (255, 250, 245),
                rect,
                1
            )

            rotated = pygame.transform.rotate(
                petal_surface,
                self.angle
            )

            pos = rotated.get_rect(
                center=(int(self.x), int(self.y))
            )

            surface.blit(rotated, pos)


random_chars = "*+.:"

petals = [
    Petal() for _ in range(65)
]

running = True
paused = False
ascii_mode = True
show_petals = True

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

                petals = [
                    Petal() for _ in range(65)
                ]

            elif event.key == pygame.K_a:
                ascii_mode = not ascii_mode

            elif event.key == pygame.K_p:
                show_petals = not show_petals

    if not paused:

        t += dt * SPEED

        for petal in petals:
            petal.update(dt, t)

    colors = animate(t)

    if ascii_mode:
        render_ascii(colors)

    else:
        render_painting(colors)

    if show_petals:

        for petal in petals:
            petal.draw(screen, ascii_mode)

    pygame.display.flip()

pygame.quit()