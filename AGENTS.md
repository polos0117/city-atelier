# 작업 지침

## 코스튬 목록 현재 규칙(2026-12-07)
게임·애니 코스튬은 공방의 성인 인물이 자신의 얼굴과 몸으로 입는다. `data/game-cosplay.json` · `data/anime-cosplay.json`의 캐릭터별 `modest` 지정은 모두 제거했다. 모든 목록 항목은 일반 의상·자세·프롬프트 규칙을 따른다. `modest_ok`는 재단 분류와 선택 무게에 쓰는 별도 필드이며 캐릭터 제한이 아니다. 옛 기록용 호환 코드·검사 자료는 현재 목록의 제한 근거로 쓰지 않는다. 원본은 game-atelier, 사본은 pkm·element·sam·city·bestiary에 동기화한다.

코스튬 의상 구조(2026-12-07): 활성 재단 21개 → 실제 후보 65개. 새 계획은 `cosplay.outfit` 스냅샷과 `item`을 함께 보존한다. 예전 세 수영복 재단은 기록용으로 유지하고 새 선택은 `swim`으로 통합한다. 원본·파생 데이터는 game-atelier `tools/cosplay-outfits.cjs sync`로 다섯 공방에 동기화하며 일반 의상은 건드리지 않는다. 세부 계약은 `../game-atelier/docs/COSPLAY_OUTFITS.md`.

**도시 공방(city-atelier)** — 실제 도시를 세 세계(판타지 · 스팀펑크 · 사이버펑크)의 여성 셋으로 의인화하는 도감 공방. 지금은 계획 Task 1~5 · 7~9 가 끝났다(설계표 · 조립기 · 일상컷 계획기 · 그림 길 · 공간 여섯 · 지구본/도시 무대/한 장 · 전체 도감). Task 6(Blender 지구본)은 2026-11-27 모형 셋이 들어갔고(blender-cloud scenes/city_globe.py → 그림 저장소 models/globe/<세계>.glb), Task 10(올리기)은 그림 저장소 · 자동 등록까지 준비됐다(2026-11-20 — 그림은 아직 없다), Task 11(화풍 비교 서울 묶음 · 나머지 아홉 도시 설계)이 남았다.
설계: `docs/superpowers/specs/2026-11-19-city-atelier-design.md` · 계획: `docs/superpowers/plans/2026-11-19-city-atelier.md` — 일하기 전에 둘 다 읽는다. 무엇을 원소에서 가져오고 뺐는지는 `docs/PORT_NOTES.md`.

## 먼저 읽을 것

| 문서 | 무엇 |
|---|---|
| 이 문서 | 규칙과 자리 |
| `DESIGN.md` | 이 공방의 겉모습 뼈대 — 도시 극장(시안 B): 층 · 주소 · 탭 둘 · 세계 고르개 · 공간 여섯 · 선택자 · 효과 |
| `docs/superpowers/specs/…design.md` · `plans/…city-atelier.md` | 설계 · 계획 |
| `IMAGE_RULES.md` | 그림 만들기 · 파일 이름 · 기록 · 올리기 — 그림 작업 전에(도시 꼴, 2026-11-20 기본 화풍 · 그림 저장소 반영) |
| `docs/IMAGE_AUTOMATION.md` | GPT 세션 이미지 작업(세계 그림 여섯 장 — 1 · 2 우리 1안 · 3 · 4 우리 2안 · 5 · 6 GPT 설계, 2026-11-29 · 잠금 · 계획기 · 지시문 묶음 · 검수) — 도시 꼴(2026-11-20 다시 씀) — 몫 없이 잠금만 |
| `docs/PORT_NOTES.md` | 원소에서 가져온 것 · 뺀 것 · 건너뛰게 한 검사 |
| `docs/PATCH.md` | 무엇을 고쳤나(아래 규칙 5) |

## 화면 (지금)

| 화면 | 파일 | 무엇 |
|---|---|---|
| 첫 화면 | `index.html` · `lib/globe.js` · `lib/globe-math.js` · `lib/city-view.js` · `lib/dex-view.js` | 도시 극장(막 · 조명 · 세계 고르개 · 도구 단추 · 아래 탭 둘). 지구본 탭 = 회전 무대 위 SVG 지구본(끌어 돌림 — Blender glb 가 오면 three.js, `docs/PORT_NOTES.md` 끝) + 전광판(앞 · 뒤 · 「세 사람 무대로」). 도시 무대 = 세 세계 세 사람(글은 설계표 `card_ko` · 직업표) — 그 세계 전경이 있으면 그 위에 작은 지도(랜드마크 좌표) · 카드 띠(2026-11-24), 한 장. 전체 도감(`?tab=dex`) = 도시마다 표 한 장(색 띠 · 세계 세 칸 · 일상컷 수 · 「그림 없음」 → 생성기 · 「설계 전」 · 새 그림 점 — 오늘 · 어제 등록분, 그 도시를 열면 꺼짐, 도구 상자 「새 그림 모두 확인」 · 랜드마크 줄 — 도시마다 접기 「랜드마크 n · 그림 p」 + 머리 보기 고르개 도시만 · 랜드마크 펼치기 · 랜드마크만(주소 `lm`, 2026-12-01)) |
| 랜드마크 모형 | `lib/landmark-model.js` · `lib/model-view.js`(화면 가득 보기 · 여는 단추) · `data/landmark-models.json` · `tools/landmark-model.py`(짓는 함수 `tools/landmark_shapes.py` · 그물 `tools/landmark_mesh.py`) · `tools/landmark-still.cjs` | 도시 무대의 세 사람 아래, 목록에 있는 랜드마크를 돌려 보는 모형(2026-12-22 — 에펠탑 · 남산 송신탑 · 빅벤 · 타워 브리지 · 콜로세움 · 기자 피라미드 · 카이로 타워 · 자유의 여신상 · 경복궁 근정전 · 한빛탑 · 만리장성 바다링 · 바르셀로나 개선문 · 빵 산 · 도쿄역 · 바실리카 저수조 · 감천문화마을 · 민주기념탑 · 포트 데니슨 · 차풀테펙 성 · 루브르 궁전 · 대스핑크스 · 라파 아치 · 자금성 태화전 · 스페인 계단 · 레인보우 브리지 · 광안대교 · 오페라 가르니에 · 버킹엄 궁전 · 돌마바흐체 궁전 · 그랜드 센트럴 터미널 · 멕시코시티 우체국 궁전 · 카탈루냐 음악당 · 이화원 · 나보나 광장 · 소칼로 · 한강철교 · 해치 · 한양도성 · 창덕궁 후원 · 북촌 한옥마을 · 그랜드 바자르 · 보케리아 시장 · 태종대 · 청계천 · 우에노 공원 · 센트럴 파크 · 코파카바나 해변 · 룸피니 공원 · 짜뚜짝 주말시장 · 더 록스 · 왕립 식물원 · 유성온천 · 대청호). 새 모형 = 짓는 함수를 `MODELS` 에 더하기 → `python3 tools/landmark-model.py <열쇠> --out ../city-atelier-img/models/landmark` → `node tools/landmark-still.cjs <열쇠> --img ../city-atelier-img` → 목록에 한 줄(사실은 근거 `src` 와 함께). 재질 이름 frame · trim · glass · stone · deck · base · wall · roof · water · leaf · grass · patina · red · steel · rock · sky · rose · mint · cream · white 는 약속(색은 `SKIN`). 처음 보는 각도는 목록의 yaw · pitch, 바꾸면 정지 그림을 다시 찍는다. glb 1.5MB 이하. 그림 API 를 안 쓴다 |
| 공간 | `lib/room.css` · `lib/workspace-theme.js` | 공간 여섯 = 세계 셋 × 객석 불 끔/켬. 세계는 주소 · 고르개를 따라 저절로, 밝기는 도구 상자(`city_room_v1`). 변수는 `room.css` 한 곳 |
| 도구 상자 | `lib/toolbox.js` · `lib/toolbox.css` | 「도구」 단추(공방은 머리 오른쪽 위) → 화풍 · 프롬프트 · 즐겨찾기 · 설정(객석 불 · 밀도 · 움직임) · 패치 기록. 도구 화면의 머리는 가는 막대 `ToolBar` |
| 화풍 비교 | `styles.html` · `data/style-compare.json` · `tools/style-compare.py` | 같은 카드를 화풍별로 — 서울 묶음은 Task 11 |
| 프롬프트 | `prompt.html` · `lib/studio.js` · `lib/prompt-spec.js` · `lib/prompt-city.js` · `lib/casual-tree*.js` | 생성기. 도시 › 갈래 › 단계(Task 3). 세계 그림은 도시 꼴(`PromptCity.build` — 도시 motif + 세계 표지, 금지 낱말은 5칸 Avoid 줄만). 일상컷은 그 세계의 그 도시의 하루(Task 4 — 생활 장면표 `data/city-life.json` · 세계 소품 사전 `data/world-props.json`, 계획기 `tools/casual-plan.cjs`). 본보기 지시문 `docs/samples/seoul-world-prompts.md` · `docs/samples/seoul-casual-prompts.md` |
| 주소 | `lib/walk-core.js` | 순수 함수. `?tab=globe\|dex &city= &card= &pic= &w= &st= &view= &lm=` — 층 globe · dex · city · card(`DESIGN.md` 2절) |

