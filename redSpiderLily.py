import math
import random
from pathlib import Path

import pygame
import numpy as np

FPS = 30
COLS = 180
FONT_SIZE = 10
SPEED = 0.85

CHARS = ".:;+=*#%@"
BACKGROUND = (0, 0, 0)

pygame.init()

font = pygame.font.SysFont(
    "consolas", FONT_SIZE, bold=True
)

CW = font.size("M")[0]
CH = font.get_linesize()

path = Path(__file__).parent / "images" / "redSpiderLily.jpg"

if not path.exists():
    raise FileNotFoundError("redSpiderLily.jpg not found")

image = pygame.image.load(str(path))

aspect = image.get_width() / image.get_height()

ROWS = max(2, round(COLS * CW / (aspect * CH)))

WIDTH = COLS * CW
HEIGHT = ROWS * CH

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Scarlet Higanbana")

clock = pygame.time.Clock()

scale = 4

image = pygame.transform.smoothscale(
    image, (COLS * scale, ROWS * scale)
)

pixels = pygame.surfarray.array3d(image)
pixels = pixels.transpose(1, 0, 2)

cells = pixels.reshape(
    ROWS, scale, COLS, scale, 3
)

average = cells.mean(axis=(1, 3))
peak = cells.max(axis=(1, 3))

original = (
    average * 0.60 + peak * 0.40
).astype(np.float32)

Y, X = np.mgrid[0:ROWS, 0:COLS]

X = X.astype(np.float32)
Y = Y.astype(np.float32)

U = X / (COLS - 1)
V = Y / (ROWS - 1)

cx = 0.50
cy = 0.55

dx = U - cx
dy = V - cy

distance = np.sqrt(dx**2 + dy**2)

cache = {}


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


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

    bloom = smooth(t / 6.0)

    size = 0.18 + 0.82 * bloom

    angle = 0.025 * math.sin(t * 0.6)

    c = math.cos(angle)
    s = math.sin(angle)

    u = (
        (dx * c - dy * s) / size + cx
    )

    v = (
        (dx * s + dy * c) / size + cy
    )

    wind = (
        0.006
        * np.sin(V * 15 + t * 1.2)
        * distance
    )

    u += wind

    v += (
        0.003
        * np.cos(U * 18 - t)
        * distance
    )

    valid = (
        (u >= 0) & (u <= 1)
        & (v >= 0) & (v <= 1)
    )

    colors = sample(
        u * (COLS - 1),
        v * (ROWS - 1)
    )

    colors[~valid] = 0

    red = colors[:, :, 0]
    green = colors[:, :, 1]
    blue = colors[:, :, 2]

    foreground = (
        (red > green * 1.20)
        & (red > blue * 1.10)
        & (red > 35)
    )

    glow = (
        1.0 + 0.14 * np.sin(
            t * 1.5 + U * 15 + V * 10
        )
    )

    colors[:, :, 0] *= 1.65
    colors[:, :, 1] *= 0.85
    colors[:, :, 2] *= 1.20

    colors *= glow[..., None]

    colors[~foreground] = 0

    return np.clip(colors, 0, 255)


def get_glyph(char, color):

    key = char, color

    if key not in cache:

        cache[key] = font.render(
            char, True, color
        ).convert_alpha()

    return cache[key]


def render_ascii(colors):

    brightness = colors.max(axis=2)

    levels = np.clip(
        (brightness / 255)**0.70
        * (len(CHARS) - 1),
        0,
        len(CHARS) - 1
    ).astype(int)

    palette = (
        np.rint(colors / 8) * 8
    ).clip(0, 255).astype(int)

    ys, xs = np.nonzero(brightness > 40)

    items = []

    for y, x in zip(ys, xs):

        level = levels[y, x]

        char = CHARS[max(1, level)]

        color = tuple(palette[y, x])

        glyph = get_glyph(char, color)

        items.append((
            glyph,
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


random.seed(42)

particles = [
    (
        random.uniform(0, WIDTH),
        random.uniform(0, HEIGHT),
        random.uniform(3, 12),
        random.uniform(0, math.tau)
    )

    for _ in range(75)
]


def draw_particles(t):

    for x, y, speed, phase in particles:

        px = int(
            (x + 12 * math.sin(t * 0.5 + phase))
            % WIDTH
        )

        py = int(
            (y - t * speed) % HEIGHT
        )

        brightness = (
            0.5 + 0.5 * math.sin(t + phase)
        )

        color = (
            int(155 * brightness),
            int(20 * brightness),
            int(45 * brightness)
        )

        glyph = get_glyph(".", color)

        screen.blit(glyph, (px, py))


running = True
paused = False
ascii_mode = True
show_particles = True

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

            elif event.key == pygame.K_p:

                show_particles = not show_particles

    if not paused:

        t += dt * SPEED

    screen.fill(BACKGROUND)

    colors = animate(t)

    if ascii_mode:

        render_ascii(colors)

    else:

        render_image(colors)

    if show_particles:

        draw_particles(t)

    pygame.display.flip()

pygame.quit()