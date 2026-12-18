import math
import random
import numpy as np

WIDTH, HEIGHT = 1000, 760
CW, CH = 5, 8
COLS, ROWS = WIDTH // CW, HEIGHT // CH
FPS = 30

CHARS = " .,:;+=*#%@"

Y, X = np.mgrid[0:ROWS, 0:COLS].astype(np.float32)

X = (X + .5) * CW
Y = (Y + .5) * CH


def polygon(points):
    inside = np.zeros(X.shape, dtype=bool)
    a = points[-1]

    for b in points:
        ax, ay = a
        bx, by = b

        if ay != by:
            inside ^= (
                ((ay > Y) != (by > Y))
                & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
            )

        a = b

    return inside


def paint(canvas, points, color):
    canvas[polygon(points)] = color


def pair(canvas, points, color):
    paint(canvas, points, color)

    paint(
        canvas,
        [(WIDTH - x, y) for x, y in points],
        color
    )


def ellipse(x, y, rx, ry):
    return (
        ((X - x) / rx)**2
        + ((Y - y) / ry)**2
    ) <= 1


def build_portrait():

    img = np.zeros(
        (ROWS, COLS, 3),
        dtype=np.float32
    )

    paint(img, [
        (55, 760), (105, 620),
        (190, 550), (270, 505),
        (310, 400), (690, 400),
        (730, 505), (810, 550),
        (895, 620), (945, 760)
    ], (22, 79, 53))

    pair(img, [
        (55, 760), (105, 620),
        (205, 562), (300, 535),
        (365, 650), (390, 760)
    ], (38, 116, 72))

    pair(img, [
        (105, 620), (205, 562),
        (300, 535), (250, 640),
        (175, 760), (55, 760)
    ], (17, 49, 34))

    pair(img, [
        (105, 620), (205, 562),
        (300, 535), (210, 600),
        (145, 660), (100, 760),
        (55, 760)
    ], (57, 139, 78))

    paint(img, [
        (180, 530), (205, 395),
        (255, 235), (320, 130),
        (405, 75), (500, 36),
        (595, 75), (680, 130),
        (745, 235), (795, 395),
        (820, 530), (690, 635),
        (500, 686), (310, 635)
    ], (34, 112, 62))

    pair(img, [
        (500, 36), (405, 75),
        (320, 130), (255, 235),
        (205, 395), (180, 530),
        (265, 475), (300, 290),
        (365, 164), (450, 108)
    ], (52, 149, 82))

    pair(img, [
        (500, 36), (450, 108),
        (365, 164), (300, 290),
        (265, 475), (310, 545),
        (345, 386), (365, 230),
        (425, 155)
    ], (19, 71, 43))

    paint(img, [
        (500, 125), (410, 159),
        (345, 225), (309, 345),
        (310, 465), (360, 555),
        (500, 616), (640, 555),
        (690, 465), (691, 345),
        (655, 225), (590, 159)
    ], (7, 21, 15))

    pair(img, [
        (180, 530), (265, 475),
        (310, 465), (360, 555),
        (500, 616), (435, 672),
        (310, 635)
    ], (26, 88, 48))

    pair(img, [
        (265, 475), (310, 465),
        (360, 555), (435, 672),
        (310, 600)
    ], (43, 129, 68))

    pair(img, [
        (310, 600), (435, 672),
        (500, 686), (365, 760),
        (305, 760)
    ], (12, 47, 30))

    mask = [
        (500, 164), (418, 176),
        (365, 221), (341, 289),
        (345, 392), (374, 480),
        (425, 533), (500, 558),
        (575, 533), (626, 480),
        (655, 392), (659, 289),
        (635, 221), (582, 176)
    ]

    paint(img, mask, (130, 151, 154))

    metal = polygon(mask)

    pair(img, [
        (500, 164), (418, 176),
        (365, 221), (341, 289),
        (390, 265), (460, 252),
        (500, 210)
    ], (202, 219, 218))

    pair(img, [
        (500, 164), (500, 210),
        (460, 252), (390, 265),
        (420, 217)
    ], (161, 186, 188))

    pair(img, [
        (341, 289), (345, 392),
        (374, 480), (408, 462),
        (390, 374), (394, 310)
    ], (79, 105, 111))

    pair(img, [
        (394, 310), (390, 374),
        (408, 462), (458, 429),
        (466, 360), (446, 326)
    ], (168, 191, 194))

    pair(img, [
        (345, 392), (390, 374),
        (408, 462), (374, 480)
    ], (108, 135, 139))

    pair(img, [
        (374, 480), (408, 462),
        (458, 429), (450, 500),
        (425, 533)
    ], (189, 207, 209))

    pair(img, [
        (425, 533), (450, 500),
        (500, 511), (500, 558)
    ], (83, 113, 117))

    pair(img, [
        (500, 210), (476, 270),
        (461, 348), (478, 388),
        (500, 394)
    ], (210, 226, 225))

    paint(img, [
        (500, 210), (500, 394),
        (522, 388), (539, 348),
        (524, 270)
    ], (118, 150, 158))

    pair(img, [
        (357, 277), (390, 252),
        (452, 264), (481, 289),
        (472, 324), (416, 327),
        (371, 305)
    ], (40, 59, 64))

    pair(img, [
        (367, 280), (394, 264),
        (452, 278), (473, 295),
        (463, 315), (416, 314),
        (381, 301)
    ], (3, 9, 11))

    eyes = polygon([
        (382, 285), (404, 279),
        (452, 290), (462, 300),
        (420, 299), (391, 294)
    ])

    eyes |= eyes[:, ::-1]

    img[eyes] = (117, 255, 180)

    paint(img, [
        (478, 382), (500, 368),
        (522, 382), (531, 400),
        (500, 413), (469, 400)
    ], (33, 49, 53))

    paint(img, [
        (500, 374), (510, 393),
        (500, 400), (485, 394)
    ], (176, 200, 203))

    paint(img, [
        (441, 422), (559, 422),
        (578, 447), (558, 493),
        (442, 493), (422, 447)
    ], (54, 77, 83))

    paint(img, [
        (447, 435), (553, 435),
        (565, 451), (550, 478),
        (450, 478), (435, 451)
    ], (6, 14, 17))

    for x in range(451, 554, 17):

        img[
            (abs(X - x) < 2.8)
            & (Y >= 438)
            & (Y <= 475)
        ] = (153, 181, 184)

    img[
        (abs(Y - 455) < 2.8)
        & (X > 440)
        & (X < 560)
    ] = (105, 139, 145)

    for x, y in [
        (379, 245),
        (355, 351),
        (393, 474),
        (456, 517)
    ]:

        for xx in (x, WIDTH - x):

            img[
                ellipse(xx, y, 7, 7)
            ] = (40, 59, 64)

            img[
                ellipse(xx - 1, y - 1, 3, 3)
            ] = (226, 237, 231)

    for x in (330, 670):

        img[
            ellipse(x, 614, 34, 34)
        ] = (61, 51, 24)

        img[
            ellipse(x, 614, 28, 28)
        ] = (188, 155, 65)

        img[
            ellipse(x, 614, 21, 21)
        ] = (101, 86, 39)

        img[
            ellipse(x - 5, 608, 11, 11)
        ] = (244, 217, 112)

    return img, metal, eyes