## 지켜야 할 것

### 1. 사람은 모두 여성, 세계는 셋
세계 열쇠는 정확히 `fantasy` · `steampunk` · `cyberpunk`(`mecha` 없음). 한 도시 = 세계마다 **다른 사람**(얼굴 · 머리색 · 체형 · 실루엣 모두). 세계는 장르 이름이 아니라 **표지**(옷 · 몸 · 소품 · 빛)로 싣는다 — 판타지 웅장 · 화려 / 스팀펑크 증기 · 놋쇠 · 동화(가스등 판타지 — 그을음 · 녹 · 땀은 그림을 실사로 끌어 뺐다) / 사이버펑크 두 세기 뒤의 먼 미래(오늘의 서울 + 네온이 아니다). 주인공은 사람, 배경은 거든다. 일상컷 「World:」 줄은 도시의 명소가 아니라 세계의 결(설계표 `vocab.casual_world`)만 — 명소는 장소 줄이 말할 때만(사용자 2026-11-19).

### 2. 사실은 지어내지 않는다
상징 · 위도경도 · 생활 장면마다 근거 `src`(주소). 상표 · 실존 인물 이름은 그림 지시문에 쓰지 않는다. 확신 없는 것은 적지 않는다.

### 3. 일상컷은 그 세계의 그 도시의 하루
판타지 · 스팀펑크 일상컷에 지금 도구(스마트폰 · 플라스틱 · 전광판)가 나오지 않는다. 일상컷 트리 v2(공용 모듈)는 그대로 쓰고 장소 · 시대 표만 이 공방 것. 새 도시를 설계하면 생활 장면표(`data/city-life.json` — 그 도시에 실제로 있는 생활 10~12, 장면마다 src · 받침 base · 세 세계 글 · 소품)와 계절 · 날씨(근거)도 같이 적고 `python -I -X utf8 tools/casual-tree.py check` 로 본다. 소품이 모자라면 세계 소품 사전(`data/world-props.json`)에 세 세계를 함께 더한다.

일상컷 묶음은 세계마다 **열한 장**(2026-11-30 사용자 「인물 사건은 필수로 나오게 하는게 좋을거 같고, … 최대 생성 이미지수를 한장씩 더」 — 필수 다섯 · 보통 넷 · 자유 설계 둘, 인물 사건(그 도시 사건) 꼭 한 장). 옛 판 화풍으로 그린 · 짠 열 장 묶음은 그대로 둔다(채워 넣지 않는다 — `tools/casual-plan.cjs` `casualSize` · `OLD_SIZE_STYLES`, `IMAGE_RULES.md` 2절).

세계컷 색 · 디테일(2026-12-11 사용자 「1,2,3 다 해줘」 — 일상컷에 세계컷의 특징 · 색 구성을 더): 계획기 `worldize` 가 묶음마다 **세계컷 색(`wcol`) 넷** — 무작위 옷 색 · shade · 무늬 대신 고른 세계 그림 옷의 색 구성(바탕색이 주색 · 나머지 둘째 옷 · 덧색은 작은 포인트, 평상복으로). 우리 1안 · 2안을 골랐으면 `true` 로 조립기가 그 안의 palette 글(`paletteText` — 2안은 `palette_alt`)을 싣고, 고른 그림 기록(`generation.design`)이 GPT 설계면 `'gpt'` 로 palette 글 없이 첨부 그림 색만(`worldPick`) — 와 **세계컷 디테일(`wdet`) 셋** — 옷 색은 그대로, 첨부 그림 옷의 무늬 · 단 · 모티프 하나를 프린트 · 단 · 자수 · 작은 판으로(손 물건은 SIGNATURE ACCESSORY 줄 몫) — 을 따로 고른다(한 컷이 둘 다일 수 있음, 컷 갈래가 덜 겹치게). 코스프레 · 자유 설계 · 옷 자유 컷엔 없고 `wcol` 은 옷 이름에 색이 박힌 옷(`colorFixed`)에도 없다. 90번 캐릭터만의 컷은 색이 박힌 직업 옷이 아니면 늘 `wcol`. 실린 컷은 「두고 온다」 줄이 물건만 두고 색 · 모티프 하나는 건너오게(`CASUAL.worldWear` — 긴 꼴은 OUTPUT · WARDROBE 말도). 깃발 없는 옛 기록은 글자 그대로. 생성기 옷 색 칸에 「세계컷 색」(칩에 「세계컷 디테일」).

같은 옵션도 다른 장면으로(2026-12-19 일상컷 반복 줄이기 — 신수 · 원소 공방에서 옮긴 다섯 단계, 사용자 「같은 옵션이 배정되더라도 장면이 다르게 구성되도록 생성룰을 개선」 → 「일전에 신수, 원소공방에 일상컷 반복을 줄이는 5단계 개선안을 도시, 삼국지, 포켓몬에도 적용해줘」): 표 `data/casual-variety.json`(이 공방 몫 — 공통 원본이 합쳐지는 `casual-tree*.json` 엔 두지 않는다, 계획기만 읽는다). 새로 짜는 장면 컷에 판(`vary`)을 적고 그 컷에만 — ① 그려 놓으면 같은 일반 장소(`similar_places` 28 묶음) · 같은 자세 꼴(`similar_presets`)은 한 묶음에 둘 없음, 쏠림 상한(`caps` — 서기 · 받침 없음 · 눈높이 · 카메라 보기 · 머리 = 몸 방향)은 무게(막지 않는다) ② 보조 축(도시 날씨 · 빛 · 깊이 · 시점 · 화면 자리 · 순간)은 되는 컷마다 덜 쓴 값부터 늘(`aux`, 부딪히는 조합 `avoid`) ③ 방향형 컷(판 2, `staging`) — 사건 · 90번 · 자유 설계 · 운동 · 두 손 소품 동작 · 유리 너머 · 트임 · 역광이 아닌 컷은 `scene.staging: 'free'`: 지시문은 두 손 · 다리 · 받침 줄 대신 MOMENT(손동작이 뜻인 추천을 어느 손인지 말하지 않고) · STAGING 한 줄(손 · 팔 · 다리 · 기대는 곳은 모델에), PROP 은 「무엇을 든다」 만(「it is all she holds」 없음 — 시키지 않은 소품을 막지 않는다), 몸 방향 · 머리 · 카메라 · 시선은 계획기가 묶음 안에서 고르게 다시 뽑는다(뒷모습 · 돌아보기 추천은 몸 · 머리 그대로, 사건 컷의 안 실리는 머리 · 시선은 상한에 안 센다) ④ 장소 세부 조각(판 3, `place_parts` — 일반 장소 쓰임 상위 42 곳): Place 줄 = 필수(core) + 공간 구조 하나 + 선택 요소 둘이나 셋(`scene.placeParts` 에 글 그대로), 자세 · 받침 · 사건 · 순간이 기대는 그 장소의 물건은 꼭 싣는다. 생활 장면은 조각 없이 그 세계 글 그대로. 판 없는 옛 계획 · 옛 기록은 글자까지 그대로. 쓴 횟수 기록은 그림 저장소를 받아 기본값으로 — `--usage` · `--cosplay-usage` 에 사본 · 요약 · 색인 폴더를 주면 계획기가 멈춘다(`readGaps`, 일부러 비우는 길은 `none` 하나), 읽은 수는 `plan.json` `read` · 기록 `read`.

랜드마크 카드(`cities[].landmarks[]`, 카드 열쇠 `<도시>-<랜드마크>` 예 `seoul-haechi`)는 세 세계 모두 세계 그림 1 + 일상컷 11(2026-11-30 — 옛 판 묶음은 10) — **90번 캐릭터만의 컷은 없다**(그래서 `casual-own.json` 줄도 필요 없다). 일상컷 장면은 부모 도시 것. 파일 `seoul-haechi_<세계>_<화풍>_f[_casualN].webp` · 잠금 `seoul-haechi_<세계>`, 차례는 도시 세 세계 → 그 도시 랜드마크 → 다음 도시. 규칙은 `IMAGE_RULES.md` 2절.

