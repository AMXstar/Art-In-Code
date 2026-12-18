import math
import random
import pygame

WIDTH, HEIGHT = 1000, 750
FPS = 30

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Red Rose")
clock = pygame.time.Clock()

def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def bezier(a, b, c, d, t):
    return (
        (1 - t) ** 3 * a
        + 3 * (1 - t) ** 2 * t * b
        + 3 * (1 - t) * t * t * c
        + t ** 3 * d
    )

def vec(x, y):
    return pygame.Vector2(x, y)

def draw_curve(surface, color, points, width=1):
    pts = [(int(p.x), int(p.y)) for p in points]
    if len(pts) > 1:
        pygame.draw.lines(surface, color, False, pts, width)
        pygame.draw.aalines(surface, color, False, pts)

def lerp_color(a, b, t):
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t)
    )

def draw_leaf(surface, anchor, angle, size, open_amount):
    direction = vec(math.cos(angle), math.sin(angle))
    normal = vec(-direction.y, direction.x)

    left = []
    right = []
    vein = []

    for i in range(41):
        u = i / 40
        center = (
            anchor
            + direction * size * u
            + normal * size * 0.11 * math.sin(math.pi * u)
        )

        width = size * 0.23 * math.sin(math.pi * u) * open_amount

        left.append(center + normal * width)
        right.append(center - normal * width)
        vein.append(center)

    poly = left + right[::-1]

    pygame.draw.polygon(surface, (18, 95, 48), [(p.x, p.y) for p in poly])
    pygame.draw.polygon(surface, (28, 138, 72), [(p.x, p.y) for p in left[:26] + right[:26][::-1]])
    draw_curve(surface, (72, 185, 108), vein, 2)

def draw_petal(surface, origin, angle, length, width, curl, lift, color_mix):
    direction = vec(math.cos(angle), math.sin(angle))
    normal = vec(-direction.y, direction.x)

    left = []
    right = []
    inner_left = []
    inner_right = []
    ridge = []

    for i in range(49):
        u = i / 48

        center = (
            origin
            + direction * length * u
            + normal * curl * math.sin(math.pi * u) * length
            + vec(0, -lift * math.sin(math.pi * u) * length * 0.35)
            + vec(0, length * 0.20 * u ** 2)
        )

        envelope = math.sin(math.pi * u) ** 0.72
        w = width * envelope * (1 - 0.12 * u)

        left.append(center + normal * w)
        right.append(center - normal * w)
        inner_left.append(center + normal * w * 0.38)
        inner_right.append(center - normal * w * 0.18)
        ridge.append(center + normal * w * 0.12)

    outer_color = lerp_color((78, 0, 16), (125, 6, 25), color_mix)
    main_color = lerp_color((155, 8, 35), (220, 20, 60), color_mix)
    highlight = lerp_color((230, 70, 95), (255, 145, 165), color_mix)

    polygon = left + right[::-1]
    inner = inner_left + inner_right[::-1]

    pygame.draw.polygon(surface, outer_color, [(p.x, p.y) for p in polygon])
    pygame.draw.polygon(surface, main_color, [(p.x, p.y) for p in inner])

    draw_curve(surface, main_color, left, 1)
    draw_curve(surface, main_color, right, 1)
    draw_curve(surface, highlight, ridge, 1)

def draw_stem(surface, root, head, sway, growth):
    p1 = root + vec(-35, -170)
    p2 = head + vec(55 * sway, 160)

    points = [
        bezier(root, p1, p2, head, growth * i / 120)
        for i in range(121)
    ]

    draw_curve(surface, (12, 52, 27), points, 8)
    draw_curve(surface, (35, 122, 63), points, 4)
    draw_curve(surface, (78, 175, 105), [p + vec(-1, 0) for p in points], 1)

    return points, p1, p2

