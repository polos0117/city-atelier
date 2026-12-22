#!/usr/bin/env python3
"""랜드마크 모형 짓기 — 도시 무대 · 도감의 돌려 보는 모형(lib/landmark-model.js)이 읽는 glb 를 코드로 짓는다. 그림 API 를 안 쓴다.

    python3 tools/landmark-model.py paris-eiffeltower --out ../city-atelier-img/models/landmark      (열쇠 여럿 · all 도 된다)

- 짓는 함수는 tools/landmark_shapes.py(MODELS), 그물은 tools/landmark_mesh.py.
- 단위는 미터, 위가 +Y, 한가운데가 원점(짓는 함수 안에서는 z 를 위로 짓고 쓸 때 돌린다).
- 재질 이름은 약속이다: frame(뼈대) · trim(테 · 장식) · glass(빛나는 창) · stone(받침돌) · deck(바닥판 · 그늘) · base(회전 무대) · wall(벽) · roof(지붕) · water(물) · leaf(숲) · grass(풀밭) · patina(푸른 구리 · 단청) · red(붉은 칠 · 벽돌) · steel(은빛 쇠) · rock(바위) · sky · rose · mint · cream(칠한 집벽) · white(흰 돌 · 흰 칠).
  색은 화면이 세계마다 칠한다(lib/landmark-model.js SKIN).
- 무게를 줄이려 자리는 16비트, 방향은 8비트(KHR_mesh_quantization — three.js GLTFLoader 가 그대로 읽는다).
새 랜드마크는 짓는 함수를 하나 더하고 MODELS 에 적은 뒤 data/landmark-models.json 에 줄을 더한다."""
import argparse
from pathlib import Path
from landmark_shapes import MODELS

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('keys', nargs='+', choices=sorted(MODELS) + ['all'])
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    for key in sorted(MODELS) if 'all' in a.keys else a.keys:
        file = Path(a.out) / (key + '.glb')
        tris, size = MODELS[key]().write(file, key)
        print(f'{file} — 삼각형 {tris:,}개 · {size / 1024:,.0f} KB')
