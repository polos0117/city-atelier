# 케이프타운 스팀펑크 — 2026-12-04

- 실행: `city-capetown-steampunk-03eed6`. 사용자 선택 **4번**, 우리 2안(`ours2`), 기본 화풍 `kr_drawn_rim_dewy_r2`.
- 대표컷 원본 SHA256: `875ed20eb8e5bb8a5c1143c0bdd7622e52564c3acf37497d1c807c30fd380b7d`. 원본을 참고 이미지로 붙여 일상컷 1–11과 직업컷 90 생성.
- 새 이미지 총 13장: 대표컷 1장 + 일상컷 11장 + 시보구 지기 직업컷 1장. WebP quality 90, method 6. 원본 PNG는 저장소에 올리지 않음.
- 대표컷 반영: `polos0117/city-atelier-img-2@9b0fd6c10f41eaba0585fd3fb6827eab5a015260`. 자동 등록에서 `look.pick.steampunk = 2` 확인 후 일상컷 계획.
- 일상컷·직업컷·계획·검수 기록 반영: `polos0117/city-atelier-img-2@1f15bf9a8eb490ba3043c959df1439c1f75cac42`.
- 검사: 12장 원본 화면비 확인·표준 크기로 변환, `casual-plan.cjs capetown --world steampunk --check <기록 폴더>` 통과(11장 묶음).
- QA: 눈에 띄는 추가 팔다리·손가락 이상 없음. 계획과 다른 자세·옷·소품·배경 및 11번의 손 프레임 잘림을 각 기록에 남김. 원본을 유지하고 노출 사유 재생성 없음.
- 도감·썸네일·고른 안은 자동 등록 워크플로로 반영. 설계표와 `data/img.json` 직접 수정 없음.
- 공용 Git `/workspace/shared-git/city-atelier{,-img,-img-2}.git` 재사용, 전용 브랜치·sparse worktree. 다른 작업의 변경 보존, 강제 push·기존 파일 삭제 없음. 셸 인증 오류는 GitHub 연결의 fast-forward ref 갱신으로 처리.
