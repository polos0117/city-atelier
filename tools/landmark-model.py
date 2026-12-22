#!/usr/bin/env python3
"""랜드마크 모형 짓기 — 도시 무대의 돌려 보는 모형(lib/landmark-model.js)이 읽는 glb 를 코드로 짓는다. 그림 API 를 안 쓴다.

    python3 tools/landmark-model.py paris-eiffeltower --out ../city-atelier-img/models/landmark

- 단위는 미터, 위가 +Y, 땅이 y = 0, 한가운데가 원점(여기 안에서는 z 를 위로 짓고 쓸 때 돌린다).
- 재질 이름은 약속이다: frame(뼈대) · trim(아치 · 띠 · 층 테) · glass(방) · stone(받침돌) · deck(바닥판) · base(회전 무대). 색은 화면이 세계마다 칠한다.
- 무게를 줄이려 자리는 16비트, 방향은 8비트(KHR_mesh_quantization — three.js GLTFLoader 가 그대로 읽는다).
새 랜드마크는 짓는 함수를 하나 더하고 MODELS 에 적은 뒤 data/landmark-models.json 에 줄을 더한다."""
import argparse, json, math, struct
from pathlib import Path
import numpy as np


class Mesh:
    def __init__(self):
        self.parts = {}

    def quad(self, mat, a, b, c, d):
        """바깥에서 볼 때 반시계 방향으로 네 점"""
        a, b, c, d = (np.asarray(p, float) for p in (a, b, c, d))
        n = np.cross(c - a, d - b)
        size = np.linalg.norm(n)
        if size < 1e-9:
            return
        self.parts.setdefault(mat, []).append((np.array([a, b, c, d]), n / size))

    def beam(self, mat, p, q, w, h=None, caps=False, side=None):
        """p 에서 q 로 가는 네모 막대. side = 폭(w)이 놓일 쪽"""
        p, q = np.asarray(p, float), np.asarray(q, float)
        d = q - p
        length = np.linalg.norm(d)
        if length < 1e-6:
            return
        d /= length
        ref = np.asarray(side, float) if side is not None else np.array([0, 0, 1.0])
        if abs(np.dot(ref, d)) > .95:
            ref = np.array([1.0, 0, 0])
        u = ref - np.dot(ref, d) * d
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        u, v = u * w / 2, v * (h or w) / 2
        ring = [u + v, -u + v, -u - v, u - v]
        for i in range(4):
            r, s = ring[i], ring[(i + 1) % 4]
            self.quad(mat, p + r, p + s, q + s, q + r)
        if caps:
            self.quad(mat, *(p + r for r in reversed(ring)))
            self.quad(mat, *(q + r for r in ring))

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        self.frustum(mat, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

    def frustum(self, mat, low, high, z0, z1, caps=True):
        n = len(low)
        a, b = [(*p, z0) for p in low], [(*p, z1) for p in high]
        for i in range(n):
            j = (i + 1) % n
            self.quad(mat, a[i], a[j], b[j], b[i])
        if caps:
            for ring, up in ((b, True), (a, False)):
                mid = np.mean(np.array(ring), axis=0)
                for i in range(n):
                    p, q = ring[i], ring[(i + 1) % n]
                    self.quad(mat, *((mid, p, q, (np.asarray(q) + mid) / 2) if up else (mid, q, p, (np.asarray(p) + mid) / 2)))

    def lathe(self, mat, profile, n=24):
        """(반지름, 높이) 줄을 z 둘레로 돌린다 — 아래에서 위로"""
        ang = [2 * math.pi * i / n for i in range(n)]
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            for i in range(n):
                a, b = ang[i], ang[(i + 1) % n]
                p = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z)
                if r0 < 1e-6:
                    self.quad(mat, p(0, a, z0), (np.add(p(r1, a, z1), p(0, a, z0)) / 2), p(r1, a, z1), p(r1, b, z1))
                elif r1 < 1e-6:
                    self.quad(mat, p(r0, a, z0), p(r0, b, z0), p(0, a, z1), (np.add(p(r0, a, z0), p(0, a, z1)) / 2))
                else:
                    self.quad(mat, p(r0, a, z0), p(r0, b, z0), p(r1, b, z1), p(r1, a, z1))

    def write(self, path, name):
        top = max(np.abs(np.array([q for q, _ in part])).max() for part in self.parts.values())
        blob, views, access, prims, mats = bytearray(), [], [], [], []

        def push(data, count, ctype, kind, stride=None, target=34962, norm=False, lo=None, hi=None):
            while len(blob) % 4:
                blob.append(0)
            view = {"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target}
            if stride:
                view["byteStride"] = stride
            blob.extend(data)
            views.append(view)
            a = {"bufferView": len(views) - 1, "componentType": ctype, "count": count, "type": kind}
            if norm:
                a["normalized"] = True
            if lo is not None:
                a["min"], a["max"] = lo, hi
            access.append(a)
            return len(access) - 1

        for mat in sorted(self.parts):
            mats.append({"name": mat, "pbrMetallicRoughness": {"baseColorFactor": [.55, .43, .3, 1], "metallicFactor": .4, "roughnessFactor": .5}})
            quads = self.parts[mat]
            for start in range(0, len(quads), 16000):   # 16비트 번호로 셀 수 있게 나눈다
                part = quads[start:start + 16000]
                pos = np.array([q for q, _ in part]).reshape(-1, 3)
                nor = np.repeat(np.array([n for _, n in part]), 4, axis=0)
                pos, nor = (np.stack([v[:, 0], v[:, 2], -v[:, 1]], axis=1) for v in (pos, nor))   # z 위 → y 위
                p16 = np.zeros((len(pos), 4), '<i2')
                p16[:, :3] = np.round(pos / top * 32767)
                n8 = np.zeros((len(nor), 4), 'i1')
                n8[:, :3] = np.round(nor * 127)
                idx = (np.arange(len(part))[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])).astype('<u2')
                prims.append({"attributes": {
                    "POSITION": push(p16.tobytes(), len(pos), 5122, "VEC3", 8, norm=True, lo=[int(x) for x in p16[:, :3].min(0)], hi=[int(x) for x in p16[:, :3].max(0)]),
                    "NORMAL": push(n8.tobytes(), len(nor), 5120, "VEC3", 4, norm=True)},
                    "indices": push(idx.tobytes(), idx.size, 5123, "SCALAR", target=34963), "material": len(mats) - 1})
        while len(blob) % 4:
            blob.append(0)
        doc = {"asset": {"version": "2.0", "generator": "city-atelier tools/landmark-model.py"}, "extensionsUsed": ["KHR_mesh_quantization"], "extensionsRequired": ["KHR_mesh_quantization"],
               "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": name, "mesh": 0, "scale": [float(top)] * 3}],
               "meshes": [{"name": name, "primitives": prims}], "materials": mats, "accessors": access, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
        head = json.dumps(doc, separators=(',', ':')).encode()
        head += b' ' * (-len(head) % 4)
        Path(path).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(head) + len(blob)) + struct.pack('<II', len(head), 0x4E4F534A) + head + struct.pack('<II', len(blob), 0x004E4942) + blob)
        return sum(len(v) for v in self.parts.values()) * 2, 28 + len(head) + len(blob)


def turned(p, k):
    """z 둘레로 90도씩 k 번"""
    x, y, z = p
    for _ in range(k % 4):
        x, y = -y, x
    return (x, y, z)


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


MODELS = {'paris-eiffeltower': eiffeltower}

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('key', choices=sorted(MODELS))
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    file = Path(a.out) / (a.key + '.glb')
    tris, size = MODELS[a.key]().write(file, a.key)
    print(f'{file} — 삼각형 {tris:,}개 · {size / 1024:,.0f} KB')
