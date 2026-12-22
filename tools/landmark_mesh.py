"""랜드마크 모형의 그물 — 막대 · 상자 · 돌림 · 벽 아치를 쌓아 glb 로 쓴다(tools/landmark-model.py 가 부른다)."""
import json, math, struct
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

    def lathe(self, mat, profile, n=24, at=(0, 0), phase=0.0):
        """(반지름, 높이) 줄을 z 둘레로 돌린다 — 아래에서 위로. at = 가운데 자리, phase = 처음 각도"""
        ang = [phase + 2 * math.pi * i / n for i in range(n)]
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            for i in range(n):
                a, b = ang[i], ang[(i + 1) % n]
                p = lambda r, t, z: (at[0] + r * math.cos(t), at[1] + r * math.sin(t), z)
                if r0 < 1e-6:
                    self.quad(mat, p(0, a, z0), (np.add(p(r1, a, z1), p(0, a, z0)) / 2), p(r1, a, z1), p(r1, b, z1))
                elif r1 < 1e-6:
                    self.quad(mat, p(r0, a, z0), p(r0, b, z0), p(0, a, z1), (np.add(p(r0, a, z0), p(0, a, z1)) / 2))
                else:
                    self.quad(mat, p(r0, a, z0), p(r0, b, z0), p(r1, b, z1), p(r1, a, z1))

    # ── 자유로운 꼴 — 산 · 조각상 · 휜 지붕 ──
    def loft(self, mat, rings, close=(False, False)):
        """점 고리를 차례로 잇는다 — 고리는 나아가는 쪽에서 볼 때 반시계. close = 처음 · 끝을 막는다. mat 은 함수(네 점 → 재질)여도 된다"""
        rings = [np.asarray(r, float) for r in rings]
        n = len(rings[0])
        pick = mat if callable(mat) else (lambda *q: mat)
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                q = (a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])
                self.quad(pick(*q), *q)
        for ring, on, flip in ((rings[0], close[0], True), (rings[-1], close[1], False)):
            if on:
                mid = ring.mean(axis=0)
                for i in range(n):
                    p, q = ring[i], ring[(i + 1) % n]
                    if flip:
                        p, q = q, p
                    c = (mid, p, q, (q + mid) / 2)
                    self.quad(pick(*c), *c)

    def tube(self, mat, pts, radii, n=10, caps=True):
        """점을 따라 굵기가 바뀌는 통 — 팔 · 줄기"""
        pts, rings, ref = [np.asarray(p, float) for p in pts], [], None
        for i, p in enumerate(pts):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            d /= np.linalg.norm(d)
            u = ref if ref is not None else (np.array([1.0, 0, 0]) if abs(d[0]) < .9 else np.array([0, 1.0, 0]))
            u = u - np.dot(u, d) * d
            u /= np.linalg.norm(u)
            v, ref = np.cross(d, u), u
            rings.append([p + radii[i] * (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) for k in range(n)])
        self.loft(mat, rings, (caps, caps))

    def blob(self, mat, c, r, n=14, k=8):
        """둥근 덩이 — 가운데 c, 반지름 (x, y, z)"""
        rings = [[(c[0] + r[0] * math.cos(t) * math.cos(2 * math.pi * i / n), c[1] + r[1] * math.cos(t) * math.sin(2 * math.pi * i / n), c[2] + r[2] * math.sin(t)) for i in range(n)]
                 for t in np.linspace(-math.pi / 2 + .12, math.pi / 2 - .12, k)]
        self.loft(mat, rings, (True, True))

    # ── 벽면 위의 것 — F(u, v, d): 밖에서 볼 때 오른쪽 u · 위 v · 바깥 d 를 자리로 바꾼다 ──
    def plate(self, mat, F, u0, u1, v0, v1, d0, d1):
        """벽에 붙은 네모 판(앞과 네 옆)"""
        a, b, c, d = (u0, v0), (u1, v0), (u1, v1), (u0, v1)
        self.quad(mat, *(F(*p, d1) for p in (a, b, c, d)))
        for p, q in ((a, b), (b, c), (c, d), (d, a)):
            self.quad(mat, F(*p, d0), F(*q, d0), F(*q, d1), F(*p, d1))

    def pane(self, mat, F, u, v, w, h, d=.08, tip=.5):
        """창 하나 — 아래 가운데가 (u, v), 위는 뾰족하게(tip = 뾰족한 높이 / 너비)"""
        x, t = w / 2, h - w * tip
        self.quad(mat, F(u - x, v, d), F(u + x, v, d), F(u + x, v + t, d), F(u - x, v + t, d))
        if tip:
            self.quad(mat, F(u - x, v + t, d), F(u + x, v + t, d), F(u, v + h, d), F(u - x / 2, v + t + (h - t) / 2, d))

    def arched(self, mat, F, w, h, ow, oh, depth, seg=8, dark=None, base=0.0):
        """아치 구멍이 난 벽 한 칸 — 너비 w · 높이 h, 구멍 너비 ow · 높이 oh, 구멍 옆면은 안쪽으로 depth. dark = 구멍 뒤를 막는 재질"""
        x, spring = ow / 2, oh - ow / 2
        arc = [(-x * math.cos(math.pi * i / seg), base + spring + x * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
        top = base + h
        for s in (-1, 1):
            u0, u1 = sorted((s * w / 2, s * x))
            self.quad(mat, F(u0, base, 0), F(u1, base, 0), F(u1, top, 0), F(u0, top, 0))
        for (u0, v0), (u1, v1) in zip(arc, arc[1:]):
            self.quad(mat, F(u0, v0, 0), F(u1, v1, 0), F(u1, top, 0), F(u0, top, 0))
        edge = [(-x, base)] + arc + [(x, base)]
        for p, q in zip(edge, edge[1:]):
            self.quad(mat, F(*p, 0), F(*p, -depth), F(*q, -depth), F(*q, 0))
        if dark:
            self.quad(dark, F(-x, base, -depth), F(x, base, -depth), F(x, base + spring, -depth), F(-x, base + spring, -depth))
            for (u0, v0), (u1, v1) in zip(arc, arc[1:]):
                self.quad(dark, F(u0, base + spring, -depth), F(u1, base + spring, -depth), F(u1, v1, -depth), F(u0, v0, -depth))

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


def face(k, hx, hy, cx=0.0, cy=0.0):
    """네모 몸통의 네 벽 — k = 0 이 +x, 90도씩 돈다. 벽면 자리 F(u, v, d) 를 돌려준다"""
    return [lambda u, v, d: (cx + hx + d, cy + u, v), lambda u, v, d: (cx - u, cy + hy + d, v),
            lambda u, v, d: (cx - hx - d, cy - u, v), lambda u, v, d: (cx + u, cy - hy - d, v)][k]


def ground(m, r, low, top=0.0, mat='base', rim=.92):
    """회전 무대 — 반지름 r, 바닥 low, 윗면 top(반지름의 rim 배까지)"""
    h = top - low
    m.lathe('base', [(0, low), (r * .98, low), (r, low + h * .12), (r, low + h * .45), (r * (rim + .04), low + h * .56), (r * (rim + .02), low + h * .9), (r * rim, top)], 96)
    m.lathe(mat, [(r * rim, top), (0, top)], 96)
    m.lathe('trim', [(r * 1.001, low + h * .18), (r * 1.009, low + h * .22), (r * 1.009, low + h * .34), (r * 1.001, low + h * .38)], 96)
