import math
import random
import numpy as np
import pygame

WIDTH, HEIGHT = 1000, 750
CELL_W, CELL_H = 5, 8
FPS = 30
BLOOM_SECONDS = 7.5

BLUE = (100, 120, 255)
GREEN = (35, 165, 115)
STEM = (75, 125, 95)

CHARS = "·.:;+=*#%@"


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def rotation(ax, ay, az):
    sx, cx = math.sin(ax), math.cos(ax)
    sy, cy = math.sin(ay), math.cos(ay)
    sz, cz = math.sin(az), math.cos(az)

    rx = np.array([
        [1, 0, 0],
        [0, cx, -sx],
        [0, sx, cx]
    ])

    ry = np.array([
        [cy, 0, sy],
        [0, 1, 0],
        [-sy, 0, cy]
    ])

    rz = np.array([
        [cz, -sz, 0],
        [sz, cz, 0],
        [0, 0, 1]
    ])

    return rz @ ry @ rx


def make_dahlia(seed):
    rng = np.random.default_rng(seed)

    points = []
    shades = []
    layers = []

    rings = [
        (14, 1.00, .170, .02),
        (15, .88, .155, .09),
        (13, .73, .135, .17),
        (11, .58, .115, .25),
        (9, .43, .090, .34),
        (7, .29, .067, .43),
        (5, .17, .042, .50)
    ]

    u, v = np.meshgrid(
        np.linspace(0, 1, 32),
        np.linspace(-1, 1, 12)
    )

    u, v = u.ravel(), v.ravel()

    for j, (count, length, width, height) in enumerate(rings):
        offset = j * .39

        for k in range(count):
            a = (
                math.tau * k / count
                + offset
                + rng.uniform(-.025, .025)
            )

            L = length * rng.uniform(.97, 1.03)

            radial = .035 + L * u
            envelope = np.sin(np.pi * u) ** .65

            cross = width * v * envelope
            cross *= 1 - .30 * u

            cross += (
                .045 * L
                * np.sin(np.pi * u)
                * math.sin(a)
            )

            z = (
                height * (1 - .25 * u)
                + .22 * L * np.sin(np.pi * u)
                + .14 * L * u ** 3
            )

            z -= .16 * L * v ** 2 * envelope

            z += (
                .012 * L
                * np.cos(v * 9)
                * envelope
            )

            x = (
                radial * math.cos(a)
                - cross * math.sin(a)
            )

            y = (
                radial * math.sin(a)
                + cross * math.cos(a)
            )

            shade = (
                .28
                + .40 * (1 - abs(v))
                + .22 * u
            )

            shade *= .85 + .15 * math.cos(a - .8)

            shade += .12 * np.exp(
                -((v - .28) / .24) ** 2
            )

            shade += (
                .045
                * np.cos(v * 15 + u * 8)
                * envelope
            )

            points.append(
                np.column_stack((x, y, z))
            )

            shades.append(
                np.clip(shade, .12, 1)
            )

            layers.append(
                np.full(u.shape, j)
            )

    return (
        np.concatenate(points),
        np.concatenate(shades),
        np.concatenate(layers)
    )


def curve(p0, p1, p2, p3, t):
    return (
        (1 - t) ** 3 * p0
        + 3 * (1 - t) ** 2 * t * p1
        + 3 * (1 - t) * t ** 2 * p2
        + t ** 3 * p3
    )


