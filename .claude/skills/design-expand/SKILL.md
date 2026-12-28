---
name: design-expand
description: 도시 공방 세계컷 설계를 넓힐 때 쓴다 — 새 설계 값 · 새 설계 칸 · 실루엣 · 의상 디테일 · 체형 · 헤어 · 얼굴 낱말을 더하거나 2안을 다시 지을 때. 「새 값 넣어줘」, 「실루엣 늘려줘」, 「체형 · 헤어 더」, 「설계 칸 추가」, 「2안 다시」, 「의상 디테일 늘려줘」, 「얼굴 낱말 더」, 「core 새 판」 같은 말이 오면 이 차례대로 한다.
---

# 설계 넓히기 — 도시 공방(city-atelier)

2026-11-29 ~ 30 커밋(외형 문구 core v9 `3a43385` · 우리 2안 `824c2d0` · 가르마 · 머리 길이 v10 `dd1843f` · 기본 화풍 새 판 `03d9057` · 세계컷 확장 v11 `35e125b`)에서 실제로 밟은 차례. 규칙 원문은 `AGENTS.md` 8절 — 여기는 차례와 함정만.

**그린 사람** 두 가지 — 1안 잠금 = 화풍 아무거나 그림 있음(`drawn_set(any_edition=True)` · 지금 222명), 2안 잠금 = 기본 화풍 새 판 `kr_drawn_rim_dewy_r2` 에 그림 있음(`drawn_set()` · 지금 0명). 사람 = 카드(도시 · 랜드마크) × 세계, 모두 294명.

## 0. 먼저
- `git pull --rebase origin main` — GPT 세션 · 등록 워크플로가 수시로 push 한다(`data/img.json` · `look.pick` 이 바뀌면 그린 사람 · 고른 안이 바뀐다).
- 커밋은 꼭 Claude 이름으로(7절). 다른 이름으로 글 원본(세계컷 칸 — 칸 단위)을 고치면 가드 워크플로가 그 칸을 되돌린다(`tools/guard-check.cjs`). prompt-spec 에 새 **일상컷** 칸을 더하면 `SECTIONED` `open` 에도 적는다(새 이름 칸은 저절로 지킨다).

## 1. 공용 낱말이면 core 먼저(얼굴 · 체형 · 헤어 · FACE_DESIGN 칸)
`VOCAB_EN` · `FACE_DESIGN` · `EXPRESSION_DETAIL` 은 화풍공방 core 가 원본이다. 이 공방만 쓰는 값(실루엣 · 의상 디테일 · 머리 갈래)은 2절로.
1. `../style-atelier/core/v<N+1>/vocab.json` 새 판(옛 판은 얼린다 — 고치지 않는다), `core/README.md` 판 표에 한 줄, `node tests/core.cjs`(화풍공방).
2. 이 공방 표에 열쇠 더하기 — core 블록은 **이미 있는 열쇠만 덮는다**:
   - `VOCAB_EN` 은 `tools/port-look-spec.cjs` 의 `EXTRA`(core 글 그대로)에 더하고 `node tools/port-look-spec.cjs` → `lib/look-spec.js` 를 다시 씀(core 블록이 빠지니 아래 sync 를 반드시)
   - `FACE_DESIGN` 칸 · `param` 은 `lib/prompt-spec.js`
3. `node ../style-atelier/core/sync.cjs ../city-atelier` → `node ../style-atelier/core/sync.cjs ../city-atelier --check`.
4. core 커밋은 일곱 공방이 다 옮긴 뒤에만: sam · element · city · pkm · game · book · myth(`style-atelier/tests/core.cjs` 의 목록).

