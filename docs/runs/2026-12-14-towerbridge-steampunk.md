# 타워브리지 스팀펑크 작업 기록

- 카드: london-towerbridge / steampunk / kr_drawn_rim_dewy_r2
- 사용자 선택: 5번(GPT 설계 1). 직전 2번 선택은 사용자가 취소했으며 2번은 등록하지 않았다.
- 기준 세계컷: 갈색 반묶음 머리와 녹색 눈, 청백색 격자·황동 쌍탑 장식.
- 세계컷 커밋: city-atelier-img-3 1f0ef7d622cf89ad55b13337a67acc03c8633427
- 세계컷 기록: city-atelier-img 26373fe9158131079cbae7a17206111e88028591
- 일상컷 11장 커밋: city-atelier-img-3 8e0cb077019e156b03f2be60bbd773bc348d5feb
- 일상컷 기록: city-atelier-img a1b114ee93047ba579fd5825ee46dcee7bf0c237
- 검증: casual-plan.cjs --check 11장 통과. guard-check.cjs 통과. 각 파일 화면비·해시 및 눈에 보이는 팔다리 연결 검사.
- 계획과 결과 차이: 1·9번 환경 원경 대비 인물 크기, 3번 한밤 대비 밝은 채광과 시선, 6번 의상, 8번 바지 대신 트임 치마. QA에 그대로 기록하고 재생성하지 않았다.
- 생성은 내장 image_gen으로 각 컷 한 번씩 실행. 일상컷마다 선택 5번 원본을 첨부.
- 썸네일과 data/img.json·일상컷 색인은 자동 워크플로에서 생성한다.
- 기존 공용 Git 객체와 별도 브랜치·sparse worktree를 재사용했다. 다른 캐릭터 이미지나 전체 저장소는 복제하지 않았다.
