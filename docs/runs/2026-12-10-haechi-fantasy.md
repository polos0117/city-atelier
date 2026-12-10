# 해치 판타지 r2

- 카드: seoul-haechi / fantasy / kr_drawn_rim_dewy_r2
- 실행: city-haechi-f041
- 사용자 선택: 세계컷 3번, 우리 2안. 대표컷 1 + 일상컷 11, 랜드마크이므로 90번 없음.
- 공용 Git 저장소 재사용, 별도 worktree·브랜치, sparse-checkout과 blob:none fetch. 다른 캐릭터 이미지는 받지 않음. 기존 기록 캐시는 읽기만 재사용.
- 대표컷 이미지: city-atelier-img-3 e8727ea54a65f0d08821136ee35f3928b302d149
- 대표컷 기록: city-atelier-img 679de0d2ee2a109e41d970a1fdf27f2fe0a68ef5
- 대표컷 도감·2안: city-atelier 2c404d9 (자동 등록).
- 일상 이미지: city-atelier-img-3 370e348a78a199dc7b037f97f9726c2000723a27
- 일상 기록: city-atelier-img 445196d8a1780e8835996c843bf5075fcaf67aa8
- 기존 fantasy-casual-plan.json 보존. r2 계획은 fantasy-casual-plan.kr_drawn_rim_dewy_r2.json.

## 검수

- 11장 모두 선택 대표컷 WebP를 첨부한 이미지 편집으로 생성. 원본 크기·PNG SHA256·참고 WebP SHA256 보존.
- 3번 최초 팔 연결 오류는 같은 프롬프트·첨부로 한 번 재시도, 재시도본 정상. 최초 원본 SHA256을 retries에 기록.
- 6번 최초 도구 거절은 같은 프롬프트·첨부 재시도 성공. 노출을 바꾸지 않음.
- 1·8번은 얼굴 클로즈업보다 넓음, 2번 표정·작은 장식 반복, 4번 환경 구도 인물 크기, 5번 코스프레 캣수트가 짧은 의상으로 변함. 해당 qa.passed=false와 원인 기록 후 원본 그대로 등록.
- 노출검열을 이유로 이미 생성된 이미지를 다시 생성하지 않음.
- 일상컷 묶음 검사 11장 통과, guard 검사 통과. data/img.json과 설계표는 직접 수정하지 않음.