## 2. 이 공방 표 · 한국어 이름 · 고르는 도구 · 검사기
| 무엇 | 파일 · 자리 |
|---|---|
| 실루엣 | `lib/prompt-spec.js` `FANTASY_ / STEAMPUNK_ / CYBERPUNK_SILHOUETTES`(지금 세계마다 38 — 2026-12-07 열하나 더함). 새 실루엣을 2안에 고르게 나누기는 `python -I -X utf8 tools/city-design.py sils [--dry]`(그림 없는 2안 · 고른 그림이 2안 아닌 사람만, 1안은 `SIL_1AN` 손으로 고른 것만) |
| 2안 색 구성 | `lib/prompt-spec.js` `PALETTE_ALT`(명도 넷 · 금속 열넷 · near · none), 설계표 `worlds.<세계>.palette_alt`, 조립 `lib/prompt-city.js` `paletteText` 하나. 짓기 `python -I -X utf8 tools/city-design.py palette [--redo]`(고른 그림이 2안인 사람 빼고), 검사 `pal_errors` — 덧색은 2안 주색 · 둘째 색 · 금속 · 1안 덧색(끝 with 마디)과 다른 색 갈래(`PAL_HUES`) |
| 의상 디테일 | `lib/prompt-spec.js` `OUTFIT_PARTS`(부위 8) · `OUTFIT_DETAILS`(세계마다 48 — `not_with` 실루엣 · `skin` 은 노출 bold 만) |
| 머리 갈래(GPT 주문) | `lib/prompt-spec.js` `WORLD_FREE.hairFamilies` — 새 헤어스타일을 갈래 `keys` 에 |
| 지시문 줄 · GPT 칸 글 | `lib/prompt-spec.js` `WORLD_SHORT` · `WORLD_FREE.fill` · 칸 꼴, 조립은 `lib/prompt-city.js`(`variantBody` · `hairPhrase` · `detailsOf`) |
| 한국어 이름 | 설계표 글 `card_ko`(`look_alt`)는 `tools/city-design.py` `BODY_KO` · `HAIR_FAM_KO` · `COLOR_KO`, 화면 말은 `lib/words.js`(`node tests/words.cjs`), 부위 · 디테일 `ko` 는 표 안 |
| 고르는 규칙 | `tools/city-design.py` — 2안 `_alt_one`(어휘 전체 · 해시) · `pick_details` · `DETAIL_USE` · `HAIR_USE`(적게 쓰인 값 먼저) · `LENGTH_FIT`(길이 낱말 없는 헤어스타일에 맞는 길이) · `PARTING_BANGS` · `PARTING_HAIR` · `CLASH` · `REFINE` |
| 검사기 | `tools/city-design.py` `check`(`DIFFER` · `FACE_DIFF_MIN` · `alt_errors` · `hair_errors` · `detail_errors`) → `python -I -X utf8 tools/city-design.py check`, 검사기의 검사 `python -I -X utf8 tests/city-design.py` |
| 생성기 설계 줄 | `lib/studio.js`(설계 단계 · 안 고르개) |

새 칸이면 검사기 · 조립기 · GPT 칸 채우기(`[XXX: …]` 칸 · `tools/world-fill-check.cjs`) · 생성기 · 검사를 한 커밋에.

## 3. 데이터 만지기 전에 찍기
```bash
node tools/prompt-snapshot.cjs save <scratchpad>/before.json            # 전부 약 63초(일상컷이 대부분)
node tools/prompt-snapshot.cjs save <scratchpad>/before.json --kinds world,gpt   # 세계컷 · 설계만이면 약 3초
```
표(2절)만 고친 뒤에도 한 번 찍어 둔다 — 표 글만 바꿨는데 그린 사람 1안이 바뀌면 거기서 멈춘다.

## 4. 데이터 — 누가 바뀌어도 되나
- **1안**은 그림이 하나도 없는 사람만(화풍 아무거나 — 옛 판에서 그린 222명 1안은 글자 그대로).
- **2안**은 새 판에 그림 없는 사람 모두(지금 294명) — 고른 안이 2(`look.pick`)인 사람은 `--redo` 가 건너뛴다.
- 명령(모두 `python -I -X utf8 tools/city-design.py …`):
  - `alt` — 2안 없는 사람에게 2안 · `alt --redo` — 받을 사람 2안을 다 빼고 새 목록으로 다시 · `alt <카드> [<세계>]` — 그 사람(새 판에서 그린 사람은 사용자가 부탁할 때만)
  - `detail [<카드> [<세계>]]` — 1안 의상 디테일(그림 하나도 없는 사람 가운데 빈 사람)
  - `hair [<카드> [<세계>]] [--only2]` — 가르마 · 머리 길이 빈 칸(옛 판에서 그린 사람은 2안만)
  - `reface` — 그림 없는 사람 1안 얼굴 다듬기(`REFINE`)
  - `pick <카드> <세계> <1|2>` — 손으로 고른 안(보통은 등록 워크플로의 `picks` 가 적는다)