### 3-1. 캐릭터만의 컷 — 새 도시를 설계하면 직업도 같이
새 도시를 설계하면 **그 자리에서** 캐릭터만의 컷(일상컷 90번)의 직업도 같이 설계해 `data/casual-own.json` 에 적는다(원소 공방 1-1-1 규칙을 옮김). 표에 줄이 없는 카드는 계획기가 이 컷을 건너뛰므로 나중으로 미루면 그 카드만 한 장이 빈다. 직업은 도시의 상징 · 명물 · 별명에서, 세계마다 다른 직업(`mode: per_world`) — 동물 · 상표 · 실존 인물은 피하고, 세 세계 자세가 서로 다르게. 줄마다 장소 글 · 하는 일 · 자세 추천 · 도구 · 노출 단계별 의상 글 셋(bold · moderate · low)을 쓰고 `node tools/casual-plan.cjs <도시> --world all` 로 90번이 짜지는지 본다. 그림 작업 중인 카드의 줄은 바꾸기 전에 사용자에게 묻는다.

### 자세 · 손 · 직업컷 글을 같이 본다(2026-12-15 — 사용자 작업 지시문 「자세-모순-고치기」 H-4)
값 하나를 고치면 그 값을 믿고 쓴 다른 글이 안 따라온다(2026-11-23 `kneel_clasp` 를 한 손 무릎으로 바꾸고 직업컷 「hands clasped」 줄이 남았던 것).
- 자세 추천 · 손 · 소품 동작의 값을 바꾸면 그 열쇠를 쓰는 직업컷 줄(`data/casual-own.json` 의 `preset` · `use`)을 다 뽑아 활동 글과 견준다 — `node tests/own-check.cjs`(글 × 추천 대조 · 추천 한글 이름의 방향, 공용 원본 화풍공방 `shared/tests/`)가 잡히는 것을 말한다.
- 직업컷 활동 글은 그 추천의 손 · 자세 · 시선 줄을 옆에 풀어 놓고 쓴다. 두 손으로 일하는 직업은 `sig_work`(쥐는 자리를 장면 메모가 정한다 — 직업컷만), 한 손에 든 물건은 `sig_hold` · `sig_raise` · `sig_low`, 도구를 말하면 `use` 를 꼭 단다.
- 기질 행 · 상황 노출 · 소품 동작을 더하면 같이 나가는 줄(구도 · 손 · PROP)과 한 지시문으로 지어 읽어 본다 — `node tests/pose-scan.cjs`(뒤 3/4 반응 손 · 반응 방향 · 직업컷 반응 손 · 뒷모습 상황 · 옆모습 카메라 쪽 동작 · 「이것만 든다」 — 공용 원본).

### 3-2. 기질(2026-12-03) — 네 공방 같은 사본
`data/temper.json`(표) · `lib/temper.js`(고르기 · 줄 만들기) · `tools/temper-table.py`(표를 짓는 도구)는 **pkm · sam · element · city 네 공방이 글자 하나 다르지 않은 사본**이다(사용자 「이대로 분배기랑 성향 만들어서 다른 공방에도 같이 적용해줘」). 한 곳에서 고치면 넷 다 같은 글로 덮는다 — 표는 손으로 고치지 말고 `python3 tools/temper-table.py data/temper.json` 으로 다시 쓴다. 이 공방 것은 사람마다 기질 쌍 `data/temper-cast.json`(열쇠 `<카드>_<세계>` — 1안 · 2안 같은 줄, `tools/temper-cast.py`)과 부르는 자리뿐이다.
- 계획기 `tools/casual-plan.cjs` 의 `temperCuts` 가 묶음 끝(끝 검사 앞) · 캐릭터만의 컷(90번)에 컷마다 `temper`(쌍) · `reaction`(행 id · ko · en · lead · gap)을 적고, 반응의 표정을 `expr` 로 쓴다 — 이 공방 일상컷 표정 목록 · 동작 추천 · 사건 exprs · 코스프레 수위 안일 때만(안 맞으면 원래 표정). 보여 주기 줄에 「기질」.
- 조립부 `lib/prompt-city.js` `casualDetailsV2` 는 계획의 행 id 를 표에서 다시 지어 지금 사람 기질과 맞을 때만 그 행이 맡는 손 줄 · GAZE · EXPRESSION(표정 꼬리 포함)을 빼고 `REACTION:` 한 줄(팔 줄 · 얼굴 지킴)을 넣는다. 사건 컷은 ACTION 뒤 사건 시선 자리에 몸만 된 행(손은 사건 줄 몫)이고, 사건 글의 기질 말(표 `strip`)을 뺀다. GPT 자유 설계 칸은 `Temperament:` 한 줄.
- 세계컷은 계획 없이도 base 의 `world.<든 것>` 행이 기본 자세 줄(짧은 판 · 칸 꼴 Pose 줄, 긴 판 OUTPUT 자세)을 대신하고, 구도 줄의 턱 말(「her head level, chin neither raised nor tucked — 」)과 설계 표정 줄을 뺀다. 든 것은 소품(hold) 머리 명사가 무기면 `weapon`, 아니면 `tool`. 표의 세계 꼬리(「motion, effects and setting may be dramatic …」)는 이 공방에선 싣지 않는다(낱말 상한 1150 — 가장 긴 것 1141). 고른 자세(WORLD_POSES)는 그대로.
- 생성기(`lib/studio.js`)는 표 · 배역표를 읽어 `AtelierTemper.use` 로 넘기고, temper · reaction 은 장면 칸(SCENE_V2)으로 주소를 따라가되 잠그지도 견주지도 않는다 — 손으로 고르거나 무작위 · 다시 고르면 지운다. 도구(`tools/prompt-pack.cjs` · `world-fill-check.cjs` · `prompt-snapshot.cjs` · `city-design.py`)도 같은 모듈을 쓴다.
- 기질이 없거나 계획에 반응이 없으면 지시문은 글자 하나 안 바뀐다(`tests/casual-events.cjs` 3d · `tests/prompt-sections.cjs`).
- **2판(2026-12-03, 실제 묶음 시험 뒤)**: 행마다 `needs` · `forbid`(컷 꼴 `cutTags` — 앉음 · 누움 · 기댐 · 가까움 · 옆 · 뒤 · 두 손 · 브이 · 사건 바쁨 · 입 · 조용 · 사람 · 장난 친 쪽)로 꼴과 안 맞는 행은 안 고른다, 얼굴만 행(`face`) · 사람 없는 사건 행 · 기분 반전(`gap`) 행을 더해 427행. 시선이 카메라면 camera 상황. 반응은 일상컷의 **70%**(`rate.casual` 0.7, 상황별 덮어쓰기 없음 — 사용자 「70%로 하고 카메라 앞 컷은 늘 안나와도 될 것 같아」), 몫 밖 컷은 `reaction: null` · `reactionWhy: 'rate'` 로 원래 줄 그대로. 한 묶음 안 같은 행 되풀이 없음, 계획 표정은 반응 표정. 반응이 있으면 사건 글 · 장면 메모 · ACTION 「Her face shows …」 의 기분 말과(눈 감는 반응이면) 응시 말도 뺀다. 세계컷 든 것은 `heldKind`(무기 · 도구 · 그릇 · 작은 물건 · 빈손)로 쥐는 법을 고른다.
- **4판(2026-12-03, 다시 그리기 뒤 — 사용자 「그렇게 해줘」)**: 세계컷 쥐는 법은 높이 + 물건이 놓인 꼴(입구가 땅으로 기울었다 · 가슴에 납작 · 어깨에 눕힘)로 적고 몸짓 말(loosely · lightly · as if)은 안 쓴다 — 졸린 그릇은 「dangling at her hip from the slack fingertips of one limp hand, rim tipped toward the ground, its contents about to slop over the edge」, 졸린 도구 · 그릇 · 작은 물건 행엔 「her eyelids drooping half shut」. 쥐는 법이 붙은 세계컷(`TM.worldGrips` — grip 이 있고 빈손 · placed 가 아님)은 든 것 글에서 받침 · 수평 말(표 `strip_prop` — 「… glowing softly beneath it」 · 「balanced on her palm」 · 「held level」 · 「carefully」, `TM.stripProp`)을 빼고, 눈에 기대는 기질(졸린 · 수줍은 · 시크 — 표 `strip_face`)이면 얼굴 줄(표 `strip_face_lines` 로 시작하는 줄)의 어긋나는 눈 말(「eyes fully open」 · 「bright eyes」 · 「fully open with the iris clearly visible, not squinting」 · 「a direct, steady gaze」)을 뺀다(`TM.worldFace`). 일상컷 얼굴 줄은 첨부 그림 얼굴이라 뺄 설계 말이 없다. 이 공방은 `worldLines` 의 Prop 줄 · look 줄에서 빼고(짧은 판 · 칸 꼴은 그 줄을 뽑는다), 1150 안(가장 긴 것 1142).