def write_points(grid, depth, light, tag,
                 xy, z, shade, kind, cw, ch):

    rows, cols = grid.shape

    ix = np.rint(xy[:, 0] / cw).astype(int)
    iy = np.rint(xy[:, 1] / ch).astype(int)

    ok = (
        (ix >= 0)
        & (ix < cols)
        & (iy >= 0)
        & (iy < rows)
    )

    ids = iy[ok] * cols + ix[ok]

    if not len(ids):
        return

    z = z[ok]
    shade = shade[ok]

    order = np.argsort(z, kind="stable")

    ids = ids[order]
    z = z[order]
    shade = shade[order]

    rev = np.unique(
        ids[::-1],
        return_index=True
    )[1]

    keep = len(ids) - 1 - rev

    ids = ids[keep]
    z = z[keep]
    shade = shade[keep]

    d = depth.ravel()
    l = light.ravel()
    g = grid.ravel()
    q = tag.ravel()

    visible = z >= d[ids]

    ids = ids[visible]
    z = z[visible]
    shade = shade[visible]

    d[ids] = z
    l[ids] = shade
    g[ids] = 1
    q[ids] = kind


class Flower:

    def __init__(self, x, y, radius, delay, seed, tilt):
        self.x = x
        self.y = y
        self.radius = radius
        self.delay = delay
        self.phase = seed * 1.71
        self.tilt = tilt

        self.points, self.shades, self.layers = make_dahlia(seed)

        self.radial_dist = np.linalg.norm(
            self.points[:, :2],
            axis=1
        )

        self.root = np.array([
            x - 35 * math.sin(seed),
            HEIGHT + 15.
        ])

        self.leaf_u, self.leaf_v = np.meshgrid(
            np.linspace(0, 1, 29),
            np.linspace(-1, 1, 13)
        )

        self.leaf_u = self.leaf_u.ravel()
        self.leaf_v = self.leaf_v.ravel()

    def draw(self, t, grid, depth, light, tag):
        elapsed = t - self.delay

        if elapsed < 0:
            return

        growth = smooth(elapsed / 2.2)

        sway = math.sin(t * .75 + self.phase)

        head = np.array([
            self.x + 17 * sway,
            self.y + 6 * math.sin(t * .9 + self.phase)
        ])

        p1 = self.root + np.array([-35., -135.])
        p2 = head + np.array([45 * sway, 125.])

        st = np.linspace(0, growth, 190)[:, None]

        center = curve(
            self.root, p1, p2, head, st
        )

        stem = np.concatenate([
            center + [k, 0]
            for k in (-3, 0, 3)
        ])

        write_points(
            grid,
            depth,
            light,
            tag,
            stem,
            np.full(len(stem), -50.),
            np.tile(
                np.linspace(.33, .65, len(center)),
                3
            ),
            2,
            CELL_W,
            CELL_H
        )

        for frac, side in (
            (.35, -1),
            (.57, 1),
            (.74, -1)
        ):

            if growth < frac:
                continue

            leaf_growth = smooth(
                (growth - frac) / .2
            )

            anchor = curve(
                self.root, p1, p2, head, frac
            )

            u = self.leaf_u
            v = self.leaf_v

            length = (
                self.radius * .85 * leaf_growth
            )

            width = (
                self.radius * .22 * leaf_growth
            )

            xx = anchor[0] + side * (
                length * u + .22 * width * v
            )

            yy = (
                anchor[1]
                - length * (.32 * u + .19 * u * u)
                + width * v * np.sin(np.pi * u)
            )

            sh = (
                .23
                + .48 * (1 - abs(v))
                + .10 * np.cos(u * 20 + abs(v) * 9)
            )

            write_points(
                grid,
                depth,
                light,
                tag,
                np.column_stack((xx, yy)),
                np.full(len(u), -35.),
                np.clip(sh, .1, 1),
                1,
                CELL_W,
                CELL_H
            )

        if elapsed < .75:
            return

        bloom = np.clip(
            (elapsed - .75 - self.layers * .13)
            / BLOOM_SECONDS,
            0,
            1
        )

        bloom = bloom * bloom * (3 - 2 * bloom)

        pts = self.points.copy()

        pts[:, :2] *= (
            .10 + .90 * bloom[:, None]
        )

        pts[:, 2] = (
            pts[:, 2] * (.6 + .4 * bloom)
            + .65 * (1 - bloom) * self.radial_dist
        )

        rot = rotation(
            self.tilt
            + .32 * math.sin(t * .42 + self.phase),

            .53 * math.sin(t * .55 + self.phase),

            t * .14 + self.phase
        )

        pts = (pts @ rot.T) * self.radius

        xy = pts[:, :2] + head

        sh = np.clip(
            self.shades * (
                .86 + .14 * np.sin(
                    t * 1.8 + pts[:, 0] * .045
                )
            ),
            .1,
            1
        )

        write_points(
            grid,
            depth,
            light,
            tag,
            xy,
            pts[:, 2],
            sh,
            0,
            CELL_W,
            CELL_H
        )


