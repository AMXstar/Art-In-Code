import math
import random
import numpy as np

WIDTH, HEIGHT = 800, 820
FPS = 30
SCALE = 9.0
BG = (7, 6, 10)

rng = random.Random(21)
voxels = {}


def put(x, y, z, color):
    key = (round(x), round(y), round(z))

    if key not in voxels:
        k = rng.uniform(.91, 1.08)

        voxels[key] = tuple(
            min(255, int(c * k))
            for c in color
        )


def ellipsoid(center, axes, radii, color):
    center = np.asarray(center)
    axes = np.asarray(axes)
    r = np.asarray(radii)

    extent = np.sqrt((axes.T ** 2) @ (r ** 2))

    lo = np.floor(center - extent).astype(int)
    hi = np.ceil(center + extent).astype(int)

    for x in range(lo[0], hi[0] + 1):
        for y in range(lo[1], hi[1] + 1):
            for z in range(lo[2], hi[2] + 1):

                p = np.array((x, y, z)) - center

                if np.sum(((axes @ p) / r) ** 2) <= 1:
                    put(x, y, z, color)


def tube(a, b, radius, color):
    a, b = np.array(a), np.array(b)

    steps = max(2, int(np.linalg.norm(b - a) * 2))

    for t in np.linspace(0, 1, steps):

        ellipsoid(
            a + (b - a) * t,
            np.eye(3),
            (radius,) * 3,
            color
        )


def basis(normal):
    n = np.array(normal, dtype=float)
    n /= np.linalg.norm(n)

    u = np.cross((0, 0, 1), n)

    if np.linalg.norm(u) < .001:
        u = np.array((1., 0., 0.))
    else:
        u /= np.linalg.norm(u)

    return u, np.cross(n, u), n


def flower(center, radius, normal, style, colors):
    c = np.array(center, dtype=float)

    u, v, n = basis(normal)

    tube(
        (0, 0, 7),
        c - n * 2,
        .85,
        (58, 111, 43)
    )

    ellipsoid(
        c - n * 1.1,
        (u, v, n),
        (radius * .47, radius * .47, 1.5),
        (58, 105, 40)
    )

    if style == "daisy":

        for i in range(9):

            a = math.tau * i / 9

            d = (
                u * math.cos(a)
                + v * math.sin(a)
            )

            side = np.cross(n, d)

            ellipsoid(
                c + d * radius * .60 + n * .15,
                (d, side, n),
                (
                    radius * .48,
                    radius * .24,
                    1.05
                ),
                colors[i % len(colors)]
            )

        ellipsoid(
            c + n * .9,
            (u, v, n),
            (
                radius * .34,
                radius * .34,
                1.5
            ),
            (247, 194, 48)
        )

        return

    for count, rr, wide, lift in [
        (8, .72, .37, .1),
        (6, .48, .34, .9),
        (4, .23, .25, 1.8)
    ]:

        for i in range(count):

            a = math.tau * i / count + lift * .7

            d = (
                u * math.cos(a)
                + v * math.sin(a)
            )

            side = np.cross(n, d)

            tilt = .42

            radial = (
                d * math.cos(tilt)
                + n * math.sin(tilt)
            )

            up = np.cross(radial, side)

            ellipsoid(
                c + d * radius * rr + n * lift,
                (radial, side, up),
                (
                    radius * .36,
                    radius * wide,
                    1.2
                ),
                colors[i % len(colors)]
            )

    ellipsoid(
        c + n * 2.5,
        (u, v, n),
        (
            radius * .23,
            radius * .23,
            1.4
        ),
        colors[-1]
    )


