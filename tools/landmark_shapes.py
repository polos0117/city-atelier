"""랜드마크 모형을 짓는 함수들 — 하나가 한 랜드마크(tools/landmark-model.py 가 부른다). 미터 · 위가 z."""
import math
import numpy as np
from landmark_mesh import Mesh, turned, face, ground


def eiffeltower():
    """에펠탑 — 높이 330 m, 전망대 57 · 116 · 276 m(https://en.wikipedia.org/wiki/Eiffel_Tower). 뼈대 간격 · 굵기는 화면에서 읽히게 어림."""
    m = Mesh()
    out = lambda z: 74.2 / (1 + z / 80) - 11.7      # 바깥 옆선(가운데에서 반 너비)
    inn = lambda z: max(0.0, 57.2 / (1 + z / 100) - 19.7)   # 다리 사이 빈 곳의 반 너비 — 190 m 에서 만난다
    wide = lambda z: np.interp(z, [0, 57, 116, 190, 276], [1.9, 1.5, 1.2, 1.0, .8])

    # 네 다리 — 네 모서리 기둥과 네 면의 X 자 격자
    levels = [2.6, 13, 23, 32.5, 41.5, 50, 58, 67.5, 77, 86, 95, 104, 113, 122, 131, 139.5, 148, 156, 164, 172, 180, 190]
    for k in range(4):
        P = lambda x, y, z: turned((x, y, z), k)
        for z0, z1 in zip(levels, levels[1:]):
            o0, o1, i0, i1 = out(z0), out(z1), inn(z0), inn(z1)
            t = wide(z0)
            low = [(o0, o0), (i0, o0), (i0, i0), (o0, i0)]
            high = [(o1, o1), (i1, o1), (i1, i1), (o1, i1)]
            steps = 3   # 휜 옆선을 따라가게 기둥은 잘게
            for c in range(4):
                for s in range(steps):
                    za, zb = z0 + (z1 - z0) * s / steps, z0 + (z1 - z0) * (s + 1) / steps
                    pick = lambda z: [(out(z), out(z)), (inn(z), out(z)), (inn(z), inn(z)), (out(z), inn(z))][c]
                    m.beam('frame', P(*pick(za), za), P(*pick(zb), zb), t)
            for c in range(4):
                a, b, a1, b1 = (np.array(v) for v in (low[c], low[(c + 1) % 4], high[c], high[(c + 1) % 4]))
                face = np.array([(a + b)[0] / 2 - (o0 + i0) / 2, (a + b)[1] / 2 - (o0 + i0) / 2, 0])
                side = turned(face / max(1e-9, np.linalg.norm(face)), k)
                m.beam('frame', P(*a1, z1), P(*b1, z1), t * .62, t * .5)
                cols = 2 if z0 < 57 else 1
                rows = 2 if z0 < 57 else 1
                for r in range(rows):
                    for q in range(cols):
                        at = lambda f, g: P(*((a + (b - a) * f) * (1 - g) + (a1 + (b1 - a1) * f) * g), z0 + (z1 - z0) * g)
                        f0, f1, g0, g1 = q / cols, (q + 1) / cols, r / rows, (r + 1) / rows
                        m.beam('frame', at(f0, g0), at(f1, g1), t * .3, t * .46, side=side)
                        m.beam('frame', at(f1, g0), at(f0, g1), t * .3, t * .46, side=side)
                    if rows > 1 and r == 0:
                        m.beam('frame', at(0, .5), at(1, .5), t * .36)
                if cols > 1:
                    m.beam('frame', P(*((a + b) / 2), z0), P(*((a1 + b1) / 2), z1), t * .4)

    # 190 m 위 — 한 줄기
    shaft = [190, 199.5, 208.5, 217, 225, 232.5, 239.5, 246, 252, 258, 263.5, 269, 274]
    for k in range(4):
        P = lambda x, y, z: turned((x, y, z), k)
        for z0, z1 in zip(shaft, shaft[1:]):
            o0, o1, t = out(z0), out(z1), wide(z0)
            m.beam('frame', P(o0, o0, z0), P(o1, o1, z1), t)
            m.beam('frame', P(0, o0, z0), P(0, o1, z1), t * .5)
            m.beam('frame', P(-o1, o1, z1), P(o1, o1, z1), t * .5)
            for s in (-1, 1):
                m.beam('frame', P(0, o0, z0), P(s * o1, o1, z1), t * .3, t * .45, side=P(0, 1, 0))
                m.beam('frame', P(s * o0, o0, z0), P(0, o1, z1), t * .3, t * .45, side=P(0, 1, 0))
        m.beam('frame', P(1.6, 1.6, 116), P(1.6, 1.6, 276), .45)   # 가운데 승강기 길

    # 1층 아래 — 큰 아치 넷(앞뒤 두 겹)과 띠 트러스
    for k in range(4):
        P = lambda x, y, z: turned((x, y, z), k)
        for depth in (0.4, 3.6):
            on = lambda r, a: P(r * math.cos(a), out(2 + r * math.sin(a)) - depth, 2 + r * math.sin(a))
            angles = [math.radians(5 + 170 * i / 44) for i in range(45)]
            for i, (a, b) in enumerate(zip(angles, angles[1:])):
                m.beam('trim', on(37.4, a), on(37.4, b), 1.1, 1.3)
                m.beam('trim', on(42.6, a), on(42.6, b), .9, 1.1)
                if depth < 1:
                    m.beam('trim', on(37.4, a), on(42.6, b), .36)
                    m.beam('trim', on(42.6, a), on(37.4, b), .36)
        angles = [math.radians(5 + 170 * i / 22) for i in range(23)]
        for a in angles:
            y = out(2 + 37.4 * math.sin(a))
            m.beam('trim', P(37.4 * math.cos(a), y - .4, 2 + 37.4 * math.sin(a)), P(37.4 * math.cos(a), y - 3.6, 2 + 37.4 * math.sin(a)), .45)
        edge = lambda z: out(z) - .3
        for z in (47.2, 53.2):
            m.beam('trim', P(-inn(z) - 4, edge(z), z), P(inn(z) + 4, edge(z), z), 1.0, .9)
        n, half = 13, inn(50) + 3
        for i in range(n):
            x0, x1 = -half + 2 * half * i / n, -half + 2 * half * (i + 1) / n
            m.beam('trim', P(x0, edge(47.2), 47.2), P(x1, edge(53.2), 53.2), .42)
            m.beam('trim', P(x1, edge(47.2), 47.2), P(x0, edge(53.2), 53.2), .42)
        for x in (-21, -16.5, -12, 12, 16.5, 21):
            z = 2 + math.sqrt(42.6 ** 2 - x * x)
            m.beam('trim', P(x, edge(z), z), P(x, edge(47.2), 47.2), .5)

    def gallery(half, z, tall, posts, hole=0.0, rail=2.6):
        """층 하나 — 비스듬한 까치발 · 이름 띠 · 바닥판 · 난간"""
        for k in range(4):
            P = lambda x, y, w: turned((x, y, w), k)
            m.beam('deck', P(-half, (half + hole) / 2, z - .4), P(half if not hole else half - (half - hole), (half + hole) / 2, z - .4), .8, half - hole, caps=True, side=(0, 0, 1)) if hole else None
            m.quad('trim', P(half, half, z - tall), P(-half, half, z - tall), P(-half, half, z), P(half, half, z))
            m.quad('deck', P(half, half, z - tall), P(half - 3.6, half - 3.6, z - tall - 2.4), P(-half + 3.6, half - 3.6, z - tall - 2.4), P(-half, half, z - tall))
            for w, t in ((z, .55), (z - tall, .6)):
                m.beam('trim', P(-half - .2, half + .1, w), P(half + .2, half + .1, w), t)
            step = 2 * half / posts
            for i in range(posts):   # 이름 띠의 칸 — 1층은 한 면에 18칸(과학자 72명)
                x = -half + step * (i + .5)
                m.beam('frame', P(x - step * .36, half + .08, z - tall / 2), P(x + step * .36, half + .08, z - tall / 2), tall * .5, .24, side=(0, 0, 1))
                m.beam('trim', P(x - step / 2, half - .1, z - tall), P(x - step / 2, half - 3.6, z - tall - 2.6), .4)
            for i in range(posts * 2 + 1):
                x = -half + step * i / 2
                m.beam('trim', P(x, half, z), P(x, half, z + rail), .16)
            m.beam('trim', P(-half, half, z + rail), P(half, half, z + rail), .3)
            m.beam('trim', P(-half, half, z + rail * .5), P(half, half, z + rail * .5), .14)
        if not hole:
            m.box('deck', -half, half, -half, half, z - .7, z)

    gallery(35.3, 57.6, 3.0, 18, hole=16.0)
    for k in range(4):   # 1층 유리 방 넷 — 다리 사이
        P = lambda x, y, z: turned((x, y, z), k)
        for z, w, h, d, mat in ((60.2, 26, 5.2, 9, 'glass'), (63.2, 28.4, .8, 11.4, 'deck')):
            m.beam(mat, P(-w / 2, 25.5, z), P(w / 2, 25.5, z), h, d, caps=True, side=(0, 0, 1))
        for i in range(9):
            x = -13 + 26 * i / 8
            m.beam('trim', P(x, 30.05, 57.6), P(x, 30.05, 63), .4)
    gallery(20.6, 115.7, 2.4, 12)
    m.box('glass', -11.5, 11.5, -11.5, 11.5, 115.7, 120.2)
    m.box('deck', -12.8, 12.8, -12.8, 12.8, 120.2, 121)
    m.box('trim', -out(196) - 1, out(196) + 1, -out(196) - 1, out(196) + 1, 195.6, 196.8)
    gallery(8.6, 276, 1.8, 6, rail=.6)
    m.box('glass', -7.3, 7.3, -7.3, 7.3, 276, 279.4)
    m.box('deck', -8.3, 8.3, -8.3, 8.3, 279.4, 280.2)
    for k in range(4):   # 꼭대기 바깥 전망대의 철망과 돔을 받치는 활
        P = lambda x, y, z: turned((x, y, z), k)
        for i in range(8):
            x = -7.9 + 15.8 * i / 8
            m.beam('trim', P(x, 7.9, 280.2), P(x, 7.3, 283.2), .2)
        m.beam('trim', P(-7.3, 7.3, 283.2), P(7.3, 7.3, 283.2), .4)
        arch = [P(4.8 * math.cos(a) + .6, 4.8 * math.cos(a) + .6, 283 + 7 * math.sin(a)) for a in (math.radians(90 * i / 8) for i in range(9))]
        for a, b in zip(arch, arch[1:]):
            m.beam('trim', a, b, .6)
    m.box('deck', -4.2, 4.2, -4.2, 4.2, 280.2, 285.4)
    m.lathe('trim', [(4.7, 285.4), (4.9, 286.4), (4.6, 288.2), (3.7, 290.2), (2.3, 291.6), (2.1, 293.4), (2.6, 293.8), (2.6, 294.3), (1.5, 294.6)])
    m.lathe('frame', [(1.45, 294.4), (1.35, 303), (1.0, 304), (.95, 314), (.62, 315), (.55, 323), (.3, 324), (.24, 329.6), (0, 330)], 12)
    for z, r in ((297, 2.3), (299.4, 2.3), (301.8, 2.2), (306, 1.7), (308.4, 1.7), (310.8, 1.6), (317, 1.1), (319.6, 1.1)):
        m.lathe('trim', [(.3, z - .25), (r, z - .25), (r, z + .25), (.3, z + .25)], 12)

    # 받침돌 — 다리마다 넓은 단 하나와 모서리 돌 넷
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 50, sy * 50
            sq = lambda h: [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
            m.frustum('stone', sq(16.5), sq(15.4), 0, 1.5)
            for cx in (-12.5, 12.5):
                for cy in (-12.5, 12.5):
                    c = lambda h: [(x + cx - h, y + cy - h), (x + cx + h, y + cy - h), (x + cx + h, y + cy + h), (x + cx - h, y + cy + h)]
                    m.frustum('stone', c(3.4), c(2.5), 1.5, 4.2)
    m.lathe('base', [(0, -9), (98, -9), (100, -8), (100, -5), (96, -4), (94, -1), (92, 0), (0, 0)], 96)
    m.lathe('trim', [(100.1, -7.4), (100.9, -7), (100.9, -6), (100.1, -5.6)], 96)
    return m


def namsantower():
    """남산 송신탑 — 236 m(https://en.wikipedia.org/wiki/Namsan_Seoul_Tower). 콘크리트 몸통 · 전망대 · 철탑, 발치에 산마루 숲 · 성곽 · 봉수대 · 팔각정. 몸통 비례는 어림."""
    m = Mesh()
    top = lambda r: -26 * (r / 74) ** 2 if r > 26 else -26 * (26 / 74) ** 2 * max(0, (r - 22) / 4)   # 산마루 높이
    m.lathe('grass', [(r, top(r)) for r in (74, 68, 61, 54, 47, 40, 33, 26, 22)] + [(0, 0)], 48)
    m.lathe('base', [(0, -38), (78, -38), (80, -36.5), (80, -31), (77, -29.5), (76, -26), (74, -26)], 96)
    m.lathe('trim', [(80.1, -36), (80.8, -35.4), (80.8, -33.6), (80.1, -33)], 96)
    rng = np.random.default_rng(7)
    spots = []
    while len(spots) < 150:   # 나무 — 서로 안 겹치게, 성곽 길은 비운다
        r, t = 27 + 45 * math.sqrt(rng.random()), rng.random() * 2 * math.pi
        x, y = r * math.cos(t), r * math.sin(t)
        if r > 72 or abs(r - 45 - 6 * math.sin(3 * t)) < 3.4 or (-.5 < math.atan2(y, x) < .5 and r < 41) or any((x - a) ** 2 + (y - b) ** 2 < 16 for a, b in spots):
            continue
        spots.append((x, y))
        h, z = 5.5 + 3.5 * rng.random(), top(r) - .6
        m.lathe('leaf', [(2.5, z + h * .18), (1.5, z + h * .55), (1.8, z + h * .5), (0, z + h)], 7, at=(x, y))
        m.lathe('deck', [(.4, z), (.4, z + h * .25)], 5, at=(x, y))
    ring = [(r * math.cos(t), r * math.sin(t), top(r)) for t in (2 * math.pi * i / 72 for i in range(73)) for r in (45 + 6 * math.sin(3 * t),)]
    for i, (p, q) in enumerate(zip(ring, ring[1:])):   # 한양도성 성곽 — 여장이 얹힌 담
        up = lambda a, h: (a[0], a[1], a[2] + h)
        m.beam('stone', up(p, .8), up(q, .8), 1.4, 3.4, side=(p[0], p[1], 0))
        if i % 2 == 0:
            m.beam('wall', up(p, 3.0), up(q, 3.0), 1.0, 1.2, caps=True, side=(p[0], p[1], 0))
    # 발치 건물 · 광장
    m.lathe('stone', [(22, -1.4), (22, .5), (0, .5)], 48)
    m.lathe('glass', [(15.6, .5), (15.6, 5.2)], 40)
    m.lathe('trim', [(16.6, 5.2), (16.8, 6.4), (14.6, 6.6)], 40)
    m.lathe('glass', [(12.6, 6.6), (12.6, 10.4)], 40)
    m.lathe('trim', [(13.6, 10.4), (13.8, 11.4), (11, 11.8), (5.4, 13)], 40)
    for i in range(20):
        t = 2 * math.pi * i / 20
        m.beam('trim', (15.9 * math.cos(t), 15.9 * math.sin(t), .5), (15.9 * math.cos(t), 15.9 * math.sin(t), 5.2), .45)
    # 몸통 — 위로 가늘어지는 통과 여덟 골
    m.lathe('wall', [(6.0, 11), (5.4, 30), (4.9, 60), (4.7, 96)], 32)
    for i in range(8):
        t = 2 * math.pi * (i + .5) / 8
        at = lambda r, z: (r * math.cos(t), r * math.sin(t), z)
        for (r0, z0), (r1, z1) in zip([(6.1, 11), (5.5, 30), (5.0, 60)], [(5.5, 30), (5.0, 60), (4.8, 97)]):
            m.beam('trim', at(r0, z0), at(r1, z1), .8, .5, side=(-math.sin(t), math.cos(t), 0))
    for z in (28, 46, 64, 82):
        m.lathe('deck', [(5.1, z), (5.75, z + .1), (5.75, z + 1), (5.1, z + 1.1)], 32)
    # 전망대 — 아래로 오므린 받침, 유리 층과 테가 번갈아
    m.lathe('wall', [(4.7, 95), (6, 98), (9.2, 101.5), (12.4, 104)], 48)
    z = 104.0
    for r, glassy, h in ((13.0, 0, 1.3), (12.5, 1, 3.4), (13.4, 0, 1.2), (12.9, 1, 3.4), (13.6, 0, 1.2), (12.7, 1, 3.2), (13.2, 0, 1.2), (10.4, 1, 3.4), (11.2, 0, 1.1), (8.0, 1, 3.0), (8.8, 0, 1.0)):
        m.lathe('glass' if glassy else 'trim', [(r, z), (r, z + h)] if glassy else [(r - 1.6, z), (r, z + .15), (r, z + h - .15), (r - 3.4, z + h)], 48)
        if glassy:
            for i in range(24):
                t = 2 * math.pi * i / 24
                m.beam('deck', ((r + .08) * math.cos(t), (r + .08) * math.sin(t), z), ((r + .08) * math.cos(t), (r + .08) * math.sin(t), z + h), .28)
        z += h
    m.lathe('wall', [(5.4, z), (5.2, 132), (3.4, 133.4), (0, 133.6)], 32)
    # 철탑 — 마디마다 색을 바꾼다
    half = lambda q: np.interp(q, [133, 196, 222], [2.7, 1.25, .7])
    lv = np.linspace(133, 222, 23)
    for j, (z0, z1) in enumerate(zip(lv, lv[1:])):
        mat = 'trim' if (j // 3) % 2 else 'frame'
        a, b = half(z0), half(z1)
        for k in range(4):
            P = lambda x, y, w: turned((x, y, w), k)
            m.beam(mat, P(a, a, z0), P(b, b, z1), .5)
            m.beam(mat, P(-a, a, z0), P(b, b, z1), .24)
            m.beam(mat, P(a, a, z0), P(-b, b, z1), .24)
            m.beam(mat, P(-b, b, z1), P(b, b, z1), .3)
    m.lathe('frame', [(.45, 221), (.4, 230), (.12, 235), (0, 236)], 10)
    for q, r in ((150, 4.0), (166, 3.6), (182, 3.0), (198, 2.4), (212, 1.9)):
        m.lathe('trim', [(r - .7, q), (r, q), (r, q + .5), (r - .7, q + .5)], 20)
    for t, q in ((.4, 141), (2.4, 143.5), (4.3, 141.5), (1.4, 157), (3.6, 159)):   # 접시 안테나
        c = (3.6 * math.cos(t), 3.6 * math.sin(t), q)
        m.beam('wall', c, (4.7 * math.cos(t), 4.7 * math.sin(t), q), 2.4, 2.4, caps=True)
    # 봉수대 다섯 굴뚝 · 팔각정
    for i in range(5):
        x, y = 30 + (i % 2) * 1.2, -11 + i * 4.4
        z = top(math.hypot(x, y)) - 1
        m.lathe('stone', [(1.9, z), (1.6, z + 4), (1.1, z + 6), (.7, z + 6)], 12, at=(x, y))
        m.lathe('glass', [(.7, z + 5.9), (0, z + 6.6)], 8, at=(x, y))
    x, y = -29.5, 9.0
    z = top(math.hypot(x, y)) - .6
    m.lathe('stone', [(5.2, z - 1), (5.2, z + .9), (0, z + .9)], 8, at=(x, y))
    for i in range(8):
        t = 2 * math.pi * i / 8
        m.beam('frame', (x + 3.9 * math.cos(t), y + 3.9 * math.sin(t), z + .9), (x + 3.9 * math.cos(t), y + 3.9 * math.sin(t), z + 5), .6)
    m.lathe('trim', [(4.3, z + 4.8), (4.3, z + 5.4)], 8, at=(x, y))
    m.lathe('roof', [(3.8, z + 5.2), (6.4, z + 5.6), (6.2, z + 5.9), (3.6, z + 7.2), (1.6, z + 8.8), (.4, z + 10.2), (0, z + 10.4)], 8, at=(x, y))
    return m


def bigben():
    """빅벤(엘리자베스 타워) — 96.3 m, 한 변 12.2 m, 문자판 지름 6.9 m · 가운데 54.9 m(https://en.wikipedia.org/wiki/Big_Ben). 층 높이는 어림."""
    m = Mesh()
    H = 6.1
    ground(m, 27, -5)
    for half, z0, z1, mat in ((10.5, 0, .7, 'stone'), (9.3, .7, 1.4, 'stone'), (8.1, 1.4, 2.2, 'stone')):
        m.box(mat, -half, half, -half, half, z0, z1)
    m.box('wall', -H + .5, H - .5, -H + .5, H - .5, 2.2, 48)
    m.box('wall', -7.0, 7.0, -7.0, 7.0, 2.2, 7.4)
    courses = [7.4, 13.6, 19.8, 26, 32.2, 38.4, 44.6]
    for k in range(4):
        F = face(k, H - .5, H - .5)
        for u in (-3.05, -1.02, 1.02, 3.05):   # 세로 골
            m.plate('wall', F, u - .22, u + .22, 7.4, 48, 0, .5)
        for z in courses:
            m.plate('trim', F, -H, H, z - .35, z + .35, 0, .75)
        for z in courses[:-1]:
            for u in (-4.05, -2.03, 0, 2.03, 4.05):
                m.pane('glass' if (u == 0) or (z in (13.6, 32.2) and abs(u) > 3) else 'deck', F, u, z + 1.2, 1.15, 4.3, .06)
        G = face(k, 7.0, 7.0)   # 맨 아래 층
        m.plate('trim', G, -7.2, 7.2, 6.9, 7.6, 0, .4)
        for u in (-4.2, 0, 4.2):
            m.pane('deck', G, u, 2.4, 2.2, 4.0, .06)
        # 시계 층 — 받침 띠, 네모 틀, 문자판
        C = face(k, 6.9, 6.9)
        m.quad('trim', face(k, H, H)(-H, 46.4, 0), face(k, H, H)(H, 46.4, 0), C(6.9, 48.6, 0), C(-6.9, 48.6, 0))
        m.plate('trim', C, -6.9, 6.9, 48.6, 49.6, 0, .35)
        m.plate('trim', C, -6.9, 6.9, 59.8, 60.8, 0, .35)
        for i in range(9):   # 시계 아래 작은 아치 줄
            m.pane('deck', C, -4.4 + 1.1 * i, 49.7, .6, 1.2, .06)
        for s in (-1, 1):
            m.plate('trim', C, *sorted((s * 4.15, s * 4.6)), 50.8, 59.4, 0, .4)
        for v in (50.8, 59.0):
            m.plate('trim', C, -4.6, 4.6, v, v + .45, 0, .4)
        R, o, n = 3.45, 54.95, 48
        ring = lambda r, i, d: C(r * math.sin(2 * math.pi * i / n), o - r * math.cos(2 * math.pi * i / n), d)
        for i in range(n):
            m.quad('glass', C(0, o, .3), ring(R / 2, i, .3), ring(R / 2, i + 1, .3), C(0, o, .3))
            m.quad('glass', ring(R / 2, i, .3), ring(R, i, .3), ring(R, i + 1, .3), ring(R / 2, i + 1, .3))
            for r0, r1, d in ((R, R + .42, .55), (R * .60, R * .64, .36), (R * .9, R * .93, .36)):
                m.quad('trim' if r0 >= R else 'deck', ring(r0, i, d), ring(r1, i, d), ring(r1, i + 1, d), ring(r0, i + 1, d))
            m.quad('trim', ring(R + .42, i, 0), ring(R + .42, i + 1, 0), ring(R + .42, i + 1, .55), ring(R + .42, i, .55))
        spoke = lambda a, r0, r1, w, d, mat: m.quad(mat, *(C(r * math.sin(a) + s * w * math.cos(a), o + r * math.cos(a) - s * w * math.sin(a), d) for r, s in ((r0, -1), (r0, 1), (r1, 1), (r1, -1))))
        for i in range(12):
            spoke(math.pi * i / 6, R * .66, R * .88, .13, .37, 'deck')
        spoke(math.radians(305), -.5, R * .60, .2, .46, 'deck')     # 시침 10시 10분
        spoke(math.radians(60), -.8, R * .92, .13, .5, 'deck')      # 분침
        for su in (-1, 1):
            for sv in (-1, 1):
                m.plate('trim', C, *sorted((su * 3.2, su * 4.0)), *sorted((o + sv * 3.2, o + sv * 4.0)), 0, .25)
        # 종루 — 뾰족한 구멍 일곱
        B = face(k, 6.2, 6.2)
        for i in range(7):
            u = -4.5 + 1.5 * i
            m.pane('deck', B, u, 61.8, 1.05, 5.6, .05)
            m.plate('trim', B, u - .86, u - .64, 61, 68, 0, .4)
        m.plate('trim', B, 5.14, 5.36, 61, 68, 0, .4)
        m.plate('trim', B, -6.7, 6.7, 68, 69, -.2, .6)
        for i in range(12):   # 난간 톱니
            m.plate('trim', B, -5.9 + i, -5.45 + i, 69, 69.8, .1, .5)
        # 아래 지붕의 작은 창
        for v, us in ((70.6, (-2.6, 0, 2.6)), (73.8, (-1.4, 1.4))):
            for u in us:
                f = np.interp(v, [69, 78], [6.0, 3.1])
                D = face(k, f - .5, f - .5)
                m.plate('roof', D, u - .5, u + .5, v, v + 1.5, 0, .75)
                m.pane('glass', D, u, v + .2, .6, 1.2, .8)
                m.quad('trim', D(u - .7, v + 1.5, .85), D(u + .7, v + 1.5, .85), D(u, v + 2.6, .85), D(u - .35, v + 2.05, .85))
        L = face(k, 2.7, 2.7)   # 등불 층
        for u in (-1.8, -.6, .6, 1.8):
            m.pane('glass', L, u, 79.4, .9, 3.5, .05)
        m.plate('trim', L, -3, 3, 78.2, 79, -.2, .45)
        m.plate('trim', L, -3, 3, 83.1, 83.9, -.2, .45)
        for u in (-1.2, 0, 1.2):
            m.beam('trim', L(u, 83.9, 0), L(u, 84.9, 0), .16)
    m.box('wall', -6.9, 6.9, -6.9, 6.9, 48.6, 61)
    m.box('wall', -6.2, 6.2, -6.2, 6.2, 61, 68.4)
    sq = lambda h: [(-h, -h), (h, -h), (h, h), (-h, h)]
    m.frustum('roof', sq(6.1), sq(4.3), 69, 73.6)
    m.frustum('roof', sq(4.3), sq(3.0), 73.6, 78.2)
    m.box('wall', -2.7, 2.7, -2.7, 2.7, 78.2, 83.5)
    m.frustum('roof', sq(2.9), sq(1.25), 83.9, 88)
    m.frustum('roof', sq(1.25), sq(.28), 88, 93.4)
    m.lathe('trim', [(.3, 93.2), (.75, 93.6), (.75, 94.1), (.2, 94.6), (.12, 96), (0, 96.3)], 10)
    m.beam('trim', (-.6, 0, 95.2), (.6, 0, 95.2), .16)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * 5.55, sy * 5.55)
            m.lathe('wall', [(1.35, 2.2), (1.35, 47)], 8, at=c, phase=math.pi / 8)
            for z in courses:
                m.lathe('trim', [(1.35, z - .4), (1.6, z - .3), (1.6, z + .3), (1.35, z + .4)], 8, at=c, phase=math.pi / 8)
            c = (sx * 6.6, sy * 6.6)
            m.lathe('wall', [(.6, 46.4), (1.15, 48.4), (1.15, 61)], 8, at=c, phase=math.pi / 8)
            m.lathe('trim', [(1.15, 60.6), (1.4, 60.8), (1.4, 61.4), (.8, 61.8), (.62, 64.6), (0, 67.6)], 8, at=c, phase=math.pi / 8)
            c = (sx * 6.1, sy * 6.1)
            m.lathe('trim', [(.8, 61), (.8, 69.6), (.95, 69.8), (.6, 70.4), (0, 74.2)], 8, at=c, phase=math.pi / 8)
            m.lathe('trim', [(.36, 78.6), (.36, 84.2), (0, 86.6)], 6, at=(sx * 2.8, sy * 2.8))
    return m


def towerbridge():
    """타워 브리지 — 가운데 61 m 가 열리고 옆 82 m 씩은 매단 다리, 위 통로 43.6 m(https://en.wikipedia.org/wiki/Tower_Bridge). 가운데 두 날개를 들어 배가 지난다. 탑 모양 · 층은 어림."""
    m = Mesh()
    ground(m, 153, -14, 0, 'water', rim=.96)
    for s in (-1, 1):   # 두 강기슭
        a = math.acos(124 / 146.6)
        arc = [(146.6 * math.cos(t), s * 146.6 * math.sin(t)) for t in np.linspace(-a, a, 17)]
        arc = [(s * x, y) for x, y in arc]
        for p, q in zip(arc, arc[1:]):
            m.quad('stone', (s * 124, 0, 5), (*p, 5), (*q, 5), ((s * 124 + q[0]) / 2, q[1] / 2, 5))
            m.quad('stone', (*p, 0), (*q, 0), (*q, 5), (*p, 5))
        p, q = arc[-1], arc[0]
        m.quad('stone', (*p, 0), (*q, 0), (*q, 5), (*p, 5))
    oct_ = math.pi / 8
    for s in (-1, 1):
        cx = s * 40.5
        # 교각 — 물길 쪽이 뾰족한 돌섬
        hexa = lambda g: [(cx - 10.5 - g, -19 - g), (cx, -29 - g), (cx + 10.5 + g, -19 - g), (cx + 10.5 + g, 19 + g), (cx, 29 + g), (cx - 10.5 - g, 19 + g)]
        m.frustum('stone', hexa(1.2), hexa(0), 0, 8.6)
        m.frustum('trim', hexa(.7), hexa(.7), 8.6, 9.6)
        hx, hy = 8.0, 9.5
        for k in range(4):
            F = face(k, hx, hy, cx)
            wide = hy if k % 2 == 0 else hx
            if k % 2 == 0:   # 찻길이 지나는 큰 아치
                m.arched('wall', F, 2 * hy, 14.4, 10.5, 12, hx, 12, base=9.6)
                for a0, a1 in ((i, i + 1) for i in range(12)):
                    q = lambda i, r: F(-r * math.cos(math.pi * i / 12), 9.6 + 6.75 + r * math.sin(math.pi * i / 12), .3)
                    m.quad('trim', q(a0, 5.25), q(a1, 5.25), q(a1, 6.0), q(a0, 6.0))
            else:
                m.quad('wall', F(-hx, 9.6, 0), F(hx, 9.6, 0), F(hx, 24, 0), F(-hx, 24, 0))
                for u in (-3.6, 0, 3.6):
                    m.pane('glass', F, u, 12, 1.9, 6.4, .08)
            m.quad('wall', F(-wide, 24, 0), F(wide, 24, 0), F(wide, 50, 0), F(-wide, 50, 0))
            for z in (24, 32.6, 41.2, 49.6):
                m.plate('trim', F, -wide, wide, z - .4, z + .5, 0, .55)
            for z in (25.8, 34.4):
                for u in (-4.6, -1.55, 1.55, 4.6):
                    m.pane('glass', F, u, z, 1.7, 5.2, .08)
                    m.plate('trim', F, u - 1.1, u + 1.1, z - .5, z - .1, 0, .35)
            for u in (-4.6, 0, 4.6):
                m.pane('glass', F, u, 43, 1.8, 5, .08)
            # 지붕의 박공
            m.plate('wall', F, -2.6, 2.6, 50, 54, -2, .2)
            m.quad('wall', F(-2.6, 54, .2), F(2.6, 54, .2), F(0, 58.4, .2), F(-1.3, 56.2, .2))
            m.pane('glass', F, 0, 51, 1.8, 4.4, .3)
            for e in (-1, 1):
                m.beam('trim', F(e * 2.9, 53.7, .2), F(0, 58.7, .2), .5)
                m.quad('roof', *((F(-2.6, 54, .2), F(0, 58.4, .2), F(0, 58.4, -5), F(-2.6, 54, -5)) if e < 0 else (F(0, 58.4, .2), F(2.6, 54, .2), F(2.6, 54, -5), F(0, 58.4, -5))))
        m.frustum('roof', [(cx - 7.6, -9), (cx + 7.6, -9), (cx + 7.6, 9), (cx - 7.6, 9)], [(cx - 1.4, -2.6), (cx + 1.4, -2.6), (cx + 1.4, 2.6), (cx - 1.4, 2.6)], 50, 62)
        m.frustum('trim', [(cx - 1.7, -2.9), (cx + 1.7, -2.9), (cx + 1.7, 2.9), (cx - 1.7, 2.9)], [(cx - 1.3, -2.4), (cx + 1.3, -2.4), (cx + 1.3, 2.4), (cx - 1.3, 2.4)], 61.8, 62.8)
        for y in (-2.2, 2.2):
            m.lathe('trim', [(.35, 62.6), (.15, 64), (0, 65.5)], 6, at=(cx, y))
        for sx in (-1, 1):   # 네 모퉁이 작은 탑
            for sy in (-1, 1):
                c = (cx + sx * 8, sy * 9.5)
                m.lathe('wall', [(2.0, 9.6), (2.0, 52)], 8, at=c, phase=oct_)
                for z in (24, 32.6, 41.2, 51.4):
                    m.lathe('trim', [(2.0, z - .5), (2.35, z - .3), (2.35, z + .5), (2.0, z + .7)], 8, at=c, phase=oct_)
                m.lathe('roof', [(2.3, 52), (1.0, 56.4), (.2, 60)], 8, at=c, phase=oct_)
                m.lathe('trim', [(.3, 59.6), (.5, 60), (.12, 60.6), (0, 62)], 6, at=c)
        # 바깥 작은 탑(다리 끝)
        ax = s * 138
        m.box('stone', ax - 6, ax + 6, -14, 14, 0, 9.6)
        for k in range(4):
            F = face(k, 4.5, 11, ax)
            if k % 2 == 0:
                m.arched('wall', F, 22, 14, 10.5, 11, 4.5, 10, base=9.6)
            else:
                m.quad('wall', F(-4.5, 9.6, 0), F(4.5, 9.6, 0), F(4.5, 23.6, 0), F(-4.5, 23.6, 0))
                m.pane('glass', F, 0, 13, 1.9, 6, .08)
            w = 11 if k % 2 == 0 else 4.5
            m.plate('trim', F, -w, w, 22.8, 24, -.2, .5)
        m.frustum('roof', [(ax - 4.5, -11), (ax + 4.5, -11), (ax + 4.5, 11), (ax - 4.5, 11)], [(ax - .5, -7), (ax + .5, -7), (ax + .5, 7), (ax - .5, 7)], 24, 30)
        for sx in (-1, 1):
            for sy in (-1, 1):
                c = (ax + sx * 4.5, sy * 11)
                m.lathe('wall', [(1.4, 9.6), (1.4, 26)], 8, at=c, phase=oct_)
                m.lathe('roof', [(1.7, 26), (0, 31.5)], 8, at=c, phase=oct_)
        # 옆 다리 — 바닥 · 난간 · 이층 사슬 · 매단 줄
        x0, x1, low = 48.5, 133.5, 108.0
        X = lambda x, y, z: (s * x, y, z)
        m.box('deck', *sorted((s * x0, s * x1)), -9, 9, 8.4, 9.6)
        for y in (-9, 9):
            m.beam('trim', X(x0, y, 9), X(x1, y, 9), .5, 1.4, side=(0, 1, 0))
            m.beam('frame', X(x0, y, 11.2), X(x1, y, 11.2), .3)
            for x in np.arange(x0 + 2, x1, 3.0):
                m.beam('frame', X(x, y, 9.6), X(x, y, 11.2), .22)
            def chord(x, up):
                if x <= low:
                    f = (x - x0) / (low - x0)
                    return 41 + (12.6 - 41) * f - (7.5 if not up else 1.2) * 4 * f * (1 - f)
                f = (x - low) / (x1 - low)
                return 12.6 + (23 - 12.6) * f - (2.6 if not up else .2) * 4 * f * (1 - f)
            xs = list(np.linspace(x0, low, 15)) + list(np.linspace(low, x1, 8))[1:]
            for i, (a, b) in enumerate(zip(xs, xs[1:])):
                for up in (False, True):
                    m.beam('frame', X(a, y, chord(a, up)), X(b, y, chord(b, up)), .8)
                m.beam('frame', X(a, y, chord(a, i % 2 == 0)), X(b, y, chord(b, i % 2 == 1)), .4)
                m.beam('frame', X(b, y, chord(b, False)), X(b, y, chord(b, True)), .4)
                if chord(b, False) > 11.4:
                    m.beam('frame', X(b, y, 9.6), X(b, y, chord(b, False)), .3)
        # 들린 날개 — 탑 앞에서 38도
        a, L = math.radians(38), 30.0
        Q = lambda t, y, d: (s * (32.5 - t * math.cos(a) + d * math.sin(a)), y, 9.4 + t * math.sin(a) + d * math.cos(a))
        m.beam('deck', Q(-1, 0, 0), Q(L, 0, 0), 15, 1.0, caps=True, side=(0, 1, 0))
        for y in (-7.4, 7.4):
            m.beam('trim', Q(-1, y, 0), Q(L, y, 0), .6, 1.7, caps=True, side=(0, 1, 0))
            m.beam('frame', Q(0, y, 2.2), Q(L, y, 2.2), .3)
            for t in np.arange(1, L, 2.4):
                m.beam('frame', Q(t, y, .5), Q(t, y, 2.2), .2)
        for y in (-5, 0, 5):
            for t in range(6):   # 밑살
                m.beam('frame', Q(2 + 4.6 * t, y - 2, -.9), Q(6.6 + 4.6 * t, y + 2, -.9), .35)
        m.beam('deck', (s * 32.5, 0, 9), (s * 48.5, 0, 9), 18, 1.2, side=(0, 1, 0))
    # 위 통로 둘 — 살 난간
    for y in (-5.6, 5.6):
        m.box('deck', -32.5, 32.5, y - 1.7, y + 1.7, 41.4, 42)
        m.box('roof', -32.5, 32.5, y - 1.9, y + 1.9, 46.2, 46.8)
        m.box('glass', -32.5, 32.5, y - 1.2, y + 1.2, 42.6, 45.6)
        for e in (-1, 1):
            for z in (41.6, 46.2):
                m.beam('trim', (-32.5, y + e * 1.8, z), (32.5, y + e * 1.8, z), .55)
            xs = np.linspace(-32.5, 32.5, 17)
            for a, b in zip(xs, xs[1:]):
                m.beam('frame', (a, y + e * 1.8, 41.6), (b, y + e * 1.8, 46.2), .28)
                m.beam('frame', (b, y + e * 1.8, 41.6), (a, y + e * 1.8, 46.2), .28)
                m.beam('trim', (b, y + e * 1.8, 41.6), (b, y + e * 1.8, 46.2), .3)
    # 지나는 배
    hull = lambda w, l: [(-w, -l), (0, -l - 5 * w / 3), (w, -l), (w, l), (-w, l)]
    m.frustum('wall', hull(3.2, 13), hull(4, 15), 0, 3.4)
    m.frustum('trim', hull(4.2, 15.2), hull(4.2, 15.2), 3.4, 3.9)
    m.box('deck', -2.4, 2.4, -1, 10, 3.9, 6.6)
    m.box('glass', -2.5, 2.5, 0, 4, 5, 6)
    m.lathe('trim', [(1.0, 6.6), (.9, 11), (0, 11)], 12, at=(0, 6))
    m.beam('frame', (0, -5, 3.9), (0, -5, 18), .4)
    return m


def colosseum():
    """콜로세움 — 189 × 156 m · 바깥벽 48 m · 무대 87 × 55 m · 한 층 아치 80칸(https://en.wikipedia.org/wiki/Colosseum). 바깥벽은 지금처럼 북쪽만 온전하게, 층 높이는 어림."""
    m = Mesh()
    A, B, N = 94.5, 78.0, 80
    ground(m, 107, -9, 0, 'stone', rim=.95)
    t = np.linspace(0, 2 * math.pi, 7201)
    run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(A * np.cos(t)), np.diff(B * np.sin(t))))])

    def at(s, off):   # 둘레를 한 바퀴 1 로 잰 자리 s, 바깥벽에서 안으로 -off
        a = np.interp((s % 1) * run[-1], run, t)
        n = np.array([B * math.cos(a), A * math.sin(a)])
        n /= np.linalg.norm(n)
        return np.array([A * math.cos(a), B * math.sin(a)]) + n * off

    def bay(i, off):   # 한 칸의 벽면 — 바깥에서 볼 때 오른쪽 = 도는 쪽
        p, q = at(i / N, off), at((i + 1) / N, off)
        mid, w = (p + q) / 2, np.linalg.norm(q - p)
        u = (q - p) / w
        n = np.array([u[1], -u[0]])
        return (lambda x, z, d: (*(mid + u * x + n * d), z)), (lambda x, z, d: (*(mid - u * x - n * d), z)), w

    floors = [(0, 11), (11, 22.4), (22.4, 33.8)]
    first, last = 6, 40   # 온전한 바깥벽(북쪽)
    for i in range(first, last):
        F, _, w = bay(i, 0)
        _, K, wi = bay(i, -3.6)
        for f, (z0, z1) in enumerate(floors):
            m.arched('wall', F, w + .02, z1 - z0, 4.3, 7.4, 3.6, 8, base=z0)
            m.arched('wall', K, wi + .02, z1 - z0, 4.2, 7.35, 0, 8, base=z0)
            m.plate('trim', F, -w / 2, w / 2, z1 - 1.5, z1 - .3, 0, 1.0)
            m.plate('trim', F, -2.7, -2.15, z0, z0 + 5.3, 0, .25)
            m.plate('trim', F, 2.15, 2.7, z0, z0 + 5.3, 0, .25)
            m.plate('wall', F, -w / 2 - .55, -w / 2 + .55, z0, z1 - 1.5, 0, .9)
            m.plate('trim', F, -w / 2 - .8, -w / 2 + .8, z1 - 2.5, z1 - 1.6, 0, 1.1)
        m.quad('wall', F(-w / 2, 33.8, 0), F(w / 2, 33.8, 0), F(w / 2, 48, 0), F(-w / 2, 48, 0))
        m.quad('wall', K(-wi / 2, 33.8, 0), K(wi / 2, 33.8, 0), K(wi / 2, 48, 0), K(-wi / 2, 48, 0))
        m.quad('trim', F(-w / 2, 48, 0), F(w / 2, 48, 0), F(w / 2, 48, -3.6), F(-w / 2, 48, -3.6))
        m.plate('wall', F, -w / 2 - .45, -w / 2 + .45, 33.8, 46.4, 0, .5)
        m.plate('trim', F, -w / 2, w / 2, 46.4, 48, 0, 1.1)
        if i % 2 == 0:
            m.plate('deck', F, -.9, .9, 38, 40.6, 0, .12)
        for u in (-1.8, 0, 1.8):
            m.plate('trim', F, u - .3, u + .3, 42.4, 43.4, 0, .8)
    for i, step, d in ((first, 1, 0), (last, -1, 1)):   # 끊긴 자리 — 비스듬한 버팀벽
        z = [48, 34, 21, 10, 0]
        for j in range(4):
            q0, q1 = i - step * j, i - step * (j + 1)
            p0, p1 = at(q0 / N, 0), at(q1 / N, 0)
            r0, r1 = at(q0 / N, -3.6), at(q1 / N, -3.6)
            o, n_ = [(*p0, 0), (*p1, 0), (*p1, z[j + 1]), (*p0, z[j])], [(*r1, 0), (*r0, 0), (*r0, z[j]), (*r1, z[j + 1])]
            for quad in (o, n_):
                m.quad('stone', *(quad if d else quad[::-1]))
            c = [(*p0, z[j]), (*p1, z[j + 1]), (*r1, z[j + 1]), (*r0, z[j])]
            m.quad('stone', *(c if d else c[::-1]))
    # 안쪽 벽 — 두 층 아치에 군데군데 남은 셋째 층
    for i in range(N):
        F, K, w = bay(i, -11)
        for z0, z1 in floors[:2]:
            m.arched('wall', F, w + .02, z1 - z0 - .4, 3.9, 7.0, 2.4, 7, dark='deck', base=z0)
            m.plate('trim', F, -w / 2, w / 2, z1 - 1.3, z1 - .4, 0, .6)
        ruin = 22 + (4.6 if first <= i < last else 0) + 2.0 * math.sin(i * 1.7) * (i % 3 > 0) + 1.6 * (i % 7 == 0)
        m.quad('wall', F(-w / 2, 22, 0), F(w / 2, 22, 0), F(w / 2, ruin, 0), F(-w / 2, ruin, 0))
        for e in (-1, 1):
            c = [F(e * w / 2, 22, 0), F(e * w / 2, 22, -2.4), F(e * w / 2, ruin, -2.4), F(e * w / 2, ruin, 0)]
            m.quad('wall', *(c if e > 0 else c[::-1]))
        m.quad('wall', F(-w / 2, ruin, 0), F(w / 2, ruin, 0), F(w / 2, ruin, -2.4), F(-w / 2, ruin, -2.4))
        m.quad('wall', F(w / 2, 19, -2.4), F(-w / 2, 19, -2.4), F(-w / 2, ruin, -2.4), F(w / 2, ruin, -2.4))
    # 바깥벽과 안쪽 벽 사이 회랑 바닥
    for i in range(first, last):
        for z in (11, 22):
            p, q, r, s = at(i / N, -3.6), at((i + 1) / N, -3.6), at((i + 1) / N, -11), at(i / N, -11)
            m.quad('stone', (*p, z), (*q, z), (*r, z), (*s, z))
    # 객석 — 계단 고리(바깥 타원에서 무대 타원으로)
    a0, b0, a1, b1, rows, seg = A - 13.4, B - 13.4, 43.5, 27.5, 13, 120
    ell = lambda f, a: ((a0 + (a1 - a0) * f) * math.cos(a), (b0 + (b1 - b0) * f) * math.sin(a))
    for i in range(seg):
        t0, t1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        aisle = i % 10 == 0
        for j in range(rows):
            f0, f1 = j / rows, (j + 1) / rows
            z0, z1 = 20.5 - (20.5 - 4.6) * f0, 20.5 - (20.5 - 4.6) * f1
            mat = 'deck' if aisle else 'trim' if j in (4, 9) else 'stone'
            m.quad(mat, (*ell(f0, t0), z0), (*ell(f0, t1), z0), (*ell(f1, t1), z0), (*ell(f1, t0), z0))
            m.quad('wall', (*ell(f1, t1), z1), (*ell(f1, t0), z1), (*ell(f1, t0), z0), (*ell(f1, t1), z0))
        m.quad('wall', (*ell(1, t1), 0), (*ell(1, t0), 0), (*ell(1, t0), 4.6), (*ell(1, t1), 4.6))
        # 무대 — 한쪽은 마루, 한쪽은 지하 벽이 드러난 자리
        m.quad('deck', (0, 0, .2), (*ell(1, t0), .2), (*ell(1, t1), .2), (np.array(ell(1, t1)) / 2).tolist() + [.2])
    for y in np.arange(-22, 23, 4.4):
        x = 43.5 * math.sqrt(max(0, 1 - (y / 27.5) ** 2)) - 1.5
        if x > 4:
            m.beam('wall', (-x, y, 1.6), (min(12, x), y, 1.6), 1.0, 2.8, caps=True, side=(0, 1, 0))
            for q in np.arange(-x + 6, min(12, x) - 1, 11.0):
                m.beam('stone', (q, y, 1.4), (q, y + 4.4, 1.4), .7, 2.2, side=(1, 0, 0)) if y < 20 else None
    seg = 32
    for i in range(seg):   # 되살린 마루 한 조각
        y0, y1 = -27 + 54 * i / seg, -27 + 54 * (i + 1) / seg
        x = lambda y: 43.4 * math.sqrt(max(0, 1 - (y / 27.5) ** 2))
        if x((y0 + y1) / 2) > 14:
            m.quad('trim', (14, y0, 3.1), (max(14, x(y0)), y0, 3.1), (max(14, x(y1)), y1, 3.1), (14, y1, 3.1))
    m.quad('deck', (14, 26, .2), (14, -26, .2), (14, -26, 3.1), (14, 26, 3.1))
    return m


