# 2026-12-03 · 두바이 스팀펑크

- 실행: `city-dubai-steampunk-999d`, 기본 화풍 `kr_drawn_rim_dewy_r2`.
- 사용자 선택: 세계컷 3번(우리 2안). 새 화풍 대표컷과 자동 등록의 `look.pick.steampunk = 2` 반영을 확인한 뒤 일상컷을 계획했다.
- 완성: 세계컷 1장 + 일상컷 1~11번 + 직업컷 90번 = 13장.
- 각 일상컷은 선택된 세계컷 원본을 첨부한 편집으로 생성했다. 원본은 재생성하지 않았고 노출 검열에 따른 재생성도 없다.
- 원본 3:2/2:3은 규정 크기, 정사각 원본 1254×1254는 1024×1024로 LANCZOS 축소. WebP quality 90, method 6. 원본 PNG는 Git에 올리지 않았다.
- 이미지: `polos0117/city-atelier-img-2`, 대표컷 `f306bd57008ff77eb8938d0dcb171991f143a53c`, 일상·직업컷 `1323e66d65b263ddbc6b20ea82d78fd13c71c450`.
- 기록: `polos0117/city-atelier-img`, 대표컷 `c15c13f49fc392e8860530c1b16c61d9b661ea0a`, 일상·직업 기록 `ab1892562aa42d242e93a9b7db47008d97036273`.
- 이전 화풍의 스팀펑크 계획은 `records/dubai/steampunk-casual-plan.kr_drawn_rim_dewy.json`으로 보존했다.
- 검증: 일상컷 묶음 검사 통과(11장). 의상·구도·머리 모양·배경 이탈은 각 기록의 `qa.observations`에 적었고 `qa.passed`를 false로 유지했다. 눈에 띄는 추가·끊긴 팔다리는 없었다.
- 공용 bare Git 데이터를 재사용한 sparse worktree와 작업 브랜치에서 작업했다. 다른 캐릭터 이미지는 받지 않았고, 중복 방지에는 이미 캐시된 기록에서 추린 장면·코스프레 메타데이터를 썼다.
- Git CLI push 인증이 없어 연결된 GitHub 기능으로 최신 main을 부모로 하는 커밋을 생성하고 `force: false`로 main을 앞으로 반영했다. 기존 작업 삭제·강제 push 없음.
- `data/img.json`, 설계표, 썸네일은 직접 고치지 않고 자동 등록에 맡겼다.