def make_bouquet():

    for z in range(7, 34):

        r = 5.8 + (z - 7) * .55

        for x in range(-23, 24):
            for y in range(-23, 24):

                a = math.atan2(y, x)

                edge = (
                    r + .65 * math.cos(a * 12 + z * .24)
                )

                d = math.hypot(x, y)

                if edge - 1.7 <= d <= edge:

                    k = (
                        .83
                        + .14 * math.cos(a * 12 + z * .24)
                        + .10 * (z % 4 == 0)
                    )

                    put(
                        x, y, z,
                        tuple(
                            int(c * k)
                            for c in (224, 179, 117)
                        )
                    )

    for z in range(0, 15):

        for i in range(8):

            a = i * math.tau / 8

            put(
                2.5 * math.cos(a),
                2.5 * math.sin(a),
                z,
                (77, 133, 48)
            )

    for i in range(28):

        a = i * 2.39996

        r = rng.uniform(8, 18)
        z = rng.uniform(33, 46)

        c = np.array((
            r * math.cos(a),
            r * math.sin(a),
            z
        ))

        u, v, n = basis((
            math.cos(a),
            math.sin(a),
            .55
        ))

        ellipsoid(
            c,
            (v, u, n),
            (5, 2.5, 1.1),
            (56, 112 + int(i % 4) * 11, 43)
        )

    pink = [
        (232, 137, 162),
        (255, 185, 198),
        (244, 153, 175)
    ]

    cream = [
        (255, 245, 222),
        (238, 231, 213),
        (255, 253, 239)
    ]

    red = [
        (186, 38, 74),
        (237, 76, 109),
        (255, 126, 146)
    ]

    yellow = [
        (239, 175, 40),
        (255, 217, 68),
        (255, 237, 119)
    ]

    for i in range(7):

        a = i * math.tau / 7

        flower(
            (
                15 * math.cos(a),
                15 * math.sin(a),
                38 + (i % 2) * 3
            ),
            5.8,
            (
                math.cos(a),
                math.sin(a),
                .6
            ),
            "daisy" if i % 3 == 0 else "rose",
            [pink, yellow, red, cream][i % 4]
        )

    for i in range(6):

        a = i * math.tau / 6 + .35

        flower(
            (
                10 * math.cos(a),
                10 * math.sin(a),
                48 + (i % 2) * 2
            ),
            6.0,
            (
                .7 * math.cos(a),
                .7 * math.sin(a),
                1
            ),
            "daisy" if i % 2 == 0 else "rose",
            [cream, pink, yellow][i % 3]
        )

    flower(
        (0, 0, 54),
        6.6,
        (0, -.15, 1),
        "rose",
        pink
    )

    for a in (.5, 2.8, 4.7):

        x = 7 * math.cos(a)
        y = 7 * math.sin(a)

        flower(
            (x, y, 61),
            2.6,
            (x * .1, y * .1, 1),
            "rose",
            pink
        )

    for z in range(10, 14):

        for i in range(100):

            a = i * math.tau / 100

            put(
                8.5 * math.cos(a),
                8.5 * math.sin(a),
                z,
                (245, 207, 103)
            )

    for side in (-1, 1):

        for a in np.linspace(0, math.tau, 100):

            tube(
                (
                    side * (5 + 5 * math.cos(a)),
                    9,
                    12 + 4 * math.sin(a)
                ),
                (
                    side * (5 + 5 * math.cos(a)),
                    10,
                    12 + 4 * math.sin(a)
                ),
                .8,
                (255, 215, 112)
            )

        tube(
            (side, 10, 12),
            (side * 5, 9, 5),
            1.3,
            (236, 187, 77)
        )

    ellipsoid(
        (0, 10, 12),
        np.eye(3),
        (2.5, 1.5, 2),
        (255, 226, 138)
    )


FACES = [
    (
        (1, 0, 0),
        [
            (.5, -.5, -.5),
            (.5, .5, -.5),
            (.5, .5, .5),
            (.5, -.5, .5)
        ],
        .83
    ),
    (
        (-1, 0, 0),
        [
            (-.5, -.5, -.5),
            (-.5, -.5, .5),
            (-.5, .5, .5),
            (-.5, .5, -.5)
        ],
        .83
    ),
    (
        (0, 1, 0),
        [
            (-.5, .5, -.5),
            (-.5, .5, .5),
            (.5, .5, .5),
            (.5, .5, -.5)
        ],
        .69
    ),
    (
        (0, -1, 0),
        [
            (-.5, -.5, -.5),
            (.5, -.5, -.5),
            (.5, -.5, .5),
            (-.5, -.5, .5)
        ],
        .69
    ),
    (
        (0, 0, 1),
        [
            (-.5, -.5, .5),
            (.5, -.5, .5),
            (.5, .5, .5),
            (-.5, .5, .5)
        ],
        1.08
    )
]


def mesh():

    verts = []
    normals = []
    colors = []

    for (x, y, z), color in voxels.items():

        p = np.array((x, y, z))

        for normal, corners, shade in FACES:

            if tuple(p + normal) not in voxels:

                verts.append(p + np.array(corners))

                normals.append(normal)

                colors.append(
                    tuple(
                        min(255, int(c * shade))
                        for c in color
                    )
                )

    verts = np.array(
        verts,
        dtype=np.float32
    )

    return (
        verts,
        verts.mean(axis=1),
        np.array(normals),
        colors
    )


def project(model, angle):

    verts, centers, normals, colors = model

    s = math.sin(angle)
    c = math.cos(angle)

    el = .25

    right = np.array((
        c, -s, 0
    ))

    near = np.array((
        s * math.cos(el),
        c * math.cos(el),
        math.sin(el)
    ))

    down = np.array((
        s * math.sin(el),
        c * math.sin(el),
        -math.cos(el)
    ))

    ids = np.flatnonzero(
        normals @ near > .0001
    )

    ids = ids[
        np.argsort(centers[ids] @ near)
    ]

    p = verts[ids]

    x = (
        WIDTH / 2
        + (p @ right) * SCALE
    )

    y = (
        HEIGHT * .86
        + (p @ down) * SCALE
    )

    polygons = np.rint(
        np.stack((x, y), axis=-1)
    ).astype(int)

    return polygons, [
        colors[i] for i in ids
    ]


def main():

    import pygame

    pygame.init()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )

    pygame.display.set_caption(
        "Voxel Bouquet"
    )

    clock = pygame.time.Clock()

    make_bouquet()

    model = mesh()

    angle = .25
    speed = .35

    paused = False
    running = True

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

                    angle = .25

                elif event.key == pygame.K_LEFT:

                    speed = max(-2, speed - .15)

                elif event.key == pygame.K_RIGHT:

                    speed = min(2, speed + .15)

        if not paused:

            angle += speed * dt

        screen.fill(BG)

        polygons, colors = project(
            model, angle
        )

        for polygon, color in zip(
            polygons.tolist(),
            colors
        ):

            pygame.draw.polygon(
                screen,
                color,
                polygon
            )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()