def pyramids():
    """기자 피라미드 셋 — 쿠푸 138.5 m(밑변 230.3) · 카프레 136.4 m(215.3) · 멘카우레 61 m(102.2 × 104.6)
    (https://en.wikipedia.org/wiki/Great_Pyramid_of_Giza · Pyramid_of_Khafre · Pyramid_of_Menkaure). 크기 비례는 그대로, 서로의 거리만 0.65 배로 줄여 한 무대에 올렸다."""
    m = Mesh()
    off = np.array([145.0, 226.0])
    ground(m, 462, -40, 0, 'stone', rim=.96)

    def pyramid(cx, cy, half, full, now, steps, casing=None, mat='wall'):
        """half = 밑변 반, full = 뾰족했을 때 높이, now = 지금 높이, casing = 겉돌이 남은 높이"""
        sq = lambda h: [(cx - h[0], cy - h[1]), (cx + h[0], cy - h[1]), (cx + h[0], cy + h[1]), (cx - h[0], cy + h[1])]
        half = np.array(half if isinstance(half, tuple) else (half, half), float)
        stop = casing or now
        for i in range(steps):
            z0, z1 = stop * i / steps, stop * (i + 1) / steps
            h = half * (1 - z0 / full)
            m.frustum('stone' if i == 0 else mat, sq(h), sq(h * .997), z0, z1)
        if casing:
            m.frustum('trim', sq(half * (1 - casing / full) * 1.1), sq(half * (1 - now / full) + .2), casing, now)
        return sq

    k = lambda x, y: (x + off[0], y + off[1])
    great = k(0, 0)
    pyramid(*great, 115.15, 146.6, 138.5, 44)
    m.box('trim', great[0] - 6, great[0] + 6, great[1] - 6, great[1] + 6, 138.4, 139.4)
    khafre = k(-213, -231)
    pyramid(*khafre, 107.6, 143.5, 136.4, 32, casing=104)
    menk = k(-370, -484)
    pyramid(*menk, (51.1, 52.3), 65, 61, 20)
    m.box('stone', menk[0] - 53, menk[0] + 53, menk[1] - 54, menk[1] + 54, 0, 8)
    for i in range(3):   # 왕비의 작은 피라미드
        pyramid(great[0] + 152, great[1] + 56 - i * 52, 21, 30, 22 + 3 * (i == 2), 8)
        pyramid(menk[0] - 34 + i * 42, menk[1] - 80, 15, 28, 20 + 6 * (i == 2), 8)
    for c, w in ((great, 128), (khafre, 120), (menk, 64)):   # 둘레 담 · 동쪽 사당과 참배길
        for q in range(4):
            a, b = turned((w, -w, 1.6), q), turned((w, w, 1.6), q)
            m.beam('trim', (a[0] + c[0], a[1] + c[1], 1.6), (b[0] + c[0], b[1] + c[1], 1.6), 3, 3.2)
        m.box('wall', c[0] + w - 4, c[0] + w + 16, c[1] - 15, c[1] + 15, 0, 7)
    m.beam('deck', (khafre[0] + 134, khafre[1], 1.2), (khafre[0] + 300, khafre[1] - 46, 1.2), 9, 2.4, side=(0, 1, 0))
    # 참배길 끝 대스핑크스 — 앉은 사자 몸, 머리쓰개, 앞발
    x, y = khafre[0] + 318, khafre[1] - 34
    m.box('stone', x - 38, x + 44, y - 16, y + 16, 0, 1.5)
    m.frustum('wall', [(x - 32, y - 8.5), (x + 14, y - 8.5), (x + 14, y + 8.5), (x - 32, y + 8.5)], [(x - 27, y - 5.5), (x + 11, y - 5.5), (x + 11, y + 5.5), (x - 27, y + 5.5)], 1.5, 13)
    for s in (-1, 1):
        m.box('wall', x + 12, x + 38, y + s * 7 - 2.6, y + s * 7 + 2.6, 1.5, 5.6)
        m.box('wall', x - 34, x - 14, y + s * 9.5 - 2.6, y + s * 9.5 + 2.6, 1.5, 7)
    m.frustum('wall', [(x + 4, y - 5), (x + 15, y - 5), (x + 15, y + 5), (x + 4, y + 5)], [(x + 5, y - 3.4), (x + 13, y - 3.4), (x + 13, y + 3.4), (x + 5, y + 3.4)], 12, 17)
    m.frustum('trim', [(x + 3, y - 6.4), (x + 12, y - 6.4), (x + 12, y + 6.4), (x + 3, y + 6.4)], [(x + 4.5, y - 3.6), (x + 12.4, y - 3.6), (x + 12.4, y + 3.6), (x + 4.5, y + 3.6)], 13.5, 24.5)
    m.box('wall', x + 11, x + 14.6, y - 3.4, y + 3.4, 15.5, 22.6)
    return m


