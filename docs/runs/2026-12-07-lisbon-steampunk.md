# 리스본 스팀펑크 2판 — 대표 4번

- 사용자 선택: 세계컷 4번, 우리 2안(`ours2`). 기존 화풍 그림과 다른 작업은 보존했다.
- 생성: 세계컷 선택 1장 + 일상 1~11 + 승강기지기 직업컷 90. 일상은 선택한 원본을 첨부해 생성했다.
- 이미지 main 반영: 세계컷 `645a50c3ac59de119437f136a926b6722b84378c`, 일상·직업컷 `7f09e653178714ee5e8364b5fff3f66a29ac5d9b` (`city-atelier-img-2`).
- 기록 main 반영: 세계컷 `9bb9b77b79fd4a82c2e4b638e41d1f3ade6a8371`, 일상 계획·검수 `b97ab0703a830388b0a2980590d161a045599e4b` (`city-atelier-img`). 옛 일상 계획은 화풍명이 붙은 사본으로 보존했다.
- 검증: `node tools/casual-plan.cjs lisbon --world steampunk --check ../city-atelier-img/records/lisbon` 통과(11장). 크기는 계획의 2:3·1:1·3:2에 맞췄다.
- 검수: 뚜렷한 인체 이상 없음. 일부 자세·의상·배경이 계획과 다르게 나왔으며 해당 `qa.observations`와 `qa.passed`에 남겼다. 특히 8번의 배경에 어려 보이는 승객이 나타난 점을 기록했다. 생성 결과를 그대로 보존하고 노출 사유 재생성은 하지 않았다.
- 저장소: `/workspace/shared-git/` 공용 Git 데이터와 작업별 sparse worktree·브랜치를 재사용했다. 일반 fast-forward 업데이트만 사용했다.
- 도감·선택안: 자동 등록 워크플로가 처리하며 `data/img.json`과 설계표는 직접 수정하지 않았다.
