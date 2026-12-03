# 에든버러 사이버펑크 — 4번 선택

- 실행: `city-edinburgh-cyberpunk-76cd`. 사용자 선택: 세계컷 4번, `ours2`. 화풍: `kr_drawn_rim_dewy_r2`.
- 세계컷은 원본 해상도 선택 시트의 픽셀을 그대로 복원했다. 재생성 없음.
- 세계컷 1장, 일상컷 1–11, 직업컷 90: 총 13장. 일상컷은 모두 선택 세계컷을 참고 그림으로 사용했다.
- 계획 seed 7604. 일상컷 묶음 검사 통과. 4번은 1254×1254 원본에서 표준 1024×1024로 변환했고 나머지는 계획 해상도를 확인했다. WebP quality 90, method 6.
- 얼굴 광택·계획과 다른 의상/자세/소품은 검수 관찰에 그대로 기록했다. 노출 사유로 재생성하지 않았고 신체 이상 재생성도 없었다.
- 첫 세계컷 전송이 잘려 썸네일 실패를 확인한 뒤 동일 이미지 전체 바이트로 복구했다. 모든 원격 WebP blob 해시가 로컬 해시와 일치하고 13장 썸네일이 존재한다.
- 그림 커밋: `city-atelier-img-2` `7dff2e3c3f3b967f0245685aee21030bf56936bb`. 생성 기록: `city-atelier-img` `541ada4b3c524e726aa6f74ba7dc79afc2e4d24c`. main은 모두 일반 fast-forward로 반영했다.
- 이전 사이버펑크 계획은 `records/edinburgh/history/cyberpunk-casual-plan.before-r2-76cd.json`에 보존했다.
- `data/img.json`, 썸네일, 설계표 고른 안은 자동 등록 워크플로가 반영한다. 손으로 수정하지 않았다.
- 공용 Git 객체를 재사용하고 작업 브랜치·sparse worktree를 사용했다. 타 캐릭터 이미지와 전체 과거 기록을 복사하지 않았다.