def make_flowers():
    return [
        Flower(235, 365, 115, 1.0, 5, .18),
        Flower(500, 270, 185, 0, 8, .12),
        Flower(770, 380, 120, 1.9, 12, -.20),
        Flower(590, 530, 80, 3.0, 3, .25)
    ]


def frame(flowers, t):
    shape = (
        HEIGHT // CELL_H,
        WIDTH // CELL_W
    )

    grid = np.zeros(shape, np.uint8)
    depth = np.full(shape, -np.inf)
    light = np.zeros(shape)
    tag = np.zeros(shape, np.uint8)

    for flower in flowers:
        flower.draw(t, grid, depth, light, tag)

    return grid, light, tag


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )

    pygame.display.set_caption(
        "Midnight Blue Dahlia"
    )

    clock = pygame.time.Clock()

    font = pygame.font.SysFont(
        "consolas", 9
    )

    atlas = {}

    for kind, rgb in enumerate((BLUE, GREEN, STEM)):

        for level in range(1, 13):

            intensity = level / 12

            if kind == 0:
                color = (
                    int(195 * intensity ** 2.4),
                    int(180 * intensity ** 1.7),
                    int(255 * intensity ** .75)
                )

            else:
                color = tuple(
                    int(c * intensity)
                    for c in rgb
                )

            ch = CHARS[
                min(
                    len(CHARS) - 1,
                    int(intensity * (len(CHARS) - 1))
                )
            ]

            glyph = font.render(
                ch, True, color
            ).convert_alpha()

            halo = font.render(
                ch,
                True,
                tuple(int(c * .23) for c in color)
            ).convert_alpha()

            atlas[kind, level] = glyph, halo

    rng = random.Random(57)

    stars = [
        (
            rng.uniform(0, WIDTH),
            rng.uniform(0, HEIGHT),
            rng.uniform(0, math.tau),
            rng.uniform(3, 15)
        )

        for _ in range(95)
    ]

    flowers = make_flowers()

    t = 0.
    paused = False
    running = True

    while running:

        dt = min(clock.tick(FPS) / 1000, .1)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_r:
                    t = 0.

                elif event.key == pygame.K_SPACE:
                    paused = not paused

        if not paused:
            t += dt

        screen.fill((0, 0, 0))

        for x, y, phase, speed in stars:

            brightness = (
                .5 + .5 * math.sin(t * 1.5 + phase)
            )

            pos = (
                int(
                    (x + 6 * math.sin(t * .4 + phase))
                    % WIDTH
                ),

                int(
                    (y - t * speed)
                    % HEIGHT
                )
            )

            color = (
                int(24 * brightness),
                int(45 * brightness),
                int(140 * brightness)
            )

            pygame.draw.circle(
                screen,
                color,
                pos,
                1
            )

        grid, light, tag = frame(flowers, t)

        ys, xs = np.nonzero(grid)

        levels = np.clip(
            np.rint(light[ys, xs] * 12),
            1,
            12
        ).astype(int)

        for y, x, level, kind in zip(
            ys,
            xs,
            levels,
            tag[ys, xs]
        ):

            glyph, halo = atlas[
                int(kind), int(level)
            ]

            px = int(x) * CELL_W
            py = int(y) * CELL_H

            if level > 7:
                screen.blit(halo, (px - 1, py))
                screen.blit(halo, (px + 1, py))

            screen.blit(glyph, (px, py))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()