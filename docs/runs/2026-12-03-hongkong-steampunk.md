# 홍콩 스팀펑크 — 선택 6번 후속 작업

- 실행: `city-hongkong-steampunk-5a4a`
- 대표컷: 사용자 선택 6번, `gpt2`, 청록색 긴 땋은 머리. 기본 화풍 `kr_drawn_rim_dewy_r2`.
- 세계컷 1장 + 일상 1~11번 + 대나무 비계 장인 90번 = 총 13장.
- 공용 Git 데이터와 작업별 브랜치·sparse worktree를 재사용했으며 다른 인물 이미지 전체를 받지 않았다.
- 모든 일상컷은 선택 원본을 첨부해 생성했다. 원본 크기와 sha256, 실제 프롬프트, 참조 sha256, 코스프레·자유 설계 및 검수를 그림 저장소 records/hongkong에 기록했다.
- 생성된 이미지를 노출검열을 이유로 재생성하지 않았다. 일상 3번은 래시가드·앉은 자세가 아닌 드레스·선 자세, 4번은 무릎 꿇기 대신 선 자세로 나와 `qa.passed: false`로 기록하고 원본을 유지했다.
- WebP 품질 90, method 6. 1254 정사각 원본은 계획의 1024 정사각으로 축소했다. 그 외 세로·가로는 계획 크기 그대로.
- `node tools/casual-plan.cjs hongkong --world steampunk --check ../city-atelier-img/records/hongkong` 통과: 일상 11장.
- 새 그림: city-atelier-img-2. 생성·검수 기록: city-atelier-img. data/img.json과 썸네일은 자동 워크플로가 등록한다.
- 세계컷 원격 커밋: `942c636115ff21a3b59affdcdd6c647c7bbacb5b`. 일상·직업컷: `b77a2a1e06488e839bc94083cc6fb9a1ac452221`.
- main 갱신은 현재 원격 커밋을 부모로 삼아 `force: false`로 반영했으며 기존 파일 삭제나 강제 갱신은 없다.