- 끝나면 `check` 통과까지.

## 5. 1안 지키기
```bash
node tools/prompt-snapshot.cjs save <scratchpad>/after.json [같은 --kinds]
node tools/prompt-snapshot.cjs diff <scratchpad>/before.json <scratchpad>/after.json --drawn --variant 1 --expect-none
node tools/prompt-snapshot.cjs diff … --undrawn --show 40     # 바뀐 쪽 셈 · 사람 목록 — 바꾸려던 사람만인지
```
- `--drawn --variant 1 --expect-none` 이 1 로 끝나면 되돌리고 원인을 찾는다(빈 칸이 글을 더하지 않게 · 새 줄은 값이 있을 때만 — `hairPhrase` · 「Costume details:」 줄처럼).
- 사용자가 그린 사람 1안 바뀜을 허락했으면 그 범위만 거른다: `--kind world --style <화풍>` 또는 바뀐 사람만 셈에서 확인하고 그 밖은 `--expect-none` 으로.
- `gpt`(안 `g`) 는 1안 · 2안 값을 다 빼는 목록이라 2안을 다시 지으면 그린 사람도 바뀐다 — 정상. `vista` 는 「전경은 옛 판 그대로」라 바뀌면 안 된다.

## 6. 검사 — 바꾼 만큼만(CLAUDE.md)
| 바꾼 것 | 검사 |
|---|---|
| 지시문 글 몇 마디 | 없음 — 바뀐 지시문을 뽑아 새 글이 들어갔는지(`node tools/prompt-pack.cjs init/build` 한 카드 또는 diff 의 사람 하나) |
| core 낱말 | 화풍공방 `node tests/core.cjs` |
| 설계표 데이터 | `python -I -X utf8 tools/city-design.py check` |
| `tools/city-design.py` | 위 + `python -I -X utf8 tests/city-design.py` |
| `lib/look-spec.js` 어휘 | `node tests/look-spec.cjs` |
| 조립 코드(`lib/prompt-city.js` · 칸 · 줄) | `node tests/prompt-city.cjs` · `prompt-sections.cjs` · `prompt-short-look.cjs` · (전경이면) `prompt-vista.cjs` |
| GPT 칸 채우기 | `node tests/prompt-city.cjs`(칸 채우기 검사 들어 있음) |
| 화면 말 · 생성기 | `node tests/words.cjs` · 브라우저 `node tests/screen.cjs`(`NODE_PATH` · `ESM_DIR` · `CHROMIUM_PATH`) |
| 도시 무대 · 도감 | `node tests/globe-screen.cjs` · `node tests/dex-screen.cjs` |
여러 공방 구조를 크게 바꿀 때만 `tests/*.cjs` 전부. 하나씩 차례로 돌린다.

## 7. 마무리
- `?v=` — html 이 읽는 JS 를 고쳤으면 `prompt.html` · `index.html` · `styles.html` 의 그 링크를 같은 새 꼬리표로(예 `?v=worldx`). 데이터 JSON 은 없다.
- `docs/PATCH.md` 맨 위 `## <날짜> · claude · <무엇>` + 파일마다 `- 파일 — 무엇`(사용자 말 따옴표로) → `node tests/patch.cjs`.
- `AGENTS.md` 8절에 한 줄(무엇 · 사용자 말 · 몇 명 · 명령), 그림 쪽이 바뀌면 `IMAGE_RULES.md` · `docs/IMAGE_AUTOMATION.md` 도.
- 커밋: `git -c user.name=Claude -c user.email=noreply@anthropic.com commit` — 한국어 메시지, 빈 줄 뒤 그 세션의 `Co-Authored-By:` · `Claude-Session:` 두 줄.
- `git pull --rebase origin main`(작업 트리가 더러우면 `--autostash`) — `docs/PATCH.md` 충돌은 두 칸 다 살려 새것을 위로, `GIT_EDITOR=true git rebase --continue`. 그리고 `git push origin HEAD:main`. 강제 push 는 하지 않는다.

## 함정(오늘 밟은 것)

