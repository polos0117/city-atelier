# 케이프타운 판타지 · 2026-12-04

- 실행: capetown-fantasy-ff17b3. 사용자 선택: 3번(우리 2안, 파란 양갈래 머리·궁정 광대 실루엣).
- 기본 화풍: kr_drawn_rim_dewy_r2. 대표 1 + 일상 11 + 직업 90번 1 = 13장.
- 대표컷 기록 generation.design=ours2를 먼저 등록하고, 자동 등록 커밋 d2e992c의 look.pick.fantasy=2 적용 후 계획했다.
- 계획 seed 412043. 기존 판 fantasy-casual-plan.json은 보존하고 새 판 계획을 fantasy-casual-plan.kr_drawn_rim_dewy_r2.json으로 추가했다.
- 일상컷은 선택 원본을 매번 참고로 첨부했다. 원본 PNG 해시·실제 크기·표준 WebP 크기·자유 설계 전문·코스프레 정보를 기록했다.
- WebP quality 90, method 6. 1·3번 1536×1024, 2·6번 1024×1024, 나머지 1024×1536. 정사각 원본 1254×1254는 1024×1024로 축소했다.
- 노출 사유 재생성 없음. 완성 원본 보존. 일부 구도·소품·배경·화풍 차이는 QA에 구체적으로 남겼다. 인체 검수상 명백한 추가·분리 사지는 발견하지 않았다.
- 저장소 전체 clone 없이 /workspace/shared-git의 blob:none 공용 Git과 작업별 sparse worktree·브랜치를 재사용했다.
- 원격 반영은 GitHub 연결의 비강제 fast-forward ref 갱신을 사용했다. 일반 git push는 인증 경로를 사용할 수 없어 연결 도구로 커밋과 main 반영을 완료했다.
- 검사: casual-plan --check 통과. 썸네일과 그림 등록은 기존 자동화로 처리한다.