def draw_rose(surface, x, y, size, delay, phase, t):
    elapsed = t - delay
    if elapsed < 0:
        return

    growth = smooth(elapsed / 2.3)
    bloom = smooth((elapsed - 1.3) / 5.8)

    sway = math.sin(t * 0.55 + phase)
    head = vec(
        x + 11 * sway,
        y + 4 * math.sin(t * 0.8 + phase)
    )
    root = vec(x - 24, HEIGHT + 10)

    stem_points, p1, p2 = draw_stem(surface, root, head, sway, growth)

    leaf_specs = [
        (0.34, -1, 0.95),
        (0.53, 1, 1.00),
        (0.72, -1, 0.90)
    ]

    for frac, side, scale in leaf_specs:
        if growth <= frac:
            continue

        leaf_grow = smooth((growth - frac) / 0.22)
        anchor = bezier(root, p1, p2, head, frac)
        angle = -1.18 if side < 0 else 0.18
        angle += 0.12 * sway
        draw_leaf(surface, anchor, angle, size * 0.45 * scale, leaf_grow)

    if bloom <= 0:
        bud_radius = size * 0.18 * max(0.12, growth)
        pygame.draw.circle(
            surface,
            (150, 16, 40),
            (int(head.x), int(head.y)),
            max(3, int(bud_radius))
        )
        return

    outer_glow = pygame.Surface((260, 260), pygame.SRCALPHA)
    for r in range(90, 0, -6):
        a = int(7 * (1 - r / 90) ** 2)
        pygame.draw.circle(outer_glow, (120, 0, 35, a), (130, 130), r)
    surface.blit(outer_glow, (head.x - 130, head.y - 130))

    base_rotation = t * 0.12 + phase * 0.18
    center = head + vec(0, size * 0.02)

    ring_data = [
        (4, 0.10, 0.30, 0.17, 0.06, 0.85),
        (6, 0.20, 0.42, 0.22, 0.08, 0.72),
        (8, 0.33, 0.56, 0.27, 0.10, 0.55),
        (10, 0.48, 0.70, 0.31, 0.12, 0.38),
        (12, 0.63, 0.83, 0.35, 0.14, 0.22)
    ]

    petals = []

    for ring_index, (count, radius_mul, len_mul, width_mul, curl_mag, mix) in enumerate(ring_data):
        ring_open = smooth((bloom - ring_index * 0.12) / (1 - ring_index * 0.12 + 1e-6))
        ring_open = max(0.0, min(1.0, ring_open))
        if ring_open <= 0:
            continue

        radius = size * radius_mul * (0.25 + 0.75 * ring_open)
        petal_len = size * len_mul * (0.30 + 0.70 * ring_open)
        petal_w = size * width_mul * (0.25 + 0.75 * ring_open)

        for i in range(count):
            a = math.tau * i / count + base_rotation + ring_index * 0.17
            offset = vec(math.cos(a), math.sin(a) * 0.72) * radius

            petal_origin = center + offset + vec(0, ring_index * 2.5)

            face = a + math.pi / 2
            face += 0.22 * math.sin(i * 0.8 + phase + t * 0.35)

            curl = curl_mag if i % 2 == 0 else -curl_mag * 0.85
            lift = 0.55 + ring_index * 0.15

            petals.append((
                petal_origin.y,
                petal_origin,
                face,
                petal_len,
                petal_w,
                curl,
                lift,
                mix
            ))

    petals.sort(key=lambda item: item[0])

    for _, petal_origin, face, petal_len, petal_w, curl, lift, mix in petals:
        draw_petal(
            surface,
            petal_origin,
            face,
            petal_len,
            petal_w,
            curl,
            lift,
            mix
        )

    for k in range(3):
        inner_angle = base_rotation + k * 2.05
        inner_origin = center + vec(math.cos(inner_angle), math.sin(inner_angle)) * size * 0.05
        draw_petal(
            surface,
            inner_origin,
            inner_angle + math.pi / 2 + 0.5,
            size * 0.26,
            size * 0.10,
            0.02,
            1.1,
            0.95
        )

    pygame.draw.circle(
        surface,
        (95, 8, 20),
        (int(center.x), int(center.y)),
        max(2, int(size * 0.045))
    )

background_particles = [
    (
        random.uniform(0, WIDTH),
        random.uniform(0, HEIGHT),
        random.uniform(4, 16),
        random.uniform(0, math.tau)
    )
    for _ in range(110)
]

roses = [
    (500, 285, 170, 0.0, 1.3)
]

glow = pygame.Surface((420, 420), pygame.SRCALPHA)
for r in range(180, 0, -6):
    alpha = int(11 * (1 - r / 180) ** 2)
    pygame.draw.circle(glow, (85, 0, 28, alpha), (210, 210), r)

def draw_background(surface, t):
    surface.fill((6, 2, 8))
    surface.blit(glow, (290, 110))

    for x, y, speed, phase in background_particles:
        px = int((x + 10 * math.sin(t * 0.35 + phase)) % WIDTH)
        py = int((y - speed * t) % HEIGHT)
        b = 0.5 + 0.5 * math.sin(t * 1.2 + phase)

        color = (
            int(150 * b),
            int(18 * b),
            int(52 * b)
        )

        pygame.draw.circle(surface, color, (px, py), 1)

running = True
paused = False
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

    if not paused:
        t += dt

    draw_background(screen, t)

    for rose in roses:
        draw_rose(screen, *rose, t)

    pygame.display.flip()

pygame.quit()