- (2026-12-10) 새 도시 · 새 랜드마크는 `check` 의 다듬기 규칙(AGENTS 8절 — 센 얼굴 낱말 · 덜 뽑힌 인상 · 볼 · 디자인 아이디어)도 통과해야 한다. 얼굴을 다 지은 뒤 `soften` 을 한 번 돌리고, `idea` · `idea_alt` 는 손으로 쓴다. 1안 볼을 채울 때 2안에 그 칸이 없으면 2안이 1안 값을 물려받아 「같다」 로 걸린다 — `face_put` 이 2안에 '' 를 먼저 둔다. 얼굴형이 여섯뿐이라 한 카드에 long · square_soft 둘이 꼭 들어가니, 그 안의 다른 센 낱말을 먼저 덜어야 한다.
- (2026-12-28) 새 눈 · 눈썹 · 표식 낱말이 날카롭거나 눈을 가늘게 하면 `EYE_SHARP`(`tools/city-design.py`)와 `data/gpt-deal.json` `no` 에도 적는다 — 새 얼굴 값 · 실루엣은 GPT 설계 몫에 저절로 든다(`node tests/gpt-deal.cjs`).
- **한 도시 안 세 세계는 다른 사람** — `DIFFER`(머리색 · 체형 · 얼굴형 · 헤어스타일)가 세 세계 어느 짝이든 달라야 하고 얼굴 다섯 칸 중 셋 이상(`FACE_DIFF_MIN`) 달라야 한다. 2안도 1안 · 다른 세계 1안 · 2안 모두와. 랜드마크 얼굴은 어느 짝이든.
- **낱말 상한** — 세계 그림 지시문 1150(`WORD_CAP` · `tests/prompt-sections.cjs` 1안), 2안은 `tests/prompt-city.cjs` 가 1152 아래. `alt` · `detail` 은 넘으면 다음 씨앗 · 다음 짝(하노이 스팀펑크가 걸렸다). 새 줄을 넣으면 가장 긴 사람부터 센다.
- **NO_FACE** — 얼굴형 `baby_face` 는 이 공방에서 안 쓴다(2026-12-01 — core 어휘엔 남음). 새 고르는 규칙 · GPT 목록(`FACE_NO`)에도 빼고, 무거운 눈꺼풀은 눈 작게 하는 값과 둘 이상 겹치지 않게(`lids_stack` · `LIDS_MAX`).
- **눈 색 노랑 12%까지**(2026-12-02) — 새 설계에 호박 · 꿀 · 헤이즐을 갈색 대신 쓰지 않는다(갈색은 `BROWN_EYES` 다섯). 노랑은 why 에 까닭이 있을 때만 · `EYE_KEEP` 에 적는다. `check` 가 몫을 보고, 넘치면 `tools/city-design.py eyes`(그린 1안까지는 사용자가 부탁할 때만 `--drawn` — 눈 색 칸만). `lib/look-spec.js` 는 `port-look-spec.cjs` 를 다시 돌리지 말고(game 표와 갈라짐) 손으로 줄을 더한다.
- **머리 · 눈 색 갈래 고루**(2026-12-12) — 새 색 열쇠는 `tools/city-design.py` `HAIR_FAMILY` · `EYE_FAMILY` 에 갈래를 적는다(안 적으면 check 오류). 그림 없는 자리는 1안 · 2안 다른 갈래 · 한 카드 여섯 자리에 같은 갈래 둘까지(갈색 눈 · 검은 머리 빼고). 몫은 `tools/city-design.py colors` 로 세고, 넘치면 `colors --make`(그림 없는 자리만 · 머리는 2안만).
- **각진 얼굴 + 아이 같은 값**(2026-12-02) — 각진 얼굴형(square_soft · long · diamond)에 아이 같은 값(귀여운 · 수줍은 인상 · 둥근 큰 눈 · 단추 코 · 홍조 · petite 체형 · 애교살) 셋 이상, 아무 얼굴형에 넷 이상은 안 된다(`child_clash` — check 오류). 새 고르는 규칙도 `child_clash` 로 거르고, 있는 겹침은 `tools/city-design.py child`(새 판에서 그린 2안까지는 사용자가 부탁할 때만 `--drawn` — 겹침 칸만, 그림은 그대로 · 다음에 다시 그릴 때 새 설계, 2026-12-02 「설계만 고쳐줘」). 지금 겹침 0(그린 설계 알림도).
- **반실사 얼굴 낱말**(2026-12-01 부산 스팀펑크 1안이 볼 통통한 앳된 얼굴로 나옴 → 「응 고쳐서 다시 그려줘」 → 「이정도로 해줘」) — `lib/prompt-city.js` `var T = root.AtelierSpec;` 바로 뒤, core 블록 뒤에 **이 공방(과 sam)만** 덮는다: `VOCAB_EN.face_shape.round` = 「softly rounded adult face with gentle cheekbones and a defined chin」, `FACE_DESIGN.age.early_20s` = 「AGE: early twenties — an adult face; no facial lines.」(2026-12-06 `nineteen` · `baby_faced` 도 짧은 성인 꼴로 — 나이 몫은 `tools/city-design.py ages`, AGENTS.md 8절), `faceItems` 는 얼굴형 round 면 홍조(`blush`)를 뺀다. core 로 옮기지 않는다(원소 · 포켓몬은 core 글 그대로 — baby_face 도 쓴다). 낱말 상한이 빠듯했다(`tests/prompt-sections.cjs` 1150) — 둥근 얼굴 글을 늘리지 않는다.
- **NO_FRECKLES** — 한국 · 일본 · 중국 · 태국 · 대만 · 베트남 · 인도 사람에겐 주근깨 · 해 탄 볼(`sun_kissed`) 없음(`reface` · 검사기).
- **전경은 옛 판 그대로**(사용자 2026-11-30) — 새 판 전경 빈 자리를 내지 않는다(`vistaGap` · `tools/vista-prompt.cjs`). 설계를 넓혀도 전경 지시문은 안 바뀌어야 한다.
- **빈 칸은 글을 안 더한다** — 새 칸은 값이 있을 때만 줄 · 토막을 붙여 그린 사람 1안이 글자 그대로(가르마 · 길이 · 의상 디테일 모두 이 꼴).
- **헤어** — 길이는 헤어스타일 글에 길이 낱말이 없는 것만(`LENGTH_FIT`, 올림머리 · 번은 길이 없음), 가르마는 드러난 앞머리(none · side_swept · one_eye)와 `PARTING_HAIR` 만(올백은 가르마 없음). 길이 낱말 없는 새 열쇠는 `check` 가 알린다. 새 헤어스타일은 `LENGTH_FIT` · `PARTING_HAIR` · `hairFamilies` 셋 다 확인.
- **의상 디테일** — 부위가 다른 둘, 실루엣과 부딪침(`not_with`) · 세계 금지 낱말(`banned_en`) 없이, 2안은 1안과 안 겹치게, 살 드러내는 것은 하나까지.
- **2안 다시 짓기 전에** 고른 안을 확인 — `look.pick` 이 2인 사람(`--redo` 가 건너뜀)이 생겼는지 `git pull` 뒤에.
- **새 기본 화풍 판** — 옛 판 줄을 글자 하나 안 바꾸고 옮기고 열쇠만 새로(`data/style.json`), 옛 판 그림 · 이름은 지우지 않는다. 「그린 사람」 셈이 새 판 기준으로 바뀐다.
- **GPT 세션은 설계표 · 세계컷 글 원본을 손대지 않는다**(일상컷 칸은 고친다) — 고른 안은 등록 워크플로(`picks`), 글을 고쳐야 하면 Claude 세션이 한다(`AGENTS.md` 「GPT 세션이 손대면 안 되는 파일」).

## 어두운 피부 입술

어두운 피부엔 도톰한 입술 · 붉은 립 없음(2026-12-07 사용자 「어두운톤 계열 피부일때는 도톰한입술과 붉은 립스틱 느낌은 안하는게 좋을거 같아 … 다른 곳도 마찬가지」): 피부 `bronze` · `deep_brown` 이면 입술은 `full_wide` · `heart_full` · `plush_pout` · `m_lip` 말고, 표시(mark)는 `red_lip` · `dark_lip` 말고. 1안 · 2안 모두 — 새 값 · 2안을 지을 때도 지킨다. 규칙은 `tools/city-design.py` 의 `DARK_SKIN` · `DARK_NO_LIPS` · `DARK_NO_MARK`, 검사기가 막는다.