### 4. 화면에 말을 적지 않는다
사람이 읽는 말은 전부 `lib/words.js`(`W('home.building')`). 생성기의 영어 문구는 `lib/prompt-spec.js`, 외형 선택지는 `lib/look-spec.js`. `node tests/words.cjs`. `<title>` 은 `app.title` 과 같아야 한다. 설계표의 글은 자료라서 화면이 그대로 읽는다.

### 5. 고쳤으면 적는다
파일을 고쳤으면 `docs/PATCH.md` 맨 위에 한 칸 적는다. 커밋 메시지로 갈음하지 않는다.

```
## 2026-11-19 · claude · 무엇을 바꿨나
- data/foo.json — 왜 고쳤나
```

날짜는 `2026-11-19` 꼴, 누가는 `claude` 또는 `gpt`, 새 칸이 맨 위로 간다. `node tests/patch.cjs` 가 모양을 본다. 공용 링크의 `?v=` 는 손으로 올린다.

### 6. 공용 모듈은 고치지 않는다
공용 파일(`lib/casual-tree.js` · `lib/casual-tree-v2.js` · `lib/fill-view.js` · `lib/fill-core.js` · `lib/favorites.js` · `lib/splash.js` · `lib/splash.css`)은 **style-atelier `shared/` 에서만 고치고** `node shared/sync.cjs` 로 옮긴다 — 여기서 고친 것은 다음 sync 가 덮는다(2026-11-25, 대조는 style-atelier `node tests/shared.cjs`). `lib/favorites.js`(즐겨찾기)도 그 공용 파일이다 — 2026-11-25부터 원본은 style-atelier `shared/lib/favorites.js` — `node shared/sync.cjs` 가 덮으니 여기서 고치지 않는다. 3000칸까지, 가득 차면 오래된 것을 빼지 않고 담기를 거절한다(하트 알림은 `FAV.message() || 막힘 말`). `lib/fill-core.js` 는 꽉 채우기 몸통(fill-view 가 가져다 쓴다). (`node tests/casual-tree-v2.cjs` 가 원소 공방 사본과 sha256 으로 견준다 — 저장소가 옆에 없으면 건너뛴다). `lib/motion-fx.js` 도 sam-atelier 와 같이. `lib/splash.js` · `lib/splash.css`(들어갈 때 로딩 화면, 2026-11-24)는 원소 공방과 같이.

### 7. 그림 · 모형은 이 저장소에 두지 않는다
그림 저장소는 셋 — `city-atelier-img`(0 번, 2026-11-20 — 닫힘: 교체 · 기록 · 잠금 · 배경 · 화풍 비교 · 모형) · `city-atelier-img-2`(1 번, 2026-11-28 — 닫힘: 교체만) · `city-atelier-img-3`(2 번, 2026-12-08 열림 — 새 그림 `img/` 전부). 첫 저장소(`polos0117/city-atelier-img` — Pages 켬, 썸네일 워크플로가 Actions 비밀 `CODE_REPO_TOKEN` 으로 이 저장소의 `그림 등록` 을 깨운다 · 뒤받침 한 시간마다). `img/` 는 `.gitignore` 에 있다. 원본 PNG 는 올리지 않는다. 그림 규칙은 `IMAGE_RULES.md`. `data/img.json` 은 손으로 고치지 않는다.

