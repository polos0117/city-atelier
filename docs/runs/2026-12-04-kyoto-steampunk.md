# 교토 스팀펑크 — 6번 선택

- 실행: city-kyoto-steampunk-30a426. 기본 화풍 kr_drawn_rim_dewy_r2. 세계컷 6번(GPT 설계 2)을 원본 그대로 선택했다.
- 결과: 세계컷 1장 + 일상컷 11장 + 직업컷 90 = 13장. 모든 일상컷은 선택한 세계컷 원본을 참고 이미지로 첨부했다.
- 공용 Git 데이터, 별도 작업 브랜치와 sparse worktree를 재사용했다. 다른 도시 이미지와 과거 기록 전체를 복사하지 않았다. 코스프레 중복 정보는 도감 색인의 필요한 메타데이터만 읽었다.
- 새 그림은 city-atelier-img-2, 생성·검수 기록은 city-atelier-img. 옛 계획은 보존하고 steampunk-casual-plan.kr_drawn_rim_dewy_r2.json을 추가했다.
- 검수: 계획한 세로·가로 화면비 모두 일치. 일부 구도·의상·계절 및 얼굴 광택 차이를 qa.passed=false와 구체적인 관찰로 남겼다. 노출검열을 이유로 재생성하지 않았다.
- 검증: 일상 묶음 검사 11장 통과. 직업컷 90 별도 포함.
- 세계컷 main 커밋: a5345bc35a7f7cc3ad727c40f3ffef872f488344.
- 일상·직업컷 main 커밋: 82ed5aabf4530ed5242df17a89bdc6aeeb9d6a94. 기록 main 커밋: 3ed33d9a32568e74d75a424fcb15eb48e03643b4.
- 인증된 GitHub 연결로 부모 커밋을 보존한 fast-forward main 반영(force=false)을 사용했다.