PORTRAIT, METAL, EYES = build_portrait()

ACTIVE = PORTRAIT.max(axis=2) > 0


def frame(t):

    light = (
        .90
        + .15 * np.cos(X * .012 + t * .9)
    )

    colors = PORTRAIT * light[..., None]

    sweep = np.exp(
        -(
            (X - 500 - 300 * math.sin(t * .45))
            / 100
        )**2
    )

    colors[METAL] += (
        sweep[METAL, None]
        * np.array([25, 37, 36])
    )

    colors[EYES] = (
        np.array([125, 255, 170])
        * (.85 + .15 * math.sin(t * 2))
    )

    colors *= np.clip(
        1.12 - .20 * Y / HEIGHT,
        .8,
        1.1
    )[..., None]

    colors = np.clip(
        colors,
        0,
        255
    )

    levels = np.clip(
        (colors.max(axis=2) / 255)**.78
        * (len(CHARS) - 1),
        1,
        len(CHARS) - 1
    ).astype(int)

    palette = np.clip(
        np.rint(colors / 12) * 12,
        0,
        255
    ).astype(int)

    visible = ACTIVE & (
        Y < 760 * min(1, t / 2.4)
    )

    return palette, levels, visible


def main():

    import pygame

    pygame.init()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )

    pygame.display.set_caption(
        "Doctor Doom | ASCII"
    )

    clock = pygame.time.Clock()

    font = pygame.font.SysFont(
        "consolas",
        9,
        bold=True
    )

    rng = random.Random(7)

    sparks = [
        (
            rng.randrange(WIDTH),
            rng.randrange(HEIGHT),
            rng.uniform(7, 24),
            rng.random() * math.tau
        )

        for _ in range(95)
    ]

    cache = {}

    t = 0.0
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

                    t = 0.0

        if not paused:

            t += dt

        screen.fill((2, 6, 5))

        for x, y, speed, phase in sparks:

            b = (
                .5
                + .5 * math.sin(t + phase)
            )

            color = (
                int(30 * b),
                int(125 * b),
                int(65 * b)
            )

            pygame.draw.circle(
                screen,
                color,
                (
                    x,
                    int((y - t * speed) % HEIGHT)
                ),
                1
            )

        palette, levels, visible = frame(t)

        ys, xs = np.nonzero(visible)

        items = []

        for y, x in zip(ys, xs):

            char = CHARS[
                levels[y, x]
            ]

            rgb = tuple(
                int(c)
                for c in palette[y, x]
            )

            key = char, rgb

            if key not in cache:

                cache[key] = font.render(
                    char,
                    True,
                    rgb
                ).convert_alpha()

            items.append((
                cache[key],
                (
                    int(x) * CW,
                    int(y) * CH
                )
            ))

        screen.blits(
            items,
            doreturn=False
        )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()