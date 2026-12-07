# 2026-12-07 · 암스테르담 사이버펑크

- 기본 화풍 `kr_drawn_rim_dewy_r2`, 세계컷 6장 중 사용자 선택 4번(우리 2안).
- 대표컷은 city-atelier-img-2 `f1ee7667be4511e47a3ff7c73300fe0667b78a82`, 생성 기록은 city-atelier-img `8881bcb6c2ad39f71b2280abd95f35ad20df804c`. 자동 등록으로 `look.pick.cyberpunk=2` 확인 후 일상 지시문 조립.
- 일상컷 1–11과 캐릭터 전용컷 90, 합계 12장 생성. 참고 그림 원본 SHA256은 각 기록의 `generation.ref_sha256`.
- 일상 그림은 city-atelier-img-2 `e8f296e3f7a5c823121e4078e9ede2facbfc695c`, 계획·생성·검수 기록은 city-atelier-img `99963e7824e06d1f024880a01ca9759ba2913198`.
- 자유 설계 10·11은 채운 지시문 전체와 설계 덩어리를 보존. 5번은 계획의 코스프레 정보 보존. 옛 판 계획은 history에 원문 보존.
- 실제 출력 화면비 확인 후 WebP 품질 90으로 변환. 정사각 원본 1254×1254는 1024×1024로 축소. 신체 연결 오류는 관찰되지 않음.
- 화풍이 지정 2D 붓칠보다 매끈하고 광택이 강함. 기준 그림 장신구 일부 잔존, 4번 사건 행동 누락 등 세부 불일치는 `qa.passed=false`로 기록하고 생성본 그대로 업로드. 노출 이유 재생성 없음.
- 검증: `node tools/casual-plan.cjs amsterdam --world cyberpunk --check ../publish/records/amsterdam` 통과(11장).
- 공용 bare 저장소와 작업별 브랜치·sparse worktree 재사용. 동시 스팀펑크 커밋을 보존하며 최신 main 위에서 fast-forward 반영. `data/img.json`은 자동 등록만 사용.