### 8. 화풍 · 얼굴 · 사람 (사용자 2026-11-19 확정)
- 화풍은 `kr_drawn_rim_dewy_r2`(`data/style.json` 기본, 이름 「…(한국 MMORPG · 화풍공방 확정) · 2판」 — 2026-11-29 기본 화풍 새 판: 사용자 「처음 이미지 그릴 때보다 설계 규칙도 많이 바꼈지? 그러면 새로 받는게 좋을 거 같아 … B는 화풍 버전을 올리면 이전 이미지는 화풍 셀렉트에 따라서, 어차피 옮겨가서 비워도 괜찮을거 같아」). 지시문 · 판 · 칸은 옛 판 `kr_drawn_rim_dewy`(2026-11-20 삼국지 공방 기본 화풍을 그대로 옮김, 「기본화풍도 아까 테스트했던 화풍으로 바꿔줘. 마지막 기준」, 모델 `gpt-image-2.6-sunburst`)를 글자 하나 안 바꾸고 옮겼고 열쇠만 새로라, 새 판 목록은 비어서 시작해 **세계컷부터**(여섯 장) 다시 받고 일상컷은 새 판 세계컷을 고른 뒤에만. 옛 판 그림(세계 그림 222 · 일상컷)은 지우지 않고 「그린 얼굴 · 2D 붓 칠 · 림 라이트 · 몸 피부 물광 (한국 MMORPG · 화풍공방 확정)」(`kr_drawn_rim_dewy`)에 남아 도감 화풍 고르개로 본다(도감 · 도시 무대 · 한 장은 고른 화풍 칸만 — 비면 기본, 전경만 받침이라 옛 판 것을 깐다). 「그린 사람」 은 새 판에 그림이 있는 사람이다(설계 도구 `drawn_set`) — 옛 판에서 그린 사람의 1안은 그대로 두고 2안만 더한다. 판 몫 칸 `worldFace` · `worldStyleAfter` · `worldLight` · `avoid` · `casualStyleAfter` 는 조립기가 싣고, 실사 문구는 넣지 않는다. 그 전 기본 `painterly_concept`(2026-11-19)와 옛 임시 화풍은 지우지 않고 고르개에 남긴다. 시험 그림 · 시안은 보여 주고 고른 뒤에만 쓴다.
- 미형이되 세계마다 다른 얼굴 — 「웬만하면 미형으로 가고 · 같은 얼굴은 피하고」. 조립기가 한 줄(`WORLD_SHORT.beauty` · `CASUAL.short.beauty`)을 싣고, 설계표는 얼굴 칸(face_shape · eyes · brows · nose · lips) 가운데 셋 이상이 세 세계 모두 다르게 짠다(검사기 `FACE_DIFF_MIN`).
- 눈 색 노란 계열 줄이기(2026-12-02 사용자 「기분탓인지 모르겠는데 4개공방 눈 색에 노란색이 왜 이렇게 많은거 같아?」 → 「응 … 눈 색 작업해줘」 · 그린 1안은 「응 그 칸만 풀어서 바꿔줘」) — 눈 표에 core v13 갈색 다섯, 노란 계열(amber · gold · honey · rust_amber · sodium_yellow · pale_citrine · chartreuse · hazel)은 한 안에 12%까지(`check` — 넘으면 알림, 안 그린 설계가 넘기면 오류). 정체성 노랑(why 에 까닭 — `EYE_KEEP` 19명)만 두고 1안 67명(그린 50명은 눈 색 칸만) · 2안 49명을 `python -I -X utf8 tools/city-design.py eyes [--drawn]` 로 다시 골랐다(갈색 70% — 나라 · 피부에 맞게, 나머지 자연색). 2안 `alt` 도 노랑 없이 같은 차례(`eye_order`), GPT 눈 색 목록은 노랑 다섯을 빼고 갈색이 먼저. 1안 29.3% → 6.5% · 2안 19.0% → 2.4%.
- 머리 · 눈 색 갈래 고루(2026-12-12 사용자 「도시공방도 색 비율 검토해줘」 → 「응 셋 다 해줘」) — 588 자리(294명 × 두 안)를 갈래(열쇠 글의 주된 색 — `tools/city-design.py` `HAIR_FAMILY` · `EYE_FAMILY`)로 세니 머리 주황 1.5 · 노랑 1.4%, 눈 파랑 27.2%(그림 없는 자리 30.1%) · 청록 3.6% — 눈 고르기가 열쇠마다 고르게 나눠 열쇠가 열인 파랑이 몫을 많이 가져갔다. (1) 드문 갈래 열쇠 — 머리 `ginger` · `apricot` · `persimmon` · `canary` · `saffron` · `butter_yellow`, 눈 `aqua`(core 글) · `turquoise` · `aquamarine` · `apricot`(`lib/look-spec.js` · `tools/port-look-spec.cjs` EXTRA, core 판은 그대로 v15). (2) `python -I -X utf8 tools/city-design.py colors --make`(`--dry` 미리보기, 인자 없으면 세기만) — 그림 없는 자리만 머리 24 · 눈 35 자리를 바꿨다(머리는 2안만 — 1안 `card_ko.look` 은 손글, 2안 `look_alt` 색 말은 `color_ko`로 고침 · 1안 눈은 자연색 갈래만 · `EYE_KEEP` 은 그대로 · 그린 사람 1안 지시문 0 바뀜): 머리 주황 9→23 · 노랑 8→18, 눈 파랑 160→136 · 청록 21→45 · 주황 22→30 · 분홍 29→32. (3) `check`(`color_errors`) — 그림 없는 자리가 걸릴 때만 오류: 한 사람 1안 · 2안은 다른 갈래, 한 카드 여섯 자리에 같은 갈래는 `CARD_FAM_MAX`(2)까지(갈색 눈 · 검은 머리는 자연색이라 뺀다 — `CARD_FAM_FREE`), 새 색 열쇠는 갈래를 꼭 적는다. 한 갈래가 모두 자리의 `SHARE_WARN`(머리 15 · 눈 22%)을 넘으면 알림(지금 눈 파랑 23.1% — 그린 자리 몫). 새 2안(`alt`)은 머리 색을 덜 쓴 갈래에서 먼저 고르고(`_alt_one` prefer), 눈은 `OTHER_EYES` 에 청록 셋을 더해 적게 쓰인 것부터.
- 아기 얼굴형 없음(2026-12-01 사용자 「아기얼굴형은 도시랑 삼국지에선 빼자. 화풍이 반실사쪽인데 너무 이상하게 나온다.」) — `baby_face` 는 core 어휘엔 남지만 이 공방은 안 쓴다: 설계 도구 `NO_FACE`(고르는 목록 · `REFINE` · `SOFT_FACE` 에서 빼고 `check` 가 1안 · 2안 어디든 걸러냄), GPT 칸 채우기 얼굴형 목록(`lib/prompt-city.js` `FACE_NO`). 있던 1안 5 · 2안 72(새 판에서 그린 2안 6 포함)는 `python -I -X utf8 tools/city-design.py reshape` 로 다시 골랐고(같은 세계 다른 안 · 다른 세계와 다르게, 부드러운 얼굴형 먼저 — 얼굴형만으로 랜드마크 얼굴 규칙이 안 맞던 셋은 눈썹 · 코 한 칸도), 무거운 눈꺼풀이 눈 작게 하는 값(작은 눈 · 처진 눈꼬리 · 처진 · 졸린 눈 · languid · provocative)과 둘 이상 겹치던 새 판 그림 없는 2안 14명은 눈꺼풀을 지웠다(`lids_stack` · `LIDS_MAX` — check · alt · reface 도 지킨다).
- 각진 얼굴 + 아이 같은 값 겹침 없음(2026-12-02 사용자 「베네치아 1안 설계 너무 이상해..」 → 「응 올려줘. 나머지 다른 설계도 고쳐주고, 앞으로는 같은 조합 안나오게해줘.」) — 한 안(1안 · 2안 합친 값)의 아이 같은 값 무리 여섯(인상 cute · innocent · shy · cheerful · coquettish · dreamy · 눈 round_large · doe · 큰 눈 크기 · 코 small_button · snub · upturned · 홍조 blush · petite 든 체형 · 애교살)이 각진 얼굴형(square_soft · long · diamond)에 셋 이상이거나 아무 얼굴형에 넷 이상이면 겹침 — 설계 도구 `child_hits` · `child_clash` 한 곳, `check` 는 안 그린 설계 오류 · 그린 설계 알림, alt · reface · reshape 는 만들지 않는다. 있던 47안(1안 27 — 그린 1안 18은 그 칸만 풀어 · 2안 20)은 `python -I -X utf8 tools/city-design.py child` 로 가장 적은 칸만 바꿨다(홍조 → 맨얼굴 · 볼 점, 애교살 → 긴 속눈썹 · 지움, 코 · 인상 · 눈 크기). 새 판에서 그린 2안 여섯(로마 스팀펑크는 고른 안 2)은 처음엔 두었다가 같은 날 사용자 「설계만 고쳐줘」 로 `child --drawn`(겹침 칸만 — `CHILD_DRAWN_QUOTE`, 사용자가 부탁할 때만): 애교살 → 긴 속눈썹 넷(도쿄 · 로마 · 멕시코시티 스팀펑크 · 뉴욕 판타지) · 런던 사이버펑크 홍조 → 볼 점 · 방콕 스팀펑크 인상 shy → wistful — 그림은 그대로, 다음에 다시 그릴 때 새 설계. 이제 그린 설계 겹침 알림도 0.
- 반실사 얼굴 낱말(2026-12-01 사용자 「응 고쳐서 다시 그려줘」 → 「이정도로 해줘」 — 부산 스팀펑크 1안이 볼 통통한 앳된 얼굴) — `lib/prompt-city.js` 맨 앞(`var T = root.AtelierSpec;` 뒤)에서 core 블록 뒤에 이 공방(과 sam)만 덮는다: 둥근 얼굴형 「softly rounded adult face with gentle cheekbones and a defined chin」 · 나이 early_20s 「AGE: early twenties — an adult face; no facial lines.」(2026-12-06 nineteen 「AGE: nineteen — a young adult face; no facial lines.」 · baby_faced 「AGE: baby-faced, in her twenties — an adult face; no facial lines.」 도 — core 동안 글의 둥근 볼을 빼고 낱말 상한 안으로) · `faceItems` 는 round 얼굴이면 홍조를 뺀다. core 로 옮기지 않는다(원소 · 포켓몬은 core 글 그대로). 낱말 상한이 빠듯하다(`tests/prompt-sections.cjs` 1150).
- 나이 넷 고르게(2026-12-06 사용자 「설계표에 19세랑 동안 값도 같이 넣고 기존 이미지 있는것도 포함해서 재분배 시켜줘」 — 새 화풍으로 다 다시 그린다) — `look.face.age` 는 어린 쪽만(2026-11-23) 넷: nineteen 「열아홉(성인)」 · baby_faced 「동안」 · early_20s 「20대 초반」 · mid_20s 「20대 중반」(설계 도구 `AGES` · `AGE_KO`), 무리(도시 · 랜드마크 × 세계 — 여섯)마다 25%씩(`AGE_SHARE`). 그린 사람까지 294명을 `python -I -X utf8 tools/city-design.py ages --rebalance` 로 나눴다(지금 나이 차례 — mid_20s 가 위 — 와 카드 · 세계 해시로 줄 세워 어린 쪽부터 몫대로 자름, 212명 바뀜 · 다시 돌리면 0, `look.why` 의 나이 말도 새 값으로). 새 사람은 나이를 비워 두고 `… ages`(빈 칸 · 표 밖 나이만 — 그 무리에서 몫보다 가장 모자란 값), `check` 는 몫에서 한 명 넘게 벗어나면 알림. 2안은 나이를 갖지 않는다(1안 그대로).
- 우리 2안(2026-11-29 사용자 「A5 1안도 남기는식으로」) — 설계표 `worlds.<세계>.look.alt`(1안과 다른 값만) · `sil_alt` · `card_ko.look_alt` 가 같은 인물의 다른 설계, `look.pick = {<세계>: 2}` 가 고른 안. 1안은 덮지 않는다. 짓는 것은 `python -I -X utf8 tools/city-design.py alt`(그림 없는 사람 · 해시 · 도시 규칙 그대로 · 2안 지시문 낱말 상한 `WORD_CAP`) — 2026-11-29 새 판에서 옛 판에서 그린 222명도 받아 **모두(294명) 2안**, 세계컷은 누구나 여섯 장, 고른 안은 그림 등록 워크플로가 기록(`generation.design` ours1 · ours2 · gpt1 · gpt2)을 읽어 적는다(`… picks` — GPT 세션은 설계표를 손대지 않는다, 손으로는 `… pick <카드> <세계> 2`). 「그 세계의 그 사람」 을 읽는 곳은 모두 `lib/prompt-city.js` `variantBody` 한 곳을 거친다(지시문 · GPT 주문 · 칸 채우기 검사 · 기록 · 묶음 · 계획기 · 생성기 · 도시 무대).
- 가르마 · 머리 길이(2026-11-29 사용자 「머리길이, 가르마는 설계에서 안들어갔구나」 → 「둘 다 넣어주고 다른 공방도 같이 작업해줘.」, core v10) — 설계표 `silhouette.parting`(center · off_center · deep_side · none)은 앞머리가 가르마를 드러낼 때만(none · side_swept · one_eye — 옆으로 넘긴 머리는 옆 가르마, 올백은 가르마 없음), `silhouette.hair_length`(chin · shoulder · mid_back · waist)는 헤어스타일 글에 길이가 없는 것만(어휘 글에서 뽑은 길이 없는 열쇠 · 맞는 길이 표 `LENGTH_FIT` — 올림머리 · 번은 길이 없음). 조립기 머리 토막은 「<헤어스타일>[, <길이>] with <앞머리>[ and <가르마>]」(`hairPhrase`) — 빈 칸은 아무것도 안 더해 그린 사람 지시문은 그대로, 생성기에서 가르마 · 머리 길이 · 앞머리를 직접 고르면 설계 값이 빠진다. 그림 없는 사람 1안 · 2안은 `python -I -X utf8 tools/city-design.py hair` 로 채웠다(해시 + 값 수 고르게, 2안은 그 안의 머리로 따로 — 안 맞으면 빈 글로 1안 값을 지운다). GPT 설계는 헤어스타일 자유 글에 길이 · 가르마를 같이 쓴다(새 칸 없음).
- 세계컷 확장(2026-11-29 사용자 「실루엣이나 체형, 외모, 머리스타일에 변화를 주는거라 그쪽도 더 늘려보자」 → 「응 추천대로해주고, 실루엣은 … 의상디테일 칸도 넣자」, core v11) — 체형 여섯 · 헤어스타일 열둘(`lib/look-spec.js` VOCAB_EN · 머리 갈래 `WORLD_FREE.hairFamilies` · 길이 `LENGTH_FIT`), 실루엣 세계마다 열아홉 → 스물일곱(`lib/prompt-spec.js` `*_SILHOUETTES`), **의상 디테일 칸** — 세계마다 부위 여덟(소매 · 목선 · 허리 · 아랫단 · 어깨 · 등 · 머리 장식 · 다리) × 여섯(`OUTFIT_DETAILS` — `not_with` 실루엣과 부딪침 · `skin` 은 노출 bold 일 때만), 설계표 `outfit_detail`(1안) · `outfit_detail_alt`(2안) = 부위가 다른 둘, 조립기는 실루엣 줄 뒤 「Costume details: <하나>; <둘>.」(비면 줄 없음 — 그린 사람 1안 그대로). 2안은 294명 모두 새 목록으로 다시 지었고(`city-design.py alt --redo` — 고른 안이 2면 건너뜀), 1안 디테일은 그림이 하나도 없는 사람만(`city-design.py detail`). GPT 칸 채우기에 `[COSTUME DETAILS: …]`.
- 실루엣 서른여덟 · 2안 색 구성(2026-12-07 사용자 「실루엣을 많이 늘려줘」 · 「세계컷 설계 1,2 안의 색상 구성을 다르게 해줘. 삼국공방처럼」 → 「같은 계열 안에서 바꾸기」) — 실루엣은 세계마다 27 → 38(옷 덩어리 모양이 다른 것만, 마감 · 소재 말 아님). 그린 1안은 그대로, 안 그린 1안은 motif 와 맞는 곳만(`SIL_1AN`), 2안은 `tools/city-design.py sils` 로 고르게. 2안 색 줄은 설계표 `palette_alt`(lead · rest · metal · accent · value · keep · why)를 `lib/prompt-city.js` `paletteText` 하나가 「mainly … ; <금속> trim and a touch of … — <명도>」 로 싣는다 — 같은 palette 의 색만, 주색 · 금속 · 명도 · 덧색이 1안과 다르게, 덧색은 2안 주색 · 둘째 색 · 금속 · 1안 덧색(끝 「with …」 마디)과 다른 색 갈래(금 · 놋쇠 노랑, 로즈골드 분홍, 구리 주황, 청동 갈색 — 신수 공방 사용자 「응 그렇게 고쳐줘」 공방 공통). 2안 주색은 1안 덧색 자리 색(끝 「with …」 · 「X accents」)이 못 되고, palette why 가 바탕에 두지 말라 한 갈래(`PAL_LEAD_BAN` — 서울 판타지 빨강: 사용자 2026-11-20 「빨/청에 검정이랑 흰색으로 포인트 — 태극기처럼」 · 콜로세움 판타지 빨강)도 못 된다. 짓기 `tools/city-design.py palette [--redo | --fix]`(--fix 는 검사에 걸린 사람만), 고른 그림이 2안인 사람은 건드리지 않고, 규칙에 맞는 짝이 없는 palette 는 2안도 1안 색 줄. 1안 지시문은 글자 그대로. 머리를 덮는 실루엣은 머리가 보이게(aviatrix 고글은 머리 위로 · 모자 없음, hennin_maiden 고깔은 뒤통수에).
- 세계컷 가슴 재단(2026-12-09 사용자 「세계컷, 일상컷 공통 의상중에 언더붑이나 사이드붑의상도 있음 좋겠는데」 → 「모든 공방」) — 설계표 `worlds.<세계>.chest`(1안) · `chest_alt`(2안) = cleavage(비우면 이것) · underboob · sideboob(`lib/prompt-spec.js` `CHEST` — 영어 글은 공방 공통). 조립기 `lib/prompt-city.js` `chestCut` 이 노출 줄의 「(natural )cleavage」 든 첫 마디만 바꾸고(꼬리 살림) 다른 줄은 글자 그대로 — GPT 칸 채우기 주문도 그 줄을 그대로 싣는다. 나누기 `tools/city-design.py chest`(칸이 빈 안만 · 그림 있는 1안 · 고른 그림이 2안인 2안은 비움 · 세계마다 다섯에 하나씩 · 낱말 상한을 넘기면 cleavage), `check` 가 값 · 노출 글의 cleavage 를 본다. 일상컷 옷 목록(casual-tree)은 다른 손.
- 도시 r2 고른 결과로 다듬기(2026-12-10 사용자 「1,2,3,4 만 해줘. 그리고 도시 추가할 때도 같은 룰 적용해주고」) — r2 에서 센 얼굴 낱말이 많을수록 덜 뽑혔고(0개 63% → 4개 21%), GPT 가 이긴 그림은 볼이 늘 차 있었다. 그래서 r2 그림이 없는 사람(랜드마크 159명 · 앞으로 새 도시)은 `tools/city-design.py` `soften_errors` 가 오류로 본다: ① 센 얼굴 낱말(`STRONG` — 얼굴형 square_soft · long, 눈 sleepy · fox · monolid_long · narrow_upturned, 눈썹 thick_arched · straight_short · low_heavy, 코 aquiline, 입술 cat_mouth · downturned · wide_smile)은 한 안에 하나까지, 두 안 중 하나는 0 ② 덜 뽑힌 인상(`IMP_BAN` — fierce · sassy · mischievous · coquettish · androgynous · mature · rugged · wistful · icy · glamorous · sharp) 금지 ③ 볼(cheeks)은 늘 채움(`CHEEK_OF` 그 얼굴형에 맞는 값) ④ 디자인 아이디어 `worlds.<세계>.idea` · `idea_alt`(`{en, ko}`, 전설 · 상징 하나를 의상 구조에 — 40~240자 · 글자 · 문구 말 없음 · 두 안 다름)를 조립기가 디테일 줄 뒤 「Design idea: …」 로 싣는다(GPT 칸 채우기는 우리 줄을 빼고 제 칸). 고치기는 `tools/city-design.py soften`(인상 → 센 낱말 → 볼 차례, 도시마다 다른 검사가 늘지 않을 때만), `alt` 로 새 2안을 지을 때도 같은 규칙으로 고른다. 랜드마크 1안은 옛 판 그림이 있어도 r2 로 다시 그릴 몫이라 이번에 바꿨다 — r2 그림이 있는 사람은 그대로.
- 날카로운 · 째진 눈매 없이(2026-12-28 사용자 「도시공방에 눈매가 날카롭거나, 째진 인상이 많은데, 이렇게 나온 얼굴들은 다 이상해. 최근 작업한 민주기념탑 판타지 1,2안이 다 그랬어」) — 도시 r2 우리 안은 날카로운 눈매 값이 겹칠수록 덜 뽑혔다(0개 41% · 3개 25% · 5개 0%). r2 그림이 없는 사람과 새 도시는 `EYE_SHARP`(`tools/city-design.py` — 눈 narrow_upturned · fox · monolid_long · sleepy, 눈썹 angled_sharp · low_heavy · thick_arched, 올라간 눈꼬리 up, 작은 눈 small, 무거운 눈꺼풀, 표식 winged_liner · smoky · scar)와 인상 provocative · languid 를 못 쓰고, `look.eyes_open: true` 가 있어야 한다 — 조립기가 얼굴 줄 뒤에 「Eyes: relaxed and naturally open …」(`lib/prompt-spec.js` `EYES_OPEN`) 한 줄을 싣는다(GPT 설계 틀에도). 고치기는 `soften`(⑤), 새 2안은 `alt` 가 같은 값으로 고른다. 그린 사람 지시문은 글자 하나 안 바뀐다(칸이 없다).
- GPT 설계 몫(2026-12-28 — `tools/gpt-deal.cjs` · `data/gpt-deal.json`, 원소 공방과 같은 사본): 주문서가 설계 1 · 2 마다 다른 얼굴 · 머리 · 체형 · 실루엣 · 디테일 · 아이디어 방향을 나눠 준다. 자세한 것은 `docs/IMAGE_AUTOMATION.md` 0-1. 값을 늘리거나 뺄 때는 표만 고치고 `node tests/gpt-deal.cjs`. 코드를 고치면 원소 공방 것도 같이.
- 전경은 옛 판 그대로(사용자 2026-11-30 「전경은 옛 판 그대로 둬」) — 새 판으로 다시 그리지 않는다. 어느 판에든 전경이 있으면 찬 것(`tools/image-claim.cjs` `vistaGap` · `tools/vista-prompt.cjs`), 화면은 새 판에 없으면 옛 판 것을 깐다.
- 사람은 그 나라 사람 — 「도시공방이니까 인종을 각 나라의 사람으로」. 도시 줄 `people: { ko, en }` 을 반드시 채우고(조립기 머리 줄 「an adult <en> woman」), 피부색 · 얼굴은 `look` 이 정한다(인종 낱말이 정하지 않는다).

