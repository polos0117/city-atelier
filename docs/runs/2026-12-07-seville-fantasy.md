# 세비야 판타지 · 대표 3번

- 실행: city-seville-fantasy-cea800. 기본 화풍 kr_drawn_rim_dewy_r2.
- 대표컷: 세계컷 선택 시트 3번, 우리 2안(ours2). 자동 등록이 look.pick.fantasy=2를 반영한 뒤 일상 계획을 생성했다.
- 세계컷 1장 + 일상컷 1~11 및 직업컷 90, 총 13장. 새 WebP는 city-atelier-img-2/img, 생성·계획·QA 기록은 city-atelier-img/records/seville.
- 선택 기록 ee8d517, 세계컷 7ac2709, 일상·검수 기록 48147c6, 일상 이미지 d12905b.
- 공용 Git 저장소를 재사용한 별도 sparse worktree와 작업 브랜치를 사용했다. 다른 캐릭터 이미지나 과거 기록 전체를 가져오지 않았다. 코스프레 중복 검사는 도감 색인의 경량 기록 사본과 세비야 기록을 사용했다.
- CLI push 인증이 없어 GitHub 연결의 Git objects·fast-forward ref 갱신(force=false, expected_sha)을 사용했다. 기존 작업을 보존했다.
- 일상컷 11장 묶음 검사 통과, 세계컷 원문 가드 통과.
- QA: 신체 연결 이상 없음. 3번 프레이밍, 5번 코스튬 해석, 6번 덧창 동작과 반응, 9번 터틀넥 미반영, 90번 상단 손끝 경계 접촉을 기록했다. 노출을 이유로 재생성하지 않았다.
- data/img.json·썸네일·선택 설계는 자동 워크플로가 관리한다.
