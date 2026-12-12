# 레인보우 브리지 · 스팀펑크 · 2026-12-12

- 카드 `tokyo-rainbowbridge`, 화풍 `kr_drawn_rim_dewy_r2`.
- 사용자 선택: 세계컷 2번, `generation.design: ours1`.
- 세계컷: `city-atelier-img-3` main `5b17aca7151622c77075d0afb6a04d7dd4dad9ea`.
- 세계컷 선택 기록: `city-atelier-img` main `c27f24082b8c79015c0315ee6b5ed1867f569d1b`.
- 일상컷 1~11: `city-atelier-img-3` main `ebea9077ed8ebba8b7efafe2c823a06eaf23024b`.
- 일상 계획·기록: `city-atelier-img` main `4052afa1c0960e608f5c060a307eeccbd916cb90`.
- 계획은 `records/tokyo-rainbowbridge/steampunk.kr_drawn_rim_dewy_r2-casual-plan.json`에 새로 저장했다. 옛 화풍의 계획 파일은 보존했다.
- 일상컷마다 선택한 세계컷 원본을 참고 이미지로 첨부했다. 실제 지시문, 원본·참고 이미지 sha256, 크기와 검수 결과를 기록했다. 자유 설계 10·11번은 채운 글 전체, 코스프레 5번은 source/game/character/cut을 보존했다.
- 모든 원본 화면비가 계획과 일치했다. 1254 정사각 원본은 표준 1024로 줄여 WebP quality 90/method 6으로 변환했다.
- `node tools/casual-plan.cjs tokyo-rainbowbridge --world steampunk --check ../city-atelier-img/records/tokyo-rainbowbridge` 통과(11장).
- 시선·프레이밍·의상 해석과 붓결 차이는 각 `qa.observations`에 남겼고 `passed: false`로 기록했다. 7번 marker suit가 waistcoat로 변한 것과 9번 얼굴 방향도 기록했다. 눈에 띄는 추가·분리된 팔·다리는 없었다. 노출검열을 이유로 재생성하지 않았다.
- 공용 partial clone Git 데이터와 작업별 sparse worktree·브랜치를 재사용했다. 다른 캐릭터 이미지와 전체 기록은 체크아웃하지 않았다.
- Git HTTPS 쓰기 자격증명이 없어 연결된 GitHub Git Data API로 최신 main의 tree와 parent를 기준으로 커밋하고 `force: false`로 main을 갱신했다. 원격의 기존 파일·다른 작업은 그대로 보존했다.
- 썸네일과 도감 등록은 기존 워크플로가 담당한다. `data/img.json`은 직접 고치지 않았다.