### 9. 올리기
GitHub 저장소 만들기 · push 는 사용자가 「올려줘」 한 뒤에만. 강제 push 와 남의 작업 지우기는 하지 않는다.

### 10. 폴드 덮개 344×882 터치가 먼저
누르는 자리 44px, 가로 넘침 0, 콘솔 오류 0.

### 11. GPT 세션이 손대면 안 되는 파일
지시문의 글 원본 · 설계표는 Claude 세션만 고친다(사용자 2026-11-30 「gpt는 저번에 텍스트 잘못고쳐서 사고친 이력이 있거든」 → 「GPT 막기 먼저 만들어줘」):
`data/city-design.json` · `data/style.json` 은 파일 통째로, `lib/prompt-spec.js` · `lib/look-spec.js` 는 **세계컷 칸만**(칸 단위 — 2026-11-30 사용자 「응 일상컷 문구는 고칠 수 있게 풀어줘」. 목록은 `tools/guard-check.cjs` PROTECTED · SECTIONED 한 곳).
- 칸 = 맨 위 이름 칸(prompt-spec `  var NAME =` · look-spec `    NAME:`)과 `core:vN` 블록. 지키는 칸은 이름 칸 모두에서 일상컷 칸(SECTIONED `open`)을 뺀 것 — prompt-spec 은 세계 줄(WORLDS · CONCEPT · MOTIF/MARKS/PROP 머리 · OUTPUT · WORLD_POSES · WORLD_TIMES · RULES · NOTES · FILES · VISTA) · 실루엣(`*_SILHOUETTES`) · 의상 디테일(OUTFIT_PARTS · OUTFIT_DETAILS · DETAIL_HEAD · SILHOUETTE_HEAD) · GPT 칸 채우기 주문(WORLD_FREE) · 짧은 판(WORLD_SHORT — beauty · face 줄) · 표정(EXPRESSION_* — 세계 그림도 쓴다) · FACE_DESIGN · core, look-spec 은 이름 칸 모두(VOCAB_EN · PARAM_DEFS … · core). 새 이름 칸은 저절로 지킨다 — 일상컷 칸을 새로 더하면 `open` 에도 적는다.
- **일상컷 칸은 GPT 세션도 고친다** — `CASUAL` · `FREE_DESIGN` · `OUTFIT_FREE` · `CASUAL_FIXED` · 화면비(`ASPECT_*`) · `CROP_EDGE` · `CLOSE_*` · `CASUAL_HAND_WORDS` · `LENS_GUIDES` · 축(`LOCAL_AXES` · `ADVANCED_*` · `ADV_*` · `SCENE_AXIS_GUIDES`) · 내보내기(`root.AtelierSpec`).
- 작성자가 Claude · github-actions[bot] 가 아닌 커밋이 지키는 파일 · 칸을 바꾸면 가드 워크플로(`.github/workflows/guard.yml` — push · 한 시간마다)가 **그 칸만** 그 커밋 앞 글로 되돌려(같은 커밋의 일상컷 칸은 그대로) 「가드: GPT 세션이 바꾼 글 원본을 되돌림 — lib/look-spec.js(VOCAB_EN) (…)」 커밋을 올린다. 뒤 커밋이 같은 칸을 또 고쳐 깔끔히 못 풀면 그 칸은 두고 빨간 표시(Claude 세션이 손으로).
- GPT 세션은 push 전에 `node tools/guard-check.cjs`(base 기본 `origin/main`)로 손댄 지키는 칸이 없는지 본다(바꾼 칸 이름을 적는다). 글이 틀렸으면 고치지 말고 사용자에게 「Claude 세션에 맡겨 달라」고 한다. 고른 안(`look.pick`)은 등록 워크플로가 적는다.
- 일상컷 코드 · 자료(`lib/prompt-city.js` · `tools/casual-plan.cjs` · `data/casual-*.json` · `data/city-life.json` · `data/world-props.json` · 자세 · 갈래 줄)와 그림 등록(`data/img.json`)은 GPT 세션도 고친다.
- 사용자가 손으로 글 원본을 고칠 때는 커밋 메시지에 `[allow-text]` — 가드가 건너뛴다.