def cairotower():
    """카이로 타워 — 187 m, 연꽃 모양 살창으로 감싼 통(https://en.wikipedia.org/wiki/Cairo_Tower). 굵기 · 살 간격은 어림."""
    m = Mesh()
    ground(m, 54, -9)
    m.lathe('stone', [(34, 0), (34, 1.2), (30, 1.2), (30, 2.4), (26, 2.4), (26, 3.6), (0, 3.6)], 48)
    m.lathe('glass', [(15.5, 3.6), (15.5, 9)], 40)
    m.lathe('trim', [(17.4, 9), (17.6, 10.2), (14, 10.6), (9, 10.8)], 40)
    for i in range(20):
        t = 2 * math.pi * i / 20
        m.beam('trim', (16.3 * math.cos(t), 16.3 * math.sin(t), 3.6), (16.3 * math.cos(t), 16.3 * math.sin(t), 9.1), .55)
    r = lambda z: float(np.interp(z, [10, 25, 50, 80, 105, 120, 130, 138, 144, 148], [8.4, 7.7, 7.0, 6.6, 6.6, 7.0, 7.9, 9.3, 11.0, 12.4]))
    m.lathe('wall', [(4.8, 10), (4.6, 142)], 32)
    m.lathe('deck', [(4.9, 40), (4.9, 41)], 32)
    n, turn = 16, 26   # 엇갈려 감는 살 — 한 살이 16칸, 마름모가 위로 길다
    zs = np.linspace(10.6, 148, turn + 1)
    on = lambda i, z, g=0.0: ((r(z) + g) * math.cos(2 * math.pi * i / n), (r(z) + g) * math.sin(2 * math.pi * i / n), z)
    for i in range(n):
        for j, (z0, z1) in enumerate(zip(zs, zs[1:])):
            for s in (-.5, .5):
                a = i + (j % 2) * .5
                zm = (z0 + z1) / 2
                side = (math.cos(2 * math.pi * a / n), math.sin(2 * math.pi * a / n), 0)
                m.beam('frame', on(a, z0), on(a + s / 2, zm), .85, .5, side=side)
                m.beam('frame', on(a + s / 2, zm), on(a + s, z1), .85, .5, side=side)
    for z in (10.6, 148):
        m.lathe('trim', [(r(z) - .6, z - .5), (r(z) + .5, z - .4), (r(z) + .5, z + .6), (r(z) - .6, z + .7)], 48)
    for i in range(n):   # 꼭대기 꽃잎 끝
        a = 2 * math.pi * (i + (turn % 2) * .5) / n
        p = lambda q, z: (q * math.cos(a), q * math.sin(a), z)
        m.beam('trim', p(12.4, 148), p(13.8, 151.4), 1.0, .5, side=(-math.sin(a), math.cos(a), 0))
    # 전망대와 도는 식당
    m.lathe('wall', [(4.6, 138), (8.4, 144), (11.2, 148.4)], 40)
    m.lathe('deck', [(11.8, 148.4), (0, 148.4)], 40)
    z = 148.4
    for rad, mat, h in ((9.6, 'glass', 3.4), (10.6, 'trim', .9), (8.8, 'glass', 3.2), (9.8, 'trim', .9), (7.0, 'glass', 2.8), (8.0, 'trim', .8)):
        m.lathe(mat, [(rad, z), (rad, z + h)] if mat == 'glass' else [(rad - 1.6, z), (rad, z + .1), (rad, z + h - .1), (rad - 3.6, z + h)], 40)
        if mat == 'glass':
            for i in range(20):
                t = 2 * math.pi * i / 20
                m.beam('deck', ((rad + .08) * math.cos(t), (rad + .08) * math.sin(t), z), ((rad + .08) * math.cos(t), (rad + .08) * math.sin(t), z + h), .3)
        z += h
    m.lathe('wall', [(4.8, z), (4.2, z + 3), (2.2, z + 3.6), (1.8, z + 4)], 24)
    m.lathe('frame', [(1.2, z + 3.8), (1.0, z + 12), (.55, z + 12.4), (.45, 181), (.12, 186), (0, 187)], 12)
    for q, w in ((z + 6, 2.2), (z + 8.6, 2.0), (z + 11.2, 1.8), (z + 15, 1.3)):
        m.lathe('trim', [(.4, q), (w, q), (w, q + .45), (.4, q + .45)], 16)
    for i in range(24):   # 둘레 정원
        t = 2 * math.pi * (i + .5) / 24
        c = (42 * math.cos(t), 42 * math.sin(t))
        m.lathe('deck', [(.4, 0), (.3, 4.4)], 5, at=c)
        m.lathe('leaf', [(.6, 4.2), (2.5, 4.6), (1.5, 6), (0, 6.8)], 8, at=c)
    return m


MODELS = {'paris-eiffeltower': eiffeltower, 'seoul-namsantower': namsantower, 'london-bigben': bigben, 'london-towerbridge': towerbridge,
          'rome-colosseum': colosseum, 'cairo-pyramids': pyramids, 'cairo-cairotower': cairotower}
