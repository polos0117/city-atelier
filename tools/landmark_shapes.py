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


def liberty():
    """자유의 여신상 — 땅에서 횃불 끝까지 93 m, 동상 46 m, 뒤꿈치에서 머리 끝 34 m, 머리 5.26 m, 받침은 밑 18.9 m · 위 12 m 네모뿔대
    (https://en.wikipedia.org/wiki/Statue_of_Liberty). 별 모양 기단은 반지름을 줄였고, 옷 주름 · 얼굴은 어림."""
    m = Mesh()
    ground(m, 56, -7, 0, 'grass')
    star = lambda r, g: [((r if i % 2 else r * .76) * math.cos(math.pi * i / 11 + .14) * g, (r if i % 2 else r * .76) * math.sin(math.pi * i / 11 + .14) * g) for i in range(22)]
    m.frustum('stone', star(44, 1), star(44, .97), 0, 8.5)
    m.frustum('trim', star(44, .985), star(44, .985), 8.5, 9.4)
    m.frustum('grass', star(41, .97), star(41, .97), 9.3, 9.6)
    sq = lambda h: [(-h, -h), (h, -h), (h, h), (-h, h)]
    for h, z0, z1 in ((19, 9.6, 12), (16.5, 12, 14.6), (14, 14.6, 17.2), (11.8, 17.2, 19.8)):
        m.frustum('stone', sq(h), sq(h - .3), z0, z1)
    # 받침 — 도리스 문 · 원판 줄 · 기둥 선 발코니 · 전망대
    half = lambda z: float(np.interp(z, [19.8, 46.9], [9.45, 6.0]))
    m.frustum('wall', sq(9.45), sq(half(31)), 19.8, 31)
    m.frustum('wall', sq(half(31) - 1.3), sq(half(41) - 1.3), 31, 41)
    m.frustum('wall', sq(half(41)), sq(half(44)), 41, 44)
    for z, g, h in ((19.8, .5, 1.0), (30.4, .45, .9), (40.6, .5, 1.0), (43.6, 1.3, .9)):
        m.frustum('trim', sq(half(z) + g), sq(half(z) + g), z, z + h)
    m.frustum('wall', sq(5.9), sq(5.7), 44.5, 46.2)
    m.frustum('patina', sq(5.5), sq(5.3), 46.2, 46.9)
    for k in range(4):
        F = lambda u, v, d, k=k: face(k, half(v), half(v))(u, v, d)
        m.pane('deck', F, 0, 20.8, 2.6, 5.2, .1, 0)
        for s in (-1, 1):
            m.plate('trim', F, s * 1.8 - .4, s * 1.8 + .4, 20.8, 26, 0, .5)
        m.plate('trim', F, -2.6, 2.6, 26, 26.8, 0, .7)
        for i in range(10):
            u = -6.1 + 12.2 * i / 9
            ring = [F(u + .5 * math.cos(math.pi * j / 5), 28.7 + .5 * math.sin(math.pi * j / 5), .3) for j in range(10)]
            back = [F(u + .5 * math.cos(math.pi * j / 5), 28.7 + .5 * math.sin(math.pi * j / 5), -.2) for j in range(10)]
            m.loft('trim', [back, ring], (False, True))
        for u in (-6.9, -5.6, -2.7, -.9, .9, 2.7, 5.6, 6.9):   # 발코니 기둥 — 모서리는 쌍기둥
            w = .62 if abs(u) > 5 else .42
            m.beam('wall', F(u * half(36) / 8.0, 31.2, -.6), F(u * half(36) / 8.0, 40.7, -.6), w * 1.7, w * 1.7)
        G = lambda u, v, d, k=k: face(k, half(v) - 1.3, half(v) - 1.3)(u, v, d)
        for u in (-1.75, 0, 1.75):
            m.pane('glass', G, u, 32.2, 1.1, 6.2, .1)
        m.plate('trim', F, -4, 4, 31.2, 32.4, -.3, .1)
        for i in range(13):   # 전망대 난간
            m.beam('trim', F(-6.9 + 1.15 * i, 44.4, 1.1), F(-6.9 + 1.15 * i, 45.5, 1.1), .16)
        m.beam('trim', F(-7.4, 45.5, 1.1), F(7.4, 45.5, 1.1), .2)
    # 옷자락 — 앞은 -y. h = 뒤꿈치에서 잰 높이
    Z, n = 46.9, 132
    wx = lambda h: np.interp(h, [0, 4, 10, 16, 20, 23.5, 25.6, 26.8, 27.8, 28.8], [4.9, 4.5, 4.5, 4.6, 4.5, 4.5, 3.9, 2.5, 1.35, 1.15])
    wy = lambda h: np.interp(h, [0, 4, 10, 16, 20, 23.5, 25.6, 26.8, 27.8, 28.8], [4.4, 4.0, 3.7, 3.6, 3.5, 3.4, 2.6, 1.9, 1.35, 1.15])
    def robe(h, t, g=0.0, lean=0.0):
        a = np.interp(h, [0, 6, 16, 22, 26, 27.5], [.085, .075, .05, .04, .02, 0])
        f = 1 + a * (math.cos(15 * t + lean * h) + .4 * math.cos(22 * t + 1.3 + .5 * lean * h))
        knee = .55 * math.exp(-((h - 9) / 4.5) ** 2) * math.exp(-((math.atan2(math.sin(t + 1.95), math.cos(t + 1.95))) / .42) ** 2)   # 앞으로 내민 무릎
        return ((wx(h) + g) * f * math.cos(t), (wy(h) + g + knee * 1.6) * f * math.sin(t), Z + h)
    ts = [2 * math.pi * i / n for i in range(n)]
    m.loft('patina', [[robe(h, t) for t in ts] for h in (0, 1.2, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 24.6, 25.6, 26.3, 26.9, 27.5, 28.2, 29.2)], (True, False))
    hem = lambda t: 12.2 + 4.6 * math.cos(t - .5)   # 어깨에서 비스듬히 두른 겉옷
    m.loft('patina', [[robe(hem(t) + (26.0 - hem(t)) * f, t, g, .55) for t in ts] for f, g in ((0, .1), (0, .62), (.2, .58), (.4, .55), (.6, .5), (.8, .4), (.93, .25), (1, .02))])
    # 오른팔과 횃불(보는 쪽에서 왼쪽)
    P = lambda x, y, h: (x, y, Z + h)
    m.tube('patina', [P(-2.4, .1, 24.6), P(-3.6, 0, 26.2), P(-4.5, -.1, 28.6), P(-5.0, -.2, 31.4), P(-5.2, -.25, 32.6)], [2.0, 2.0, 1.75, 1.6, 1.75], 14)
    m.tube('patina', [P(-5.1, -.2, 31.5), P(-5.5, -.35, 34.4), P(-5.75, -.5, 37.2)], [1.05, .95, .66], 12)
    m.blob('patina', P(-5.8, -.55, 38.0), (.85, .8, 1.1), 12, 7)
    for i in range(4):
        m.beam('patina', P(-6.45, -.9 + .02 * i, 37.4 + .42 * i), P(-5.2, -1.35, 37.4 + .42 * i), .36, .36, caps=True)
    c = (-5.8, -.6)
    m.lathe('patina', [(.2, Z + 35.6), (.42, Z + 36), (.42, Z + 39.6), (.8, Z + 40.2), (1.9, Z + 41.0), (1.95, Z + 41.4), (1.2, Z + 41.45), (1.15, Z + 42.4), (1.45, Z + 42.7), (.9, Z + 42.8)], 16, at=c)
    for i in range(12):
        t = math.pi * i / 6
        m.beam('patina', (c[0] + 1.85 * math.cos(t), c[1] + 1.85 * math.sin(t), Z + 41.3), (c[0] + 1.85 * math.cos(t), c[1] + 1.85 * math.sin(t), Z + 42.3), .13)
    m.lathe('patina', [(1.8, Z + 42.25), (1.95, Z + 42.3), (1.95, Z + 42.45), (1.8, Z + 42.5)], 16, at=c)
    flame = lambda h, r: [(c[0] + r * (1 + .16 * math.cos(5 * t + h * 1.6)) * math.cos(t) + .12 * math.sin(h * 1.5), c[1] + r * (1 + .16 * math.cos(5 * t + h * 1.6)) * math.sin(t), Z + h) for t in (2 * math.pi * i / 20 for i in range(20))]
    m.loft('glass', [flame(h, r) for h, r in ((42.7, .9), (43.2, 1.25), (43.8, 1.28), (44.5, .95), (45.2, .55), (46.0, .06))], (True, True))
    # 왼팔과 서판
    m.tube('patina', [P(2.4, .1, 24.8), P(3.7, .1, 25.4), P(5.2, .2, 22.8), P(5.9, .1, 19.6)], [1.9, 1.95, 1.75, 1.6], 14)
    m.tube('patina', [P(5.9, .2, 19.6), P(6.0, -1.8, 18.2), P(5.6, -3.8, 17.6)], [1.45, 1.1, .7], 12)
    m.blob('patina', P(5.4, -4.4, 17.8), (.75, .9, .6), 12, 7)
    a, b = np.array(P(5.9, -4.3, 17.3)), np.array(P(4.7, -3.3, 24.2))
    m.beam('patina', a, b, 4.1, .62, caps=True, side=(.75, .9, 0))
    u = np.array([.75, .9, 0]) / math.hypot(.75, .9)
    v = np.cross((b - a) / np.linalg.norm(b - a), u)
    v = v if v[1] < 0 else -v
    for e in (-1, 1):
        m.beam('trim', a + u * e * 1.85 + v * .34, b + u * e * 1.85 + v * .34, .2)
    for f in (.1, .4, .52, .64, .9):
        w = 1.85 if f in (.1, .9) else 1.1
        q = a + (b - a) * f + v * .34
        m.beam('trim', q - u * w, q + u * w, .2)
    # 머리 — 얼굴 · 머리채 · 일곱 살 왕관
    m.tube('patina', [P(0, 0, 27.6), P(0, -.1, 29.6)], [1.25, 1.05], 14)
    m.blob('patina', P(0, -.15, 31.05), (1.45, 1.6, 2.3), 20, 12)
    m.blob('patina', P(0, .3, 31.75), (1.82, 1.85, 2.0), 20, 10)
    m.blob('patina', P(0, 1.8, 30.6), (.85, .8, .95), 12, 7)
    for s in (-1, 1):
        m.blob('patina', P(s * 1.35, -.1, 30.6), (.42, .8, 1.15), 10, 6)
        m.blob('patina', P(s * .55, -1.52, 31.2), (.27, .16, .13), 8, 5)
        m.beam('patina', P(s * .15, -1.72, 31.5), P(s * .95, -1.45, 31.55), .2, .2, caps=True)
    m.tube('patina', [P(0, -1.6, 31.6), P(0, -1.98, 30.75), P(0, -1.6, 30.6)], [.14, .26, .16], 8)
    m.beam('patina', P(-.38, -1.62, 30.05), P(.38, -1.62, 30.05), .2, .18, caps=True)
    band = lambda r, h: [(r * 1.12 * math.cos(t), .25 + r * 1.12 * math.sin(t), Z + h - .28 * math.sin(t)) for t in (2 * math.pi * i / 28 for i in range(28))]
    m.loft('patina', [band(1.55, 32.0), band(1.78, 32.1), band(1.86, 32.9), band(1.6, 33.0)])
    for i in range(15):
        t = -math.pi / 2 + (i - 7) * .17
        q = lambda e, h, r=1.87 * 1.12: (r * math.cos(t + e), .25 + r * math.sin(t + e), Z + h - .28 * math.sin(t + e))
        m.quad('glass', q(-.055, 32.3), q(.055, 32.3), q(.055, 32.75), q(-.055, 32.75))
    for i in range(7):
        a = math.radians(-78 + 26 * i)
        d = np.array([math.sin(a), -.18, math.cos(a)])
        d /= np.linalg.norm(d)
        o = np.array(P(0, -.35, 32.3)) + d * 1.5
        m.tube('patina', [o, o + d * 1.4, o + d * 3.5], [.34, .27, .04], 4)
    return m


def tiled_roof(m, side, ox, oy, ix, iy, ze, zt, lift, soffit, sg=1.0, step=.84, tile='roof', ridge='wall', under='patina', rafter=.95):
    """휜 기와지붕 — (ox, oy) 처마, (ix, iy) 위 끝. sg < 1 이면 거기서 합각이 서는 팔작"""
    bx, by = lambda s: ox + (ix - ox) * min(1, s / sg), lambda s: oy + (iy - oy) * s
    def S(k, u, s, dz=0.0):   # u = 그 높이 폭에 대한 비율
        c = abs(u) ** 3 * max(0, 1 - s / sg)
        half, d = (bx(s), by(s)) if k % 2 == 0 else (by(s), bx(s))
        z = ze + (zt - ze) * (.5 * s + .5 * s * s) + lift * c * max(0, 1 - s / sg) + dz
        return side(k, u * half * (1 + .03 * c), d * (1 + .03 * c), z)
    for k in range(4):
        end = 1.0 if k % 2 == 0 else sg
        ss, us = np.linspace(0, end, 8 if end > .9 else 5), np.linspace(-1, 1, 21)
        if k % 2 == 0 and sg < 1:
            ss = np.unique(np.concatenate([np.linspace(0, sg, 5), np.linspace(sg, 1, 5)]))
        for s0, s1 in zip(ss, ss[1:]):
            for u0, u1 in zip(us, us[1:]):
                m.quad(tile, S(k, u0, s0), S(k, u1, s0), S(k, u1, s1), S(k, u0, s1))
        half = (lambda s: bx(s)) if k % 2 == 0 else by
        wide = half(0)
        for x in np.arange(-math.floor(wide / step) * step, wide, step):   # 기왓골
            pts = [S(k, x / half(s), s, .1) for s in ss if abs(x) <= half(s) + 1e-6]
            for p, q in zip(pts, pts[1:]):
                m.beam(tile, p, q, .4 * step if step != .84 else .34, .22, side=side(k, 1, 0, 0))
        for u0, u1 in zip(us, us[1:]):   # 처마 끝 · 서까래 밑
            m.quad('trim', S(k, u0, 0, -.34), S(k, u1, 0, -.34), S(k, u1, 0), S(k, u0, 0))
            wx_, wy_ = soffit
            In = lambda u: side(k, u * (wx_ if k % 2 == 0 else wy_), wy_ if k % 2 == 0 else wx_, ze + .55)
            m.quad(under, In(u0), In(u1), S(k, u1, 0, -.34), S(k, u0, 0, -.34))
        for u in np.linspace(-.985, .985, int(wide * 2 / rafter)):
            m.beam('red', side(k, u * (soffit[0] if k % 2 == 0 else soffit[1]), soffit[1] if k % 2 == 0 else soffit[0], ze + .5), S(k, u, 0, -.42), .2, .2, caps=True)
    for k in (0, 2):   # 추녀마루 · 잡상
        for u in (-1, 1):
            hs = np.linspace(.02, sg, 8)
            pts = [np.array(S(k, u, s, .3)) for s in hs]
            for p, q in zip(pts, pts[1:]):
                m.beam(ridge, p, q, .5, .75, caps=True)
            for j in range(7):
                p = np.array(S(k, u, .05 + sg * .055 * j, .88))
                m.blob('deck', p, (.17, .17, .3), 6, 4)
            p = np.array(S(k, u, .05 + sg * .055 * 8, 1.0))
            m.blob('deck', p, (.3, .3, .5), 7, 5)
    if sg < 1:   # 합각 · 용마루 · 취두
        for s in (-1, 1):
            k = 1 if s > 0 else 3
            zb = S(0, 0, sg)[2]
            w = by(sg)
            prof = [(by(q), S(0, 0, q)[2]) for q in np.linspace(sg, 1, 6)]
            for (w0, z0), (w1, z1) in zip(prof, prof[1:]):
                m.quad('red', side(k, -w0, ix - .7, z0), side(k, w0, ix - .7, z0), side(k, w1, ix - .7, z1), side(k, -w1, ix - .7, z1))
                for e in (-1, 1):
                    m.beam('wall', side(k, e * w0, ix - .1, z0 + .3), side(k, e * w1, ix - .1, z1 + .3), .5, .7, caps=True)
            m.beam('patina', side(k, -w * .72, ix - .62, zb + .5), side(k, w * .72, ix - .62, zb + .5), .2, .5)
            m.blob('trim', side(k, 0, ix - .62, zb + 1.7), (.5, .5, .5), 10, 6)
            m.tube('deck', [(s * (ix - .5), 0, zt + .5), (s * (ix - .1), 0, zt + 1.5), (s * (ix - .7), 0, zt + 2.2)], [.55, .5, .2], 8)
        m.box('wall', -ix, ix, -.34, .34, zt - .2, zt + 1.0)


def gyeongbokgung():
    """경복궁 근정전 — 앞 · 옆 다섯 칸씩, 도리칸 22 · 21 · 17척 · 보칸 11 · 17척 · 기둥 16척, 두 층 월대 위 이층 팔작지붕, 추녀마루마다 잡상 일곱
    (https://ko.wikipedia.org/wiki/근정전). 1척 = 0.3075 m 로 셈했고 지붕 높이 · 월대 크기는 어림. 난간 동물상은 작은 덩이로만."""
    m = Mesh()
    ground(m, 41, -5, 0, 'stone')
    chi = .3075
    xs = np.cumsum([0, 17, 21, 22, 21, 17]) * chi
    ys = np.cumsum([0, 17, 11, 11, 11, 17]) * chi
    xs, ys = xs - xs[-1] / 2, ys - ys[-1] / 2
    HX, HY, ST = xs[-1], ys[-1], 1.75
    side = lambda k, u, d, z: [(u, -d, z), (d, u, z), (-u, d, z), (-d, -u, z)][k]   # k = 0 앞(-y), 반시계로
    # 월대 두 층 — 난간 · 네 쪽 계단
    for i, (w, front, back) in enumerate(((25.5, 24, 19.5), (20.8, 18.6, 15.2))):
        z0, z1 = ST * i, ST * (i + 1)
        m.box('stone', -w, w, -front, back, z0, z1 - .35)
        m.box('trim', -w - .3, w + .3, -front - .3, back + .3, z1 - .35, z1)
        for k in range(4):
            reach, far = (w, (front, back)[k // 2]) if k % 2 == 0 else (None, w)
            lo, hi = (-reach, reach) if k % 2 == 0 else ((-front, back) if k == 1 else (-back, front))
            gap = 4.2 if k == 0 else 2.0
            mid = 0 if k % 2 == 0 else (-3.0 if k == 1 else 3.0)
            Q = lambda u, d, z, k=k, far=far: side(k, u, far + d, z)
            for a, b in ((lo, mid - gap), (mid + gap, hi)):
                cnt = max(2, int(round((b - a) / 2.3)))
                us = np.linspace(a, b, cnt + 1)
                for u in us:
                    m.beam('stone', Q(u, -.2, z1), Q(u, -.2, z1 + 1.15), .36, .36, caps=True)
                for u in (us[0], us[-1]):   # 귀퉁이 · 계단 옆 돌짐승
                    q = Q(u, -.2, z1 + 1.35)
                    m.blob('trim', q, (.34, .34, .34), 8, 5)
                    m.blob('trim', (q[0], q[1], q[2] + .4), (.2, .2, .22), 7, 5)
                m.beam('stone', Q(a, -.2, z1 + .85), Q(b, -.2, z1 + .85), .24)
                for u in (us[:-1] + us[1:]) / 2:
                    m.beam('stone', Q(u, -.2, z1), Q(u, -.2, z1 + .75), .3)
            for j in range(6):   # 계단
                d0, zt = .3 + .36 * (6 - j), z0 + ST * (j + 1) / 7
                for a, b in ((mid - gap, mid - .9), (mid + .9, mid + gap)) if k == 0 else ((mid - gap, mid + gap),):
                    pts = [Q(a, 0, 0), Q(b, 0, 0), Q(a, d0, 0), Q(b, d0, 0)]
                    X, Y = [p[0] for p in pts], [p[1] for p in pts]
                    m.box('stone', min(X), max(X), min(Y), max(Y), z0, zt)
            if k == 0:   # 가운데 답도
                m.quad('trim', Q(-.9, 2.5, z0 + .1), Q(.9, 2.5, z0 + .1), Q(.9, .2, z1 + .02), Q(-.9, .2, z1 + .02))
    for x0, x1, h in ((-1.6, 1.6, .16), (-3.6, -1.6, .08), (1.6, 3.6, .08)):   # 어도 · 품계석
        m.box('trim' if h > .1 else 'wall', x0, x1, -37.2, -26.6, 0, h)
    for s in (-1, 1):
        for i in range(5):
            m.box('stone', s * 7 - .22, s * 7 + .22, -35.5 + 2.1 * i, -35.2 + 2.1 * i, 0, 1.0)
    # 몸채
    F0 = 2 * ST + .55
    m.box('stone', -HX - 1.3, HX + 1.3, -HY - 1.3, HY + 1.3, 2 * ST, F0)
    top = F0 + 16 * chi
    def storey(hx, hy, px, py, z0, z1, doors):
        m.box('deck', -hx + .5, hx - .5, -hy + .5, hy - .5, z0, z1 + 1.4)
        for k in range(4):
            us, d = (px, hy) if k % 2 == 0 else (py, hx)
            for u in us:
                m.tube('red', [side(k, u, d, z0), side(k, u, d, z1)], [.34, .31], 10, False)
            m.beam('patina', side(k, us[0], d, z1 - .3), side(k, us[-1], d, z1 - .3), .5, .6)
            m.beam('red', side(k, us[0], d, z1 - .85), side(k, us[-1], d, z1 - .85), .26, .3)
            for a, b in zip(us, us[1:]):
                a, b = a + .32, b - .32
                sill = z0 + (1.1 if doors else .25)
                G = lambda u, v, e: side(k, u, d - .25 + e, v)
                m.plate('red', G, a, b, z0, sill, -.2, .05)
                m.quad('glass', G(a, sill, 0), G(b, sill, 0), G(b, z1 - .95, 0), G(a, z1 - .95, 0))
                for u in np.linspace(a, b, 5 if b - a > 4 else 4):
                    m.beam('red', G(u, sill, .05), G(u, z1 - .95, .05), .2)
                for u in np.linspace(a, b, 13 if b - a > 4 else 9):
                    m.beam('patina', G(u, sill, .02), G(u, z1 - .95, .02), .06)
                for v in np.linspace(sill + .3, z1 - 1.25, 5 if doors else 3):
                    m.beam('patina', G(a, v, .02), G(b, v, .02), .08)
            cnt = int(round((us[-1] - us[0]) / 1.4))   # 다포 — 기둥 사이에도 촘촘한 공포
            for u in np.linspace(us[0], us[-1], cnt + 1):
                for j in range(3):
                    w = .34 + .22 * j
                    m.beam('patina' if j % 2 == 0 else 'red', side(k, u, d - .3, z1 + .22 + .42 * j), side(k, u, d + .35 + .42 * j, z1 + .22 + .42 * j), w, .3, caps=True)
            m.beam('trim', side(k, us[0] - .4, d + .1, z1 + 1.5), side(k, us[-1] + .4, d + .1, z1 + 1.5), .4, .24)
    storey(HX, HY, xs, ys, F0, top, True)
    ux, uy = HX - 2.7, HY - 2.7
    tiled_roof(m, side, HX + 3.5, HY + 3.5, ux + .1, uy + .1, top + 1.25, top + 4.5, 1.5, (HX + .9, HY + .9))
    up = top + 4.2
    storey(ux, uy, np.linspace(-ux, ux, 6), np.linspace(-uy, uy, 4), up, up + 2.5, False)
    tiled_roof(m, side, ux + 3.7, uy + 3.7, ux - 1.0, 0, up + 3.75, up + 10.4, 1.7, (ux + .9, uy + .9), .46)
    return m


def hanbittower():
    """한빛탑 — 93 m, 1993년. 첨성대를 본뜬 화강암 아랫단 · 고리 전망대 · 원뿔 윗부분(https://ko.wikipedia.org/wiki/한빛탑).
    층 비례는 위키백과 사진에서 재었다(고리 반지름 18 m · 높이 31~41 m). 탑의 글자는 넣지 않는다."""
    m = Mesh()
    ground(m, 36, -6, 0, 'stone')
    m.lathe('water', [(31.5, .25), (24.5, .25)], 72)
    for r in (31.5, 24.5):
        m.lathe('trim', [(r - .3, 0), (r + .3, 0), (r + .3, .6), (r - .3, .6), (r - .3, .2)], 72)
    for i in range(28):   # 바닥 분수
        t = 2 * math.pi * i / 28
        m.lathe('glass', [(.16, .2), (.1, 2.4 + 1.2 * (i % 2)), (0, 2.8 + 1.2 * (i % 2))], 5, at=(28 * math.cos(t), 28 * math.sin(t)))
    m.lathe('stone', [(15, 0), (15, .5), (14, .5), (14, 1), (13, 1), (13, 1.5), (0, 1.5)], 48)
    low = lambda z: float(np.interp(z, [1.5, 12, 22, 31], [10.6, 9.4, 8.3, 7.6]))
    n, notch = 48, .17   # 네 쪽에 세로 홈 — 홈 사이 네 덩이를 화강암 단으로 쌓는다
    zs = np.linspace(1.5, 31, 20)
    for q in range(4):
        a0, a1 = q * math.pi / 2 + notch, (q + 1) * math.pi / 2 - notch
        ts = np.linspace(a0, a1, 13)
        C = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z)
        for j, (z0, z1) in enumerate(zip(zs, zs[1:])):
            r0, r1 = low(z0), low(z0) - .06
            nxt = low(z1)
            for i, (t0, t1) in enumerate(zip(ts, ts[1:])):
                g = .06 if (i + j) % 2 else 0   # 돌 켜가 보이게 조금씩
                m.quad('wall', C(r0 - g, t0, z0), C(r0 - g, t1, z0), C(r1 - g, t1, z1 - .16), C(r1 - g, t0, z1 - .16))
                m.quad('stone', C(r1 - g, t0, z1 - .16), C(r1 - g, t1, z1 - .16), C(nxt - .22, t1, z1), C(nxt - .22, t0, z1))
            for t, s in ((a0, -1), (a1, 1)):
                c = [C(r0 - 2.2, t, z0), C(r0, t, z0), C(r1, t, z1), C(r1 - 2.2, t, z1)]
                m.quad('stone', *(c if s < 0 else c[::-1]))
    m.lathe('deck', [(low(z) - 2.0, z) for z in (1.5, 12, 22, 31)], n)
    for q in range(4):   # 홈 속 은빛 관과 붉은 살
        t = q * math.pi / 2
        o, e = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])
        at = lambda r, u, z: o * r + e * u + np.array([0, 0, z])
        for a, b in zip((1.5, 12, 22), (12, 22, 32)):
            for s in (-1, 1):
                m.tube('steel', [at(low(a) - .8, s * 1.0, a), at(low(b) - .8, s * 1.0, b)], [.42, .42], 8, False)
                m.beam('red', at(low(a) - .5, s * .42, a), at(low(b) - .5, s * .42, b), .14)
        for z in np.arange(2.4, 31, .95):
            m.beam('red', at(low(z) - .5, -.42, z), at(low(z) - .5, .42, z), .16)
    # 고리 전망대 — 살대로 떠받친 도넛
    m.lathe('steel', [(7.4, 30), (8.4, 31.4), (8.4, 33.4), (12.6, 34.2)], n)
    for i in range(32):
        t = 2 * math.pi * i / 32
        C = lambda r, z: (r * math.cos(t), r * math.sin(t), z)
        sd = (-math.sin(t), math.cos(t), 0)
        m.beam('steel', C(8.2, 31.2), C(14.2, 32.2), .28, .3, side=sd)
        m.beam('steel', C(8.2, 33.4), C(12.4, 32.0), .2, side=sd)
        arc = [(14.2, 32.2), (16.4, 33.0), (17.7, 34.8), (18.0, 36.6), (17.5, 38.6), (16.2, 40.2), (14.6, 41.0)]
        for p, q in zip(arc, arc[1:]):
            m.beam('trim', C(p[0] + .12, p[1]), C(q[0] + .12, q[1]), .42, .34, side=sd)
    m.lathe('trim', [(11.8, 32.0), (14.2, 31.9), (15.4, 32.5), (16.4, 33.0)], 64)
    m.lathe('glass', [(16.4, 33.0), (17.7, 34.8), (18.0, 36.6), (17.5, 38.6), (16.2, 40.2)], 64)
    m.lathe('trim', [(16.2, 40.2), (14.6, 41.1), (11, 41.5), (6, 41.6)], 64)
    m.lathe('deck', [(12, 34), (11.8, 32)], 64)
    for z, r in ((36.6, 18.05),):
        m.lathe('trim', [(r, z - .16), (r + .2, z - .1), (r + .2, z + .1), (r, z + .16)], 64)
    # 원뿔 — 마디마다 한 단씩 물러난다
    cone = [(41.5, 6.3, 54.2, 5.0), (56.0, 4.6, 73.2, 2.75), (73.2, 2.35, 83.6, 1.3)]
    for z0, r0, z1, r1 in cone:
        m.lathe('steel', [(r0, z0), (r1, z1), (r1 - .5, z1 + .12)], 36)
        for z in np.arange(z0 + 2.4, z1 - .5, 2.6):
            r = np.interp(z, [z0, z1], [r0, r1])
            m.lathe('trim', [(r, z - .07), (r + .09, z), (r, z + .07)], 36)
    m.lathe('glass', [(4.75, 54.2), (4.62, 56.0)], 36)
    for i in range(18):
        t = math.pi * i / 9
        m.beam('steel', (4.8 * math.cos(t), 4.8 * math.sin(t), 54.2), (4.68 * math.cos(t), 4.68 * math.sin(t), 56), .3)
    m.lathe('trim', [(1.3, 83.6), (1.45, 83.7), (1.45, 84), (1.0, 84.1), (.55, 88), (.12, 92.4), (0, 93)], 20)
    for q in range(4):   # 원뿔을 타고 오르는 띠
        t = q * math.pi / 2
        o, e = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])
        at = lambda r, u, z: o * r + e * u + np.array([0, 0, z])
        rr = lambda z: float(np.interp(z, [41.5, 54.2, 56, 73.2], [6.3, 5.0, 4.6, 2.75])) + .16
        for a, b in ((41.6, 54.2), (54.2, 56), (56, 73.2)):
            for s in (-1, 1):
                m.beam('trim', at(rr(a), s * .62, a), at(rr(b), s * .62, b), .16, .3, side=e)
            m.beam('deck', at(rr(a) - .02, 0, a), at(rr(b) - .02, 0, b), 1.1, .16, side=e)
        for z in np.arange(42, 73, .95):
            m.beam('red', at(rr(z) + .1, -.55, z), at(rr(z) + .1, .55, z), .2)
        for s in (-1, 1):   # 밑동의 은빛 날개
            m.beam('steel', at(6.7, s * 1.9, 41.4), at(6.2, s * 1.7, 45.4 - .8 * (s > 0)), 1.3, .5, caps=True, side=e)
    for i in range(26):
        t = 2 * math.pi * (i + .5) / 26
        c = (21 * math.cos(t), 21 * math.sin(t))
        if min(abs(math.sin(2 * t)), 1) > .3:
            m.lathe('leaf', [(.5, .1), (1.5, .8), (1.2, 2.2), (0, 3.4)], 8, at=c)
    return m


def greatwall():
    """만리장성 바다링 — 산마루를 타는 성벽과 망루(https://en.wikipedia.org/wiki/Badaling). 벽 폭 약 6 m · 높이 5~8 m
    (https://en.wikipedia.org/wiki/Great_Wall_of_China). 능선은 한 도막을 지어낸 모양이고 산 높이는 줄였다."""
    m = Mesh()
    R = 92.0
    m.lathe('base', [(0, -12), (94, -12), (96, -10.6), (96, -6.6), (93.4, -5.4), (92.6, -1), (R, 0)], 96)
    m.lathe('trim', [(96.1, -10), (96.9, -9.5), (96.9, -8), (96.1, -7.5)], 96)
    key = [(-1.12, -34, 22), (-.8, -20, 27), (-.5, 6, 41), (-.22, 18, 34), (.06, 2, 25), (.32, -18, 37), (.56, -14, 52), (.82, 10, 45), (1.12, 30, 30)]
    kx = np.array([k[0] * R for k in key])
    def smooth(vals, x):   # 부드러운 이음(캣멀 롬)
        i = int(np.clip(np.searchsorted(kx, x) - 1, 1, len(kx) - 3))
        f = np.clip((x - kx[i]) / (kx[i + 1] - kx[i]), 0, 1)
        a, b, c, d = vals[i - 1:i + 3]
        return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
    KY, KZ = np.array([k[1] for k in key], float), np.array([k[2] for k in key], float)
    fine = np.array([(x, smooth(KY, x), smooth(KZ, x)) for x in np.linspace(-R * .985, R * .985, 700)])
    def land(x, y):
        d2 = (fine[:, 0] - x) ** 2 + (fine[:, 1] - y) ** 2
        w = np.exp(-(d2 - d2.min()) / 90)
        crest, d = float((fine[:, 2] * w).sum() / w.sum()), math.sqrt(d2.min())
        fall = math.exp(-(max(0, d - 4.5) / 34) ** 1.35)
        rough = 2.6 * math.sin(x * .13 + 1.2 * math.sin(y * .09)) * math.cos(y * .15 + .6) + 1.5 * math.sin(x * .29 - y * .23)
        return 5 + (crest - 5) * fall + rough * min(1, max(0, d - 5) / 14)
    n, radii = 120, np.concatenate([[0.01], np.linspace(3.5, R, 30)])
    grid = [[(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)] for r in radii]
    grid = [[(x, y, land(x, y)) for x, y in ring] for ring in grid]
    def skin(a, b, c, d):
        q = np.cross(np.subtract(c, a), np.subtract(d, b))
        return 'rock' if q[2] / (np.linalg.norm(q) + 1e-9) < .66 else 'grass'
    for a, b in zip(grid, grid[1:]):
        for i in range(n):
            q = (b[i], b[(i + 1) % n], a[(i + 1) % n], a[i])
            m.quad(skin(*q), *q)
    for i in range(n):   # 잘린 산 옆면
        a, b = grid[-1][i], grid[-1][(i + 1) % n]
        f = lambda p, t: (p[0], p[1], p[2] * t)
        m.quad('rock', f(a, 0), f(b, 0), f(b, .55), f(a, .55))
        m.quad('wall', f(a, .55), f(b, .55), f(b, .97), f(a, .97))
        m.quad('leaf', f(a, .97), f(b, .97), b, a)
    # 성벽 — 고르게 다시 나눈 길
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    L = run[-1]
    path = lambda s: np.array([np.interp(s, run, fine[:, i]) for i in range(3)])
    def frame(s):
        a, b = path(max(0, s - .6)), path(min(L, s + .6))
        t = b - a
        t[2] = 0
        t /= np.linalg.norm(t)
        return path(s), np.array([-t[1], t[0], 0])   # 자리와 왼쪽
    up = np.array([0, 0, 1.0])
    N = int(L / 1.6)
    ss = np.linspace(0, L, N + 1)
    H = 5.6
    cuts = [frame(s) for s in ss]
    for i, ((p, u), (q, v)) in enumerate(zip(cuts, cuts[1:])):
        for e in (-1, 1):
            lo0, lo1, hi0, hi1 = p + u * e * 3.5 - up * 4, q + v * e * 3.5 - up * 4, p + u * e * 2.9 + up * H, q + v * e * 2.9 + up * H
            c = (lo0, lo1, hi1, hi0)
            m.quad('wall', *(c if e < 0 else c[::-1]))
            m.beam('trim', p + u * e * 2.95 + up * (H - .1), q + v * e * 2.95 + up * (H - .1), .34, .3, side=u)
            m.beam('wall', p + u * e * 2.65 + up * (H + .5), q + v * e * 2.65 + up * (H + .5), .5, 1.1, side=u)
            if i % 2 == 0:   # 여장
                a, b = p + u * e * 2.65 + up * (H + 1.45), q + v * e * 2.65 + up * (H + 1.45)
                m.beam('wall', a, b, .5, .95, caps=True, side=u)
        z = max(p[2], q[2]) + H   # 계단진 길바닥
        a, b, c, d = p - u * 2.5, q - v * 2.5, q + v * 2.5, p + u * 2.5
        for k in range(2):
            g0, g1 = k / 2, (k + 1) / 2
            zz = p[2] + (q[2] - p[2]) * (g0 + g1) / 2 + H
            l0, l1, r0, r1 = a + (b - a) * g0, a + (b - a) * g1, d + (c - d) * g0, d + (c - d) * g1
            m.quad('stone', (*l0[:2], zz), (*l1[:2], zz), (*r1[:2], zz), (*r0[:2], zz))
            step = (q[2] - p[2]) / 2
            f = [(*l1[:2], zz), (*r1[:2], zz), (*r1[:2], zz + step), (*l1[:2], zz + step)]
            m.quad('trim', *(f[::-1] if step > 0 else f))
    # 망루
    for frac, house in ((.265, False), (.655, True), (.035, False), (.93, False)):
        p, u = frame(L * frac)
        t = np.array([u[1], -u[0], 0])
        W, base, top = 4.9, p[2] - 5, p[2] + H + 5.2
        Q = lambda a, b, z: (*(p + t * a + u * b)[:2], z)
        ring = lambda g, z: [Q(-g, -g, z), Q(g, -g, z), Q(g, g, z), Q(-g, g, z)]
        m.loft('wall', [ring(W + .5, base), ring(W, p[2] + H - .5), ring(W, top)], (False, True))
        for z, h in ((p[2] + H - .5, .5), (top - .2, .45)):
            m.loft('trim', [ring(W, z), ring(W + .35, z + .05), ring(W + .35, z + h), ring(W, z + h + .05)])
        for k in range(4):
            F = lambda a, v, d, k=k: Q(*turned((W + d, a, 0), k)[:2], v)
            for a in (-2.7, 0, 2.7):
                if k % 2 == 0 and a == 0:
                    m.pane('deck', F, 0, p[2] + H, 1.7, 3.3, .1)
                else:
                    m.pane('deck', F, a, p[2] + H + 1.3, 1.2, 2.2, .1)
            m.plate('wall', F, -W, W, top + .2, top + 1.0, -.5, .02)
            for i in range(5):
                m.plate('wall', F, -W + 2.2 * i, -W + 2.2 * i + 1.1, top + 1.0, top + 1.8, -.5, .02)
                m.quad('trim', *(F(a, top + 1.8, d) for a, d in ((-W + 2.2 * i, .02), (-W + 2.2 * i + 1.1, .02), (-W + 2.2 * i + 1.1, -.5), (-W + 2.2 * i, -.5))))
        if house:   # 지붕 얹은 망루 방
            m.loft('red', [ring(2.6, top), ring(2.6, top + 2.8)])
            for k in range(4):
                m.pane('glass', lambda a, v, d, k=k: Q(*turned((2.6 + d, a, 0), k)[:2], v), 0, top + .3, 1.4, 2.1, .1)
            long = lambda a, b, z: [Q(-a, -b, z), Q(a, -b, z), Q(a, b, z), Q(-a, b, z)]
            m.loft('roof', [long(3.8, 3.8, top + 2.7), long(3.9, 3.9, top + 2.95), long(2.7, 1.8, top + 4.0), long(2.2, .15, top + 5.3)], (True, True))
            m.beam('trim', Q(-2.4, 0, top + 5.4), Q(2.4, 0, top + 5.4), .35, .4, caps=True)
    rng = np.random.default_rng(11)   # 숲
    spots = []
    for _ in range(4000):
        if len(spots) >= 260:
            break
        r, a = (R - 3) * math.sqrt(rng.random()), rng.random() * 2 * math.pi
        x, y = r * math.cos(a), r * math.sin(a)
        d = math.sqrt(((fine[:, 0] - x) ** 2 + (fine[:, 1] - y) ** 2).min())
        if d < 8.5 or math.sin(x * .07 + 2) * math.cos(y * .08) < -.25 or any((x - p) ** 2 + (y - q) ** 2 < 11 for p, q in spots):
            continue
        spots.append((x, y))
        h, z = 3.2 + 2.6 * rng.random(), land(x, y) - .4
        m.lathe('leaf', [(1.7, z + h * .15), (1.0, z + h * .55), (0, z + h)], 6, at=(x, y))
    return m


def arctriomf():
    """바르셀로나 개선문 — 높이 29.8 m · 너비 27.7 m · 깊이 12.4 m, 붉은 벽돌 · 돌 띠 조각 · 방패 두른 아치
    (https://en.wikipedia.org/wiki/Arc_de_Triomf). 아치 · 층 높이는 어림, 부조는 사람 모양 줄로만."""
    m = Mesh()
    ground(m, 27, -3.6, 0, 'stone')
    for i in range(9):   # 산책길 바닥 띠
        y = -20 + 5 * i
        w = math.sqrt(max(0, 23.5 ** 2 - y * y))
        m.box('trim', -min(w, 5), min(w, 5), y - .12, y + .12, 0, .06)
    HW, HD, OW, OH = 12.2, 4.65, 10.6, 16.4
    fr = [face(3, HW, HD), face(1, HW, HD)]
    for F in fr:
        m.arched('red', F, 2 * HW, 25.2, OW, OH, HD, 20, base=0)
        rr = OW / 2
        c = OH - rr
        P = lambda r, a, d: F(-r * math.cos(a), c + r * math.sin(a), d)
        for i in range(19):   # 아치 돌 — 번갈아 방패
            a0, a1 = math.pi * i / 19, math.pi * (i + 1) / 19
            r1, d = (rr + 1.75, .55) if i % 2 == 0 else (rr + 1.45, .34)
            if i == 9:
                r1, d = rr + 2.4, .8
            m.quad('stone', P(rr, a0, d), P(rr, a1, d), P(r1, a1, d), P(r1, a0, d))
            m.quad('stone', P(r1, a0, d), P(r1, a1, d), P(r1, a1, 0), P(r1, a0, 0))
            m.quad('stone', P(rr, a1, d), P(rr, a0, d), P(rr, a0, 0), P(rr, a1, 0))
            m.quad('stone', P(rr, a0, d), P(r1, a0, d), P(r1, a0, 0), P(rr, a0, 0))
            m.quad('stone', P(r1, a1, d), P(rr, a1, d), P(rr, a1, 0), P(r1, a1, 0))
            if i % 2 == 0:
                am, w = (a0 + a1) / 2, (a1 - a0) * .3
                m.quad('trim', P(rr + .35, am, d + .12), P(rr + .75, am + w, d + .12), P(r1 - .3, am + w, d + .12), P(r1 - .3, am, d + .12))
                m.quad('trim', P(rr + .75, am - w, d + .12), P(rr + .35, am, d + .12), P(r1 - .3, am, d + .12), P(r1 - .3, am - w, d + .12))
        for z in np.arange(1.9, 18, .95):   # 벽돌 켜
            free = OW / 2 + .1 if z < c else math.sqrt(max(0, (rr + 2) ** 2 - (z - c) ** 2)) + .1
            for s in (-1, 1):
                m.plate('red', F, *sorted((s * free, s * 10.8)), z, z + .42, 0, .12)
        for s in (-1, 1):   # 기둥 벽의 겹아치 장식
            for u in (7.3, 9.5):
                m.pane('trim', F, s * u, 3.6, 1.7, 7.4, .2, .7)
                m.pane('deck', F, s * u, 3.9, 1.15, 6.6, .26, .7)
        # 띠 조각 — 돌판 위 사람 줄
        m.plate('stone', F, -10.9, 10.9, 18.7, 21.7, 0, .45)
        for z in (18.4, 21.7):
            m.plate('trim', F, -11, 11, z, z + .34, 0, .8)
        for i in range(27):
            u = -10.2 + 20.4 * i / 26
            h = 2.0 + .25 * math.sin(i * 2.1)
            if i == 13:
                h = 2.45
            m.plate('stone', F, u - .26, u + .26, 18.8, 18.8 + h - .5, .4, .72)
            m.blob('stone', F(u + .06 * math.sin(i), 18.8 + h - .22, .6), (.21, .21, .25), 7, 5)
        # 처마 — 작은 아치 줄과 채색 타일
        for i in range(19):
            u = -10.4 + 20.8 * i / 18
            m.pane('deck', F, u, 22.4, .72, 1.5, .1)
            m.plate('red', F, u - .56, u - .42, 22.2, 24.1, 0, .4)
        for i in range(26):
            u = -10.6 + .85 * i
            m.plate('roof' if i % 2 else 'patina', F, u, u + .7, 24.25, 24.85, 0, .42)
        m.plate('trim', F, -11, 11, 24.95, 25.5, 0, .95)
        for i in range(17):   # 톱니 난간
            u = -10.6 + 1.27 * i
            m.plate('red', F, u, u + .8, 25.4, 26.5, -.5, .1)
            m.quad('trim', F(u, 26.5, .1), F(u + .8, 26.5, .1), F(u + .4, 27.1, -.2), F(u + .2, 26.8, -.05))
        m.plate('red', F, -11, 11, 25.2, 25.9, -.4, .02)
    for k in (0, 2):   # 옆면
        F = face(k, HW, HD)
        m.quad('red', F(-HD, 0, 0), F(HD, 0, 0), F(HD, 25.2, 0), F(-HD, 25.2, 0))
        for u in (-1.7, 1.7):
            m.pane('trim', F, u, 3.6, 2.2, 9.4, .2, .7)
            m.pane('deck', F, u, 3.9, 1.6, 8.5, .26, .7)
        m.plate('stone', F, -3.4, 3.4, 18.7, 21.7, 0, .45)
        for i in range(8):
            u = -2.9 + 5.8 * i / 7
            m.plate('stone', F, u - .24, u + .24, 18.8, 20.4, .4, .7)
            m.blob('stone', F(u, 20.7, .58), (.2, .2, .24), 7, 5)
        for z in (18.4, 21.7, 24.95):
            m.plate('trim', F, -3.6, 3.6, z, z + .36, 0, .8)
        for i in range(6):
            m.pane('deck', F, -2.6 + 1.04 * i, 22.4, .7, 1.5, .1)
            m.plate('red', F, -3.0 + 1.1 * i, -2.3 + 1.1 * i, 25.2, 26.4, -.5, .1)
    m.quad('stone', (-HW, -HD, 25.2), (HW, -HD, 25.2), (HW, HD, 25.2), (-HW, HD, 25.2))
    for sx in (-1, 1):   # 모서리 기둥 — 꼭대기는 왕관
        for x, y, r in ((12.2, 4.65, 1.55), (6.55, 5.05, .82), (11.0, 5.3, .0)):
            if not r:
                continue
            for sy in (-1, 1):
                c = (sx * x, sy * y)
                m.lathe('stone', [(r * 1.0, 0), (r * 1.18, 0), (r * 1.18, 1.2), (r, 1.5)], 16, at=c)
                m.lathe('red', [(r, 1.5), (r, 25.4)], 16, at=c)
                for z in list(np.arange(3.2, 18, 2.05)) + [18.5, 21.8]:
                    m.lathe('trim' if z > 18 else 'red', [(r, z - .2), (r * 1.09, z - .12), (r * 1.09, z + .12), (r, z + .2)], 16, at=c)
                m.lathe('trim', [(r, 25), (r * 1.25, 25.3), (r * 1.25, 25.8), (r * .95, 25.9)], 16, at=c)
                top = 29.8 if r > 1 else 28.6
                m.lathe('red', [(r * .95, 25.8), (r * .95, 26.9)], 16, at=c)
                m.lathe('stone', [(r * .95, 26.8), (r * 1.2, 27.0), (r * 1.2, 27.35), (r * .8, 27.4)], 16, at=c)
                for i in range(8):   # 왕관 살
                    t = math.pi * i / 4
                    q = lambda g, z: (c[0] + r * g * math.cos(t), c[1] + r * g * math.sin(t), z)
                    f = lambda e: 27.3 + (top - .5 - 27.3) * e
                    for (g0, e0), (g1, e1) in zip(((1.1, 0), (1.3, .45), (.8, .85)), ((1.3, .45), (.8, .85), (.1, 1))):
                        m.beam('stone', q(g0, f(e0)), q(g1, f(e1)), .24 * r, .24 * r)
                m.blob('stone', (c[0], c[1], top - .3), (.26 * r, .26 * r, .3), 8, 5)
    for sx in (-1, 1):   # 가로등 · 야자
        for y in (-13, 13):
            m.lathe('frame', [(.3, 0), (.14, .6), (.1, 4.6)], 8, at=(sx * 7.5, y))
            m.blob('glass', (sx * 7.5, y, 4.95), (.38, .38, .48), 10, 6)
        for y in (-9.5, 9.5):
            x = sx * 17.8
            m.tube('deck', [(x, y, 0), (x + .15, y, 4), (x, y, 8)], [.36, .26, .24], 8)
            for i in range(11):
                t = 2 * math.pi * i / 11
                q = lambda r, z: (x + r * math.cos(t), y + r * math.sin(t), z)
                sd = (-math.sin(t), math.cos(t), 0)
                for (r0, z0, w), (r1, z1, _) in zip(((.1, 8, .5), (1.3, 8.8, .75), (2.5, 8.3, .5)), ((1.3, 8.8, 0), (2.5, 8.3, 0), (3.1, 7.1, 0))):
                    m.beam('leaf', q(r0, z0), q(r1, z1), w, .1, side=sd)
    return m


def sugarloaf():
    """빵 산(팡 지 아수카르) — 396 m, 앞의 우르카 언덕 220 m 를 거쳐 오르는 케이블카(https://en.wikipedia.org/wiki/Sugarloaf_Mountain · Sugarloaf_Cable_Car).
    높이는 그대로, 사이 거리만 절반쯤(600 → 300 m, 850 → 430 m)으로 줄였다. 바위 결 · 바닷가 모양은 어림, 케이블카는 보이게 크게."""
    m = Mesh()
    ground(m, 500, -46, 0, 'water', rim=.96)
    rock = lambda a, b, c, d: 'leaf' if (lambda q: q[2] / (np.linalg.norm(q) + 1e-9))(np.cross(np.subtract(c, a), np.subtract(d, b))) > .6 + .1 * math.sin(a[0] * .05 + a[1] * .07) else 'rock'
    def hill(cx, cy, prof, lean, sx, sy, seed, mat, n=72):
        rings = []
        for h, r in prof:
            f = h / prof[-1][0]
            ring = []
            for i in range(n):
                t = 2 * math.pi * i / n
                g = 1 + (.055 * math.sin(3 * t + seed) + .035 * math.sin(7 * t + seed * 2 + 2.4 * f) + .02 * math.sin(17 * t + 5 * f)) * (1 - f * .6)
                ring.append((cx + lean[0] * f + r * sx * g * math.cos(t), cy + lean[1] * f + r * sy * g * math.sin(t), h + (3.5 * math.sin(5 * t + seed) * min(1, r / 60) if 0 < h < prof[-1][0] else 0)))
            rings.append(ring)
        m.loft(mat, rings, (False, True))
    S, U, V = (232, 40), (-168, -8), (-425, -44)   # 빵 산 · 우르카 · 바닷가 역
    # 낮은 반도와 모래톱
    shore = lambda g, z: [(p[0], p[1], z) for p in ((np.array([-90 + 372 * math.cos(t), -10 + 172 * math.sin(t)]) * 1.0 + np.array([26 * math.sin(3 * t), 20 * math.cos(2 * t + .6) + 12 * math.sin(5 * t)])) * g for t in (2 * math.pi * i / 96 for i in range(96)))]
    m.loft('wall', [shore(1.0, 0), shore(.985, 5), shore(.955, 7)])
    m.loft('grass', [shore(.955, 7), shore(.90, 13), shore(.7, 18)], (False, True))
    hill(*S, [(0, 158), (20, 152), (60, 143), (110, 134), (160, 125), (210, 115), (255, 103), (295, 88), (330, 70), (358, 50), (378, 32), (390, 17), (396, 7)], (-14, 6), 1.0, .82, .7, rock)
    hill(*U, [(0, 150), (25, 141), (60, 124), (100, 104), (140, 80), (172, 58), (197, 38), (212, 26), (220, 20)], (-52, 0), 1.1, .95, 2.1, 'leaf')
    hill(16, 22, [(0, 120), (20, 108), (45, 88), (66, 62), (78, 36), (83, 14)], (0, 0), 1.0, .85, 4.0, lambda *q: 'leaf', 48)
    rng = np.random.default_rng(5)   # 발치 숲
    count = 0
    while count < 210:
        t, g = rng.random() * 2 * math.pi, .35 + .55 * math.sqrt(rng.random())
        i = int(t / (2 * math.pi) * 96)
        x, y, _ = shore(g, 0)[i]
        near = min(math.hypot((x - c[0]) / a, (y - c[1]) / b) for c, a, b in ((S, 168, 138), (U, 186, 144), ((16, 22), 126, 108)))
        if near < 1 or math.hypot(x - V[0], y - V[1]) < 70:
            continue
        count += 1
        s = 8 + 6 * rng.random()
        m.lathe('leaf', [(s * .6, 9), (s, 12 + s * .5), (s * .7, 12 + s * 1.1), (0, 12 + s * 1.5)], 7, at=(x, y))
    for i in range(15):   # 바닷가 마을
        x, y = V[0] + 30 + (i % 3) * 19, V[1] + 40 + (i // 3) * 18
        h = 18 + 7 * ((i * 7) % 3)
        m.box('wall', x - 6.5, x + 6.5, y - 6, y + 6, 8, 8 + h)
        m.box('red', x - 7.4, x + 7.4, y - 7, y + 7, 8 + h, 11 + h)
        for k in range(4):
            m.pane('glass', face(k, 6.5, 6, x, y), 0, 14, 6, h - 9, .2, 0)
    # 역 셋과 줄, 케이블카
    tops = [(V[0] + 4, V[1] + 8, 9.0), (U[0] - 52, U[1], 220.0), (S[0] - 14, S[1] + 6, 395.0)]
    for i, (x, y, z) in enumerate(tops):
        w = 21 if i else 18
        m.lathe('trim', [(w, z - 6), (w + 3, z - 5), (w + 3, z), (0, z)], 24, at=(x, y))
        m.lathe('glass', [(w - 5, z), (w - 5, z + 11)], 24, at=(x, y))
        for k in range(12):
            t = math.pi * k / 6
            m.beam('trim', (x + (w - 4.6) * math.cos(t), y + (w - 4.6) * math.sin(t), z), (x + (w - 4.6) * math.cos(t), y + (w - 4.6) * math.sin(t), z + 11), 1.6)
        m.lathe('roof', [(w - 4, z + 10.5), (w + 1, z + 11), (w + 1, z + 13), (w * .5, z + 17), (0, z + 18)], 24, at=(x, y))
    for (a, b, drop) in ((tops[0], tops[1], 0), (tops[1], tops[2], 26)):
        a, b = np.array(a) + (0, 0, 17), np.array(b) + (0, 0, 17)
        d = (b - a)[:2] / np.linalg.norm((b - a)[:2])
        sd = np.array([-d[1], d[0], 0])
        at = lambda f, s: a + (b - a) * f + sd * s * 7 - np.array([0, 0, drop * 4 * f * (1 - f)])
        for s in (-1, 1):
            for f0, f1 in zip(np.linspace(0, 1, 17), np.linspace(0, 1, 17)[1:]):
                m.beam('frame', at(f0, s), at(f1, s), 2.0)
        for f, s in ((.36, 1), (.68, -1)):
            c = at(f, s)
            m.beam('frame', c, c - (0, 0, 12), 1.6)
            m.blob('glass', c - (0, 0, 20), (13, 9, 8.5), 14, 8)
            m.lathe('trim', [(8.6, c[2] - 28), (10.4, c[2] - 26), (0, c[2] - 26)], 14, at=(c[0], c[1]))
            m.lathe('trim', [(0, c[2] - 13), (9, c[2] - 13), (8, c[2] - 11), (0, c[2] - 10.6)][1:], 14, at=(c[0], c[1]))
    for x, y, t in ((-150, -300, .4), (60, -340, 2.4), (300, -250, 1.1), (-60, 330, .2), (180, 300, 2.0), (-330, 230, 1.3)):   # 돛배
        d, u = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])
        c = np.array([x, y, 0.0])
        deck = lambda g, z: [c + d * a * g + u * b * g + (0, 0, z) for a, b in ((-13, -5), (6, -5), (17, 0), (6, 5), (-13, 5))]
        m.loft('trim', [deck(.8, 0), deck(1, 5)], (False, True))
        p, q, r = c + d * -9 + (0, 0, 8), c + d * 9 + (0, 0, 8), c + (0, 0, 40)
        m.quad('wall', p, q, r, (r + p) / 2)
        m.quad('wall', q, p, r, (r + q) / 2)
    return m


def hipped(m, mat, x0, x1, y0, y1, z, h, over=.6, deck=0.0, rim='trim'):
    """네모 건물의 모임지붕 — over = 처마 내밈, deck = 꼭대기에 남는 평평한 폭"""
    a, b = [(x0 - over, y0 - over), (x1 + over, y0 - over), (x1 + over, y1 + over), (x0 - over, y1 + over)], min(x1 - x0, y1 - y0) / 2 + over - deck / 2
    m.frustum(rim, a, a, z - .35, z)
    m.frustum(mat, a, [(x0 - over + b, y0 - over + b), (x1 + over - b, y0 - over + b), (x1 + over - b, y1 + over - b), (x0 - over + b, y1 + over - b)], z, z + h)


def tokyostation():
    """도쿄역 마루노우치 역사 — 1914년, 붉은 벽돌 세 층과 남북 두 돔(https://en.wikipedia.org/wiki/Tokyo_Station).
    긴 날개는 실제의 절반 남짓으로 줄였고, 높이 · 창 간격은 어림. 뒤에는 승강장과 열차 하나."""
    m = Mesh()
    ground(m, 106, -10, 0, 'stone', rim=.95)
    EAVE, D = 17.0, 10.0
    m.box('trim', -30, 30, -84, -24, 0, .15)   # 황거 쪽 광장
    for x in (-30, 30):
        m.box('grass', x - 7, x + 7, -80, -26, .1, .7)
    def block(x0, x1, y0, y1, top, bays=3.7, roofh=7.5, dormers=True):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        m.box('red', x0, x1, y0, y1, 0, top)
        for k in range(4):
            F, w = face(k, hx, hy, cx, cy), hy if k % 2 == 0 else hx
            m.plate('stone', F, -w, w, 0, 1.4, 0, .35)
            for z in (5.6, 6.3, 11.4, 12.1):   # 흰 돌 띠
                m.plate('cream', F, -w, w, z, z + .32, 0, .16)
            m.plate('cream', F, -w, w, top - 1.0, top, 0, .6)
            n = max(1, int(round(2 * w / bays)))
            for i in range(n):
                u = -w + 2 * w * (i + .5) / n
                for z, h, t in ((1.9, 3.3, .35), (7.0, 3.7, 0), (12.8, 2.7, .35)):
                    if z + h > top - 1:
                        continue
                    m.pane('cream', F, u, z - .2, 1.9, h + .4, .12, t)
                    m.pane('glass', F, u, z, 1.35, h, .2, t)
                if i:
                    m.plate('red', F, -w + 2 * w * i / n - .24, -w + 2 * w * i / n + .24, 1.4, top - 1, 0, .28)
        if roofh:
            hipped(m, 'roof', x0, x1, y0, y1, top, roofh, .7, 5)
            if dormers:
                for s in (-1, 1):
                    for x in np.arange(x0 + 4.6, x1 - 4, 7.4):
                        F = face(3 if s < 0 else 1, hx, hy - 1.2, cx, cy)
                        u = (x - cx) * -s
                        m.plate('cream', F, u - 1.0, u + 1.0, top + .8, top + 3.0, -2.5, 0)
                        m.pane('glass', F, u, top + 1.0, 1.2, 1.9, .08, .5)
                        m.quad('roof', F(u - 1.3, top + 3.0, .2), F(u, top + 4.3, .2), F(u, top + 4.3, -4), F(u - 1.3, top + 3.0, -3))
                        m.quad('roof', F(u, top + 4.3, .2), F(u + 1.3, top + 3.0, .2), F(u + 1.3, top + 3.0, -3), F(u, top + 4.3, -4))
                        m.quad('cream', F(u - 1.3, top + 3, .1), F(u + 1.3, top + 3, .1), F(u, top + 4.3, .1), F(u - .65, top + 3.65, .1))
    for s in (-1, 1):
        block(*sorted((s * 13, s * 49)), -D, D, EAVE)
        block(*sorted((s * 73, s * 92)), -D, D, EAVE)
        block(*sorted((s * 91, s * 98)), -D - 2, D + 2, EAVE + 1.5, 3.4, 8, False)
        # 팔각 돔 채
        c, o = s * 61, math.pi / 8
        oct_ = lambda r, z: [(c + r * math.cos(o + math.pi * i / 4), r * math.sin(o + math.pi * i / 4), z) for i in range(8)]
        m.loft('red', [oct_(14.5, 0), oct_(14.5, 20)], (False, True))
        for z, h, g in ((0, 1.4, .4), (5.8, .7, .2), (11.6, .7, .2), (18.8, 1.3, .8)):
            m.loft('stone' if z == 0 else 'cream', [oct_(14.5 + g, z), oct_(14.5 + g, z + h), oct_(14.4, z + h + .05)])
        for i in range(8):
            t = math.pi * i / 4
            a, e = 14.5 * math.cos(o), np.array([-math.sin(t), math.cos(t)])
            F = lambda u, v, d, t=t, a=a, e=e: (c + (a + d) * math.cos(t) + e[0] * u, (a + d) * math.sin(t) + e[1] * u, v)
            for u in (-3.5, 0, 3.5):
                for z, h, tip in ((1.8, 3.6, .5), (7.1, 3.8, 0), (13.0, 4.6, .5)):
                    m.pane('cream', F, u, z - .2, 2.0, h + .4, .1, tip)
                    m.pane('glass', F, u, z, 1.4, h, .18, tip)
            if i == 6 or i == 2:   # 드나드는 문
                m.plate('cream', F, -4.6, 4.6, 5.6, 6.6, 0, 2.6)
                for u in (-4, -1.4, 1.4, 4):
                    m.beam('cream', F(u, 0, 2.1), F(u, 5.6, 2.1), .6)
            # 돔 밑 큰 아치창
            G = lambda u, v, d, t=t, e=e: (c + (11.2 * math.cos(o) + d) * math.cos(t) + e[0] * u, (11.2 * math.cos(o) + d) * math.sin(t) + e[1] * u, v)
            m.pane('cream', G, 0, 20.4, 5.2, 4.6, .15, .5)
            m.pane('glass', G, 0, 20.6, 4.0, 3.9, .25, .5)
            q = lambda r, z, j: (c + r * math.cos(o + math.pi * j / 4), r * math.sin(o + math.pi * j / 4), z)
            for sx in (0, 1):
                m.lathe('roof', [(1.35, 20.2), (1.35, 21.6), (.9, 23), (0, 24.4)], 8, at=q(13.2, 0, i)[:2])
        m.loft('red', [oct_(11.2, 20), oct_(11.2, 24.6)])
        m.loft('cream', [oct_(11.9, 24.6), oct_(12.0, 25.4), oct_(11.2, 25.5)])
        dome = [(11.4, 25.4), (11.0, 28), (9.9, 30.4), (8.0, 32.6), (5.4, 34.3), (2.6, 35.2)]
        m.loft('roof', [oct_(r, z) for r, z in dome], (False, True))
        for i in range(8):
            for (r0, z0), (r1, z1) in zip(dome, dome[1:]):
                f = lambda r, z: (c + (r + .1) * math.cos(o + math.pi * i / 4), (r + .1) * math.sin(o + math.pi * i / 4), z)
                m.beam('trim', f(r0, z0), f(r1, z1), .34)
        m.loft('trim', [oct_(2.6, 35.0), oct_(2.6, 35.6), oct_(1.7, 35.7)])
        m.lathe('cream', [(1.5, 35.6), (1.5, 37.6)], 8, at=(c, 0))
        m.lathe('roof', [(1.9, 37.6), (1.0, 39), (.2, 41), (0, 43)], 8, at=(c, 0))
    # 가운데 채 — 박공과 작은 탑 둘
    block(-13, 13, -D - 2.5, D + 2.5, EAVE + 2.5, 3.7, 8.5, False)
    for s in (-1, 1):
        F = face(3 if s < 0 else 1, 13, D + 2.5)
        m.plate('red', F, -5.2, 5.2, EAVE + 2.5, EAVE + 5.4, -4, .5)
        m.quad('red', F(-5.2, EAVE + 5.4, .5), F(5.2, EAVE + 5.4, .5), F(0, EAVE + 10.2, .5), F(-2.6, EAVE + 7.8, .5))
        for e in (-1, 1):
            m.beam('cream', F(e * 5.6, EAVE + 5.2, .4), F(0, EAVE + 10.5, .4), .8, .5)
            m.quad('roof', *((F(-5.2, EAVE + 5.4, .4), F(0, EAVE + 10.2, .4), F(0, EAVE + 10.2, -9), F(-5.2, EAVE + 5.4, -5)) if e < 0 else (F(0, EAVE + 10.2, .4), F(5.2, EAVE + 5.4, .4), F(5.2, EAVE + 5.4, -5), F(0, EAVE + 10.2, -9))))
            m.lathe('red', [(1.7, 0), (1.7, EAVE + 5)], 8, at=(e * 13, s * (D + 2.5)))
            m.lathe('cream', [(1.7, EAVE + 4.4), (2.1, EAVE + 4.6), (2.1, EAVE + 5.4), (1.6, EAVE + 5.5)], 8, at=(e * 13, s * (D + 2.5)))
            m.lathe('roof', [(2.0, EAVE + 5.4), (1.6, EAVE + 7), (.3, EAVE + 9.6), (0, EAVE + 11.4)], 8, at=(e * 13, s * (D + 2.5)))
        m.pane('cream', F, 0, EAVE + 3.0, 4.6, 4.6, .6, .5)
        m.pane('glass', F, 0, EAVE + 3.3, 3.6, 3.8, .68, .5)
    # 승강장과 열차
    for y in (24, 38):
        w = math.sqrt(98 ** 2 - (y + 4) ** 2)
        m.box('cream', -w, w, y - 2.4, y + 2.4, 0, 1.3)
        m.box('roof', -w + 6, w - 6, y - 3.4, y + 3.4, 6.2, 6.7)
        for x in np.arange(-w + 10, w - 8, 9):
            m.beam('steel', (x, y, 1.3), (x, y, 6.2), .4)
    for y in (29, 33):
        w = math.sqrt(98 ** 2 - (y + 2) ** 2)
        for e in (-.8, .8):
            m.beam('steel', (-w, y + e, .25), (w, y + e, .25), .22, .3)
        for x in np.arange(-w, w, 2.4):
            m.box('deck', x, x + .9, y - 1.5, y + 1.5, 0, .14)
    nose = lambda x, w, z0, z1: [(x, 29 - w, z0), (x, 29 - w * .9, z1 - .5), (x, 29 - w * .4, z1), (x, 29 + w * .4, z1), (x, 29 + w * .9, z1 - .5), (x, 29 + w, z0)]
    m.loft('steel', [nose(x, w, a, b)[::1] for x, w, a, b in ((-72, .5, .8, 1.5), (-68, 1.2, .7, 2.6), (-63, 1.6, .6, 4.0), (-60, 1.65, .6, 4.3), (62, 1.65, .6, 4.3))], (True, True))
    for s in (-1, 1):
        m.beam('glass', (-58, 29 + s * 1.62, 3.0), (61, 29 + s * 1.62, 3.0), .12, .75)
        m.beam('sky', (-64, 29 + s * 1.66, 1.9), (61.8, 29 + s * 1.68, 1.9), .12, .35)
    for x in (-88, -76, -46, -18, 18, 46, 76, 88):   # 은행나무
        y = -25 if abs(x) < 80 else -20
        m.lathe('deck', [(.5, 0), (.36, 3.4)], 6, at=(x, y))
        m.lathe('leaf', [(1.2, 2.6), (3.0, 4.4), (2.5, 7), (1.2, 9.4), (0, 11)], 8, at=(x, y))
    return m


def cistern():
    """바실리카 저수조 — 9 m 대리석 기둥이 5 m 간격(모두 336개, 138 × 65 m) (https://en.wikipedia.org/wiki/Basilica_Cistern).
    한 모퉁이 여섯 칸 × 여섯 칸만 떼어 천장과 벽을 잘라 보인다. 메두사 머리 받침 둘(하나는 옆으로, 하나는 거꾸로), 눈물 무늬 기둥 하나."""
    m = Mesh()
    ground(m, 27.5, -4.6, 0)
    n, P, SP, TOP = 6, 5.0, 9.0, 13.2
    O = -n * P / 2
    X = lambda i: O + P * i
    E = -O
    covered = lambda i, j: 0 <= i < n and 0 <= j < n and i + j >= n - 1
    m.box('red', O - .4, E + 2.2, O - .4, E + 2.2, 0, .5)   # 벽돌 바닥
    m.box('water', O, E, O, E, .5, 1.05)
    m.box('red', E, E + 2.2, O - .4, E + 2.2, .5, SP)   # 벽 둘
    m.box('red', O - .4, E, E, E + 2.2, .5, SP)
    for z in np.arange(1.6, SP, 1.1):   # 벽돌 켜
        m.box('wall', E - .06, E, O - .4, E, z, z + .16)
        m.box('wall', O - .4, E, E - .06, E, z, z + .16)
    # 교차 천장 — 두 방향 반원통의 큰 쪽
    R, g = P / 2 - .42, 10
    rise = lambda t: 2.5 * math.sqrt(max(0, 1 - (t / R) ** 2)) if abs(t) < R else 0.0
    ts = np.unique(np.concatenate([[-P / 2, P / 2], -R * np.cos(np.linspace(0, math.pi, g + 1))]))
    for i in range(n):
        for j in range(n):
            if not covered(i, j):
                continue
            cx, cy = X(i) + P / 2, X(j) + P / 2
            H = lambda a, b: SP + max(rise(a), rise(b))
            for a0, a1 in zip(ts, ts[1:]):
                for b0, b1 in zip(ts, ts[1:]):
                    m.quad('red', *((cx + a, cy + b, H(a, b)) for a, b in ((a0, b0), (a0, b1), (a1, b1), (a1, b0))))
            m.quad('stone', (cx - P / 2, cy - P / 2, TOP), (cx + P / 2, cy - P / 2, TOP), (cx + P / 2, cy + P / 2, TOP), (cx - P / 2, cy + P / 2, TOP))
            for k, (di, dj) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
                if covered(i + di, j + dj) or i + di >= n or j + dj >= n:
                    continue
                F = face(k, P / 2, P / 2, cx, cy)
                for a0, a1 in zip(ts, ts[1:]):   # 잘린 단면
                    m.quad('wall', F(a0, SP + rise(a0), 0), F(a1, SP + rise(a1), 0), F(a1, TOP - .7, 0), F(a0, TOP - .7, 0))
                    m.quad('trim', F(a0, TOP - .7, .03), F(a1, TOP - .7, .03), F(a1, TOP, .03), F(a0, TOP, .03))
                fan = np.linspace(.12, math.pi - .12, 12)
                for q in fan:   # 단면의 아치 벽돌
                    m.beam('red', F(-R * math.cos(q), SP + 2.5 * math.sin(q), .03), F(-(R + .55) * math.cos(q), SP + 2.95 * math.sin(q), .03), .26, .06, side=(1, 1, 0))
    m.box('red', E, E + 2.2, O - .4, E + 2.2, SP, TOP - .7)
    m.box('red', O - .4, E, E, E + 2.2, SP, TOP - .7)
    m.box('stone', E, E + 2.2, O - .4, E + 2.2, TOP - .7, TOP)
    m.box('stone', O - .4, E, E, E + 2.2, TOP - .7, TOP)
    # 기둥 숲
    def column(x, y, low, kind):
        mat = 'patina' if kind == 'tear' else 'cream'
        m.box('stone', x - .72, x + .72, y - .72, y + .72, low, low + .35)
        m.lathe('stone', [(.72, low + .35), (.76, low + .5), (.6, low + .72), (.56, low + .8)], 14, at=(x, y))
        m.lathe(mat, [(.52, low + .8), (.47, 7.4)], 14, at=(x, y))
        m.lathe('stone', [(.5, 7.3), (.58, 7.4), (.5, 7.52)], 14, at=(x, y))
        if kind == 'tear':   # 눈물 무늬
            for a in range(8):
                for z in np.arange(low + 1.3, 7.1, .62):
                    t = math.pi * a / 4 + (.39 if int(z * 10) % 2 else 0)
                    m.blob('mint', (x + .5 * math.cos(t), y + .5 * math.sin(t), z), (.09, .09, .2), 6, 4)
        m.lathe('stone', [(.48, 7.5), (.6, 7.9), (.62, 8.1), (.86, 8.5)], 12, at=(x, y))   # 잎 두 겹 머리
        for a in range(8):
            t = math.pi * a / 4
            for r0, z0, r1, z1 in ((.5, 7.55, .7, 8.0), (.56, 7.95, .84, 8.4)):
                tt = t + (.39 if z0 > 7.8 else 0)
                m.beam('stone', (x + r0 * math.cos(tt), y + r0 * math.sin(tt), z0), (x + r1 * math.cos(tt), y + r1 * math.sin(tt), z1), .26, .1, side=(-math.sin(tt), math.cos(tt), 0))
        m.frustum('stone', [(x - .7, y - .7), (x + .7, y - .7), (x + .7, y + .7), (x - .7, y + .7)], [(x - .85, y - .85), (x + .85, y - .85), (x + .85, y + .85), (x - .85, y + .85)], 8.5, SP)
        m.lathe('glass', [(1.0, 1.06), (1.35, 1.09), (1.0, 1.12)], 16, at=(x, y))   # 물속 조명
    def medusa(x, y, turn):
        """받침이 된 머리 — turn 만큼 돌려 놓는다(옆으로 · 거꾸로)"""
        c, s, z = math.cos(turn), math.sin(turn), 1.75
        W = lambda u, d, v: (x + u * c - v * s, y - d, z + u * s + v * c)
        m.box('stone', x - .8, x + .8, y - .55, y + .8, .9, 2.6)
        rings = [[W(.78 * math.cos(t) * math.cos(f), .55 + .55 * math.sin(f), .86 * math.sin(t) * math.cos(f)) for t in (2 * math.pi * i / 16 for i in range(16))] for f in (0, .45, .9, 1.3)]
        m.loft('cream', rings, (False, True))
        for e in (-1, 1):
            m.blob('stone', W(e * .28, 1.03, .14), (.12, .07, .08), 8, 4)
        m.tube('cream', [W(0, 1.0, .2), W(0, 1.2, -.1), W(0, 1.05, -.16)], [.07, .12, .07], 6)
        m.beam('stone', W(-.2, 1.02, -.4), W(.2, 1.02, -.4), .09, .08, caps=True)
        for i in range(12):   # 뱀 머리칼
            t = -.35 + (math.pi + .7) * i / 11
            p = lambda r, d, w=0: W(r * math.cos(t + w), d, r * math.sin(t + w))
            m.tube('stone', [p(.72, .9), p(.95, .98, .12), p(1.12, .86, -.1), p(1.24, .95, .06)], [.13, .12, .1, .06], 6)
    heads = {(2, 1): math.pi / 2, (1, 2): math.pi}
    for i in range(n):
        for j in range(n):
            if i == 0 and j == 0:
                continue
            x, y = X(i) + (0 if i else .75), X(j) + (0 if j else .75)
            if (i, j) in heads:
                medusa(x, y, heads[(i, j)])
            column(x, y, 2.5 if (i, j) in heads else .9, 'tear' if (i, j) == (3, 1) else '')
    # 나무다리 길
    for a in ((X(0) + .3, X(n) - .4, X(1) + 1.6, X(2) - 1.6), (X(3) + 1.6, X(4) - 1.6, X(1) + 3.4, X(n) - .3)):
        m.box('deck', a[0], a[1], a[2], a[3], 1.55, 1.75)
        long_x = a[1] - a[0] > a[3] - a[2]
        for e in (0, 1):
            A = lambda t, z: ((a[0] + (a[1] - a[0]) * t, a[2] + (a[3] - a[2]) * e, z) if long_x else (a[0] + (a[1] - a[0]) * e, a[2] + (a[3] - a[2]) * t, z))
            m.beam('frame', A(0, 2.6), A(1, 2.6), .08)
            for t in np.linspace(0, 1, 13):
                m.beam('frame', A(t, 1.0), A(t, 2.6), .08)
    # 땅 위 — 드나드는 작은 채와 나무
    x, y = X(4) + 2.4, X(4) + 2.4
    m.box('red', x - 2.6, x + 2.6, y - 2, y + 2, TOP, TOP + 3.2)
    for z in (.9, 1.9, 2.9):
        m.box('cream', x - 2.66, x + 2.66, y - 2.06, y + 2.06, TOP + z, TOP + z + .22)
    hipped(m, 'roof', x - 2.6, x + 2.6, y - 2, y + 2, TOP + 3.4, 1.5, .4)
    m.pane('glass', face(3, 2.6, 2, x, y), 0, TOP, 1.3, 2.3, .12, .5)
    for x, y in ((X(5) + 3.6, X(1) + 2), (X(5) + 2.4, X(2) + 3), (X(1) + 2, X(5) + 3.4), (X(3), X(5) + 3.8)):
        m.lathe('deck', [(.2, TOP), (.14, TOP + 1.4)], 6, at=(x, y))
        m.lathe('leaf', [(.6, TOP + 1.1), (1.35, TOP + 1.9), (1.1, TOP + 3), (0, TOP + 4)], 8, at=(x, y))
    return m


def gamcheon():
    """감천문화마을 — 산비탈에 층층이 오른 거리, 미로 골목, 밝게 칠한 집들(https://en.wikipedia.org/wiki/Gamcheon_Culture_Village).
    골짜기를 감싼 비탈 한 도막을 지어낸 모양이다. 집 자리 · 색은 씨앗으로 뿌린다."""
    m = Mesh()
    R, cy = 66.0, -60.0
    m.lathe('base', [(0, -10), (68, -10), (69.6, -8.8), (69.6, -5.4), (67.4, -4.4), (66.8, -.8), (R, 0)], 96)
    m.lathe('trim', [(69.7, -8.3), (70.4, -7.9), (70.4, -6.6), (69.7, -6.2)], 96)
    A0, STEP, RISE, rows = 26.0, 8.0, 3.3, 14
    zrow = lambda k: 3.0 + RISE * k + .05 * k * k
    def reach(t):   # 골짜기 한가운데에서 잰 무대 끝
        b = cy * math.sin(t)
        return -b + math.sqrt(max(0, b * b - (cy * cy - R * R)))
    C = lambda r, t, z: (r * math.cos(t), cy + r * math.sin(t), z)
    ang = np.linspace(-math.pi / 2, 3 * math.pi / 2, 361)
    ends = [reach(t) for t in ang]
    for t0, t1, e0, e1 in zip(ang, ang[1:], ends, ends[1:]):
        a0 = a1 = 0.0
        for k in range(rows + 1):
            z = zrow(k - 1) if k else 1.2
            b = A0 + STEP * k
            r0, r1 = min(b, e0), min(b, e1)
            s = .72 * STEP if k else 0
            if k and a0 + s < max(e0, e1):   # 앞은 골목, 뒤는 집터
                p0, p1 = min(a0 + 2.2, e0), min(a1 + 2.2, e1)
                m.quad('stone', C(a0, t0, z), C(p0, t0, z), C(p1, t1, z), C(a1, t1, z))
                m.quad('grass', C(p0, t0, z), C(r0, t0, z), C(r1, t1, z), C(p1, t1, z))
            else:
                m.quad('grass', C(a0, t0, z), C(r0, t0, z), C(r1, t1, z), C(a1, t1, z))
            if b >= max(e0, e1) or k == rows:
                q0, q1 = C(e0, t0, 0), C(e1, t1, 0)
                m.quad('rock', q0, q1, (*q1[:2], z * .6), (*q0[:2], z * .6))
                m.quad('wall', (*q0[:2], z * .6), (*q1[:2], z * .6), (*q1[:2], z), (*q0[:2], z))
                break
            m.quad('stone', C(r1, t1, z), C(r0, t0, z), C(r0, t0, zrow(k)), C(r1, t1, zrow(k)))
            a0, a1 = r0, r1
    rng = np.random.default_rng(23)
    paint = ['sky', 'rose', 'mint', 'cream', 'wall', 'sky', 'rose', 'mint', 'cream', 'patina', 'trim', 'red']
    stairs = [.62, 1.36, 2.02, 2.72]   # 곧게 오르는 계단 길
    last = None
    for k in range(rows):
        a, z = A0 + STEP * k, zrow(k)
        t = -.4 + rng.random() * .05
        while t < math.pi + .4:
            w = 4.6 + 2.6 * rng.random()
            dt = (w + .5 + (1.4 if rng.random() < .16 else 0)) / (a + 4)
            c = t + dt / 2
            t += dt
            if a + 8 > reach(c - dt / 2) or a + 8 > reach(c + dt / 2) or any(abs(c - s) * a < w / 2 + 1.2 for s in stairs):
                continue
            if k > rows - 3 or rng.random() < .05:   # 맨 위 · 빈터는 나무
                for _ in range(2):
                    p = C(a + 3.4 + 3 * rng.random(), c + (rng.random() - .5) * dt * .7, z)
                    h = 3 + 2.4 * rng.random()
                    m.lathe('leaf', [(.9, z), (1.7, z + h * .35), (1.2, z + h * .75), (0, z + h)], 7, at=p[:2])
                continue
            pick = [p for p in paint if p != last]
            col = pick[int(rng.integers(0, len(pick)))]
            last = col
            d, h = 4.4 + .7 * rng.random(), (3.0 if rng.random() < .45 else 5.6) + .5 * rng.random()
            o = np.array(C(a + 2.3, c, 0))
            out, side = np.array([-math.cos(c), -math.sin(c), 0]), np.array([math.sin(c), -math.cos(c), 0])   # 골짜기 쪽 · 오른쪽
            side = -side if np.cross(side, [0, 0, 1])[0] * out[0] + np.cross(side, [0, 0, 1])[1] * out[1] < 0 else side
            Q = lambda u, e, v: tuple(o + side * u - out * e + np.array([0, 0, v]))
            ring = lambda g, v: [Q(-w / 2 - g, -g, v), Q(w / 2 + g, -g, v), Q(w / 2 + g, d + g, v), Q(-w / 2 - g, d + g, v)]
            m.loft(col, [ring(0, z - .5), ring(0, z + h)])
            F = lambda u, v, e: Q(u, -e, v)
            m.pane('deck', F, -w * .26, z, 1.0, 2.1, .06, 0)
            m.pane('glass', F, w * .2, z + 1.0, 1.5, 1.1, .06, 0)
            if h > 5:
                m.beam('trim', F(-w / 2, z + 2.8, .1), F(w / 2, z + 2.8, .1), .2)
                for u in (-w * .24, w * .22):
                    m.pane('glass', F, u, z + 3.6, 1.3, 1.2, .06, 0)
            kind = rng.random()
            if kind < .6:   # 옥상 — 난간과 파란 물통
                m.loft('cream' if col != 'cream' else 'stone', [ring(.12, z + h), ring(.12, z + h + .5), ring(-.12, z + h + .5), ring(-.12, z + h + .2)], (True, True))
                if kind < .42:
                    m.lathe('sky' if col != 'sky' else 'roof', [(.75, z + h + .2), (.82, z + h + 1.3), (.5, z + h + 1.6), (0, z + h + 1.65)], 9, at=Q(w * .24, d * .66, 0)[:2])
            else:   # 박공 · 모임지붕
                mat = 'roof' if kind < .82 else 'red'
                m.loft(mat, [ring(.35, z + h), ring(.35, z + h + .15), [Q(-w / 2 + 1.4, d / 2 - .1, z + h + 1.6), Q(w / 2 - 1.4, d / 2 - .1, z + h + 1.6), Q(w / 2 - 1.4, d / 2 + .1, z + h + 1.6), Q(-w / 2 + 1.4, d / 2 + .1, z + h + 1.6)]], (True, True))
    for i, s in enumerate(stairs):   # 층계 — 단마다 색칠
        for k in range(rows):
            a, z = A0 + STEP * k, zrow(k)
            prev = zrow(k - 1) if k else 1.2
            if a + 3 > reach(s):
                break
            for q in range(5):
                r = a - 2.6 + .55 * q
                e = np.array([-math.sin(s), math.cos(s), 0])
                lo, hi = np.array(C(r, s, prev)), np.array(C(a + .1, s, prev))
                top = prev + (z - prev) * (q + 1) / 5
                mid = (lo + hi) / 2
                m.beam(('rose', 'sky', 'cream', 'mint')[(q + i) % 4], (*lo[:2], (prev + top) / 2), (*hi[:2], (prev + top) / 2), 1.7, top - prev, caps=True, side=e)
    for t in np.linspace(.35, math.pi - .35, 9):   # 골짜기 바닥 나무
        p = C(19.5, t, 0)
        if math.hypot(p[0], p[1]) < R - 3:
            m.lathe('leaf', [(.8, 1.2), (1.9, 2.6), (1.4, 4.4), (0, 5.6)], 8, at=p[:2])
    return m


def democracymonument():
    """민주기념탑 — 24 m 날개 넷 · 반지름 24 m 단 · 3 m 둥근 탑(문 여섯) 위 금빛 그릇 두 겹과 문서함 · 나가 분수 둘
    (https://en.wikipedia.org/wiki/Democracy_Monument). 둘레의 옛 대포와 문의 칼 장식은 넣지 않고, 부조는 손잡은 사람들 줄로 바꿨다. 날개 굽이는 어림."""
    m = Mesh()
    ground(m, 40, -4.6, 0, 'deck', rim=.95)
    m.lathe('trim', [(33.6, .0), (33.6, .06), (33.2, .06), (33.2, 0)], 96)
    for i in range(24):   # 찻길 줄
        t = 2 * math.pi * i / 24
        sd = np.array([-math.sin(t), math.cos(t), 0])
        c = np.array([30.6 * math.cos(t), 30.6 * math.sin(t), .05])
        m.beam('cream', c - sd * 1.6, c + sd * 1.6, .34, .06, side=(math.cos(t), math.sin(t), 0))
    m.lathe('stone', [(26.4, 0), (26.4, .5), (25.4, .5)], 72)
    m.lathe('grass', [(25.4, .5), (24, .5)], 72)
    m.lathe('stone', [(24, .5), (24, 1.0), (22.6, 1.0), (22.6, 1.5), (21.2, 1.5), (21.2, 2.0), (12, 2.0), (12, 2.4), (11, 2.4), (11, 2.8), (10, 2.8), (10, 3.2), (0, 3.2)], 72)
    for i in range(36):   # 둘레 화단
        t = 2 * math.pi * i / 36
        m.blob('leaf' if i % 3 else 'rose', (24.7 * math.cos(t), 24.7 * math.sin(t), 1.0), (.8, .8, .75), 8, 5)
    # 가운데 탑
    m.lathe('cream', [(4.6, 3.2), (4.6, 3.8), (3.9, 3.9), (3.8, 6.0), (4.5, 6.2), (4.5, 6.7), (3.4, 6.9), (3.0, 7.4), (0, 7.4)], 36)
    for i in range(6):
        t = math.pi * i / 3 + math.pi / 6
        F = lambda u, v, d, t=t: ((3.75 + d) * math.cos(t) - u * math.sin(t), (3.75 + d) * math.sin(t) + u * math.cos(t), v)
        m.plate('trim', F, -.95, .95, 3.8, 6.0, -.4, .2)
        m.pane('red', F, 0, 3.8, 1.3, 1.95, .26, .35)
        q = t + math.pi / 6
        m.lathe('trim', [(.3, 3.8), (.24, 6.1)], 8, at=(4.05 * math.cos(q), 4.05 * math.sin(q)))
    m.lathe('trim', [(1.3, 7.4), (.85, 7.8), (.75, 8.3), (1.4, 8.9), (2.7, 9.6), (3.05, 10.3), (2.85, 10.3), (0, 10.0)], 36)   # 그릇 두 겹
    m.lathe('trim', [(1.0, 10.0), (.6, 10.4), (.55, 10.8), (1.1, 11.3), (2.0, 11.8), (2.25, 12.35), (2.05, 12.35), (0, 12.1)], 36)
    for r, z, n in ((3.0, 10.3, 24), (2.2, 12.3, 18)):
        for i in range(n):
            t = 2 * math.pi * i / n
            m.lathe('trim', [(.17, z - .1), (.14, z + .15), (0, z + .5)], 5, at=(r * math.cos(t), r * math.sin(t)))
    m.box('trim', -1.35, 1.35, -.6, .6, 12.1, 13.1)
    m.frustum('trim', [(-1.5, -.72), (1.5, -.72), (1.5, .72), (-1.5, .72)], [(-1.1, -.3), (1.1, -.3), (1.1, .3), (-1.1, .3)], 13.1, 13.7)
    for x in (-.8, .8):
        m.box('red', x - .12, x + .12, -.64, .64, 12.1, 13.12)
    # 날개 넷 — 세운 깃, 안쪽은 곧고 바깥은 굽어 오른다
    inner = lambda f: 9.4 + .5 * f + 1.4 * f ** 3
    outer = lambda f: 17.6 - 1.2 * f - 5.0 * f ** 2.6
    Hz = lambda f: 2.4 + 21.6 * f
    for q in range(4):
        t = math.pi / 4 + q * math.pi / 2
        o, e = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])
        V = lambda r, u, z: tuple(o * r + e * u + np.array([0, 0, z]))
        def ring(f, g=0.0):
            a, b, w = inner(f) - g, outer(f) + g, (1.15 - .45 * f) + g
            pts = [(a, -w * .5), (a + (b - a) * .3, -w), (a + (b - a) * .7, -w * .85), (b, -.22), (b, .22), (a + (b - a) * .7, w * .85), (a + (b - a) * .3, w), (a, w * .5)]
            return [V(r, u, Hz(f)) for r, u in pts]
        fs = np.linspace(0, 1, 15)
        m.loft('cream', [ring(f) for f in fs], (False, True))
        for i in range(1, 7):   # 깃살 — 안쪽에서 바깥으로 흐르는 골
            u0 = i / 7
            for s in (-1, 1):
                pts = []
                for f in np.linspace(.2, .97, 10):
                    a, b = inner(f), outer(f)
                    w = 1.15 - .45 * f
                    x = u0
                    wide = np.interp(x, [0, .3, .7, 1], [w * .5, w, w * .85, .22])
                    pts.append(V(a + (b - a) * x, s * (wide + .02), Hz(f)))
                for p0, p1 in zip(pts, pts[1:]):
                    m.beam('wall', p0, p1, .16, .16)
        for f0, f1 in zip(fs, fs[1:]):   # 금빛 가장자리
            m.beam('trim', V(outer(f0) + .05, 0, Hz(f0)), V(outer(f1) + .05, 0, Hz(f1)), .5, .3, side=e)
        m.loft('trim', [ring(1, .06), [(*p[:2], p[2] + .35) for p in ring(1, .02)]], (True, True))
        # 밑단 부조 — 손잡은 사람들
        base = lambda g, z: [V(8.6 - g, -2.3 - g, z), V(18.6 + g, -2.3 - g, z), V(18.6 + g, 2.3 + g, z), V(8.6 - g, 2.3 + g, z)]
        m.loft('stone', [base(.3, 2.0), base(.3, 2.7), base(0, 2.8), base(0, 6.0), base(.25, 6.1), base(.25, 6.6)], (False, True))
        for s in (-1, 1):
            for i in range(9):
                r, h = 9.5 + 1.02 * i, 2.1 + .2 * math.sin(i * 1.9)
                m.beam('cream', V(r, s * 2.36, 2.9), V(r, s * 2.36, 2.9 + h), .5, .3, caps=True, side=o)
                m.blob('cream', V(r, s * 2.42, 3.1 + h + .1), (.23, .23, .28), 7, 5)
                if i:
                    m.beam('cream', V(r - 1.02, s * 2.46, 4.2), V(r, s * 2.46, 4.2), .16)
        if q % 2 == 0:   # 나가 분수
            m.lathe('stone', [(2.7, 2.0), (2.7, 2.8), (2.3, 2.8), (2.3, 2.5)], 24, at=V(21.2 - 1.2, 0, 0)[:2])
            m.lathe('water', [(2.3, 2.6), (0, 2.6)], 24, at=V(20.0, 0, 0)[:2])
            m.tube('patina', [V(18.6, 0, 3.0), V(18.9, .5, 4.0), V(19.0, -.2, 5.0), V(19.4, 0, 5.8), V(20.0, 0, 5.7)], [.6, .55, .48, .42, .2], 10)
            for a in (-.5, 0, .5):
                m.lathe('trim', [(.16, 5.9), (0, 6.9 - abs(a))], 5, at=V(19.2, a, 0)[:2])
            for z0, z1, r0, r1 in ((5.6, 5.3, 20.1, 20.6), (5.3, 4.3, 20.6, 21.1), (4.3, 2.6, 21.1, 21.4)):
                m.beam('glass', V(r0, 0, z0), V(r1, 0, z1), .14)
    for i in range(12):   # 가로등
        t = 2 * math.pi * (i + .5) / 12
        c = (35.6 * math.cos(t), 35.6 * math.sin(t))
        m.lathe('trim', [(.3, 0), (.14, .6), (.1, 5)], 6, at=c)
        m.blob('glass', (*c, 5.3), (.36, .36, .42), 8, 5)
    return m


def fortdenison():
    """포트 데니슨 — 항구 한가운데 바위섬의 사암 건물과 호주에 하나뿐인 마텔로 탑(1857년)(https://en.wikipedia.org/wiki/Fort_Denison).
    섬 모양 · 층 높이는 어림. 포는 하나도 넣지 않는다."""
    m = Mesh()
    ground(m, 52, -6.5, 0, 'water', rim=.95)
    shore = lambda g, z, k=0.0: [((37 * math.cos(t) * (1 + .05 * math.sin(3 * t + 1 + k)) + 1.2 * math.sin(9 * t + k)) * g, (15.5 * math.sin(t) * (1 + .07 * math.sin(4 * t + k)) + .9 * math.cos(11 * t)) * g, z + .3 * math.sin(7 * t + k)) for t in (2 * math.pi * i / 72 for i in range(72))]
    m.loft('rock', [shore(1.06, -.2), shore(1.0, .7, .3), shore(.96, 1.5, .5), shore(.86, 2.0, .2)], (False, True))
    rng = np.random.default_rng(3)
    for _ in range(46):   # 갯바위
        t = rng.random() * 2 * math.pi
        r = 1.02 + .1 * rng.random()
        s = .8 + 1.3 * rng.random()
        m.blob('rock', (37 * r * math.cos(t), 15.5 * r * math.sin(t), .3), (s * 1.3, s, s * .8), 6, 4)
    # 성벽 — 서쪽 끝은 둥근 보루, 동쪽에 탑
    def outline(g):
        pts = [(18 + g * .4, -10.5 - g), (18 + g * .4, 10.5 + g), (-18, 10.5 + g)]
        pts += [(-18 + (12 + g) * math.cos(a), (10.5 + g) * math.sin(a)) for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 15)[1:-1]]
        return pts + [(-18, -10.5 - g)]
    lay = lambda g, z: [(*p, z) for p in outline(g)]
    m.loft('wall', [lay(.7, .6), lay(0, 7.2)])
    m.loft('cream', [lay(0, 7.2), lay(.35, 7.3), lay(.35, 7.9), lay(0, 8.0)])
    m.loft('wall', [lay(0, 8.0), lay(0, 9.2)])
    m.loft('cream', [lay(0, 9.2), lay(.12, 9.25), lay(.12, 9.5), lay(-1.0, 9.5)])
    m.loft('wall', [lay(-1.0, 9.5), lay(-1.0, 7.4), lay(-1.1, 7.4)], (False, True))
    m.loft('stone', [lay(-1.1, 7.42), lay(-1.2, 7.45)], (False, True))
    for z in (2.2, 3.6, 5.0, 6.2):   # 돌 켜
        g = .7 * (7.2 - z) / 6.6
        m.loft('stone', [lay(g + .02, z), lay(g + .06, z + .06), lay(g + .06, z + .16), lay(g + .02, z + .22)])
    F = face(3, 18, 10.5)   # 남쪽 벽 — 창과 문
    B = face(1, 18, 10.5)
    for i in range(7):
        for G in (F, B):
            u = -14.4 + 4.0 * i
            m.plate('cream', G, u - .85, u + .85, 3.2, 5.9, 0, .62)
            m.pane('glass', G, u, 3.5, 1.05, 2.1, .7, .3)
    # 막사 — 길고 낮은 집, 굴뚝 셋
    m.box('cream', -15, 9, -5.2, 5.2, 7.4, 11.4)
    hipped(m, 'roof', -15, 9, -5.2, 5.2, 11.6, 3.4, .7)
    for k in range(4):
        G, w = face(k, 12, 5.2, -3, 0), 5.2 if k % 2 == 0 else 12
        for u in np.linspace(-w + 1.8, w - 1.8, 3 if w < 6 else 8):
            m.pane('trim', G, u, 8.1, 1.4, 2.4, .06, 0)
            m.pane('glass', G, u, 8.3, 1.0, 2.0, .12, 0)
    for x in (-11, -3, 5):
        m.box('wall', x - .7, x + .7, -.6, .6, 13.6, 17.2)
        m.box('trim', x - .9, x + .9, -.8, .8, 17.2, 17.6)
    # 마텔로 탑
    c = (22.5, 0)
    m.lathe('wall', [(9.6, .8), (8.7, 7.5), (8.0, 15.6)], 48, at=c)
    for z in np.arange(2.2, 15, 1.3):
        r = float(np.interp(z, [.8, 7.5, 15.6], [9.6, 8.7, 8.0]))
        m.lathe('stone', [(r + .01, z), (r + .06, z + .05), (r + .05, z + .15), (r - .02, z + .2)], 48, at=c)
    m.lathe('cream', [(8.0, 15.4), (8.7, 15.8), (8.7, 16.5), (8.1, 16.6)], 48, at=c)
    m.lathe('wall', [(8.1, 16.5), (8.0, 18.4)], 48, at=c)
    m.lathe('cream', [(8.0, 18.3), (8.25, 18.4), (8.25, 18.8), (6.4, 18.8), (6.4, 17.0), (0, 17.0)], 48, at=c)
    for i in range(8):
        t = 2 * math.pi * i / 8 + .39
        r = 8.35
        G = lambda u, v, d, t=t: (c[0] + (r + d) * math.cos(t) - u * math.sin(t), c[1] + (r + d) * math.sin(t) + u * math.cos(t), v)
        m.plate('cream', G, -.9, .9, 10.2, 13.2, -.6, .3)
        m.pane('glass', G, 0, 10.6, 1.0, 2.2, .36, .3)
    m.lathe('trim', [(1.7, 17), (1.7, 17.8), (1.3, 17.9)], 16, at=c)   # 등대 등 · 깃대
    m.lathe('glass', [(1.2, 17.8), (1.2, 20.0)], 16, at=c)
    m.lathe('roof', [(1.7, 20), (1.4, 20.5), (.4, 21.4), (0, 21.8)], 16, at=c)
    p = (c[0] - 4.4, 0)
    m.lathe('frame', [(.18, 17), (.1, 29), (0, 29.4)], 8, at=p)
    for i in range(5):
        x0, x1 = p[0] - .1 - 1.0 * i, p[0] - 1.1 - 1.0 * i
        y0, y1 = .35 * math.sin(i * 1.2), .35 * math.sin((i + 1) * 1.2)
        for a, b in (((x0, y0), (x1, y1)), ((x1, y1), (x0, y0))):
            m.quad('roof', (*a, 25.8), (*b, 25.8), (*b, 28.6), (*a, 28.6))
    # 선착장 · 배 · 야자
    m.box('deck', -9, -5, -31, -14, 1.5, 1.9)
    for y in (-30, -25, -20, -16):
        for x in (-8.7, -5.3):
            m.lathe('frame', [(.3, -.2), (.3, 2.9)], 7, at=(x, y))
    for e in (-8.8, -5.2):
        m.beam('trim', (e, -31, 2.9), (e, -14, 2.9), .12)
    for i in range(7):
        m.box('stone', -8.6, -5.4, -14.4 + .5 * i, -10.8, 1.2, 1.9 + .75 * (i + 1))
    hull = lambda g, z, k: [(x * k + 4 + g, y * k - 28.5, z) for x, y in ((-7, -2), (5, -2), (8.6, 0), (5, 2), (-7, 2))]
    m.loft('cream', [hull(0, -.1, .86), hull(0, 1.6, 1)], (False, True))
    m.box('roof', -.5, 8.4, -29.9, -27.1, 1.6, 1.9)
    m.box('cream', -.8, 7, -29.8, -27.2, 1.9, 3.5)
    m.box('glass', -.9, 7.1, -29.9, -27.1, 2.4, 3.1)
    m.box('trim', -1.3, 7.6, -30.2, -26.8, 3.5, 3.8)
    for x, y in ((-24, 3), (-23, -4), (12.2, -7.2)):
        m.tube('deck', [(x, y, 7.4), (x + .2, y, 10.4), (x, y, 13.4)], [.34, .26, .22], 7)
        for i in range(10):
            t = 2 * math.pi * i / 10
            q = lambda r, z: (x + r * math.cos(t), y + r * math.sin(t), z)
            for (r0, z0, w), (r1, z1) in zip(((.1, 13.4, .5), (1.2, 14.1, .7), (2.3, 13.6, .45)), ((1.2, 14.1), (2.3, 13.6), (2.8, 12.6))):
                m.beam('leaf', q(r0, z0), q(r1, z1), w, .1, side=(-math.sin(t), math.cos(t), 0))
    return m


def chapultepec():
    """차풀테펙 성 — 숲 언덕 꼭대기의 성, 탑 「카바예로 알토」(https://en.wikipedia.org/wiki/Chapultepec_Castle).
    언덕은 낮춰 그렸고 아치 회랑 · 옥상 정원 · 층 높이는 어림."""
    m = Mesh()
    ground(m, 92, -10, 0, 'grass', rim=.95)
    n, TOP = 84, 34.0
    def ring(h, k=0.0):
        f = h / TOP
        r = np.interp(f, [0, .15, .4, .7, .9, 1], [76, 71, 62, 55, 51, 48])
        return [((r + (3.4 * math.sin(5 * t + 1 + 3 * f) + 1.8 * math.sin(11 * t + 7 * f)) * (1 - f)) * math.cos(t), ((r * .7) + (2.6 * math.sin(4 * t + 2 * f) + 1.4 * math.sin(9 * t)) * (1 - f)) * math.sin(t), h) for t in (2 * math.pi * i / n for i in range(n))]
    slope = lambda a, b, c, d: (lambda q: 'rock' if q[2] / (np.linalg.norm(q) + 1e-9) < .42 + .22 * math.sin(a[0] * .16 + a[1] * .1) else 'leaf')(np.cross(np.subtract(c, a), np.subtract(d, b)))
    m.loft(slope, [ring(h) for h in (0, 3, 7, 12, 17, 22, 27, 31, 34)], (False, False))
    m.loft('stone', [ring(TOP), [(p[0] * .98, p[1] * .98, TOP + .1) for p in ring(TOP)]], (False, True))
    # 빙 돌아 오르는 길
    path = []
    for q in np.linspace(0, 1, 150):
        t = -math.pi / 2 + 2 * math.pi * 1.06 * q
        h = 1 + (TOP - .5) * q
        r = ring(min(h, TOP))[int((t % (2 * math.pi)) / (2 * math.pi) * n) % n]
        o = math.hypot(r[0], r[1])
        path.append(np.array([r[0] * (1 + 1.6 / o), r[1] * (1 + 1.6 / o), h + .5]))
    raw = np.array(path)   # 꺾임을 고르게 편다
    path = [raw[max(0, i - 5):i + 6].mean(axis=0) for i in range(len(raw))]
    for a, b in zip(path, path[1:]):
        sd = (a[0], a[1], 0)
        m.beam('cream', a, b, 4.4, 1.0, side=sd)
        m.beam('stone', a - (0, 0, 2.4), b - (0, 0, 2.4), 3.6, 4.0, side=sd)
        o = np.array([a[0], a[1], 0]) / math.hypot(a[0], a[1])
        m.beam('stone', a + o * 2.1 + (0, 0, .8), b + o * 2.1 + (0, 0, .8), .5, 1.0, side=sd)
    rng = np.random.default_rng(17)
    done = []
    while len(done) < 210:   # 숲
        t, f = rng.random() * 2 * math.pi, rng.random() ** .8
        h = 27 * (1 - f) - 2
        i = int(t / (2 * math.pi) * n)
        if h < 0:
            r = 76 + 9 * rng.random()
            x, y, h = r * math.cos(t), r * .82 * math.sin(t) * 1.15, 0
            if math.hypot(x, y) > 84:
                continue
        else:
            x, y, _ = ring(h)[i]
        if any((x - a) ** 2 + (y - b) ** 2 < 14 for a, b in done) or (abs(x) < 7 and y < -50) or any((x - p[0]) ** 2 + (y - p[1]) ** 2 < 17 for p in path):
            continue
        done.append((x, y))
        s = 2.6 + 1.6 * rng.random()
        m.lathe('leaf', [(s * .5, h - .6), (s, h + s * .7), (s * .75, h + s * 1.4), (0, h + s * 2)], 7, at=(x, y))
    # 아랫단 — 높은 축대와 난간 테라스
    Z0 = TOP + 7
    m.frustum('stone', [(-41, -21), (41, -21), (41, 21), (-41, 21)], [(-39.5, -19.5), (39.5, -19.5), (39.5, 19.5), (-39.5, 19.5)], TOP - 3, Z0)
    m.box('trim', -40.2, 40.2, -20.2, 20.2, Z0 - .1, Z0 + .5)
    Z0 += .5
    def rail(x0, x1, y0, y1, z, mat='cream'):
        for (a, b), (c, d) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            L = math.hypot(c - a, d - b)
            m.beam(mat, (a, b, z + 1.15), (c, d, z + 1.15), .4, .25)
            for t in np.linspace(0, 1, int(L / 1.1) + 1):
                big = abs(t * L % 6.6) < .55
                m.beam(mat, (a + (c - a) * t, b + (d - b) * t, z), (a + (c - a) * t, b + (d - b) * t, z + (1.5 if big else 1.1)), .5 if big else .2, caps=big)
    rail(-39.6, 39.6, -19.6, 19.6, Z0)
    for k in range(4):   # 축대의 버팀벽
        F, w = face(k, 40, 20), 20 if k % 2 == 0 else 40
        for u in np.arange(-w + 3, w - 2, 6.6):
            m.plate('wall', F, u - .7, u + .7, TOP - 2, Z0 - 1.6, -.4, 1.0)
    # 회랑 두 층 — 앞뒤로 아치
    def arcade(cx, cy, hx, hy, z, h, bay, mat='cream', back=1.8):
        m.box('red', cx - hx + back, cx + hx - back, cy - hy + back, cy + hy - back, z, z + h)
        for k in range(4):
            w, d = (hy, hx) if k % 2 == 0 else (hx, hy)
            cnt = max(1, int(round(2 * w / bay)))
            b = 2 * w / cnt
            for i in range(cnt):
                u0 = -w + b * (i + .5)
                F0 = face(k, hx, hy, cx, cy)
                F = lambda u, v, e, u0=u0, F0=F0: F0(u0 + u, v, e)
                m.arched(mat, F, b + .01, h, b * .66, h * .8, .7, 8, base=z)
                m.pane('glass', F, 0, z + .4, b * .34, h * .6, -back + .1, .5)
                m.plate('trim', F, -b / 2 - .28, -b / 2 + .28, z, z + h, 0, .3)
            F = face(k, hx, hy, cx, cy)
            m.plate('trim', F, -w, w, z + h - .7, z + h + .2, -back, .6)
        m.box('stone', cx - hx, cx + hx, cy - hy, cy + hy, z + h - .2, z + h + .2)
    arcade(0, 0, 33, 14, Z0, 7.2, 4.4)
    Z1 = Z0 + 7.4
    rail(-32.6, 32.6, -13.6, 13.6, Z1)
    arcade(-19, 0, 12.5, 11, Z1, 6.0, 4.2)
    hipped(m, 'patina', -31.5, -6.5, -11, 11, Z1 + 6.5, 3.2, .8, 8)
    # 알카사르 — 옥상 정원 가운데 탑
    arcade(17, 0, 13.5, 11, Z1, 6.0, 3.9)
    Z2 = Z1 + 6.2
    rail(3.9, 30.1, -10.6, 10.6, Z2)
    for x in np.arange(5.5, 30, 2.6):   # 바둑판 바닥 · 화분
        for y in np.arange(-9.1, 9, 2.6):
            if (round((x - 5.5) / 2.6) + round((y + 9.1) / 2.6)) % 2:
                m.box('red', x - 1.3, x + 1.3, y - 1.3, y + 1.3, Z2, Z2 + .06)
    for x, y in ((7, -8), (7, 8), (27.4, -8), (27.4, 8), (12, 8.4), (22, 8.4), (12, -8.4), (22, -8.4)):
        m.lathe('red', [(.6, Z2), (.8, Z2 + .8), (0, Z2 + .8)], 8, at=(x, y))
        m.blob('leaf', (x, y, Z2 + 1.6), (1.0, 1.0, 1.0), 8, 5)
    c, o = (17, 0), math.pi / 8
    m.box('cream', c[0] - 5, c[0] + 5, -5, 5, Z2, Z2 + 5)
    m.box('trim', c[0] - 5.4, c[0] + 5.4, -5.4, 5.4, Z2 + 4.6, Z2 + 5.3)
    for k in range(4):
        F = face(k, 5, 5, c[0], 0)
        for u in (-2.9, 0, 2.9):
            m.pane('trim', F, u, Z2 + .5, 1.9, 3.7, .06, .5)
            m.pane('glass', F, u, Z2 + .7, 1.3, 3.2, .14, .5)
    Z3 = Z2 + 5.3
    m.lathe('cream', [(3.7, Z3), (3.7, Z3 + 9)], 8, at=c, phase=o)
    for z in (Z3, Z3 + 4.2, Z3 + 8.6):
        m.lathe('trim', [(3.7, z), (4.2, z + .1), (4.2, z + .7), (3.7, z + .8)], 8, at=c, phase=o)
    for i in range(8):
        t = math.pi * i / 4
        a = 3.7 * math.cos(o)
        F = lambda u, v, d, t=t: (c[0] + (a + d) * math.cos(t) - u * math.sin(t), c[1] + (a + d) * math.sin(t) + u * math.cos(t), v)
        for z in (Z3 + 1.1, Z3 + 5.2):
            m.pane('glass', F, 0, z, 1.3, 2.8, .08, .5)
        m.beam('cream', (c[0] + 4 * math.cos(t + o), c[1] + 4 * math.sin(t + o), Z3 + 9.2), (c[0] + 4 * math.cos(t + o), c[1] + 4 * math.sin(t + o), Z3 + 10.4), .5, caps=True)
    m.lathe('cream', [(2.8, Z3 + 9.2), (2.8, Z3 + 11.4)], 16, at=c)
    m.lathe('patina', [(3.2, Z3 + 11.3), (3.0, Z3 + 12.6), (2.2, Z3 + 13.8), (1.0, Z3 + 14.6), (0, Z3 + 14.8)], 16, at=c)
    m.lathe('frame', [(.2, Z3 + 14.6), (.12, Z3 + 23), (0, Z3 + 23.4)], 8, at=c)
    for i in range(6):
        x0, x1 = c[0] + .1 + 1.1 * i, c[0] + 1.2 + 1.1 * i
        y0, y1 = .4 * math.sin(i * 1.1), .4 * math.sin((i + 1) * 1.1)
        mat = 'patina' if i < 2 else 'cream' if i < 4 else 'red'
        for a, b in (((x0, y0), (x1, y1)), ((x1, y1), (x0, y0))):
            m.quad(mat, (*a, Z3 + 19), (*b, Z3 + 19), (*b, Z3 + 22.8), (*a, Z3 + 22.8))
    # 언덕 앞 큰길과 문
    m.box('cream', -5, 5, -86, -52, 0, .5)
    for s in (-1, 1):
        m.box('stone', s * 6.4 - 1, s * 6.4 + 1, -80, -78, 0, 6)
        m.blob('trim', (s * 6.4, -79, 6.7), (.9, .9, .9), 10, 6)
    return m


def louvre():
    """루브르 궁전 — 나폴레옹 안뜰, 가운데 시계 채(파비용 드 로를로주)와 양 날개, 유리 피라미드(https://en.wikipedia.org/wiki/Louvre_Palace).
    안뜰을 줄여 ㄷ자 한 도막만 세웠다. 피라미드(밑변 35 m · 높이 21.6 m)와 층 높이는 어림."""
    m = Mesh()
    ground(m, 92, -9, 0, 'stone', rim=.95)
    def ring(x0, x1, y0, y1, g, z):
        return [(x0 - g, y0 - g, z), (x1 + g, y0 - g, z), (x1 + g, y1 + g, z), (x0 - g, y1 + g, z)]
    def block(x0, x1, y0, y1, floors, mans, bay=4.6, dormer=True, sides=(0, 1, 2, 3), curve=False):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        top = sum(floors)
        m.box('cream', x0, x1, y0, y1, 0, top)
        for k in sides:
            F, w = face(k, hx, hy, cx, cy), hy if k % 2 == 0 else hx
            n = max(1, int(round(2 * w / bay)))
            b, z = 2 * w / n, 0
            for f, h in enumerate(floors):
                m.plate('white', F, -w, w, z + h - .55, z + h, 0, .55)
                for i in range(n):
                    u = -w + b * (i + .5)
                    if f == 0:   # 아치 회랑
                        m.pane('white', F, u, 0, b * .72, h - 1.1, .1, .5)
                        m.pane('deck', F, u, 0, b * .54, h - 1.7, .16, .5)
                        m.pane('glass', F, u, .9, b * .4, h - 3.1, .22, .5)
                    else:
                        m.plate('white', F, u - 1.15, u + 1.15, z + .7, z + h - 1.3, 0, .16)
                        m.pane('glass', F, u, z + 1.0, 1.55, h - 2.7, .24, 0)
                        if f == 1:   # 창 위 박공
                            m.quad('white', F(u - 1.4, z + h - 1.35, .4), F(u + 1.4, z + h - 1.35, .4), F(u, z + h - .62, .4), F(u - .7, z + h - .98, .4))
                z += h
            z = 0
            for f, h in enumerate(floors):   # 벽기둥
                for i in range(n + 1):
                    u = -w + b * i
                    m.plate('white', F, u - .3, u + .3, z, z + h - .5, 0, .34)
                z += h
        z = top
        m.loft('white', [ring(x0, x1, y0, y1, .5, z), ring(x0, x1, y0, y1, .5, z + .9), ring(x0, x1, y0, y1, 0, z + .9)])
        if curve:   # 배부른 네모 돔
            prof = [(0, 0), (-.5, .22), (-1.3, .45), (-2.7, .68), (-4.6, .86), (-6.6, 1)]
        else:
            prof = [(-.2, 0), (-2.2, .8), (-3.6, 1)]
        m.loft('roof', [ring(x0, x1, y0, y1, max(g, -min(hx, hy) + .3), z + .8 + mans * t) for g, t in prof], (False, True))
        g = max(prof[-1][0], -min(hx, hy) + .3)
        m.loft('trim', [ring(x0, x1, y0, y1, g + .25, z + .7 + mans), ring(x0, x1, y0, y1, g + .25, z + 1.3 + mans), ring(x0, x1, y0, y1, g, z + 1.3 + mans)], (False, True))
        if dormer:
            for k in sides:
                F, w = face(k, hx, hy, cx, cy), hy if k % 2 == 0 else hx
                n = max(1, int(round(2 * w / (bay * 2))))
                for i in range(n):
                    u = -w + 2 * w * (i + .5) / n
                    m.plate('white', F, u - 1.2, u + 1.2, z + .9, z + 3.6, -3.4, -.3)
                    m.pane('glass', F, u, z + 1.2, 1.4, 2.2, -.2, .5)
                    m.quad('white', F(u - 1.5, z + 3.6, -.2), F(u + 1.5, z + 3.6, -.2), F(u, z + 4.7, -.2), F(u - .75, z + 4.15, -.2))
                    m.quad('roof', F(u - 1.5, z + 3.6, -.2), F(u, z + 4.7, -.2), F(u, z + 4.7, -4), F(u - 1.5, z + 3.6, -4))
                    m.quad('roof', F(u, z + 4.7, -.2), F(u + 1.5, z + 3.6, -.2), F(u + 1.5, z + 3.6, -4), F(u, z + 4.7, -4))
                    if i:
                        v = -w + 2 * w * i / n
                        q = F(v, z + 1.0, .1)
                        m.lathe('white', [(.42, z + .9), (.36, z + 2.6), (.16, z + 2.9)], 7, at=q[:2])   # 난간 위 석상
                        m.blob('white', (q[0], q[1], z + 3.1), (.26, .26, .32), 7, 5)
        return z + 1.3 + mans
    W3 = (6.6, 6.2, 5.0)
    for s in (-1, 1):
        block(*sorted((s * 11, s * 50)), 46, 57, W3, 6.4, sides=(1, 3))
        block(*sorted((s * 50, s * 61.5)), 4, 57, W3, 6.4)
        t = block(*sorted((s * 48.6, s * 63)), -12, 5, (6.8, 6.4, 5.4, 3.6), 10, 4.7, True, curve=True)
        for x in (s * 52, s * 59.6):
            m.box('cream', x - .9, x + .9, 20, 22.4, 20, 27.5)
            m.box('cream', x - .9, x + .9, 38, 40.4, 20, 27.5)
    # 시계 채
    t = block(-11, 11, 43, 60, (6.8, 6.6, 5.6, 5.4), 13, 5.4, False, curve=True)
    F = face(3, 11, 8.5, 0, 51.5)
    for s in (-1, 1):
        for u in (4.2, 9.4):   # 짝 기둥
            for z0, z1 in ((0, 6.2), (6.9, 12.9)):
                m.lathe('white', [(.62, z0), (.62, z0 + .4), (.46, z0 + .6), (.42, z1 - .6), (.62, z1)], 10, at=(s * u, 42.4))
    z = 24.4
    m.plate('white', F, -6.2, 6.2, z, z + 1.0, -3, 1.0)
    m.quad('white', F(-6.4, z + 1, .9), F(6.4, z + 1, .9), F(0, z + 4.4, .9), F(-3.2, z + 2.7, .9))
    m.plate('white', F, -2.6, 2.6, z + 1, z + 6.6, -4, .2)
    c = F(0, z + 5.0, .3)
    face_ = lambda r, d: [F(r * math.cos(a), z + 4.6 + r * math.sin(a), d) for a in (2 * math.pi * i / 24 for i in range(24))]
    m.loft('trim', [face_(1.9, .1), face_(1.9, .5), face_(1.5, .55)], (False, False))
    m.loft('glass', [face_(1.5, .45), face_(1.45, .5)], (False, True))
    m.beam('frame', F(0, z + 4.6, .62), F(0, z + 5.8, .62), .16, .1)
    m.beam('frame', F(0, z + 4.6, .62), F(.8, z + 4.3, .62), .16, .1)
    m.lathe('white', [(2.3, t - .2), (2.3, t + 2.6), (2.7, t + 2.8), (2.7, t + 3.2)], 8, at=(0, 51.5), phase=math.pi / 8)
    m.lathe('roof', [(2.6, t + 3.1), (2.0, t + 4.4), (.6, t + 5.4), (0, t + 7.4)], 8, at=(0, 51.5), phase=math.pi / 8)
    # 유리 피라미드
    def pyramid(cx, cy, half, h, n, w):
        apex = np.array([cx, cy, h])
        m.box('stone', cx - half - .5, cx + half + .5, cy - half - .5, cy + half + .5, 0, .35)
        for k in range(4):
            F = face(k, half, half, cx, cy)
            a, b = np.array(F(-half, .35, 0)), np.array(F(half, .35, 0))
            m.quad('water', a, b, apex, (a + apex) / 2)
            out = np.cross(b - a, apex - a)
            out = out / np.linalg.norm(out)
            for i in range(n):   # 마름모 살
                p, l, r = a + (b - a) * i / n, apex + (b - apex) * i / n, a + (apex - a) * i / n
                m.beam('white', p + out * .05, l + out * .05, w * (2 if i == 0 else 1), w, side=out)
                if i:
                    m.beam('white', p + out * .05, r + out * .05, w, w, side=out)
    pyramid(0, 2, 17.5, 21.6, 18, .16)
    F = face(3, 17.5, 17.5, 0, 2)   # 드나드는 문
    m.plate('white', F, -2.2, 2.2, .35, 4.2, -3.2, .3)
    m.pane('glass', F, 0, .35, 3.4, 3.4, .38, 0)
    for x, y in ((-33, 2), (33, 2), (0, 33)):
        pyramid(x, y, 3.6, 4.6, 6, .12)
    def pool(pts):   # 세모 연못
        c = np.mean(np.array(pts), axis=0)
        for r, z0, z1, mat in ((1.0, 0, .55, 'stone'), (.88, .5, .6, 'water')):
            q = [tuple(c + (np.array(p) - c) * r) for p in pts]
            m.frustum(mat, q, q, z0, z1)
    for s in (-1, 1):
        for tri in ([(20, -18), (34, -4), (20, -4)], [(20, 8), (34, 8), (20, 22)], [(4, -18.5), (18, -18.5), (18, -32)]):
            pool([(s * x, y) for x, y in tri][::s])
        for x, y in ((41, -30), (30, -44), (41, 34)):
            m.lathe('frame', [(.7, 0), (.4, .8), (.22, 1.2), (.18, 5.6)], 8, at=(s * x, y))
            m.blob('glass', (s * x, y, 6.2), (.6, .6, .75), 8, 5)
    for x in np.arange(-40, 41, 8):   # 바닥 돌 줄
        m.box('wall', x - .15, x + .15, -62, -34, 0, .06)
    for y in (-60, -50, -40):
        m.box('wall', -44, 44, y - .15, y + .15, 0, .06)
    return m


def sphinx():
    """기자의 대스핑크스 — 길이 73 m · 높이 20 m · 엉덩이 너비 19 m(https://en.wikipedia.org/wiki/Great_Sphinx_of_Giza).
    바위를 깎아 낸 구덩이 안에 앉아 있고, 앞발 사이에 「꿈의 비석」. 코는 없는 지금 모습. 얼굴 · 켜는 어림."""
    m = Mesh()
    R = 46.5
    ground(m, 50, -7, 0, 'cream', rim=R / 50)
    layer = lambda *q: 'wall' if max(p[2] for p in q) - min(p[2] for p in q) > 1.7 else ('stone', 'wall', 'wall', 'cream', 'wall')[int(np.mean([p[2] for p in q]) / .95) % 5]
    # 구덩이 — 뒤와 옆이 깎인 바위 턱
    ts = np.linspace(-.42, math.pi + .42, 90)
    def lip(t):
        c, s = math.cos(t), math.sin(t)
        x, y = 15.5 * np.sign(c) * abs(c) ** .45, -4 + 43.5 * np.sign(s) * abs(s) ** .55
        h = 6.6 * min(1, max(0, (math.sin(t) + .4) / .7)) + .35 * math.sin(9 * t)
        return np.array([x + .5 * math.sin(13 * t), y, 0]), max(.05, h), np.array([R * c, R * s, 0]) * .985
    for t0, t1 in zip(ts, ts[1:]):
        (a, ha, oa), (b, hb, ob) = lip(t0), lip(t1)
        up = lambda p, h: (p[0], p[1], h)
        for f0, f1, g in ((0, .34, 0), (.34, .68, .5), (.68, 1, .9)):   # 켜 셋
            aa, bb = a * (1 + g * .02), b * (1 + g * .02)
            m.quad(('stone', 'wall', 'cream')[int(f0 * 3.1)], up(bb, hb * f0), up(aa, ha * f0), up(aa, ha * f1), up(bb, hb * f1))
        m.quad('stone', up(a, ha), up(oa, ha * .8), up(ob, hb * .8), up(b, hb))
        m.quad('wall', up(oa, 0), up(ob, 0), up(ob, hb * .8), up(oa, ha * .8))
    # 몸 — 가로 켜가 닳은 바위
    def body(y, w, h, base=0.0, x=0.0, sq=.72, wear=1.0, n=40):
        out = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            z = base + h * (.5 + .5 * np.sign(c) * abs(c) ** sq)
            k = 1 + wear * (.035 * math.sin(z * 3.3) + .022 * math.sin(z * 5.9 + y * .13)) + wear * .02 * math.sin(y * .55 + z)
            out.append((x + w * np.sign(s) * abs(s) ** sq * k, y, z))
        return out
    prof = [(-13.5, 3.8, 9.8), (-12.6, 5.2, 11.4), (-10, 6.2, 12.2), (-5, 6.6, 12.0), (1, 6.4, 11.3), (8, 6.3, 10.9), (15, 6.7, 11.2), (21, 7.4, 11.8), (27, 7.7, 11.7), (31.5, 7.1, 10.2), (34.4, 5.4, 7.4), (35.8, 3.2, 4.4)]
    ys = np.linspace(-13.5, 35.8, 50)
    P = np.array(prof)
    m.loft(layer, [body(y, np.interp(y, P[:, 0], P[:, 1]), np.interp(y, P[:, 0], P[:, 2])) for y in ys], (True, True))
    for s in (-1, 1):
        # 앞발 — 다시 쌓은 돌
        legs = [(-36.4, 1.7, 2.2), (-35.8, 2.3, 3.0), (-33, 2.5, 3.5), (-29, 2.2, 3.5), (-22, 2.2, 3.9), (-15, 2.5, 5.0), (-9, 2.9, 6.6), (-3, 2.6, 5.2)]
        m.loft('cream', [body(y, w, h, 0, s * 5.7, .5, .25, 24) for y, w, h in legs], (True, True))
        for y0 in np.arange(-32, -14, 2.4):   # 돌 이음
            w, h = np.interp(y0, [q[0] for q in legs], [q[1] for q in legs]), np.interp(y0, [q[0] for q in legs], [q[2] for q in legs])
            m.loft('stone', [body(y0, w + .05, h + .05, 0, s * 5.7, .5, .25, 24), body(y0 + .16, w + .05, h + .05, 0, s * 5.7, .5, .25, 24)])
        for z in (1.1, 2.2):
            for e in (-1, 1):
                m.beam('stone', (s * 5.7 + e * 2.26, -31, z), (s * 5.7 + e * 2.28, -16, z), .1, .14)
        for i in range(4):   # 발가락
            m.blob('cream', (s * 5.7 - 1.65 + 1.1 * i, -36.1, 1.25), (.56, 1.1, 1.3), 10, 6)
        # 뒷다리
        m.blob(layer, (s * 7.0, 25.5, 4.6), (3.2, 7.4, 5.4), 22, 12)
        m.loft('cream', [body(y, w, h, 0, s * x, .5, .25, 20) for y, w, h, x in ((7.0, 1.2, 1.6, 8.7), (7.8, 1.7, 2.4, 8.7), (12, 1.6, 2.6, 8.6), (18, 1.7, 3.0, 8.4), (25, 1.9, 3.4, 8.0))], (True, True))
        for i in range(4):
            m.blob('cream', (s * 8.7 - 1.2 + .8 * i, 7.3, .8), (.42, .8, .85), 8, 5)
        # 옆구리 밑단을 두른 돌
        for i in range(6):
            m.box('cream', *sorted((s * 5.4, s * (7.6 - .22 * i))), 2 + .4 * i, 18, .55 * i, .55 * (i + 1))
    m.tube('wall', [(3, 35.6, 1.0), (8.6, 34, 1.1), (11.0, 28.5, 1.6), (10.4, 24, 3.4), (9.6, 21, 4.6)], [.8, .8, .7, .6, .5], 9)   # 꼬리
    # 가슴 · 목
    m.loft(layer, [[(w * math.cos(t), -9.6 + d * math.sin(t), z) for t in (2 * math.pi * i / 28 for i in range(28))] for z, w, d in ((7, 5.2, 4.6), (9.5, 4.5, 3.9), (11, 3.6, 3.2), (12.4, 2.9, 2.8), (13.6, 2.8, 2.8))])
    # 네메스 두건 — 아래로 벌어지고 주름진 천
    hood = [(11.2, 5.0, 2.2, -7.7), (12.4, 5.3, 2.7, -8.0), (14.0, 5.05, 3.1, -8.3), (15.8, 4.5, 3.4, -8.6), (17.4, 3.95, 3.5, -8.8), (18.6, 3.5, 3.3, -8.9), (19.5, 2.7, 2.6, -8.8), (19.95, 1.4, 1.4, -8.7)]
    H = np.array(hood)
    zs = np.linspace(11.2, 19.95, 30)
    def cloth(i, z):
        w, d, y = (np.interp(z, H[:, 0], H[:, j]) for j in (1, 2, 3))
        k = 1 + (.022 if i % 2 else -.012)
        out = []
        for j in range(36):
            t = 2 * math.pi * j / 36
            c, s = math.cos(t), math.sin(t)
            out.append((w * k * np.sign(c) * abs(c) ** .8, y + d * k * np.sign(s) * abs(s) ** .8, z))
        return out
    m.loft(lambda *q: 'wall' if int(np.mean([p[2] for p in q]) / .6) % 2 else 'stone', [cloth(i, z) for i, z in enumerate(zs)], (True, True))
    # 얼굴 — 코가 떨어져 나간 자리
    fy = -11.5
    def visage(f, g=0.0):
        """얼굴 껍데기 — f 는 앞으로 나온 정도(0 → 1)"""
        out, a = [], math.sqrt(max(0, 1 - f * f))
        for j in range(28):
            t = 2 * math.pi * j / 28
            c, s = math.cos(t), math.sin(t)
            wide = 2.55 if s > 0 else 2.55 - .75 * s * s
            out.append((wide * a * np.sign(c) * abs(c) ** .85, fy - 2.0 * f + .35, 15.3 + (2.9 if s > 0 else 2.95) * a * np.sign(s) * abs(s) ** .85))
        return out
    m.loft('cream', [[(x, fy + 1.6, z) for x, _, z in visage(0)]] + [visage(f) for f in (0, .3, .55, .75, .88, .96)], (False, True))
    Y = lambda x, z: fy + .35 - 2.0 * math.sqrt(max(0, 1 - (x / 2.55) ** 2 - ((z - 15.3) / 2.95) ** 2))
    for s in (-1, 1):
        x = s * 1.05
        m.blob('wall', (x, Y(x, 15.9) + .05, 15.9), (.62, .16, .3), 12, 6)   # 눈
        m.blob('stone', (x, Y(x, 15.9) - .06, 15.88), (.24, .1, .2), 8, 5)
        for a, b in (((s * .4, 16.35), (s * 1.1, 16.6)), ((s * 1.1, 16.6), (s * 1.85, 16.3))):   # 눈썹
            m.beam('wall', (a[0], Y(*a) - .02, a[1]), (b[0], Y(*b) - .02, b[1]), .2, .2, caps=True)
        m.loft('cream', [[(s * (2.6 + .35 * f) + (0 if f else -.1 * s), -10.9 + .75 * math.cos(t) * (1 - .3 * f), 15.6 + 1.05 * math.sin(t) * (1 - .3 * f)) for t in (s * 2 * math.pi * i / 14 for i in range(14))] for f in (0, 1, 1.6)], (False, True))   # 귀
        m.beam('wall', (s * .0, Y(0, 13.95) - .03, 13.95), (s * 1.0, Y(1.0, 14.05) + .0, 14.05), .2, .22, caps=True)   # 입
        m.beam('stone', (s * .28, Y(.28, 15.6) + .02, 15.65), (s * .5, Y(.5, 14.75) + .02, 14.75), .14, .12, caps=True)   # 떨어진 코 자국
    m.beam('stone', (-.5, Y(.5, 14.72) + .02, 14.72), (.5, Y(.5, 14.72) + .02, 14.72), .16, .14, caps=True)
    m.beam('cream', (-.75, Y(.7, 13.7), 13.7), (.75, Y(.7, 13.7), 13.7), .3, .24, caps=True)
    band = [(x, -12.35 + .32 * (abs(x) / 3.2) ** 2 * 6, 17.75) for x in np.linspace(-3.4, 3.4, 11)]
    for a, b in zip(band, band[1:]):   # 이마 띠
        m.beam('cream', a, b, .5, .5, caps=True)
    m.blob('stone', (0, -12.6, 18.2), (.34, .3, .6), 8, 6)
    # 꿈의 비석 · 작은 제단
    m.box('stone', -1.6, 1.6, -15.6, -14.6, 0, .5)
    G = face(3, 1.1, .4, 0, -15.1)
    m.box('rose', -1.1, 1.1, -15.5, -14.7, .5, 3.2)
    m.pane('rose', G, 0, .5, 2.2, 3.7, .02, .45)
    for i in range(8):
        m.plate('stone', G, -.85, .85, .9 + .28 * i, .98 + .28 * i, 0, .06)
    m.box('stone', -1.0, 1.0, -20.6, -19.4, 0, .9)
    for i in range(8):   # 앞발 사이 바닥
        m.box('stone', -3.1, 3.1, -34 + 2.3 * i, -32 + 2.3 * i, 0, .12)
    # 앞쪽 신전 터 — 낮은 돌 토막
    rng = np.random.default_rng(5)
    for x in (-26, -21, -16, 16, 21, 26):
        for y in (-33, -28):
            if math.hypot(x, y) < R - 4:
                h = 1.4 + 2.4 * rng.random()
                m.box('wall', x - 1.7, x + 1.7, y - 1.5, y + 1.5, 0, h)
                m.box('stone', x - 1.72, x + 1.72, y - 1.52, y + 1.52, h * .5, h * .5 + .12)
    return m


def lapaarches():
    """라파 아치(카리오카 수도교) — 두 층 흰 아치, 전체 270 m 에 아치 42개 · 높이 17.6 m(https://en.wikipedia.org/wiki/Carioca_Aqueduct).
    그 가운데 열 칸만 떼어 세웠다. 위로는 산타 테레사 전차. 칸 너비 · 벽 두께와 언덕 집은 어림."""
    m = Mesh()
    ground(m, 60, -6, 0, 'stone', rim=.94)
    B, n, L = 8.8, 10, 44.0
    # 물결 무늬 바닥
    for r in range(5):
        for i in range(48):
            x0, x1 = -36 + 1.5 * i, -36 + 1.5 * (i + 1)
            y = lambda x, r=r: -15 - 5.2 * r + 1.3 * math.sin(x * .42)
            if math.hypot(max(abs(x0), abs(x1)), abs(y(x0)) + 2.6) < 54:
                m.quad('white', (x0, y(x0), .06), (x1, y(x1), .06), (x1, y(x1) + 1.5, .06), (x0, y(x0) + 1.5, .06))
    lower, upper, T0, T1 = 9.3, 7.0, 2.1, 1.65
    for s in (-1, 1):   # 앞 · 뒤 벽
        for i in range(n):
            u0 = -L + B * (i + .5)
            for z, h, T, ow, oh in ((0, lower, T0, 6.3, 8.4), (lower, upper, T1, 5.7, 6.0)):
                F = (lambda u, v, d, u0=u0, T=T: (u0 + u, -T - d, v)) if s < 0 else (lambda u, v, d, u0=u0, T=T: (u0 - u, T + d, v))
                m.arched('white', F, B + .002, h, ow, oh, T, 14, base=z)
                for j in range(14):   # 아치 테
                    q = lambda a, r, d: F(-r * math.cos(math.pi * a / 14), z + oh - ow / 2 + r * math.sin(math.pi * a / 14), d)
                    m.quad('cream', q(j, ow / 2, .1), q(j + 1, ow / 2, .1), q(j + 1, ow / 2 + .42, .1), q(j, ow / 2 + .42, .1))
        for z, T, g in ((lower - .3, T0, .35), (lower + upper - .4, T1, .4)):   # 돌림띠
            m.box('cream', -L - .3, L + .3, *sorted((s * (T - .5), s * (T + g))), z, z + .6)
        m.box('white', -L, L, *sorted((s * (T1 - .35), s * (T1 + .05))), lower + upper + .2, 17.6)
        m.box('cream', -L - .1, L + .1, *sorted((s * (T1 - .45), s * (T1 + .15))), 17.5, 17.75)
        for i in range(n + 1):   # 기둥 밑동 · 붙임기둥
            x = -L + B * i
            m.box('white', x - 1.55, x + 1.55, *sorted((s * T0, s * (T0 + .7))), 0, 1.5)
            m.box('white', x - .7, x + .7, *sorted((s * T0, s * (T0 + .32))), 1.5, lower - .3)
            m.box('white', x - .75, x + .75, *sorted((s * T1, s * (T1 + .28))), lower + .3, lower + upper - .4)
    m.box('white', -L, L, -T0, T0, lower - .02, lower + .02)
    m.box('stone', -L, L, -T1, T1, lower + upper - .02, lower + upper + .35)
    for x in (-L, L):   # 끝을 막는 벽
        m.box('white', x - .5, x + .5, -T0, T0, 0, lower)
        m.box('white', x - .5, x + .5, -T1, T1, lower, 17.6)
    Z = lower + upper + .35
    for y in (-.55, .55):
        m.beam('steel', (-L - 5, y, Z + .08), (L + 5, y, Z + .08), .12, .16)
    for i in range(6):   # 전깃줄 기둥
        x = -L + 4 + 16 * i
        m.beam('frame', (x, 1.35, Z), (x, 1.35, Z + 5), .16)
        m.beam('frame', (x, 1.35, Z + 4.8), (x, -.1, Z + 4.8), .12)
    m.beam('frame', (-L, 0, Z + 4.75), (L, 0, Z + 4.75), .06)
    # 노란 전차
    x0, x1 = 2, 11
    m.box('frame', x0 + .6, x1 - .6, -.8, .8, Z + .25, Z + .7)
    m.box('trim', x0, x1, -1.15, 1.15, Z + .7, Z + 1.7)
    m.box('sky', x0 - .02, x1 + .02, -1.18, 1.18, Z + .95, Z + 1.15)
    m.box('cream', x0 - .4, x1 + .4, -1.3, 1.3, Z + 3.1, Z + 3.4)
    for x in np.linspace(x0 + .15, x1 - .15, 8):
        for y in (-1.05, 1.05):
            m.beam('deck', (x, y, Z + 1.7), (x, y, Z + 3.1), .14)
        m.box('deck', x - .1, x + .1, -1, 1, Z + 1.7, Z + 2.2)
    m.beam('frame', (6.5, 0, Z + 3.4), (7.4, 0, Z + 4.75), .1)
    # 오른쪽 언덕과 집들
    ringx = lambda f: [(47 + (15 - 9 * f) * math.cos(t) * (.9 if math.cos(t) > 0 else 1), 6 + (26 - 13 * f) * math.sin(t), Z * f - .2) for t in (2 * math.pi * i / 40 for i in range(40))]
    clip = lambda ring: [(x, y, z) if math.hypot(x, y) < 55.6 else (x * 55.6 / math.hypot(x, y), y * 55.6 / math.hypot(x, y), z) for x, y, z in ring]
    m.loft(lambda *q: 'grass' if np.mean([p[1] for p in q]) > -6 else 'leaf', [clip(ringx(f)) for f in (0, .3, .6, .85, 1)], (False, True))
    def house(x, y, w, d, h, z, mat, roof='red'):
        m.box(mat, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z - 2, z + h)
        m.box('white', x - w / 2 - .15, x + w / 2 + .15, y - d / 2 - .15, y + d / 2 + .15, z + h - .3, z + h + .1)
        hipped(m, roof, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z + h + .4, 1.7, .4, 0, 'white')
        for k in range(4):
            F, half = face(k, w / 2, d / 2, x, y), d / 2 if k % 2 == 0 else w / 2
            c = max(1, int(half * 2 / 2.1))
            for i in range(c):
                u = -half + 2 * half * (i + .5) / c
                for f in range(int(h // 3)):
                    door = f == 0 and i == c // 2
                    m.pane('white', F, u, z + 3 * f + (0 if door else .75), 1.3, 2.4 if door else 1.75, .06, .3)
                    m.pane('deck' if door else 'glass', F, u, z + 3 * f + (0 if door else .9), .95, 2.15 if door else 1.4, .12, .3)
    for x, y, w, d, h, z, mat in ((44, -11, 6, 5, 6.2, 4.5, 'rose'), (50, 13, 5.5, 5, 6.2, 11, 'sky'), (45, 20, 6, 5, 6.2, 7, 'cream'), (39, 25, 6, 5, 6.2, 2.5, 'mint')):
        house(x, y, w, d, h, z, mat)
    for i, (x, mat) in enumerate(((-31, 'sky'), (-23.5, 'cream'), (-16, 'rose'), (-8.5, 'mint'), (-1, 'cream'), (6.5, 'sky'), (14, 'rose'), (21.5, 'mint'))):   # 뒤 거리의 두 · 세 층 집
        house(x, 25, 7.0, 8, 6.2 + 3 * (i % 3 == 1), 0, mat)
    def palm(x, y, h):
        m.tube('deck', [(x, y, 0), (x + .3, y, h * .5), (x, y, h)], [.36, .26, .2], 7)
        for i in range(10):
            t = 2 * math.pi * i / 10
            q = lambda r, z: (x + r * math.cos(t), y + r * math.sin(t), z)
            for (r0, z0, w), (r1, z1) in zip(((.1, h, .5), (1.3, h + .8, .75), (2.5, h + .3, .45)), ((1.3, h + .8), (2.5, h + .3), (3.1, h - .9))):
                m.beam('leaf', q(r0, z0), q(r1, z1), w, .1, side=(-math.sin(t), math.cos(t), 0))
    for x, y, h in ((-40, -12, 11), (-30, -36, 12), (30, -34, 12), (-38, 12, 11), (26, -13, 10)):
        palm(x, y, h)
    for x in (-24, -8, 8, 20):
        m.lathe('frame', [(.3, 0), (.12, .6), (.09, 4.6)], 7, at=(x, -10.5))
        m.blob('glass', (x, -10.5, 5.0), (.38, .38, .46), 8, 5)
    return m


def forbiddencity():
    """자금성 태화전 — 65 × 37 m, 앞 열한 칸 · 옆 다섯 칸, 세 층 흰 돌 월대 위에 마당에서 30 m(https://en.wikipedia.org/wiki/Hall_of_Supreme_Harmony).
    겹처마 우진각 금빛 지붕. 월대 크기 · 층 높이는 어림."""
    m = Mesh()
    ground(m, 68, -7, 0, 'stone', rim=.95)
    side = lambda k, u, d, z: [(u, -d, z), (d, u, z), (-u, d, z), (-d, -u, z)][k]
    tiers = ((45, 36, 25), (41.5, 32, 22.8), (38, 28, 20.6))
    ST = 2.6
    for i, (w, front, back) in enumerate(tiers):
        z0, z1 = ST * i, ST * (i + 1)
        m.box('white', -w, w, -front, back, z0, z1 - .4)
        m.box('cream', -w - .25, w + .25, -front - .25, back + .25, z0 + .5, z0 + .9)
        m.box('white', -w - .4, w + .4, -front - .4, back + .4, z1 - .4, z1)
        gaps = [(-9.6, -6.2), (-3.4, 3.4), (6.2, 9.6)]
        for k in range(4):
            lo, hi, d = ((-w, w, front) if k == 0 else (-front, back, w) if k == 1 else (-w, w, back) if k == 2 else (-back, front, w))
            Q = lambda u, v, e, k=k, d=d: side(k, u, d + e, v)
            cuts = gaps if k == 0 else [(-3.4, 3.4)] if k == 2 else []
            edges = [lo] + [q for g in cuts for q in g] + [hi]
            for a, b in zip(edges[::2], edges[1::2]):
                us = np.linspace(a, b, max(2, int(round((b - a) / 2.5))) + 1)
                for u in us:   # 난간 기둥
                    m.beam('white', Q(u, z1, -.1), Q(u, z1 + 1.25, -.1), .32, .32)
                    m.lathe('white', [(.2, z1 + 1.2), (.24, z1 + 1.5), (0, z1 + 1.85)], 4, at=Q(u, 0, -.1)[:2])
                m.beam('white', Q(a, z1 + .85, -.1), Q(b, z1 + .85, -.1), .2, .24)
                m.beam('white', Q(a, z1 + .3, -.1), Q(b, z1 + .3, -.1), .14, .6)
            for a, b in cuts:   # 계단
                for j in range(8):
                    d0, zt = .4 * (8 - j), z0 + ST * (j + 1) / 9
                    parts = ((a, -1.5), (1.5, b)) if a == -3.4 and k == 0 else ((a, b),)
                    for p, q in parts:
                        c = [Q(p, 0, 0), Q(q, 0, d0)]
                        X, Y = sorted((c[0][0], c[1][0])), sorted((c[0][1], c[1][1]))
                        m.box('white', *X, *Y, z0, zt)
                if a == -3.4 and k == 0:   # 용 새긴 답도
                    m.quad('cream', Q(-1.5, z0 + .1, 3.3), Q(1.5, z0 + .1, 3.3), Q(1.5, z1 + .02, .1), Q(-1.5, z1 + .02, .1))
                    for j in range(6):
                        t = (j + .5) / 6
                        m.beam('trim', Q(-.9 + .5 * (j % 2), z0 + .15 + ST * t * .95, 3.2 - 3.0 * t), Q(.4 + .5 * (j % 2), z0 + .2 + ST * t * .95, 3.2 - 3.0 * t), .22, .1)
                for u in (a, b):
                    m.beam('white', Q(u, z0 + .8, 3.4), Q(u, z1 + .8, .1), .24, .8)
    # 몸채 — 열한 칸 × 다섯 칸
    xs, ys = np.cumsum([0, 3.6] + [5.56] * 4 + [8.44] + [5.56] * 4 + [3.6]), np.cumsum([0, 3.6, 8.5, 8.8, 8.5, 3.6])
    xs, ys = xs - xs[-1] / 2, ys - ys[-1] / 2
    cy = 0.0
    HX, HY, F0 = xs[-1], ys[-1], 3 * ST + .5
    m.box('white', -HX - 1.6, HX + 1.6, -HY - 1.6, HY + 1.6, 3 * ST, F0)
    def storey(px, py, z0, z1, doors):
        hx, hy = px[-1], py[-1]
        m.box('red', -hx + .5, hx - .5, -hy + .5, hy - .5, z0, z1 + 1.3)
        for k in range(4):
            us, d = (px, hy) if k % 2 == 0 else (py, hx)
            for u in us:
                m.tube('red', [side(k, u, d, z0), side(k, u, d, z1)], [.44, .42], 10, False)
            m.beam('sky', side(k, us[0], d, z1 - .35), side(k, us[-1], d, z1 - .35), .5, .8)
            m.beam('trim', side(k, us[0], d + .1, z1 - .85), side(k, us[-1], d + .1, z1 - .85), .5, .16)
            G = lambda u, v, e: side(k, u, d - .3 + e, v)
            for a, b in zip(us, us[1:]):
                a, b = a + .42, b - .42
                if doors and k % 2:
                    m.plate('red', G, a, b, z0, z1 - .9, -.2, .1)
                    continue
                sill = z0 + (1.5 if doors else .2)
                m.plate('red', G, a, b, z0, sill, -.2, .08)
                m.quad('glass', G(a, sill, 0), G(b, sill, 0), G(b, z1 - .95, 0), G(a, z1 - .95, 0))
                c = 4 if b - a > 3 else 2
                for u in np.linspace(a, b, c + 1):
                    m.beam('red', G(u, z0, .05), G(u, z1 - .95, .05), .26)
                for u in np.linspace(a, b, c * 3 + 1):
                    m.beam('trim', G(u, sill, .03), G(u, z1 - .95, .03), .07)
                for v in np.linspace(sill + .4, z1 - 1.3, 5 if doors else 2):
                    m.beam('trim', G(a, v, .03), G(b, v, .03), .08)
                if doors:
                    for i in range(c):
                        u = a + (b - a) * (i + .5) / c
                        m.plate('trim', G, u - .36, u + .36, z0 + .4, z0 + 1.1, 0, .14)
            cnt = int(round((us[-1] - us[0]) / 1.85))   # 공포
            for u in np.linspace(us[0], us[-1], cnt + 1):
                for j in range(2):
                    m.beam(('sky', 'mint')[j], side(k, u, d - .3, z1 + .35 + .55 * j), side(k, u, d + .5 + .6 * j, z1 + .35 + .55 * j), .55 + .35 * j, .42, caps=True)
            m.beam('trim', side(k, us[0] - .4, d + .1, z1 + 1.4), side(k, us[-1] + .4, d + .1, z1 + 1.4), .4, .26)
    top = F0 + 5.9
    storey(xs, ys, F0, top, True)
    ux, uy = HX - 3.6, HY - 3.6
    look = dict(step=2.0, tile='trim', ridge='cream', under='mint', rafter=3.0)
    tiled_roof(m, side, HX + 3.3, HY + 3.3, ux + .1, uy + .1, top + 1.2, top + 4.0, 1.3, (HX + .9, HY + .9), **look)
    up = top + 3.7
    storey(xs[1:-1], ys[1:-1], up, up + 2.4, False)
    ze, zt = up + 3.6, 30.2
    tiled_roof(m, side, ux + 3.5, uy + 3.5, ux - 9.5, .02, ze, zt, 1.6, (ux + .9, uy + .9), **look)
    rx = ux - 9.5
    m.box('cream', -rx - .3, rx + .3, -.45, .45, zt - .3, zt + 1.1)   # 용마루 · 취두
    m.box('trim', -rx - .3, rx + .3, -.6, .6, zt + 1.0, zt + 1.3)
    for s in (-1, 1):
        m.tube('trim', [(s * (rx + .2), 0, zt - .2), (s * (rx + .7), 0, zt + 1.6), (s * (rx + .1), 0, zt + 3.0), (s * (rx - .9), 0, zt + 3.0)], [.85, .8, .6, .25], 9)
    Fh = lambda u, v, e: (u, -uy - 2.2 - e, v)   # 현판
    m.plate('trim', Fh, -1.5, 1.5, up + 1.2, up + 3.4, -.3, .1)
    m.plate('sky', Fh, -1.15, 1.15, up + 1.45, up + 3.15, 0, .2)
    # 세발 향로 · 학과 거북 자리
    for s in (-1, 1):
        for x, y, z in ((13, -30, 2 * ST), (22, -30, 2 * ST), (13, -34, ST), (24, -34, ST), (30, -25, 3 * ST), (17, -24.5, 3 * ST)):
            at = (s * x, y)
            m.lathe('white', [(.8, z), (.8, z + .5), (.6, z + .6)], 8, at=at)
            for i in range(3):
                t = 2 * math.pi * i / 3
                m.beam('patina', (at[0] + .5 * math.cos(t), y + .5 * math.sin(t), z + .5), (at[0] + .4 * math.cos(t), y + .4 * math.sin(t), z + 1.2), .16)
            m.lathe('patina', [(.3, z + 1.05), (.62, z + 1.3), (.66, z + 1.8), (.5, z + 1.95), (.55, z + 2.1), (.3, z + 2.5), (.12, z + 2.7), (0, z + 2.95)], 10, at=at)
    m.box('white', -3, 3, -62, -40, 0, .14)   # 어도
    for s in (-1, 1):
        m.box('cream', *sorted((s * 3, s * 5.5)), -61, -40, 0, .08)
        for i in range(7):
            m.box('white', s * 9 - .25, s * 9 + .25, -58 + 2.6 * i, -57.5 + 2.6 * i, 0, .7)
        m.box('red', *sorted((s * 48, s * 58)), 4, 5.4, 0, 6)   # 옆으로 뻗은 붉은 담
        m.box('trim', *sorted((s * 47.8, s * 58.2)), 3.4, 6.0, 6, 6.5)
        m.frustum('trim', [(min(s * 47.8, s * 58.2), 3.4), (max(s * 47.8, s * 58.2), 3.4), (max(s * 47.8, s * 58.2), 6.0), (min(s * 47.8, s * 58.2), 6.0)], [(min(s * 47.8, s * 58.2), 4.5), (max(s * 47.8, s * 58.2), 4.5), (max(s * 47.8, s * 58.2), 4.9), (min(s * 47.8, s * 58.2), 4.9)], 6.5, 7.6)
    return m


def spanishsteps():
    """스페인 계단 — 계단 135단(1725년), 아래는 바르카차 분수 · 위는 오벨리스크와 트리니타 데이 몬티 성당(https://en.wikipedia.org/wiki/Spanish_Steps).
    단수는 그대로, 한 단 0.17 m · 층계참 자리 · 양옆 집은 어림."""
    m = Mesh()
    R = 66.0
    ground(m, 70, -8, 0, 'stone', rim=R / 70)
    RISE, RUN = .17, .32
    rows, y = [], -41.0   # (가운데 y, 휜 정도, 안쪽, 바깥쪽)
    for k in range(136):
        if k < 36:
            f = k / 35
            rows.append((y, 2.6, 0, 18.5 - 3.5 * f))
        elif k < 68:
            f = (k - 36) / 31
            rows.append((y, .9, 0, 14.0 - .8 * math.sin(math.pi * f)))
        elif k < 102:
            f = (k - 68) / 33
            rows.append((y, 0, 4.6 + 2.6 * math.sin(math.pi * f / 2), 13.2 + 1.8 * math.sin(math.pi * f / 2)))
        else:
            f = min(1, (k - 102) / 32)
            rows.append((y, 0, 7.4 - 2.4 * f, 15.0 - 1.6 * f))
        y += RUN + {35: 3.2, 67: 6.4, 101: 3.4}.get(k, 0)
    TOP, YT = 135 * RISE, rows[135][0]
    front = lambda q, x: q[0] + q[1] * (x / q[3]) ** 2
    G = 14
    for k in range(135):
        a, b, z0, z1 = rows[k], rows[k + 1], RISE * k, RISE * (k + 1)
        one = a[2] == 0
        for s in ((1,) if one else (-1, 1)):
            us = np.linspace(-1, 1, G + 1) if one else np.linspace(0, 1, 5)
            X = (lambda q, u: q[3] * u) if one else (lambda q, u, s=s: s * (q[2] + (q[3] - q[2]) * u))
            split = one and b[2] > 0
            for u0, u1 in zip(us, us[1:]):
                if s < 0:
                    u0, u1 = u1, u0
                p, q = X(a, u0), X(a, u1)
                m.quad('cream', (p, front(a, p), z0), (q, front(a, q), z0), (q, front(a, q), z1), (p, front(a, p), z1))
                P, Q = (b[3] * u0, b[3] * u1) if split else (X(b, u0), X(b, u1))
                m.quad('white', (p, front(a, p), z1), (q, front(a, q), z1), (Q, front(b, Q), z1), (P, front(b, P), z1))
        for s in (-1, 1):   # 바깥 난간벽
            x0, x1 = s * a[3], s * b[3]
            y0, y1 = a[0] + a[1], b[0] + b[1]
            h, w = z1 + 1.0, s * .8
            o = [(x0 + w, y0), (x1 + w, y1)]
            i = [(x0, y0), (x1, y1)]
            if s < 0:
                o, i = o[::-1], i[::-1]
            m.quad('cream', (*o[0], 0), (*o[1], 0), (*o[1], h), (*o[0], h))
            m.quad('cream', (*i[1], z0), (*i[0], z0), (*i[0], h), (*i[1], h))
            m.quad('white', (*i[0], h), (*o[0], h), (*o[1], h), (*i[1], h))
            A = [(min(x0, x0 + w), y0), (max(x0, x0 + w), y0)]
            m.quad('cream', (*A[0], 0), (*A[1], 0), (*A[1], h), (*A[0], h))
            if a[2]:   # 갈라진 층계의 안쪽 — 가운데 축대
                zt = RISE * 102 if k < 102 else TOP
                p, q = (s * a[2], a[0]), (s * b[2], b[0])
                if k == 67 or (k == 101):
                    q = (s * a[2], b[0])
                if s > 0:
                    m.quad('cream', (*p, z0), (*q, z0), (*q, zt + .9), (*p, zt + .9))
                else:
                    m.quad('cream', (*q, z0), (*p, z0), (*p, zt + .9), (*q, zt + .9))
        if a[2]:
            zt = RISE * 102 if k < 102 else TOP
            m.quad('white', (-a[2], a[0], zt), (a[2], a[0], zt), (b[2] if k != 101 else a[2], b[0], zt), (-(b[2] if k != 101 else a[2]), b[0], zt))
            if k in (68, 102):   # 축대 앞벽 — 난간 · 벽감
                w, yy, zb = a[2], a[0], RISE * k
                F = lambda u, v, d, yy=yy: (u, yy - d, v)
                m.quad('cream', F(-w, zb, 0), F(w, zb, 0), F(w, zt + .3, 0), F(-w, zt + .3, 0))
                m.plate('white', F, -w, w, zt - .1, zt + .3, -.6, .3)
                m.plate('white', F, -w, w, zt + 1.0, zt + 1.25, -.4, .2)
                for u in np.arange(-w + .3, w, .62):
                    m.beam('white', F(u, zt + .3, -.1), F(u, zt + 1.0, -.1), .24)
                for u in (-w * .6, 0, w * .6):
                    m.pane('white', F, u, zb + .8, 2.0, zt - zb - 1.4, .08, .5)
                    m.pane('wall', F, u, zb + 1.0, 1.5, zt - zb - 1.9, .14, .5)
    for s in (-1, 1):   # 아래 층계를 셋으로 나누는 낮은 벽
        for k in range(0, 35):
            a, b = rows[k], rows[k + 1]
            xa, xb = s * a[3] * .4, s * b[3] * .4
            m.beam('white', (xa, front(a, xa), RISE * k + .55), (xb, front(b, xb), RISE * k + .72), .7, 1.0, caps=k in (0, 34), side=(1, 0, 0))
        for k in (0, 34):
            x = s * rows[k][3] * .4
            m.box('white', x - .55, x + .55, front(rows[k], x) - .5, front(rows[k], x) + .6, RISE * k, RISE * k + 1.9)
            m.blob('white', (x, front(rows[k], x), RISE * k + 2.3), (.45, .45, .45), 9, 6)
        # 옆 뜰 — 계단 따라 오르는 단
        for k in range(0, 135, 15):
            x = max(q[3] for q in rows[k:]) + .7
            m.box('grass', *sorted((s * x, s * 21.5)), rows[k][0] + 3, YT, 0, RISE * k + .4)
            m.box('wall', *sorted((s * x, s * 21.5)), rows[k][0] + 2.7, rows[k][0] + 3.1, 0, RISE * k + .7)
            for i in range(3):
                h = 1.0 + .3 * i
                m.blob(('rose', 'leaf', 'rose')[i], (s * (x + 1 + 1.5 * i), rows[k][0] + 4.4 + .5 * i, RISE * k + 1.0), (1.0, 1.0, h), 8, 5)
    for k in (36, 68, 102):   # 층계참의 아잘레아 화분
        a = rows[k]
        for s in (-1, 1):
            for i in range(5):
                x = s * (a[3] - .9)
                m.lathe('red', [(.42, RISE * k), (.55, RISE * k + .6), (0, RISE * k + .6)], 8, at=(x, a[0] + a[1] - .5 - .0 * i - (.95 * i if k == 68 else .5 * i)))
                m.blob('rose', (x, a[0] + a[1] - .5 - (.95 * i if k == 68 else .5 * i), RISE * k + 1.0), (.62, .62, .55), 8, 5)
    # 언덕 위 땅
    a0 = math.asin(YT / R)
    arc = [(R * math.cos(t), R * math.sin(t)) for t in np.linspace(a0, math.pi - a0, 49)]
    for p, q in zip(arc, arc[1:]):
        m.quad('wall', (*p, 0), (*q, 0), (*q, TOP), (*p, TOP))
        m.quad('stone', (0, YT, TOP), (*p, TOP), (*q, TOP), ((q[0]) / 2, (q[1] + YT) / 2, TOP))
    for s in (-1, 1):
        x0, x1 = 13.4, arc[0][0]
        F = lambda u, v, d: (u, YT - d, v)
        a, b = sorted((s * x0, s * x1))
        m.quad('wall', F(a, 0, 0), F(b, 0, 0), F(b, TOP, 0), F(a, TOP, 0))
        m.plate('white', F, a, b, TOP - .4, TOP + .9, -.7, .2)
        for u in np.arange(a + 3, b - 2, 5.2):
            m.pane('stone', F, u, 2, 3.0, 17, .12, .5)
    m.plate('white', lambda u, v, d: (u, YT - d, v), -5, 5, TOP - .2, TOP + .9, -.6, .1)
    # 양옆 집
    def house(x0, x1, y0, y1, h, mat, z=0.0):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        m.box(mat, x0, x1, y0, y1, z, z + h)
        m.box('white', x0 - .5, x1 + .5, y0 - .5, y1 + .5, z + h - .7, z + h)
        hipped(m, 'red', x0, x1, y0, y1, z + h + .3, 2.4, .8, 3, 'white')
        fl = int(h // 4)
        for k in range(4):
            F, w = face(k, hx, hy, cx, cy), hy if k % 2 == 0 else hx
            n = max(1, int(2 * w / 3.4))
            m.plate('white', F, -w, w, z + 4.0, z + 4.35, 0, .2)
            for f in range(fl):
                for i in range(n):
                    u = -w + 2 * w * (i + .5) / n
                    if f == 0:
                        m.pane('white', F, u, z, 2.2, 3.5, .06, .5)
                        m.pane('deck', F, u, z, 1.7, 3.1, .12, .5)
                    else:
                        m.plate('white', F, u - .85, u + .85, z + 4 * f + .9, z + 4 * f + 3.3, 0, .1)
                        m.pane('glass', F, u, z + 4 * f + 1.1, 1.15, 1.9, .16, 0)
                        for e in (-1, 1):
                            m.plate('patina', F, u + e * 1.0 - .22, u + e * 1.0 + .22, z + 4 * f + 1.0, z + 4 * f + 3.1, 0, .14)
    for s in (-1, 1):
        house(*sorted((s * 22, s * 36)), -38, -18, 20.6, ('rose', 'cream')[s > 0])
        house(*sorted((s * 22, s * 40)), -17, 6, 24.6, ('cream', 'rose')[s > 0])
        house(*sorted((s * 41, s * 53)), -20, 2, 16.6, ('trim', 'wall')[s > 0])
    # 오벨리스크
    oy = YT + 7.5
    m.box('white', -2.6, 2.6, oy - 2.6, oy + 2.6, TOP, TOP + .7)
    m.box('white', -1.7, 1.7, oy - 1.7, oy + 1.7, TOP + .7, TOP + 4.2)
    m.box('cream', -2.0, 2.0, oy - 2.0, oy + 2.0, TOP + 4.2, TOP + 4.8)
    sq = lambda r: [(-r, oy - r), (r, oy - r), (r, oy + r), (-r, oy + r)]
    m.frustum('rose', sq(.98), sq(.66), TOP + 4.8, TOP + 17.6)
    m.frustum('rose', sq(.66), sq(.02), TOP + 17.6, TOP + 18.8)
    for i in range(9):   # 새김
        z = TOP + 5.8 + 1.25 * i
        for k in range(4):
            F = face(k, 1, 1, 0, oy)
            d = np.interp(z, [TOP + 4.8, TOP + 17.6], [-.02, -.34])
            m.plate('stone', F, -.3, .3 - .2 * (i % 2), z, z + .5, d - .1, d + .05)
    m.beam('trim', (0, oy, TOP + 18.6), (0, oy, TOP + 20.6), .16)
    m.beam('trim', (-.55, oy, TOP + 19.9), (.55, oy, TOP + 19.9), .16, caps=True)
    # 성당
    y0, y1, w, Z = YT + 19, min(YT + 40, 57), 10.5, TOP + 3.0
    F = lambda u, v, d: (u, y0 - d, v)
    m.box('cream', -w, w, y0, y1, TOP, Z + 16)
    m.box('stone', -w - 1, w + 1, y0 - 4, y0, TOP, Z)
    for s in (-1, 1):   # 문 앞 두 갈래 계단
        for i in range(10):
            m.box('white', *sorted((s * (4.4 + .55 * i), s * 10.4)), y0 - 6.4, y0 - 4, TOP + .3 * (9 - i), TOP + .3 * (10 - i)) if i < 10 else None
        m.beam('white', (s * 4.4, y0 - 6.5, Z + .8), (s * 10.4, y0 - 6.5, TOP + .9), .3, .8)
    m.box('stone', -4.4, 4.4, y0 - 6.4, y0 - 4, TOP, Z)
    m.plate('white', lambda u, v, d: (u, y0 - 6.4 - d, v), -4.4, 4.4, Z, Z + .9, -.3, .1)
    for z, g in ((Z + 9.6, .5), (Z + 15.2, .8)):
        m.plate('white', F, -w - .2, w + .2, z, z + .8, -.4, g)
    for u in (-9.6, -5.4, -2.8, 2.8, 5.4, 9.6):
        for a, b in ((Z, Z + 9.6), (Z + 10.4, Z + 15.2)):
            m.plate('white', F, u - .45, u + .45, a, b, 0, .4)
    m.pane('white', F, 0, Z, 4.0, 7.2, .2, .4)
    m.pane('deck', F, 0, Z, 2.7, 5.6, .3, .4)
    m.pane('white', F, 0, Z + 10.6, 4.0, 4.4, .12, .5)
    m.pane('glass', F, 0, Z + 10.9, 3.1, 3.7, .2, .5)
    for s in (-1, 1):
        m.pane('glass', F, s * 7.5, Z + 2.2, 1.6, 4.4, .14, .5)
        m.pane('glass', F, s * 7.5, Z + 11.2, 1.6, 2.8, .14, 0)
        c = (s * 7.4, y0 + 3.1)   # 쌍둥이 종탑
        z = Z + 16
        for k in range(4):
            G_ = face(k, 2.9, 2.9, *c)
            m.arched('cream', G_, 5.8, 6.6, 2.4, 5.2, 1.2, 10, 'deck', z)
            for u in (-2.4, 2.4):
                m.plate('white', G_, u - .4, u + .4, z, z + 6.6, 0, .3)
            m.plate('white', G_, -2.9, 2.9, z + 6.4, z + 7.2, -.5, .55)
        disc = lambda r, d: [F(s * 7.4 + r * math.cos(t), Z + 15.0 + 2.2 + r * math.sin(t), d) for t in (2 * math.pi * i / 16 for i in range(16))]
        m.box('cream', c[0] - 2.7, c[0] + 2.7, c[1] - 2.7, c[1] + 2.7, z + 6.6, z + 7.3)
        m.lathe('cream', [(2.5, z + 7.2), (2.5, z + 9.4)], 8, at=c, phase=math.pi / 8)
        m.lathe('white', [(2.5, z + 9.2), (2.9, z + 9.4), (2.9, z + 9.8), (2.5, z + 9.9)], 8, at=c, phase=math.pi / 8)
        m.lathe('roof', [(2.6, z + 9.8), (2.4, z + 11.2), (1.7, z + 12.5), (.6, z + 13.2)], 16, at=c)
        m.lathe('white', [(.6, z + 13.0), (.6, z + 14.2), (.8, z + 14.3), (0, z + 15.4)], 8, at=c)
        m.beam('trim', (*c, z + 15.2), (*c, z + 17.2), .14)
        m.beam('trim', (c[0] - .5, c[1], z + 16.5), (c[0] + .5, c[1], z + 16.5), .14)
        house(*sorted((s * 14, s * 28)), YT + 21, YT + 34, 12.6, ('wall', 'cream')[s > 0], TOP)
        for x, yy in ((19, YT + 12), (27, YT + 14), (36, YT + 12), (36, YT + 22)):
            m.lathe('deck', [(.4, TOP), (.28, TOP + 3.2)], 6, at=(s * x, yy))
            m.lathe('leaf', [(1.2, TOP + 2.6), (2.8, TOP + 4.6), (2.4, TOP + 7.2), (0, TOP + 9.2)], 8, at=(s * x, yy))
    m.frustum('red', [(-w - .4, y0 + 6), (w + .4, y0 + 6), (w + .4, y1), (-w - .4, y1)], [(-.2, y0 + 6), (.2, y0 + 6), (.2, y1), (-.2, y1)], Z + 16, Z + 20)
    # 바르카차 — 반쯤 잠긴 배 모양 분수
    by = -53.5
    hull = lambda g, z, e=1.0: [((6.2 + g) * math.cos(t), by + (3.0 + g) * e * math.sin(t) * (1 - .25 * math.cos(t) ** 4), z + 1.1 * abs(math.cos(t)) ** 3 * (z > .5)) for t in (2 * math.pi * i / 36 for i in range(36))]
    m.lathe('stone', [(9, 0), (9, .3), (8.4, .3), (8.4, .12)], 40, at=(0, by))
    m.lathe('water', [(8.4, .15), (0, .15)], 40, at=(0, by))
    m.loft('white', [hull(-1.2, .1), hull(0, 1.3), hull(-.5, 1.32), hull(-.7, .8)])
    m.loft('water', [hull(-.7, .4), hull(-.8, .42)], (False, True))
    m.lathe('white', [(.7, .3), (.45, 1.2), (.4, 2.0), (1.1, 2.4), (1.1, 2.6), (0, 2.5)], 14, at=(0, by))
    m.lathe('glass', [(.16, 2.5), (.1, 3.6), (0, 3.9)], 7, at=(0, by))
    for s in (-1, 1):
        for x, yy in ((16, -53), (30, -47)):
            m.lathe('frame', [(.4, 0), (.16, .8), (.12, 4.8)], 8, at=(s * x, yy))
            m.blob('glass', (s * x, yy, 5.3), (.45, .45, .55), 8, 5)
    return m


def rainbowbridge():
    """레인보우 브리지 — 탑 126 m · 찻길 52 m · 두 층 다리(https://en.wikipedia.org/wiki/Rainbow_Bridge_(Tokyo)).
    전체 798 m · 가운데 570 m 는 실처럼 가늘어 보여 가운데를 340 m 로 줄였다. 앵커 · 탑의 굽은 살은 어림."""
    m = Mesh()
    ground(m, 300, -26, 0, 'water', rim=.96)
    R, TX, AX, W, D0, D1 = 287.0, 170.0, 262.0, 13.0, 52.0, 60.0
    # 두 물가
    for s in (-1, 1):
        a = math.acos(226 / R)
        arc = [(s * R * math.cos(t), s * R * math.sin(t)) for t in np.linspace(-a, a, 21)]
        mat = 'stone' if s < 0 else 'grass'
        for p, q in zip(arc, arc[1:]):
            m.quad(mat, (s * 226, 0, 5), (*p, 5), (*q, 5), ((s * 226 + q[0]) / 2, q[1] / 2, 5))
            m.quad('stone', (*p, 0), (*q, 0), (*q, 5), (*p, 5))
        p, q = arc[-1], arc[0]
        m.quad('stone', (*p, 0), (*q, 0), (*q, 5), (*p, 5))
    # 주탑 — 살짝 모이는 두 기둥, 굽은 가로보
    LEG = lambda z: np.interp(z, [8, 52, 126], [22.5, 19.5, 15.6])
    def leg(cx, s):
        def ring(z):
            c, a, b = s * LEG(z), np.interp(z, [8, 60, 126], [5.6, 4.6, 3.7]), np.interp(z, [8, 60, 126], [4.4, 3.4, 2.7])
            t = .9
            return [(cx + x, c + y, z) for x, y in ((-a + t, -b), (a - t, -b), (a, -b + t), (a, b - t), (a - t, b), (-a + t, b), (-a, b - t), (-a, -b + t))]
        m.loft('white', [ring(z) for z in np.linspace(8, 124, 14)], (False, True))
        c = s * LEG(125)
        m.loft('white', [[(cx + x * f, c + y * f, z) for x, y in ((-4.4, -3.3), (4.4, -3.3), (4.4, 3.3), (-4.4, 3.3))] for f, z in ((.8, 122.6), (1, 123.6), (1, 125), (.55, 126))], (False, True))
        for z in np.arange(16, 120, 12):   # 이음 줄
            r = [np.array(p) for p in ring(z)]
            mid = np.mean(r, axis=0)
            g = [tuple(mid + (p - mid) * 1.012) for p in r]
            m.loft('steel', [g, [(x, y, zz + .5) for x, y, zz in g]])
        m.blob('red', (cx, c, 127), (.9, .9, 1.1), 8, 5)
    def cross(cx, z, h, sag, d):
        """기둥 사이 가로보 — 아랫면이 아치로 굽는다"""
        ys = np.linspace(-1, 1, 15)
        y = lambda u, zz: u * (LEG(zz) - 1.5)
        lo = lambda u: z - h / 2 - sag * abs(u) ** 2.6
        hi = lambda u: z + h / 2 + sag * .35 * abs(u) ** 2.6
        sec = lambda u: [(cx + d, y(u, z), lo(u)), (cx + d, y(u, z), hi(u)), (cx - d, y(u, z), hi(u)), (cx - d, y(u, z), lo(u))]
        m.loft('white', [sec(u)[::-1] for u in ys])
    for s in (-1, 1):
        cx = s * TX
        hexa = lambda g: [(cx - 13 - g, -34 - g), (cx + 13 + g, -34 - g), (cx + 17 + g, -26), (cx + 17 + g, 26), (cx + 13 + g, 34 + g), (cx - 13 - g, 34 + g), (cx - 17 - g, 26), (cx - 17 - g, -26)]
        m.frustum('stone', hexa(3), hexa(0), -1, 6)
        m.frustum('cream', hexa(-3), hexa(-4), 6, 9)
        for e in (-1, 1):
            leg(cx, e)
        cross(cx, 46, 6, 6, 3.6)
        cross(cx, 96, 5, 7, 3.0)
        cross(cx, 119, 4.4, 5, 2.8)
        # 앵커 — 계단 진 큰 돌덩이
        ax = s * AX
        lo, hi = sorted((ax - s * 26, ax + s * 13))
        cut = lambda x0, x1, z0, z1, y: m.box('cream', *sorted((ax + s * x0, ax + s * x1)), -y, y, z0, z1)
        cut(-24, 12, 0, 22, 24)
        cut(-18, 12, 22, 40, 22)
        cut(-10, 12, 40, 50, 19)
        for z, x0, y in ((21, -24.6, 24.6), (39, -18.6, 22.6), (49, -10.6, 19.6)):
            m.box('white', *sorted((ax + s * x0, ax + s * 12.6)), -y, y, z, z + 1.6)
        for e in (-1, 1):
            for x in (-16, -8, 0, 8):
                m.box('stone', *sorted((ax + s * x, ax + s * (x + 2.4))), *sorted((e * 23.5, e * 24.6)), 2, 20)
    # 두 층 다리 — 사이는 트러스
    E = 284
    span = lambda y: math.sqrt(R * R - y * y) - 1
    for z, w, h in ((D0, W, 1.4), (D1, W + 1.2, 1.6)):
        x = min(E, span(w))
        m.box('white', -x, x, -w, w, z - h, z)
        m.box('frame', -x, x, -w + 1.0, w - 1.0, z, z + .25)
    n = 72
    xs = np.linspace(-280, 280, n + 1)
    for e in (-1, 1):
        y = e * (W - .4)
        m.beam('white', (-280, y, D0 + .3), (280, y, D0 + .3), 1.0, 1.2)
        for i in range(n):
            a, b = (D0, D1 - 1.4) if i % 2 else (D1 - 1.4, D0)
            m.beam('white', (xs[i], y, a), (xs[i + 1], y, b), .7, .8)
            if i % 2 == 0:
                m.beam('white', (xs[i], y, D0), (xs[i], y, D1 - 1.4), .5)
        m.box('white', -280, 280, *sorted((e * (W + .9), e * (W + 1.2))), D1, D1 + 1.6)
        for i in range(29):   # 가로등
            x = -270 + 540 * i / 28
            m.beam('steel', (x, e * (W + .4), D1), (x, e * (W + .4), D1 + 6.5), .3)
            m.beam('glass', (x, e * (W + .4), D1 + 6.4), (x, e * (W - 2.2), D1 + 6.6), .5, .4, caps=True)
        for i in range(8):   # 찻길 줄
            m.box('cream', -278 + 70 * i, -240 + 70 * i, e * 6 - .15, e * 6 + .15, D1 + .24, D1 + .3)
    m.box('white', -280, 280, -.4, .4, D1, D1 + 1.0)
    # 케이블 · 매단 줄 · 색등
    mid = lambda x: D1 + 5 + (123.4 - D1 - 5) * (x / TX) ** 2
    for e in (-1, 1):
        yy = lambda z: e * np.interp(z, [D1, 123.4], [W + 1.6, LEG(123)])
        P = [(x, yy(mid(x)), mid(x)) for x in np.linspace(-TX, TX, 41)]
        for a, b in zip(P, P[1:]):
            m.beam('white', a, b, 1.5)
        for i, p in enumerate(P):
            if 0 < i < 40:
                m.beam('steel', (p[0], e * (W + .6), D1), p, .34)
                m.blob(('red', 'glass', 'mint')[i % 3], (p[0], p[1], p[2] + 1.3), (1.15, 1.15, 1.15), 7, 5)
        for s in (-1, 1):
            f = lambda t: (s * (TX + (AX - 6 - TX) * t), e * (LEG(123) + (W + 1.6 - LEG(123)) * t), 123.4 + (50 - 123.4) * t - 9 * t * (1 - t) * 4 * .5)
            Q = [f(t) for t in np.linspace(0, 1, 13)]
            for a, b in zip(Q, Q[1:]):
                m.beam('white', a, b, 1.5)
            for i, q in enumerate(Q[1:-1]):
                if q[2] > D1 + 3:
                    m.beam('steel', (q[0], e * (W + .6), D1), q, .34)
                    m.blob(('red', 'glass', 'mint')[i % 3], (q[0], q[1], q[2] + 1.3), (1.15, 1.15, 1.15), 7, 5)
    # 아래층 무인 전철 · 위층 차
    for i in range(5):
        x = -60 + 17 * i
        m.box('steel', x, x + 16, -3, 3, D0 + .5, D0 + 4.6)
        m.box('sky', x + .2, x + 15.8, -3.1, 3.1, D0 + 2.2, D0 + 3.6)
    rng = np.random.default_rng(9)
    for i in range(22):
        x, y = -260 + 24 * i + 8 * rng.random(), (-9, -4, 4, 9)[int(rng.integers(0, 4))]
        c = ('red', 'sky', 'cream', 'steel')[int(rng.integers(0, 4))]
        m.box(c, x, x + 5, y - 1.1, y + 1.1, D1 + .4, D1 + 1.6)
        m.box('glass', x + 1, x + 3.8, y - .95, y + .95, D1 + 1.6, D1 + 2.5)
    # 물가의 도시 · 나무
    for i in range(26):
        s = -1 if i < 18 else 1
        x, y = s * (232 + 38 * rng.random()), (30 + 130 * rng.random()) * (1 if rng.random() < .5 else -1)
        w, d, h = 7 + 5 * rng.random(), 7 + 6 * rng.random(), (24 + 46 * rng.random()) if s < 0 else 12 + 16 * rng.random()
        if math.hypot(abs(x) + w, abs(y) + d) > R - 3:
            continue
        mat = ('wall', 'sky', 'white', 'stone')[i % 4]
        m.box(mat, x - w, x + w, y - d, y + d, 5, 5 + h)
        m.box('steel', x - w * .5, x + w * .5, y - d * .5, y + d * .5, 5 + h, 8 + h)
        for k in range(4):
            F, half = face(k, w, d, x, y), d if k % 2 == 0 else w
            for v in np.arange(9, 3 + h, 5.5):
                m.plate('glass', F, -half * .8, half * .8, v, v + 2.2, 0, .2)
    for i in range(60):
        y = -165 + 330 * rng.random()
        x = 230 + 34 * rng.random()
        if math.hypot(x, y) > R - 6 or abs(y) < 28:
            continue
        m.lathe('leaf', [(1.6, 5), (4, 8), (3, 13), (0, 16)], 7, at=(x, y))
    # 지붕 배 둘
    for x, y, k in ((-40, -110, 1), (70, -70, 1), (10, 120, 1)):
        hull = lambda g, z: [(x + px * (1 + g), y + py * (1 + g), z) for px, py in ((-20, -5), (12, -5), (22, 0), (12, 5), (-20, 5))]
        m.loft('deck', [hull(-.12, -.2), hull(0, 4)], (False, True))
        m.box('cream', x - 16, x + 9, y - 3.8, y + 3.8, 4, 8)
        m.box('glass', x - 15.8, x + 8.8, y - 3.95, y + 3.95, 5.2, 7.0)
        m.box('red', x - 17.5, x + 10.5, y - 4.8, y + 4.8, 8, 9)
        for i in range(6):
            m.blob('glass', (x - 15 + 4.6 * i, y - 4.9, 7.4), (.7, .7, .8), 7, 5)
    return m


# ── 돌집에 같이 쓰는 것 — 층층 창 · 난간 · 기둥 · 석상 ──
def wall(p, q):
    """p 에서 q 로 가는 벽(위에서 볼 때 집을 왼쪽에 두고) — 벽면 자리 F 와 반너비"""
    p, q = np.array(p, float), np.array(q, float)
    L = np.linalg.norm(q - p)
    d, mid = (q - p) / L, (p + q) / 2
    return (lambda u, v, e: (mid[0] + d[0] * u + d[1] * e, mid[1] + d[1] * u - d[0] * e, v)), L / 2


def ccw(r):
    """위에서 볼 때 반시계로 도는 고리"""
    (ax, ay), (bx, by) = np.subtract(r[1], r[0]), np.subtract(r[2], r[1])
    return r if ax * by - ay * bx > 0 else r[::-1]


def rounded(m, mat, F, u, v, w, h, d, seg=6):
    """둥근 머리 창"""
    r = w / 2
    z = v + h - r
    m.quad(mat, F(u - r, v, d), F(u + r, v, d), F(u + r, z, d), F(u - r, z, d))
    a = [F(u + r * math.cos(math.pi * i / seg), z + r * math.sin(math.pi * i / seg), d) for i in range(seg + 1)]
    for i in range(0, seg, 2):
        m.quad(mat, F(u, z, d), a[i], a[i + 1], a[i + 2])


def bays(m, F, w, z, floors, n, trim='white', pil=.3, sash='glass', cornice=.5, u0=0.0):
    """벽 한 면 — floors = (높이, 창 꼴) 아래부터. 꼴: arch 둥근 창 · door 둥근 문 · sq 네모 · pedi 박공 얹은 네모 · small 낮은 창 · None"""
    b = 2 * w / n
    for h, kind in floors:
        m.plate(trim, F, u0 - w, u0 + w, z + h - cornice, z + h, 0, cornice)
        for i in range(n):
            u = u0 - w + b * (i + .5)
            if kind in ('arch', 'door'):
                rounded(m, trim, F, u, z + (0 if kind == 'door' else h * .1), b * .66, h * (.86 if kind == 'door' else .78), .12)
                rounded(m, 'deck' if kind == 'door' else sash, F, u, z + (0 if kind == 'door' else h * .15), b * .48, h * (.76 if kind == 'door' else .67), .2)
                if kind == 'door':
                    rounded(m, sash, F, u, z + h * .16, b * .34, h * .54, .27)
            elif kind:
                lo, hi = (.24, .74) if kind == 'small' else (.14, .76)
                m.plate(trim, F, u - b * .3, u + b * .3, z + h * lo - .15, z + h * hi + .2, 0, .14)
                m.pane(sash, F, u, z + h * lo, b * .4, h * (hi - lo), .22, 0)
                if kind == 'pedi':
                    t = z + h * hi + .2
                    m.quad(trim, F(u - b * .36, t, .35), F(u + b * .36, t, .35), F(u, t + h * .1, .35), F(u - b * .18, t + h * .05, .35))
        if pil:
            for i in range(n + 1):
                u = u0 - w + b * i
                m.plate(trim, F, u - pil, u + pil, z, z + h - cornice, 0, .3)
        z += h
    return z


def parapet(m, mat, F, u0, u1, z, h=1.1, step=1.1, d=0.0):
    """난간 — 굵은 받침 사이에 잔기둥"""
    m.beam(mat, F(u0, z + h, d), F(u1, z + h, d), .36, .26)
    n = max(1, int(round(abs(u1 - u0) / step)))
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        m.beam(mat, F(u, z, d), F(u, z + h, d), .5 if i % 6 == 0 else .24)


def pillar(m, mat, x, y, z0, z1, r, n=10, cap=None):
    m.lathe(mat, [(r * 1.4, z0), (r * 1.4, z0 + r * .6), (r, z0 + r), (r * .86, z1 - r * 1.4)], n, at=(x, y))
    m.lathe(cap or mat, [(r * .9, z1 - r * 1.4), (r * 1.45, z1 - r * .4), (r * 1.45, z1)], n, at=(x, y))


def figure(m, mat, x, y, z, h):
    """옷자락을 늘어뜨린 석상 — 아주 단순하게"""
    m.lathe(mat, [(h * .2, z), (h * .15, z + h * .45), (h * .19, z + h * .7), (h * .07, z + h * .82)], 8, at=(x, y))
    m.blob(mat, (x, y, z + h * .9), (h * .085, h * .085, h * .11), 8, 5)


def lamp(m, x, y, h=5.0, z=0.0):
    m.lathe('frame', [(.36, z), (.16, z + .8), (.11, z + h)], 7, at=(x, y))
    m.blob('glass', (x, y, z + h + .4), (.42, .42, .5), 8, 5)


def tree(m, x, y, h=8.0, r=2.6, z=0.0, mat='leaf'):
    m.lathe('deck', [(r * .16, z), (r * .11, z + h * .4)], 6, at=(x, y))
    m.lathe(mat, [(r * .45, z + h * .28), (r, z + h * .5), (r * .82, z + h * .78), (0, z + h)], 8, at=(x, y))


def pediment(m, F, w, z, h, d0, d1, mat='white', roof='roof', back=6.0, u0=0.0):
    """세모 박공 — 앞면과 두 빗면"""
    m.plate(mat, F, u0 - w, u0 + w, z, z + .6, d0, d1)
    z += .6
    m.quad(mat, F(u0 - w, z, d1 - .3), F(u0 + w, z, d1 - .3), F(u0, z + h, d1 - .3), F(u0 - w / 2, z + h / 2, d1 - .3))
    for e in (-1, 1):
        m.beam(mat, F(u0 + e * (w + .2), z, d1 - .1), F(u0, z + h + .1, d1 - .1), .7, .6)
    m.quad(roof, F(u0 - w, z, d1 - .3), F(u0, z + h, d1 - .3), F(u0, z + h, -back), F(u0 - w, z, -back))
    m.quad(roof, F(u0, z + h, d1 - .3), F(u0 + w, z, d1 - .3), F(u0 + w, z, -back), F(u0, z + h, -back))


def gwanganbridge():
    """광안대교 — 두 층 현수교, 탑 116 m · 너비 24 m · 가운데 500 m 와 옆 200 m 씩(https://en.wikipedia.org/wiki/Gwangan_Bridge).
    실처럼 가늘어 보이지 않게 가운데를 300 m · 옆을 125 m 로 줄였다. 앞은 광안리 모래밭, 오른쪽은 마린시티. 집 · 탑의 가로보는 어림."""
    m = Mesh()
    R = 281.0
    ground(m, 292, -25, 0, 'water', rim=R / 292)
    TX, AX, W, D0, D1, HT = 150.0, 268.0, 12.0, 42.0, 50.0, 116.0
    # 모래밭 — 앞쪽 둥근 가장자리
    ts = np.linspace(math.pi * 1.16, math.pi * 1.84, 61)
    inner = lambda t: 1 - .30 * math.sin((t - math.pi * 1.16) / (math.pi * .68) * math.pi) ** .8
    P = lambda t, f, z: (R * f * math.cos(t), R * f * math.sin(t), z)
    for a, b in zip(ts, ts[1:]):
        ia, ib = inner(a), inner(b)
        g = lambda i, f: i + (1 - i) * f
        m.quad('white', P(a, ia, .1), P(a, g(ia, .08), .8), P(b, g(ib, .08), .8), P(b, ib, .1))
        m.quad('cream', P(a, g(ia, .08), .8), P(a, g(ia, .62), 2.4), P(b, g(ib, .62), 2.4), P(b, g(ib, .08), .8))
        m.quad('stone', P(a, g(ia, .62), 2.4), P(a, .999, 2.6), P(b, .999, 2.6), P(b, g(ib, .62), 2.4))
        m.quad('wall', P(a, .999, 0), P(b, .999, 0), P(b, .999, 2.6), P(a, .999, 2.6))
    rng = np.random.default_rng(31)
    for i in range(46):   # 파라솔
        t = math.pi * (1.27 + .46 * rng.random())
        f = inner(t) + (1 - inner(t)) * (.16 + .38 * rng.random())
        x, y, _ = P(t, f, 0)
        m.lathe('white', [(.25, 1), (.25, 5)], 5, at=(x, y))
        m.lathe(('red', 'sky', 'mint', 'rose', 'trim')[i % 5], [(3.3, 4.2), (1.7, 5.6), (0, 6.2)], 8, at=(x, y))
    for i in range(23):   # 바닷가 낮은 가게와 나무
        t = math.pi * (1.255 + .49 * i / 22)
        x, y, _ = P(t, .955, 0)
        if i % 2:
            tree(m, x, y, 13, 4, 2.5)
            continue
        c, s_ = math.cos(t), math.sin(t)
        hh = 9 + 7 * rng.random()
        q = lambda u, d: (x - s_ * u + c * d, y + c * u + s_ * d)
        ringq = [q(-6, -4), q(6, -4), q(6, 4), q(-6, 4)][::-1]
        ringq = ccw(ringq)
        m.frustum(('sky', 'rose', 'mint', 'cream', 'white')[i // 2 % 5], ringq, ringq, 2.4, 2.4 + hh)
        for k in range(4):
            F, w = wall(ringq[k], ringq[(k + 1) % 4])
            for v in np.arange(4.4, hh, 4.2):
                m.plate('glass', F, -w * .78, w * .78, v, v + 2.0, 0, .25)
    # 양 끝 뭍 — 왼쪽 산, 오른쪽 마린시티
    for s in (-1, 1):
        a = math.acos(222 / R)
        arc = [(s * R * math.cos(t) * .999, s * R * math.sin(t) * .999) for t in np.linspace(-a * (.62 if s > 0 else 1), a * (1 if s > 0 else .62), 19)]
        for p, q in zip(arc, arc[1:]):
            m.quad('grass' if s < 0 else 'stone', (s * 214, 40, 5), (*p, 5), (*q, 5), ((s * 214 + q[0]) / 2, (40 + q[1]) / 2, 5))
            m.quad('stone', (*p, 0), (*q, 0), (*q, 5), (*p, 5))
        for p, q in ((arc[-1], (s * 214, 40)), ((s * 214, 40), arc[0])):
            m.quad('stone', (*p, 0), (*q, 0), (*q, 5), (*p, 5))
    hill = lambda f: [(-240 + (34 - 26 * f ** 1.3) * math.cos(t) * (1 + .08 * math.sin(5 * t)), 72 + (54 - 44 * f ** 1.3) * math.sin(t), 4.5 + 62 * f) for t in (2 * math.pi * i / 36 for i in range(36))]
    fit = lambda ring: [(x, y, z) if math.hypot(x, y) < R - 2 else (x * (R - 2) / math.hypot(x, y), y * (R - 2) / math.hypot(x, y), z) for x, y, z in ring]
    m.loft(lambda *q: 'rock' if (int(q[0][2] / 9) + int(abs(q[0][1]) / 17)) % 5 == 0 else 'leaf', [fit(hill(f)) for f in (0, .16, .34, .54, .74, .9, 1)], (False, True))
    for x, y, r, h, k in ((236, 74, 13, 168, 0), (243, 40, 11, 138, .8), (226, 106, 12, 150, 1.7), (222, 50, 9, 104, 2.6), (209, 132, 10, 112, .4), (250, 100, 9, 98, 1.1)):   # 휜 유리 탑들
        lens = lambda z, x=x, y=y, r=r, h=h, k=k: [(x + r * (1 - .34 * (z / h) ** 2) * math.cos(t) * (1 + .16 * math.cos(3 * (t - k))), y + r * (1 - .34 * (z / h) ** 2) * math.sin(t) * (1 + .16 * math.cos(3 * (t - k))), 5 + z) for t in (2 * math.pi * i / 18 for i in range(18))]
        zs = np.linspace(0, h, 15)
        for z0, z1 in zip(zs, zs[1:]):
            m.loft('sky', [lens(z0), lens(z1 - 1.6)])
            m.loft('white', [lens(z1 - 1.6), lens(z1)])
        m.loft('steel', [lens(h), [(x + (a - x) * .4, y + (b - y) * .4, c + 5) for a, b, c in lens(h)]], (False, True))
    # 주탑
    LEG = lambda z: np.interp(z, [6, D1, HT], [17.5, 15.6, 13.2])
    for s in (-1, 1):
        cx = s * TX
        m.box('stone', cx - 17, cx + 17, -30, 30, -1, 4.5)
        m.box('cream', cx - 13, cx + 13, -26, 26, 4.5, 7)
        for e in (-1, 1):
            sec = lambda z, e=e, cx=cx: [(cx + a * np.interp(z, [6, HT], [4.4, 3.1]), e * LEG(z) + b * np.interp(z, [6, HT], [3.4, 2.4]), z) for a, b in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))]
            m.loft('white', [sec(z) for z in np.linspace(7, HT, 12)], (False, True))
            for a in (-1, 1):   # 기둥에 켠 불
                for z0, z1 in zip(np.arange(D1 + 6, HT - 6, 7), np.arange(D1 + 10, HT - 2, 7)):
                    m.beam(('sky', 'rose', 'mint')[int(z0 / 7) % 3], (cx + a * .9, e * (LEG(z0) + 3.1), z0), (cx + a * .9, e * (LEG(z1) + 3.0), z1), .9, .5, caps=True)
            m.box('trim', cx - 3.9, cx + 3.9, *sorted((e * (LEG(HT) - 3), e * (LEG(HT) + 3))), HT, HT + 1.6)
            m.blob('red', (cx, e * LEG(HT), HT + 3), (1, 1, 1.4), 8, 5)
        for z, h in ((D0 - 6, 5.5), (HT - 32, 5), (HT - 7, 6)):
            y = LEG(z)
            m.box('white', cx - 2.8, cx + 2.8, -y, y, z, z + h)
        for e in (-1, 1):   # 윗칸 X 가새
            m.beam('white', (cx, -e * LEG(HT - 27), HT - 27), (cx, e * LEG(HT - 7), HT - 7), 3, 3)
        ax = s * 266
        m.box('stone', *sorted((ax - s * 15, ax + s * 9)), -22, 22, 0, D0 - 3)
        m.box('white', *sorted((ax - s * 16, ax + s * 9)), -23, 23, D0 - 5, D0 - 3)
    # 두 층 다리
    E = 274.0
    for z, w, h in ((D0, W, 1.4), (D1, W + .8, 1.6)):
        m.box('white', -E, E, -w, w, z - h, z)
        m.box('frame', -E, E, -w + 1, w - 1, z, z + .25)
    n = 78
    xs = np.linspace(-E, E, n + 1)
    for e in (-1, 1):
        y = e * (W - .4)
        for i in range(n):
            a, b = (D0, D1 - 1.6) if i % 2 else (D1 - 1.6, D0)
            m.beam('white', (xs[i], y, a), (xs[i + 1], y, b), .75, .8)
            if i % 3 == 0:   # 다리 옆 색등
                m.beam(('sky', 'mint', 'rose', 'glass')[i // 3 % 4], (xs[i] + .8, e * (W + 1.0), D1 - .8), (xs[min(n, i + 3)] - .8, e * (W + 1.0), D1 - .8), .4, 1.0, caps=True)
        m.box('white', -E, E, *sorted((e * (W + .5), e * (W + .8))), D1, D1 + 1.4)
        for i in range(15):
            x = -260 + 520 * i / 14
            m.beam('steel', (x, e * W, D1), (x, e * W, D1 + 7), .4)
            m.beam('glass', (x, e * W, D1 + 7), (x, e * (W - 3), D1 + 7.3), .7, .5, caps=True)
        for i in range(8):
            m.box('cream', -268 + 68 * i, -232 + 68 * i, e * 5 - .15, e * 5 + .15, D1 + .24, D1 + .32)
        zc = lambda x: D1 + 5 + (HT - 1 - D1 - 5) * (x / TX) ** 2
        yc = lambda z: e * np.interp(z, [D1, HT], [W + 1.4, LEG(HT)])
        C = [(x, yc(zc(x)), zc(x)) for x in np.linspace(-TX, TX, 41)]
        for a, b in zip(C, C[1:]):
            m.beam('white', a, b, 1.5)
        side_ = []
        for s in (-1, 1):
            f = lambda t: (s * (TX + (AX - 8 - TX) * t), yc(HT - (HT - D1) * t), HT - 1 + (D1 + 1 - HT + 1) * t - 26 * t * (1 - t))
            Q = [f(t) for t in np.linspace(0, 1, 13)]
            for a, b in zip(Q, Q[1:]):
                m.beam('white', a, b, 1.5)
            side_ += [q for q in Q[1:-1] if q[2] > D1 + 3]
        for i, p in enumerate(C[1:-1] + side_):
            m.beam('steel', (p[0], e * (W + .5), D1), p, .36)
            m.blob(('sky', 'rose', 'glass', 'mint')[i % 4], (p[0], p[1], p[2] + 1.3), (1.25, 1.25, 1.25), 7, 5)
    for i in range(24):
        x, y = -258 + 22 * i + 6 * rng.random(), (-8, -3, 3, 8)[i % 4]
        m.box(('red', 'sky', 'cream', 'steel', 'mint')[i % 5], x, x + 5.4, y - 1.2, y + 1.2, D1 + .4, D1 + 1.7)
        m.box('glass', x + 1, x + 4, y - 1.0, y + 1.0, D1 + 1.7, D1 + 2.7)
    for x, y, k in ((-70, -92, 1), (-20, -130, 1), (62, -96, 1), (110, -70, 1), (20, 110, 1), (-90, 130, 1)):   # 요트
        hull = lambda g, z: [(x + px * g, y + py * g, z) for px, py in ((-9, -2.4), (3, -2.8), (10, 0), (3, 2.8), (-9, 2.4))]
        m.loft('white', [hull(.8, -.2), hull(1, 2.4)], (False, True))
        m.beam('deck', (x + 1, y, 2), (x + 1, y, 27), .5)
        for a, b, c in (((x + .5, y, 4), (x - 8.5, y - 1, 4.4), (x + .7, y, 26)), ((x + 9, y, 3.4), (x + 1.6, y - .8, 4.4), (x + 1.4, y, 22))):
            mid = tuple((np.array(b) + np.array(c)) / 2)
            m.quad('cream', a, b, mid, c)
            m.quad('cream', c, mid, b, a)
    return m


def opera():
    """오페라 가르니에 — 길이 154.9 m · 앞면 32 m · 무대 탑 56 m · 옆 누각까지 101 m(https://en.wikipedia.org/wiki/Palais_Garnier).
    짝 기둥 회랑 위 금빛 조각, 객석의 초록 돔, 무대 박공 꼭대기의 아폴로. 조각은 단순하게, 층 높이는 어림."""
    m = Mesh()
    ground(m, 92, -8, 0, 'stone', rim=.95)
    m.box('wall', -49, 49, -71, 70, 0, .25)
    # 앞 계단
    for i in range(9):
        m.box('white', -31 - .5 * (9 - i), 31 + .5 * (9 - i), -76 + .55 * i - 1, -66, 0, .22 * (i + 1))
    Z = 2.0
    # 앞채 — 아래 아치 일곱, 위 짝 기둥 회랑, 다락
    Y0 = -69.0
    m.box('cream', -30, 30, Y0 + 2.4, -50, Z, 31)
    F = lambda u, v, d: (u, Y0 - d, v)
    b = 6.4
    for i in range(7):
        u = -19.2 + b * i
        G = lambda a, v, d, u=u: F(u + a, v, d)
        m.arched('cream', G, b + .01, 9.4, 3.7, 7.6, 2.4, 12, 'deck', Z)
        rounded(m, 'glass', G, 0, Z + .4, 2.6, 6.2, -1.9)
        q = lambda a, r: G(-r * math.cos(math.pi * a / 12), Z + 5.75 + r * math.sin(math.pi * a / 12), .15)
        for a in range(12):
            m.quad('white', q(a, 1.85), q(a + 1, 1.85), q(a + 1, 2.4), q(a, 2.4))
        m.plate('white', G, -2.0, 2.0, 12.6, 21.6, -2.3, -2.0)   # 회랑 안 큰 창
        m.pane('glass', G, 0, 13.0, 3.0, 5.4, -1.9, 0)
        m.lathe('trim', [(0, 19.0), (.85, 19.8), (0, 20.7)], 10, at=G(0, 0, -1.6)[:2])
        for e in (-1, 1):
            pillar(m, 'rose', u + e * 1.9, Y0 + 1.2, 12.6, 18.2, .3, 8, 'trim')
        parapet(m, 'mint', G, -2.1, 2.1, 12.0, 1.0, .5, -.3)
    for i in range(8):   # 짝 기둥
        u = -22.4 + b * i
        for e in (-.72, .72):
            pillar(m, 'white', u + e, Y0 - .1, 12.0, 22.2, .52, 12, 'trim')
        m.box('white', u - 1.5, u + 1.5, Y0 - .9, Y0 + .8, 11.2, 12.1)
        figure(m, 'white', u, Y0 - .9, Z + .4, 3.4) if 0 < i < 7 else None
        m.box('white', u - .8, u + .8, Y0 - 1.5, Y0, Z, Z + .5)
    m.plate('white', F, -26, 26, 11.2, 12.0, -3, .8)
    m.plate('cream', F, -26, 26, 22.2, 23.0, -3, .5)
    m.plate('trim', F, -26, 26, 23.0, 23.5, -3, .6)
    m.plate('cream', F, -26, 26, 23.5, 30.2, -3, .2)
    m.plate('white', F, -30, 30, 30.2, 31.2, -4, 1.0)
    for i in range(7):
        u = -19.2 + b * i
        m.lathe('trim', [(0, 25.2), (1.3, 26.0), (1.5, 26.8), (1.3, 27.6), (0, 28.4)], 12, at=F(u, 0, 0)[:2])   # 둥근 메달
        for e in (-1, 1):
            m.blob('white', F(u + e * 2.0, 26.2, .4), (.5, .4, 1.6), 8, 5)
    for i in range(27):   # 금빛 가면 줄
        m.blob('trim', F(-26 + 2 * i, 31.7, .5), (.42, .42, .55), 7, 5)
    for s in (-1, 1):   # 양 끝 도드라진 칸
        c = s * 26.4
        G = lambda a, v, d, c=c: F(c + a, v, d + 1.4)
        m.plate('cream', G, -4.0, 4.0, Z, 31, -5, 0)
        rounded(m, 'white', G, 0, Z, 4.6, 8.4, .15)
        rounded(m, 'deck', G, 0, Z, 3.6, 7.4, .25)
        m.plate('white', G, -4.2, 4.2, 11.2, 12.0, -2, .6)
        m.plate('white', G, -2.2, 2.2, 13, 21, 0, .15)
        m.pane('glass', G, 0, 13.4, 3.0, 6.4, .25, 0)
        for e in (-1, 1):
            for k in (2.7, 3.6):
                pillar(m, 'white', c + e * k, Y0 - 2.1, 12.0, 22.2, .45, 10, 'trim')
        m.plate('white', G, -4.4, 4.4, 22.2, 23.4, -2, 1.3)
        arc = [G(-4.4 * math.cos(math.pi * i / 10), 30.6 + 2.6 * math.sin(math.pi * i / 10), .8) for i in range(11)]   # 활꼴 박공
        for i in range(0, 10, 2):
            m.quad('white', G(0, 30.6, .8), arc[i + 2], arc[i + 1], arc[i])
        for p, q in zip(arc, arc[1:]):
            m.beam('trim', p, q, .6, .6)
        # 금빛 조각 — 날개 편 이와 두 사람
        x, y = c, Y0 + 1.6
        m.box('white', x - 3, x + 3, y - 1.6, y + 1.6, 31, 33.4)
        figure(m, 'trim', x, y, 33.4, 6.4)
        for e in (-1, 1):
            figure(m, 'trim', x + e * 1.8, y - .3, 33.4, 3.8)
            m.loft('trim', [[(x + e * (.5 + 2.9 * f), y + .5 + a * .16, 37.0 + 2.8 * f + zz * (1.5 - 1.1 * f)) for a, zz in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::e] for f in (0, .5, 1)], (True, True))
    m.loft('roof', [[(-29, Y0 + 3, 31.2), (29, Y0 + 3, 31.2), (29, -50, 31.2), (-29, -50, 31.2)], [(-25, Y0 + 7, 34), (25, Y0 + 7, 34), (25, -53, 34), (-25, -53, 34)]], (False, True))
    # 몸채
    def block(x0, x1, y0, y1, floors, bay, sides=(0, 1, 2, 3), roofh=2.6):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        top = sum(f[0] for f in floors)
        m.box('cream', x0, x1, y0, y1, 0, top)
        for k in sides:
            G, w = face(k, hx, hy, cx, cy), hy if k % 2 == 0 else hx
            bays(m, G, w, 0, floors, max(1, int(round(2 * w / bay))))
            parapet(m, 'white', G, -w, w, top, 1.1, 1.5, -.3)
        m.loft('roof', [[(x0 + 1, y0 + 1, top), (x1 - 1, y0 + 1, top), (x1 - 1, y1 - 1, top), (x0 + 1, y1 - 1, top)], [(x0 + 5, y0 + 5, top + roofh), (x1 - 5, y0 + 5, top + roofh), (x1 - 5, y1 - 5, top + roofh), (x0 + 5, y1 - 5, top + roofh)]], (False, True))
        return top
    FL = ((9.6, 'arch'), (9.4, 'pedi'), (4.4, 'small'))
    block(-35, 35, -50, 52, FL, 5.2, (0, 2))
    block(-28, 28, 52, 76, ((7, 'arch'), (6.6, 'pedi'), (6, 'sq'), (3.8, 'small')), 4.6, (0, 1, 2))
    # 옆 누각 — 둥근 두 채
    for s in (-1, 1):
        m.box('cream', *sorted((s * 34, s * 43)), -28, -8, 0, 22)
        c = (s * 42, -18)
        m.lathe('cream', [(8.6, 0), (8.6, 22)], 32, at=c)
        for z in (9.2, 18.2, 21.6):
            m.lathe('white', [(8.6, z - .1), (9.3, z), (9.3, z + .7), (8.6, z + .8)], 32, at=c)
        for i in range(12):
            t = 2 * math.pi * i / 12
            G = lambda u, v, d, t=t: (c[0] + (8.55 + d) * math.cos(t) - u * math.sin(t), c[1] + (8.55 + d) * math.sin(t) + u * math.cos(t), v)
            if s * math.cos(t) > -.55:
                rounded(m, 'white', G, 0, .4, 3.0, 7.8, .12)
                rounded(m, 'deck', G, 0, .4, 2.2, 7.0, .2)
                rounded(m, 'white', G, 0, 10.6, 2.7, 6.8, .12)
                rounded(m, 'glass', G, 0, 10.9, 2.0, 6.1, .2)
                q = t + math.pi / 12
                pillar(m, 'white', c[0] + 9.0 * math.cos(q), c[1] + 9.0 * math.sin(q), 10, 18.2, .36, 8)
        m.lathe('patina', [(9.0, 22.3), (8.6, 24.6), (7.2, 27.2), (4.6, 29.2), (1.8, 30)], 32, at=c)
        for i in range(12):
            t = 2 * math.pi * i / 12
            pr = [(9.05, 22.4), (8.65, 24.6), (7.25, 27.25), (4.65, 29.25), (1.8, 30.1)]
            for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
                m.beam('trim', (c[0] + r0 * math.cos(t), c[1] + r0 * math.sin(t), z0), (c[0] + r1 * math.cos(t), c[1] + r1 * math.sin(t), z1), .3)
        m.lathe('trim', [(1.9, 29.9), (1.9, 31), (1.0, 31.4), (.9, 32.8), (0, 34.6)], 12, at=c)
    # 객석 돔
    c = (0, -20)
    m.lathe('cream', [(20.5, 23), (20.5, 30)], 48, at=c)
    for z in (24.6, 29.4):
        m.lathe('white', [(20.5, z - .1), (21.4, z), (21.4, z + .7), (20.5, z + .8)], 48, at=c)
    for i in range(24):
        t = 2 * math.pi * i / 24
        G = lambda u, v, d, t=t: ((20.4 + d) * math.cos(t) - u * math.sin(t), c[1] + (20.4 + d) * math.sin(t) + u * math.cos(t), v)
        m.lathe('glass', [(0, 26), (.9, 26.6), (.9, 27.8), (0, 28.4)], 8, at=G(0, 0, -.35)[:2])
        m.plate('white', G, 1.9, 2.8, 25.3, 29.4, -.4, .4)
    dome = [(20.6, 30.2), (20.0, 32.4), (18.2, 35.2), (15.0, 37.8), (10.8, 39.8), (6.2, 41.0), (4.2, 41.3)]
    m.lathe('patina', dome, 48, at=c)
    for i in range(24):
        t = 2 * math.pi * i / 24
        for (r0, z0), (r1, z1) in zip(dome, dome[1:]):
            m.beam('mint', (r0 * 1.004 * math.cos(t), c[1] + r0 * 1.004 * math.sin(t), z0 + .06), (r1 * 1.004 * math.cos(t), c[1] + r1 * 1.004 * math.sin(t), z1 + .06), .5, .4)
    m.lathe('trim', [(4.4, 41.0), (4.4, 42.2), (3.2, 42.5), (3.2, 44.6), (3.9, 44.8), (3.4, 46.2), (1.6, 47.4), (.4, 47.8), (0, 49.6)], 24, at=c)
    # 무대 탑 — 박공이 앞을 본다
    m.box('cream', -26, 26, 4, 36, 23, 42)
    for k in (0, 2):
        G = face(k, 26, 16, 0, 20)
        bays(m, G, 16, 25, ((15, 'arch'),), 5)
    for k in (1, 3):
        G = face(k, 26, 16, 0, 20)
        bays(m, G, 26, 31, ((9.6, 'arch'),), 7)
        pediment(m, G, 26.6, 41.6, 12.8, -1, 1.0, 'white', 'patina', 16.2)
        m.blob('trim', G(0, 47, .8), (2.4, .5, 2.4), 14, 8)
    # 아폴로 — 두 팔로 금빛 리라를 높이 든다
    x, y, z = 0, 3.6, 54.8
    m.box('white', -1.6, 1.6, 2.6, 5.4, z - 1.2, z + .4)
    figure(m, 'trim', x, y, z + .4, 5.6)
    for e in (-1, 1):
        figure(m, 'trim', x + e * 2.4, y + .4, z - 2.0, 3.8)
        m.tube('trim', [(x + e * .8, y, z + 4.5), (x + e * 1.25, y - .2, z + 5.6), (x + e * .7, y - .1, z + 7.0)], [.24, .2, .16], 7)
        m.tube('trim', [(x, y, z + 6.8), (x + e * .75, y, z + 7.2), (x + e * .85, y, z + 8.3), (x + e * 1.05, y, z + 9.2)], [.13, .15, .13, .1], 7)
    m.beam('trim', (x - .9, y, z + 8.6), (x + .9, y, z + 8.6), .16)
    for u in (-.35, 0, .35):
        m.beam('trim', (x + u, y, z + 7.0), (x + u, y, z + 8.6), .06)
    for s in (-1, 1):   # 지붕 끝 날개 말 자리엔 금빛 화병
        for yy in (4, 36):
            m.lathe('trim', [(.8, 42), (.5, 43), (1.3, 44.6), (.9, 45.8), (0, 46.8)], 10, at=(s * 26, yy))
        for yy in (-62, -44, 4, 30, 60):
            lamp(m, s * 56, yy, 5.4)
        for yy in (62, 48, 34, 14):
            if math.hypot(48, yy) < 82:
                tree(m, s * 48, yy, 9, 3)
    return m


def buckingham():
    """버킹엄 궁전 — 앞면 108 m · 높이 24 m(깊이 120 m), 1913년 포틀랜드 돌로 새로 입힌 동쪽 앞면과 발코니(https://en.wikipedia.org/wiki/Buckingham_Palace).
    깊이는 절반 남짓으로 줄였다. 앞마당 철책 · 빅토리아 기념비의 크기는 어림. 근위병은 넣지 않는다."""
    m = Mesh()
    R = 88.0
    ground(m, 92, -8, 0, 'stone', rim=R / 92)
    # 앞마당 · 안뜰
    m.box('cream', -56, 56, -28, 62, 0, .2)
    FL = ((6.4, 'arch'), (7.6, 'pedi'), (5.2, 'sq'))
    H = 19.2
    def block(x0, x1, y0, y1, sides, bay=4.3):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        m.box('cream', x0, x1, y0, y1, 0, H + 3)
        for k in sides:
            G, w = face(k, hx, hy, cx, cy), hy if k % 2 == 0 else hx
            n = max(1, int(round(2 * w / bay)))
            bays(m, G, w, 0, FL, n, pil=.36)
            m.plate('white', G, -w, w, H, H + .8, -.5, 1.0)
            parapet(m, 'white', G, -w, w, H + .8, 1.5, 1.0, .1)
        hipped(m, 'roof', x0 + 1.5, x1 - 1.5, y0 + 1.5, y1 - 1.5, H + 2.4, 2.6, 0, 6)
    block(-54, 54, 0, 15, (0, 1, 2, 3))
    for s in (-1, 1):
        block(*sorted((s * 39, s * 54)), 14, 60, (0, 2))
        block(*sorted((s * 14, s * 40)), 46, 60, (1, 3))
    block(-15, 15, 44, 60, (0, 1, 2, 3))
    for x in np.linspace(-46, 46, 9):   # 굴뚝
        if abs(x) > 14:
            m.box('white', x - 1.4, x + 1.4, 7, 9, 21, 27)
            m.box('cream', x - 1.6, x + 1.6, 6.8, 9.2, 26.4, 27)
    # 앞면의 세 도드라진 칸 — 큰 기둥과 박공
    for c, w, cols, dep in ((0, 11, (-9.6, -5.8, 5.8, 9.6), 2.6), (-46.5, 7.2, (-6, -2.2, 2.2, 6), 2.2), (46.5, 7.2, (-6, -2.2, 2.2, 6), 2.2)):
        G = lambda u, v, d, c=c, dep=dep: (c + u, -dep - d, v)
        m.box('cream', c - w, c + w, -dep, 1, 0, 21)
        n = 5 if c == 0 else 3
        bays(m, G, w, 0, ((6.4, 'door' if c == 0 else 'arch'), (7.6, 'pedi'), (5.2, 'sq')), n, pil=0)
        m.plate('white', G, -w - .3, w + .3, 6.0, 6.7, -1, 1.7)
        for u in cols:
            pillar(m, 'white', c + u, -dep - .85, 6.7, 18.4, .62, 12)
        m.plate('white', G, -w - .4, w + .4, 18.4, 19.9, -2, 1.7)
        pediment(m, G, w + .4, 19.9, 3.4, -4, 1.7, 'white', 'roof', 4)
        m.blob('cream', G(0, 21.9, 1.5), (1.5, .3, .9), 12, 6)
        for u in (-w, w):
            figure(m, 'white', c + u, -dep - .6, 20.6, 2.6)
    G = lambda u, v, d: (u, -2.6 - d, v)   # 발코니
    m.plate('white', G, -6.6, 6.6, 6.2, 7.0, 0, 3.4)
    parapet(m, 'white', G, -6.4, 6.4, 7.0, 1.1, .5, 3.1)
    for u in (-6.4, 6.4):
        m.beam('white', G(u, 8.1, .2), G(u, 8.1, 3.1), .36, .26)
    m.plate('red', G, -6.3, 6.3, 6.3, 7.9, 3.3, 3.5)   # 붉은 드리개
    m.plate('trim', G, -6.3, 6.3, 6.15, 6.4, 3.3, 3.55)
    for u in (-3.6, 0, 3.6):
        m.plate('trim', G, u - .5, u + .5, 6.7, 7.6, 3.4, 3.6)
    m.lathe('frame', [(.22, 22), (.12, 36), (.3, 36.2), (0, 36.8)], 8, at=(0, 5))   # 깃대
    for i in range(6):   # 깃발 — 붉고 금빛 네 칸
        x0, x1 = .15 + 1.1 * i, 1.25 + 1.1 * i
        y0, y1 = 5 + .4 * math.sin(i), 5 + .4 * math.sin(i + 1)
        for z0, z1, mat in ((31.6, 33.6, 'trim' if i < 3 else 'red'), (33.6, 35.6, 'red' if i < 3 else 'sky')):
            m.quad(mat, (x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1))
            m.quad(mat, (x1, y1, z0), (x0, y0, z0), (x0, y0, z1), (x1, y1, z1))
    # 앞마당 철책과 문
    Y = -30.0
    def fence(x0, x1):
        for z in (.5, 3.0):
            m.beam('frame', (x0, Y, z), (x1, Y, z), .16)
        n = int(abs(x1 - x0) / .9)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            m.beam('frame', (x, Y, .2), (x, Y, 3.4), .1)
            m.lathe('trim', [(.13, 3.35), (0, 3.85)], 4, at=(x, Y))
    posts = [-56, -44, -34, -24, -14, -5.4, 5.4, 14, 24, 34, 44, 56]
    for a, b in zip(posts, posts[1:]):
        gate = (a, b) in ((-5.4, 5.4), (-44, -34), (34, 44))
        fence(a + .9, b - .9)
        if gate:   # 금 장식 문
            mid = (a + b) / 2
            for r in (1.0, 1.6):
                for i in range(12):
                    p = lambda t: (mid + r * math.cos(t), Y - .1, 2.2 + r * math.sin(t))
                    m.beam('trim', p(2 * math.pi * i / 12), p(2 * math.pi * (i + 1) / 12), .16)
            ov = [(a + .9 + (b - a - 1.8) * i / 10, Y, 4.0 + 2.2 * math.sin(math.pi * i / 10)) for i in range(11)]
            for p, q in zip(ov, ov[1:]):
                m.beam('frame', p, q, .2)
                m.beam('trim', (p[0], Y, 3.8), p, .1)
            m.blob('trim', (mid, Y, 6.7), (.7, .3, .7), 10, 6)
    for x in posts:
        m.box('white', x - .85, x + .85, Y - .85, Y + .85, 0, 4.6)
        m.box('cream', x - 1.05, x + 1.05, Y - 1.05, Y + 1.05, 4.6, 5.0)
        if abs(x) in (5.4, 34, 44):
            m.lathe('trim', [(.5, 5), (.2, 5.4), (.2, 6), (.5, 6.2)], 8, at=(x, Y))
            m.blob('glass', (x, Y, 6.9), (.55, .55, .7), 8, 5)
        else:
            m.blob('white', (x, Y, 5.6), (.6, .6, .6), 10, 6)
    for s in (-1, 1):   # 옆 철책
        for i in range(30):
            y = Y + 1 + 29 * i / 29
            m.beam('frame', (s * 56, y, .2), (s * 56, y, 3.4), .1)
        for z in (.5, 3.0):
            m.beam('frame', (s * 56, Y, z), (s * 56, 0, z), .16)
    # 빅토리아 기념비
    c = (0, -58)
    m.lathe('white', [(17, 0), (17, .5), (16, .5), (16, 1.0), (15, 1.0), (15, 1.5), (0, 1.5)], 56, at=c)
    for s in (-1, 1):   # 두 연못
        a = np.linspace(-1.0, 1.0, 15)
        for t0, t1 in zip(a, a[1:]):
            q = lambda r, t, z: (c[0] + s * r * math.cos(t), c[1] + r * math.sin(t), z)
            qs = (q(9.4, t0, 1.8), q(13.6, t0, 1.8), q(13.6, t1, 1.8), q(9.4, t1, 1.8))
            m.quad('water', *(qs if s > 0 else qs[::-1]))
            for r in (9.2, 13.8):
                m.beam('white', q(r, t0, 1.9), q(r, t1, 1.9), .5, .9, side=q(1, t0, 0))
    for i, (r, z) in enumerate(((7.6, 2.2), (6.8, 2.9), (6.0, 3.6))):
        m.lathe('white', [(r, z - .7), (r, z)], 32, at=c)
        m.lathe('white', [(r, z), (r - .8, z)], 32, at=c)
    m.box('white', -2.9, 2.9, c[1] - 2.9, c[1] + 2.9, 3.6, 5.4)
    sq = lambda r: [(-r, c[1] - r), (r, c[1] - r), (r, c[1] + r), (-r, c[1] + r)]
    m.frustum('white', sq(2.2), sq(1.9), 5.4, 14.6)
    m.box('cream', -2.6, 2.6, c[1] - 2.6, c[1] + 2.6, 14.6, 15.6)
    m.frustum('white', sq(1.8), sq(1.3), 15.6, 17.6)
    for k in range(4):
        x, y, _ = turned((0, -3.1, 0), k)
        m.box('white', x - .9, x + .9, c[1] + y - .9, c[1] + y + .9, 5.0, 6.6)
        figure(m, 'white', x, c[1] + y, 6.6, 4.6)
        x, y, _ = turned((5.2, -5.2, 0), k)
        m.box('white', x - .8, x + .8, c[1] + y - .8, c[1] + y + .8, 1.5, 4.0)
        figure(m, 'patina', x, c[1] + y, 4.0, 3.0)
    m.blob('trim', (0, c[1], 18.2), (.95, .95, .95), 12, 8)   # 금빛 날개 여신
    figure(m, 'trim', 0, c[1], 18.8, 4.8)
    for e in (-1, 1):
        m.loft('trim', [[(e * (.3 + 2.0 * f), c[1] + .5 + .5 * f + a * .12, 21.6 + 2.6 * f + zz * (1.2 - .9 * f)) for a, zz in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::e] for f in (0, .5, 1)], (True, True))
    m.tube('trim', [(.4, c[1], 22.4), (.8, c[1] - .2, 23.6), (.7, c[1] - .2, 24.8)], [.18, .15, .1], 7)
    # 꽃밭 · 길 · 나무
    for s in (-1, 1):
        for r0, r1, mat, h in ((22, 25, 'red', .9), (25, 32, 'grass', .3)):
            a = np.linspace(-.72, .95, 25)
            for t0, t1 in zip(a, a[1:]):
                q = lambda r, t, z: (s * r * math.cos(t), c[1] + r * math.sin(t), z)
                if math.hypot(q(r1, t0, 0)[0], q(r1, t0, 0)[1]) > R - 2 or q(r1, t1, 0)[1] > Y - 3:
                    continue
                for qs in ((q(r0, t0, h), q(r1, t0, h), q(r1, t1, h), q(r0, t1, h)), (q(r0, t1, 0), q(r0, t0, 0), q(r0, t0, h), q(r0, t1, h)), (q(r1, t0, 0), q(r1, t1, 0), q(r1, t1, h), q(r1, t0, h))):
                    m.quad(mat, *(qs if s > 0 else qs[::-1]))
        for x, y in ((40, -42), (48, -40), (56, -38), (64, -36), (44, -52), (53, -50), (61, -46), (66, -22), (70, -8), (72, 6), (70, 20), (66, 34), (63, 48), (70, -30)):
            if math.hypot(x, y) < R - 4:
                tree(m, s * x, y, 9 + (x + y) % 3, 3.2)
    m.box('grass', -36, 36, 63, 74, 0, .3)
    for x in np.arange(-32, 33, 8):
        tree(m, x, 70, 9, 3.2)
    return m


def dolmabahce():
    """돌마바흐체 궁전 — 가운데 의식의 홀(안쪽 돔 높이 36 m)이 두 날개를 나누는 바닷가 흰 궁전(https://en.wikipedia.org/wiki/Dolmabah%C3%A7e_Palace).
    날개는 짧게 줄였다. 층 높이 · 시계탑 · 술탄의 문은 어림."""
    m = Mesh()
    R = 92.0
    ground(m, 97, -9, 0, 'water', rim=R / 97)
    Y0, Q = -30.0, 2.2
    a0 = math.asin(Y0 / R)
    arc = [(R * .999 * math.cos(t), R * .999 * math.sin(t)) for t in np.linspace(a0, math.pi - a0, 73)]
    for p, q in zip(arc, arc[1:]):   # 뭍
        m.quad('grass', (0, Y0, Q), (*p, Q), (*q, Q), (q[0] / 2, (Y0 + q[1]) / 2, Q))
        m.quad('stone', (*p, 0), (*q, 0), (*q, Q), (*p, Q))
    xe = arc[0][0]
    m.quad('white', (-xe, Y0, 0), (xe, Y0, 0), (xe, Y0, Q), (-xe, Y0, Q))
    m.box('cream', -xe + 1, xe - 1, Y0, -10, Q, Q + .12)   # 흰 돌 부두
    # 바닷가 철책 — 흰 기둥과 바다 문
    S = lambda u, v, d: (u, Y0 + 1.2 - d, v)
    def fence(a, b):
        for z in (Q + .7, Q + 3.2):
            m.beam('frame', S(a, z, 0), S(b, z, 0), .14)
        n = int((b - a) / .85)
        for i in range(n + 1):
            u = a + (b - a) * i / n
            m.beam('frame', S(u, Q + .3, 0), S(u, Q + 3.6, 0), .09)
        m.box('white', a, b, Y0 + .9, Y0 + 1.5, Q, Q + .6)
    xs = [-80, -70, -60, -50, -40, -30, -20, -10, -4.6, 4.6, 10, 20, 30, 40, 50, 60, 70, 80]
    for a, b in zip(xs, xs[1:]):
        if (a, b) != (-4.6, 4.6):
            fence(a, b)
    for x in xs:
        if abs(x) != 4.6:
            m.box('white', x - .7, x + .7, Y0 + .5, Y0 + 1.9, Q, Q + 4.2)
            m.lathe('white', [(1.0, Q + 4.2), (1.0, Q + 4.6), (.5, Q + 4.8), (.75, Q + 5.4), (0, Q + 6.2)], 10, at=(x, Y0 + 1.2))
    def gate(cx, cy, k, z, scale=1.0):
        """꾸밈 많은 문 — 아치 하나, 양옆 짝 기둥, 굽은 갓"""
        K = scale
        G = (lambda u, v, d: (cx + u * K, cy - d * K, z + v * K)) if k == 0 else (lambda u, v, d: (cx - u * K, cy + d * K, z + v * K))
        for sg in (1, -1):
            Gs = G if sg > 0 else (lambda u, v, d: G(-u, v, -d))
            m.arched('white', Gs, 6.4, 8.6, 3.6, 6.8, 1.2, 12)
            Gs = (lambda u, v, d, Gs=Gs: Gs(u, v, d))
            for a in range(12):
                q = lambda i, r: Gs(-r * math.cos(math.pi * i / 12), 5.0 + r * math.sin(math.pi * i / 12), .12)
                m.quad('trim', q(a, 1.8), q(a + 1, 1.8), q(a + 1, 2.2), q(a, 2.2))
            for e in (-1, 1):
                m.plate('white', Gs, e * 4.7 - 1.5, e * 4.7 + 1.5, 0, 7.8, -1.2, 0)
                for u in (3.6, 5.6):
                    p = Gs(e * u, 0, .7)
                    pillar(m, 'white', p[0], p[1], z + .6 * K, z + 6.6 * K, .36 * K, 9, 'trim')
                rounded(m, 'cream', Gs, e * 4.65, 1.6, 1.1, 3.6, .06)
            m.plate('white', Gs, -6.6, 6.6, 6.7, 7.5, -1, 1.2)
            m.plate('white', Gs, -3.4, 3.4, 8.3, 9.1, -1, 1.0)
            top = [Gs(-3.4 * math.cos(math.pi * i / 10), 9.1 + 1.9 * math.sin(math.pi * i / 10), .8) for i in range(11)]
            for i in range(0, 10, 2):
                m.quad('white', Gs(0, 9.1, .8), top[i + 2], top[i + 1], top[i])
            m.blob('trim', Gs(0, 9.9, .8), (.9 * K, .3 * K, .6 * K), 10, 6)
        for u in (-6, -3.4, 3.4, 6):
            p = G(u, 0, -.6)
            h = 7.5 if abs(u) > 5 else 9.1
            m.lathe('white', [(.55 * K, z + h * K), (.3 * K, z + (h + .5) * K), (.55 * K, z + (h + 1.1) * K), (0, z + (h + 2.1) * K)], 8, at=p[:2])
    gate(0, Y0 + 1.2, 0, Q, .8)
    for i in range(4):   # 물가로 내려가는 계단
        m.box('white', -5, 5, Y0 - .8 * (4 - i), Y0, 0, .5 * (i + 1))
    # 궁전
    def block(x0, x1, y0, y1, floors, bay, sides, roofh=3.0, base=Q):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        top = base + sum(f[0] for f in floors)
        m.box('white', x0, x1, y0, y1, base, top)
        for k in sides:
            G, w = face(k, hx, hy, cx, cy), hy if k % 2 == 0 else hx
            bays(m, G, w, base, floors, max(1, int(round(2 * w / bay))), 'cream', .34)
            parapet(m, 'white', G, -w, w, top, 1.2, 1.2, .1)
        hipped(m, 'roof', x0 + 1, x1 - 1, y0 + 1, y1 - 1, top + .4, roofh, 0, 2)
        return top
    FL = ((2.8, 'small'), (6.6, 'arch'), (6.2, 'arch'))
    def portico(c, y, w, z0, z1, n):
        for i in range(n):
            u = c - w + 2 * w * i / (n - 1)
            for a, b in ((z0, (z0 + z1) / 2 - .4), ((z0 + z1) / 2 + .4, z1)):
                pillar(m, 'white', u, y, a, b, .46, 10, 'trim')
        m.box('white', c - w - .8, c + w + .8, y - .7, y + 2.6, (z0 + z1) / 2 - .4, (z0 + z1) / 2 + .4)
        m.box('white', c - w - 1, c + w + 1, y - .9, y + 2.6, z1, z1 + 1.0)
        G = lambda u, v, d: (c + u, y - d, v)
        parapet(m, 'white', G, -w, w, (z0 + z1) / 2 + .4, 1.0, .7, .3)
        pediment(m, G, w + 1, z1 + 1.0, 2.6, -2, .9, 'white', 'roof', 3)
        m.blob('trim', G(0, z1 + 2.5, .8), (1.1, .3, .7), 10, 6)
    for s in (-1, 1):
        block(*sorted((s * 19, s * 72)), -6, 12, FL, 4.1, (0, 1, 2, 3))
        for c in (s * 34, s * 62):
            block(c - 7, c + 7, -9, 15, ((2.8, 'small'), (6.6, 'arch'), (6.2, 'arch'), (2.4, None)), 3.5, (0, 1, 2, 3), 3.4)
        portico(s * 48, -8.2, 5.2, Q + 2.8, Q + 15.2, 6)
        for i in range(5):
            m.box('white', s * 48 - 6.5, s * 48 + 6.5, -12.5 + .7 * i, -6, Q, Q + .56 * (i + 1))
    top = block(-20, 20, -13, 26, ((2.8, 'small'), (9.8, 'arch'), (8.2, 'arch'), (3.0, None)), 5.6, (0, 1, 2, 3), 9.5)
    portico(0, -15.4, 9.6, Q + 2.8, Q + 20.4, 8)
    for i in range(6):
        m.box('white', -11.5 - .3 * (6 - i), 11.5 + .3 * (6 - i), -20.5 + .7 * i, -13, Q, Q + .46 * (i + 1))
    for s in (-1, 1):
        for y in (-13, 26):
            m.lathe('white', [(1.1, top), (.6, top + 1.4), (1.1, top + 2.6), (.4, top + 3.8), (0, top + 5)], 10, at=(s * 20, y))
    # 시계탑 — 네 층으로 좁아진다
    c = (-80, -12)
    z = Q
    m.box('white', c[0] - 4.6, c[0] + 4.6, c[1] - 4.6, c[1] + 4.6, z, z + 1.2)
    z += 1.2
    for w, h, kind in ((3.7, 7.6, 'door'), (3.0, 6.6, 'arch'), (2.5, 5.2, 'clock'), (1.9, 3.6, 'arch')):
        m.box('white', c[0] - w, c[0] + w, c[1] - w, c[1] + w, z, z + h)
        for k in range(4):
            G = face(k, w, w, *c)
            m.plate('cream', G, -w - .3, w + .3, z + h - .7, z + h, -.2, .7)
            if kind == 'clock':
                dial = lambda r, d: [G(r * math.cos(2 * math.pi * i / 20), z + 2.3 + r * math.sin(2 * math.pi * i / 20), d) for i in range(20)]
                m.loft('trim', [dial(1.7, 0), dial(1.7, .25), dial(1.35, .3)])
                m.loft('glass', [dial(1.35, .2), dial(1.3, .26)], (False, True))
                m.beam('frame', G(0, z + 2.3, .34), G(0, z + 3.4, .34), .14, .08)
                m.beam('frame', G(0, z + 2.3, .34), G(.7, z + 2.0, .34), .14, .08)
            else:
                rounded(m, 'cream', G, 0, z + .5, w * .95, h * .76, .1)
                rounded(m, 'deck' if kind == 'door' else 'glass', G, 0, z + .5, w * .7, h * .66, .18)
        for sx in (-1, 1):
            for sy in (-1, 1):
                pillar(m, 'white', c[0] + sx * (w + .15), c[1] + sy * (w + .15), z, z + h - .7, .3, 8, 'trim')
                m.lathe('trim', [(.3, z + h), (.16, z + h + .5), (.3, z + h + .9), (0, z + h + 1.5)], 6, at=(c[0] + sx * (w + .1), c[1] + sy * (w + .1)))
        z += h
    m.lathe('roof', [(2.2, z), (2.0, z + .9), (1.0, z + 1.9), (.3, z + 2.3)], 12, at=c)
    m.lathe('trim', [(.3, z + 2.2), (.4, z + 2.8), (.1, z + 3.2), (0, z + 5)], 8, at=c)
    # 뒤뜰 — 백조 분수 · 꽃밭 · 술탄의 문과 담
    f = (0, 48)
    m.lathe('white', [(8, Q), (8, Q + .8), (7.4, Q + .8), (7.4, Q + .4)], 40, at=f)
    m.lathe('water', [(7.4, Q + .5), (0, Q + .5)], 40, at=f)
    m.lathe('white', [(1.2, Q + .4), (.7, Q + 1.2), (.6, Q + 2.0), (2.4, Q + 2.6), (2.4, Q + 2.9), (.5, Q + 2.8), (.4, Q + 4), (1.2, Q + 4.4), (0, Q + 4.4)], 16, at=f)
    m.lathe('glass', [(.16, Q + 4.4), (.1, Q + 6), (0, Q + 6.4)], 6, at=f)
    for i in range(6):
        t = math.pi * i / 3
        x, y = f[0] + 5 * math.cos(t), f[1] + 5 * math.sin(t)
        m.blob('white', (x, y, Q + .9), (.8, .5, .45), 9, 6)
        m.tube('white', [(x + .6 * math.cos(t), y + .6 * math.sin(t), Q + 1.0), (x + .95 * math.cos(t), y + .95 * math.sin(t), Q + 1.7), (x + .7 * math.cos(t), y + .7 * math.sin(t), Q + 2.1), (x + 1.1 * math.cos(t), y + 1.1 * math.sin(t), Q + 2.0)], [.17, .14, .16, .05], 6)
    m.box('cream', -2.6, 2.6, 56, 76, Q, Q + .12)
    m.box('cream', -60, 60, 28, 31, Q, Q + .12)
    m.box('cream', -2.6, 2.6, 27, 40, Q, Q + .12)
    for s in (-1, 1):
        for x in (12, 26, 40):
            m.box('leaf', *sorted((s * x, s * (x + 10))), 34, 44, Q, Q + .8)
            m.box('rose' if x != 26 else 'red', *sorted((s * (x + 1), s * (x + 9))), 35, 43, Q + .3, Q + 1.0)
            m.box('grass', *sorted((s * (x + 3), s * (x + 7))), 37, 41, Q + .3, Q + 1.1)
        for x, y in ((14, 52), (24, 55), (34, 52), (46, 52), (56, 40), (66, 34), (74, 24), (60, 52), (30, 64), (18, 68), (44, 62), (80, 4), (84, 14)):
            if s < 0 and y < 10 or math.hypot(x, y) > R - 4:
                continue
            tree(m, s * x, y, 9 + x % 4, 3, Q)
        w0, w1 = 6.2, math.sqrt(R * R - 77.5 ** 2) - 2
        m.box('white', *sorted((s * w0, s * w1)), 75.4, 76.6, Q, Q + 5.4)
        m.box('cream', *sorted((s * w0, s * w1)), 75, 77, Q + 5.2, Q + 5.8)
    gate(0, 76, 1, Q, 1.0)
    for x, y in ((-34, -52), (40, -60), (12, -70)):   # 물길의 배
        hull = lambda g, z: [(x + px * g, y + py * g, z) for px, py in ((-7, -1.4), (4, -1.7), (8, 0), (4, 1.7), (-7, 1.4))]
        m.loft('deck', [hull(.8, -.1), hull(1, 1.3)], (False, True))
        m.box('red', x - 5, x + 1, y - 1.2, y + 1.2, 1.3, 1.6)
        for px in (-4.6, .6):
            for py in (-1, 1):
                m.beam('trim', (x + px, y + py, 1.3), (x + px, y + py, 3.4), .12)
        m.box('cream', x - 5.2, x + 1.2, y - 1.4, y + 1.4, 3.4, 3.7)
    return m


def grandcentral():
    """그랜드 센트럴 터미널 — 1913년, 42번가 앞면의 큰 아치 창 셋과 짝 기둥, 꼭대기 머큐리 조각과 시계(https://en.wikipedia.org/wiki/Grand_Central_Terminal).
    둘레를 도는 파크 애비뉴 고가까지. 뒤로 긴 몸은 줄였고 크기는 어림. 조각은 단순하게."""
    m = Mesh()
    ground(m, 82, -8, 0, 'stone', rim=.95)
    m.box('cream', -58, 58, -28, 58, 0, .3)
    DK = 9.0
    # 땅 층 — 가게
    m.box('cream', -44, 44, -14, 48, 0, DK)
    for k in range(4):
        G, w = face(k, 44, 31, 0, 17), 31 if k % 2 == 0 else 44
        n = 11 if k % 2 == 0 else 15
        b = 2 * w / n
        m.plate('white', G, -w, w, DK - .9, DK, 0, .5)
        for i in range(n):
            u = -w + b * (i + .5)
            m.pane('glass', G, u, .4, b * .7, 4.2, .1, 0)
            m.plate('deck', G, u - b * .4, u + b * .4, 4.8, 5.2, 0, 1.8)
            m.pane('glass', G, u, 5.8, b * .56, 1.9, .1, 0)
            m.plate('white', G, u - b / 2 - .3, u - b / 2 + .3, 0, DK - .9, 0, .3)
    # 고가 — 앞과 옆을 도는 찻길, 가운데로 건너오는 다리
    m.box('stone', -56, 56, -27, -14, DK - 1.4, DK - .2)
    m.box('steel', -55, 55, -26, -16, DK - .2, DK)
    for s in (-1, 1):
        m.box('stone', *sorted((s * 44, s * 56)), -14, 52, DK - 1.4, DK - .2)
        m.box('steel', *sorted((s * 46, s * 55)), -16, 52, DK - .2, DK)
        S = lambda u, v, d, s=s: (s * (56 + d), u, v)
        parapet(m, 'white', S, -27, 52, DK - .2, 1.3, 1.3, -.3)
        for y in np.arange(-24, 52, 9):
            m.box('cream', *sorted((s * 53.6, s * 55.4)), y, y + 1.8, 0, DK - 1.4)
        P = lambda u, v, d: (u, -27 - d, v)
        parapet(m, 'white', P, *sorted((s * 8, s * 56)), DK - .2, 1.3, 1.3, -.3)
        for x in np.arange(12, 56, 10.4):
            m.box('cream', *sorted((s * x, s * (x + 1.8))), -26.6, -24.8, 0, DK - 1.4)
    for i in range(24):   # 다리 — 쇠 아치
        y0, y1 = -27 - 40 * i / 24, -27 - 40 * (i + 1) / 24
        top = lambda y: DK - .2 - max(0, (-y - 58)) * .22
        low = lambda y: 1.2 + 6.0 * math.sqrt(max(0, 1 - ((-y - 42) / 15.2) ** 2)) if 27 < -y < 57 else 0
        for s in (-1, 1):
            q = ((s * 7.6, y0, low(y0)), (s * 7.6, y1, low(y1)), (s * 7.6, y1, top(y1)), (s * 7.6, y0, top(y0)))
            m.quad('patina', *(q if s < 0 else q[::-1]))
            m.beam('trim', (s * 7.7, y0, low(y0) + .25), (s * 7.7, y1, low(y1) + .25), .4, .5)
            m.beam('white', (s * 7.6, y0, top(y0) + 1.1), (s * 7.6, y1, top(y1) + 1.1), .4, .3)
            m.beam('white', (s * 7.6, y0, top(y0)), (s * 7.6, y0, top(y0) + 1.1), .3)
        m.quad('steel', (-7.6, y1, top(y1)), (7.6, y1, top(y1)), (7.6, y0, top(y0)), (-7.6, y0, top(y0)))
        m.quad('stone', (-7.6, y0, low(y0)), (7.6, y0, low(y0)), (7.6, y1, low(y1)), (-7.6, y1, low(y1)))
        if i % 2 == 0:
            m.quad('trim', (-.15, y1, top(y1) + .05), (.15, y1, top(y1) + .05), (.15, y0, top(y0) + .05), (-.15, y0, top(y0) + .05))
    # 윗몸
    Y, T = -14.0, 30.0
    m.box('cream', -30, 30, Y + 3, 46, DK, T)
    F = lambda u, v, d: (u, Y - d, v)
    for c in (-17.6, 0, 17.6):   # 큰 아치 창
        G = lambda u, v, d, c=c: F(c + u, v, d)
        m.arched('cream', G, 17.61, 19.2, 10.2, 16.8, 3, 18, None, DK)
        rounded(m, 'glass', G, 0, DK, 10.4, 16.9, -2.6, 12)
        for u in np.linspace(-5.1, 5.1, 7)[1:-1]:
            m.beam('patina', G(u, DK, -2.5), G(u, DK + 11.7 + math.sqrt(5.1 ** 2 - u * u), -2.5), .3)
        for z in (3, 6, 9, 11.7):
            m.beam('patina', G(-5.1, DK + z, -2.5), G(5.1, DK + z, -2.5), .3)
        q = lambda a, r: G(-r * math.cos(math.pi * a / 18), DK + 11.7 + r * math.sin(math.pi * a / 18), .12)
        for a in range(18):
            m.quad('white', q(a, 5.1), q(a + 1, 5.1), q(a + 1, 5.9), q(a, 5.9))
        m.blob('white', G(0, DK + 17.4, .5), (.9, .6, 1.2), 10, 6)
    for u in (-26.4, -8.8, 8.8, 26.4):   # 짝 기둥
        for e in (-1.35, 1.35):
            pillar(m, 'white', u + e, Y - 1.1, DK + 1.4, DK + 18.6, .95, 16)
        m.box('white', u - 2.9, u + 2.9, Y - 2.5, Y, DK, DK + 1.4)
        m.box('white', u - 2.9, u + 2.9, Y - 2.5, Y, DK + 18.6, DK + 19.4)
    m.box('white', -31, 31, Y - 2.4, Y + 3, DK + 19.2, T)
    m.box('white', -31.8, 31.8, Y - 3.2, Y + 3, T, T + 1.2)
    for i in range(41):
        m.box('white', -30.6 + 1.5 * i, -29.9 + 1.5 * i, Y - 3.0, Y - 2.4, T - .7, T)
    m.box('cream', -24, 24, Y - 1.6, Y + 4, T + 1.2, T + 4.4)
    m.plate('white', F, -24.4, 24.4, T + 4.0, T + 4.6, -4, 2.0)
    for i in range(16):   # 이름 새긴 자리 — 글자 없이 홈만
        m.plate('frame', F, -12 + 1.55 * i, -11.1 + 1.55 * i, DK + 20.0, DK + 20.7, 2.3, 2.46)
    for s in (-1, 1):   # 옆 날개
        m.box('cream', *sorted((s * 30, s * 43)), -11, 46, DK, 27)
        G = face(0 if s > 0 else 2, 6.5, 28.5, s * 36.5, 17.5)
        bays(m, G, 28.5, DK, ((7.5, 'sq'), (6.5, 'sq'), (4, 'small')), 11)
        for k in (1, 3):
            G = face(k, 6.5, 28.5, s * 36.5, 17.5)
            bays(m, G, 6.5, DK, ((7.5, 'sq'), (6.5, 'sq'), (4, 'small')), 3)
        m.box('white', *sorted((s * 29.6, s * 43.6)), -11.6, 46.6, 27, 27.9)
        m.box('stone', *sorted((s * 31, s * 42)), -10, 45, 27.9, 28.4)
        G = face(0 if s > 0 else 2, 37, 12, 0, 17)   # 큰 홀 옆 창
        m.box('cream', *sorted((s * 29, s * 37)), 4, 30, 27, 38)
        for c in (-7.8, 0, 7.8):
            rounded(m, 'white', G, c, 28.6, 5.4, 8.6, .12)
            rounded(m, 'glass', G, c, 28.8, 4.4, 7.8, .22)
    m.box('cream', -30, 30, 3, 31, T, 38)   # 큰 홀 지붕 — 청록
    m.box('white', -38, 38, 2.4, 31.6, 38, 39)
    e0, e1 = [(-37.6, 2.8, 39), (37.6, 2.8, 39), (37.6, 31.2, 39), (-37.6, 31.2, 39)], [(-25, 15.6, 46), (25, 15.6, 46), (25, 18.4, 46), (-25, 18.4, 46)]
    m.loft('patina', [e0, e1], (False, True))
    for i in range(24):
        x = -36 + 72 * i / 23
        for s, y0 in ((-1, 2.8), (1, 31.2)):
            f = min(1, (37.6 - abs(x)) / 12.6)
            m.beam('mint', (x, y0, 39.1), (x if f >= 1 else x, y0 + (17 + s * 1.4 - y0) * f, 39.1 + 7 * f), .3, .3)
    m.box('trim', -25, 25, 16.6, 17.4, 46, 46.6)
    m.box('roof', -29, 29, 33, 45, T, T + 1.2)
    # 꼭대기 — 시계와 머큐리, 양옆에 기댄 두 사람
    y, z = Y + .6, T + 4.6
    m.box('white', -9.5, 9.5, y - 2, y + 2, z, z + 1.4)
    m.box('white', -3.6, 3.6, y - 1.6, y + 1.8, z + 1.4, z + 6.4)
    disc = lambda r, d, n=28: [(r * math.cos(2 * math.pi * i / n), y - 1.6 - d, z + 4.0 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    m.loft('trim', [disc(2.7, 0), disc(2.7, .6), disc(2.1, .7)])
    m.loft('glass', [disc(2.1, .45), disc(2.05, .55)], (False, True))
    for i in range(12):
        t = math.pi * i / 6
        m.beam('frame', (1.6 * math.cos(t), y - 2.2, z + 4 + 1.6 * math.sin(t)), (1.95 * math.cos(t), y - 2.2, z + 4 + 1.95 * math.sin(t)), .16, .1)
    m.beam('frame', (0, y - 2.25, z + 4), (0, y - 2.25, z + 5.6), .2, .1)
    m.beam('frame', (0, y - 2.25, z + 4), (1.0, y - 2.25, z + 3.6), .2, .1)
    figure(m, 'white', 0, y, z + 6.2, 8.4)   # 머큐리
    m.lathe('trim', [(1.0, z + 14.2), (.75, z + 14.6), (.5, z + 15.1), (0, z + 15.3)], 12, at=(0, y))
    for e in (-1, 1):
        m.loft('trim', [[(e * (.6 + .9 * f), y + a * .1, z + 14.5 + .6 * f + q * (.35 - .25 * f)) for a, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::e] for f in (0, 1)], (True, True))
        m.tube('white', [(e * 1.3, y, z + 12.2), (e * 2.4, y - .3, z + 11.2), (e * 3.0, y - .8, z + (12.4 if e > 0 else 10))], [.5, .42, .28], 8)
        m.loft('white', [[(e * (1.0 + 3.6 * f), y + 1.0 + a * .3, z + 8.6 + 2.6 * f + q * (2.6 - 1.4 * f)) for a, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::e] for f in (0, .5, 1)], (True, True))   # 뒤에 편 독수리 날개
        m.tube('white', [(e * 4.0, y, z + 4.6), (e * 5.0, y - .3, z + 3.6), (e * 6.4, y - .5, z + 2.6), (e * 7.8, y - .7, z + 2.9), (e * 9.2, y - .7, z + 1.8)], [.7, 1.1, 1.0, .75, .4], 10)
        m.blob('white', (e * 3.9, y - .3, z + 5.9), (.62, .62, .75), 10, 6)
        m.tube('white', [(e * 4.6, y - .5, z + 4.4), (e * 5.6, y - 1.2, z + 3.6), (e * 6.3, y - 1.4, z + 3.4)], [.36, .32, .24], 7)
    # 밴더빌트 동상 · 가로등 · 노란 택시
    m.box('white', -1.6, 1.6, -18.2, -15.8, DK, DK + 2.6)
    figure(m, 'patina', 0, -17, DK + 2.6, 3.8)
    for s in (-1, 1):
        for x in (13, 26, 39, 52):
            lamp(m, s * x, -26, 4.4, DK)
        for x in (18, 34, 50):
            lamp(m, s * x, -36, 5)
    def taxi(x, y, z, along, mat='trim'):
        B = lambda a0, a1, b, z0, z1, mt: m.box(mt, *((x + a0, x + a1, y - b, y + b) if along else (x - b, x + b, y + a0, y + a1)), z0, z1)
        B(-2.4, 2.4, .95, z + .35, z + 1.05, mat)
        B(-1.3, 1.3, .85, z + 1.05, z + 1.7, 'glass')
        B(-1.2, 1.2, .8, z + 1.7, z + 1.85, mat)
    for x, y, al, mt in ((-40, -41, 1, 'trim'), (-28, -45, 1, 'red'), (-16, -41, 1, 'trim'), (18, -45, 1, 'trim'), (31, -41, 1, 'sky'), (46, -45, 1, 'trim')):
        taxi(x, y, 0, al, mt)
    for x, y, al, mt in ((-3.6, -36, 0, 'trim'), (3.6, -48, 0, 'sky'), (-22, -21, 1, 'trim'), (30, -21, 1, 'trim'), (50, 8, 0, 'trim'), (-50, 24, 0, 'red')):
        taxi(x, y, DK, al, mt)
    for i in range(24):   # 42번가 줄
        x = -60 + 5 * i
        if math.hypot(x + 2.4, 43.2) < 76 and abs(x + 1) > 9:
            m.box('white', x, x + 2.4, -43.2, -42.9, 0, .05)
    for s in (-1, 1):
        for i in range(7):
            m.box('white', s * 13 + 1.1 * i - 3.6, s * 13 + 1.1 * i - 3.0, -49, -30, 0, .05)
    m.box('cream', -46, 46, -62, -51, 0, .3)
    for s in (-1, 1):
        for x in (16, 25, 34):
            tree(m, s * x, -56, 7, 2.3)
    return m


def postalpalace():
    """멕시코시티 우체국 궁전 — 1907년, 모서리를 깎아 문을 낸 흰 돌 궁전, 층마다 다른 창(https://en.wikipedia.org/wiki/Palacio_de_Correos_de_M%C3%A9xico).
    모서리가 앞을 보게 놓았다. 한 변 · 층 높이는 어림."""
    m = Mesh()
    ground(m, 56, -6, 0, 'stone', rim=.95)
    k = math.sqrt(.5)
    L, c = 47.0, 6.4
    A, B = (-c, -35.0), (c, -35.0)
    C, Dd = (c + L * k, -35 + L * k), (-c - L * k, -35 + L * k)
    top_ = (0, C[1] + C[0])
    E1, E2 = (C[0] - 34 * k, C[1] + 34 * k), (Dd[0] + 34 * k, Dd[1] + 34 * k)
    plan = [A, B, C, E1, E2, Dd]
    mid = np.mean(np.array(plan), axis=0)
    grow = lambda g: [tuple(np.array(p) + (np.array(p) - mid) / np.linalg.norm(np.array(p) - mid) * g) for p in plan]
    m.frustum('wall', grow(4.4), grow(4.4), 0, .35)   # 보도
    FL = ((6.6, 'g'), (4.0, 'mez'), (5.6, 'ogee'), (5.0, 'twin'), (3.6, 'log'))
    TOP = sum(f[0] for f in FL)
    m.frustum('white', plan, plan, 0, TOP)
    for a, b in zip(plan, plan[1:] + plan[:1]):
        F, w = wall(a, b)
        corner = a == A
        n = 3 if corner else max(3, int(round(2 * w / 4.3)))
        bw = 2 * w / n
        z = 0
        for h, kind in FL:
            m.plate('cream', F, -w - .1, w + .1, z + h - .45, z + h, 0, .5 if kind != 'log' else .9)
            m.plate('cream', F, -w, w, z + h - .8, z + h - .6, 0, .25)
            for i in range(n):
                u = -w + bw * (i + .5)
                if kind == 'g':
                    rounded(m, 'cream', F, u, 0, bw * .74, h - 1.0, .12, 8)
                    rounded(m, 'deck' if (i % 3 == 1 or corner) else 'trim', F, u, 0, bw * .58, h - 1.5, .2, 8)
                    rounded(m, 'glass', F, u, .9, bw * .46, h - 2.8, .27, 8)
                elif kind == 'mez':
                    m.plate('cream', F, u - bw * .34, u + bw * .34, z + .6, z + 2.9, 0, .14)
                    for e in (-1, 1):
                        m.pane('glass', F, u + e * bw * .15, z + .8, bw * .24, 1.8, .22, 0)
                elif kind == 'ogee':   # 뾰족한 이사벨 아치
                    m.pane('cream', F, u, z + .3, bw * .72, 4.5, .12, .7)
                    m.pane('trim', F, u, z + .4, bw * .54, 3.7, .2, .55)
                    for e in (-1, 1):
                        rounded(m, 'glass', F, u + e * bw * .125, z + .5, bw * .2, 2.7, .27, 4)
                    m.lathe('cream', [(0, z + 4.3), (.26, z + 4.6), (0, z + 5.1)], 6, at=F(u, 0, .3)[:2])
                    parapet(m, 'cream', F, u - bw * .36, u + bw * .36, z + .02, .8, .4, .5)
                    m.plate('cream', F, u - bw * .38, u + bw * .38, z - .15, z + .06, 0, .7)
                elif kind == 'twin':
                    for e in (-1, 1):
                        rounded(m, 'cream', F, u + e * bw * .19, z + .5, bw * .36, 3.5, .12)
                        rounded(m, 'glass', F, u + e * bw * .19, z + .7, bw * .24, 3.0, .2)
                    m.lathe('trim', [(0, z + 3.7), (.3, z + 4.0), (0, z + 4.3)], 6, at=F(u, 0, .1)[:2])
                else:   # 맨 위 작은 아치 줄
                    for e in (-1, 0, 1):
                        rounded(m, 'cream', F, u + e * bw * .32, z + .3, bw * .28, 2.6, .1, 4)
                        rounded(m, 'deck', F, u + e * bw * .32, z + .3, bw * .19, 2.2, .18, 4)
            for i in range(n + 1):   # 가는 붙임기둥
                u = -w + bw * i
                m.plate('cream', F, u - .16, u + .16, z, z + h - .8, 0, .36)
            z += h
        # 레이스 같은 돌 난간
        m.plate('cream', F, -w, w, TOP, TOP + .3, -.4, .5)
        N = max(6, int(round(2 * w / 1.05)))
        for i in range(N):
            u0, u1 = -w + 2 * w * i / N, -w + 2 * w * (i + 1) / N
            um = (u0 + u1) / 2
            m.beam('white', F(u0, TOP + .3, .1), F(um, TOP + 1.7, .1), .16, .2)
            m.beam('white', F(um, TOP + 1.7, .1), F(u1, TOP + .3, .1), .16, .2)
            m.beam('white', F(u0, TOP + 1.0, .1), F(u1, TOP + 1.0, .1), .12, .18)
            if i % 4 == 0:
                m.lathe('white', [(.24, TOP + .3), (.2, TOP + 1.9), (.36, TOP + 2.1), (.12, TOP + 2.8), (0, TOP + 3.6)], 6, at=F(u0, 0, .1)[:2])
            else:
                m.lathe('white', [(.12, TOP + 1.5), (.2, TOP + 1.8), (0, TOP + 2.3)], 4, at=F(um, 0, .1)[:2])
    # 깎은 모서리 — 문 위 쇠 차양, 시계, 돌 왕관
    F, w = wall(A, B)
    for i in range(12):
        u0, u1 = -5.4 + .9 * i, -4.5 + .9 * i
        d = lambda u: 4.6 * math.sqrt(max(0, 1 - (u / 6.4) ** 2))
        m.quad('glass', F(u0, 6.9, .3), F(u0, 6.1, d(u0)), F(u1, 6.1, d(u1)), F(u1, 6.9, .3))
        m.quad('trim', F(u0, 6.8, .3), F(u1, 6.8, .3), F(u1, 6.0, d(u1)), F(u0, 6.0, d(u0)))
        m.beam('frame', F(u0, 6.95, .3), F(u0, 6.15, d(u0)), .14)
        m.beam('frame', F(u0, 6.1, d(u0)), F(u1, 6.1, d(u1)), .16, .5)
        m.lathe('frame', [(0, 5.3), (.16, 5.6), (0, 5.9)], 5, at=F(u0, 0, d(u0))[:2])
    for u in (-4.2, 4.2):
        m.beam('frame', F(u, 10.2, .2), F(u, 6.4, 2.8), .12)
    for u in (-w, w):   # 모서리 둥근 기둥과 첨탑
        p = F(u, 0, 0)[:2]
        m.lathe('cream', [(.8, 0), (.8, TOP)], 10, at=p)
        for z in (6.6, 10.6, 16.2, 21.2, TOP):
            m.lathe('white', [(.8, z - .5), (1.1, z - .3), (1.1, z + .2), (.8, z + .3)], 10, at=p)
        m.lathe('white', [(.9, TOP), (.8, TOP + 3.4), (1.15, TOP + 3.6), (1.0, TOP + 4.2), (.4, TOP + 5.6), (.5, TOP + 5.9), (0, TOP + 8)], 10, at=p)
    m.plate('white', F, -5.4, 5.4, TOP + .2, TOP + 4.6, -1.4, .2)
    m.plate('cream', F, -5.6, 5.6, TOP + 4.4, TOP + 5.0, -1.6, .5)
    arc = [F(-4.2 * math.cos(math.pi * i / 12), TOP + 5.0 + 3.2 * math.sin(math.pi * i / 12), .1) for i in range(13)]
    back = [F(-4.2 * math.cos(math.pi * i / 12), TOP + 5.0 + 3.2 * math.sin(math.pi * i / 12), -1.4) for i in range(13)]
    for i in range(0, 12, 2):
        m.quad('white', F(0, TOP + 5, .1), arc[i + 2], arc[i + 1], arc[i])
        m.quad('white', F(0, TOP + 5, -1.4), back[i], back[i + 1], back[i + 2])
    for i in range(12):
        m.quad('white', arc[i], arc[i + 1], back[i + 1], back[i])
        m.lathe('white', [(.2, arc[i][2] - .1), (.28, arc[i][2] + .4), (0, arc[i][2] + 1.1)], 5, at=arc[i][:2])
    disc = lambda r, d: [F(r * math.cos(2 * math.pi * i / 24), TOP + 3.0 + r * math.sin(2 * math.pi * i / 24), d) for i in range(24)]
    m.loft('trim', [disc(1.9, .15), disc(1.9, .5), disc(1.5, .55)])
    m.loft('glass', [disc(1.5, .4), disc(1.45, .45)], (False, True))
    m.beam('frame', F(0, TOP + 3, .6), F(0, TOP + 4.1, .6), .15, .08)
    m.beam('frame', F(0, TOP + 3, .6), F(-.75, TOP + 3.4, .6), .15, .08)
    m.lathe('frame', [(.16, TOP + 8), (.1, TOP + 16), (0, TOP + 16.4)], 7, at=F(0, 0, -.7)[:2])
    x, y, _ = F(0, 0, -.7)
    for i in range(6):   # 깃발
        x0, x1 = x + .1 + .9 * i, x + 1.0 + .9 * i
        y0, y1 = y + .3 * math.sin(i * 1.1), y + .3 * math.sin((i + 1) * 1.1)
        mat = 'patina' if i < 2 else 'white' if i < 4 else 'red'
        m.quad(mat, (x0, y0, TOP + 12.8), (x1, y1, TOP + 12.8), (x1, y1, TOP + 16), (x0, y0, TOP + 16))
        m.quad(mat, (x1, y1, TOP + 12.8), (x0, y0, TOP + 12.8), (x0, y0, TOP + 16), (x1, y1, TOP + 16))
    # 지붕 — 안뜰 유리 천장
    inn = lambda g, z: [(*(np.array(p) + (mid - np.array(p)) * g), z) for p in plan]
    m.loft('stone', [inn(.03, TOP + .4), inn(.36, TOP + .45)])
    m.loft('cream', [inn(.36, TOP + .4), inn(.36, TOP + 1.8), inn(.4, TOP + 1.8)])
    m.loft('sky', [inn(.4, TOP + 1.8), inn(.92, TOP + 5.2)], (False, True))
    for p, q in zip(inn(.4, TOP + 1.85), inn(.92, TOP + 5.25)):
        m.beam('trim', p, q, .3)
    ra, rb = inn(.4, TOP + 1.85), inn(.92, TOP + 5.25)
    for i in range(6):
        for f in (.25, .5, .75):
            a, b = (np.array(ra[i]) * (1 - f) + np.array(ra[(i + 1) % 6]) * f), (np.array(rb[i]) * (1 - f) + np.array(rb[(i + 1) % 6]) * f)
            m.beam('trim', a, b, .16)
    # 거리 — 가로등 · 자카란다 · 우체통 · 자동차
    out = grow(3.2)
    for i in (1, 5):
        a, b = np.array(out[i if i == 1 else 5]), np.array(out[2 if i == 1 else 0])
        for j, t in enumerate(np.linspace(.12, .92, 7)):
            p = a + (b - a) * t
            lamp(m, *p, 4.8) if j % 2 == 0 else tree(m, *p, 6.4, 2.0, 0, 'rose')
    for x in (-7.8, 7.8):
        m.lathe('red', [(.45, .3), (.45, 1.7), (.55, 1.75), (.4, 2.1), (0, 2.3)], 10, at=(x, -39))
    d1, d2 = np.array([k, k]), np.array([-k, k])
    for base, d, ts, mats in ((np.array([15.0, -39.0]), d1, (2, 13, 26), ('red', 'cream', 'sky')), (np.array([-15.0, -39.0]), d2, (6, 18, 29), ('mint', 'trim', 'rose'))):
        s_ = np.array([d[1], -d[0]])
        for t, mt in zip(ts, mats):
            p = base + d * t
            if np.linalg.norm(p) > 48:
                continue
            for a, wd, z0, z1, mm in ((2.3, .95, .35, 1.0, mt), (1.2, .85, 1.0, 1.65, 'glass'), (1.1, .8, 1.65, 1.8, mt)):
                r = [tuple(p + d * x + s_ * y) for x, y in ((-a, -wd), (a, -wd), (a, wd), (-a, wd))]
                r = ccw(r)
                m.frustum(mm, r, r, z0, z1)
    for i in range(8):   # 건널목
        m.box('white', -4.4 + 1.2 * i, -3.8 + 1.2 * i, -48, -41.5, 0, .05)
    return m


def swept(m, tile, outer, inner, z0, z1, lift=1.0, under='mint', ridge='trim', steps=5, cut=6, drop=.5):
    """끝이 들리는 휜 지붕 — 모난 처마 고리(outer)에서 꼭대기 고리(inner)로. 두 고리는 꼭짓점 수가 같다"""
    n = len(outer)
    O, I = np.array(outer, float), np.array(inner, float)
    def ring(s, dz=0.0):
        out = []
        for i in range(n):
            a, b = O[i] + (I[i] - O[i]) * s, O[(i + 1) % n] + (I[(i + 1) % n] - O[(i + 1) % n]) * s
            for j in range(cut):
                t = j / cut
                c = abs(2 * t - 1) ** 3 * (1 - s) ** 2
                out.append((*(a + (b - a) * t), z0 + (z1 - z0) * (.45 * s + .55 * s * s) + lift * c + dz))
        return out
    m.loft(tile, [ring(s) for s in np.linspace(0, 1, steps)], (False, True))
    m.loft('trim', [ring(0, -drop), ring(0)])
    low = [((x + (cx - x) * .3), (y + (cy - y) * .3), z0 + .2) for (x, y, _), (cx, cy) in zip(ring(0), [tuple(O.mean(axis=0))] * (n * cut))]
    m.loft(under, [low, ring(0, -drop)])
    for i in range(n):   # 추녀마루
        pts = [np.array(ring(s, .18)[i * cut]) for s in np.linspace(0, 1, steps)]
        for p, q in zip(pts, pts[1:]):
            m.beam(ridge, p, q, .45, .5, caps=True)


def rect(x0, x1, y0, y1, g=0.0):
    return [(x0 - g, y0 - g), (x1 + g, y0 - g), (x1 + g, y1 + g), (x0 - g, y1 + g)]


def disc(F, u, v, r, d, n=20):
    """벽에 붙은 둥근 고리의 점들"""
    return [F(u + r * math.cos(2 * math.pi * i / n), v + r * math.sin(2 * math.pi * i / n), d) for i in range(n)]


def flag(m, x, y, z0, z1, w, mats=('patina', 'white', 'red'), wave=.5, n=9):
    """바람에 날리는 깃발 — 세로 세 띠"""
    P = lambda t, z: (x + w * t, y + wave * math.sin(t * 7) * (.3 + t), z - w * .06 * t)
    for i in range(n):
        a, b, mat = i / n, (i + 1) / n, mats[int(i / n * len(mats))]
        m.quad(mat, P(a, z0), P(b, z0), P(b, z1), P(a, z1))
        m.quad(mat, P(b, z0), P(a, z0), P(a, z1), P(b, z1))


def palaumusica():
    """카탈루냐 음악당 — 1908년, 붉은 벽돌과 꽃 타일 기둥, 모서리 뱃머리 조각, 색유리 천장(https://en.wikipedia.org/wiki/Palau_de_la_M%C3%BAsica_Catalana).
    모서리가 앞을 보게 놓았다. 색유리 천장은 지붕 위로 드러내 보인다. 크기 · 층 높이는 어림."""
    m = Mesh()
    ground(m, 40, -4.6, 0, 'stone', rim=.95)
    k = math.sqrt(.5)
    LA, LB, c = 24.0, 34.0, 3.4   # 왼쪽(정면) · 오른쪽(옆면) 길이
    A, B = (-c, -25.0), (c, -25.0)
    C, D = (c + LB * k, -25 + LB * k), (-c - LA * k, -25 + LA * k)
    E = (C[0] - LA * k, C[1] + LA * k)
    G_ = (D[0] + LB * k, D[1] + LB * k)
    plan = [A, B, C, ((E[0] + G_[0]) / 2, (E[1] + G_[1]) / 2), D]
    mid = np.mean(np.array(plan), axis=0)
    out = lambda g: [tuple(np.array(p) + (np.array(p) - mid) / np.linalg.norm(np.array(p) - mid) * g) for p in plan]
    m.frustum('cream', out(3), out(3), 0, .25)
    H = 21.0
    m.frustum('red', plan, plan, 0, H)
    tint = ('sky', 'rose', 'mint', 'cream', 'trim')
    def mosaic(x, y, z0, z1, r, seed, crown=True):
        """꽃 타일 기둥 — 기둥마다 다른 조각 무늬, 위엔 촛대"""
        zs = np.linspace(z0 + .7, z1 - .8, 7 if crown else 4)
        m.lathe('cream', [(r * 1.7, z0), (r * 1.1, z0 + .7)], 8, at=(x, y))
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            m.lathe(tint[(i + seed) % 5], [(r, a), (r, b - .12)], 8, at=(x, y))
            m.lathe('white', [(r * 1.08, b - .12), (r * 1.08, b)], 8, at=(x, y))
            for j in range(4 if crown else 0):
                t = math.pi * j / 2 + i
                c_, s_ = math.cos(t), math.sin(t)
                q = lambda u, v: (x + (r + .02) * c_ - u * s_, y + (r + .02) * s_ + u * c_, (a + b) / 2 + v)
                m.quad(tint[(i + seed + 2) % 5], q(0, -.24), q(.13, 0), q(0, .24), q(-.13, 0))
        m.lathe('trim', [(r, z1 - .8), (r * 1.9, z1 - .2), (r * 1.9, z1)], 8, at=(x, y))
        if crown:
            for j in range(4):
                t = math.pi * j / 2 + .785
                m.beam('trim', (x + r * 1.3 * math.cos(t), y + r * 1.3 * math.sin(t), z1), (x + r * 2.1 * math.cos(t), y + r * 2.1 * math.sin(t), z1 + .7), .1)
                m.blob('glass', (x + r * 2.1 * math.cos(t), y + r * 2.1 * math.sin(t), z1 + .9), (.17, .17, .22), 5, 3)
    sides = [(B, C, 7), (D, A, 5)]
    for a, b, n in sides:
        F, w = wall(a, b)
        bw = 2 * w / n
        for z in np.arange(.9, H, 2.0):   # 벽돌 켜
            m.plate('rose', F, -w, w, z, z + .12, 0, .05)
        for z, mt in ((7.0, 'cream'), (15.6, 'cream'), (H - .5, 'cream')):
            m.plate(mt, F, -w, w, z, z + .5, 0, .45)
        for i in range(n):
            u = -w + bw * (i + .5)
            # 땅 층 — 굵은 아치
            rounded(m, 'cream', F, u, 0, bw * .82, 6.2, .14, 10)
            rounded(m, 'deck', F, u, 0, bw * .64, 5.4, .24, 10)
            rounded(m, 'glass', F, u, .9, bw * .48, 4.0, .32, 10)
            for t in np.linspace(.2, math.pi - .2, 9):   # 아치의 돌 줄무늬
                r0, r1, zc = bw * .33, bw * .42, 6.2 - bw * .41
                m.beam('red', F(u + r0 * math.cos(t), zc + r0 * math.sin(t), .2), F(u + r1 * math.cos(t), zc + r1 * math.sin(t), .2), .22, .12)
            # 가운데 층 — 발코니와 짝 모자이크 기둥, 색유리
            m.plate('white', F, u - bw * .42, u + bw * .42, 7.5, 7.8, 0, 1.5)
            parapet(m, 'mint', F, u - bw * .4, u + bw * .4, 7.8, .9, .36, 1.35)
            rounded(m, 'cream', F, u, 7.9, bw * .86, 7.4, .12, 10)
            for q in range(4):
                x = u + bw * (-.27 + .18 * q)
                m.pane(('sky', 'glass', 'rose', 'mint')[(q + i) % 4], F, x, 8.1, bw * .15, 3.6, .2, 0)
                m.pane(('rose', 'sky', 'glass', 'sky')[(q + i) % 4], F, x, 11.8, bw * .15, 1.6 + .9 * (q in (1, 2)), .2, .3)
            for e in (-.24, .24):
                p = F(u + e * bw, 0, 1.0)
                mosaic(p[0], p[1], 7.8, 13.6, .27, i * 2 + (e > 0))
            # 위층 — 작은 아치 셋
            for e in (-1, 0, 1):
                rounded(m, 'cream', F, u + e * bw * .28, 16.6, bw * .25, 3.2, .1)
                rounded(m, 'glass', F, u + e * bw * .28, 16.8, bw * .17, 2.7, .18)
                m.lathe(tint[(i + e) % 5], [(0, 19.9), (.24, 20.15), (0, 20.4)], 5, at=F(u + e * bw * .28, 0, .1)[:2])
        for i in range(n + 1):   # 벽 사이 기둥
            u = -w + bw * i
            m.plate('red', F, u - .35, u + .35, 0, H, 0, .4)
            m.plate('cream', F, u - .5, u + .5, 14.2, 15.4, 0, .6)
        # 꼭대기 — 꽃 난간과 굽은 박공
        for i in range(n):
            u = -w + bw * (i + .5)
            arc = [F(u - bw * .46 * math.cos(math.pi * j / 8), H + 1.9 * math.sin(math.pi * j / 8), .1) for j in range(9)]
            bk = [F(u - bw * .46 * math.cos(math.pi * j / 8), H + 1.9 * math.sin(math.pi * j / 8), -.4) for j in range(9)]
            for j in range(0, 8, 2):
                m.quad(tint[(i + j // 2) % 5], F(u, H, .1), arc[j + 2], arc[j + 1], arc[j])
                m.quad('red', F(u, H, -.4), bk[j], bk[j + 1], bk[j + 2])
            for p, q in zip(arc, arc[1:]):
                m.beam('cream', p, q, .5, .3)
            p = F(u - bw / 2, 0, -.1)
            m.lathe('cream', [(.34, H), (.3, H + 2.0), (.5, H + 2.2), (.12, H + 2.9)], 8, at=p[:2])
            m.blob(tint[i % 5], (p[0], p[1], H + 3.2), (.4, .4, .42), 8, 5)
    F, w = wall(D, A)   # 정면 꼭대기의 큰 모자이크 판
    m.plate('cream', F, -6.8, 6.8, H, H + 4.6, -.6, .5)
    m.plate('sky', F, -6.3, 6.3, H + .4, H + 4.1, .4, .56)
    for i in range(11):
        u = -5.4 + 1.08 * i
        m.beam(('white', 'rose', 'trim', 'mint')[i % 4], F(u, H + .6, .62), F(u, H + 2.4 + .4 * (i % 3), .62), .5, .1, caps=True)
        m.blob('cream', F(u, H + 2.8 + .4 * (i % 3), .62), (.2, .2, .22), 6, 4)
    # 모서리 — 둥근 탑과 뱃머리 조각
    x, y = 0, -23.4
    m.lathe('red', [(4.2, 0), (4.2, H + 1)], 28, at=(x, y))
    for z in (6.8, 15.4, H + .4):
        m.lathe('cream', [(4.2, z), (4.7, z + .15), (4.7, z + .55), (4.2, z + .7)], 28, at=(x, y))
    R = lambda t, r, z: (x + r * math.cos(t), y + r * math.sin(t), z)
    at = lambda t: (lambda u, v, d: (x + (4.2 + d) * math.cos(t) - u * math.sin(t), y + (4.2 + d) * math.sin(t) + u * math.cos(t), v))
    for i, t in enumerate(np.linspace(-math.pi / 2 - 1.15, -math.pi / 2 + 1.15, 5)):
        G = at(t)
        rounded(m, 'cream', G, 0, .2, 1.6, 5.6, .14)
        rounded(m, 'deck', G, 0, .2, 1.15, 5.0, .22)
        rounded(m, 'cream', G, 0, 16.6, 1.5, 3.6, .1)
        rounded(m, 'glass', G, 0, 16.8, 1.05, 3.1, .18)
        if i in (0, 4):
            rounded(m, 'glass', G, 0, 8.4, 1.3, 5.4, .14)
    # 조각 — 물결 위의 노래하는 이와 사람들
    hullz = [(7.4, 1.2, .8), (8.6, 3.0, 2.0), (9.8, 4.2, 3.1), (10.6, 3.6, 2.6), (12, 2.6, 1.6)]
    m.loft('cream', [[(x + a * math.cos(t), y - 3.6 + b * math.sin(t) * 1.2, z) for t in (2 * math.pi * i / 18 for i in range(18))] for z, a, b in hullz], (True, True))
    for i, (u, z, h) in enumerate(((-3.2, 9.6, 3.0), (-2.1, 10.4, 3.2), (2.2, 10.4, 3.2), (3.3, 9.6, 2.9), (-1.1, 11.2, 3.0), (1.2, 11.2, 3.1))):
        figure(m, 'white', x + u, y - 5.0 - .5 * (3 - abs(u)), z, h)
    figure(m, 'white', x, y - 7.2, 10.2, 4.2)
    figure(m, 'cream', x, y - 4.4, 13.2, 4.6)
    m.beam('trim', (x + .8, y - 4.4, 13.6), (x + .8, y - 4.4, 19.0), .12)
    flag(m, x + .8, y - 4.4, 17.0, 18.9, 2.0, ('trim', 'red', 'trim', 'red'), .2, 8)
    # 탑 꼭대기 — 기둥 둘레와 모자이크 돔
    z = H + 1.1
    for i in range(10):
        t = 2 * math.pi * i / 10
        mosaic(*R(t, 3.4, 0)[:2], z, z + 4.2, .2, i, False)
    m.lathe('cream', [(2.2, z), (2.2, z + 4.2)], 16, at=(x, y))
    m.lathe('white', [(3.9, z + 4.1), (4.2, z + 4.3), (4.2, z + 4.7), (3.7, z + 4.8)], 28, at=(x, y))
    prof = [(3.7, z + 4.8), (3.6, z + 6.2), (3.0, z + 7.6), (1.9, z + 8.7), (.7, z + 9.3)]
    for i, (a, b) in enumerate(zip(prof, prof[1:])):
        m.lathe(('sky', 'trim', 'rose', 'mint')[i], [a, b], 20, at=(x, y))
    m.lathe('trim', [(.7, z + 9.2), (.45, z + 9.8), (.6, z + 10.3), (0, z + 11.6)], 10, at=(x, y))
    # 지붕 — 푸른 하늘에 금빛 해가 부푼 색유리
    cx, cy = mid[0] + 1.0, mid[1] + 2.0
    m.frustum('stone', [tuple(np.array(p) + (mid - np.array(p)) * .03) for p in plan], [tuple(np.array(p) + (mid - np.array(p)) * .03) for p in plan], H, H + .3)
    m.lathe('cream', [(12.6, H + .2), (12.6, H + 1.6), (11.6, H + 1.7)], 40, at=(cx, cy))
    rings = [(11.6, H + 1.7, 'sky'), (9.6, H + 2.3, 'water'), (7.6, H + 2.8, 'sky'), (5.8, H + 3.3, 'rose'), (4.6, H + 3.7, 'glass'), (3.0, H + 4.7, 'trim'), (1.4, H + 5.3, 'glass'), (0, H + 5.5, 'glass')]
    for (r0, z0, mt), (r1, z1, _) in zip(rings, rings[1:]):
        m.lathe(mt, [(r0, z0), (r1, z1)], 40, at=(cx, cy))
    for i in range(20):   # 납줄과 햇살
        t = 2 * math.pi * i / 20
        for (r0, z0, _), (r1, z1, _) in zip(rings[:5], rings[1:6]):
            m.beam('cream', (cx + r0 * math.cos(t), cy + r0 * math.sin(t), z0 + .06), (cx + r1 * math.cos(t), cy + r1 * math.sin(t), z1 + .06), .16)
        m.beam('trim', (cx + 5.6 * math.cos(t + .15), cy + 5.6 * math.sin(t + .15), H + 3.45), (cx + 9.4 * math.cos(t + .15), cy + 9.4 * math.sin(t + .15), H + 2.45), .45, .12)
    for a, d_, n in ((B, np.array([k, k]), 5), (A, np.array([-k, k]), 4)):   # 거리
        o = np.array([d_[1], -d_[0]]) * (1 if d_[0] > 0 else -1)
        for i in range(n):
            p = np.array(a) + d_ * (3 + 7 * i) + o * 5.0
            if np.linalg.norm(p) < 36.5:
                lamp(m, *p, 3.6) if i % 2 == 0 else tree(m, *p, 5.6, 1.7)
    return m


def summerpalace():
    """이화원 — 쿤밍호 물가에서 만수산(약 60 m)을 오르는 배운전 · 불향각, 십칠공교와 돌배(https://en.wikipedia.org/wiki/Summer_Palace).
    넓은 호수를 한 무대로 바싹 모아 놓았다. 산과 다리는 줄였고 건물 크기는 어림."""
    m = Mesh()
    R = 108.0
    ground(m, 113, -11, 0, 'water', rim=R / 113)
    Y0 = -14.0   # 물가
    a0 = math.asin(Y0 / R)
    arc = [(R * .999 * math.cos(t), R * .999 * math.sin(t)) for t in np.linspace(a0, math.pi - a0, 73)]
    for p, q in zip(arc, arc[1:]):
        m.quad('grass', (0, Y0, 2), (*p, 2), (*q, 2), (q[0] / 2, (Y0 + q[1]) / 2, 2))
        m.quad('stone', (*p, 0), (*q, 0), (*q, 2), (*p, 2))
    xe = arc[0][0]
    m.quad('white', (-xe, Y0, 0), (xe, Y0, 0), (xe, Y0, 2), (-xe, Y0, 2))
    S = lambda u, v, d: (u, Y0 + .4 - d, v)
    parapet(m, 'white', S, -xe + 2, -8, 2, 1.1, 1.9)
    parapet(m, 'white', S, 8, xe - 2, 2, 1.1, 1.9)
    m.box('cream', -xe + 3, xe - 3, Y0 + .8, Y0 + 7, 2, 2.1)
    # 만수산
    TOP = 34.0
    def hill(f):
        r, out = 1 - f ** 1.25, []
        for i in range(60):
            t = 2 * math.pi * i / 60
            x = (14 + 74 * r) * math.cos(t) * (1 + .05 * math.sin(5 * t + 2 * f))
            dent = 1 - .52 * math.exp(-(x / 27) ** 4) if math.sin(t) < 0 else 1   # 가운데 앞은 돌단 자리로 파 둔다
            out.append((x, 52 + (12 + 38 * r) * math.sin(t) * (1 + .05 * math.sin(4 * t + f)) * dent, 1.9 + (TOP - 1.9) * f))
        return out
    fit = lambda ring: [(a, b, c) if math.hypot(a, b) < R - 2 else (a * (R - 2) / math.hypot(a, b), b * (R - 2) / math.hypot(a, b), c) for a, b, c in ring]
    fs = (0, .12, .26, .42, .58, .74, .88, 1)
    m.loft(lambda *q: 'rock' if math.sin(q[0][0] * .21) * math.cos(q[0][1] * .27 + q[0][2] * .3) > .72 else 'leaf', [fit(hill(f)) for f in fs], (False, True))
    rng = np.random.default_rng(12)
    done = []
    while len(done) < 118:   # 솔숲
        f, i = rng.random() ** .9, int(rng.integers(0, 60))
        ring = fit(hill(f))
        x, y, z = ring[i]
        if abs(x) < 26 and y < 62 or any((x - a) ** 2 + (y - b) ** 2 < 17 for a, b in done):
            continue
        done.append((x, y))
        h = 5 + 2.6 * rng.random()
        m.lathe('leaf', [(h * .2, z - .4), (h * .36, z + h * .3), (h * .28, z + h * .7), (0, z + h)], 7, at=(x, y))
    tile = dict(under='mint', ridge='cream')
    def hall(cx, cy, w, d, z, h, rise, over=2.2, n=5, two=False, base=1.0):
        m.box('white', cx - w / 2 - 1.4, cx + w / 2 + 1.4, cy - d / 2 - 1.4, cy + d / 2 + 1.4, z - 2, z + base)
        z += base
        def body(w, d, z, h):
            m.box('red', cx - w / 2 + .5, cx + w / 2 - .5, cy - d / 2 + .5, cy + d / 2 - .5, z, z + h)
            for k in range(4):
                F, hw = face(k, w / 2, d / 2, cx, cy), d / 2 if k % 2 == 0 else w / 2
                c = n if k % 2 else max(2, int(n * d / w))
                b = 2 * hw / c
                for i in range(c + 1):
                    p = F(-hw + b * i, 0, -.1)
                    m.lathe('red', [(.3, z), (.27, z + h)], 7, at=p[:2])
                    if i < c:
                        m.pane('glass', F, -hw + b * (i + .5), z + .7, b * .62, h * .55, -.42, 0)
                        for e in (-.2, 0, .2):
                            m.beam('trim', F(-hw + b * (i + .5 + e * .75), z + .7, -.38), F(-hw + b * (i + .5 + e * .75), z + .7 + h * .55, -.38), .09)
                m.beam('sky', F(-hw, z + h - .35, .05), F(hw, z + h - .35, .05), .3, .7)
                m.beam('mint', F(-hw, z + h - .85, .05), F(hw, z + h - .85, .05), .3, .24)
        body(w, d, z, h)
        o = rect(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, over)
        if two:
            swept(m, 'trim', o, rect(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, -1.2), z + h + .3, z + h + rise * .5, 1.0, **tile)
            body(w - 2.6, d - 2.6, z + h + rise * .4, h * .5)
            z += h * .5 + rise * .4
            o = rect(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, over - 1.2)
        r = max(1.0, w / 2 - d / 2)
        swept(m, 'trim', o, [(cx - r, cy - .2), (cx + r, cy - .2), (cx + r, cy + .2), (cx - r, cy + .2)], z + h + .3, z + h + .3 + rise, 1.2, **tile)
        m.box('cream', cx - r, cx + r, cy - .35, cy + .35, z + h + rise, z + h + rise + .9)
        for e in (-1, 1):
            m.blob('mint', (cx + e * r, cy, z + h + rise + 1.1), (.5, .45, .8), 8, 5)
    # 물가 패루 → 배운문 → 배운전 → 돌단 → 불향각 → 지혜해
    def gate(cy, z, w):
        for x, h in ((-w, 7), (-w * .42, 9), (w * .42, 9), (w, 7)):
            m.box('white', x - .7, x + .7, cy - 1.2, cy + 1.2, z, z + 1.4)
            m.lathe('red', [(.42, z + 1.4), (.4, z + h)], 9, at=(x, cy))
        for x0, x1, h in ((-w, -w * .42, 6.4), (w * .42, w, 6.4), (-w * .42, w * .42, 8.4)):
            for dz, mt in ((0, 'sky'), (-.9, 'trim'), (-1.6, 'mint')):
                m.box(mt, x0, x1, cy - .4, cy + .4, z + h + dz - .7, z + h + dz)
            r = (x1 - x0) / 2
            swept(m, 'trim', rect(x0, x1, cy - .5, cy + .5, .9), rect(x0 + r * .4, x1 - r * .4, cy - .1, cy + .1), z + h + .2, z + h + 2.2, .8, steps=4, cut=4, drop=.3, **tile)
    gate(-9.5, 2, 9)
    for i in range(4):   # 배 대는 계단
        m.box('white', -7, 7, Y0 - .9 * (4 - i), Y0, 0, .45 * (i + 1))
    hall(0, -1, 16, 5.6, 2, 4.4, 3.4, 1.6, 5)
    m.box('white', -21, 21, 6, 26, 1, 6.0)
    hall(0, 15, 25, 10, 6.0, 6.0, 4.6, 2.4, 7, True)
    for s in (-1, 1):
        hall(s * 23.5, 7.5, 6, 12, 2, 4.4, 3, 1.4, 3)
        for i in range(8):
            m.box('white', *sorted((s * 9, s * 13)), 2.4 + .45 * i, 6.2, 2, 2.5 + .5 * i)
    BASE = 26.0
    m.frustum('stone', rect(-20, 20, 27, 62), rect(-18, 18, 29, 60), 1, BASE)
    for z in np.arange(4, BASE, 2.2):   # 돌단의 켜
        g = 20 - 2 * (z - 1) / (BASE - 1)
        y = 27 + 2 * (z - 1) / (BASE - 1)
        m.box('wall', -g - .08, g + .08, y - .08, y + .3, z, z + .22)
    m.box('white', -18.6, 18.6, 28.4, 60.6, BASE - .6, BASE)
    for k in range(4):
        F, w = face(k, 18.2, 15.8, 0, 44.5), 15.8 if k % 2 == 0 else 18.2
        parapet(m, 'white', F, -w, w, BASE, 1.2, 1.5)
    for s in (-1, 1):   # 여덟 팔 자로 오르는 큰 계단
        for i in range(34):
            t0, t1 = i / 34, (i + 1) / 34
            x0, x1 = s * (1.5 + 14.5 * t0), s * (1.5 + 14.5 * t1)
            z1 = 6 + (BASE - 6) * t1
            m.box('white', *sorted((x0, x1)), 23.6 + 3.6 * t0, 30, 6 + (BASE - 6) * t0 - 1.4, z1)
        m.beam('white', (s * 1.5, 23.5, 7.6), (s * 16, 27.2, BASE + 1.0), .4, .9)
    oc = lambda r, cy=46.0: [(r * math.cos(math.pi / 8 + math.pi * i / 4), cy + r * math.sin(math.pi / 8 + math.pi * i / 4)) for i in range(8)]
    m.frustum('white', oc(12.4), oc(12.2), BASE, BASE + 1.6)
    z = BASE + 1.6
    for lvl, (r, h) in enumerate(((9.6, 6.6), (8.3, 5.8), (6.9, 5.0))):   # 불향각 — 세 층 네 처마
        m.frustum('red', oc(r - 1.4), oc(r - 1.4), z, z + h + 1.2)
        for i in range(8):
            F, w = wall(oc(r)[i], oc(r)[(i + 1) % 8])
            p = oc(r)[i]
            m.lathe('red', [(.36, z), (.32, z + h)], 8, at=p)
            for e in (-.34, .34):
                q = F(e * 2 * w, 0, 0)
                m.lathe('red', [(.28, z), (.26, z + h)], 7, at=q[:2])
            m.beam('sky', F(-w, z + h - .4, 0), F(w, z + h - .4, 0), .4, .8)
            m.beam('mint', F(-w, z + h - 1.0, 0), F(w, z + h - 1.0, 0), .3, .3)
            m.beam('trim', F(-w, z + 1.2, 0), F(w, z + 1.2, 0), .2, .2)
            m.pane('glass', F, 0, z + 1.0, w * .9, h * .58, -1.2, 0)
            for e in (-.3, 0, .3):
                m.beam('trim', F(e * w, z + 1.0, -1.16), F(e * w, z + 1.0 + h * .58, -1.16), .1)
        last = lvl == 2
        swept(m, 'trim', oc(r + 2.8), oc(r - 1.8 if not last else r - .8), z + h + .2, z + h + 2.6, 1.3, steps=4, cut=4, **tile)
        z += h + (2.3 if not last else 2.4)
    m.frustum('red', oc(5.6), oc(5.6), z - .4, z + 1.8)
    swept(m, 'trim', oc(8.4), oc(.5), z + 1.8, z + 8.6, 1.5, steps=8, cut=4, **tile)
    m.lathe('trim', [(.7, z + 8.4), (1.1, z + 9.2), (.6, z + 10), (.9, z + 10.6), (0, z + 12)], 12, at=(0, 46))
    hall(0, 66, 17, 7, TOP - .6, 7, 4, 1.6, 5)
    # 긴 복도 — 물가를 따라
    for s in (-1, 1):
        x0, x1 = 12, 84
        n = 24
        for i in range(n + 1):
            x = s * (x0 + (x1 - x0) * i / n)
            for y in (-4.6, -1.4):
                m.beam('patina', (x, y, 2), (x, y, 5.2), .3)
            if i % 3 == 0:
                m.beam('sky', (x, -4.6, 4.9), (x, -1.4, 4.9), .24, .4)
        for y in (-4.6, -1.4):
            m.beam('sky', (s * x0, y, 5.0), (s * x1, y, 5.0), .24, .6)
            m.beam('red', (s * x0, y, 2.6), (s * x1, y, 2.6), .14, .3)
        a, b = sorted((s * x0, s * x1))
        m.frustum('roof', rect(a, b, -5.4, -.6), rect(a + 1, b - 1, -3.2, -2.8), 5.3, 7.0)
        for x in (s * 34, s * 62):   # 사이사이 여덟모 정자
            o = lambda r: [(x + r * math.cos(math.pi / 8 + math.pi * i / 4), -3 + r * math.sin(math.pi / 8 + math.pi * i / 4)) for i in range(8)]
            for p in o(3.4):
                m.lathe('red', [(.24, 2), (.22, 6.8)], 7, at=p)
            swept(m, 'trim', o(4.6), o(2.4), 6.6, 8.0, .7, steps=3, cut=4, drop=.3, **tile)
            m.frustum('red', o(2.6), o(2.6), 7.6, 9)
            swept(m, 'trim', o(3.8), o(.3), 9, 12, .7, steps=4, cut=4, drop=.3, **tile)
            m.blob('trim', (x, -3, 12.5), (.4, .4, .6), 8, 5)
    # 십칠공교와 남호도
    p0, p1 = (93.0, -34.0), (30.0, -66.0)
    F, w = wall(p1, p0)
    crown = lambda u: 3.0 + 4.6 * max(0, math.cos(u / w * math.pi / 2)) ** 1.3
    n = 17
    b = 2 * w / n
    for sgn in (1, -1):
        G = (lambda u, v, d: F(u, v, d)) if sgn > 0 else (lambda u, v, d: F(-u, v, -3.6 - d))
        for i in range(n):
            u0 = -w + b * (i + .5)
            r = b * .36
            top = crown(u0) - 1.0
            sp = max(.05, top - r - .15)
            pts = [(-r, 0)] + [(-r * math.cos(math.pi * j / 8), sp + min(r, top - sp) * math.sin(math.pi * j / 8)) for j in range(9)] + [(r, 0)]
            for (a, c), (a2, c2) in zip(pts, pts[1:]):
                if a2 > a:
                    m.quad('white', G(u0 + a, c, 0), G(u0 + a2, c2, 0), G(u0 + a2, crown(u0 + a2), 0), G(u0 + a, crown(u0 + a), 0))
                m.quad('stone', G(u0 + a, c, 0), G(u0 + a, c, -1.8), G(u0 + a2, c2, -1.8), G(u0 + a2, c2, 0))
            for a, c in ((-b / 2, -r), (r, b / 2)):
                m.quad('white', G(u0 + a, 0, 0), G(u0 + c, 0, 0), G(u0 + c, crown(u0 + c), 0), G(u0 + a, crown(u0 + a), 0))
            for j in range(3):   # 난간 — 돌사자
                u = u0 - b / 2 + b * j / 3
                q = G(u, crown(u), -.15)
                m.beam('white', q, (q[0], q[1], q[2] + 1.0), .26)
                m.blob('cream', (q[0], q[1], q[2] + 1.25), (.24, .24, .3), 6, 4)
                u2 = u + b / 3
                m.beam('white', G(u, crown(u) + .7, -.15), G(u2, crown(u2) + .7, -.15), .16, .24)
    for i in range(34):
        u0, u1 = -w + 2 * w * i / 34, -w + 2 * w * (i + 1) / 34
        m.quad('cream', F(u0, crown(u0), 0), F(u1, crown(u1), 0), F(u1, crown(u1), -3.6), F(u0, crown(u0), -3.6))
    isle = lambda g, z: [(20 + (15 + 1.2 * math.sin(3 * t)) * g * math.cos(t), -70 + (11 + math.sin(4 * t)) * g * math.sin(t), z) for t in (2 * math.pi * i / 32 for i in range(32))]
    m.loft('rock', [isle(1.05, -.2), isle(1, 2.4)])
    m.loft('grass', [isle(1, 2.4), isle(.97, 2.6)], (False, True))
    hall(18, -70, 10, 7, 2.6, 4.6, 3.4, 1.5, 3, True, .8)
    for x, y in ((9, -66), (10, -74), (28, -77), (16, -79), (27, -62)):
        tree(m, x, y, 7, 2.2, 2.5)
    qx = lambda g, z: [(93 + (9 + math.sin(3 * t)) * g * math.cos(t), -32 + 8 * g * math.sin(t), z) for t in (2 * math.pi * i / 24 for i in range(24))]
    m.loft('rock', [fit(qx(1.05, -.2)), fit(qx(1, 2.4))])
    m.loft('grass', [fit(qx(1, 2.4)), fit(qx(.96, 2.6))], (False, True))
    # 돌배
    x, y = -62, -24
    hull = lambda g, z, e=0: [(x + a * g, y + b_ * g, z + e * (abs(a) > 13)) for a, b_ in ((-16, -2.6), (10, -3.2), (17, -1.2), (17, 1.2), (10, 3.2), (-16, 2.6))]
    m.loft('white', [hull(.9, -.2), hull(1, 2.2, .6)], (False, True))
    m.box('white', x - 12, x + 9, y - 2.4, y + 2.4, 2.2, 6.0)
    for k in (1, 3):
        G = face(k, 10.5, 2.4, x - 1.5, y)
        bays(m, G, 10.5, 2.4, ((3.6, 'arch'), (3.2, 'arch')), 7, 'cream', .2, 'sky', .3)
    m.box('white', x - 12, x + 9, y - 2.4, y + 2.4, 6.0, 9.2)
    swept(m, 'roof', rect(x - 12, x + 9, y - 2.4, y + 2.4, 1), rect(x - 10, x + 7, y - .2, y + .2), 9.4, 11.4, .6, steps=4, cut=4, drop=.3)
    for x, y in ((-24, -44), (-52, -58), (62, -30), (-10, -80)):   # 놀잇배
        hull = lambda g, z: [(x + a * g, y + b_ * g, z) for a, b_ in ((-6, -1.3), (4, -1.6), (7, 0), (4, 1.6), (-6, 1.3))]
        m.loft('deck', [hull(.8, -.1), hull(1, 1.2)], (False, True))
        for a in (-3.6, 1.6):
            for b_ in (-1, 1):
                m.beam('red', (x + a, y + b_, 1.2), (x + a, y + b_, 3.4), .16)
        swept(m, 'trim', rect(x - 3.6, x + 1.6, y - 1, y + 1, .7), rect(x - 2.4, x + .4, y - .1, y + .1), 3.4, 4.7, .4, steps=3, cut=2, drop=.2)
    for x, y in ((-46, -36), (-40, -34), (-52, -40), (-34, -68), (-28, -72), (-40, -73), (48, -34), (54, -38)):   # 연잎
        m.lathe('leaf', [(1.9, .05), (1.8, .22), (0, .16)], 9, at=(x, y))
        m.blob('rose', (x + .9, y - .6, .9), (.55, .55, .6), 7, 4)
    return m


def navona():
    """나보나 광장 — 도미티아누스 경기장의 긴 타원 자리, 분수 셋과 산타녜세 성당(https://en.wikipedia.org/wiki/Piazza_Navona).
    길이를 줄이고 앞쪽 집들은 걷어 냈다. 가운데는 네 강의 분수(1651년)와 오벨리스크. 넵투누스의 작살은 뺐다. 크기는 어림."""
    m = Mesh()
    R = 88.0
    ground(m, 92, -8, 0, 'stone', rim=R / 92)
    # 광장 바닥 — 긴 타원
    L, W, Yc = 58.0, 23.0, -25.0
    def oval(g, z):
        pts = [(L * .62 + (W + g) * math.cos(t), Yc + (W + g) * math.sin(t), z) for t in np.linspace(-math.pi / 2, math.pi / 2, 19)]
        return pts + [(-L * .62 + (W + g) * math.cos(t), Yc + (W + g) * math.sin(t), z) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 19)]
    m.loft('cream', [oval(0, 0), oval(0, .25)], (False, True))
    m.loft('white', [oval(-.6, .26), oval(-1.6, .28)])
    m.loft('stone', [oval(-6, .27), oval(-7, .29)])
    def house(a, b, dep, h, mat, floors, shop=True):
        """광장 둘레 집 — 앞벽이 a→b, 뒤로 dep"""
        F, w = wall(a, b)
        c = [a, b, F(w, 0, -dep)[:2], F(-w, 0, -dep)[:2]]
        m.frustum(mat, c, c, 0, h)
        o = [F(-w - .1, 0, .8)[:2], F(w + .1, 0, .8)[:2], F(w + .1, 0, -dep - .5)[:2], F(-w - .1, 0, -dep - .5)[:2]]
        i = [F(-w * .55, 0, -dep * .45)[:2], F(w * .55, 0, -dep * .45)[:2], F(w * .55, 0, -dep * .55)[:2], F(-w * .55, 0, -dep * .55)[:2]]
        m.frustum('white', o, o, h, h + .6)
        m.frustum('red', o, i, h + .6, h + 3.4)
        n = max(2, int(round(2 * w / 3.6)))
        b_ = 2 * w / n
        fh = (h - 5) / floors
        for j in range(n):
            u = -w + b_ * (j + .5)
            rounded(m, 'white', F, u, 0, b_ * .72, 4.3, .1)
            rounded(m, 'deck', F, u, 0, b_ * .56, 3.8, .18)
            if shop and j % 2 == 0:   # 차양
                m.quad(('red', 'cream', 'mint')[j // 2 % 3], F(u - b_ * .45, 3.0, 2.2), F(u + b_ * .45, 3.0, 2.2), F(u + b_ * .45, 3.9, .2), F(u - b_ * .45, 3.9, .2))
            for f in range(floors):
                z = 5 + fh * f
                m.plate('white', F, u - .85, u + .85, z + fh * .16, z + fh * .78, 0, .12)
                m.pane('glass', F, u, z + fh * .2, 1.1, fh * .52, .18, 0)
                for e in (-1, 1):
                    m.plate('patina' if mat != 'mint' else 'deck', F, u + e * .95 - .24, u + e * .95 + .24, z + fh * .18, z + fh * .74, 0, .16)
        m.plate('white', F, -w, w, 4.7, 5.0, 0, .3)
        if floors > 1:
            m.plate('white', F, -w, w, 5 + fh - .15, 5 + fh + .1, 0, .2)
    yb = Yc + W + 4
    for x0, x1, h, mat, f in ((-64, -51.5, 17, 'rose', 3), (-51.5, -40, 20, 'cream', 4), (-40, -28, 17.5, 'trim', 3), (47, 60, 18, 'cream', 3), (60, 69, 16, 'rose', 3)):
        house((x0, yb), (x1, yb), 13, h, mat, f)
    # 팜필리 궁 — 넓은 앞면
    F, w = wall((20, yb), (47, yb))
    m.box('sky', 20, 47, yb, yb + 16, 0, 20)
    bays(m, F, w, 0, ((6, 'door'), (5.6, 'pedi'), (4.6, 'pedi'), (3.8, 'small')), 7, pil=.2)
    m.box('white', 19.5, 47.5, yb - .8, yb + 16.5, 20, 20.9)
    hipped(m, 'red', 20, 47, yb, yb + 16, 21.2, 3, .8, 3, 'white')
    m.box('cream', 30, 37, yb + 3, yb + 10, 20, 25.6)
    hipped(m, 'red', 30, 37, yb + 3, yb + 10, 26, 1.6, .6, 0, 'white')
    G = face(3, 3.5, 3.5, 33.5, yb + 6.5)
    for u in (-1.8, 1.8):
        rounded(m, 'glass', G, u, 21.6, 1.7, 3.2, .1)
    # 양 끝 — 왼쪽은 둥글게, 오른쪽은 비스듬히
    ring_ = [(-L * .62 + (W + 5) * math.cos(t), Yc + (W + 5) * math.sin(t)) for t in np.linspace(math.pi * 1.14, math.pi * .62, 6)]
    for j, (a, b) in enumerate(zip(ring_, ring_[1:])):
        house(a, b, 11, 14.5 + 2.6 * (j % 2), ('cream', 'rose', 'wall', 'mint', 'cream')[j], 3)
    for j, (a, b) in enumerate((((64.5, yb - 3), (66.5, yb - 14)), ((66.5, yb - 15), (67, yb - 27)))):
        house(a, b, 9, 15 + 2 * j, ('mint', 'cream')[j], 3)
    # 산타녜세 인 아고네 — 오목한 앞면, 쌍둥이 종탑, 높은 돔
    cx, H = -4.0, 21.0
    m.box('cream', cx - 24, cx + 24, yb + 7.4, yb + 30, 0, H - 1)
    curve = [(cx + 13.5 * math.sin(t), yb + 5.6 - 5.6 * (1 - math.cos(t)) / (1 - math.cos(1.0)) + 1.0) for t in np.linspace(-1.0, 1.0, 9)]
    curve = [(cx + (x - cx) / math.sin(1.0), y) for x, y in curve]
    for i, (a, b) in enumerate(zip(curve, curve[1:])):
        F, w = wall(a, b)
        m.quad('white', F(-w, 0, 0), F(w, 0, 0), F(w, H, 0), F(-w, H, 0))
        m.quad('white', F(-w, H, 0), F(w, H, 0), F(w, H, -6), F(-w, H, -6))
        for z, h, g in ((1.6, .3, .3), (15.4, 1.4, .8), (H - .6, .6, .6)):
            m.plate('cream', F, -w - .1, w + .1, z, z + h, -.2, g)
        if i not in (0, 3, 4, 7):
            rounded(m, 'cream', F, 0, 2.4, 2.4, 6.0, .12)
            rounded(m, 'deck', F, 0, 2.4, 1.7, 5.3, .2)
            m.pane('glass', F, 0, 10.4, 1.6, 2.8, .14, 0)
        parapet(m, 'white', F, -w, w, H, 1.2, .8, -.2)
    for i in (0, 1, 2, 3, 5, 6, 7, 8):   # 앞면 큰 기둥
        x, y = curve[i]
        pillar(m, 'cream', x, y - .7, 2.0, 15.4, .62, 12)
    F = lambda u, v, d: (cx + u, curve[4][1] - d, v)
    rounded(m, 'cream', F, 0, 2.0, 4.6, 9.4, .5, 10)
    rounded(m, 'deck', F, 0, 2.0, 3.4, 8.2, .6, 10)
    pediment(m, F, 4.6, 16.8, 2.4, -1, 1.2, 'white', 'roof', 3)
    for i in range(6):
        m.box('white', cx - 12 + .6 * i, cx + 12 - .6 * i, yb - 2.0 + .7 * i, yb + 6, 0, .34 * (i + 1))
    for s in (-1, 1):
        x = cx + s * 18.8
        y = yb + 4.4
        m.box('white', x - 5.4, x + 5.4, yb + .2, yb + 12, 0, H)
        G = lambda u, v, d, x=x: (x + u, yb + .2 - d, v)
        for z, h, g in ((1.6, .3, .3), (15.4, 1.4, .7), (H - .6, .7, .7)):
            m.plate('cream', G, -5.5, 5.5, z, z + h, -.2, g)
        for u in (-4.4, 4.4):
            m.plate('cream', G, u - .6, u + .6, 1.9, 15.4, 0, .4)
        m.pane('cream', G, 0, 2.2, 3.4, 5.6, .14, 0)
        m.pane('deck', G, 0, 2.2, 2.5, 5.0, .22, 0)
        rounded(m, 'cream', G, 0, 9.4, 3.0, 5.0, .14)
        rounded(m, 'glass', G, 0, 9.7, 2.2, 4.3, .22)
        z = H + .1
        m.box('white', x - 4.4, x + 4.4, y - 3.4, y + 5, z, z + 3.6)
        Gf = lambda u, v, d, x=x: (x + u, y - 3.4 - d, v)
        m.loft('trim', [disc(Gf, 0, z + 1.8, 1.4, .05), disc(Gf, 0, z + 1.8, 1.4, .3), disc(Gf, 0, z + 1.8, 1.1, .34)])
        m.loft('glass', [disc(Gf, 0, z + 1.8, 1.1, .2), disc(Gf, 0, z + 1.8, 1.05, .26)], (False, True))
        z += 3.6
        c = (x, y + .8)
        m.lathe('cream', [(4.3, z), (4.3, z + .5)], 24, at=c)
        m.lathe('deck', [(1.9, z), (1.9, z + 7)], 12, at=c)
        for j in range(8):
            t = math.pi * j / 4 + math.pi / 8
            pillar(m, 'white', c[0] + 3.3 * math.cos(t), c[1] + 3.3 * math.sin(t), z + .5, z + 6.8, .42, 9)
        m.lathe('cream', [(3.6, z + 6.6), (4.4, z + 6.9), (4.4, z + 7.6), (3.6, z + 7.8)], 24, at=c)
        m.lathe('white', [(3.2, z + 7.7), (2.6, z + 9.6), (2.7, z + 10.0), (1.5, z + 12.2), (.7, z + 13.4), (.8, z + 13.8), (0, z + 15.4)], 16, at=c)
        m.beam('trim', (*c, z + 15.2), (*c, z + 17.4), .16)
        m.beam('trim', (c[0] - .6, c[1], z + 16.6), (c[0] + .6, c[1], z + 16.6), .16, caps=True)
    c = (cx, yb + 17)   # 돔
    m.lathe('cream', [(10.6, H - 1), (10.6, H + 2)], 40, at=c)
    m.lathe('white', [(9.6, H + 2), (9.6, H + 11)], 40, at=c)
    for j in range(16):
        t = 2 * math.pi * j / 16
        G = lambda u, v, d, t=t: (c[0] + (9.55 + d) * math.cos(t) - u * math.sin(t), c[1] + (9.55 + d) * math.sin(t) + u * math.cos(t), v)
        if j % 2:
            for e in (-.6, .6):
                m.plate('cream', G, e - .38, e + .38, H + 2.4, H + 10.2, -.2, .5)
        else:
            m.pane('cream', G, 0, H + 3.2, 2.6, 6.2, .1, .25)
            m.pane('glass', G, 0, H + 3.5, 1.8, 5.2, .18, 0)
    m.lathe('cream', [(9.6, H + 10.2), (10.7, H + 10.6), (10.7, H + 11.4), (9.8, H + 11.6)], 40, at=c)
    dome = [(9.8, H + 11.5), (9.5, H + 14.6), (8.6, H + 17.6), (7.0, H + 20.4), (4.8, H + 22.6), (2.6, H + 23.8)]
    m.lathe('roof', dome, 40, at=c)
    for j in range(8):
        t = 2 * math.pi * j / 8 + math.pi / 8
        for (r0, z0), (r1, z1) in zip(dome, dome[1:]):
            m.beam('white', (c[0] + r0 * 1.01 * math.cos(t), c[1] + r0 * 1.01 * math.sin(t), z0), (c[0] + r1 * 1.01 * math.cos(t), c[1] + r1 * 1.01 * math.sin(t), z1), .7, .5)
    z = H + 23.6
    m.lathe('white', [(2.9, z), (2.9, z + .6), (1.8, z + .7), (1.8, z + 4.6), (2.4, z + 4.8), (2.4, z + 5.3), (1.6, z + 6.6), (.4, z + 7.8), (.6, z + 8.4), (0, z + 9)], 16, at=c)
    for j in range(8):
        t = 2 * math.pi * j / 8
        G = lambda u, v, d, t=t: (c[0] + (1.8 + d) * math.cos(t) - u * math.sin(t), c[1] + (1.8 + d) * math.sin(t) + u * math.cos(t), v)
        rounded(m, 'glass', G, 0, z + 1.1, .8, 3, .06)
    m.beam('trim', (*c, z + 8.8), (*c, z + 12), .22)
    m.beam('trim', (c[0] - .9, c[1], z + 10.9), (c[0] + .9, c[1], z + 10.9), .22, caps=True)
    # 네 강의 분수
    def person(x, y, z, t, k=1.0, mat='white', lift=1):
        """기대앉은 강의 신 — 몸 · 다리 · 든 팔"""
        d, e = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])
        p = lambda a, b, c: tuple(np.array([x, y, z]) + d * a * k + e * b * k + np.array([0, 0, c * k]))
        m.tube(mat, [p(0, 0, 0), p(.15, .1, .9), p(-.15, .2, 1.9), p(-.2, .2, 2.3)], [.62, .55, .66, .3], 9)
        m.blob(mat, p(-.15, .2, 2.85), (.36 * k, .36 * k, .44 * k), 9, 6)
        for b_, a1 in ((-.4, 2.3), (.4, 1.7)):
            m.tube(mat, [p(.1, b_, .1), p(a1 * .55, b_ * 1.5, .75), p(a1, b_ * 1.6, -.5)], [.4, .32, .2], 7)
        m.tube(mat, [p(-.1, .8, 1.9), p(.3, 1.5, 1.9 + .3 * lift), p(.7, 1.9, 1.9 + 1.4 * lift)], [.27, .22, .14], 7)
        m.tube(mat, [p(-.1, -.4, 1.9), p(-.2, -1.0, 1.1), p(.1, -1.3, .3)], [.27, .22, .15], 7)
    x, y = -4.0, Yc
    m.lathe('white', [(10.6, .2), (10.6, .7), (9.9, .7), (9.9, 1.3), (10.2, 1.5), (9.2, 1.5), (9.2, .9)], 48, at=(x, y))
    m.lathe('water', [(9.2, 1.0), (0, 1.0)], 48, at=(x, y))
    for q in range(4):   # 네 다리로 선 바위 — 아래가 뚫려 있다
        t = math.pi / 4 + q * math.pi / 2
        p = lambda r, z, a=0: (x + r * math.cos(t + a), y + r * math.sin(t + a), z)
        m.tube('rock', [p(5.6, .6), p(4.6, 2.0), p(3.0, 4.0), p(1.0, 5.8)], [1.9, 1.7, 1.9, 2.2], 9)
        m.blob('rock', p(5.4, 1.4, .3), (1.2, 1.1, .9), 7, 5)
        person(*p(4.9, 3.2), t + .3, 1.35, 'white', 1 if q % 2 else -.4)
        m.beam('glass', p(4.0, 2.4, .8), p(6.6, 1.0, .8), .16)
    m.blob('white', (x + 3.0, y - 3.6, 2.0), (.9, 1.5, .8), 9, 6)   # 물 마시러 온 사자 · 말
    m.blob('white', (x + 3.2, y - 5.0, 2.2), (.7, .7, .8), 9, 6)
    m.tube('white', [(x - 3.2, y - 3.0, 2.0), (x - 3.8, y - 4.4, 2.8), (x - 4.0, y - 5.4, 3.8), (x - 4.1, y - 6.2, 3.5)], [.8, .7, .45, .25], 8)
    m.tube('deck', [(x - .6, y - 3.8, 4), (x - .4, y - 4.0, 7), (x - .7, y - 4.0, 9.4)], [.3, .22, .18], 6)   # 야자
    for j in range(7):
        t = 2 * math.pi * j / 7
        m.beam('leaf', (x - .7, y - 4, 9.4), (x - .7 + 1.7 * math.cos(t), y - 4 + 1.7 * math.sin(t), 9.0), .5, .1)
    m.frustum('white', rect(x - 1.9, x + 1.9, y - 1.9, y + 1.9), rect(x - 1.7, x + 1.7, y - 1.7, y + 1.7), 6, 9.8)
    m.box('cream', x - 2.1, x + 2.1, y - 2.1, y + 2.1, 9.8, 10.4)
    m.frustum('rose', rect(x - 1.15, x + 1.15, y - 1.15, y + 1.15), rect(x - .75, x + .75, y - .75, y + .75), 10.4, 25)
    m.frustum('rose', rect(x - .75, x + .75, y - .75, y + .75), rect(x - .02, x + .02, y - .02, y + .02), 25, 26.4)
    for j in range(10):
        z = 11.4 + 1.36 * j
        for k in range(4):
            G = face(k, 1, 1, x, y)
            d = .12 - .37 * (z - 10.4) / 14.6
            m.plate('stone', G, -.36, .36 - .24 * (j % 2), z, z + .5, d - .08, d + .05)
    m.lathe('trim', [(.2, 26.2), (.12, 27)], 6, at=(x, y))   # 올리브 가지를 문 비둘기
    m.blob('trim', (x, y, 27.3), (.75, .34, .36), 8, 5)
    m.blob('trim', (x + .75, y, 27.6), (.24, .22, .24), 7, 5)
    m.beam('trim', (x - .6, y, 27.3), (x - 1.4, y, 27.5), .4, .1)
    # 양 끝 분수 둘
    for fx, neptune in ((-38, True), (32, False)):
        q = [(fx + (6.6 + .9 * math.cos(8 * t)) * math.cos(t), Yc + (6.6 + .9 * math.cos(8 * t)) * math.sin(t)) for t in (2 * math.pi * i / 48 for i in range(48))]
        g = lambda f, z: [(fx + (a - fx) * f, Yc + (b - Yc) * f, z) for a, b in q]
        m.loft('white', [g(1.12, .2), g(1.12, .6), g(1.0, .6), g(1.0, 1.5), g(.9, 1.5), g(.9, .9)])
        m.loft('water', [g(.9, 1.0), g(.88, 1.02)], (False, True))
        for j in range(8):
            t = math.pi * j / 4 + .2
            a, b = fx + 4.3 * math.cos(t), Yc + 4.3 * math.sin(t)
            m.blob('cream', (a, b, 1.2), (.6, .6, .5), 7, 4)
            person(a, b, 1.4, t, .62, 'white') if j % 2 == 0 else m.tube('white', [(a, b, 1.3), (a + .5 * math.cos(t), b + .5 * math.sin(t), 2.0), (a + .9 * math.cos(t), b + .9 * math.sin(t), 1.5), (a + 1.3 * math.cos(t), b + 1.3 * math.sin(t), 2.1)], [.4, .36, .24, .1], 7)
            m.beam('glass', (a + .4 * math.cos(t), b + .4 * math.sin(t), 2.6), (a + 1.6 * math.cos(t), b + 1.6 * math.sin(t), 1.1), .1)
        m.lathe('rock', [(2.2, .9), (1.8, 2.0), (1.1, 3.0), (0, 3.1)], 10, at=(fx, Yc))
        person(fx, Yc, 3.4, -math.pi / 2, 1.15, 'white')
        for j in range(5 if neptune else 1):   # 문어 다리 또는 돌고래
            t = -math.pi / 2 + (j - 2) * .8 if neptune else -.6
            m.tube('white', [(fx + .7 * math.cos(t), Yc + .7 * math.sin(t), 2.9), (fx + 1.6 * math.cos(t), Yc + 1.6 * math.sin(t), 3.4), (fx + 2.2 * math.cos(t + .3), Yc + 2.2 * math.sin(t + .3), 2.6), (fx + 2.7 * math.cos(t + .1), Yc + 2.7 * math.sin(t + .1), 3.1)], [.34, .3, .22, .08] if neptune else [.55, .6, .45, .12], 7)
    # 사람 사는 광장 — 화가의 이젤 · 벤치 · 가로등 · 파라솔
    for i, (px, py) in enumerate(((-22, -37), (-18, -35), (14, -37), (18, -35), (22, -38), (-26, -16), (14, -15))):
        m.beam('deck', (px - .5, py, .2), (px, py, 2.4), .1)
        m.beam('deck', (px + .5, py, .2), (px, py, 2.4), .1)
        m.box(('sky', 'rose', 'mint', 'trim')[i % 4], px - .8, px + .8, py - .3, py - .2, 1.1, 2.3)
    for i in range(8):
        px = -52 + 14.4 * i
        if abs(px + 4) > 14:
            for e in (0, 1):
                xx, yy = px + 3 * e, yb - 5.4
                m.beam('deck', (xx, yy, .2), (xx, yy, 2.8), .12)
                m.lathe(('cream', 'white')[i % 2], [(1.7, 2.6), (.7, 3.3), (0, 3.6)], 8, at=(xx, yy))
                m.lathe('white', [(.6, 1.0), (.6, 1.1), (0, 1.1)], 8, at=(xx, yy))
    for px in (-50, -26, 12, 44):
        for py in (Yc - 17, Yc + 16):
            lamp(m, px, py, 4.4, .2)
    return m


def zocalo():
    """소칼로 — 240 m 네모 광장, 북쪽 대성당(너비 59 m · 높이 67 m), 동쪽 국립궁전, 가운데 큰 깃발(https://en.wikipedia.org/wiki/Z%C3%B3calo).
    광장은 절반도 안 되게 줄였고 성당 길이 · 궁전도 짧게. 앞쪽(남쪽) 건물은 걷어 냈다. 층 높이는 어림. 병사는 넣지 않는다."""
    m = Mesh()
    R = 112.0
    ground(m, 117, -11, 0, 'stone', rim=R / 117)
    m.box('cream', -57, 57, -66, 34, 0, .3)
    for i in range(12):   # 바닥 돌 격자
        a = -54 + 9.8 * i
        m.box('wall', a - .25, a + .25, -65, 33, .3, .34)
        if i < 10:
            m.box('wall', -56, 56, -62 + 10.4 * i - .25, -62 + 10.4 * i + .25, .3, .35)
    # 깃발
    c = (0, -16)
    m.lathe('white', [(6, .3), (6, .9), (5, .9), (5, 1.5), (4, 1.5), (4, 2.1), (0, 2.1)], 32, at=c)
    m.lathe('white', [(.9, 2.1), (.62, 6), (.5, 50), (.8, 50.3), (0, 51.6)], 12, at=c)
    flag(m, .5, -16, 34, 49, 27, ('patina', 'white', 'red'), 2.0, 18)
    m.lathe('trim', [(0, 39.6), (1.8, 40.6), (2.1, 41.6), (1.6, 42.8), (0, 43.6)], 10, at=(13.6, -16.4))
    # 대성당
    cx, Y, H = -14.0, 44.0, 25.0
    m.box('cream', cx - 28, cx + 28, Y + 3, Y + 46, 0, 19)
    m.box('cream', cx - 14, cx + 14, Y + 2, Y + 50, 0, 27)
    m.box('cream', cx - 24, cx + 24, Y + 22, Y + 33, 0, 27)
    m.loft('white', [[(cx - 28.4, Y + 2.6, 19), (cx + 28.4, Y + 2.6, 19), (cx + 28.4, Y + 46.4, 19), (cx - 28.4, Y + 46.4, 19)], [(cx - 28.4, Y + 2.6, 19.8), (cx + 28.4, Y + 2.6, 19.8), (cx + 28.4, Y + 46.4, 19.8), (cx - 28.4, Y + 46.4, 19.8)]], (False, True))
    for k in (0, 2):   # 옆면 버팀벽
        F = face(k, 28, 21.5, cx, Y + 24.5)
        for i in range(6):
            u = -18 + 7.2 * i
            m.plate('white', F, u - .9, u + .9, 0, 20.6, -.4, 1.8)
            if i < 5:
                rounded(m, 'white', F, u + 3.6, 8, 3.4, 7.4, .12)
                rounded(m, 'glass', F, u + 3.6, 8.4, 2.5, 6.6, .2)
    for i in range(7):   # 둥근 천장들
        y = Y + 6 + 6.4 * i
        for s in (-1, 1):
            m.lathe('wall', [(2.7, 19.8), (2.4, 21), (1.2, 22), (0, 22.3)], 14, at=(cx + s * 20.6, y))
    hp = [(cx - 14, 27), (cx - 11, 30.4), (cx - 5, 32.6), (cx + 5, 32.6), (cx + 11, 30.4), (cx + 14, 27)]
    for (a, za), (b, zb) in zip(hp, hp[1:]):
        m.quad('wall', (a, Y + 2, za), (b, Y + 2, zb), (b, Y + 50, zb), (a, Y + 50, za))
        m.quad('cream', (a, Y + 2, 27), (b, Y + 2, 27), (b, Y + 2, zb), (a, Y + 2, za))
        m.quad('cream', (b, Y + 50, 27), (a, Y + 50, 27), (a, Y + 50, za), (b, Y + 50, zb))
    F = lambda u, v, d: (cx + u, Y - d, v)
    m.box('cream', cx - 29.5, cx + 29.5, Y, Y + 6, 0, H)
    for z, g in ((9.6, .7), (18.6, .7), (H - .6, 1.0)):
        m.plate('white', F, -29.5, 29.5, z, z + .9, -.3, g)
    def portal(u, w, h):   # 흰 대리석 문 — 기둥 · 부조 · 박공
        rounded(m, 'white', F, u, 0, w * .9, h * .98, .3, 10)
        rounded(m, 'deck', F, u, 0, w * .66, h * .82, .42, 10)
        for e in (-1, 1):
            for q in (.56, .74):
                p = F(u + e * w * q, 0, .9)
                pillar(m, 'white', p[0], p[1], 0, 9.4, .5, 9)
                pillar(m, 'white', p[0], p[1], 10.4, 18.2, .42, 9)
        m.plate('white', F, u - w * .42, u + w * .42, 10.8, 18.0, 0, .3)
        m.plate('cream', F, u - w * .32, u + w * .32, 11.6, 17.2, .2, .44)
        for e in (-1, 0, 1):
            m.blob('white', F(u + e * w * .17, 14.2, .5), (.6, .4, 1.4), 7, 5)
        pediment(m, F, w * .8, 18.4, 2.2, -.5, 1.4, 'white', 'white', 1, u)
    portal(0, 7.4, 9)
    for s in (-1, 1):
        portal(s * 12.4, 5.2, 8.4)
        # 앞면 큰 소용돌이 버팀
        u = s * 7.4
        m.plate('cream', F, u - 1.2, u + 1.2, 0, H + 2, 0, 2.6)
        m.plate('white', F, u - 1.4, u + 1.4, H + 1.4, H + 2.2, 0, 2.9)
        m.plate('cream', F, s * 17.6 - 1.0, s * 17.6 + 1.0, 0, H, 0, 1.8)
        # 종탑 — 두 층, 종 모양 갓
        x, y = cx + s * 23.4, Y + 6.2
        m.box('cream', x - 6.2, x + 6.2, Y - .6, Y + 13, 0, H + 1)
        G = lambda u, v, d, x=x: (x + u, Y - .6 - d, v)
        for z in (9.6, 18.6, H + .2):
            m.plate('white', G, -6.3, 6.3, z, z + .9, -.3, .8)
        for z in (3, 12.6):
            m.pane('white', G, 0, z, 2.8, 4.2, .1, 0)
            m.pane('glass', G, 0, z + .3, 2.0, 3.4, .18, 0)
        z = H + 1.1
        for w, h, cnt in ((5.6, 12.4, 3), (4.5, 9.0, 1)):
            m.box('deck', x - w + 1.8, x + w - 1.8, y - w + 1.8, y + w - 1.8, z, z + h)
            for k in range(4):
                Gk = face(k, w, w, x, y)
                bw = 2 * w / cnt
                for i in range(cnt):
                    U = lambda u, v, d, i=i, Gk=Gk: Gk(-w + bw * (i + .5) + u, v, d)
                    m.arched('cream', U, bw + .01, h - 1.4, bw * .58, h * .7, 1.7, 8, None, z)
                    m.lathe('trim', [(.75, z + h * .3), (.55, z + h * .44), (.28, z + h * .52), (0, z + h * .54)], 9, at=U(0, 0, -.9)[:2])
                for i in range(cnt + 1):
                    p = Gk(-w + bw * i, 0, .1)
                    pillar(m, 'white', p[0], p[1], z, z + h - 1.4, .42, 8)
                m.plate('white', Gk, -w - .2, w + .2, z + h - 1.5, z + h - .3, -1.2, .8)
                parapet(m, 'white', Gk, -w, w, z + h - .3, 1.0, 1.0, .3)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    m.lathe('white', [(.6, z + h - .3), (.35, z + h + .8), (.6, z + h + 1.4), (0, z + h + 2.6)], 8, at=(x + sx * w, y + sy * w))
            z += h
        m.lathe('white', [(4.1, z - .3), (4.0, z + 1.6), (3.5, z + 5.2), (3.7, z + 7.6), (4.5, z + 9.2), (4.7, z + 9.6), (3.0, z + 10.2), (1.2, z + 11.4)], 16, at=(x, y))   # 종 갓
        for j in range(8):
            t = math.pi * j / 4
            m.beam('cream', (x + 4.05 * math.cos(t), y + 4.05 * math.sin(t), z), (x + 3.6 * math.cos(t), y + 3.6 * math.sin(t), z + 5.4), .5, .4)
        m.lathe('trim', [(1.1, z + 11.2), (1.4, z + 12.2), (.8, z + 13.2), (.2, z + 13.6)], 12, at=(x, y))
        m.beam('trim', (x, y, z + 13.4), (x, y, z + 16.6), .3)
        m.beam('trim', (x - 1, y, z + 15.4), (x + 1, y, z + 15.4), .3, caps=True)
    m.box('cream', cx - 5, cx + 5, Y + .5, Y + 5, H, H + 8.6)   # 가운데 시계와 세 덕의 상
    G = lambda u, v, d: (cx + u, Y + .5 - d, v)
    m.plate('white', G, -5.4, 5.4, H + 8, H + 9, -.5, .7)
    m.loft('white', [disc(G, 0, H + 4.4, 2.5, .05), disc(G, 0, H + 4.4, 2.5, .5), disc(G, 0, H + 4.4, 1.9, .55)])
    m.loft('glass', [disc(G, 0, H + 4.4, 1.9, .3), disc(G, 0, H + 4.4, 1.85, .4)], (False, True))
    m.beam('frame', G(0, H + 4.4, .5), G(0, H + 5.9, .5), .2, .1)
    m.beam('frame', G(0, H + 4.4, .5), G(1.0, H + 4.0, .5), .2, .1)
    for u, z, h in ((-4, H + 9, 3.4), (0, H + 9, 5), (4, H + 9, 3.4)):
        figure(m, 'white', cx + u, Y + .6, z, h)
    d = (cx, Y + 27.5)   # 돔
    oct_ = math.pi / 8
    m.lathe('cream', [(8.8, 26), (8.8, 34)], 8, at=d, phase=oct_)
    m.lathe('white', [(8.8, 33.6), (9.8, 34), (9.8, 34.8), (8.6, 35)], 8, at=d, phase=oct_)
    for j in range(8):
        t = math.pi * j / 4
        a = 8.8 * math.cos(oct_)
        G = lambda u, v, e, t=t, a=a: (d[0] + (a + e) * math.cos(t) - u * math.sin(t), d[1] + (a + e) * math.sin(t) + u * math.cos(t), v)
        rounded(m, 'white', G, 0, 28.4, 3.0, 5.0, .1)
        rounded(m, 'glass', G, 0, 28.7, 2.2, 4.3, .2)
    dm = [(8.6, 35), (8.2, 38), (6.9, 40.8), (4.6, 42.9), (2.2, 43.8)]
    m.lathe('trim', dm, 24, at=d)
    for j in range(8):
        t = math.pi * j / 4 + oct_
        for (r0, z0), (r1, z1) in zip(dm, dm[1:]):
            m.beam('white', (d[0] + r0 * 1.01 * math.cos(t), d[1] + r0 * 1.01 * math.sin(t), z0), (d[0] + r1 * 1.01 * math.cos(t), d[1] + r1 * 1.01 * math.sin(t), z1), .8, .5)
    m.lathe('white', [(2.4, 43.6), (2.0, 44.4), (1.7, 49), (2.3, 49.4), (1.2, 51), (0, 53)], 12, at=d)
    # 사그라리오 — 붉은 돌벽 가운데 흰 레이스 같은 앞면
    sx, sy = 33.0, Y + 6
    m.box('red', sx - 15, sx + 15, sy, sy + 28, 0, 13)
    for s in (-1, 1):   # 비스듬히 오르는 담
        for i in range(7):
            m.box('red', *sorted((sx + s * (14.9 - 1.3 * i), sx + s * 5)), sy, sy + 1.2, 13, 13.9 + .9 * i)
            m.box('white', *sorted((sx + s * (15.1 - 1.3 * i), sx + s * (13.4 - 1.3 * i))), sy - .2, sy + 1.4, 13.6 + .9 * i, 14.1 + .9 * i)
    G = lambda u, v, e: (sx + u, sy - e, v)
    m.plate('white', G, -5.4, 5.4, 0, 21, -1.2, .9)
    rounded(m, 'cream', G, 0, 0, 4.0, 7.4, 1.0)
    rounded(m, 'deck', G, 0, 0, 3.0, 6.4, 1.1)
    rounded(m, 'glass', G, 0, 12.4, 2.4, 4.4, 1.0)
    for u in (-4.5, -3.0, 3.0, 4.5):   # 아래로 좁아지는 기둥
        for z0, z1 in ((.8, 9.4), (10.6, 19.2)):
            p = G(u, 0, 1.3)
            m.lathe('white', [(.3, z0), (.5, z0 + 3), (.66, z0 + 4.4), (.4, z0 + 4.8), (.62, z0 + 5.6), (.4, z0 + 6.4), (.6, z1)], 8, at=p[:2])
    for z in (9.4, 19.2):
        m.plate('white', G, -5.8, 5.8, z, z + 1.0, -1, 1.9)
    pediment(m, G, 5.4, 20.2, 3.4, -1.2, 1.4, 'white', 'white', 1.2)
    m.lathe('red', [(5, 13), (5, 18)], 8, at=(sx, sy + 14), phase=oct_)
    m.lathe('white', [(5, 17.6), (5.6, 17.9), (5.6, 18.5), (4.9, 18.6)], 8, at=(sx, sy + 14), phase=oct_)
    m.lathe('trim', [(4.9, 18.6), (4.5, 20.6), (3, 22.4), (1, 23.2)], 16, at=(sx, sy + 14))
    m.lathe('white', [(1.1, 23), (.9, 25.4), (0, 26.8)], 8, at=(sx, sy + 14))
    # 국립궁전 — 동쪽(오른쪽), 붉은 돌벽 세 층
    px, y0, y1 = 66.0, -50.0, 38.0
    m.box('red', px, px + 17, y0, y1, 0, 19)
    F = lambda u, v, e: (px - e, (y0 + y1) / 2 - u, v)
    w = (y1 - y0) / 2
    bays(m, F, w, 0, ((6.4, 'sq'), (6.8, 'pedi'), (5.4, 'arch')), 19, pil=0)
    for k in (1, 3):
        Fk = face(k, 8.5, w, px + 8.5, (y0 + y1) / 2)
        bays(m, Fk, 8.5, 0, ((6.4, 'sq'), (6.8, 'pedi'), (5.4, 'arch')), 4, pil=0)
    for i in range(30):   # 총안 대신 둥근 돌 장식 줄
        u = -w + 2 * w * (i + .5) / 30
        m.lathe('white', [(.6, 19), (.45, 20.2), (0, 21.2)], 6, at=F(u, 0, -.6)[:2])
    for u in (0, -28, 28):   # 문 셋
        m.plate('white', F, u - 3.6, u + 3.6, 0, 12.4, 0, .5)
        rounded(m, 'deck', F, u, 0, 4.2, 7.6, .62)
        m.plate('white', F, u - 3.0, u + 3.0, 8.4, 8.8, 0, 2.0)
        parapet(m, 'frame', F, u - 2.8, u + 2.8, 8.8, 1.0, .5, 1.8)
        m.pane('glass', F, u, 9.0, 2.2, 3.0, .6, 0)
    m.plate('white', F, -5, 5, 18.6, 24, -2.4, .4)   # 돌로레스의 종
    rounded(m, 'deck', F, 0, 19.4, 3.0, 4.0, .46)
    p = F(0, 0, .8)
    m.lathe('trim', [(1.0, 20.0), (.8, 21.2), (.4, 22), (0, 22.2)], 12, at=p[:2])
    pediment(m, F, 5, 24, 2.2, -2.4, .8, 'white', 'white', 2.4)
    m.lathe('frame', [(.2, 26), (.12, 36)], 6, at=F(0, 0, -1)[:2])
    q = F(0, 0, -1)
    flag(m, q[0], q[1], 31.6, 35.6, 7, wave=.6)
    # 서쪽 회랑 건물
    for a, b, h, mat in ((-52, -22, 22, 'cream'), (-21.5, 6, 25, 'rose'), (6.5, 34, 21, 'white')):
        m.box(mat, -84, -66, a, b, 0, h)
        F = lambda u, v, e, a=a, b=b: (-66 + e, (a + b) / 2 + u, v)
        hw = (b - a) / 2
        n = 7
        for i in range(n):
            U = lambda u, v, e, i=i: F(-hw + 2 * hw * (i + .5) / n + u, v, e + 3)
            m.arched('stone', U, 2 * hw / n + .01, 6.4, 2 * hw / n * .66, 5.4, 1, 8, None, 0)
        m.plate('stone', F, -hw, hw, 6.4, 7.0, 0, 3.3)
        bays(m, F, hw, 7, tuple([((h - 7) / 4, k) for k in ('pedi', 'sq', 'sq', 'arch')]), n, pil=.24)
        m.box('white', -84.4, -65.4, a - .2, b + .2, h, h + .8)
        if h == 25:
            for yy in (a + 3, b - 3):
                m.lathe('white', [(2.6, h), (2.6, h + 3.4), (3, h + 3.6), (3, h + 4)], 12, at=(-69, yy))
                m.lathe('patina', [(2.7, h + 4), (2.2, h + 5.8), (.8, h + 7), (0, h + 8.6)], 12, at=(-69, yy))
    # 노점 · 나무 · 사람 다니는 광장
    rng = np.random.default_rng(4)
    for i in range(16):
        x, y = -46 + 6.6 * (i % 8) , -54 + 7 * (i // 8)
        if abs(x) < 6:
            continue
        for a, b in ((-1.8, -1.6), (1.8, -1.6), (1.8, 1.6), (-1.8, 1.6)):
            m.beam('frame', (x + a, y + b, .3), (x + a, y + b, 2.9), .14)
        m.frustum(('red', 'sky', 'trim', 'mint', 'rose')[i % 5], rect(x - 2.2, x + 2.2, y - 2, y + 2), rect(x - .1, x + .1, y - .1, y + .1), 2.8, 4.4)
        m.box('deck', x - 1.6, x + 1.6, y - 1.3, y - .7, .3, 1.4)
    for s in (-1, 1):
        for y in (-58, -36, -14, 8, 28):
            lamp(m, s * 54, y, 6, .3)
    for x, y in ((-50, 40), (52, 42), (54, 52), (-52, 52), (-58, 62), (-56, 74)):
        tree(m, x, y, 9, 3)
    for i in range(36):   # 비둘기
        x, y = -30 + 60 * rng.random(), -40 + 66 * rng.random()
        if math.hypot(x, y + 16) > 9:
            m.blob('white', (x, y, .75), (.5, .3, .34), 6, 4)
    return m


def hangangbridge():
    """한강철교 — 나란한 네 다리(A · B · C · D선), 남쪽은 트러스 · 북쪽은 20 m 강판형교, 길이 1,113 m(https://ko.wikipedia.org/wiki/한강철교).
    A · B는 와렌 트러스 외길, C · D는 세 칸 이어진 굽은 트러스 두 길. 트러스와 판형교가 만나는 한 도막만 떼었다. 트러스 칸 길이 · 높이 · 교각은 어림."""
    m = Mesh()
    R = 130.0
    ground(m, 135, -14, 0, 'water', rim=R / 135)
    X1, XT, DZ = 118.0, 46.0, 15.0   # 다리 끝 · 트러스 끝 · 찻길 높이
    # 강가 — 양 끝
    for s in (-1, 1):
        a = math.acos(104 / R)
        arc = [(s * R * .999 * math.cos(t), s * R * .999 * math.sin(t)) for t in np.linspace(-a, a, 23)]
        for p, q in zip(arc, arc[1:]):
            m.quad('grass', (s * 108, 0, 4), (*p, 4), (*q, 4), ((s * 108 + q[0]) / 2, q[1] / 2, 4))
            m.quad('stone', (*p, 0), (*q, 0), (*q, 4), (*p, 4))
        y0, y1 = sorted((arc[0][1], arc[-1][1]))
        pts = [(s * 102, y0 + 3, 0), (s * 102, y1 - 3, 0), (s * 108, y1 - 1, 4), (s * 108, y0 + 1, 4)]
        m.quad('stone', *(pts[::-1] if s > 0 else pts))
        m.box('steel', *sorted((s * 111, s * 116)), -52, 52, 4, 4.3)   # 강변길
        for y in np.arange(-48, 50, 8):
            m.box('white', *sorted((s * 113.4, s * 113.7)), y, y + 3.4, 4.3, 4.36)
        for y in (-54, -47, -36, 42, 50, 56):
            if math.hypot(108.5, y) < R - 4:
                tree(m, s * 109, y, 8, 2.6, 4)
    LINES = ((-31, 'A', 2.6), (-14, 'B', 2.6), (8, 'C', 5.2), (31, 'D', 5.2))
    SP = (XT + X1) / 3   # 트러스 칸
    GP = (X1 - XT) / 4
    trusses = [-X1 + SP * i for i in range(4)]
    girders = [XT + GP * i for i in range(1, 5)]
    for y, name, hw in LINES:
        old = name in 'AB'
        # 교각
        for x in trusses + girders[:-1]:
            big = x in trusses
            if abs(x) > 116:
                continue
            a, b = (3.0 if big else 2.0), hw + (2.4 if big else 1.4)
            oval = lambda g, z, x=x, a=a, b=b: [(x + (a + g) * math.cos(t), y + (b + g) * np.sign(math.sin(t)) * abs(math.sin(t)) ** .7, z) for t in (2 * math.pi * i / 14 for i in range(14))]
            top = DZ - (3.2 if not big else 2.0)
            m.loft('stone', [oval(1.6, -.2), oval(1.4, 2.2), oval(.5, 2.4)], (False, True))
            if old:   # 돌을 쌓은 옛 교각
                for z0 in np.arange(2.4, top - 1, 1.5):
                    z1 = min(z0 + 1.5, top - 1)
                    m.loft('wall', [oval(.35, z0), oval(.35, z1 - .16)])
                    m.loft('stone', [oval(.22, z1 - .16), oval(.22, z1)])
            else:
                m.loft('white', [oval(.3, 2.4), oval(-.1, top - 1)])
            m.loft('cream', [oval(.3, top - 1), oval(.9, top - .8), oval(.9, top)], (False, True))
            for e in (-1, 1):
                m.box('steel', x - .8, x + .8, y + e * hw - .7, y + e * hw + .7, top, DZ - 1.2)
        for x in (-X1, X1):   # 끝 받침
            m.box('stone', *sorted((x, x - np.sign(x) * 5)), y - hw - 2, y + hw + 2, 0, DZ - 1.2)
        # 바닥 · 레일 · 침목
        m.box('steel', -X1, XT, y - hw, y + hw, DZ - 1.2, DZ - .5)
        tracks = (0,) if old else (-2.4, 2.4)
        for ty in tracks:
            for x in np.arange(-X1 + .6, X1, 3.4):
                m.box('deck', x, x + 1.1, y + ty - 1.4, y + ty + 1.4, DZ - .5, DZ - .25)
            for e in (-.75, .75):
                m.beam('steel', (-X1, y + ty + e, DZ - .1), (X1, y + ty + e, DZ - .1), .18, .3)
        # 북쪽 강판형교
        for e in (-1, 1):
            g = y + e * (hw - .3)
            zb, zt = (DZ - 3.0, DZ - .5) if old else (DZ - 1.6, DZ + 1.5)
            for x0 in [XT] + girders[:-1]:
                m.box('patina', x0 + .25, x0 + GP - .25, g - .18, g + .18, zb, zt)
                m.box('patina', x0 + .25, x0 + GP - .25, g - .5, g + .5, zt - .2, zt)
                m.box('patina', x0 + .25, x0 + GP - .25, g - .5, g + .5, zb, zb + .2)
                for i in range(7):
                    x = x0 + .9 + (GP - 1.8) * i / 6
                    m.box('patina', x - .1, x + .1, g - .42, g + .42, zb, zt)
        m.box('patina', XT, X1, y - hw + .3, y + hw - .3, DZ - 1.0, DZ - .5)
        # 트러스
        mat = 'patina' if old else 'steel'
        n = 8 if old else 10
        def top_z(x):
            if old:
                return DZ + 7.6
            t = (x + X1) / (3 * SP)   # 세 칸 이어진 굽은 윗줄 — 교각 위가 높다
            f = t * 3
            near = min(abs(f - 1), abs(f - 2))
            return DZ + 8.4 + 5.2 * max(0, 1 - near * 2) ** 1.4
        for e in (-1, 1):
            g = y + e * (hw + .1)
            for s in range(3):
                x0 = -X1 + SP * s + (.6 if old else 0)
                L = SP - (1.2 if old else 0)
                P = [x0 + L * i / n for i in range(n + 1)]
                m.beam(mat, (P[0], g, DZ - .9), (P[-1], g, DZ - .9), .6, .9)
                if old:   # 와렌 — 이어진 세모
                    for i in range(n):
                        xm = (P[i] + P[i + 1]) / 2
                        m.beam(mat, (P[i], g, DZ - .6), (xm, g, top_z(xm)), .55, .5)
                        m.beam(mat, (xm, g, top_z(xm)), (P[i + 1], g, DZ - .6), .4, .4)
                        if i < n - 1:
                            xn = (P[i + 1] + P[i + 2]) / 2
                            m.beam(mat, (xm, g, top_z(xm)), (xn, g, top_z(xn)), .7, .7)
                        m.beam(mat, (xm, g, DZ - .6), (xm, g, top_z(xm)), .2)
                else:   # 더블 프랫 — 세로대와 겹친 빗대
                    for i in range(n):
                        if not (s == 0 and i == 0):
                            m.beam(mat, (P[i], g, DZ - .6), (P[i], g, top_z(P[i])), .45, .45)
                        za, zb = top_z(P[i]), top_z(P[i + 1])
                        first, last = s == 0 and i == 0, s == 2 and i == n - 1
                        if first:
                            m.beam(mat, (P[0], g, DZ - .6), (P[1], g, zb), .8, .8)
                        elif last:
                            m.beam(mat, (P[i], g, za), (P[i + 1], g, DZ - .6), .8, .8)
                        else:
                            m.beam(mat, (P[i], g, za), (P[i + 1], g, zb), .8, .8)
                            lo = i < n / 2
                            m.beam(mat, *(((P[i], g, za), (P[i + 1], g, DZ - .6)) if lo else ((P[i], g, DZ - .6), (P[i + 1], g, zb))), .4, .34)
                            zm = (za + DZ) / 2
                            m.beam(mat, *(((P[i], g, zm), (P[min(n, i + 1)], g, zb - 1.2)) if not lo else ((P[i], g, zm), (P[i + 1], g, DZ + 1.0))), .26, .26)
        for s in range(3):   # 위 가로보
            for i in range(n + 1):
                x = -X1 + SP * s + SP * (i + (.5 if old else 0)) / n
                if x < XT - 2 and x > -X1 + 2:
                    z = top_z(x)
                    m.beam(mat, (x, y - hw, z), (x, y + hw, z), .34, .4)
                    xn = x + SP / n
                    if xn < XT - 2:
                        m.beam(mat, (x, y - hw, z), (xn, y + hw, top_z(xn)), .2)
    # 열차 — 고속열차(D) · 전철(C) · 무궁화(B) · 화물(A)
    def car(x0, x1, y, mat, band, z=DZ, h=3.7, w=1.45, win=True):
        m.box('frame', x0 + 1.2, x1 - 1.2, y - 1.0, y + 1.0, z + .05, z + .8)
        m.loft(mat, [[(x, y - w, z + .8), (x, y - w, z + h - .5), (x, y - w * .6, z + h), (x, y + w * .6, z + h), (x, y + w, z + h - .5), (x, y + w, z + .8)] for x in (x0 + .25, x1 - .25)], (True, True))
        for e in (-1, 1):
            m.box(band, x0 + .3, x1 - .3, *sorted((y + e * w, y + e * (w + .05))), z + 1.0, z + 1.5)
            if win:
                for i in range(6):
                    a = x0 + 1.4 + (x1 - x0 - 2.8) * i / 6
                    m.box('glass', a, a + (x1 - x0 - 2.8) / 6 - .5, *sorted((y + e * w, y + e * (w + .07))), z + 1.9, z + 2.9)
    for i in range(6):
        car(-70 + 17.6 * i, -53 + 17.6 * i, 5.6, 'white', 'sky')
    for e in (-1, 1):
        m.box('red', -70 + (105.4 if e > 0 else -.02), -70 + (105.6 if e > 0 else .28), 4.4, 6.8, DZ + 1.0, DZ + 1.6)
    def nose(x, y, s, mat, band):   # 고속열차 앞머리
        ring = lambda dx, w, zb, zt: [(x + s * dx, y - w, zb), (x + s * dx, y - w * .95, zt - .6), (x + s * dx, y - w * .5, zt), (x + s * dx, y + w * .5, zt), (x + s * dx, y + w * .95, zt - .6), (x + s * dx, y + w, zb)]
        secs = [ring(0, 1.45, DZ + .8, DZ + 3.7), ring(3, 1.4, DZ + .8, DZ + 3.5), ring(6, 1.2, DZ + .8, DZ + 2.6), ring(8, .8, DZ + .8, DZ + 1.7), ring(8.8, .3, DZ + .9, DZ + 1.3)]
        m.loft(mat, secs if s > 0 else [r[::-1] for r in secs], (False, True))
        m.box('glass', *sorted((x + s * 3.6, x + s * 5.0)), y - .8, y + .8, DZ + 2.4, DZ + 3.35)
    for i in range(6):
        car(-92 + 15 * i, -77.2 + 15 * i, 28.6, 'steel', 'sky')
    nose(-2.4, 28.6, 1, 'sky', 'white')
    nose(-91.8, 28.6, -1, 'sky', 'white')
    for i in range(4):
        car(-30 + 18 * i, -12.6 + 18 * i, -14, ('red', 'red', 'red', 'trim')[i], 'cream')
    for i in range(6):
        x = 20 + 14 * i
        if i == 0:
            car(x - 6, x + 8, -31, 'sky', 'trim')
        else:
            m.box('frame', x - 5.6, x + 7.6, -32.2, -29.8, DZ + .1, DZ + 1.1)
            m.box(('rose', 'mint', 'trim', 'patina', 'red')[i - 1], x - 5, x + 7, -32.3, -29.7, DZ + 1.1, DZ + 3.7)
    # 물 위 — 유람선과 오리배
    x, y = -36, -72
    hull = lambda g, z: [(x + a * g, y + b * g, z) for a, b in ((-18, -4), (12, -4.4), (20, 0), (12, 4.4), (-18, 4))]
    m.loft('white', [hull(.86, -.2), hull(1, 2.8)], (False, True))
    m.loft('sky', [hull(1.005, 1.6), hull(1.008, 2.1)])
    m.box('white', x - 15, x + 10, y - 3.4, y + 3.4, 2.8, 5.8)
    m.box('glass', x - 14.6, x + 10.2, y - 3.55, y + 3.55, 3.5, 5.0)
    m.box('white', x - 11, x + 4, y - 2.8, y + 2.8, 5.8, 8.2)
    m.box('glass', x - 10.6, x + 4.2, y - 2.95, y + 2.95, 6.3, 7.6)
    m.box('red', x - 12, x + 5, y - 3.1, y + 3.1, 8.2, 8.5)
    for i, (x, y) in enumerate(((36, -66), (46, -74), (54, -62), (28, -80), (-70, 66), (-60, 74))):
        m.blob('white', (x, y, .7), (2.0, 1.3, .9), 10, 6)
        m.tube('white', [(x + 1.5, y, 1.0), (x + 2.2, y, 2.3), (x + 2.0, y, 3.2), (x + 2.6, y, 3.4)], [.4, .3, .4, .3], 7)
        m.beam('trim', (x + 2.8, y, 3.35), (x + 3.5, y, 3.2), .3, .2, caps=True)
        m.box(('rose', 'sky', 'mint')[i % 3], x - 1.1, x + .7, y - .9, y + .9, 1.3, 2.6)
    return m


def haechi():
    """해치 — 광화문 앞을 지키는 돌짐승. 목에 방울, 온몸에 비늘, 머리에 뿔 하나(https://ko.wikipedia.org/wiki/해태).
    앞발을 짚고 앉은 모습. 받침과 뒤의 궁궐 담은 어림. 한 칸이 10 cm 다."""
    m = Mesh()
    ground(m, 40, -5, 0, 'stone', rim=.95)
    for i in range(9):   # 바닥 박석
        for j in range(9):
            x, y = -30 + 7.4 * i, -30 + 7.4 * j
            if math.hypot(abs(x) + 3.4, abs(y) + 3.4) < 37.4:
                m.box(('cream', 'wall', 'stone')[(i * 2 + j) % 3], x - 3.4, x + 3.4, y - 3.4, y + 3.4, 0, .22)
    # 받침 — 세 단, 구름 무늬 판
    m.box('stone', -13, 13, -17, 17, 0, 2.0)
    m.box('white', -12, 12, -16, 16, 2.0, 3.0)
    m.box('stone', -10.8, 10.8, -14.8, 14.8, 3.0, 8.4)
    m.loft('white', [[(*p, z) for p in rect(-10.8, 10.8, -14.8, 14.8, g)] for g, z in ((0, 8.2), (1.2, 9.2), (1.2, 10.4), (.4, 10.8))], (False, True))
    for k in range(4):
        F, w = face(k, 10.8, 14.8), 14.8 if k % 2 == 0 else 10.8
        m.plate('white', F, -w + 1.2, w - 1.2, 3.8, 7.6, 0, .16)
        m.plate('stone', F, -w + 1.7, w - 1.7, 4.2, 7.2, .1, .26)
        n = 5 if k % 2 == 0 else 3
        for i in range(n):   # 구름
            u = -w + 2 * w * (i + .5) / n
            for a, b, r in ((-1.2, 0, .8), (0, .35, 1.05), (1.2, 0, .8), (-2.0, -.4, .5), (2.0, -.4, .5)):
                m.loft('white', [disc(F, u + a, 5.6 + b, r, .2, 12), disc(F, u + a, 5.6 + b, r * .8, .55, 12), disc(F, u + a, 5.6 + b, r * .3, .5, 12)], (False, True))
    B = 10.8
    # 몸 — 엉덩이에서 목으로
    spine = np.array([(0, 9.8, 4.0), (0, 8.6, 7.0), (0, 5.2, 10.2), (0, .8, 13.0), (0, -3.0, 16.2), (0, -5.2, 19.6), (0, -6.0, 22.6)]) + np.array([0, 0, B])
    rad = np.array([(5.2, 4.2), (7.0, 6.0), (7.4, 6.6), (6.9, 6.2), (6.3, 5.8), (5.5, 5.2), (4.8, 4.6)])
    T = np.linspace(0, 1, len(spine))
    def at(s, th, g=0.0):
        """몸 겉의 자리 — s 등뼈를 따라(0 엉덩이 → 1 목), th 둘레(0 오른쪽, 90도 등)"""
        c = np.array([np.interp(s, T, spine[:, i]) for i in range(3)])
        a, b = (np.array([np.interp(min(1, max(0, s + e)), T, spine[:, i]) for i in range(3)]) for e in (-.09, .09))
        d = (b - a) / np.linalg.norm(b - a)
        side_ = np.array([1.0, 0, 0])
        up = np.cross(side_, d)
        up = up if up[1] > 0 else -up
        w, h = np.interp(s, T, rad[:, 0]) + g, np.interp(s, T, rad[:, 1]) + g
        n = side_ * math.cos(th) + up * math.sin(th)
        return c + side_ * w * math.cos(th) + up * h * math.sin(th), n, d
    N = 32
    rings = [[tuple(at(s, 2 * math.pi * i / N)[0]) for i in range(N)] for s in np.linspace(0, 1, 26)]
    test = np.cross(np.subtract(rings[8][1], rings[8][0]), np.subtract(rings[9][0], rings[8][0]))
    if np.dot(test, at(8 / 25, 0)[1]) < 0:
        rings = [r[::-1] for r in rings]
    m.loft('stone', rings, (True, True))
    def scale(p, n, down, size, mat):
        """비늘 하나 — 끝이 둥글고 살짝 들린 돌 조각"""
        n, down = n / np.linalg.norm(n), down - n * np.dot(down, n)
        down /= np.linalg.norm(down)
        e = np.cross(n, down)
        q = lambda a, b, c: tuple(p + e * a * size + down * b * size + n * c * size)
        pts = [q(-.5, -.5, .02), q(-.52, .1, .2), q(-.3, .5, .3), q(0, .66, .34), q(.3, .5, .3), q(.52, .1, .2), q(.5, -.5, .02)]
        c = q(0, -.05, .34)
        good = np.dot(np.cross(np.subtract(pts[1], c), np.subtract(pts[2], c)), n) > 0
        for i in range(0, 6, 2):
            a, b, d = pts[i], pts[i + 1], pts[i + 2]
            m.quad(mat, *((c, a, b, d) if good else (c, d, b, a)))
        for a, b in zip(pts[1:5], pts[2:6]):   # 끝의 두께
            a2, b2 = tuple(np.array(a) - n * .24 * size), tuple(np.array(b) - n * .24 * size)
            m.quad('wall', *((a2, b2, b, a) if good else (b2, a2, a, b)))
    for i, s in enumerate(np.linspace(.05, .93, 19)):   # 등과 옆구리
        w = np.interp(s, T, rad[:, 0])
        cnt = int(round(w * 2.75))
        for j in range(cnt):
            th = math.radians(-24) + math.radians(228) * (j + (.5 if i % 2 else 0)) / cnt
            if th > math.radians(204):
                continue
            p, n, d = at(s, th)
            scale(p, n, -d, 1.62, 'white' if (i + j) % 7 else 'cream')
    for i, s in enumerate(np.linspace(.42, .86, 9)):   # 배 — 가로 주름
        a = [at(s, th, .12)[0] for th in np.linspace(math.radians(216), math.radians(324), 9)]
        for p, q in zip(a, a[1:]):
            m.beam('cream', p, q, .5, .62)
    def ball(c, r, mat='stone', n=18, k=10):
        m.blob(mat, (c[0], c[1], c[2] + B), r, n, k)
    def tube(mat, pts, radii, n=10):
        m.tube(mat, [(x, y, z + B) for x, y, z in pts], radii, n)
    def curl(x, y, z, r, mat, s=1, face_=(0, -1, 0)):
        """돌돌 말린 갈기 한 올 — 소용돌이"""
        f = np.array(face_, float)
        f /= np.linalg.norm(f)
        u = np.cross([0, 0, 1.0], f)
        u = u / np.linalg.norm(u) * s
        v = np.array([0, 0, 1.0])
        v = v - f * np.dot(v, f)
        v /= np.linalg.norm(v)
        pts = [np.array([x, y, z]) + (u * math.cos(t) + v * math.sin(t)) * r * (1 - .13 * t) + f * .07 * r * t for t in np.linspace(0, 6.6, 12)]
        tube(mat, [tuple(p) for p in pts], list(np.linspace(.36, .2, 12) * r), 6)
        ball(tuple(np.array([x, y, z]) - f * .1 * r), (r * .85, r * .85, r * .85), mat, 9, 6)
    for s in (-1, 1):
        # 뒷다리
        ball((s * 6.2, 5.6, 5.6), (3.2, 6.0, 5.4))
        for i in range(5):   # 허벅지 비늘
            for j in range(6):
                a, b = math.radians(-35 + 30 * i), math.radians(-60 + 24 * j + 12 * (i % 2))
                n = np.array([s * math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a)])
                p = np.array([s * 6.2, 5.6, 5.6 + B]) + n * np.array([3.2, 6.0, 5.4])
                g = n / np.array([3.2, 6.0, 5.4])
                scale(p, g / np.linalg.norm(g), np.array([0, .3, -1.0]), 1.6, 'white' if (i + j) % 6 else 'cream')
        tube('stone', [(s * 7.0, 2.4, 2.4), (s * 7.2, -.8, 1.6), (s * 7.2, -3.0, 1.4)], [2.3, 1.9, 1.7], 14)
        for i in range(4):
            ball((s * 7.2 - 1.5 + 1.0 * i, -4.5, 1.0), (.62, 1.2, 1.05), 'white', 9, 6)
            m.lathe('cream', [(.26, .3 + B), (0, .9 + B)], 5, at=(s * 7.2 - 1.5 + 1.0 * i, -5.7))
        # 앞다리
        tube('stone', [(s * 4.4, -3.6, 14.6), (s * 5.0, -6.0, 10.4), (s * 5.0, -7.0, 6.0), (s * 4.9, -7.6, 2.4), (s * 4.9, -8.0, 1.2)], [3.0, 2.8, 2.2, 2.0, 2.2], 16)
        for i in range(4):
            ball((s * 4.9 - 1.65 + 1.1 * i, -10.0, 1.15), (.7, 1.5, 1.2), 'white', 10, 6)
            m.lathe('cream', [(.3, .3 + B), (0, 1.0 + B)], 5, at=(s * 4.9 - 1.65 + 1.1 * i, -11.5))
        for i in range(3):   # 다리 뒤 불꽃 갈기
            z = 11.6 - 2.7 * i
            tube('white', [(s * 6.4, -4.4 + .2 * i, z), (s * 8.0, -3.4, z + .5), (s * 8.7, -2.2, z + 1.8), (s * 8.3, -1.4, z + 3.0)], [1.0, .9, .6, .14], 8)
            curl(s * 7.0, -6.2, z + .4, .85, 'cream', s, (s, -.3, 0))
        for i in range(4):
            for j in range(3):
                a = (-.5 + .5 * j)
                p = np.array([s * 5.0 + 2.55 * math.sin(a) * .9 * s, -6.5 - 2.4 * math.cos(a) + .18 * (4 - i), 6.4 + 1.6 * i + B])
                scale(p, np.array([s * math.sin(a), -math.cos(a), .06]), np.array([0, 0, -1.0]), 1.4, 'white')
    # 꼬리 — 등에 붙어 오르는 불꽃
    for dx, h, r in ((0, 11.5, 1.5), (-2.0, 8.8, 1.1), (2.0, 8.8, 1.1), (-3.6, 6.4, .8), (3.6, 6.4, .8)):
        tube('white', [(dx * .4, 13.0, 3.4), (dx * .8, 14.4, 5.4), (dx, 13.8, h * .72 + 1.4), (dx * 1.15, 12.2, h + 1.6)], [r, r * 1.1, r * .8, .12], 9)
        curl(dx * .9, 15.0, h * .55 + 1.0, r * .75, 'cream', 1 if dx >= 0 else -1, (0, 1, 0))
    # 머리
    H = np.array([0, -8.6, 24.8])
    P = lambda x, y, z: tuple(H + np.array([x, y, z]))
    ball(P(0, .4, .6), (6.2, 5.6, 5.4), 'stone', 26, 14)
    ball(P(0, -4.2, -1.6), (4.7, 3.6, 2.8), 'stone', 22, 10)   # 주둥이
    ball(P(0, -3.4, -4.3), (4.2, 3.2, 1.5), 'stone', 20, 8)   # 아래턱
    for s in (-1, 1):
        ball(P(s * 1.9, -7.0, -1.2), (2.2, 1.3, 1.5), 'white', 14, 8)   # 볼록한 윗입술
        ball(P(s * 1.05, -7.6, .55), (1.05, .8, .75), 'white', 12, 7)   # 콧방울
        ball(P(s * .95, -8.32, .5), (.36, .2, .3), 'deck', 8, 5)
        # 왕방울 눈
        ball(P(s * 2.7, -4.7, 2.5), (1.85, 1.3, 1.75), 'cream', 16, 9)
        ball(P(s * 2.75, -5.35, 2.5), (1.35, .95, 1.3), 'white', 14, 8)
        ball(P(s * 2.75, -6.05, 2.45), (.82, .36, .82), 'deck', 12, 7)
        tube('white', [P(s * .7, -5.4, 4.0), P(s * 2.2, -5.5, 5.0), P(s * 4.2, -4.6, 5.0), P(s * 5.6, -3.2, 6.2)], [.6, .85, .8, .14], 9)   # 눈썹
        curl(*P(s * 4.9, -4.0, 3.6), .8, 'cream', s, (s * .7, -1, 0))
        # 귀
        tube('stone', [P(s * 5.2, -.4, 3.4), P(s * 7.0, -.2, 4.2), P(s * 8.3, .2, 3.4), P(s * 8.7, .3, 2.2)], [1.1, 1.3, .9, .2], 10)
        ball(P(s * 7.2, -1.3, 3.6), (1.0, .4, .7), 'rose', 9, 5)
        # 뺨 · 턱 갈기
        for i, (a, b, c, r) in enumerate(((5.7, -2.2, .4, 1.25), (5.8, -1.6, -2.2, 1.25), (4.9, -2.4, -4.6, 1.15), (6.4, .8, 1.6, 1.3), (6.5, 1.2, -1.2, 1.3), (5.8, 1.4, -3.8, 1.2), (3.0, -4.6, -5.8, 1.0), (1.0, -5.4, -6.1, .95))):
            curl(*P(s * a, b, c), r, 'white' if i % 2 else 'cream', s, (s * (1 if a > 4 else .25), -.7 if b < 0 else -.1, 0))
    # 뒷머리 갈기 — 세 줄
    for i, (r, z, n) in enumerate(((4.4, 5.0, 5), (5.4, 2.2, 6), (5.6, -.8, 6))):
        for j in range(n):
            t = math.radians(20 + 140 * j / (n - 1))
            curl(*P(r * math.cos(t) * 1.05, .6 + r * math.sin(t), z), 1.25, ('white', 'cream')[(i + j) % 2], 1 if j % 2 else -1, (math.cos(t), math.sin(t), .1))
    # 입 — 씩 웃는 이와 송곳니
    lips = [P(x, -6.9 - .75 * math.cos(x / 4.4 * 1.45), -3.0 + .055 * x * x) for x in np.linspace(-4.2, 4.2, 15)]
    for p, q in zip(lips, lips[1:]):
        m.beam('deck', (p[0], p[1], p[2] + B), (q[0], q[1], q[2] + B), .5, .95)
    for i, p in enumerate(lips[2:-2]):
        m.box('white', p[0] - .24, p[0] + .24, p[1] - .42, p[1] + .1, p[2] + B - .02, p[2] + B + .46)
    for s in (-1, 1):
        for x, z, h in ((2.75, -2.9, -1.0), (2.2, -3.0, .9)):
            q = P(s * x, -7.35, z)
            m.beam('white', (q[0], q[1], q[2] + B), (q[0] + s * .1, q[1] - .1, q[2] + B + h * .5), .5, .5)
            m.beam('white', (q[0] + s * .1, q[1] - .1, q[2] + B + h * .5), (q[0] + s * .2, q[1] - .1, q[2] + B + h), .28, .28, caps=True)
    # 뿔 하나
    tube('cream', [P(0, -2.6, 5.4), P(0, -3.0, 7.2), P(0, -2.6, 9.2), P(0, -1.4, 11.0), P(0, .2, 12.0)], [1.15, 1.0, .8, .5, .1], 12)
    for i in range(5):
        t = i / 5
        p = P(0, -2.75 + .35 * t ** 2, 6.2 + 3.6 * t)
        m.lathe('trim', [(1.02 - .32 * t, p[2] + B - .14), (1.14 - .32 * t, p[2] + B), (1.02 - .32 * t, p[2] + B + .14)], 12, at=p[:2])
    # 목걸이와 방울
    neck = [np.array([5.9 * math.cos(t), -4.9 + 5.3 * math.sin(t), 18.4 + 1.9 * math.sin(t)]) for t in np.linspace(0, 2 * math.pi, 41)]
    for i, (p, q) in enumerate(zip(neck, neck[1:])):
        m.beam('red', (p[0], p[1], p[2] + B), (q[0], q[1], q[2] + B), 1.0, 1.0)
        if i % 4 == 0:
            m.blob('trim', (p[0] * 1.08, (p[1] + 4.9) * 1.08 - 4.9, p[2] + B), (.45, .45, .45), 8, 5)
    ball((0, -11.4, 15.2), (1.7, 1.6, 1.7), 'trim', 18, 10)
    m.lathe('trim', [(1.72, 15.0 + B), (1.86, 15.2 + B), (1.72, 15.4 + B)], 18, at=(0, -11.4))
    ball((0, -11.2, 17.0), (.5, .45, .5), 'trim', 8, 5)
    m.beam('frame', (0, -12.96, 14.0 + B), (0, -12.7, 14.9 + B), .34, .3)
    ball((0, -12.85, 14.95), (.36, .3, .36), 'frame', 8, 5)
    # 뒤 — 궁궐 돌담
    y0, y1, w = 23.5, 27.5, 24.0
    for j in range(6):
        z0 = 2.4 * j
        n = 8 + j % 2
        for i in range(n):
            a, b = -w + 2 * w * i / n, -w + 2 * w * (i + 1) / n
            m.box(('stone', 'wall', 'cream')[(i * 2 + j) % 3], a + .12, b - .12, y0 + .1 * j, y1 - .1 * j, z0 + .1, z0 + 2.4)
    m.box('wall', -w + .1, w - .1, y0 + .7, y1 - .7, 0, 14.4)
    m.box('red', -w, w, y0 + .4, y1 - .4, 14.4, 16.2)
    m.box('patina', -w - .3, w + .3, y0 - .2, y1 + .2, 16.2, 16.8)
    m.frustum('roof', rect(-w - 1, w + 1, y0 - 1.6, y1 + 1.6), rect(-w - 1, w + 1, 25.1, 25.9), 16.8, 20.2)
    m.box('wall', -w - 1.2, w + 1.2, 24.9, 26.1, 20.1, 21.0)
    for i in range(33):   # 기왓골과 막새
        x = -w - .6 + (2 * w + 1.2) * i / 32
        for s, y in ((-1, y0 - 1.6), (1, y1 + 1.6)):
            m.beam('roof', (x, y, 17.0), (x, 25.5 + s * .5, 20.3), .55, .5)
            m.blob('trim', (x, y + s * .1, 16.95), (.34, .16, .34), 7, 4)
    for x, y in ((-30, 14), (30, 14), (-31, 5), (31, 5)):
        tree(m, x, y, 15, 4.4, 0, 'rose' if y > 10 else 'leaf')
    return m


def facing(m, mat, a, b, c, d, out):
    """바깥(out)을 보도록 차례를 맞춰 네모를 놓는다"""
    n = np.cross(np.subtract(b, a), np.subtract(c, a)) + np.cross(np.subtract(c, a), np.subtract(d, a))
    m.quad(mat, *((a, b, c, d) if np.dot(n, out) >= 0 else (d, c, b, a)))


def spot(cx, cy, ang=0.0):
    """집 한 채의 자리 — (u 앞면을 따라, v 뒤로, z)"""
    c, s = math.cos(ang), math.sin(ang)
    return lambda u, v, z=0.0: (cx + u * c - v * s, cy + u * s + v * c, z)


def terrain(m, R, f, mat, inner=None, c=(0.0, 0.0), nr=12, nt=72, side='rock'):
    """비탈진 땅 — f(x, y) 높이, inner 를 주면 그 자리(연못)를 비운다"""
    hole = inner is not None
    inner = inner or [(c[0] + .02 * math.cos(2 * math.pi * i / nt), c[1] + .02 * math.sin(2 * math.pi * i / nt)) for i in range(nt)]
    rows = [[] for _ in range(nr + 1)]
    for p in inner:
        d = np.subtract(p, c) / np.linalg.norm(np.subtract(p, c))
        b = d @ np.array(c)
        o = np.array(c) + d * (-b + math.sqrt(b * b - c[0] ** 2 - c[1] ** 2 + R * R))
        for i in range(nr + 1):
            x, y = np.array(p) + (o - p) * (i / nr)
            rows[i].append((x, y, f(x, y)))
    n = len(inner)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            q = a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]
            x, y, z = np.mean(q, axis=0)
            facing(m, mat(x, y, z), *q, (0, 0, 1))
    for row, mt, s in ((rows[-1], side, 1),) + (((rows[0], 'stone', -1),) if hole else ()):
        for p, q in zip(row, row[1:] + row[:1]):
            facing(m, mt, (*p[:2], 0), (*q[:2], 0), q, p, (s * (p[0] - c[0]), s * (p[1] - c[1]), 0))


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def giwa(m, T, w, d, z, rise, over=.9, ov=1.0, hip=0.0, sg=.5, step=.65, lift=.4, tile='roof', ridge='wall', seg=2, edge='cream', gable='white'):
    """골이 진 기와지붕 — hip 0 이면 맞배, sg < 1 이면 팔작, sg = 1 이면 우진각"""
    L, D = w / 2 + over, d / 2 + ov
    sg = sg if hip else 1.0
    lh = lambda s: L - hip * min(1, s / sg)
    zz = lambda t, s: z + rise * (.5 * s + .5 * s * s) + lift * abs(t) ** 3 * (1 - s) ** 2
    ss = np.linspace(0, 1, seg + 1)
    O = np.array(T(0, 0, 0))
    ax = lambda u, v, k=0.0: np.array(T(u, v, 0)) - O + np.array([0, 0, k])
    def slope(P, half, out, along, s_end, n):
        """P(가로 자리, s) — 바탕 면과 기왓골"""
        ts = np.linspace(-1, 1, n)
        for s0, s1 in zip(ss, ss[1:]):
            if s1 > s_end + 1e-6:
                break
            for a, b in zip(ts, ts[1:]):
                facing(m, tile, P(a * half(s0), s0), P(b * half(s0), s0), P(b * half(s1), s1), P(a * half(s1), s1), out)
        k = int(half(0) / step)
        up, e = np.array([0, 0, .2 * step + .03]), along * step * .27
        for i in range(-k, k + 1):
            x = i * step
            for s0, s1 in zip(ss, ss[1:]):
                if s1 > s_end + 1e-6 or abs(x) > half(s0):
                    break
                if abs(x) > half(s1):   # 추녀에 걸리는 골은 거기까지만
                    s1 = s0 + (s1 - s0) * (half(s0) - abs(x)) / (half(s0) - half(s1))
                a, b = np.array(P(x, s0)), np.array(P(x, s1))
                facing(m, tile, a - e, b - e, b + up, a + up, out - along)
                facing(m, tile, a + up, b + up, b + e, a + e, out + along)
        low = [np.array(P(t * half(0), 0)) for t in ts]
        for a, b in zip(low, low[1:]):
            facing(m, edge, a - (0, 0, .24), b - (0, 0, .24), b, a, out * (1, 1, 0))
        return low
    for sd in (-1, 1):
        low = slope(lambda u, s: T(u, sd * D * (1 - s), zz(u / lh(s), s)), lh, ax(0, sd, 1), ax(1, 0), 1.0, 7)
        for a, b, t0, t1 in zip(low, low[1:], np.linspace(-1, 1, 7), np.linspace(-1, 1, 7)[1:]):   # 처마 밑
            facing(m, 'deck', a - (0, 0, .24), b - (0, 0, .24), T(t1 * w / 2, sd * d / 2, z + .1), T(t0 * w / 2, sd * d / 2, z + .1), (0, 0, -1))
    for e in (-1, 1):
        if hip:
            low = slope(lambda v, s: T(e * lh(s), v, zz(v / (D * (1 - s) + 1e-9), s)), lambda s: D * (1 - s) + 1e-9, ax(e, 0, 1), ax(0, 1), sg, 5)
            for a, b, t0, t1 in zip(low, low[1:], np.linspace(-1, 1, 5), np.linspace(-1, 1, 5)[1:]):
                facing(m, 'deck', a - (0, 0, .24), b - (0, 0, .24), T(e * w / 2, t1 * d / 2, z + .1), T(e * w / 2, t0 * d / 2, z + .1), (0, 0, -1))
        g0 = sg if hip else 0
        if g0 < 1:   # 합각
            u, h0, v0 = e * (lh(1) - (.25 if hip else over * .75)), zz(0, g0), D * (1 - g0) * .96
            facing(m, gable, T(u, -v0, h0), T(u, v0, h0), T(u, 0, zz(0, 1)), T(u, -v0 / 2, (h0 + zz(0, (1 + g0) / 2)) / 2 + .02), ax(e, 0))
        for sd in (-1, 1):   # 추녀마루 · 내림마루
            pts = [T(e * lh(s), sd * D * (1 - s), zz(1, s) + .12) for s in ss]
            for p, q in zip(pts, pts[1:]):
                m.beam(ridge, p, q, .3 + .1 * step, .34, caps=True)
    top = [T(t * lh(1), 0, zz(0, 1) + .16 + lift * .7 * abs(t) ** 3) for t in np.linspace(-1, 1, 6)]
    for p, q in zip(top, top[1:]):
        m.beam(ridge, p, q, .34 + .12 * step, .5 + .1 * step, caps=True)


def timber(m, T, w, d, z, h, nu, nv, kind, post='deck', head=None, r=.16, sill='stone'):
    """나무 기둥 집의 몸 — kind(면, 칸): open · win 창 · door 살문 · low 아래 돌 위 흰 벽"""
    c = [T(a, b)[:2] for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    for k in range(4):
        F, hw = wall(c[k], c[(k + 1) % 4])
        n = nu if k % 2 == 0 else nv
        b = 2 * hw / n
        Q = lambda mat, u0, u1, v0, v1, e: m.quad(mat, F(u0, v0, e), F(u1, v0, e), F(u1, v1, e), F(u0, v1, e))
        for i in range(n):
            u, kd = -hw + b * (i + .5), kind(k, i)
            if kd != 'open':
                Q('white', u - b / 2, u + b / 2, z, z + h, -.06)
                if kd == 'low':
                    Q(sill, u - b / 2, u + b / 2, z, z + h * .45, 0)
                    Q('deck', u - b * .2, u + b * .2, z + h * .56, z + h * .82, 0)
                    Q('glass', u - b * .16, u + b * .16, z + h * .6, z + h * .78, .04)
                else:
                    lo, x = (.3, .3) if kd == 'win' else (.04, .42)
                    Q(post, u - b * x, u + b * x, z + h * lo, z + h * .84, 0)
                    for s in (-1, 1):
                        Q('glass', u + min(0, s) * b * x * .9 + .04, u + max(0, s) * b * x * .9 - .04, z + h * lo + .1, z + h * .84 - .1, .04)
                        m.beam(post, F(u + s * b * x * .45, z + h * lo, .06), F(u + s * b * x * .45, z + h * .84, .06), .07)
                    m.beam(post, F(u - b * x, z + h * .56, .06), F(u + b * x, z + h * .56, .06), .07)
            m.beam(post, F(-hw + b * i, z, 0), F(-hw + b * i, z + h, 0), 2 * r)
        m.beam(head or post, F(-hw, z + h - .16, 0), F(hw, z + h - .16, 0), 2 * r, .34)


def plinth(m, mat, T, w, d, z0, z1, g=.5):
    c = [T(a, b)[:2] for a, b in ((-w / 2 - g, -d / 2 - g), (w / 2 + g, -d / 2 - g), (w / 2 + g, d / 2 + g), (-w / 2 - g, d / 2 + g))]
    m.frustum(mat, c, c, z0, z1)


def citywall():
    """한양도성 — 1396년, 네 산의 능선을 따라 두른 18.6 km 성벽(https://ko.wikipedia.org/wiki/한양도성).
    문은 숭례문 꼴(앞 5칸 · 옆 2칸 · 이층 우진각)로 하나, 산세와 성벽 길이는 어림해 한 무대에 모았다."""
    m = Mesh()
    R = 72.0
    ground(m, 76, -8, 0, 'stone', rim=R / 76)
    def f(x, y):
        z = 30 * math.exp(-((x + 54) / 25) ** 2 - ((y - 27) / 34) ** 2) + 23 * math.exp(-((x - 57) / 24) ** 2 - ((y - 22) / 32) ** 2)
        z += 34 * math.exp(-((x - 4) / 36) ** 2 - ((y - 74) / 22) ** 2)
        return .4 + z * ease((math.hypot(x, y * 1.15) - 17) / 24)
    road = lambda x, y: abs(x) < 7 and y < 46
    terrain(m, R * .999, f, lambda x, y, z: 'rock' if z > 19 and math.sin(x * .3) * math.cos(y * .23) > .45 else 'leaf' if z > 10 else 'grass', nr=17, nt=84)
    for i in range(26):   # 문을 지나는 길
        a, b = -71.6 + 4.2 * i, -71.6 + 4.2 * (i + 1)
        for u0, u1, mt in ((-5, -1.6, 'cream'), (-1.6, 1.6, 'wall'), (1.6, 5, 'cream')):
            m.quad(mt, *[(u, y, f(0, y) + .14) for u, y in ((u0, a), (u1, a), (u1, b), (u0, b))])
    # 성벽 — 산을 타고 오르는 두 갈래
    rng = np.random.default_rng(3)
    path = {-1: [(-14, 0), (-23, 1), (-33, 5), (-43, 12), (-51, 21), (-57, 31), (-59, 41)], 1: [(14, 0), (23, 0), (33, 3), (43, 9), (53, 17), (60, 27), (62, 36)]}
    for s, ps in path.items():
        ps = np.array(ps, float)
        t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ps, axis=0), axis=1))])
        n = int(t[-1] / 3.4)
        P = np.stack([np.interp(np.linspace(0, t[-1], n + 1), t, ps[:, i]) for i in (0, 1)], 1)
        for i in range(1, n):   # 모퉁이를 눅인다
            P[i] = (P[i - 1] + 2 * P[i] + P[min(n, i + 1)]) / 4
        for i in range(n):
            a, b = P[i], P[i + 1]
            d = (b - a) / np.linalg.norm(b - a)
            nrm = np.array([d[1], -d[0]]) * s   # 바깥(앞)쪽
            za, zb = f(*a), f(*b)
            zt = max(za, zb) + 6.2
            for j in range(4):   # 켜마다 다른 돌
                h0, h1 = j / 4, (j + 1) / 4
                lo = min(za, zb) - 1.5
                g = lambda p, h: (*(p + nrm * (2.0 - .7 * h)), lo + (zt - lo) * h)
                mid = (a + b) / 2
                for p, q in ((a, mid), (mid, b)):
                    facing(m, ('stone', 'wall', 'cream', 'stone', 'rock')[int(rng.integers(0, 5))], g(p, h0), g(q, h0), g(q, h1), g(p, h1), (*nrm, 0))
            back = lambda p, z: (*(p - nrm * 1.3), z)
            fr = lambda p, z: (*(p + nrm * 1.3), z)
            facing(m, 'stone', back(a, za - 1), back(b, zb - 1), back(b, zt), back(a, zt), (*-nrm, 0))
            facing(m, 'cream', back(a, zt), back(b, zt), fr(b, zt), fr(a, zt), (0, 0, 1))
            for p, sg in ((a, -1), (b, 1)):   # 층진 옆
                facing(m, 'wall', fr(p, zt - 4), back(p, zt - 4), back(p, zt), fr(p, zt), (*(d * sg), 0))
            u, v = a + d * .25 + nrm * .85, b - d * .25 + nrm * .85   # 여장과 지붕돌
            m.beam('wall', (*u, zt + .7), (*v, zt + .7), .8, 1.4, caps=True)
            m.beam('stone', (*(u - d * .12), zt + 1.5), (*(v + d * .12), zt + 1.5), 1.2, .28, caps=True)
    # 숭례문 꼴 문
    W, HD, H = 14.5, 6.6, 8.4
    for s in (-1, 1):
        m.box('stone', *sorted((s * 3.6, s * W)), -HD, HD, 0, H)
    F = lambda u, v, d: (u, -HD - d, v)
    B = lambda u, v, d: (-u, HD + d, v)
    for G, dep in ((F, 2 * HD), (B, .3)):
        m.arched('stone', G, 7.21, H, 5.4, 6.8, dep, 10)
        for j in range(11):   # 홍예돌
            t = math.pi * j / 10
            m.beam('white', G(2.75 * math.cos(t), 4.1 + 2.75 * math.sin(t), .1), G(3.4 * math.cos(t), 4.1 + 3.4 * math.sin(t), .1), .7, .24)
        for i in range(1, 8):
            z = H * i / 8
            for s in (-1, 1):
                m.plate('wall', G, *sorted((s * 3.7, s * W)), z - .05, z + .05, 0, .05)
                for q in range(5):
                    u = s * (4.6 + 2.1 * q + (i % 2))
                    m.plate('wall', G, u - .05, u + .05, z - H / 8, z, 0, .05)
        for s in (-1, 1):   # 열린 문짝
            m.box('deck', *sorted((s * 2.5, s * 2.72)), 1.0, 3.6, 0, 4.6)
    m.box('white', -W - .4, W + .4, -HD - .4, HD + .4, H, H + .5)
    for k in range(4):   # 낮은 벽돌 담과 기와
        G, w = face(k, W, HD), HD if k % 2 == 0 else W
        m.plate('rose', G, -w, w, H + .5, H + 1.9, -.6, 0)
        m.beam('roof', G(-w - .2, H + 2.0, -.3), G(w + .2, H + 2.0, -.3), 1.1, .3, caps=True)
        m.beam('wall', G(-w - .1, H + 2.25, -.3), G(w + .1, H + 2.25, -.3), .4, .3, caps=True)
    T = spot(0, 0)
    opn = lambda k, i: 'open'
    def storey(w, d, z, h):
        timber(m, T, w, d, z, h, 5, 2, opn, 'red', 'patina', .26)
        m.box('deck', -w / 2 + 1.4, w / 2 - 1.4, -d / 2 + 1.2, d / 2 - 1.2, z, z + h + 1)
        for k in range(4):
            G, hw = face(k, w / 2, d / 2), d / 2 if k % 2 == 0 else w / 2
            m.beam('patina', G(-hw, z + h - .7, .1), G(hw, z + h - .7, .1), .3, .4)
            m.beam('sky', G(-hw, z + h + .1, .3), G(hw, z + h + .1, .3), .7, .34)
            c = 10 if k % 2 else 4
            for i in range(c + 1):   # 공포
                u = -hw + 2 * hw * i / c
                m.beam('trim' if i % 2 else 'red', G(u, z + h - .2, 0), G(u, z + h + .5, 1.1), .34, .34, caps=True)
            m.beam('red', G(-hw, z + 1.0, 0), G(hw, z + 1.0, 0), .16, .2)
            m.beam('patina', G(-hw, z + .5, 0), G(hw, z + .5, 0), .1, .8)
    z = H + .5
    storey(20, 8.6, z, 4.2)
    giwa(m, T, 20, 8.6, z + 4.7, 3.0, 2.3, 2.3, 5.2, 1.0, .72, .9, seg=3)
    z += 6.4
    storey(17.4, 6.4, z, 3.0)
    giwa(m, T, 17.4, 6.4, z + 3.5, 4.4, 2.4, 2.4, 4.6, 1.0, .72, 1.0, seg=3)
    for e in (-1, 1):
        m.blob('trim', (e * 6.4, 0, z + 9.0), (.5, .45, .8), 8, 5)
    # 성 안 — 기와집 몇 채
    for i, (x, y, a) in enumerate(((-17, 17, .1), (-29, 21, 1.3), (-15, 28, .2), (17, 16, -.1), (29, 18, 1.7), (18, 27, 0), (-25, 33, .1), (31, 30, .2), (12, 38, .1), (-12, 39, 0))):
        T, z = spot(x, y, a), f(x, y)
        plinth(m, 'stone', T, 10, 5, z - 2, z + .6)
        timber(m, T, 10, 5, z + .6, 2.6, 4, 2, lambda k, i: ('win', 'door', 'low')[(k + i) % 3])
        giwa(m, T, 10, 5, z + 3.2, 2.3, 1, 1.1, 1.6, .5, .8, .4)
    k = 0
    while k < 105:   # 솔숲
        a, r = rng.random() * 2 * math.pi, 26 + 44 * rng.random()
        x, y = r * math.cos(a), r * math.sin(a)
        z = f(x, y)
        if road(x, y) or z < 5 and k % 5 or min(np.min(np.linalg.norm(np.array(p) - (x, y), axis=1)) for p in path.values()) < 7 or abs(y - 26) < 18 and abs(x) < 36 or any(abs(x - np.interp(y, [p[1] for p in ps], [p[0] for p in ps])) < 8 for ps in path.values() if ps[0][1] < y < ps[-1][1]):
            continue
        tree(m, x, y, 5 + 2.6 * rng.random(), 2.0, z - .3, 'rose' if k % 13 == 0 else 'leaf')
        k += 1
    for s in (-1, 1):
        for y in (-18, -31, -44, -57):
            lamp(m, s * 7, y, 4.2, .4)
            tree(m, s * 12, y - 5, 7, 2.4, .3)
    return m


def huwon():
    """창덕궁 후원 부용지 — 네모 연못과 둥근 섬, 앞의 부용정(열십자 정자), 계단 위 어수문과 주합루, 오른쪽 영화당(https://ko.wikipedia.org/wiki/창덕궁_후원).
    건물 자리는 실제 차례대로, 크기와 언덕은 어림."""
    m = Mesh()
    R = 50.0
    ground(m, 53, -6, 0, 'water', rim=R / 53)
    X, Y0, Y1 = 16.0, -23.0, 5.0
    c = (0.0, -9.0)
    def f(x, y):
        return 1.3 + 8.4 * ease((y - 10) / 15) + 8 * ease((y - 27) / 20) + 5 * ease((abs(x) - 25) / 20) * ease((y + 26) / 30)
    per = [(-X + 2 * X * i / 14, Y0) for i in range(14)] + [(X, Y0 + (Y1 - Y0) * i / 14) for i in range(14)] + [(X - 2 * X * i / 14, Y1) for i in range(14)] + [(-X, Y1 - (Y1 - Y0) * i / 14) for i in range(14)]
    yard = lambda x, y: 12 < abs(x) < 24 and -26 < y < 9 or abs(x) < 24 and (5 < y < 9 or -27 < y < -23)
    terrain(m, R * .999, f, lambda x, y, z: 'cream' if yard(x, y) else 'grass', per, c, 14)
    for a, b, p, q in ((-X - .7, X + .7, Y0 - .7, Y0), (-X - .7, X + .7, Y1, Y1 + .7), (-X - .7, -X, Y0, Y1), (X, X + .7, Y0, Y1)):   # 장대석
        m.box('white', a, b, p, q, .9, 1.5)
    # 둥근 섬
    m.lathe('stone', [(4.4, 0), (4.4, 1.0), (4.0, 1.1)], 28, at=(0, -7))
    m.lathe('grass', [(4.0, 1.1), (2, 1.6), (0, 1.8)], 28, at=(0, -7))
    m.tube('deck', [(0, -7, 1.5), (.6, -7.1, 3.4), (-.2, -7, 5.2), (.5, -6.9, 7)], [.4, .32, .26, .14], 7)
    for dx, dy, z, r in ((.8, -.4, 4.4, 2.0), (-1.2, .5, 5.8, 2.1), (.6, 0, 7.3, 1.9)):
        m.blob('leaf', (dx, -7 + dy, z), (r, r, r * .42), 11, 6)
    for x, y in ((-10, -5), (-11.4, -7), (-9, -8.4), (10, -12), (11.6, -10), (9, -14), (-7, -16), (12, 0), (10.4, 1.6), (-12, 1), (7, -2), (-12.6, -13)):   # 연잎 · 연꽃
        m.lathe('leaf', [(1.2, .06), (1.1, .2), (0, .14)], 9, at=(x, y))
        m.blob('rose', (x + .5, y - .4, .75), (.38, .38, .45), 7, 4)
    red = dict(post='red', head='patina', r=.17)
    def open_(k, i):
        return 'open'
    # 부용정 — 열십자, 두 다리는 물속에
    T, S = spot(0, -23.6), spot(0, -23.0, math.pi / 2)
    z = 2.5
    for sx in (-1, 1):
        for y in (-18.4, -20.2):
            m.beam('white', (sx * 1.5, y, 0), (sx * 1.5, y, z), .6)
    for T_, w, d in ((T, 9.6, 3.6), (S, 10.4, 3.6)):
        plinth(m, 'deck', T_, w, d, z - .3, z, .7)
        timber(m, T_, w, d, z, 2.9, 5, 2, lambda k, i: 'door' if (k % 2 == 1) else 'open' if i in (0, 4) else 'door', **red)
        cs = [T_(a, b)[:2] for a, b in ((-w / 2 - .6, -d / 2 - .6), (w / 2 + .6, -d / 2 - .6), (w / 2 + .6, d / 2 + .6), (-w / 2 - .6, d / 2 + .6))]
        for k in range(4):
            F, hw = wall(cs[k], cs[(k + 1) % 4])
            parapet(m, 'patina', F, -hw, hw, z, .7, .6)
        giwa(m, T_, w, d, z + 3.0, 2.2, 1.1, 1.2, 1.9, .5, .56, .7)
    m.blob('white', (0, -23.3, z + 5.6), (.5, .5, .8), 10, 6)
    m.box('stone', -3, 3, -27.4, -25.6, 1.2, 2.2)
    # 꽃계단 다섯 단 · 가운데 돌계단
    for i in range(5):
        y, zt = 11.0 + 2.5 * i, 2.9 + 1.5 * i
        m.box('stone', -19, 19, y, y + 14, 1, zt)
        m.box('white', -19.2, 19.2, y - .2, y + .3, zt - .3, zt)
        for j in range(15):
            x = -18 + 36 * j / 14
            if abs(x) > 3.2:
                m.blob(('leaf', 'rose', 'leaf', 'red', 'trim')[(i * 2 + j) % 5], (x, y + 1.3, zt + .35), (.95, .62, .62), 7, 4)
    top = 8.9
    for i in range(18):
        m.box('white', -2.4, 2.4, 9.8 + .72 * i, 23, 1, 1.3 + (top - 1.3) * (i + 1) / 18)
    for s in (-1, 1):
        m.beam('stone', (s * 2.7, 9.6, 1.9), (s * 2.7, 22.6, top + .5), .5, .9, caps=True)
    # 어수문 — 가운데 큰 문, 양옆 작은 문, 취병(대나무 울)
    T = spot(0, 9.0)
    for u in (-1.7, 1.7):
        m.lathe('red', [(.28, 1.3), (.25, 5.4)], 9, at=(u, 9))
    for zz, mt in ((5.2, 'patina'), (4.7, 'trim'), (4.3, 'sky')):
        m.beam(mt, (-2.2, 9, zz), (2.2, 9, zz), .5, .34, caps=True)
    giwa(m, T, 4.2, 1.6, 5.5, 1.8, .9, .9, 1.4, .5, .42, .7)
    for s in (-1, 1):
        T = spot(s * 4.4, 9.2)
        for u in (-.9, .9):
            m.beam('red', T(u, 0, 1.3), T(u, 0, 3.4), .26)
        giwa(m, T, 2.0, 1.0, 3.4, .9, .5, .6, 0, 1, .4, .3)
        m.box('leaf', *sorted((s * 5.8, s * 17)), 9.0, 9.6, 1.2, 3.0)
        m.box('trim', *sorted((s * 5.8, s * 17)), 8.95, 9.65, 3.0, 3.15)
    # 주합루 — 이층
    T = spot(0, 27.4)
    plinth(m, 'white', T, 16.6, 8.6, top - 2, top + .9, 1.2)
    z = top + .9
    timber(m, T, 16.6, 8.6, z, 3.7, 5, 4, lambda k, i: 'door', **red)
    m.box('deck', -8.9, 8.9, 27.4 - 4.9, 27.4 + 4.9, z + 3.7, z + 4.0)
    z += 4.0
    timber(m, T, 16.6, 8.6, z, 3.2, 5, 4, open_, **red)
    timber(m, T, 13.6, 5.6, z, 3.2, 3, 2, lambda k, i: 'door', **red)
    for k in range(4):
        F, hw = face(k, 8.8, 4.8, 0, 27.4), 4.8 if k % 2 == 0 else 8.8
        parapet(m, 'patina', F, -hw, hw, z, .9, .8)
        m.beam('trim', F(-hw, z + 3.0, -.3), F(hw, z + 3.0, -.3), .2, .24)
    giwa(m, T, 16.6, 8.6, z + 3.4, 4.6, 2.0, 2.0, 3.6, .5, .66, 1.0, seg=4)
    # 서향각(왼쪽) · 영화당(오른쪽) · 사정기비각
    T, z = spot(-24.5, 24, -math.pi / 2 + .0), f(-24.5, 24) - 1.2
    plinth(m, 'stone', T, 15, 5.4, z - 4, z + .8)
    timber(m, T, 15, 5.4, z + .8, 3.0, 6, 2, lambda k, i: ('door', 'win')[i % 2], 'deck')
    giwa(m, T, 15, 5.4, z + 3.8, 2.8, 1.2, 1.3, 2.0, .5, .66, .6)
    T, z = spot(25, -6, -math.pi / 2), 1.3
    plinth(m, 'white', T, 14, 7, z - .5, z + 1.2, 1.0)
    timber(m, T, 14, 7, z + 1.2, 3.4, 5, 3, lambda k, i: 'open' if k in (0, 2) and i > 2 else 'door', **red)
    giwa(m, T, 14, 7, z + 4.7, 3.8, 1.6, 1.7, 2.8, .5, .66, .9, seg=4)
    T = spot(-22, -3)
    plinth(m, 'white', T, 3.4, 3.4, 1, 1.9)
    timber(m, T, 3.4, 3.4, 1.9, 2.8, 1, 1, open_, **red)
    m.box('stone', -22.5, -21.5, -3.2, -2.8, 1.9, 4.0)
    giwa(m, T, 3.4, 3.4, 4.7, 1.8, 1.0, 1.0, 1.4, .5, .5, .6)
    # 숲 — 단풍 드는 나무
    rng = np.random.default_rng(21)
    done = []
    while len(done) < 88:
        a, r = rng.random() * 2 * math.pi, 27 + 21 * rng.random() ** .7
        x, y = r * math.cos(a), r * math.sin(a)
        if y < -22 and abs(x) < 17 or abs(x) < 20 and y < 36 or x < -19 and 13 < y < 35 and x > -31 or 18 < x < 33 and -17 < y < 5 or any((x - p) ** 2 + (y - q) ** 2 < 9 for p, q in done):
            continue
        done.append((x, y))
        tree(m, x, y, 6.5 + 3 * rng.random(), 2.4, f(x, y) - .2, ('leaf', 'leaf', 'red', 'trim', 'leaf', 'rose')[len(done) % 6])
    return m


def bukchon():
    """북촌 한옥마을 — 오르막 골목 양옆으로 기와지붕을 맞댄 집들(https://ko.wikipedia.org/wiki/북촌_한옥마을).
    실제 어느 골목을 잰 것이 아니라 가회동 언덕길을 어림해 지은 풍경."""
    m = Mesh()
    R = 48.0
    ground(m, 50.5, -6, 0, 'stone', rim=R / 50.5)
    f = lambda x, y: .6 + 15 * ease((y + 52) / 106)
    terrain(m, R * .999, f, lambda x, y, z: 'grass', nr=12, nt=60)
    y0, y1 = -47.8, 47.8
    n = 38
    for i in range(n):   # 골목 — 박석과 가운데 물길
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        for u0, u1, mt in ((-2.7, -.3, ('cream', 'wall')[i % 2]), (-.3, .3, 'stone'), (.3, 2.7, ('wall', 'cream')[i % 2])):
            m.quad(mt, (u0, a, f(0, a) + .28), (u1, a, f(0, a) + .28), (u1, b, f(0, b) + .28), (u0, b, f(0, b) + .28))
        for s in (-1, 1):
            facing(m, 'stone', (s * 2.7, a, f(0, a) - .4), (s * 2.7, b, f(0, b) - .4), (s * 2.7, b, f(0, b) + .28), (s * 2.7, a, f(0, a) + .28), (s, 0, 0))
    def fence(p, q, z, gap=None):
        """담 — 막돌 위 흰 회와 기와"""
        p, q = np.array(p, float), np.array(q, float)
        L = np.linalg.norm(q - p)
        d = (q - p) / L
        for a, b in (((0, gap[0]), (gap[1], L)) if gap else ((0, L),)):
            u, v = p + d * a, p + d * b
            m.beam('stone', (*u, z + .55), (*v, z + .55), .5, 1.1, caps=True)
            m.beam('rose', (*u, z + 1.45), (*v, z + 1.45), .4, .7, caps=True)
            for h in (1.3, 1.6):
                m.beam('white', (*u, z + h), (*v, z + h), .46, .08)
            m.beam('roof', (*u, z + 1.92), (*v, z + 1.92), 1.0, .22, caps=True)
            m.beam('wall', (*u, z + 2.12), (*v, z + 2.12), .34, .24, caps=True)
    def block(cx, cy, s, v):
        """집 한 채 — s 골목이 있는 쪽(-1 왼쪽 집은 오른쪽이 골목), v 생김새"""
        W, D = 17.0, 19.0
        z = f(cx, cy) + .5
        x0, x1, ya, yb = cx - W / 2, cx + W / 2, cy - D / 2, cy + D / 2
        m.box('stone', x0, x1, ya, yb, max(0, z - 6), z)
        m.box('cream', x0 + .4, x1 - .4, ya + .4, yb - .4, z, z + .08)
        for j in range(1, 4):   # 축대 켜
            zz = z - .75 * j
            if zz > f(cx, ya):
                m.box('wall', x0 - .06, x1 + .06, ya - .06, ya + .2, zz - .07, zz + .07)
        kinds = [lambda k, i: 'low' if k == 2 else ('door', 'win')[i % 2], lambda k, i: ('win', 'low')[(i + k) % 2], lambda k, i: 'open' if k == 0 and i == 1 else 'door' if k == 0 else 'low']
        def wing(T, w, d, h, rise, n, kd, hip):
            plinth(m, 'stone', T, w, d, z, z + .55, .45)
            timber(m, T, w, d, z + .55, h, n, 2, kinds[kd])
            giwa(m, T, w, d, z + .55 + h, rise, 1.0, 1.2, hip, .5, .92, .5)
        al = cx - s * W / 2   # 골목 쪽 담
        out = cx + s * W / 2
        wing(spot(cx, yb - 4.1), 14.4, 5.4, 2.8, 2.9, 5, 2 if v % 2 else 0, 1.7)
        wing(spot(out - s * 3.2, cy - 2.9, s * math.pi / 2), 9.6, 4.6, 2.5, 2.4, 3, 1, 1.4 if v % 3 else 0)
        if v % 3 != 1:
            wing(spot(al + s * 2.9, cy - 4.7, -s * math.pi / 2), 7.6, 3.8, 2.4, 2.0, 3, 1, 0 if v % 2 else 1.2)
        else:
            tree(m, al + s * 4.4, cy - 3, 5.4, 1.9, z, ('rose', 'trim')[v % 2])
        fence((x0, ya), (x1, ya), z)
        fence((al, ya), (al, yb), z, (D * .56, D * .56 + 3.0) if v % 3 != 1 else (D * .3, D * .3 + 3.0))
        gy = ya + (D * .56 if v % 3 != 1 else D * .3) + 1.5   # 솟을대문
        T = spot(al, gy, -s * math.pi / 2)
        for u in (-1.3, 1.3):
            m.beam('deck', T(u, 0, z), T(u, 0, z + 2.8), .3)
        for u in (-.62, .62):
            m.quad('deck', *[T(u + a, -.05, z + b) for a, b in ((-.58, 0), (.58, 0), (.58, 2.4), (-.58, 2.4))])
            m.blob('trim', T(u * .3, -.12, z + 1.3), (.12, .12, .12), 6, 4)
        giwa(m, T, 3.0, 1.2, z + 2.8, 1.2, .6, .7, 0, 1, .5, .3)
        for i in range(4):   # 골목에서 오르는 디딤돌
            m.box('white', *sorted((al - s * .45 * (4 - i), al)), gy - 1.2, gy + 1.2, f(cx, gy) - .5, f(cx, gy) + .1 + (z - f(cx, gy)) * (i + 1) / 4)
        for i in range(4 + v % 3):   # 장독
            m.lathe('deck', [(.2, z), (.4, z + .4), (.3, z + .8), (.36, z + .84), (0, z + 1.0)], 6, at=(cx + (i % 3) * .95 - 1, cy - 1.4 + .9 * (i // 3)))
    v = 0
    for y in (-29.3, -9.9, 9.5, 28.9):
        for s in (-1, 1):
            block(s * 12.2, y, s, v)
            v += 1
            if abs(y) < 12:
                block(s * 29.6, y - 1.0, s, v + 1)
                v += 2
    for s in (-1, 1):   # 골목 전등과 꼭대기 나무
        for y in (-41, -19.6, -.2, 19.2, 40):
            m.lathe('frame', [(.1, f(0, y)), (.07, f(0, y) + 4.4)], 6, at=(s * 3.1, y))
            m.blob('glass', (s * 2.8, y, f(0, y) + 4.4), (.26, .26, .32), 7, 4)
    rng = np.random.default_rng(6)
    k = 0
    while k < 40:
        a, r = rng.random() * 2 * math.pi, 20 + 26 * rng.random()
        x, y = r * math.cos(a), r * math.sin(a)
        if abs(x) < 5 or abs(x) < 23 and -41 < y < 40 or abs(x) < 40 and -23 < y < 20:
            continue
        tree(m, x, y, 6 + 3 * rng.random(), 2.2, f(x, y) - .2, ('leaf', 'leaf', 'rose', 'leaf', 'trim')[k % 5])
        k += 1
    return m


def grandbazaar():
    """그랜드 바자르 — 1455년 겨울에 짓기 시작한 덮인 시장. 이치 베데스텐(43.3 × 29.5 m, 벽돌 돔 열다섯)과 산달 베데스텐(돔 스물), 지붕 덮인 거리 예순하나
    (https://en.wikipedia.org/wiki/Grand_Bazaar,_Istanbul). 거리는 몇 갈래로 줄이고 산달 베데스텐도 작게, 앞 거리는 천장을 걷어 안이 보인다. 오른쪽 뒤 모스크와 높이는 어림."""
    m = Mesh()
    X, Y0, YB, H = 47.0, -32.0, -22.0, 8.0
    m.box('cream', -X, X, YB, 40, 0, H)
    m.box('wall', -X - .3, X + .3, YB - .1, 40.3, H, H + .5)
    for k in (0, 2, 3):   # 바깥벽 창
        F, w = face(k, X, 31, 0, 9), 31 if k % 2 == 0 else X
        n = 9 if k % 2 == 0 else 14
        for i in range(n):
            u = -w + 2 * w * (i + .5) / n
            rounded(m, 'white', F, u, 3.6, 2.6, 3.4, .1)
            rounded(m, 'glass', F, u, 3.9, 1.8, 2.8, .16)
            m.plate('stone', F, u + w / n - .5, u + w / n + .5, 0, H, 0, .5)
    z = H + .5
    def dome(x, y, z, r, mat='patina', drum=1.0, k=14):
        m.lathe('cream', [(r * 1.04, z), (r * 1.04, z + drum)], k, at=(x, y))
        m.lathe(mat, [(r * 1.08, z + drum), (r, z + drum + r * .3), (r * .72, z + drum + r * .62), (r * .3, z + drum + r * .82), (0, z + drum + r * .88)], k, at=(x, y))
        m.lathe('trim', [(r * .08, z + drum + r * .86), (r * .12, z + drum + r * 1.0), (0, z + drum + r * 1.3)], 6, at=(x, y))
    # 이치 베데스텐 · 산달 베데스텐
    for cx, cy, w, d, h, nx, ny in ((-17.5, 9, 43.3, 29.5, 5.6, 5, 3), (28.5, 9, 25, 30, 4.2, 4, 5)):
        m.box('cream', cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z, z + h)
        m.box('white', cx - w / 2 - .4, cx + w / 2 + .4, cy - d / 2 - .4, cy + d / 2 + .4, z + h, z + h + .5)
        for k in range(4):
            F, hw = face(k, w / 2, d / 2, cx, cy), d / 2 if k % 2 == 0 else w / 2
            n = (ny if k % 2 == 0 else nx) * 2
            for i in range(n):
                u = -hw + 2 * hw * (i + .5) / n
                m.pane('glass', F, u, z + h - 2.4, 1.3, 1.5, .1, 0)
                m.beam('red', F(u - 1, z + h - .7, .06), F(u + 1, z + h - .7, .06), .2, .24)
        bx, by = w / nx, d / ny
        for i in range(nx):
            for j in range(ny):
                dome(cx - w / 2 + bx * (i + .5), cy - d / 2 + by * (j + .5), z + h + .5, min(bx, by) * .42)
    # 덮인 거리의 기와지붕
    tile = dict(tile='red', ridge='white', lift=0.0, step=.95, edge='cream', gable='cream')
    for cx, cy, L, a, d in ((0, -17.6, 93, 0, 6.4), (0, 33, 93, 0, 7.4), (-43.4, 8, 42, math.pi / 2, 5.4), (9.6, 8, 42, math.pi / 2, 6.2), (43.8, 8, 42, math.pi / 2, 4.2)):
        T = spot(cx, cy, a)
        plinth(m, 'cream', T, L, d, z, z + 1.8, 0)
        for s in (-1, 1):   # 지붕 밑 채광창
            for i in range(int(L / 3.4)):
                u = -L / 2 + 3.4 * (i + .7)
                facing(m, 'glass', T(u - .7, s * (d / 2 + .06), z + .5), T(u + .7, s * (d / 2 + .06), z + .5), T(u + .7, s * (d / 2 + .06), z + 1.4), T(u - .7, s * (d / 2 + .06), z + 1.4), np.subtract(T(0, s), T(0, 0)))
        giwa(m, T, L, d, z + 1.8, d * .3, .3, .5, **tile)
        for i in range(int(L / 12)):   # 굴뚝
            p = T(-L / 2 + 6 + 12 * i, d * .26)
            m.box('cream', p[0] - .5, p[0] + .5, p[1] - .5, p[1] + .5, z + 2, z + 4.6)
            m.box('red', p[0] - .65, p[0] + .65, p[1] - .65, p[1] + .65, z + 4.6, z + 4.9)
    for i in range(13):   # 작은 돔 줄
        x = -42 + 7 * i
        dome(x, 27.0, z, 2.0, drum=.7, k=12)
    # 천장을 걷은 앞 거리 — 가게와 아치
    m.box('cream', -X, X, Y0, YB, 0, .35)
    for i in range(24):
        for j in range(3):
            if (i + j) % 2:
                m.box('rose', -X + 3.9 * i, -X + 3.9 * i + 3.9, Y0 + .6 + 3 * j, Y0 + 3.6 + 3 * j, .35, .39)
    B = lambda u, v, d: (u, YB - d, v)
    G = 9.2   # 가운데 문 반너비
    bay = (X - G) / 7
    tint = ('red', 'sky', 'trim', 'mint', 'rose')
    for s in (-1, 1):
        for i in range(8):   # 줄무늬 아치
            x = s * (G + bay * i)
            if i == 7:
                x -= s * .5
            m.box('white', x - .55, x + .55, Y0, Y0 + 1.1, .35, 4.6)
            m.box('trim', x - .7, x + .7, Y0 - .15, Y0 + 1.25, 4.3, 4.7)
            m.plate('white', B, x - .55, x + .55, .35, 4.7, 0, .6)
            a = [(x, (Y0 + YB) / 2 + .1 - 4.4 * math.cos(math.pi * j / 10), 4.7 + 3.7 * math.sin(math.pi * j / 10)) for j in range(11)]
            for j, (p, q) in enumerate(zip(a, a[1:])):
                m.beam(('red', 'white')[j % 2], p, q, 1.0, .7)
            m.beam('frame', (x, a[5][1], 8.0), (x, a[5][1], 6.4), .06)   # 늘어진 유리등
            for j, dz in enumerate((0, .7, 1.3)):
                m.blob(('glass', 'sky', 'rose')[(i + j) % 3], (x, a[5][1] + (j - 1) * .5, 6.0 - dz * .6), (.36, .36, .44), 8, 5)
        m.beam('white', (s * G, (Y0 + YB) / 2, 8.5), (s * X, (Y0 + YB) / 2, 8.5), .5, .4)
        for i in range(7):   # 가게
            u = s * (G + bay * (i + .5))
            rounded(m, 'trim', B, u, .35, bay * .78, 6.2, .1, 8)
            rounded(m, 'deck', B, u, .35, bay * .68, 5.8, .18, 8)
            m.plate(tint[i % 5], B, u - bay * .4, u + bay * .4, 6.6, 7.6, 0, .25)
            kind = (i + (s > 0)) % 4
            if kind == 0:   # 양탄자
                for j in range(3):
                    a, mt = u + (j - 1) * 1.35, tint[(i + j * 2) % 5]
                    m.plate(mt, B, a - .6, a + .6, 1.2, 4.6, .2, .4)
                    m.plate('cream', B, a - .4, a + .4, 1.5, 4.3, .4, .44)
                    m.plate(mt, B, a - .26, a + .26, 2.0, 3.8, .44, .48)
                for j in range(4):
                    m.beam(tint[(i + j) % 5], B(u - 1.5, .6 + .4 * (j // 2), 1.6 + .5 * (j % 2)), B(u + 1.5, .6 + .4 * (j // 2), 1.6 + .5 * (j % 2)), .42, .4, caps=True)
            elif kind == 1:   # 색유리등
                for j in range(12):
                    a, b = u + (j % 4 - 1.5) * .95, 5.2 - (j // 4) * 1.15 - .3 * (j % 2)
                    m.beam('trim', B(a, b, .7), B(a, b + .7, .7), .05)
                    m.blob(('glass', 'sky', 'rose', 'mint', 'red')[(j * 2 + i) % 5], B(a, b, .7), (.36, .36, .42), 8, 5)
            else:   # 향신료 · 도자기
                for t in range(3):
                    m.plate('deck', B, u - bay * .36, u + bay * .36, .35, 1.0 + .6 * t, .2, 2.3 - .65 * t)
                    for j in range(5):
                        p = B(u + (j - 2) * .84, 0, 2.0 - .65 * t)
                        zz = 1.0 + .6 * t
                        if kind == 2:
                            m.lathe('cream', [(.36, zz), (.38, zz + .16)], 8, at=p[:2])
                            m.lathe(('trim', 'red', 'leaf', 'rose', 'deck')[(j + t) % 5], [(.36, zz + .16), (0, zz + .72)], 8, at=p[:2])
                        else:
                            m.lathe(('sky', 'white', 'mint')[(j + t) % 3], [(.16, zz), (.34, zz + .26), (.14, zz + .56), (.22, zz + .7)], 8, at=p[:2])
    # 문 — 앞으로 나온 큰 아치
    m.box('white', -G, -4.4, Y0 - 3, YB, 0, 12)
    m.box('white', 4.4, G, Y0 - 3, YB, 0, 12)
    m.box('white', -G, G, Y0 - 3, YB, 11.6, 15)
    F = lambda u, v, d: (u, Y0 - 3 - d, v)
    m.arched('white', F, 8.81, 11.7, 6.4, 10.0, 13, 12, 'deck')
    for j in range(17):
        t = math.pi * j / 16
        m.beam(('red', 'cream')[j % 2], F(3.3 * math.cos(t), 6.8 + 3.3 * math.sin(t), .12), F(4.3 * math.cos(t), 6.8 + 4.3 * math.sin(t), .12), .68, .3)
    m.plate('patina', F, -6.4, 6.4, 12.0, 14.0, 0, .2)
    m.plate('trim', F, -5.8, 5.8, 12.4, 13.6, .15, .3)
    for j in range(9):
        m.blob('patina', F(-4.8 + 1.2 * j, 13, .3), (.34, .12, .36), 7, 4)
    m.plate('trim', F, -G - .4, G + .4, 14.6, 15.2, -9, .5)
    for s in (-1, 1):
        rounded(m, 'cream', F, s * 6.7, 2, 2.6, 6.6, .15)
        rounded(m, 'patina', F, s * 6.7, 2.4, 1.9, 5.8, .22)
        m.pane('glass', F, s * 6.7, 3.0, 1.1, 2.8, .28, .5)
        m.lathe('white', [(1.0, 0), (1.0, 15), (1.3, 15.4), (1.0, 16), (.2, 18.4), (0, 19)], 12, at=(s * (G - .2), Y0 - 2.8))
    for j in range(9):   # 꼭대기 꽃잎 장식
        u = -7.2 + 1.8 * j
        m.quad('white', F(u - .7, 15.2, 0), F(u + .7, 15.2, 0), F(u + .35, 16.4, 0), F(u - .35, 16.4, 0))
        m.quad('white', F(u - .35, 16.4, 0), F(u + .35, 16.4, 0), F(u, 17.1, 0), F(u, 17.1, 0))
        m.quad('white', F(u + .7, 15.2, -.3), F(u - .7, 15.2, -.3), F(u - .35, 16.6, -.3), F(u + .35, 16.6, -.3))
    # 오른쪽 뒤 모스크
    cx, cy = 34.0, 52.5
    m.box('white', cx - 8, cx + 8, cy - 8, cy + 8, 0, 15)
    for k in range(4):
        F = face(k, 8, 8, cx, cy)
        a = [F(7.6 * math.cos(math.pi * j / 10), 13 + 6.2 * math.sin(math.pi * j / 10), .1) for j in range(11)]
        for p, q in zip(a, a[1:]):
            m.beam('cream', p, q, .8, .9)
        rounded(m, 'white', F, 0, 9, 15, 10, 0, 10)
        for u in (-4.6, 0, 4.6):
            for v in (3, 8.6):
                rounded(m, 'glass', F, u, v, 2.0, 4.0, .1)
        for u in (-2, 2):
            rounded(m, 'glass', F, u, 14, 1.6, 3.2, .1)
    m.lathe('white', [(7.8, 15), (7.8, 20.4), (8.2, 20.6), (8.2, 21)], 24, at=(cx, cy))
    for j in range(16):
        t = 2 * math.pi * j / 16
        P = lambda u, v, d, t=t: (cx + (7.8 + d) * math.cos(t) - u * math.sin(t), cy + (7.8 + d) * math.sin(t) + u * math.cos(t), v)
        rounded(m, 'glass', P, 0, 17.2, 1.2, 2.6, .1)
    m.lathe('patina', [(8, 21), (7.4, 23.8), (5.6, 26.4), (3, 28), (0, 28.6)], 24, at=(cx, cy))
    m.lathe('trim', [(.4, 28.4), (.5, 29.4), (.15, 30), (0, 32)], 8, at=(cx, cy))
    for s in (-1, 1):
        x, y = cx + s * 10.4, cy - 7
        m.lathe('white', [(1.6, 0), (1.6, 10), (1.15, 12), (1.1, 25), (1.9, 26), (1.9, 27), (1.0, 27.1), (.95, 33)], 14, at=(x, y))
        m.lathe('patina', [(1.3, 33), (.7, 36), (0, 40)], 14, at=(x, y))
    for x, y in ((-40, 48), (-30, 52), (-20, 49), (-10, 54), (4, 50), (14, 55), (-54, 30), (-56, 14), (-56, -4), (56, 28), (57, 10), (56, -8), (-30, -44), (-20, -48), (22, -47), (32, -43)):
        tree(m, x, y, 9, 3)
    for x in (-38, -14, 14, 38):
        lamp(m, x, Y0 - 6, 5)
    for i in range(6):   # 앞마당 노점 수레
        x, y = -34 + 13.4 * i, -40 - 3 * (i % 2)
        if abs(x) > 8:
            m.box('red', x - 1.6, x + 1.6, y - .8, y + .8, .9, 2.0)
            for a in (-1.1, 1.1):
                m.lathe('frame', [(.5, .1), (.5, .9)], 8, at=(x + a, y))
                m.beam('deck', (x + a, y, 2), (x + a, y, 3.9), .1)
            m.frustum(('cream', 'white')[i % 2], rect(x - 2, x + 2, y - 1.3, y + 1.3), rect(x - 1.4, x + 1.4, y - .2, y + .2), 3.9, 4.7)
    for quads in m.parts.values():   # 뒤 모스크까지 한 무대에 — 전체를 앞으로 당긴다
        for pts, _ in quads:
            pts[:, 1] -= 11
    ground(m, 71, -8, 0, 'stone', rim=.955)
    return m


def boqueria():
    """보케리아 시장 — 람블라 쪽 큰 쇠 아치 문과 1914년 쇠 지붕(https://en.wikipedia.org/wiki/La_Boqueria). 앞쪽은 지붕을 걷어 가게가 보인다.
    문패 글자는 무늬로만, 크기와 칸 수는 어림."""
    m = Mesh()
    R = 48.0
    ground(m, 51, -6, 0, 'stone', rim=R / 51)
    # 람블라 물결 무늬 길
    for i in range(6):
        y = -45 + 2.4 * i
        x1 = math.sqrt(max(0, 46.5 ** 2 - (abs(y) + 1.5) ** 2))
        xs = np.arange(-x1, x1, 1.6)
        wv = lambda x, d=0: (x, y + .7 * math.sin(x * .55) + d, .12)
        for a, b in zip(xs, xs[1:]):
            m.quad(('cream', 'wall')[i % 2], wv(a), wv(b), wv(b, 1.7), wv(a, 1.7))
    m.box('cream', -27.5, 27.5, -28, 33, 0, .3)
    N, W, YF, YR, YB, E, T_ = 5, 10.4, -17.0, -5.0, 31.0, 7.6, 10.6
    X = N * W / 2
    for i in range(14):   # 바닥 타일
        for j in range(16):
            if (i + j) % 2:
                m.box('wall', -X + W * N / 14 * i, -X + W * N / 14 * (i + 1), YF + 3 * j, YF + 3 * j + 3, .3, .34)
    ys = [YF, -11, YR, 4, 13, 22, YB]
    for i in range(N + 1):   # 쇠기둥
        x = -X + W * i
        for y in ys:
            m.lathe('patina', [(.5, .3), (.5, 1.0), (.26, 1.2), (.22, E - 1.2), (.44, E - .8), (.44, E)], 9, at=(x, y))
            for s in (-1, 1):   # 까치발
                if -X - .1 < x + s * 1.6 < X + .1:
                    p = [(x + s * 2.0 * math.sin(math.pi / 2 * k / 3), y, E - 2.2 + 2.0 * (1 - math.cos(math.pi / 2 * k / 3))) for k in range(4)]
                    for a, b in zip(p, p[1:]):
                        m.beam('patina', a, b, .14)
        m.beam('patina', (x, YF, E), (x, YB, E), .34, .5)
    for i in range(N):   # 지붕 다섯 줄
        x0, x1 = -X + W * i, -X + W * (i + 1)
        xc = (x0 + x1) / 2
        for y in ys:   # 트러스
            m.beam('patina', (x0, y, E), (x1, y, E), .2, .3)
            for s in (-1, 1):
                m.beam('patina', (xc + s * W / 2, y, E), (xc, y, T_), .22, .3)
                m.beam('patina', (xc + s * W / 4, y, E), (xc + s * W / 4, y, (E + T_) / 2), .14)
                m.beam('patina', (xc + s * W / 4, y, E), (xc, y, T_), .12)
            m.beam('patina', (xc, y, E), (xc, y, T_), .16)
        for s in (-1, 1):
            Q = lambda t, y, dz=.2: (xc + s * W / 2 * (1 - t), y, E + (T_ - E) * t + dz)
            for t0, t1, mt in ((-.04, .3, 'steel'), (.3, .7, 'sky'), (.7, 1.0, 'steel')):
                facing(m, mt, Q(t0, YR), Q(t1, YR), Q(t1, YB), Q(t0, YB), (s, 0, 2))
                facing(m, 'white', Q(t0, YR, .05), Q(t1, YR, .05), Q(t1, YB, .05), Q(t0, YB, .05), (-s, 0, -2))
            for y in np.arange(YR, YB + .1, 3.0):
                m.beam('white', Q(-.04, y, .26), Q(1, y, .26), .12, .12)
            for t in (.33, .66, 1.0):   # 앞쪽엔 뼈대만
                m.beam('patina', Q(t, YF, 0), Q(t, YR, 0), .14, .2)
        m.box('steel', xc - .9, xc + .9, YR + 1, YB - 1, T_ + .1, T_ + 1.0)   # 용마루 환기창
        m.frustum('white', rect(xc - 1.3, xc + 1.3, YR + .6, YB - .6), rect(xc - .1, xc + .1, YR + .8, YB - .8), T_ + 1.0, T_ + 1.7)
        for y in (YF,):   # 앞 박공 — 색유리 부채
            F = lambda u, v, d: (xc + u, y - .2 - d, v)
            for j in range(8):
                a, b = math.pi * j / 8, math.pi * (j + 1) / 8
                m.quad(('sky', 'glass', 'rose', 'mint')[j % 4], F(0, E + .3, 0), F(2.3 * math.cos(a), E + .3 + 2.0 * math.sin(a), 0), F(2.3 * math.cos((a + b) / 2), E + .3 + 2.0 * math.sin((a + b) / 2), 0), F(2.3 * math.cos(b), E + .3 + 2.0 * math.sin(b), 0))
                m.beam('white', F(2.35 * math.cos(a), E + .3 + 2.05 * math.sin(a), .05), F(2.35 * math.cos(b), E + .3 + 2.05 * math.sin(b), .05), .16, .16)
    # 가게 — 층층이 쌓은 과일 · 생선 · 채소 · 매단 햄
    fruit = (('red', 'trim', 'leaf', 'rose', 'mint'), ('trim', 'red', 'rose', 'leaf', 'red'), ('white', 'sky', 'rose', 'white', 'sky'), ('leaf', 'mint', 'red', 'trim', 'leaf'))
    def stall(cx, cy, kind, w=7.0, big=True):
        F = lambda u, v, d: (cx + u, cy - d, v)
        m.plate(('white', 'cream')[kind % 2], F, -w / 2, w / 2, .3, 1.3, -1.8, 1.6)
        m.plate(('red', 'mint', 'sky', 'trim')[kind], F, -w / 2, w / 2, .5, .9, 1.6, 1.66)
        for t in range(3 if big else 1):
            z, d = 1.3 + .42 * t, 1.1 - .85 * t
            m.plate('deck', F, -w / 2, w / 2, 1.2, z + .1, d - .8, d + .4)
            n = 8
            for j in range(n):
                u = -w / 2 + w * (j + .5) / n
                m.blob(fruit[kind][(j * 5 // n + t) % 5], F(u, z + .32, d), (.4, .4, .32), 6, 3)
        for u in (-w / 2, w / 2):
            m.beam('steel', F(u, 1.2, -1.8), F(u, 4.4, -1.8), .16)
        m.plate(('red', 'mint', 'sky', 'trim')[kind], F, -w / 2 - .2, w / 2 + .2, 4.0, 4.9, -1.9, -1.6)
        m.plate('white', F, -w * .3, w * .3, 4.2, 4.7, -1.62, -1.55)
        if big:
            for j in range(6):
                u = -w * .4 + w * .8 * j / 5
                if kind in (1, 3):   # 햄 · 마늘 타래
                    m.lathe(('rose', 'white')[kind == 3], [(.05, 3.95), (.12, 3.6), (.3, 3.1), (.18, 2.7), (0, 2.6)], 7, at=F(u, 0, -1.4)[:2])
                else:
                    m.beam('frame', F(u, 3.95, -1.2), F(u, 3.5, -1.2), .05)
                    m.blob('glass', F(u, 3.3, -1.2), (.24, .24, .24), 7, 4)
    for i in range(N):
        cx = -X + W * (i + .5)
        stall(cx, -14.2, (i * 3) % 4)
        stall(cx, -8.0, (i * 3 + 1) % 4)
        for j, y in enumerate((0, 12)):
            stall(cx, y, (i + j) % 4, 7.0, False)
    # 큰 쇠 아치 문
    y = -24.0
    F = lambda u, v, d: (u, y - d, v)
    for s in (-1, 1):
        for u in (5.6, 7.4):
            m.lathe('patina', [(.5, .3), (.5, 1.4), (.24, 1.7), (.22, 9.6), (.42, 10.0), (.42, 10.4)], 9, at=(s * u, y))
            m.blob('trim', (s * u, y, 10.9), (.4, .4, .5), 8, 5)
        for j in range(8):
            z0, z1 = 1.8 + j, 2.8 + j
            m.beam('patina', F(s * (5.6 if j % 2 else 7.4), z0, 0), F(s * (7.4 if j % 2 else 5.6), z1, 0), .13)
        m.lathe('cream', [(.8, .3), (.8, .9)], 10, at=(s * 6.5, y))
    arc = lambda r, t, d=0: F(r * math.cos(t), 8.6 + r * .92 * math.sin(t), d)
    n = 16
    for j in range(n):   # 색유리 둘레
        a, b = math.pi * j / n, math.pi * (j + 1) / n
        for r0, r1, mts in ((4.3, 5.5, ('sky', 'trim', 'rose', 'mint')), (3.2, 4.2, ('glass', 'sky'))):
            for d, o in ((.12, -1), (-.12, 1)):
                facing(m, mts[j % len(mts)], arc(r0, a, d), arc(r1, a, d), arc(r1, b, d), arc(r0, b, d), (0, o, 0))
            for r in (r0, r1):
                m.beam('patina', arc(r, a), arc(r, b), .2, .3)
        m.beam('patina', arc(3.2, a), arc(5.5, a), .12, .28)
        if j % 2 == 0:
            m.blob('trim', arc(5.9, (a + b) / 2), (.24, .24, .32), 7, 4)
    m.beam('patina', F(-7.4, 8.6, 0), F(7.4, 8.6, 0), .3, .4)
    m.plate('white', F, -3.1, 3.1, 8.9, 10.3, -.15, .2)   # 문패(글자 대신 줄)
    for j in range(7):
        m.plate('red', F, -2.6 + .78 * j, -2.1 + .78 * j, 9.3, 9.9, .2, .26)
    oval = lambda g, d: [F(1.25 * g * math.cos(t), 11.0 + 1.2 * g * math.sin(t) + (.0), d) for t in (2 * math.pi * k / 16 for k in range(16))]
    m.loft('trim', [oval(1, .1), oval(1, .4), oval(.86, .46)])
    m.loft('red', [oval(.86, .4), oval(.8, .5)], (False, True))
    for j in (-1, 0, 1):
        m.beam('trim', F(j * .5, 10.3, .56), F(j * .5, 11.7, .56), .2, .08)
    m.lathe('trim', [(.5, 13.7), (.3, 14.2), (.55, 14.6), (0, 15.6)], 8, at=(0, y))
    # 양옆 기둥 회랑 집
    for s in (-1, 1):
        xa, xb = sorted((s * 28.6, s * 36.5))
        m.box('cream', xa, xb, -20, 24, 5.6, 14)
        m.box('cream', *sorted((s * 31.4, s * 36.5)), -20, 24, 0, 5.6)
        m.box('white', xa - .3, xb + .3, -20.3, 24.3, 14, 14.7)
        hipped(m, 'red', xa, xb, -20, 24, 15.0, 2.4, .3, 1.5, 'white')
        for i in range(9):
            pillar(m, 'white', s * 29.2, -19.2 + 5.3 * i, .2, 5.6, .5, 9)
        for G, w, nn in ((face(2 if s > 0 else 0, 3.95, 22, (xa + xb) / 2, 2), 22, 9), (face(3, 3.95, 22, (xa + xb) / 2, 2), 3.95, 2), (face(0 if s > 0 else 2, 3.95, 22, (xa + xb) / 2, 2), 22, 9)):
            bays(m, G, w, 5.6, ((4.4, 'pedi'), (4.0, 'sq')), nn, pil=0)
        for y_ in (-34, -29):
            tree(m, s * (16 + (y_ + 34) * 1.4), y_, 11, 3.6)
        tree(m, s * 28, -31, 11, 3.6)
        for a in (9.5, 21):
            lamp(m, s * a, -30.5, 5.4, .1)
    for i in range(6):   # 꽃 가판
        x = -14 + 5.6 * i
        if abs(x) > 5:
            m.box('patina', x - 1.4, x + 1.4, -34.2, -33, .1, 1.1)
            for j in range(8):
                m.blob(('rose', 'red', 'trim', 'white')[(i + j) % 4], (x - 1.1 + .73 * (j % 4), -34 + .7 * (j // 4), 1.4), (.36, .3, .36), 6, 4)
    return m


def taejongdae():
    """태종대 — 영도 남동쪽 끝의 해식 절벽과 등대, 너른 신선바위와 선 바위 망부석, 앞바다 주전자섬(https://ko.wikipedia.org/wiki/태종대).
    절벽 켜와 등대 · 바위 크기는 어림."""
    m = Mesh()
    R = 90.0
    ground(m, 94, -9, 0, 'water', rim=R / 94)
    rng = np.random.default_rng(17)
    n = 96
    cy = lambda x: -10 - 26 * math.exp(-((x + 2) / 26) ** 2) + 5 * math.sin(x * .13) + 2.4 * math.sin(x * .37 + 1) + 14 * ease((abs(x) - 44) / 40)
    xe = 88.0
    top = lambda x, t: 25 + 9 * math.exp(-((x - 4) / 34) ** 2) - 7 * ease((abs(x) - 40) / 46) + 26 * math.sin(min(1, t * 1.15) * math.pi * .62) * ease(t * 1.6)
    us = np.linspace(-xe, xe, n + 1)
    base = np.array([(x, cy(x)) for x in us])
    base = np.array([p * min(1, R * .998 / np.linalg.norm(p)) for p in base])
    a0, a1 = math.atan2(*base[-1][::-1]), math.atan2(*base[0][::-1])
    back = np.array([(R * .998 * math.cos(t), R * .998 * math.sin(t)) for t in np.linspace(a1 if a1 > 0 else a1 + 2 * math.pi, a0, n + 1)])
    LV = 9
    jag = rng.random((n + 1, LV + 1))
    def rim(i, j):
        """절벽 겉 — j 켜, 켜마다 들쭉날쭉"""
        x = us[i]
        inn = np.array([0, 1.0])
        z = top(x, 0) * j / LV
        off = 1.2 * j + (1.7 if j % 2 else 0) + 2.6 * (jag[i // 2 * 2 if j % 3 else i][j] - .4)
        edge = min(i, n - i)
        return (*(base[i] + inn * (off if edge > 1 else 1.2 * j)), z) if edge > 0 else (*base[i], z)
    for i in range(n):
        for j in range(LV):
            a, b = rim(i, j), rim(i + 1, j)
            c, d = rim(i + 1, j + 1), rim(i, j + 1)
            facing(m, ('rock', 'stone', 'wall', 'rock', 'stone', 'rock', 'wall', 'stone', 'rock')[j], a, b, c, d, (0, -1, .3))
    M = 11
    def land(i, k):
        t = (k / M) ** 1.2
        e = np.array(rim(i, LV)[:2])
        p = e + (back[i] - e) * t
        return (*p, top(us[i], 0) + (top(us[i], t) - top(us[i], 0)) * ease(np.linalg.norm(back[i] - e) / 60))
    for i in range(n):
        for k in range(M):
            q = land(i, k), land(i + 1, k), land(i + 1, k + 1), land(i, k + 1)
            facing(m, 'grass' if k < 1 else 'leaf', *q, (0, 0, 1))
        a, b = land(i, M), land(i + 1, M)
        facing(m, 'rock', (*a[:2], 0), (*b[:2], 0), b, a, (a[0], a[1] + 1e-6, 0))
        w = lambda p, g: (p[0], p[1] - g, .06)   # 흰 물결
        if 3 < i < n - 4 and math.hypot(base[i][0], base[i][1] - 4) < R - 2:
            g = 1.2 + 1.2 * math.sin(i * .9) ** 2
            m.quad('white', w(base[i], g), w(base[i + 1], 1.2 + 1.2 * math.sin((i + 1) * .9) ** 2), w(base[i + 1], -1), w(base[i], -1))
    # 숲 — 짙은 상록수
    c = 0
    while c < 200:
        i, t = int(rng.integers(2, n - 2)), rng.random() ** 1.1
        e = np.array(rim(i, LV)[:2])
        x, y = e + (back[i] - e) * t
        if t < .07 or abs(x + 1) < 19 and y < 8 or math.hypot(x, y) > R - 3:
            continue
        h = 6 + 3 * rng.random()
        z = top(us[i], 0) + (top(us[i], t) - top(us[i], 0)) * ease(np.linalg.norm(back[i] - e) / 60) - .4
        m.lathe('leaf', [(h * .2, z), (h * .42, z + h * .34), (h * .34, z + h * .7), (0, z + h)], 7, at=(x, y))
        c += 1
    # 등대 — 흰 탑과 둥근 전시관
    lx, ly = -2.0, -14.0
    z = 35.5
    m.lathe('cream', [(15, z - 9), (15, z), (14.6, z + .2)], 36, at=(lx, ly + 2))
    m.lathe('cream', [(14.6, z + .2), (0, z + .2)], 36, at=(lx, ly + 2))
    for j in range(36):
        t = 2 * math.pi * j / 36
        p = lambda t, h: (lx + 14.4 * math.cos(t), ly + 2 + 14.4 * math.sin(t), z + h)
        m.beam('white', p(t, .2), p(t, 1.5), .22)
        m.beam('white', p(t, 1.5), p(t + math.pi / 18, 1.5), .2)
    z += .2
    m.lathe('white', [(4.6, z), (4.6, z + 3.4), (3.4, z + 3.8), (3.0, z + 5), (2.3, z + 27), (3.4, z + 28), (3.4, z + 28.8), (2.0, z + 28.9)], 28, at=(lx, ly))
    m.lathe('red', [(2.6, z + 17), (2.74, z + 17), (2.58, z + 22), (2.4, z + 22)], 28, at=(lx, ly))
    for j in range(5):
        G = lambda u, v, d: (lx + u, ly - (3.05 - .032 * (v - z - 5)) - d, v)
        if j != 3:
            rounded(m, 'glass', G, 0, z + 7 + 4.0 * j, .9, 1.7, .12)
    for j in range(14):
        t = 2 * math.pi * j / 14
        m.beam('white', (lx + 3.2 * math.cos(t), ly + 3.2 * math.sin(t), z + 28.8), (lx + 3.2 * math.cos(t), ly + 3.2 * math.sin(t), z + 29.9), .14)
    m.lathe('white', [(3.3, z + 29.8), (3.3, z + 30.0), (3.1, z + 30.0), (3.1, z + 29.8)], 28, at=(lx, ly))
    m.lathe('glass', [(1.7, z + 28.9), (1.7, z + 32)], 14, at=(lx, ly))
    for j in range(7):
        t = 2 * math.pi * j / 7
        m.beam('frame', (lx + 1.75 * math.cos(t), ly + 1.75 * math.sin(t), z + 28.9), (lx + 1.75 * math.cos(t), ly + 1.75 * math.sin(t), z + 32), .14)
    m.lathe('red', [(2.2, z + 31.9), (2.1, z + 32.5), (1.2, z + 33.6), (0, z + 34.2)], 20, at=(lx, ly))
    m.beam('frame', (lx, ly, z + 34), (lx, ly, z + 36.4), .14)
    for x, y, r in ((lx + 9, ly + 5, 4.4), (lx - 9, ly + 5, 4.0)):
        m.lathe('white', [(r, z), (r, z + 1.0)], 28, at=(x, y))
        m.lathe('sky', [(r * .97, z + 1.0), (r * .97, z + 3.2)], 28, at=(x, y))
        for j in range(12):
            t = 2 * math.pi * j / 12
            m.beam('white', (x + r * math.cos(t), y + r * math.sin(t), z + 1), (x + r * math.cos(t), y + r * math.sin(t), z + 3.2), .24)
        m.lathe('white', [(r * 1.12, z + 3.2), (r * 1.12, z + 3.8), (r * .6, z + 4.6), (0, z + 4.9)], 28, at=(x, y))
    # 신선바위(너른 바위) · 망부석
    def slab(cx, cy, a, b, z0, z1, mat, seed, g=.94):
        ph = seed * 1.7
        ring = lambda k, z: [(cx + a * k * math.cos(t) * (1 + .1 * math.sin(3 * t + ph)), cy + b * k * math.sin(t) * (1 + .12 * math.cos(4 * t + ph)), z) for t in (2 * math.pi * i / 18 for i in range(18))]
        m.loft(mat, [ring(1.04, z0), ring(1, z1 - .3), ring(g, z1)], (False, True))
    for i, (a, b, z1, mt) in enumerate(((17, 11, 2.4, 'rock'), (16, 10, 4.6, 'stone'), (15.2, 9.4, 6.4, 'wall'), (14.6, 9, 8.2, 'stone'), (14, 8.4, 9.6, 'cream'))):
        slab(27, -36, a, b, 0 if i == 0 else z1 - 2.6, z1, mt, 1 + i * .06)
    slab(48, -30, 9, 6, 0, 5.4, 'rock', 4)
    for i, (r, z0, z1, mt) in enumerate(((2.5, 9.4, 11.4, 'rock'), (2.1, 11.2, 13.8, 'stone'), (1.75, 13.6, 16.2, 'rock'), (1.3, 16.0, 17.4, 'stone'))):
        slab(31 + .2 * i, -37, r, r * .85, z0, z1, mt, i + 2)
    m.blob('rock', (31.6, -37, 18.4), (1.35, 1.2, 1.4), 9, 6)
    # 절벽 계단 — 등대에서 바위로
    pts = [(9, -26, 34), (17, -28.5, 28), (10.5, -31, 22), (18.5, -33, 16), (22, -34, 9.8)]
    for p, q in zip(pts, pts[1:]):
        p, q = np.array(p, float), np.array(q, float)
        k = 9
        for i in range(k):
            a = p + (q - p) * (i + .5) / k
            m.box('white', a[0] - .75, a[0] + .75, a[1] - 1.0, a[1] + 1.0, a[2] - .35, a[2])
        m.beam('stone', p - (0, 0, .7), q - (0, 0, .7), 1.4, .6, caps=True)
        for s in (-1, 1):
            m.beam('frame', p + (0, s * 1.0, 1.1), q + (0, s * 1.0, 1.1), .12)
        m.box('white', q[0] - 1.3, q[0] + 1.3, q[1] - 1.8, q[1] + 1.8, q[2] - .5, q[2])
        m.beam('stone', (q[0], q[1], q[2] - .5), (q[0], q[1] + 6, q[2] - 5), .8, .8)
    # 앞바다 — 갯바위 · 주전자섬 · 유람선 · 고깃배 · 갈매기
    for i, (x, y, a, h) in enumerate(((-30, -40, 5, 4), (-38, -37, 3.4, 2.4), (-22, -47, 3, 2), (8, -52, 3.6, 2.6), (13, -49, 2.2, 4), (60, -28, 3.4, 3), (-60, -22, 4, 3), (40, -48, 2.6, 1.8))):
        slab(x, y, a, a * .7, 0, h, ('rock', 'stone')[i % 2], i, .7)
    slab(-34, -64, 9, 6, 0, 3, 'rock', 2, .9)
    slab(-34.6, -64, 7, 4.6, 2.6, 8, 'stone', 3, .8)
    slab(-35, -63.6, 4.6, 3.2, 7.6, 12, 'rock', 5, .6)
    m.blob('leaf', (-35, -63.6, 12), (3.0, 2.2, 1.3), 9, 5)
    x, y = 22, -68
    hull = lambda g, z: [(x + a * g, y + b * g, z) for a, b in ((-10, -2.6), (7, -2.8), (12, 0), (7, 2.8), (-10, 2.6))]
    m.loft('white', [hull(.86, -.1), hull(1, 2.0)], (False, True))
    m.loft('sky', [hull(1.005, 1.1), hull(1.008, 1.5)])
    m.box('white', x - 8, x + 5, y - 2, y + 2, 2, 4.2)
    m.box('glass', x - 7.6, x + 5.1, y - 2.1, y + 2.1, 2.7, 3.7)
    m.box('red', x - 8.4, x + 5.4, y - 2.3, y + 2.3, 4.2, 4.5)
    m.box('white', x - 1, x + 4, y - 1.4, y + 1.4, 4.5, 6.2)
    m.box('glass', x + .4, x + 4.1, y - 1.5, y + 1.5, 5.0, 5.8)
    for x, y in ((-12, -72), (54, -56), (-62, -44)):
        hull = lambda g, z: [(x + a * g, y + b * g, z) for a, b in ((-3.6, -1.1), (2.4, -1.2), (4.4, 0), (2.4, 1.2), (-3.6, 1.1))]
        m.loft('red', [hull(.8, -.1), hull(1, 1.0)], (False, True))
        m.box('white', x - 2.4, x - .2, y - .7, y + .7, 1, 2.8)
        m.beam('deck', (x + 1, y, 1), (x + 1, y, 4.4), .14)
    for x, y, z in ((-20, -44, 30), (-14, -50, 34), (-26, -52, 26), (14, -58, 28), (22, -52, 32), (36, -56, 24), (-44, -48, 22)):
        for s in (-1, 1):
            m.beam('white', (x, y, z), (x + s * 1.3, y, z + .7), .5, .12)
            m.beam('white', (x + s * 1.3, y, z + .7), (x + s * 2.4, y + .3, z + .4), .34, .1, caps=True)
        m.blob('white', (x, y, z), (.3, .8, .3), 6, 4)
    return m


def ribbon(m, mat, pts, w, f, dz=.15):
    """땅을 따라가는 길 — pts 가운데 줄, f(x, y) 땅 높이"""
    P = np.array(pts, float)
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    n = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2
    side = lambda i, s: (*(P[i] + s * n[i]), f(*(P[i] + s * n[i])) + dz)
    for i in range(len(P) - 1):
        facing(m, mat, side(i, -1), side(i + 1, -1), side(i + 1, 1), side(i, 1), (0, 0, 1))


def bend(pts, n=6, closed=False):
    """점들을 지나는 부드러운 줄(Catmull-Rom)"""
    P = [np.array(p, float) for p in pts]
    P = [P[-1]] + P + P[:2] if closed else [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(P[-2])]


def coast(m, R, xs, shore, f, mat, edge='stone', M=12, back=None):
    """물가 땅 — 가로 자리 xs 마다 물가 shore(x) 에서 뒤 테두리까지"""
    rim = lambda x: math.sqrt(max(0, R * R - x * x))
    cols = []
    for x in xs:
        a = max(shore(x), -rim(x)) if shore else -rim(x)
        b = max(a, min(back, rim(x)) if back is not None else rim(x))
        cols.append([(x, a + (b - a) * j / M) for j in range(M + 1)])
    P = [[(x, y, f(x, y)) for x, y in c] for c in cols]
    for a, b in zip(P, P[1:]):
        for j in range(M):
            q = a[j], b[j], b[j + 1], a[j + 1]
            facing(m, mat(*np.mean(q, axis=0)), *q, (0, 0, 1))
        for j, mt, o in ((0, edge, (0, -1, 0)), (M, 'rock', (0, 1, 0))):
            facing(m, mt, (*a[j][:2], 0), (*b[j][:2], 0), b[j], a[j], o)
    for c, o in ((P[0], (-1, 0, 0)), (P[-1], (1, 0, 0))):
        for p, q in zip(c, c[1:]):
            facing(m, edge, (*p[:2], 0), (*q[:2], 0), q, p, o)


def span(m, mat, T, L, W, top, under, n=16):
    """휜 다리 몸 — top(u) 윗면, under(u) 밑면"""
    us = np.linspace(-L / 2, L / 2, n + 1)
    ax = lambda u, v, k=0: np.append(np.subtract(T(u, v)[:2], T(0, 0)[:2]), k)
    for a, b in zip(us, us[1:]):
        for s in (-1, 1):
            v = s * W / 2
            facing(m, mat, T(a, v, under(a)), T(b, v, under(b)), T(b, v, top(b)), T(a, v, top(a)), ax(0, s))
        facing(m, 'cream', T(a, -W / 2, top(a)), T(b, -W / 2, top(b)), T(b, W / 2, top(b)), T(a, W / 2, top(a)), (0, 0, 1))
        facing(m, mat, T(a, -W / 2, under(a)), T(b, -W / 2, under(b)), T(b, W / 2, under(b)), T(a, W / 2, under(a)), (0, 0, -1))


def tower(m, T, w, d, h, mat='sky', band='white', step=3.6, z=0.0, crown=True):
    """고층 건물 — 층마다 띠, 세로 기둥"""
    plinth(m, mat, T, w, d, z, z + h, 0)
    c = lambda g: [T(a, b)[:2] for a, b in ((-w / 2 - g, -d / 2 - g), (w / 2 + g, -d / 2 - g), (w / 2 + g, d / 2 + g), (-w / 2 - g, d / 2 + g))]
    for i in range(1, int(h / step) + 1):
        m.frustum(band, c(.14), c(.14), z + i * step - .9, z + i * step - .1, caps=False)
    for p in c(.1):
        m.beam(band, (*p, z), (*p, z + h), .7)
    m.frustum('glass', c(.1), c(.1), z + .5, z + step - 1.1, caps=False)
    if crown:
        plinth(m, band, T, w, d, z + h, z + h + .7, .2)
        plinth(m, 'steel', T, w * .5, d * .5, z + h + .7, z + h + 2.6, 0)


def palm(m, x, y, h=8.0, z=0.0, r=3.0, n=7):
    lean = .08 * h * math.sin(x * 3 + y)
    m.tube('deck', [(x, y, z - .2), (x + lean * .4, y, z + h * .5), (x + lean, y, z + h)], [h * .035 + .06, h * .026 + .04, h * .022 + .03], 6)
    for i in range(n):
        t = 2 * math.pi * i / n + x
        c, s = math.cos(t), math.sin(t)
        P = lambda k, dz: (x + lean + r * k * c, y + r * k * s, z + h + dz)
        for a, b, w in ((P(0, 0), P(.55, r * .16), .3 * r), (P(.55, r * .16), P(1, -r * .3), .2 * r)):
            m.beam('leaf', a, b, w, .1, side=(-s, c, 0))


def shade(m, x, y, h=9.0, r=5.0, z=0.0, mat='leaf'):
    """넓게 퍼진 큰 나무"""
    for t in (0, 2.1, 4.2):
        m.beam('deck', (x, y, z - .2), (x + r * .4 * math.cos(t), y + r * .4 * math.sin(t), z + h * .6), r * .1)
    m.lathe('deck', [(r * .15, z - .2), (r * .1, z + h * .35)], 7, at=(x, y))
    for dx, dy, dz, k in ((0, 0, .78, .8), (.5, .1, .64, .6), (-.4, .4, .66, .6), (-.2, -.5, .62, .62)):
        m.blob(mat, (x + r * dx, y + r * dy, z + h * dz), (r * k, r * k, h * .2), 10, 5)


def walker(m, x, y, z=0.0, mat='sky'):
    m.lathe(mat, [(.2, z), (.3, z + .85), (.1, z + 1.4)], 6, at=(x, y))
    m.blob('cream', (x, y, z + 1.6), (.19, .19, .22), 6, 4)


def car(m, T, z, mat, L=4.2):
    plinth(m, mat, T, L, 1.8, z + .25, z + 1.0, 0)
    c = [T(a, b)[:2] for a, b in ((-L * .28, -.75), (L * .22, -.75), (L * .22, .75), (-L * .28, .75))]
    m.frustum('glass', c, c, z + 1.0, z + 1.55)


def swanboat(m, x, y, z, mat, ang=0.0):
    T = spot(x, y, ang)
    m.blob('white', T(0, 0, z + .5), (1.7, 1.3, .8), 9, 5)
    m.tube('white', [T(1.4, 0, z + .8), T(2.1, 0, z + 2.0), T(1.9, 0, z + 2.8), T(2.5, 0, z + 3.0)], [.36, .27, .34, .26], 6)
    m.beam('trim', T(2.7, 0, z + 2.95), T(3.3, 0, z + 2.8), .28, .18, caps=True)
    plinth(m, mat, T, 1.8, 1.7, z + 2.2, z + 2.5, 0)
    for a in (-.8, .8):
        m.beam('white', T(a, 0, z + .9), T(a, 0, z + 2.3), .12)


def scatter(rng, count, R, ok, gap):
    """겹치지 않게 흩뿌린 자리"""
    out = []
    for _ in range(count * 40):
        a, r = rng.random() * 2 * math.pi, R * rng.random() ** .5
        x, y = r * math.cos(a), r * math.sin(a)
        if ok(x, y) and all((x - p) ** 2 + (y - q) ** 2 > gap * gap for p, q in out):
            out.append((x, y))
            if len(out) == count:
                break
    return out


def lagoon(cx, cy, r, n=84):
    """연못 테두리 — r(각) 반지름"""
    return [(cx + r(t) * math.cos(t), cy + r(t) * math.sin(t)) for t in (2 * math.pi * i / n for i in range(n))]


def inside(ring, c, x, y, g=0.0):
    """별꼴 고리 안인가(가운데 c 기준, g 만큼 넉넉히)"""
    t = math.atan2(y - c[1], x - c[0])
    ang = [math.atan2(b - c[1], a - c[0]) for a, b in ring]
    k = min(range(len(ring)), key=lambda i: abs(math.remainder(ang[i] - t, 2 * math.pi)))
    return math.hypot(x - c[0], y - c[1]) < math.hypot(ring[k][0] - c[0], ring[k][1] - c[1]) + g


def dial(m, F, v, r, u=0.0):
    """시계 판"""
    m.loft('trim', [disc(F, u, v, r, .05, 16), disc(F, u, v, r, .3, 16), disc(F, u, v, r * .84, .34, 16)])
    m.loft('glass', [disc(F, u, v, r * .84, .2, 16), disc(F, u, v, r * .82, .28, 16)], (False, True))
    m.beam('deck', F(u, v, .34), F(u, v + r * .62, .34), r * .1, .06)
    m.beam('deck', F(u, v, .34), F(u + r * .42, v - r * .2, .34), r * .1, .06)


def lotus(m, x, y, z=0.0, r=1.2, flower=True):
    m.lathe('leaf', [(r, z + .05), (r * .9, z + .2), (0, z + .13)], 8, at=(x, y))
    if flower:
        m.blob('rose', (x + r * .4, y - r * .3, z + .7), (r * .32, r * .32, r * .4), 6, 4)


def cheonggyecheon():
    """청계천 — 2005년 다시 열린 물길. 청계광장의 두 단 폭포와 소라 모양 조형물 「스프링」, 돌다리 광통교, 징검다리(https://ko.wikipedia.org/wiki/청계천).
    광장 앞 한 도막만 짧게. 다리 사이 거리 · 건물은 어림."""
    m = Mesh()
    R, Z, C = 48.0, 5.2, 9.0
    ground(m, 51, -6, 0, 'water', rim=R / 51)
    flat = lambda x, y: Z
    lane = lambda x, y, z: 'steel' if 10.6 < abs(x) < 17 else 'cream'
    xs = np.array([C, 10.6, 13.8, 17, 19.6, 24, 29, 34, 38, 41.5, 44, 46, 47.2, 47.9])
    for s in (-1, 1):
        coast(m, R * .999, np.sort(xs * s), None, flat, lane, M=2)
        m.box('stone', *sorted((s * 4.3, s * C)), -46.8, 27, 0, 1.4)
        m.box('white', *sorted((s * 4.3, s * 5.1)), -46.8, 27, 1.4, 1.55)
        for i in range(3):   # 돌벽 켜 · 담쟁이
            m.beam('wall', (s * (C - .02), -46.8, 2.4 + i), (s * (C - .02), 29, 2.4 + i), .12)
        for i in range(22):
            y = -45 + 3.3 * i
            if abs(y + 2) > 5 and abs(y - 15) > 4:
                m.blob('leaf', (s * (C - .3), y, 4.4 - .5 * (i % 3)), (.7, 1.5, .9 + .3 * (i % 2)), 7, 4)
            m.lathe('leaf', [(.5, 1.3), (.35, 1.9), (0, 2.7)], 5, at=(s * 4.0, y + 1.2))
        F = lambda u, v, d, s=s: (s * (C + .3), u, v)
        parapet(m, 'patina', F, -46.6, 28.6, Z, 1.0, 1.5)
        for i in range(12):   # 이팝나무 가로수 · 가로등
            y = -36 + 6.6 * i
            tree(m, s * 18.4, y, 6, 2.0, Z, 'white' if i % 2 else 'leaf')
            if i % 2:
                lamp(m, s * 10.0, y, 4.2, Z)
        for i in range(6):   # 차
            car(m, spot(s * (12.2 + 3.2 * (i % 2)), -38 + 13 * i, math.pi / 2), Z, ('red', 'white', 'trim', 'sky', 'mint', 'white')[(i + (s > 0)) % 6])
        for i in range(22):
            m.box('white', *sorted((s * 13.7, s * 13.9)), -45 + 4 * i, -43 + 4 * i, Z + .02, Z + .06)
        for i, y in enumerate((-27, -9, 9, 25.5)):   # 빌딩
            h = (8, 13, 17, 22)[i] if s < 0 else (9, 12, 20, 16)[i]
            tower(m, spot(s * 28.2, y), 12.6, 14.6, h, ('sky', 'steel', 'cream', 'sky')[(i + (s > 0)) % 4], ('white', 'white', 'wall', 'cream')[(i + (s > 0)) % 4], 3.6, Z)
    # 광장 · 두 단 폭포
    coast(m, R * .999, np.linspace(-C, C, 5), lambda x: 28.0, flat, lambda x, y, z: 'cream', M=4)
    m.box('stone', -C, C, 25.4, 28, 0, 2.8)
    for i in range(9):
        for y, z0, z1 in ((27.9, 2.8, Z), (25.3, 0, 2.8)):
            x = -4 + .89 * i
            m.box(('white', 'sky')[i % 2], x, x + .89, y - .14, y + .1, z0, z1 + .08)
    m.box('sky', -4, 4, 28, 33, Z, Z + .1)
    for i in range(8):   # 물보라 돌
        m.blob('rock' if i % 2 else 'stone', (-3.6 + i, 24.6 - .5 * (i % 2), .3), (.7, .6, .6), 7, 4)
    m.lathe('white', [(2.6, 0), (2.6, .5), (2.2, .5), (2.2, .3)], 24, at=(0, 21))
    m.lathe('trim', [(.9, .35), (.9, .55), (0, .6)], 16, at=(0, 21))
    # 스프링 — 소라처럼 감아 오르는 20 m
    a = [(0, 0, 0)] * 0
    for mt, ph in (('red', 0), ('sky', math.pi)):
        for i in range(90):
            t = i / 90
            a.append((mt, ph + t * 13 * math.pi, t))
    for mt in ('red', 'sky'):
        q = [(t, p) for k, p, t in a if k == mt]
        P = lambda t, p, k: ((3.1 * (1 - t) ** .9) * k * math.cos(p), 38.5 + (3.1 * (1 - t) ** .9) * k * math.sin(p), Z + .8 + 19.6 * t)
        for (t0, p0), (t1, p1) in zip(q, q[1:]):
            h = 1.36 * (1 - .25 * t0)
            up = lambda c: (c[0], c[1], c[2] + h)
            o = (math.cos(p0), math.sin(p0), .3)
            facing(m, mt, P(t0, p0, 1), P(t1, p1, 1), up(P(t1, p1, .93)), up(P(t0, p0, .93)), o)
            facing(m, 'white', P(t0, p0, .9), P(t1, p1, .9), up(P(t1, p1, .84)), up(P(t0, p0, .84)), np.multiply(o, -1))
    m.lathe('white', [(4.6, Z), (4.6, Z + .5), (0, Z + .7)], 28, at=(0, 38.5))
    m.lathe('trim', [(.24, Z + 19.6), (0, Z + 22)], 8, at=(0, 38.5))
    # 광통교 — 돌기둥 위 널돌
    for y in (-5.4, -2, 1.4):
        for x in (-5.6, -2, 2, 5.6):
            m.box('stone', x - .6, x + .6, y - .6, y + .6, 0, 3.9)
            m.box('white', x - .8, x + .8, y - .8, y + .8, 3.9, 4.3)
        m.box('stone', -C, C, y - .5, y + .5, 4.3, 4.8)
    m.box('cream', -C - .4, C + .4, -6.4, 2.4, 4.8, 5.35)
    for y in (-6.1, 2.1):
        for i in range(8):
            m.box('white', -8.6 + 2.46 * i - .26, -8.6 + 2.46 * i + .26, y - .26, y + .26, 5.35, 6.7)
            m.blob('white', (-8.6 + 2.46 * i, y, 6.9), (.26, .26, .26), 6, 4)
        m.beam('white', (-8.6, y, 6.3), (8.6, y, 6.3), .24, .26)
    # 모전교 — 무지개 돌다리
    T = spot(0, 15)
    span(m, 'stone', T, 2 * C, 6, lambda u: Z + .5, lambda u: .8 + 3.6 * math.sqrt(max(0, 1 - (u / 8.2) ** 2)) if abs(u) < 8.2 else 0, 18)
    for s in (-1, 1):
        parapet(m, 'white', lambda u, v, d, s=s: (u, 15 + s * 2.8, v), -8.8, 8.8, Z + .5, 1.0, 1.2)
    for y in (-34, -17, 7.6):   # 징검다리
        for i in range(6):
            m.box('white', -3.9 + 1.4 * i, -3.0 + 1.4 * i, y - .7, y + .7, 0, 1.2)
    for y in (-24, -11):   # 등불 줄
        for i in range(13):
            x = -9 + 1.5 * i
            z = 8.4 - 1.8 * (1 - (x / 9) ** 2)
            if i:
                m.beam('deck', pz, (x, y, z), .07)
            pz = (x, y, z)
            if 0 < i < 12:
                m.blob(('red', 'glass', 'mint', 'rose', 'sky')[i % 5], (x, y, z - .5), (.42, .42, .52), 8, 5)
        for s in (-1, 1):
            m.beam('frame', (s * 9.3, y, Z), (s * 9.3, y, 8.6), .16)
    for i, (x, y) in enumerate(((-6, -40), (-7, -28), (6.4, -31), (7, -20), (-6.4, -14), (6.8, -10), (-7, 8), (6, 6), (6.6, 20), (-6.8, 21), (-5.2, -21), (5.0, -38), (0, -34), (-3, 34), (5, 32), (-6, 38))):
        walker(m, x, y, 1.2 if x == 0 else Z if y > 28 else 1.5, ('red', 'sky', 'trim', 'mint', 'rose')[i % 5])
    return m


def uenopark():
    """우에노 공원 — 1873년 문을 연 공원. 시노바즈 연못과 벤텐도, 벚나무 길, 오층탑, 뒤쪽 국립 박물관(https://en.wikipedia.org/wiki/Ueno_Park).
    서로 떨어진 것을 한 무대에 모았고 크기는 어림. 사이고 동상은 개와 함께 선 모습만, 칼은 뺐다."""
    m = Mesh()
    R = 66.0
    ground(m, 70, -8, 0, 'water', rim=R / 70)
    c = (-8.0, -20.0)
    pond = lagoon(*c, lambda t: (27 + 7 * abs(math.cos(t)) + 2.4 * math.sin(3 * t + 1)) * (1 if math.sin(t) < 0 else .9))
    f = lambda x, y: 1.2 + 6 * ease((y - 10) / 12)
    terrain(m, R * .999, f, lambda x, y, z: 'grass', pond, c, 12)
    P = np.array(pond)
    near = lambda k: [tuple(np.array(c) + (p - c) * k) for p in np.vstack([P, P[:1]])]
    ribbon(m, 'cream', near(1.09), 3.0, f)
    for p in near(1.012)[:-1:3]:
        m.beam('white', (*p, 1.2), (*p, 2.1), .3)
    # 연잎이 덮은 왼쪽 연못
    rng = np.random.default_rng(8)
    pads = scatter(rng, 95, 60, lambda x, y: inside(pond, c, x, y, -2.5) and x < c[0] + 1 and math.hypot(x + 8, y + 20) > 11.5 and abs(x + 8) > 3, 2.3)
    for i, (x, y) in enumerate(pads):
        lotus(m, x, y, 0, 1.15, i % 3 == 0)
    # 벤텐도 — 섬 위 여덟모 전각
    m.lathe('stone', [(10.4, 0), (10.4, 1.3), (10, 1.5)], 36, at=c)
    m.lathe('cream', [(10, 1.5), (0, 1.55)], 36, at=c)
    oc = lambda r: [(c[0] + r * math.cos(math.pi / 8 + math.pi * i / 4), c[1] + r * math.sin(math.pi / 8 + math.pi * i / 4)) for i in range(8)]
    m.frustum('white', oc(6.6), oc(6.4), 1.5, 2.6)
    m.frustum('red', oc(4.4), oc(4.4), 2.6, 7.6)
    for i in range(8):
        F, w = wall(oc(5.4)[i], oc(5.4)[(i + 1) % 8])
        m.lathe('red', [(.3, 2.6), (.27, 6.8)], 8, at=oc(5.4)[i])
        m.beam('trim', F(-w, 6.3, 0), F(w, 6.3, 0), .3, .5)
        parapet(m, 'red', F, -w, w, 2.6, .9, 1.0, .5)
        G, w = wall(oc(4.4)[i], oc(4.4)[(i + 1) % 8])
        m.pane('glass', G, 0, 3.0, w * 1.3, 3.0, .08, 0)
        m.beam('red', G(0, 3, .14), G(0, 6, .14), .12)
    swept(m, 'patina', oc(8.2), oc(3.4), 6.8, 9.6, 1.2, under='red', ridge='trim', cut=4)
    m.frustum('white', oc(3.5), oc(3.5), 9.2, 11.2)
    swept(m, 'patina', oc(6.0), oc(.4), 11.2, 16, 1.0, under='red', ridge='trim', cut=4)
    m.lathe('trim', [(.5, 15.8), (.8, 16.6), (.3, 17.2), (.5, 17.8), (0, 19)], 10, at=c)
    # 섬으로 가는 둑길과 다리, 돌등
    T = spot(c[0], c[1] - 20.5, math.pi / 2)
    span(m, 'stone', T, 22, 4.4, lambda u: 1.6 + 1.3 * max(0, math.cos(u / 22 * math.pi)), lambda u: 1.7 * max(0, math.cos(u / 16 * math.pi)) if abs(u) < 8 else -.1, 14)
    for s in (-1, 1):
        for i in range(8):
            u = -10.4 + 3 * i
            z = 1.6 + 1.3 * max(0, math.cos(u / 22 * math.pi))
            m.beam('red', T(u, s * 2, z), T(u, s * 2, z + 1.2), .28)
            m.blob('trim', T(u, s * 2, z + 1.35), (.2, .2, .22), 6, 4)
            if i:
                m.beam('red', T(u - 3, s * 2, zp + 1), T(u, s * 2, z + 1), .2)
            zp = z
    for x, y in ((-16, -20), (0, -20), (-13, -13), (-3, -13)):
        m.lathe('stone', [(.6, 1.5), (.3, 1.9), (.26, 3.0), (.7, 3.2), (.5, 3.9), (.95, 4.1), (0, 4.9)], 6, at=(x, y))
        tree(m, x + (2 if x > -8 else -2) * .6, y + 2.6, 5, 1.8, 1.5, 'rose')
    for i, (x, y, a) in enumerate(((10, -28, .4), (16, -20, 2.2), (13, -12, 3.6), (7, -34, 1.0), (19, -29, 5))):
        swanboat(m, x, y, 0, ('rose', 'sky', 'mint', 'trim', 'red')[i], a)
    # 벚나무 길
    road = bend([(30, -57), (33, -38), (35, -16), (28, 4), (14, 15), (2, 26), (-1, 36)])
    ribbon(m, 'cream', road, 5, f)
    for i in range(1, len(road) - 1, 2):
        if road[i][1] > 22:
            continue
        d = np.subtract(road[i + 1], road[i - 1])
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        for s in (-1, 1):
            x, y = np.array(road[i]) + n * s * 4.4
            if math.hypot(x, y) < R - 3 and not inside(pond, c, x, y, 2):
                m.lathe('deck', [(.34, f(x, y)), (.22, f(x, y) + 3)], 6, at=(x, y))
                m.blob(('rose', 'white')[(i // 2 + s) % 4 == 0], (x, y, f(x, y) + 4.8), (2.7, 2.7, 1.9), 9, 5)
    for i in range(9):   # 꽃놀이 돗자리
        x, y = 43 + 3.4 * (i % 3), -26 + 6 * (i // 3)
        m.box(('sky', 'red', 'mint')[i % 3], x - 1.3, x + 1.3, y - 1.6, y + 1.6, 1.2, 1.32)
        for s in (-1, 1):
            walker(m, x + .5 * s, y + .6 * s, .9, ('trim', 'white', 'rose')[(i + s) % 3])
    # 국립 박물관 본관 — 기와지붕 얹은 돌집
    y0 = 47
    z = f(0, y0)
    T = spot(-1, y0)
    plinth(m, 'stone', T, 42, 12, z - 2, z + 1.2, .8)
    plinth(m, 'cream', T, 42, 12, z + 1.2, z + 9.4, 0)
    for k, w, n in ((3, 21, 11), (0, 6, 3), (2, 6, 3)):
        F = face(k, 21, 6, -1, y0)
        bays(m, F, w, z + 1.2, ((4.2, 'sq'), (4.0, 'sq')), n, 'wall', .3)
    giwa(m, T, 42, 12, z + 9.6, 5.0, 1.4, 1.5, 5, .5, 1.0, .8, tile='patina', ridge='trim')
    T = spot(-1, y0 - 8)
    plinth(m, 'cream', T, 9, 6, z + 1.0, z + 5.4, 0)
    F = lambda u, v, d: (-1 + u, y0 - 11 - d, v)
    for u in (-3, 0, 3):
        rounded(m, 'deck', F, u, z + 1.0, 2.0, 3.4, .1)
    giwa(m, spot(-1, y0 - 8, math.pi / 2), 6, 9, z + 5.4, 2.8, 1.0, 1.0, 0, 1, .9, .4, tile='patina', ridge='trim', gable='white')
    m.box('white', -7, 5, y0 - 13, y0 - 11, z - 1.5, z + .6)
    m.box('stone', -13, 11, y0 - 24, y0 - 17, f(0, y0 - 17) - .5, f(0, y0 - 17) + .5)   # 분수 못
    m.box('sky', -12, 10, y0 - 23, y0 - 18, f(0, y0 - 17) + .3, f(0, y0 - 17) + .4)
    for i in range(5):
        x = -9 + 4 * i
        m.lathe('white', [(.12, f(0, 30) + .3), (.3, f(0, 30) + 3.4), (0, f(0, 30) + 4)], 7, at=(x, y0 - 20.5))
    # 오층탑
    cx, cy = -38.0, 27.0
    z = f(cx, cy)
    m.box('stone', cx - 5.2, cx + 5.2, cy - 5.2, cy + 5.2, z - 2, z + 1.2)
    z += 1.2
    for i in range(5):
        w = 3.1 - .3 * i
        m.box('red', cx - w, cx + w, cy - w, cy + w, z, z + 3.6)
        for k in range(4):
            F = face(k, w, w, cx, cy)
            for u in (-w, -w / 3, w / 3, w):
                m.beam('deck', F(u, z, .05), F(u, z + 3, .05), .24)
            m.pane('white', F, 0, z + .7, w * .5, 1.7, .08, 0)
            m.beam('trim', F(-w, z + 2.9, .1), F(w, z + 2.9, .1), .2, .3)
        swept(m, 'roof', rect(cx - w, cx + w, cy - w, cy + w, 2.1), rect(cx - w, cx + w, cy - w, cy + w, -.6 if i < 4 else .1 - w), z + 3.1, z + (4.8 if i < 4 else 6), .9, under='red', ridge='wall', cut=4)
        z += 4.0
    m.lathe('trim', [(.3, z + 1.8), (.24, z + 7), (0, z + 8.4)], 7, at=(cx, cy))
    for i in range(6):
        m.lathe('trim', [(.24, z + 2.8 + .6 * i), (.75 - .06 * i, z + 2.95 + .6 * i), (.24, z + 3.1 + .6 * i)], 10, at=(cx, cy))
    # 개와 함께 선 동상
    cx, cy, z = 42.0, 10.0, f(42, 10)
    m.lathe('stone', [(4, z), (4, z + .6), (3.2, z + .6), (3.2, z + 1.2)], 8, at=(cx, cy))
    m.frustum('white', rect(cx - 1.6, cx + 1.6, cy - 1.4, cy + 1.4), rect(cx - 1.3, cx + 1.3, cy - 1.1, cy + 1.1), z + 1.2, z + 5)
    z += 5
    for u in (-.4, .4):
        m.beam('patina', (cx + u, cy, z), (cx + u * .8, cy, z + 1.8), .5)
    m.lathe('patina', [(1.0, z + 1.5), (.95, z + 2.6), (1.1, z + 3.8), (.35, z + 4.2)], 10, at=(cx, cy))
    m.blob('patina', (cx, cy, z + 4.7), (.5, .5, .58), 10, 6)
    for s in (-1, 1):
        m.tube('patina', [(cx + s * .95, cy, z + 3.7), (cx + s * 1.3, cy - .2, z + 2.7), (cx + s * .9, cy - .7, z + 2.2)], [.34, .3, .22], 7)
    m.blob('patina', (cx + 1.9, cy - .3, z + .9), (.7, .36, .42), 8, 5)
    m.blob('patina', (cx + 2.5, cy - .3, z + 1.4), (.32, .26, .3), 7, 5)
    for a, b in ((1.5, -.5), (1.5, -.1), (2.3, -.5), (2.3, -.1)):
        m.beam('patina', (cx + a, cy + b, z), (cx + a, cy + b, z + .8), .16)
    ok = lambda x, y: not inside(pond, c, x, y, 6) and min(np.min(np.linalg.norm(np.array(road) - (x, y), axis=1)), 99) > 7.5 and not (abs(x + 1) < 25 and y > 20) and math.hypot(x + 38, y - 27) > 8 and math.hypot(x - 42, y - 10) > 6 and not (39 < x < 53 and -30 < y < -10)
    for i, (x, y) in enumerate(scatter(rng, 95, R - 3, ok, 4.2)):
        tree(m, x, y, 6 + 3 * rng.random(), 2.4, f(x, y) - .1, ('leaf', 'rose', 'leaf', 'trim', 'leaf')[i % 5])
    return m


def centralpark():
    """센트럴 파크 — 1858년 처음 열린 공원. 무쇠 다리 보 브리지(길이 27 m), 베데스다 테라스와 천사 분수, 벨베디어 성, 둘레의 고층 건물(https://en.wikipedia.org/wiki/Central_Park).
    보 브리지 말고는 어림이고, 서로 떨어진 것을 한 무대에 모았다."""
    m = Mesh()
    R = 74.0
    ground(m, 78, -8, 0, 'water', rim=R / 78)
    c = (-10.0, -24.0)
    lake = lagoon(*c, lambda t: 9.2 + 20 * abs(math.sin(t)) ** 1.6 + 5 * abs(math.cos(t * 1.5 + .4)) * abs(math.sin(t)) ** 1.2)
    f = lambda x, y: 1.4 + 7 * math.exp(-((x + 36) / 15) ** 2 - ((y - 17) / 13) ** 2) + 1.6 * math.sin(x * .09 + 1) * math.sin(y * .1) * ease((math.hypot(x + 10, y + 24) - 30) / 20) * ease((56 - math.hypot(x, y)) / 12)
    lawn = lambda x, y: ((x - 2) / 25) ** 2 + ((y - 34) / 12) ** 2 < 1
    terrain(m, R * .999, f, lambda x, y, z: 'cream' if math.hypot(x, y) > 53 and y > -30 else 'grass', lake, c, 16)
    P = np.array(lake)
    for k, p in enumerate(P[::3]):
        q = np.array(c) + (p - c) * 1.01
        if abs(p[1] - c[1]) > 5:
            m.blob('rock', (*q, 1.1), (1.0 + .4 * (k % 3), 1.0, .7), 7, 4)
    # 보 브리지
    T = spot(*c)
    top = lambda u: 2.0 + 2.5 * math.cos(u / 27 * math.pi)
    span(m, 'white', T, 27, 4.6, top, lambda u: min(top(u) - .55, .2 + 3.3 * math.sqrt(max(0, 1 - (u / 9.6) ** 2))) if abs(u) < 9.6 else .4, 22)
    for s in (-1, 1):
        us = np.linspace(-13, 13, 19)
        for a, b in zip(us, us[1:]):
            m.beam('white', T(a, s * 2.2, top(a) + 1.2), T(b, s * 2.2, top(b) + 1.2), .26, .2)
            m.beam('white', T(a, s * 2.2, top(a)), T(a, s * 2.2, top(a) + 1.2), .18)
            for t in range(6):   # 고리 무늬 난간
                g, h, w = 2 * math.pi * t / 6, 2 * math.pi * (t + 1) / 6, (a + b) / 2
                m.beam('white', T(w + .42 * math.cos(g), s * 2.2, top(w) + .62 + .42 * math.sin(g)), T(w + .42 * math.cos(h), s * 2.2, top(w) + .62 + .42 * math.sin(h)), .1)
        for u in (-13, -5.6, 5.6, 13):
            m.lathe('white', [(.5, top(u) + 1.2), (.7, top(u) + 1.9), (.4, top(u) + 2.0)], 8, at=T(u, s * 2.2)[:2])
            m.blob('rose', T(u, s * 2.2, top(u) + 2.2), (.6, .6, .4), 7, 4)
    for x, y, a in ((-14, -38, .3), (-4, -42, 2.6), (-16, -8, 1.2), (-6, -2, 4)):   # 노 젓는 배
        T = spot(x, y, a)
        hull = lambda g, z: [T(u * g, v * g, z) for u, v in ((-1.9, -.6), (1, -.7), (2.2, 0), (1, .7), (-1.9, .6))]
        m.loft('deck', [hull(.7, .0), hull(1, .7)], (False, True))
        walker(m, *T(-.3, 0)[:2], .4, 'red')
        for s in (-1, 1):
            m.beam('cream', T(0, s * .6, .8), T(-.4, s * 2.4, .3), .1)
    # 베데스다 테라스 · 천사 분수
    bx, by, z = 27.0, 9.0, 1.4
    m.box('cream', bx - 13, bx + 13, by, by + 8, 0, z + 5.2)
    m.box('white', bx - 13.4, bx + 13.4, by - .4, by + 8.4, z + 5.2, z + 5.8)
    F = lambda u, v, d: (bx + u, by - d, v)
    for i in range(7):
        u = -7.2 + 2.4 * i
        rounded(m, 'deck', F, u, z, 1.8, 4.4, .06)
        m.beam('white', F(u - 1.2, z, .2), F(u - 1.2, z + 4.6, .2), .4)
    parapet(m, 'white', F, -13, 13, z + 5.8, 1.1, 1.0, 0)
    for s in (-1, 1):   # 큰 계단
        for i in range(12):
            m.box('white', *sorted((bx + s * 9.6, bx + s * 13)), by - .75 * (12 - i), by, z - .4, z + 5.6 * (i + 1) / 13)
        m.beam('cream', (bx + s * 9.4, by - 9, z + .9), (bx + s * 9.4, by, z + 6.2), .4, 1.0, caps=True)
    fx, fy = bx - 2, by - 17.5
    m.lathe('cream', [(12.4, z), (12.4, z + .15), (0, z + .16)], 36, at=(fx, fy))
    m.lathe('white', [(6.6, z), (6.6, z + 1.0), (6.0, z + 1.0), (6.0, z + .6)], 32, at=(fx, fy))
    m.lathe('sky', [(6.0, z + .7), (0, z + .7)], 32, at=(fx, fy))
    m.lathe('patina', [(1.2, z), (1.0, z + 2.2), (2.7, z + 2.8), (2.7, z + 3.1), (.8, z + 3.0), (.6, z + 4.6), (1.3, z + 5.0), (1.3, z + 5.2), (0, z + 5.4)], 16, at=(fx, fy))
    figure(m, 'patina', fx, fy, z + 5.3, 3.4)
    for s in (-1, 1):
        m.beam('patina', (fx + s * .2, fy + .3, z + 7.9), (fx + s * 1.7, fy + .6, z + 9.1), 1.0, .14)
        m.beam('patina', (fx + s * 1.7, fy + .6, z + 9.1), (fx + s * 2.3, fy + .7, z + 7.6), .7, .12, caps=True)
        m.beam('patina', (fx + s * .4, fy, z + 7.7), (fx + s * 1.1, fy - .8, z + 7.0), .22)
    for i in range(12):
        t = 2 * math.pi * i / 12
        m.beam('white', (fx + 2.6 * math.cos(t), fy + 2.6 * math.sin(t), z + 2.9), (fx + 3.4 * math.cos(t), fy + 3.4 * math.sin(t), z + .7), .12)
    # 벨베디어 성 — 바위 위 돌집
    cx, cy = -36.0, 17.0
    z = f(cx, cy)
    for i in range(7):
        t = 2 * math.pi * i / 7
        m.blob('rock', (cx + 6.4 * math.cos(t), cy + 5 * math.sin(t), z - .8), (3.2, 2.8, 2.6), 8, 5)
    m.box('stone', cx - 7, cx + 6, cy - 4.4, cy + 4, z - 3, z + 1)
    m.box('stone', cx - 3.4, cx + 3, cy - 2.6, cy + 3, z + 1, z + 7)
    m.box('stone', cx + 2, cx + 5.4, cy - 3.4, cy, z + 1, z + 11.5)
    m.lathe('stone', [(.95, z + 11), (.95, z + 14.6), (1.2, z + 14.8)], 10, at=(cx + 4.7, cy - 2.6))
    m.lathe('roof', [(1.35, z + 14.8), (0, z + 18)], 10, at=(cx + 4.7, cy - 2.6))
    flag(m, cx + 4.7, cy - 2.6, z + 18, z + 19.2, 2.4, ('red', 'white', 'sky'), .2, 6)
    m.beam('deck', (cx + 4.7, cy - 2.6, z + 17.6), (cx + 4.7, cy - 2.6, z + 19.4), .12)
    for x0, x1, yy0, yy1, zt in ((cx - 3.4, cx + 3, cy - 2.6, cy + 3, z + 7), (cx + 2, cx + 5.4, cy - 3.4, cy, z + 11.5), (cx - 7, cx + 6, cy - 4.4, cy + 4, z + 1)):
        for k in range(4):
            G, w = face(k, (x1 - x0) / 2, (yy1 - yy0) / 2, (x0 + x1) / 2, (yy0 + yy1) / 2), ((yy1 - yy0) if k % 2 == 0 else (x1 - x0)) / 2
            n = max(2, int(w * 1.4))
            for i in range(n):
                u = -w + 2 * w * (i + .5) / n
                m.plate('cream', G, u - w / n * .5, u + w / n * .5, zt, zt + .8, -.4, .1)
            if zt > z + 2:
                for v in (z + 2.2, zt - 3):
                    rounded(m, 'glass', G, 0, v, 1.0, 2.0, .08)
    # 산책로 · 회전목마
    for pts, w in (([(-46, -46), (-34, -26), (-25, -24)], 3), ([(4, -24), (14, -16), (24, -20)], 3), ([(27, 18), (22, 26), (2, 22), (-20, 24), (-30, 32)], 3), ([(28, -22), (36, -34), (40, -52)], 3)):
        ribbon(m, 'cream', bend(pts), w, f, .2)
    cx, cy = -46.0, -10.0
    z = f(cx, cy)
    m.lathe('white', [(5.4, z - .4), (5.4, z + .7), (0, z + .72)], 20, at=(cx, cy))
    m.lathe('trim', [(.8, z), (.8, z + 5)], 10, at=(cx, cy))
    for i in range(20):
        t0, t1 = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
        a, b = (cx + 5.8 * math.cos(t0), cy + 5.8 * math.sin(t0), z + 4.6), (cx + 5.8 * math.cos(t1), cy + 5.8 * math.sin(t1), z + 4.6)
        facing(m, ('red', 'cream')[i % 2], a, b, (cx, cy, z + 8), (cx, cy, z + 8), (math.cos(t0), math.sin(t0), 1))
        if i % 2 == 0:
            p = (cx + 4.4 * math.cos(t0), cy + 4.4 * math.sin(t0))
            m.beam('trim', (*p, z + .7), (*p, z + 5), .12)
            m.blob(('white', 'rose', 'sky')[i // 2 % 3], (*p, z + 1.9), (.7, .4, .42), 7, 4)
    # 둘레 길과 고층 건물
    ring = lambda r, a0, a1, n: [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
    ribbon(m, 'steel', ring(56, -22, 202, 60), 4.6, f, .22)
    for i in range(16):
        a = math.radians(-18 + 14.4 * i)
        car(m, spot((55 + 2 * (i % 2)) * math.cos(a), (55 + 2 * (i % 2)) * math.sin(a), a + math.pi / 2), 1.6, ('trim', 'trim', 'white', 'red')[i % 4])
    hs = (24, 31, 22, 36, 48, 30, 58, 38, 27, 44, 32, 0, 25, 29, 21)
    for i, h in enumerate(hs):
        a = math.radians(-14 + 208 * i / (len(hs) - 1))
        T = spot(65 * math.cos(a), 65 * math.sin(a), a + math.pi / 2)
        if h:
            slim = h > 50
            tower(m, T, 7.4 if slim else 11.6, 7.4 if slim else 9.6, h, ('cream', 'sky', 'wall', 'steel', 'sky', 'red')[i % 6], ('white', 'white', 'cream', 'white', 'cream')[i % 5], 3.6, 1.4)
            if i % 5 == 4:
                m.lathe('trim', [(1.2, h + 3), (.4, h + 9), (0, h + 13)], 8, at=T(0, 0)[:2])
        else:   # 쌍둥이 탑 아파트
            tower(m, T, 13, 9.6, 22, 'cream', 'wall', 3.6, 1.4, False)
            for s in (-1, 1):
                q = T(s * 4.2, 0)[:2]
                S = spot(*q, a + math.pi / 2)
                tower(m, S, 4.4, 6, 15, 'cream', 'white', 3.6, 23.4, False)
                m.lathe('white', [(2.2, 38.4), (2.2, 41), (1.4, 41.4), (1.2, 43.6), (0, 46)], 10, at=q)
    rng = np.random.default_rng(5)
    ok = lambda x, y: not inside(lake, c, x, y, 3.4) and not lawn(x, y) and not (bx - 16 < x < bx + 16 and by - 32 < y < by + 11) and math.hypot(x + 36, y - 17) > 11 and math.hypot(x + 46, y + 10) > 8 and not (abs(y + 24) < 3 and -26 < x < 6)
    for i, (x, y) in enumerate(scatter(rng, 165, 52, ok, 3.7)):
        tree(m, x, y, 6 + 3.4 * rng.random(), 2.4, f(x, y) - .1, ('leaf', 'trim', 'leaf', 'red', 'leaf', 'rose', 'leaf')[i % 7])
    for x, y in ((-52, -44), (-40, -58), (-22, -66), (0, -68), (20, -64), (34, -56), (46, -46), (52, -34), (-58, -32), (8, -60), (-30, -56)):
        tree(m, x, y, 8, 2.8, f(x, y), 'leaf')
    for i in range(10):   # 잔디밭 소풍
        x, y = -14 + 8 * (i % 5), 30 + 7 * (i // 5)
        m.box(('red', 'sky', 'white')[i % 3], x - 1.2, x + 1.2, y - 1, y + 1, f(x, y), f(x, y) + .12)
        walker(m, x + .4, y, f(x, y) - .2, ('trim', 'mint', 'rose')[i % 3])
    return m


def copacabana():
    """코파카바나 해변 — 4 km 초승달 모래밭과 검고 흰 물결무늬 산책로, 흰 호텔 코파카바나 팰리스, 뒤의 바위산(https://en.wikipedia.org/wiki/Copacabana,_Rio_de_Janeiro).
    길이를 아주 짧게 줄였고 건물 크기는 어림. 양 끝 요새는 넣지 않았다."""
    m = Mesh()
    R = 80.0
    ground(m, 84, -8, 0, 'water', rim=R / 84)
    C = np.array([0.0, -74.0])
    S0 = 62.0
    rmax = lambda t: -(C @ (math.cos(t), math.sin(t))) + math.sqrt((C @ (math.cos(t), math.sin(t))) ** 2 - C @ C + R * R * .997)
    ts = [t for t in np.linspace(0, math.pi, 400) if rmax(t) > S0]
    t0, t1 = ts[0], ts[-1]
    def hill(x, y):
        return 27 * math.exp(-((x + 34) / 15) ** 2 - ((y - 58) / 11) ** 2) + 36 * math.exp(-((x + 5) / 14) ** 2 - ((y - 70) / 9) ** 2) + 22 * math.exp(-((x - 26) / 14) ** 2 - ((y - 64) / 10) ** 2)
    def z_(r, x, y):
        return 1.5 * ease((r - S0) / 14) + hill(x, y) * ease((r - 112) / 8)
    def P(t, r, dz=0.0):
        r = min(r, rmax(t))
        x, y = C + r * np.array([math.cos(t), math.sin(t)])
        return (x, y, z_(r, x, y) + dz)
    A = np.linspace(t0, t1, 121)
    rows = ((62, 'wall'), (65, 'cream'), (72, 'cream'), (80, 'cream'), (84, 'white'), (90, 'steel'), (98, 'stone'), (112, 'stone'), (116, 'leaf'), (121, 'leaf'), (126, 'leaf'), (131, 'leaf'), (136, 'leaf'), (142, 'leaf'), (148, 'leaf'), (155, None))
    for (r0, mt), (r1, _) in zip(rows, rows[1:]):
        for i, (a, b) in enumerate(zip(A, A[1:])):
            q = P(a, r0), P(b, r0), P(b, r1), P(a, r1)
            if np.linalg.norm(np.subtract(q[0], q[3])) + np.linalg.norm(np.subtract(q[1], q[2])) > .02:
                steep = mt == 'leaf' and np.mean([p[2] for p in q]) > 13 and math.sin(i * .9 + r0) > -.35
                facing(m, 'rock' if steep else mt, *q, (0, 0, 1))
    for a, b in zip(A, A[1:]):
        p, q = P(a, 999), P(b, 999)
        facing(m, 'rock', (*p[:2], 0), (*q[:2], 0), q, p, (*p[:2], 0))
    B = np.linspace(t0, t1, 260)
    wv = lambda t, k: 85.1 + 1.5 * k + .75 * math.sin(t * 120)
    for a, b in zip(B, B[1:]):   # 물결무늬
        for k in range(3):
            if rmax(a) > 90 and rmax(b) > 90:
                facing(m, 'deck', P(a, wv(a, k), .06), P(b, wv(b, k), .06), P(b, wv(b, k) + .75, .06), P(a, wv(a, k) + .75, .06), (0, 0, 1))
    for off, w in ((-1.0, 1.3), (-5, .7), (-9.5, .5)):   # 밀려오는 물거품
        for a, b in zip(A, A[1:]):
            r = lambda t: S0 + off + .9 * math.sin(t * 46 + off)
            p, q = P(a, r(a) - w), P(b, r(b) - w)
            facing(m, 'white', (*p[:2], .08), (*q[:2], .08), (*P(b, r(b))[:2], .08), (*P(a, r(a))[:2], .08), (0, 0, 1))
    mid = lambda r, n: [t for t in np.linspace(t0, t1, n) if rmax(t) > r + 1.5]
    for t in mid(94, 90)[::3]:   # 차선 · 차
        m.beam('white', P(t - .012, 94, .04), P(t + .012, 94, .04), .22, .04)
    for i, t in enumerate(mid(94, 26)):
        car(m, spot(*P(t, 92 + 4 * (i % 2))[:2], t + math.pi / 2), 1.5, ('trim', 'white', 'red', 'sky', 'mint')[i % 5])
    for i, t in enumerate(mid(90, 34)):
        x, y, z = P(t, 84.6 if i % 2 else 90)
        palm(m, x, y, 7 + (i % 3), z, 2.6, 6)
    # 파라솔 · 수건 · 사람
    rng = np.random.default_rng(9)
    for i in range(86):
        t, r = t0 + (t1 - t0) * rng.random(), 67 + 13 * rng.random()
        if rmax(t) < r + 2:
            continue
        x, y, z = P(t, r)
        mt = ('red', 'trim', 'sky', 'mint', 'rose', 'white')[i % 6]
        if i % 3:
            m.beam('white', (x, y, z), (x, y, z + 2.2), .12)
            m.lathe(mt, [(1.5, z + 1.9), (.8, z + 2.5), (0, z + 2.8)], 8, at=(x, y))
        else:
            walker(m, x, y, z, mt)
        m.box(('white', 'sky', 'rose')[i % 3], x + 1, x + 1.8, y - .9, y + .9, z + .03, z + .1)
    for t in (math.radians(66), math.radians(112)):   # 비치 발리볼 그물 · 구조대 초소
        T = spot(*P(t, 74)[:2], t + math.pi / 2)
        for u in (-3, 3):
            m.beam('trim', T(u, 0, .8), T(u, 0, 3.6), .16)
        for v in (2.3, 2.8, 3.3):
            m.beam('white', T(-3, 0, v), T(3, 0, v), .08)
        S = spot(*P(t + .13, 81)[:2], t + math.pi / 2)
        plinth(m, 'white', S, 2.4, 2.4, 1.2, 5.6, 0)
        plinth(m, 'red', S, 3.2, 3.2, 5.6, 6.0, 0)
        plinth(m, 'glass', S, 2.5, 2.5, 4.0, 5.2, 0)
    # 호텔 줄 — 가운데 흰 코파카바나 팰리스
    for i, t in enumerate(np.linspace(t0 + .05, t1 - .05, 13)):
        x, y, z = P(t, 105)
        if math.hypot(x, y) > R - 8:
            continue
        T = spot(x, y, t - math.pi / 2)
        if i == 6:
            for w, d, h, u in ((12, 10, 19, 0), (9, 9, 15, -10), (9, 9, 15, 10)):
                S = lambda a, b, zz=0, u=u: T(a + u, b, zz)
                plinth(m, 'white', S, w, d, z, z + h, 0)
                F, hw = wall(S(-w / 2, -d / 2)[:2], S(w / 2, -d / 2)[:2])
                bays(m, F, hw, z, ((4, 'arch'),) + ((3.6, 'sq'),) * int((h - 4) / 3.6), 5 if u == 0 else 4, 'cream', .2)
                plinth(m, 'trim', S, w, d, z + h, z + h + .5, .3)
                parapet(m, 'white', F, -hw, hw, z + h + .5, .9, 1.0)
            flag(m, *T(0, 0)[:2], z + 23, z + 25, 4, ('leaf', 'trim', 'leaf'), .3, 9)
            m.beam('steel', T(0, 0, z + 19), T(0, 0, z + 25.2), .2)
            m.box('sky', *sorted((T(-6, -8)[0], T(6, -8)[0])), T(0, -8)[1] - .8, T(0, -8)[1] + .8, z, z + .15)
        elif abs(i - 6) > 1:
            tower(m, T, 10.4, 9, (17, 22, 26, 19, 24)[i % 5], ('sky', 'cream', 'wall', 'mint', 'steel')[i % 5], 'white', 3.4, z)
    # 바다 — 돛단배 · 서퍼
    for x, y, k in ((-34, -44, 1), (16, -52, 1.2), (40, -36, .9), (-8, -34, .8), (-52, -30, .8)):
        hull = lambda g, zz: [(x + a * g * k, y + b * g * k, zz) for a, b in ((-3.4, -1), (2.4, -1.1), (4.2, 0), (2.4, 1.1), (-3.4, 1))]
        m.loft('white', [hull(.8, -.1), hull(1, 1.0 * k)], (False, True))
        m.beam('deck', (x, y, 1), (x, y, 9 * k), .16)
        for mt, a in ((('red', 'sky', 'trim')[int(k * 10) % 3], 3.2), ('white', -2.8)):
            for o in (-1, 1):
                facing(m, mt, (x + .2 * np.sign(a), y, 1.8 * k), (x + a * k, y + .4, 1.9 * k), (x + .2 * np.sign(a), y, 8.6 * k), (x + .2 * np.sign(a), y, 8.6 * k), (0, o, 0))
    for x, y in ((-22, -16), (24, -20), (4, -17)):
        m.blob('trim', (x, y, .25), (1.5, .4, .14), 8, 4)
        walker(m, x, y, .3, 'red')
    return m


def lumphini():
    """룸피니 공원 — 1925년 왕이 내놓은 땅에 만든 57 ha 공원. 배 타는 호수, 중국풍 시계탑, 달리기 길, 둘레의 고층 건물(https://en.wikipedia.org/wiki/Lumphini_Park).
    넓이를 크게 줄였고 크기는 어림."""
    m = Mesh()
    R = 66.0
    ground(m, 70, -8, 0, 'water', rim=R / 70)
    c = (2.0, -12.0)
    lake = lagoon(*c, lambda t: 19 + 13 * math.cos(t) ** 2 + 3.2 * math.sin(3 * t + .6) + 2 * math.sin(5 * t))
    f = lambda x, y: 1.2 + .8 * math.sin(x * .07) * math.cos(y * .08) * ease((math.hypot(x, y) - 30) / 12) * ease((60 - math.hypot(x, y)) / 8)
    terrain(m, R * .999, f, lambda x, y, z: 'stone' if math.hypot(x, y) > 55 and y > -8 else 'grass', lake, c, 12)
    P = np.vstack([np.array(lake), np.array(lake[:1])])
    ring = lambda k: [tuple(np.array(c) + (p - c) * k) for p in P]
    ribbon(m, 'rose', ring(1.20), 3.2, f, .2)   # 달리기 길
    ribbon(m, 'white', ring(1.20), .24, f, .25)
    for i, p in enumerate(ring(1.20)[:-1:7]):
        walker(m, *p, 1.4, ('sky', 'trim', 'red', 'mint')[i % 4])
    for i, p in enumerate(ring(1.09)[:-1:6]):
        palm(m, *p, 6 + i % 3, 1.2, 2.4, 6)
    for i, (x, y, a) in enumerate(((-14, -16, .4), (-6, -24, 2), (12, -20, 3.4), (18, -8, 5), (-16, -4, 1.2), (6, -2, .2))):
        swanboat(m, x, y, 0, ('rose', 'sky', 'mint', 'trim', 'red')[i % 5], a)
    m.lathe('white', [(1.4, 0), (1.0, .8), (.2, .9)], 12, at=(2, -12))   # 분수
    for i in range(9):
        t = 2 * math.pi * i / 9
        p = lambda r, z: (2 + r * math.cos(t), -12 + r * math.sin(t), z)
        for a, b in ((p(.2, .8), p(1.6, 6.4)), (p(1.6, 6.4), p(3.0, 6.2)), (p(3.0, 6.2), p(4.4, 0))):
            m.beam('white', a, b, .11)
    m.beam('white', (2, -12, .8), (2, -12, 8), .2)
    # 호수 다리와 물가 정자
    T = spot(-25, -13, math.pi / 2)
    for i, (x, y) in enumerate(((-22, 9), (30, 5))):
        T = spot(x, y)
        z = f(x, y)
        plinth(m, 'white', T, 7, 5, z - 1, z + .6)
        for u in (-3, 0, 3):
            for v in (-2, 2):
                m.beam('trim', T(u, v, z + .6), T(u, v, z + 3.6), .3)
        for w, d, zz, h in ((7, 5, z + 3.6, 1.6), (5, 3.4, z + 4.8, 3.0)):   # 겹친 타이 지붕
            giwa(m, T, w, d, zz, h, .8, .9, 0, 1, .7, .3, tile=('red', 'mint')[i], ridge='trim', edge='trim', gable='trim')
        for e in (-1, 1):
            m.beam('trim', T(e * 3.3, 0, z + 7.8), T(e * 3.9, 0, z + 9.2), .24, caps=True)
    # 중국풍 시계탑
    cx, cy = -38.0, -18.0
    z = f(cx, cy)
    m.box('stone', cx - 4, cx + 4, cy - 4, cy + 4, z - .6, z + .8)
    m.box('cream', cx - 2.6, cx + 2.6, cy - 2.6, cy + 2.6, z + .8, z + 12)
    for k in range(4):
        F = face(k, 2.6, 2.6, cx, cy)
        rounded(m, 'red', F, 0, z + .8, 2.6, 4.2, .1)
        rounded(m, 'deck', F, 0, z + .8, 2.0, 3.7, .16)
        dial(m, F, z + 9.6, 1.5)
        for u in (-2.4, 2.4):
            m.beam('red', F(u, z + .8, .1), F(u, z + 12, .1), .5)
        m.pane('glass', F, 0, z + 6.2, 1.6, 1.4, .1, 0)
    swept(m, 'patina', rect(cx - 2.6, cx + 2.6, cy - 2.6, cy + 2.6, 1.7), rect(cx - 2.6, cx + 2.6, cy - 2.6, cy + 2.6, -.4), z + 5.2, z + 6.4, 1.1, under='red', cut=4, steps=3)
    swept(m, 'patina', rect(cx - 2.6, cx + 2.6, cy - 2.6, cy + 2.6, 2.0), rect(cx - 2.6, cx + 2.6, cy - 2.6, cy + 2.6, -1.0), z + 12, z + 13.8, 1.4, under='red', cut=4, steps=4)
    m.box('red', cx - 1.7, cx + 1.7, cy - 1.7, cy + 1.7, z + 13.4, z + 15.4)
    swept(m, 'patina', rect(cx - 1.7, cx + 1.7, cy - 1.7, cy + 1.7, 1.4), rect(cx - .1, cx + .1, cy - .1, cy + .1), z + 15.4, z + 18.6, 1.1, under='red', cut=4)
    m.lathe('trim', [(.3, z + 18.4), (.5, z + 19), (0, z + 20.4)], 8, at=(cx, cy))
    # 입구 광장 — 땅을 내준 왕의 동상
    x, y = 6.0, -54.0
    m.lathe('cream', [(9, 1.2), (9, 1.4), (0, 1.45)], 28, at=(x, y))
    m.box('white', x - 2.4, x + 2.4, y - 2, y + 2, 1.4, 3)
    m.frustum('white', rect(x - 1.5, x + 1.5, y - 1.3, y + 1.3), rect(x - 1.2, x + 1.2, y - 1, y + 1), 3, 7)
    figure(m, 'patina', x, y, 7, 4.2)
    for i in range(10):
        t = 2 * math.pi * i / 10
        m.blob(('trim', 'rose')[i % 2], (x + 7.4 * math.cos(t), y + 7.4 * math.sin(t), 1.8), (1.1, 1.1, .6), 7, 4)
    # 물가의 왕도마뱀
    q = [(24, -31, 1.5), (25.6, -31.6, 1.7), (27.4, -31.4, 1.7), (29.4, -32.2, 1.5), (31.6, -31.6, 1.4)]
    m.tube('stone', q, [.2, .42, .5, .26, .06], 8)
    for a, b in ((25.6, -1), (25.6, 1), (27.6, -1), (27.6, 1)):
        m.beam('stone', (a, -31.5, 1.6), (a - .3, -31.5 + b, 1.25), .2)
    # 뒤쪽 고층 건물
    for i, h in enumerate((22, 34, 28, 46, 30, 40, 24, 36, 26, 31)):
        a = math.radians(4 + 172 * i / 9)
        T = spot(59 * math.cos(a), 59 * math.sin(a), a + math.pi / 2)
        tower(m, T, 9.4, 7.6, h, ('sky', 'steel', 'cream', 'mint')[i % 4], ('white', 'cream')[i % 2], 3.6, 1.2)
        if i % 4 == 3:
            m.lathe('trim', [(1, h + 3), (0, h + 12)], 8, at=T(0, 0)[:2])
    rng = np.random.default_rng(14)
    ok = lambda x, y: not inside(lake, c, x, y, 11) and math.hypot(x + 38, y + 18) > 8 and math.hypot(x - 6, y + 54) > 12 and math.hypot(x, y) < (52 if y > -8 else 63) and math.hypot(x + 22, y - 9) > 8 and math.hypot(x - 30, y - 5) > 8
    for i, (x, y) in enumerate(scatter(rng, 40, 63, ok, 6.6)):
        shade(m, x, y, 7 + 3 * rng.random(), 4.2, f(x, y))
    for i, (x, y) in enumerate(scatter(rng, 26, 63, ok, 7.4)):
        m.blob(('rose', 'trim', 'red')[i % 3], (x, y, f(x, y) + .4), (.9, .9, .6), 7, 4)
    return m


def chatuchak():
    """짜뚜짝 주말시장 — 27구역에 가게 1만 5천. 가운데 1987년 시계탑, 색색 지붕, 노점, 뒤로 고가 전철(https://en.wikipedia.org/wiki/Chatuchak_Weekend_Market).
    지붕 한 채를 한 구역으로 쳐 27채만 세웠고 크기는 어림."""
    m = Mesh()
    R = 60.0
    ground(m, 64, -6, 0, 'water', rim=R / 64)
    m.lathe('stone', [(R, 0), (R, 1), (R - .3, 1.2)], 72)
    m.lathe('cream', [(R - .3, 1.2), (0, 1.2)], 72)
    Z = 1.2
    cells = [(i, j) for i in range(-2, 3) for j in range(-3, 4) if not (i == 0 and abs(j) < 2) and not (abs(i) == 2 and abs(j) == 3) and (i, j) != (0, -3)]
    assert len(cells) == 27
    rng = np.random.default_rng(27)
    goods = ('red', 'trim', 'sky', 'mint', 'rose', 'white', 'leaf', 'deck')
    for n, (i, j) in enumerate(cells):
        x, y = 16.6 * i, 9.4 * j + 1
        w, d = 13.4, 5.8
        T = spot(x, y)
        mt = ('red', 'sky', 'patina', 'trim', 'rose', 'mint', 'wall')[(2 * i + 3 * j) % 7]
        plinth(m, 'stone', T, w, d, Z, Z + .25)
        for u in np.linspace(-w / 2 + .3, w / 2 - .3, 4):
            for s in (-1, 1):
                m.beam('white', T(u, s * (d / 2 - .2), Z), T(u, s * (d / 2 - .2), Z + 3.1), .2)
        m.box('cream', x - w / 2 + .3, x + w / 2 - .3, y - .12, y + .12, Z, Z + 3)
        for k in range(8):   # 가게 물건
            u = -w / 2 + 1 + (w - 2) * k / 7
            for s in (-1, 1):
                g = goods[(k * 3 + n + (s > 0)) % 8]
                h = .9 + .5 * rng.random()
                m.box(g, x + u - .65, x + u + .65, *sorted((y + s * .5, y + s * 2.0)), Z, Z + h)
                if k % 4 == n % 4:
                    m.blob(goods[(k + n) % 8], (x + u, y + s * 1.5, Z + h + .2), (.5, .4, .34), 6, 4)
                    m.beam(goods[(k + 2 * n) % 8], (x + u, y + s * 2.3, Z + 2.9), (x + u, y + s * 2.3, Z + 2.0), .7, .12, caps=True)
        o = .8
        for s in (-1, 1):   # 맞배 지붕 + 빛 드는 띠
            a, b = T(-w / 2 - o, s * (d / 2 + o), Z + 2.9), T(w / 2 + o, s * (d / 2 + o), Z + 2.9)
            c, e = T(w / 2 + o, 0, Z + 4.7), T(-w / 2 - o, 0, Z + 4.7)
            facing(m, mt, a, b, c, e, (0, s, 1))
            facing(m, 'deck', a, b, c, e, (0, -s, -1))
            for u in np.linspace(-w / 2 + .6, w / 2 - .6, 5):
                p = lambda u, t: T(u, s * (d / 2 + o) * (1 - t), Z + 2.96 + 1.8 * t)
                facing(m, 'white', p(u - .12, 0), p(u + .12, 0), p(u + .12, 1), p(u - .12, 1), (0, s, 1))
        for e in (-1, 1):
            facing(m, 'white', T(e * (w / 2 + .3), -d / 2, Z + 3), T(e * (w / 2 + .3), d / 2, Z + 3), T(e * (w / 2 + .3), 0, Z + 4.6), T(e * (w / 2 + .3), 0, Z + 4.6), (e, 0, 0))
    # 시계탑
    m.lathe('white', [(6.6, Z), (6.6, Z + .4), (5.6, Z + .4), (5.6, Z + .8), (0, Z + .8)], 32, at=(0, 1))
    z = Z + .8
    m.frustum('cream', rect(-2.6, 2.6, -1.6, 3.6), rect(-2.0, 2.0, -1.0, 3.0), z, z + 15)
    for k in range(4):
        F = face(k, 2.3, 2.3, 0, 1)
        rounded(m, 'deck', lambda u, v, d: F(u, v, d + .3), 0, z, 1.7, 3.6, .1)
        for v in (5.4, 7.6, 9.8):
            m.pane('glass', lambda u, v, d: F(u, v, d + .1), 0, z + v, 1.2, 1.4, .08, 0)
        for u in (-1, 1):
            m.beam('trim', F(u * 2.5, z, .25), F(u * 1.9, z + 15, -.35), .4)
    m.box('white', -2.9, 2.9, -1.9, 3.9, z + 15, z + 15.6)
    m.box('cream', -2.4, 2.4, -1.4, 3.4, z + 15.6, z + 20.2)
    for k in range(4):
        dial(m, face(k, 2.4, 2.4, 0, 1), z + 17.9, 1.9)
    swept(m, 'red', rect(-2.4, 2.4, -1.4, 3.4, 1.0), rect(-.9, .9, .1, 1.9), z + 20.2, z + 23.2, .8, under='trim', ridge='trim', cut=4)
    m.lathe('trim', [(.9, z + 22.8), (.5, z + 24.4), (.7, z + 24.8), (.25, z + 26), (0, z + 29.5)], 10, at=(0, 1))
    # 앞문
    for s in (-1, 1):
        m.box('red', *sorted((s * 5.4, s * 6.8)), -36.6, -35.4, Z, Z + 6.4)
        m.lathe('trim', [(.8, Z + 6.4), (0, Z + 8.6)], 4, at=(s * 6.1, -36), phase=math.pi / 4)
    m.box('trim', -7.4, 7.4, -36.5, -35.5, Z + 4.8, Z + 6.4)
    for i in range(9):
        m.box(('red', 'white')[i % 2], -5.4 + 1.2 * i, -4.5 + 1.2 * i, -36.65, -36.5, Z + 5.1, Z + 6.1)
    # 화분 골목 · 노점 파라솔 · 사람
    for i in range(30):
        a = math.radians(196 + 148 * i / 29)
        x, y = 46 * math.cos(a), 44 * math.sin(a)
        if abs(x) < 9:
            continue
        if i % 3 == 0:
            m.box('white', x - 1.1, x + 1.1, y - .7, y + .7, Z, Z + 1)
            m.beam('white', (x, y, Z), (x, y, Z + 3), .14)
            m.lathe(('red', 'trim', 'sky', 'mint')[i // 3 % 4], [(2.1, Z + 2.5), (1.1, Z + 3.2), (0, Z + 3.6)], 8, at=(x, y))
        else:
            for k in range(3):
                q = (x - 1.2 + 1.2 * k, y + .5 * (k % 2))
                m.lathe('wall', [(.3, Z), (.42, Z + .6)], 7, at=q)
                m.blob(('leaf', 'rose', 'leaf', 'mint')[(i + k) % 4], (*q, Z + 1.2), (.55, .55, .75), 7, 4)
    for x, y in scatter(rng, 62, 54, lambda x, y: y < 38 and all(abs(x - 16.6 * i) > 8 or abs(y - 9.4 * j - 1) > 4.3 for i, j in cells) and math.hypot(x, y - 1) > 7.5, 1.6):
        walker(m, x, y, Z, goods[int(abs(x * 7 + y)) % 6])
    for x, y, a, mt in ((14, -47, .3, 'sky'), (-13, -48, 2.9, 'red'), (24, -44, .5, 'trim')):   # 툭툭
        T = spot(x, y, a)
        plinth(m, mt, T, 3.6, 1.7, Z + .3, Z + 1.1, 0)
        plinth(m, mt, T, 3.2, 1.9, Z + 2.5, Z + 2.75, 0)
        for u, v in ((-1.4, -.8), (-1.4, .8), (1.2, -.7), (1.2, .7)):
            m.beam('steel', T(u, v, Z + 1), T(u, v, Z + 2.5), .14)
        plinth(m, 'glass', spot(*T(1.8, 0)[:2], a), .2, 1.3, Z + 1.1, Z + 1.7, 0)
        for u, v in ((-1.2, -.8), (-1.2, .8), (1.5, 0)):
            m.beam('deck', T(u, v - .15, Z + .4), T(u, v + .15, Z + .4), .8, caps=True)
    # 뒤쪽 고가 전철
    for x in range(-32, 33, 16):
        m.lathe('stone', [(1.0, Z), (1.0, Z + 7), (2.0, Z + 8.4)], 10, at=(x, 45))
    m.box('white', -38, 38, 42.4, 47.6, Z + 8.4, Z + 9.6)
    for y in (42.5, 47.5):
        m.beam('steel', (-38, y, Z + 10.2), (38, y, Z + 10.2), .2, .9)
    for i in range(4):
        x0 = -27 + 13.4 * i
        m.box('white', x0, x0 + 12.9, 43.6, 46.4, Z + 10, Z + 13)
        m.box('red', x0 - .02, x0 + 12.92, 43.55, 46.45, Z + 10.4, Z + 10.8)
        for k in range(5):
            for y in (43.55, 46.45):
                m.box('glass', x0 + .7 + 2.4 * k, x0 + 2.5 + 2.4 * k, y - .05, y + .05, Z + 11.2, Z + 12.4)
    for i in range(17):
        a = math.radians(24 + 132 * i / 16)
        if abs(math.sin(a) * 54 - 45) > 4.5:
            shade(m, 54 * math.cos(a), 54 * math.sin(a), 7.4, 3.6, Z)
    return m


def therocks():
    """더 록스 — 1788년 첫 정착지 곁 사암 동네. 물가 창고 줄, 사암 오두막 캐드먼스 코티지, 바위를 깎아 낸 길, 언덕 위 연립집(https://en.wikipedia.org/wiki/The_Rocks,_New_South_Wales).
    골목 자리와 크기는 어림."""
    m = Mesh()
    R = 64.0
    ground(m, 68, -7, 0, 'water', rim=R / 68)
    lo, hi = 1.8, 11.0
    cut = 21.0
    f = lambda x, y: lo + (hi - lo) * ease((y - 3 - 1.2 * math.sin(x * .7)) / 3.4) * (0 if abs(x - cut) < 3.55 and y < 25 else 1) + (0 if y < 30 else 1.4 * ease((y - 30) / 20))
    xs = np.array(sorted({*np.linspace(-R * .998, R * .998, 41), cut - 3.6, cut - 3.5, cut + 3.5, cut + 3.6}))
    mat = lambda x, y, z: 'rock' if 2 < y < 9 and lo + .4 < z < hi - .3 else ('steel' if y < 3 and y > -3 or abs(x - cut) < 3.5 and y < 23 else 'cream' if y < 0 else 'steel' if 26 < y < 31 else 'stone' if y < 26 else 'grass')
    coast(m, R * .999, xs, lambda x: -27.0, f, mat, M=44)
    for i in range(24):   # 바위 턱
        x = -58 + 5 * i
        if abs(x - cut) > 5 and abs(x + 11) > 5 and abs(x) < 60:
            m.blob('rock', (x, 3.2, lo + .3), (1.5 + .5 * (i % 3), 1.1, 1.0 + .4 * (i % 2)), 7, 4)
    # 깎은 길 위 무지개다리
    T = spot(cut, 15)
    span(m, 'stone', T, 9, 7, lambda u: hi + .5, lambda u: 5 + 3.4 * math.sqrt(max(0, 1 - (u / 3.4) ** 2)) if abs(u) < 3.4 else lo, 18)
    for s in (-1, 1):
        m.box('stone', cut - 4.6, cut + 4.6, 15 + s * 3.3 - .3, 15 + s * 3.3 + .3, hi + .5, hi + 1.6)
    m.box('stone', cut - 3.7, cut + 3.7, 22, 27, lo - .5, hi + .1)
    rounded(m, 'deck', lambda u, v, d: (cut + u, 22 - d, v), 0, lo, 5, 6.4, .1)
    # 바위 계단
    for i in range(18):
        m.box('white', -13.4, -8.6, 7.6 - .62 * (18 - i), 9.4, lo - .2 if i == 0 else lo + (hi - lo) * i / 18, lo + (hi - lo) * (i + 1) / 18)
    for x in (-13.6, -8.4):
        m.beam('stone', (x, -3.6, lo + 1), (x, 7.6, hi + 1), .4, .8, caps=True)
    # 물가 창고 — 뾰족지붕 열한 칸
    for i in range(11):
        x = -13 + 5.6 * i
        z = lo
        if x > 46:
            break
        T = spot(x, -13.5)
        plinth(m, 'wall', T, 5.6, 11, z, z + 7.4, 0)
        F = lambda u, v, d, x=x: (x + u, -19 - d, v)
        facing(m, 'wall', F(-2.8, z + 7.4, 0), F(2.8, z + 7.4, 0), F(0, z + 11, 0), F(0, z + 11, 0), (0, -1, 0))
        facing(m, 'wall', (x - 2.8, -8, z + 7.4), (x + 2.8, -8, z + 7.4), (x, -8, z + 11), (x, -8, z + 11), (0, 1, 0))
        for s in (-1, 1):
            facing(m, 'steel', (x + s * 2.8, -19.4, z + 7.4), (x + s * 2.8, -7.6, z + 7.4), (x, -7.6, z + 11.1), (x, -19.4, z + 11.1), (s, 0, 1))
            m.beam('white', F(s * 2.8, z + 7.5, .3), F(0, z + 11.2, .3), .4, .3)
        rounded(m, 'deck', F, 0, z, 2.4, 3.2, .1)
        for u in (-1.2, 1.2):
            rounded(m, 'glass', F, u, z + 4.6, 1.1, 2.0, .1)
        rounded(m, 'glass', F, 0, z + 7.8, 1.0, 1.5, .1)
        m.beam('deck', F(0, z + 10, .1), F(0, z + 10, 1.3), .24, caps=True)
        G = lambda u, v, d: F(u, v, d)
        facing(m, ('red', 'white')[i % 2], G(-2.6, z + 3.8, .1), G(2.6, z + 3.8, .1), G(2.6, z + 3.2, 2.6), G(-2.6, z + 3.2, 2.6), (0, -.2, 1))
        for u in (-1.4, 1.4):   # 물가 자리
            m.lathe('white', [(.7, z + .8), (0, z + .85)], 8, at=(x + u, -23.4))
            m.beam('steel', (x + u, -23.4, z), (x + u, -23.4, z + .8), .14)
        if i % 2:
            m.beam('white', (x, -23.4, z), (x, -23.4, z + 2.6), .12)
            m.lathe(('sky', 'cream')[i // 2 % 2], [(1.9, z + 2.3), (0, z + 3.3)], 8, at=(x, -23.4))
    # 캐드먼스 코티지
    T = spot(-33, -12)
    plinth(m, 'wall', T, 13, 7, lo, lo + 5.6, 0)
    F = lambda u, v, d: (-33 + u, -15.5 - d, v)
    for u in (-4.4, 0, 4.4):
        rounded(m, 'deck' if u == 0 else 'glass', F, u, lo if u == 0 else lo + 1.2, 1.6, 2.4 if u == 0 else 1.7, .1)
        m.pane('white', F, u, lo + 3.4, 1.4, 1.5, .1, 0)
        m.pane('glass', F, u, lo + 3.5, 1.1, 1.3, .16, 0)
    hipped(m, 'steel', -39.5, -26.5, -15.5, -8.5, lo + 5.6, 2.6, .5)
    for x in (-38, -28):
        m.box('stone', x - .6, x + .6, -12.6, -11.4, lo + 6, lo + 9.6)
        for u in (-.25, .25):
            m.lathe('wall', [(.2, lo + 9.6), (.16, lo + 10.5)], 6, at=(x + u, -12))
    # 언덕 위 연립집 — 무쇠 레이스 베란다
    def terrace(x0, y, n, cols, z):
        for i in range(n):
            x = x0 + 5.2 * i
            T = spot(x, y)
            plinth(m, cols[i % len(cols)], T, 5.2, 8, z - 1, z + 7.6, 0)
            F = lambda u, v, d, x=x: (x + u, y - 4 - d, v)
            m.pane('deck', F, -1.3, z, 1.2, 2.6, .1, 0)
            m.pane('glass', F, 1.1, z + .7, 1.5, 1.8, .1, 0)
            for u in (-1.2, 1.2):
                m.pane('glass', F, u, z + 4, 1.1, 2.2, .1, 0)
            m.plate('white', F, -2.6, 2.6, z + 3.3, z + 3.6, 0, 1.9)
            facing(m, ('red', 'patina', 'steel')[i % 3], F(-2.6, z + 6.9, 0), F(2.6, z + 6.9, 0), F(2.6, z + 6.2, 2.1), F(-2.6, z + 6.2, 2.1), (0, -.3, 1))
            for u in (-2.5, 2.5):
                m.beam('white', F(u, z - .4, 1.8), F(u, z + 6.3, 1.8), .16)
            parapet(m, 'white', F, -2.5, 2.5, z + 3.6, .9, .45, 1.8)
            for v in (3.0, 5.9):   # 레이스 띠
                for k in range(7):
                    u = -2.2 + .73 * k
                    facing(m, 'white', F(u - .36, z + v + .34, 1.8), F(u + .36, z + v + .34, 1.8), F(u, z + v - .2, 1.8), F(u, z + v - .2, 1.8), (0, -1, 0))
            m.plate('white', F, -2.6, 2.6, z + 7.6, z + 8.5, -.3, .15)
            m.box('red', x + 1.9, x + 2.7, y + 1, y + 2.6, z + 7, z + 10.6)
            facing(m, 'steel', (x - 2.6, y - 3.8, z + 7.8), (x + 2.6, y - 3.8, z + 7.8), (x + 2.6, y + 4, z + 6.8), (x - 2.6, y + 4, z + 6.8), (0, 0, 1))
    terrace(-44, 18, 6, ('cream', 'rose', 'white', 'mint', 'trim', 'sky'), hi)
    terrace(30, 18, 5, ('white', 'cream', 'mint', 'rose'), hi)
    terrace(-26, 38, 9, ('wall', 'cream', 'wall', 'white'), f(0, 38))
    # 모퉁이 술집 — 사암 3층
    T = spot(6, 18.6)
    plinth(m, 'wall', T, 13, 9.4, hi - 1, hi + 10.6, 0)
    for k, w, n in ((3, 6.5, 5), (0, 4.7, 3), (2, 4.7, 3), (1, 6.5, 5)):
        bays(m, face(k, 6.5, 4.7, 6, 18.6), w, hi, ((3.8, 'arch'), (3.3, 'sq'), (3.2, 'sq')), n, 'white', .2)
    hipped(m, 'patina', -.5, 12.5, 13.9, 23.3, hi + 10.8, 2.8, .6)
    m.beam('trim', (6, 13.2, hi + 4), (6, 12, hi + 4), .2, caps=True)
    m.box('red', 5.1, 6.9, 11.9, 12.1, hi + 2.7, hi + 4)
    # 배 · 부두 · 나무 · 사람
    for x in (-46, -34, -22):
        m.box('deck', x - 1.2, x + 1.2, -37, -27, .9, 1.3)
        for y in (-36.6, -32):
            for s in (-1, 1):
                m.lathe('deck', [(.25, 0), (.25, 2)], 6, at=(x + s * 1.2, y))
    for x, y, L, mt in ((-40, -34, 1, 'white'), (-28, -35, .9, 'sky')):
        hull = lambda g, z: [(x + a * g * L, y + b * g * L, z) for a, b in ((-1.3, -3.6), (0, -4.8), (1.3, -3.6), (1.4, 3), (-1.4, 3))]
        m.loft(mt, [hull(.75, 0), hull(1, 1.2)], (False, True))
        m.beam('deck', (x, y, 1), (x, y, 9 * L), .16)
        for o in (-1, 1):
            facing(m, 'white', (x, y + .3, 2), (x, y + 3.4, 2), (x, y + .3, 8.6 * L), (x, y + .3, 8.6 * L), (o, 0, 0))
    T = spot(14, -42, .12)   # 초록 · 크림 여객선
    for z0, z1, L, W, mt in ((0, 1.6, 25, 5.8, 'patina'), (1.6, 3.4, 22.4, 5.2, 'cream'), (3.4, 5.2, 20.6, 4.8, 'cream')):
        ring = lambda z, g=0: [T(u, v, z) for u, v in ((-L / 2 - g, 0), (-L * .4, -W / 2 - g), (L * .4, -W / 2 - g), (L / 2 + g, 0), (L * .4, W / 2 + g), (-L * .4, W / 2 + g))]
        m.loft(mt, [ring(z0), ring(z1)], (False, True))
        if z0:
            m.loft('glass', [ring(z0 + .8, .05), ring(z1 - .5, .05)], (False, False))
            m.loft('patina', [ring(z1, .3), ring(z1 + .2, .3)])
    for u in (-7, 7):
        plinth(m, 'white', spot(*T(u, 0)[:2], .12), 2.2, 2.2, 5.4, 7, 0)
        plinth(m, 'glass', spot(*T(u, 0)[:2], .12), 2.24, 2.24, 6, 6.6, 0)
    m.lathe('trim', [(.8, 5.2), (.7, 8.4)], 10, at=T(0, 0)[:2])
    for i in range(26):
        x = -56 + 4.5 * i
        if i % 2 and math.hypot(x, 1) < 60:
            lamp(m, x, -4.4, 3.8, lo)
        if math.hypot(x, 28) < 60 and i % 3 == 0 and abs(x - cut) > 5:
            tree(m, x, 29.8, 6, 2.2, f(x, 29.8))
    rng = np.random.default_rng(3)
    for x, y in scatter(rng, 26, 60, lambda x, y: y > 45, 5):
        shade(m, x, y, 7, 3.4, f(x, y))
    for x, y in scatter(rng, 40, 58, lambda x, y: -25 < y < -20 or -7 < y < 2 or (24 < y < 30 and abs(x - cut) > 5), 2):
        walker(m, x, y, f(x, y), ('red', 'sky', 'trim', 'mint', 'rose')[int(abs(x)) % 5])
    for i, x in enumerate((-48, -30, 4, 34)):
        car(m, spot(x, -.4 + (i % 2) * 1.6), lo, ('white', 'red', 'sky', 'trim')[i])
    return m


def botanicgarden():
    """시드니 왕립 식물원 — 1816년 문을 연 30 ha 항구 정원. 활처럼 휜 팜 코브 물가, 유리 온실 칼릭스, 연못과 꽃밭, 키 큰 침엽수(https://en.wikipedia.org/wiki/Royal_Botanic_Garden,_Sydney).
    넓이를 크게 줄였고 길과 온실 크기는 어림."""
    m = Mesh()
    R = 68.0
    ground(m, 72, -8, 0, 'water', rim=R / 72)
    shore = lambda x: -24 - 22 * ease((abs(x) - 20) / 30) + 3 * math.cos(x * .07)
    f = lambda x, y: 1.6 + 6.4 * ease((y + 6) / 50) + .6 * math.sin(x * .1) * math.sin(y * .11) * ease((y + 14) / 14)
    pond = lambda x, y: ((x + 24) / 12) ** 2 + ((y + 1) / 6.4) ** 2
    g = lambda x, y: f(x, y) if pond(x, y) > 1.7 else f(-24, -8) + .2
    coast(m, R * .999, np.linspace(-R * .998, R * .998, 61), shore, g, lambda x, y, z: 'grass', M=26)
    xs = np.linspace(-60, 60, 61)
    walk = [(x, max(shore(x) + 2.2, -math.sqrt(R * R - x * x) + 2)) for x in xs]
    ribbon(m, 'cream', walk, 3.2, g, .16)   # 물가 돌담길
    for a, b in zip(xs, xs[1:]):
        if a * a + shore(a) ** 2 < R * R and b * b + shore(b) ** 2 < R * R:
            m.beam('wall', (a, shore(a), 1.9), (b, shore(b), 1.9), .9, 1.0, caps=True)
    paths = [bend(p) for p in ([(-46, -20), (-38, 2), (-16, 14), (0, 16), (22, 12), (44, -8)], [(0, -18), (-3, -4), (0, 16), (2, 26)], [(-30, 48), (-20, 30), (-16, 14)], [(24, 46), (30, 28), (22, 12)])]
    for p in paths:
        ribbon(m, 'cream', p, 2.6, g, .2)
    # 연못
    P = [(-24 + 11.6 * math.cos(t), -1 + 6 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 37)[:-1]]
    z = f(-24, -8) + .3
    m.loft('water', [[(x, y, z - .4) for x, y in P], [(x, y, z + .12) for x, y in P]], (False, True))
    for x, y in P[::1]:
        m.blob('rock', (x, y, z + .15), (.9, .7, .45), 6, 4)
    rng = np.random.default_rng(16)
    for i, (a, b) in enumerate(scatter(rng, 22, 1, lambda x, y: math.hypot(x, y) < .8, .2)):
        lotus(m, -24 + 11.6 * a, -1 + 6 * b, z + .12, .95, i % 2 == 0)
    T = spot(-24, -1, math.pi / 2)
    span(m, 'red', T, 14, 1.8, lambda u: z + .5 + 1.9 * math.cos(u / 14 * math.pi), lambda u: z + .1 + 1.9 * math.cos(u / 14 * math.pi), 12)
    for s in (-1, 1):
        us = np.linspace(-7, 7, 9)
        for a, b in zip(us, us[1:]):
            h = lambda u: z + 1.5 + 1.9 * math.cos(u / 14 * math.pi)
            m.beam('red', T(a, s * .9, h(a)), T(b, s * .9, h(b)), .16)
            m.beam('red', T(a, s * .9, h(a) - 1), T(a, s * .9, h(a)), .14)
    # 칼릭스 — 둥근 뜰을 감싼 활꼴 유리 온실
    cx, cy = 3.0, 40.0
    z = f(cx, cy)
    m.lathe('stone', [(17.4, z - 2.4), (17.4, z + .5), (0, z + .52)], 48, at=(cx, cy))
    A = np.linspace(math.radians(-18), math.radians(198), 31)
    prof = ((16.4, .5), (16.4, 5.0), (15, 8.2), (12.2, 10.0), (9.6, 8.6), (9.0, .5))
    q = lambda t, r, h: (cx + r * math.cos(t), cy + r * math.sin(t), z + h)
    for i, (a, b) in enumerate(zip(A, A[1:])):
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            n = np.array([(h1 - h0), -(r1 - r0)])
            t = (a + b) / 2
            facing(m, 'sky', q(a, r0, h0), q(b, r0, h0), q(b, r1, h1), q(a, r1, h1), (n[0] * math.cos(t), n[0] * math.sin(t), n[1]))
        if i % 2 == 0:
            for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
                m.beam('white', q(a, r0, h0), q(a, r1, h1), .3)
        for r, h in prof[1:5]:
            m.beam('white', q(a, r, h), q(b, r, h), .22)
    for t, s in ((A[0], -1), (A[-1], 1)):
        o = (-math.sin(t) * s, math.cos(t) * s, 0)
        m.loft('sky', [[q(t, r, h) for r, h in (prof if s < 0 else prof[::-1])], [q(t + s * .003, r, h) for r, h in (prof if s < 0 else prof[::-1])]])
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            m.beam('white', q(t, r0, h0), q(t, r1, h1), .4)
    for r, mt in ((7.6, 'rose'), (5.8, 'leaf'), (4.2, 'trim')):   # 뜰 꽃 고리
        n = int(r * 3.4)
        for i in range(n):
            t = 2 * math.pi * i / n
            m.blob(mt, (cx + r * math.cos(t), cy + r * math.sin(t), z + .8), (.85, .85, .7), 6, 4)
    m.lathe('patina', [(1.4, z + .5), (.5, z + 1.8), (.4, z + 4), (1.8, z + 5.2), (0, z + 5.0)], 12, at=(cx, cy))
    # 꽃밭 — 부채꼴 띠
    for bx, by, r, cols in ((25, -4, 8.4, ('rose', 'trim', 'red', 'white')), (-2, 5, 0, ()), (-44, 22, 6.4, ('trim', 'red', 'rose')), (38, 20, 6, ('white', 'rose', 'sky'))):
        for k, mt in enumerate(cols):
            rr = r - 1.8 * k
            n = max(5, int(rr * 3.2))
            for i in range(n):
                t = 2 * math.pi * i / n
                x, y = bx + rr * math.cos(t), by + rr * .8 * math.sin(t)
                m.blob(mt, (x, y, g(x, y) + .5), (.95, .95, .65), 6, 4)
        if r:
            m.lathe('wall', [(.9, g(bx, by)), (.5, g(bx, by) + 1.4), (1.3, g(bx, by) + 1.8), (0, g(bx, by) + 1.7)], 10, at=(bx, by))
            palm(m, bx, by, 3.2, g(bx, by) + 1.5, 1.6, 7)
    # 온실 옆 기념 정자(둥근 기둥 여섯)
    x0, y0 = 41, -20
    z = g(x0, y0)
    m.box('cream', x0 - 2.6, x0 + 2.6, y0 - 2.6, y0 + 2.6, z - .6, z + 2.4)
    for i in range(6):
        t = math.pi * i / 3
        pillar(m, 'white', x0 + 1.7 * math.cos(t), y0 + 1.7 * math.sin(t), z + 2.4, z + 6.8, .28)
    m.lathe('cream', [(1.4, z + 2.4), (1.4, z + 6.8)], 16, at=(x0, y0))
    m.lathe('white', [(2.1, z + 6.8), (2.3, z + 7.6), (1.8, z + 7.8), (.5, z + 9), (.4, z + 10), (.9, z + 10.4), (0, z + 10.8)], 18, at=(x0, y0))
    # 바위를 깎아 만든 의자
    x0, y0 = 50, -38
    z = g(x0, y0)
    m.blob('rock', (x0, y0 + 1.4, z + .8), (4.4, 2.2, 2.4), 9, 6)
    m.box('wall', x0 - 2.4, x0 + 2.4, y0 - 1.6, y0 + .4, z - .4, z + 1.0)
    walker(m, x0 - .8, y0 - .8, z + .8, 'red')
    # 나무 — 물가 야자, 키 큰 침엽수, 넓은 무화과
    near = lambda x, y, d: min(np.min(np.linalg.norm(np.array(p) - (x, y), axis=1)) for p in paths) < d
    free = lambda x, y: y > shore(x) + 5.5 and not near(x, y, 3.4) and pond(x, y) > 2.3 and math.hypot(x - cx, y - cy) > 20.5 and math.hypot(x - 25, y + 4) > 11 and math.hypot(x + 44, y - 22) > 9 and math.hypot(x - 38, y - 20) > 9 and math.hypot(x - 41, y + 20) > 5 and math.hypot(x - 50, y + 38) > 7
    big = scatter(rng, 26, R - 4, free, 8.6)
    for i, (x, y) in enumerate(big):
        if i % 3 == 0:   # 노퍽 소나무 — 층층이
            z = g(x, y)
            m.lathe('deck', [(.5, z - .2), (.12, z + 15)], 7, at=(x, y))
            for k in range(6):
                r = 3.0 - .42 * k
                m.lathe('patina' if k % 2 else 'leaf', [(0, z + 2.4 + 2.1 * k), (r, z + 2.3 + 2.1 * k), (r * .3, z + 3.6 + 2.1 * k), (0, z + 4.4 + 2.1 * k)], 9, at=(x, y))
        else:
            shade(m, x, y, 8 + i % 3, 4.6, g(x, y))
    for x, y in scatter(rng, 34, R - 4, lambda x, y: free(x, y) and all(math.hypot(x - a, y - b) > 5 for a, b in big), 4.4):
        palm(m, x, y, 6 + 3 * rng.random(), g(x, y), 2.5, 6)
    for p in walk[4:-4:4]:
        lamp(m, p[0], p[1] + 2, 3.6, g(*p))
    for i, (x, y) in enumerate([q for p in paths for q in p[1::3]] + walk[3:-3:6]):
        walker(m, x + .5, y + .4, g(x, y) + .1, ('red', 'sky', 'trim', 'rose', 'mint')[i % 5])
    for x, y in ((-8, -12), (-10.4, -10), (-6, -9.6), (10, -10), (12, -12)):   # 흰 앵무
        z = g(x, y)
        m.blob('white', (x, y, z + .6), (.5, .34, .5), 7, 4)
        m.beam('trim', (x + .3, y, z + 1.0), (x + .1, y, z + 1.6), .16)
    for x, y, k in ((-14, -44, 1), (12, -50, 1.1), (-34, -56, .8)):   # 돛단배
        hull = lambda s, zz: [(x + a * s * k, y + b * s * k, zz) for a, b in ((-3.4, -1), (2.4, -1.1), (4.2, 0), (2.4, 1.1), (-3.4, 1))]
        m.loft('white', [hull(.8, -.1), hull(1, k)], (False, True))
        m.beam('deck', (x, y, 1), (x, y, 9 * k), .16)
        for o in (-1, 1):
            facing(m, 'white', (x + .2, y, 1.8), (x + 3.2 * k, y + .3, 1.9), (x + .2, y, 8.6 * k), (x + .2, y, 8.6 * k), (0, o, 0))
            facing(m, 'red', (x - .2, y, 1.8), (x - 2.8 * k, y + .3, 1.9), (x - .2, y, 7.8 * k), (x - .2, y, 7.8 * k), (0, o, 0))
    return m


def yuseongspa():
    """유성온천 — 2007년 문을 연 야외 족욕장. 자갈 깔린 얕은 탕과 한쪽 끝 정자, 흰 이팝나무 거리, 상처를 고쳤다는 학 이야기(https://en.wikipedia.org/wiki/Yuseong_Hot_Spring).
    탕과 건물 크기는 어림."""
    m = Mesh()
    R = 34.0
    ground(m, 36.4, -4, 0, 'water', rim=R / 36.4)
    m.lathe('stone', [(R, 0), (R, .7), (R - .3, .8)], 64)
    m.lathe('grass', [(R - .3, .8), (0, .8)], 64)
    Z = .8
    # 굽이진 탕 — 가운데 줄 따라
    line = bend([(-20, -7), (-13, -9.6), (-5, -7), (3, -3.4), (11, -5.6), (19, -4)], 8)
    flat = lambda x, y: Z
    ribbon(m, 'cream', line, 13.6, flat, .06)
    ribbon(m, 'white', line, 6.4, flat, .55)
    P = np.array(line)
    d = np.gradient(P, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
    E = lambda i, k: tuple(P[i] + n[i] * k)
    for i in range(len(P) - 1):
        for s in (-1, 1):   # 걸터앉는 턱
            for k0, k1, z0, z1, mt in ((3.2, 3.2, Z, Z + .56, 'wall'), (2.2, 2.2, Z + .3, Z + .56, 'stone')):
                facing(m, mt, (*E(i, s * k0), z0), (*E(i + 1, s * k0), z0), (*E(i + 1, s * k1), z1), (*E(i, s * k1), z1), (*(n[i] * s * (1 if k0 > 3 else -1)), 0))
    for i in (0, len(P) - 1):
        a, b = E(i, -3.2), E(i, 3.2)
        facing(m, 'wall', (*a, Z), (*b, Z), (*b, Z + .56), (*a, Z + .56), (-1 if i == 0 else 1, 0, 0))
    ribbon(m, 'sky', line[1:-1], 4.4, flat, .6)
    for i in range(6, len(P) - 4, 8):   # 탕을 나누는 돌다리
        a, b = E(i, -3.2), E(i, 3.2)
        m.beam('cream', (*a, Z + .72), (*b, Z + .72), 1.0, .24, caps=True)
    rng = np.random.default_rng(7)
    for i in range(1, len(P) - 2):
        for k in (-1.5, 0, 1.3):
            x, y = E(i, k + .5 * rng.random())
            m.blob(('stone', 'white', 'rock')[int(3 * rng.random())], (x, y, Z + .58), (.24, .2, .12), 6, 3)
    for i in range(2, len(P) - 2, 2):   # 발 담근 사람들
        for s in (-1, 1):
            if (i // 2 + (s > 0)) % 3 == 0:
                continue
            x, y = E(i, s * 2.7)
            v = -n[i] * s
            mt = ('red', 'trim', 'mint', 'rose', 'sky', 'white')[(i + (s > 0)) % 6]
            m.lathe(mt, [(.34, Z + .56), (.4, Z + 1.0), (.16, Z + 1.7)], 8, at=(x, y))
            m.blob('cream', (x, y, Z + 1.96), (.24, .24, .28), 7, 5)
            m.blob('deck', (x - v[0] * .06, y - v[1] * .06, Z + 2.06), (.26, .26, .25), 7, 5)
            for u in (-.16, .16):
                w = np.array([-v[1], v[0]]) * u
                p0, p1 = np.array((x, y)) + w, np.array((x, y)) + v * .75 + w
                m.beam('steel', (*p0, Z + .72), (*p1, Z + .76), .2)
                m.beam('cream', (*p1, Z + .8), (*(p1 + v * .1), Z + .5), .16)
    for x, y, h in ((-23.4, -6.4, 2.9), (-22.6, -5.2, 2.2)):   # 샘에서 오르는 김
        m.tube('white', [(x + .34 * math.sin(k * 1.5), y, Z + h + .45 * k) for k in range(6)], [.12, .3, .36, .3, .2, .04], 7)
    # 정자 — 탕 한쪽 끝
    T = spot(19.6, -4, .1)
    plinth(m, 'stone', T, 9, 8, Z, Z + .5, .3)
    timber(m, T, 7.4, 6.4, Z + .5, 3.6, 2, 2, lambda k, i: 'open', post='red', head='patina', r=.22)
    giwa(m, T, 7.4, 6.4, Z + 4.3, 2.6, 1.3, 1.3, 2.4, .55, .6, .6, seg=5)
    T0 = spot(-22.6, -6.4)
    # 온천물 솟는 돌 · 물길
    for x, y, r, h in ((-23, -6.6, 1.7, 2.2), (-24.4, -5, 1.3, 1.5), (-22.4, -4.8, 1.1, 1.2)):
        m.blob('rock', (x, y, Z + h * .4), (r, r * .9, h), 9, 6)
    m.box('sky', -22, -19.6, -7.4, -6.2, Z + .5, Z + 1.1)
    m.tube('sky', [(-22.4, -6.8, Z + 2.6), (-21.5, -6.8, Z + 2.3), (-21.1, -6.8, Z + .9)], [.4, .4, .5], 7)
    # 학 두 마리
    for x, y, a, k in ((-9, 3.6, -.5, 1.3), (-4.6, 4.4, 3.5, 1.1)):
        T = spot(x, y, a)
        m.lathe('stone', [(1.5, Z), (1.3, Z + .7), (0, Z + .8)], 9, at=(x, y))
        z = Z + .8
        for u in (-.14, .24):
            m.beam('deck', T(u, .1, z), T(u * .5, .1, z + 2.0 * k), .13)
        ring = lambda u, r, h: [T(u * k, r * k * math.cos(t), z + (2.4 + h) * k + 1.05 * r * k * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)[:-1]]
        m.loft('white', [ring(*q) for q in ((-1.25, .1, -.25), (-.8, .4, -.08), (-.1, .56, 0), (.5, .44, .16), (.85, .2, .45))])
        m.loft('deck', [ring(*q) for q in ((-1.75, .06, -.75), (-1.3, .3, -.4), (-.95, .34, -.12))])   # 검은 꽁지
        m.tube('white', [T(.75 * k, 0, z + 2.8 * k), T(1.12 * k, 0, z + 3.4 * k), T(1.0 * k, 0, z + 4.1 * k), T(1.15 * k, 0, z + 4.6 * k)], [.24 * k, .17 * k, .14 * k, .14 * k], 8)
        m.blob('white', T(1.25 * k, 0, z + 4.7 * k), (.24 * k, .2 * k, .2 * k), 8, 5)
        m.blob('red', T(1.22 * k, 0, z + 4.88 * k), (.17 * k, .15 * k, .1 * k), 7, 4)
        m.beam('trim', T(1.42 * k, 0, z + 4.7 * k), T(2.05 * k, 0, z + 4.58 * k), .1, caps=True)
    # 뒤쪽 거리 · 호텔 · 이팝나무
    ribbon(m, 'steel', [(x, 13.4 + .006 * x * x) for x in np.linspace(-28, 28, 21)], 5.4, flat, .06)
    for i in range(9):
        x = -24 + 6 * i
        m.beam('white', (x - 1.1, 13.4 + .006 * x * x, Z + .1), (x + 1.1, 13.4 + .006 * x * x, Z + .1), .2, .04)
    for i, x in enumerate((-18, -3, 13)):
        car(m, spot(x, 12.2 + 2.6 * (i % 2)), Z, ('white', 'red', 'sky')[i], 3.6)
    for x, y, w, dd, h, mt in ((-15.5, 22.4, 10, 7, 13, 'cream'), (0, 25.6, 14, 8, 19, 'white'), (15.5, 22.4, 10, 7, 11, 'wall')):
        T = spot(x, y)
        plinth(m, mt, T, w, dd, Z, Z + h, 0)
        for k, hw, c in ((3, w / 2, 5), (0, dd / 2, 3), (2, dd / 2, 3), (1, w / 2, 5)):
            bays(m, face(k, w / 2, dd / 2, x, y), hw, Z, ((3.4, 'arch'),) + ((2.9, 'sq'),) * int((h - 3.4) / 2.9), c, 'white' if mt != 'white' else 'cream', 0)
        plinth(m, 'red' if x else 'patina', T, w, dd, Z + h, Z + h + .5, .4)
        plinth(m, 'steel', T, w * .4, dd * .5, Z + h + .5, Z + h + 2, 0)
    # 온천 표시 — 둥근 탕에 김 세 줄
    F = lambda u, v, d: (u, 21.5 - d, v)
    c = Z + 16.2
    m.box('red', -2.6, 2.6, 21.1, 21.5, c - 2.4, c + 2.5)
    for i in range(14):
        a, b = math.pi * (.95 + 1.1 * i / 14), math.pi * (.95 + 1.1 * (i + 1) / 14)
        m.beam('white', F(1.7 * math.cos(a), c - .3 + 1.3 * math.sin(a), .46), F(1.7 * math.cos(b), c - .3 + 1.3 * math.sin(b), .46), .36, .12)
    for u in (-.8, 0, .8):
        for i in range(6):
            w = lambda i: F(u + .16 * math.sin(i * 1.3), c - .6 + .42 * i, .46)
            m.beam('white', w(i), w(i + 1), .26, .12)
    for s in (-1, 1):
        for i in range(7):
            x = s * (3 + 4.1 * i)
            y = 9.0 + .006 * x * x if i % 2 else 17.6 + .003 * x * x
            if math.hypot(x, y) < R - 2 and not (i % 2 == 0 and y < 19 and False):
                m.lathe('deck', [(.24, Z), (.14, Z + 2.6)], 7, at=(x, y))
                for a, b, h, r in ((0, 0, 3.9, 1.5), (.9, .2, 3.4, 1.0), (-.8, -.3, 3.5, 1.05)):
                    m.blob('white', (x + a, y + b, Z + h), (r, r, r * .72), 9, 5)
                m.blob('leaf', (x, y, Z + 2.9), (1.4, 1.4, .5), 9, 4)
    for x, y in ((-28, -12), (-22, -20), (-12, -23), (-2, -20), (8, -18.6), (18, -18), (27, -13), (-14, -27), (0, -27), (13, -25), (29, 3), (-29, 2), (-20, 3)):
        m.lathe('deck', [(.24, Z), (.14, Z + 2.6)], 7, at=(x, y))
        mt = 'white' if (int(x) % 3) else 'leaf'
        for a, b, h, r in ((0, 0, 3.8, 1.5), (.9, .3, 3.3, 1.05), (-.8, -.3, 3.4, 1.05)):
            m.blob(mt, (x + a, y + b, Z + h), (r, r, r * .72), 9, 5)
        m.blob('leaf', (x, y, Z + 2.8), (1.4, 1.4, .5), 9, 4)
    ribbon(m, 'cream', bend([(-31, -11), (-22, -16.6), (-10, -19.4), (4, -14.6), (16, -14.6), (31, -11)]), 2.2, flat, .07)
    for x, y in ((-17, -15.6), (-3, -14.4), (11, -12.7), (24, -10.6)):   # 긴 의자
        m.box('deck', x - 1.2, x + 1.2, y - .3, y + .3, Z + .5, Z + .66)
        for u in (-1, 1):
            m.box('steel', x + u - .1, x + u + .1, y - .25, y + .25, Z, Z + .5)
    for i, (x, y) in enumerate(((-10, -19), (5, -14.4), (17, -14.4), (-25, -15), (9, 8.6), (-14, 9.4), (23, 9), (2, 9.6))):
        walker(m, x, y, Z, ('red', 'sky', 'trim', 'mint')[i % 4])
    for x, y in ((-16, 1), (2, 6), (12, 2.6), (24, -20), (-25, 7)):
        lamp(m, x, y, 3.4, Z)
        for k in range(5):
            m.blob(('rose', 'trim', 'red')[k % 3], (x + 1.1 * math.cos(k * 1.26), y + 1.1 * math.sin(k * 1.26), Z + .3), (.5, .5, .4), 6, 4)
    return m


def daecheonglake():
    """대청호 — 금강을 막은 댐(높이 72 m · 길이 495 m)이 만든 호수. 산 사이 굽은 물, 섬, 벚꽃길, 물가 정자(https://ko.wikipedia.org/wiki/대청호, https://en.wikipedia.org/wiki/Daecheong_Dam).
    1칸을 7 m 로 보고 댐 크기를 맞췄고, 호수는 아주 짧게 줄였다. 나무 · 집은 크게, 산 모양은 어림."""
    m = Mesh()
    R = 74.0
    ground(m, 78, -8, 0, 'water', rim=R / 78)
    H, W = 10.3, 8.9   # 댐 72 m · 물 높이
    mid = lambda y: 9 * math.sin((y + 24) * .045)
    def f(x, y):
        up = ease((y + 34) / 8)
        d = x - mid(y) if y > -24 else x
        w = 7 + up * (15 + 6 * math.sin(y * .16 + 1.2) + (5 if d > 0 else 0) * math.sin(y * .21))
        e = abs(d) - w
        bed = -1.5 + up * 5
        hill = 21 * ease(e / 30) + 3.4 * math.sin(x * .17 + .6) * math.sin(y * .15) * ease(e / 16) + 2.6 * math.sin(x * .33 + y * .21) * ease((e - 6) / 18)
        bank = 2.8 * (1 - up) * ease(e / 4) + 6.6 * up * ease(e / 9)
        back = 15 * ease((y - 48) / 16)
        isle = sum(h * math.exp(-((x - a) / r) ** 2 - ((y - b) / (r * .8)) ** 2) for a, b, r, h in ((2, 8, 6.5, 10.5), (16, 24, 5.5, 9.5)))
        far = ease((R - math.hypot(x, y)) / 10)
        return max(bed + bank + hill * (.62 + .38 * far) * (.45 + .55 * up) + back + isle, -1.5)
    terrain(m, R * .999, f, lambda x, y, z: 'rock' if z > 27 or z < W - .4 and y > -26 else 'leaf' if z > 13 else 'grass', None, (0, 0), 36, 96)
    for a in np.linspace(-60, 60, 25)[:-1]:   # 호수 면
        for b in np.linspace(-27, 66, 20)[:-1]:
            q = [(x, y, W) for x, y in ((a, b), (a + 5, b), (a + 5, b + 4.9), (a, b + 4.9))]
            if max(math.hypot(x, y) for x, y, _ in q) < R - 2 and min(f(x, y) for x, y, _ in q) < W + 1:
                facing(m, 'water', *q, (0, 0, 1))
    # 댐 — 오른쪽 콘크리트와 수문, 왼쪽 돌 채운 둑
    L = 495 / 7 / 2
    y0 = -29.0
    for x0, x1, mt in ((-L, -7, 'stone'), (-7, L, 'white')):
        prof = ((y0 - 8.6 if mt == 'white' else y0 - 17, -2), (y0 - 1.6, H - 1.2), (y0 - 1.6, H), (y0 + 1.6, H), (y0 + (2.4 if mt == 'white' else 12), -2))
        m.loft(mt, [[(x, y, z) for y, z in (prof[::-1])] for x in (x0, x1)])
    m.box('steel', -L, L, y0 - 1.3, y0 + 1.3, H, H + .14)
    for y in (y0 - 1.5, y0 + 1.5):
        m.beam('white', (-L, y, H + .6), (L, y, H + .6), .16, .2)
        for i in range(37):
            m.beam('white', (-L + 2 * L * i / 36, y, H), (-L + 2 * L * i / 36, y, H + .6), .14)
    for i in range(9):   # 돌 채운 비탈 줄
        t = i / 9
        m.beam('rock', (-L, y0 - 17 + 15.4 * t, -2 + 11.1 * t + .1), (-7, y0 - 17 + 15.4 * t, -2 + 11.1 * t + .1), .35, .3)
    G = lambda t: (y0 - 8.6 + 7 * t, -2 + (H + .8) * t)   # 콘크리트 앞면
    for i in range(7):   # 수문 여섯 칸
        x = 0 + 3.4 * i
        m.loft('cream', [[(x + s * .45, y, z) for y, z in ((y0 + 2, H - 4), (y0 + 2, H + 2.6), (y0 - 2.6, H + 2.6), (G(.62)[0] - 1.6, G(.62)[1]))] for s in (-1, 1)])
        if i < 6:
            m.box('sky', x + .45, x + 2.95, y0 - 2.4, y0 - 1.9, H - 3.4, H - .3)
            (a, za), (b, zb) = G(.68), G(.05)
            o = .35
            facing(m, 'white' if i % 2 else 'sky', (x + .5, a - o, za + o), (x + 2.9, a - o, za + o), (x + 2.9, b - o, zb + o), (x + .5, b - o, zb + o), (0, -1, .5))
            m.blob('white', (x + 1.7, y0 - 9.4, .1), (1.7, 1.6, .7), 8, 4)
    m.box('cream', -.7, 21.1, y0 - 2, y0 + 1.6, H + 2.6, H + 3.4)
    m.box('red', 9, 11.4, y0 - 1.8, y0 + 1.4, H + 3.4, H + 5)
    m.box('cream', 25, 33, -44, -39, 0, 5.2)   # 발전소
    for i in range(4):
        m.box('glass', 25.8 + 1.9 * i, 27 + 1.9 * i, -44.1, -43.9, 1.8, 4)
    # 호숫가 벚꽃길 — 높이 11 을 따라
    for s in (-1, 1):
        pts = []
        for y in np.linspace(-23, 42, 28):
            x = mid(y) + s * 8
            while f(x, y) < W + 1.0 and math.hypot(x, y) < R - 6:
                x += s * .4
            while f(x + s * 1.2, y) < W + 1.0 and math.hypot(x, y) < R - 6:
                x += s * .4
            pts.append((x, y))
        pts = [tuple(np.mean(pts[max(0, i - 3):i + 4], axis=0)) for i in range(len(pts))]
        for i, (x, y) in enumerate(pts):   # 다듬다 물에 빠진 자리는 다시 땅 쪽으로
            while f(x, y) < W + .8 and math.hypot(x, y) < R - 6:
                x += s * .2
            pts[i] = (x, y)
        pts = bend(pts, 3)
        for q0, q1 in zip(pts, pts[1:]):
            m.beam('cream', (*q0, max(f(*q0), W) - .5), (*q1, max(f(*q1), W) - .5), 2.0, 1.9, caps=True)
        for i, (x, y) in enumerate(pts):
            for k in (-1, 1) if i % 6 == 0 else (1,) if i % 3 == 0 else ():
                a, b = x + s * k * 2.0, y + .5 * k
                z = max(f(a, b), W + .6)
                if W - 1.6 < f(a, b) < W + 8:
                    m.lathe('deck', [(.2, z - .3), (.14, z + 1.4)], 6, at=(a, b))
                    m.blob(('rose', 'white', 'rose')[(i // 3 + k) % 3], (a, b, z + 2.4), (1.5, 1.5, 1.15), 8, 5)
    # 정자 · 전망 집
    def top(x, y):
        m.lathe('rock', [(6.4, f(x, y) - 5), (4.6, f(x, y) + .6), (0, f(x, y) + .62)], 24, at=(x, y))
        return f(x, y) + .6
    x, y = -37, -20
    z = top(x, y)
    T = spot(x, y, -.7)
    timber(m, T, 4.6, 4, z, 2.8, 2, 2, lambda k, i: 'open', post='red', head='patina', r=.18)
    giwa(m, T, 4.6, 4, z + 3, 2.0, 1, 1, 1.6, .5, .5, .5, seg=5)
    x, y = 41, -14
    z = top(x, y)
    m.lathe('white', [(3.6, z), (3.6, z + 2.2)], 20, at=(x, y))
    m.lathe('glass', [(3.65, z + .6), (3.65, z + 1.8)], 20, at=(x, y))
    m.lathe('red', [(4.3, z + 2.2), (4.3, z + 2.5), (0, z + 4.2)], 20, at=(x, y))
    # 나무 숲 — 산비탈
    rng = np.random.default_rng(72)
    ok = lambda x, y: f(x, y) > W + 3.4 and (y > -25 or abs(x) > L + 2) and math.hypot(x + 37, y + 20) > 7 and math.hypot(x - 41, y + 14) > 7
    for i, (x, y) in enumerate(scatter(rng, 210, R - 3, ok, 3.6)):
        z = f(x, y)
        k = .8 + .5 * rng.random()
        if i % 3:
            m.lathe(('patina', 'leaf')[i % 2], [(1.5 * k, z + .3), (.9 * k, z + 2 * k), (1.0 * k, z + 2 * k), (0, z + 4.4 * k)], 7, at=(x, y))
        else:
            m.blob(('leaf', 'leaf', 'trim')[i // 3 % 3], (x, y, z + 1.6), (1.7 * k, 1.7 * k, 1.5 * k), 8, 5)
    for x, y in ((2, 8), (4, 10), (0, 7), (16, 24), (14.4, 23)):
        z = f(x, y)
        m.lathe('patina', [(1.2, z), (.7, z + 1.6), (.8, z + 1.6), (0, z + 3.6)], 7, at=(x, y))
    for x, y in scatter(rng, 26, R - 4, lambda x, y: y < -44 and 1.3 < f(x, y) < 9 and abs(x) > 9 and not (22 < x < 36 and y > -47), 4):
        tree(m, x, y, 3.6, 1.4, f(x, y), 'leaf')
    for x, y, mt in ((-20, -50, 'red'), (-25, -52, 'sky'), (-21, -55, 'red'), (18, -56, 'sky'), (22, -53, 'red')):   # 아랫마을
        z = f(x, y)
        m.box('cream', x - 1.5, x + 1.5, y - 1.2, y + 1.2, z - 1, z + 1.6)
        hipped(m, mt, x - 1.5, x + 1.5, y - 1.2, y + 1.2, z + 1.6, 1.2, .3)
    for x, y in ((-6, -8), (6, -14), (-2, 24)):   # 배
        hull = lambda s, zz: [(x + a * s, y + b * s, zz) for a, b in ((-1.7, -.5), (1, -.55), (1.9, 0), (1, .55), (-1.7, .5))]
        m.loft('white', [hull(.8, W - .1), hull(1, W + .5)], (False, True))
        m.box('red', x - .9, x + .3, y - .35, y + .35, W + .5, W + 1.2)
    return m


MODELS = {'paris-eiffeltower': eiffeltower, 'seoul-namsantower': namsantower, 'london-bigben': bigben, 'london-towerbridge': towerbridge,
          'rome-colosseum': colosseum, 'cairo-pyramids': pyramids, 'cairo-cairotower': cairotower,
          'newyork-liberty': liberty, 'seoul-gyeongbokgung': gyeongbokgung, 'daejeon-hanbittower': hanbittower, 'beijing-greatwall': greatwall,
          'barcelona-arctriomf': arctriomf, 'rio-sugarloaf': sugarloaf,
          'tokyo-tokyostation': tokyostation, 'istanbul-cistern': cistern, 'busan-gamcheon': gamcheon, 'bangkok-democracymonument': democracymonument,
          'sydney-fortdenison': fortdenison, 'mexicocity-chapultepec': chapultepec,
          'paris-louvre': louvre, 'cairo-sphinx': sphinx, 'rio-lapaarches': lapaarches, 'beijing-forbiddencity': forbiddencity,
          'rome-spanishsteps': spanishsteps, 'tokyo-rainbowbridge': rainbowbridge,
          'busan-gwanganbridge': gwanganbridge, 'paris-opera': opera, 'london-buckingham': buckingham, 'istanbul-dolmabahce': dolmabahce,
          'newyork-grandcentral': grandcentral, 'mexicocity-postalpalace': postalpalace,
          'barcelona-palaumusica': palaumusica, 'beijing-summerpalace': summerpalace, 'rome-navona': navona, 'mexicocity-zocalo': zocalo,
          'seoul-hangangbridge': hangangbridge, 'seoul-haechi': haechi,
          'seoul-citywall': citywall, 'seoul-changdeokgung': huwon, 'seoul-bukchon': bukchon, 'istanbul-grandbazaar': grandbazaar,
          'barcelona-boqueria': boqueria, 'busan-taejongdae': taejongdae,
          'seoul-cheonggyecheon': cheonggyecheon, 'tokyo-uenopark': uenopark, 'newyork-centralpark': centralpark, 'rio-copacabana': copacabana, 'bangkok-lumphini': lumphini,
          'bangkok-chatuchak': chatuchak, 'sydney-therocks': therocks, 'sydney-botanicgarden': botanicgarden, 'daejeon-yuseongspa': yuseongspa, 'daejeon-daecheonglake': daecheonglake}