### 12. 설계 넓히기 · 1안 대조
새 설계 값 · 칸 · 실루엣 · 체형 · 헤어 · 얼굴 낱말 · 2안 다시 짓기는 스킬 `.claude/skills/design-expand/SKILL.md` 의 차례대로(2026-11-30). 데이터를 만지기 전후로 `node tools/prompt-snapshot.cjs save` 하고 `diff <앞> <뒤> --drawn --variant 1 --expect-none` 이 통과해야 한다(그린 사람 1안 글자 그대로).

## 검사

**검사는 `node tools/check.cjs` 한 줄로, 일 한 묶음이 끝났을 때 한 번만**(2026-12-15 사용자 「검사 비율 줄여줘」). 바꾼 파일(origin/main 과 견줘 커밋한 것 + 아직 안 한 것)에 걸린 검사만 골라 돌리고, 같은 입력으로 이미 통과한 검사는 건너뛴다. 무거운 검사(`tests/check.json` 의 `heavy`)는 바뀐 파일의 짝일 때만 돌고 나머지는 「미룸」 줄에 이름만 찍힌다 — 그 부분을 크게 고쳤을 때만 `--heavy`, 여러 공방의 구조를 바꿨을 때만 `--all`. 무엇이 걸리는지만 보려면 `--list`. 고치는 중간마다 돌리지 않고, 아래 목록을 줄줄이 돌리지 않는다(아래는 「무슨 검사가 있나」 목록이다). 지시문 글 몇 마디만 바꿨으면 검사 없이 바뀐 지시문을 뽑아 본다. 새 검사가 10초를 넘기면 `tests/check.json` 의 `heavy` 에 적는다. `tools/check.cjs` 는 화풍공방 `shared/tools/` 의 사본이라 여기서 고치지 않는다.

