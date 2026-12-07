# 암스테르담 스팀펑크 — 대표 5번과 일상 묶음

- 요청: 세계컷 6장 중 사용자가 5번(GPT 설계 1)을 선택. 이미지·기록·도감의 main 일반 반영 승인 범위로 작업.
- 실행: `city-amsterdam-steampunk-c11a5f`, 기본 화풍 `kr_drawn_rim_dewy_r2`.
- 공용 Git 데이터: `/workspace/shared-git/city-atelier.git`, `city-atelier-img.git`, `city-atelier-img-2.git` 재사용. 별도 브랜치·worktree와 sparse-checkout, blob:none 사용. 다른 캐릭터 이미지·전체 이력의 작업 폴더 복사 없음.
- 대표컷: `amsterdam_steampunk_kr_drawn_rim_dewy_r2_f.webp`, 1024×1536. 남색 땋은 머리와 선장 코트의 GPT 설계 1.
- 추가 그림: 일상컷 1~11, 시장 스트룹와플 장수 직업컷 90. 전부 같은 대표컷 원본을 직접 첨부한 image_gen 이미지 편집 호출로 생성. 원본은 2:3·1:1·3:2, 정사각 1254×1254 원본은 1024×1024로 축소하여 WebP 품질 90/method 6로 저장.
- 원본 PNG는 그림 저장소에 올리지 않음. 실제 지시문·원본 sha256·참고 이미지 sha256·실제 크기·QA를 기록. 자유 설계 10·11은 채운 지시문과 덩어리, 코스프레 5는 계획의 작품·캐릭터·재단도 기록.
- 기존 옛 판 `steampunk-casual-plan.json`을 보존하고 새 계획은 `steampunk.kr_drawn_rim_dewy_r2-casual-plan.json`에 추가.
- 생성 완료 이미지의 노출 사유 재생성 없음. 신체 추가·연결 이상으로 인한 재시도도 없음.

## 검수와 확인

- `node tools/casual-plan.cjs amsterdam --world steampunk --check ../publish/records/amsterdam` — 일상 11장 묶음 통과.
- `node tools/guard-check.cjs HEAD` — 지켜야 하는 설계·지시문 원본 수정 없음.
- 업로드된 대표1+일상11+직업1 WebP 13개를 로컬 파일의 Git blob 해시와 대조하여 일치 확인.
- 썸네일 자동화 실행 47834470143 성공, 대상 썸네일 13개 확인. 도감과 일상컷 색인은 자동 등록 경로 사용하며 `data/img.json` 수동 수정 없음.
- 신체 연결 검수 `anatomy: ok`. 대표컷은 지시문보다 긴 땋은 머리, 일상 1은 기질 반응, 6·9는 인물 크기, 10은 사건 행동·의상 실루엣, 90은 프레이밍 차이를 `passed: false`와 함께 기록하고 받은 그림 그대로 등록.

## main 반영

- 대표 기록: `d167bfbe9b6a7f7baa20611ae1023ec18792f2de` (city-atelier-img).
- 대표 이미지: `83163b7335d76c127338e5f0a6bb91c02c8eeadd` (city-atelier-img-2).
- 일상·직업 기록과 계획: `fb071b700b63ac0c539b2654003773555f8e780c` (city-atelier-img).
- 일상·직업 이미지: `4567249eef68685fde314caa9cdeb0fc6707b1ba` (city-atelier-img-2).
- CLI push 인증이 없어 연결된 GitHub 도구로 새 commit/tree를 만들고 `force: false`로 main을 앞으로 이동. 다른 작업의 변경을 포함하는 최신 main을 바탕으로 하며 강제 반영·삭제·이력 재작성 없음.

- 최종 자동 등록 커밋: `9c2badd5ca120119f7c8d9a58c8d9d6f8c842a89`. 세계 1장 + 일상 11장 + 직업 90번이 도감 기본 화풍 스팀펑크 칸에 모두 등록됨. 등록 실행 47834655376 성공.