```bash
node tests/words.cjs                 # 낱말 표
node tests/patch.cjs                 # 패치 기록 모양
node tests/favorites.cjs             # 즐겨찾기 공용 모듈 = 공방 모음 사본
node tests/casual-tree-v2.cjs        # 일상컷 트리 v2 + 공용 모듈 동일성(원소 공방 사본)
node tests/walk-core.cjs             # 주소 순수 함수
node tests/look-spec.cjs             # 외형 표 = game 표 + 도시 × 세계 어휘
node tests/prompt-city.cjs           # 서울 × 세 세계 × 화풍 지시문(표지 · 금지 낱말 · 설계 미정)
node tests/prompt-vista.cjs          # 전경 지시문(설계된 도시 모두 · 금지 낱말은 Avoid 만 · 옷 낱말 뺌 · 그린 서울 기록 = 조립기) — 뽑기는 node tools/vista-prompt.cjs <도시> [세계]
node tests/prompt-sections.cjs       # 지시문 칸 꼴
node tests/prompt-short-look.cjs     # 짧은 판의 도시 칸
node tests/casual-plan.cjs           # 일상컷 계획기(서울 세 세계 × 씨앗 · 열한 장 · 인물 사건 꼭 한 장 — 294명 모두 고를 인물 사건 · 옛 열 장 묶음 그대로 통과 · 인물 사건 칸만 다시 짜기)
node tests/casual-cosplay.cjs        # 일상컷 코스프레(2026-12-01 — 게임 / 애니 · 만화 번갈아 · 재단 스물넷 무게 · 수위 낮춤 덮는 재단만 · 성인 덮는 재단 en_adult · 상징 소품 줄 · 수영복 버전 물가 · 원천마다 쓴 것 · 옛 기록 = 게임)
node tests/casual-events.cjs         # 일상컷 사건(표 · 도시 사건 · 세계 낱말 · 계획 4 ~ 6장(인물 사건 한 장 + 공통 2 ~ 4 + 자유 설계 종류 한 칸 — 2026-12-03, 다른 칸은 일상의 한 순간) · 자주 쓴 것 줄(공방 안 최근 30장) · 지시문 · 사건 없는 글 = 옛 조립기 · 2026-11-30 거리 섞기(frames · 가까운 사건 한 장 · 섞임) · 코스프레 컷 사건(코스튬 줄 그대로 · not_cosplay) · 상황 컷 순간(not_situ) · 2026-12-01 큰 표정 글 · laughing 없음 · 세계 사건 세계마다 여섯 · 옷 활동 특징 act_* 사건)
node tests/casual-expand.cjs         # 일상컷 확장(2026-11-29 「1~5 다 해줘」 — 네 공방 같은 검사) — 사건 종류 15 · 공통 사건 52 · 틀 20 · 옷 특징 조건 · 새 갈래 여섯 · 얇은 갈래 +5 · 소재 +5 · 핏 +3 · 무늬 축 · 옷 색 열둘 · 도시 사건 도시마다 다섯 → 여덟(개인 사건 늘리기 — 새 줄 도시마다 셋 · 사는 세계 모두에서 고름 · 카드 × 세계 후보 여섯 이상) · 묶음에 꼭 한 장 · 세 세계 다른 도시 사건(2026-11-30)
node tests/image-claim.cjs           # 그림 잠금
node tests/img-shards.cjs            # 그림 저장소 목록 세 곳이 같은지
node tests/globe-math.cjs            # 지구본 순수 함수(좌표 약속 · 앞면 · 조명 안의 도시 · 날짜변경선)
node tests/prompt-snapshot.cjs       # 1안 대조 도구(두 번 찍으면 같음 · 설계표 사본 CITY_DESIGN_FILE 에서 한 사람 값 하나 → 그 사람만 · --drawn --variant 1 --expect-none) — 쓰기는 node tools/prompt-snapshot.cjs save|diff
node tests/guard.cjs                 # 글 원본 가드(임시 git 저장소 — GPT 커밋 되돌림 · Claude · 일상컷 자료 · [allow-text] 그대로 · 다시 돌려도 같음 · 칸 단위: CASUAL 만 → 그대로 · CASUAL + VOCAB_EN → VOCAB_EN 만 · 지운 칸 다시 끼움 · 엉킴 → 빨강)
# 브라우저 (NODE_PATH · ESM_DIR · CHROMIUM_PATH)
node tests/theme.cjs                 # 공간 여섯 · 세계 따라감 · 밝기 기억 · 움직임 끔
node tests/globe-screen.cjs          # 지구본 탭 · 도시 무대 · 한 장(CDN 모듈은 처음 한 번 받아 ESM_DIR 옆 cdn-cache 에)
node tests/vista-screen.cjs          # 도시 무대 전경(배경 · 작은 지도 · 카드 띠 · 흐름 · 움직임 줄이기)
node tests/splash-screen.cjs         # 들어갈 때 로딩 화면(lib/splash.js — ESM_DIR 에 pixi.js@8.19.0 사본도): 처음 한 번 · 2초 안에 걷힘 · 건너뛰기 · 움직임 줄이기 · 전경 없음 · PixiJS 막힘 · 느린 그림 · 깊은 주소
node tests/dex-screen.cjs            # 전체 도감(여섯 판 · 가짜 등록부로 그림 · 새 그림 점, 날짜는 ?today= · 랜드마크 줄 · 보기 셋 · 뒤로 그대로)
node tests/screen.cjs                # 화풍 비교 · 생성기 도시 판 · 세계 그림 걸음 · 일상컷 걸음
node tests/prompt-pack-screen.cjs    # 서울 세계 그림 셋 + 일상 열한 장 묶음(폰 344×882 · 일상 번호 고르개 1 ~ 11)
# 파이썬 (python -I -X utf8)
python -I -X utf8 tools/city-design.py check     # 설계표 검사기(우리 2안 — 1안과 다름 · 어느 짝이든 다른 사람 · 고른 안 꼴도 · 가르마 · 머리 길이 맞음)
python -I -X utf8 tools/city-design.py detail    # 의상 디테일 1안(그림이 하나도 없는 사람 가운데 outfit_detail 없는 사람 — 2026-11-29)
python -I -X utf8 tools/city-design.py alt --redo   # 2안 다시 짓기(받을 사람의 2안을 다 빼고 새 목록으로 — 고른 안이 2인 사람은 건너뜀)
python -I -X utf8 tools/city-design.py alt       # 우리 2안 짓기(그림 없는 사람 — 기본 화풍 새 판에 그림 없는, 옛 판에서 그린 사람도 — 중 2안 없는 사람만 · 1안은 안 건드린다) — alt <카드> [<세계>] 는 그 사람에게(새 판에서 그린 사람은 부탁할 때만)
python -I -X utf8 tools/city-design.py picks [--check] [--repos img-repo,img-repo-2,img-repo-3]   # 그림 저장소 기록(generation.design)에서 고른 안 맞추기 — 그림 등록 워크플로 「고른 안」 단계가 돈다(GPT 세션은 설계표를 손대지 않는다)
python -I -X utf8 tools/city-design.py pick <카드> <세계> <1|2>   # 손으로 고른 안 적기(사람이 지켜보는 세션)
python -I -X utf8 tools/city-design.py ages [--rebalance]   # 나이 몫(2026-12-06 — 무리마다 열아홉 · 동안 · 20대 초 · 중반 25%씩): 기본은 빈 칸 · 표 밖 나이(새 사람)만, --rebalance 는 모두(그린 사람도) — 다시 돌리면 바뀜 0
python -I -X utf8 tools/city-design.py chest     # 세계컷 가슴 재단(2026-12-09) — 칸이 빈 1안(그림 하나도 없는 사람) · 2안(고른 안이 2 아닌 사람)만, 다시 돌리면 바뀜 0
python -I -X utf8 tools/city-design.py soften    # r2 그림 없는 사람 다듬기(2026-12-10) — 덜 뽑힌 인상 · 센 얼굴 낱말(한 안 하나, 한 안은 0) · 볼 채움. 디자인 아이디어(idea · idea_alt)는 손으로
python -I -X utf8 tools/city-design.py hair [<카드> [<세계>]] [--only2]   # 가르마 · 머리 길이 채우기(그림 없는 사람 1안 · 2안의 빈 칸만 — 옛 판에서 그린 사람은 2안만, 카드를 주면 그 사람에게, 그린 사람은 부탁할 때만 · --only2 면 2안만)
python -I -X utf8 tests/city-design.py           # 검사기 자체의 검사
python -I -X utf8 tests/style-compare.py         # 화풍 비교 묶음
python -I -X utf8 tests/register-images.py       # 그림 등록기
python -I -X utf8 tests/make-thumbs.py           # 썸네일 만들기
node tests/casual-tree.cjs · python -I -X utf8 tests/casual-tree.py   # 공용 트리 v1
```

건너뛰는 검사는 지금 없다(`tests/favorites.cjs` 만 옆에 공방 모음 저장소가 없으면 견주기를 건너뛴다) — 되살린 내력은 `docs/PORT_NOTES.md` 표에. 브라우저 검사는 `NODE_PATH`(playwright) · `ESM_DIR`(preact 가 든 node_modules) · `CHROMIUM_PATH` 가 필요하다.
