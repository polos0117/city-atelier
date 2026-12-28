/* 프롬프트 표 — 생성기가 쓰는 영어 문장과 선택지는 전부 여기 있다. 함수는 없다(tests/words.cjs 가 본다).
   조립은 lib/prompt-city.js 가 한다. 도시 · 세계마다 다른 글(세계 글 · 장면 · 외형 · motif · hold · 세계 표지 · 옷 말투)은 data/city-design.json, 화풍 문장은 data/style.json 의 판에서 온다.
   원소 공방(element-atelier)에서 옮겼다(2026-11-19, 계획 Task 3). 원소의 나라 › 가문 › 주민 세 층은 걷어 내고 도시 한 층 — 세계 그림 뼈대:
     CONCEPT(도시 그 자체의 의인화) → CITY MOTIF(도시 상징을 그 세계 식으로 실은 옷 · 장신구 + 상징 색) → WORLD MARKS(세계 표지 — 장르 이름이 아니라 사람에게 싣는 낱말)
     → 외형(AGE · SILHOUETTE · FACE) → WORLD(그 세계의 그 도시 — 배경은 거든다 + 세계 옷 말투 + 빛) → SETTING(장면) → PROP(손에 드는 것) → STYLE → EXPOSURE → OUTPUT · BODY · ONE FIGURE ONLY · ANATOMY.
   주인공은 사람, 배경은 거든다(설계 3절). 현대 세계는 없다(일상컷이 맡는다 — Task 4). */
(function (root) {
  'use strict';

  /* 세계 셋 — 열쇠는 설계표 vocab.worlds 와 같다(fantasy · steampunk · cyberpunk — 원소의 mecha 는 없다). ko 는 화면, en 은 칸 꼴 3칸 머리.
     head 는 세계 줄의 머리 — 장르 이름을 싣지 않는다(설계 3절: 장르 이름 위주라 모델이 무난한 중간값을 그렸다). 옷 뼈대 · 노출 단계는 설계표 vocab.wear.<세계>,
     여기는 빛(LIGHT)과 머리카락(HAIR)만 — 판타지 웅장 · 화려 / 스팀펑크 증기 · 그을음 · 땀 / 사이버펑크 네온 */
  var WORLDS = [
    { key: 'fantasy', ko: '판타지', en: 'FANTASY',
      head: 'WORLD (her city in this world, behind her — it supports her, she is the subject): ',
      tail: 'LIGHT: radiant daylight or the world\'s own magical glow, catching the gold thread and jewels on her, unless TIME & WEATHER says otherwise.' },
    { key: 'steampunk', ko: '스팀펑크', en: 'STEAMPUNK',
      head: 'WORLD (her city in this world, behind her — it supports her, she is the subject): ',
      tail: 'LIGHT: warm golden daylight or soft gaslight through drifting white steam, glinting on polished brass, glass and her skin, unless TIME & WEATHER says otherwise. HAIR: her hair is worn exactly as SILHOUETTE says — loose, long or cut as named; do not pin it up into a bun or tuck it under goggles or a hat unless SILHOUETTE says an updo.' },
    { key: 'cyberpunk', ko: '사이버펑크', en: 'CYBERPUNK',
      head: 'WORLD (her city in this world, behind her — it supports her, she is the subject): ',
      tail: 'LIGHT: night lit by magenta and cyan neon, sign light reflected on her face, skin and coat, glowing implants and tattoo lines, unless TIME & WEATHER says otherwise.' }
  ];

  /* 도시 한 층의 CONCEPT 한 문장과 줄 머리. {city_en} 은 설계표에서 */
  var CONCEPT = 'CONCEPT: the personification of the city of {city_en} — one woman who IS {city_en} as it stands in this world. She is the subject of the picture; her costume, body, props and light carry the city\'s symbols and this world\'s marks, and the city behind her only supports her.';
  /* 랜드마크 카드의 머리 줄 — 뒤 문장은 CONCEPT 그대로 */
  var CONCEPT_LANDMARK = 'CONCEPT: the personification of {landmark_en}, a landmark of the city of {city_en} — one woman who IS {landmark_en} as it stands in this world.' + CONCEPT.slice(CONCEPT.indexOf(' She is the subject'));
  var MOTIF_HEAD = 'CITY MOTIF of {city_en}, worn on her: ';
  var MARKS_HEAD = 'WORLD MARKS, carried on her clothes, body, props and light: ';
  var PROP_HEAD = 'PROP: in one hand she holds ';
  var PALETTE_HEAD = 'Palette: ';
  var ACCENT_TAIL = ' — one of these as her accent colour';
  /* 우리 2안 색 구성(2026-12-07 사용자 「세계컷 설계 1,2 안의 색상 구성을 다르게 해줘. 삼국공방처럼」 → 「같은 계열 안에서 바꾸기」 — 삼국 공방 PALETTE 의 계열 · shade · 금속 · 덧색 꼴을 도시 꼴로).
     1안은 그대로 「Palette: <도시 · 세계 palette> — one of these as her accent colour.」(글자 하나 안 바뀐다). 2안은 같은 palette(세계 palette > 랜드마크는 부모 세계 palette > 도시 palette)의 색을 다시 짠다:
     주색(lead — 1안 첫 색과 다른 그 palette 의 색) · 나머지(rest — 그 palette 의 남은 색, 차례 그대로) · 금속(metal — 1안 palette 금속의 가까운 다른 금속, 없으면 그 세계 금속) ·
     덧색(accent — 그 palette 의 다른 색 하나) · 명도(value) · 「only …」 처럼 자리를 정한 말(keep — 1안 글 그대로). 설계표 worlds.<세계>.palette_alt = { lead, rest, metal, accent, value, keep, why },
     고르기 · 검사는 tools/city-design.py palette · check(같은 palette 를 쓰는 사람끼리 (주색 · 명도 · 금속 · 덧색) 짝 겹침 없음), 글은 lib/prompt-city.js paletteText 한 곳 */
  var PALETTE_ALT = {
    tpl: 'mainly {lead}{rest}; {metal} trim and a touch of {accent}{keep} — {value}',
    values: [
      { key: 'deep', ko: '짙은 톤', en: 'deep tones' }, { key: 'light', ko: '밝은 톤', en: 'light tones' },
      { key: 'contrast', ko: '강한 명암', en: 'high contrast' }, { key: 'muted', ko: '차분한 톤', en: 'muted tones' }
    ],
    metals: [
      { key: 'gold', ko: '금', en: 'gold' }, { key: 'antique_gold', ko: '옛 금', en: 'antique gold' }, { key: 'pale_gold', ko: '옅은 금', en: 'pale gold' },
      { key: 'rose_gold', ko: '로즈골드', en: 'rose gold' }, { key: 'white_gold', ko: '화이트골드', en: 'white gold' }, { key: 'silver', ko: '은', en: 'silver' },
      { key: 'platinum', ko: '백금', en: 'platinum' }, { key: 'pewter', ko: '백랍', en: 'pewter' }, { key: 'bronze', ko: '청동', en: 'bronze' },
      { key: 'copper', ko: '구리', en: 'copper' }, { key: 'brass', ko: '놋쇠', en: 'brass' }, { key: 'gunmetal', ko: '건메탈', en: 'gunmetal' },
      { key: 'chrome', ko: '크롬', en: 'chrome' }, { key: 'titanium', ko: '티타늄', en: 'titanium' }
    ],
    /* 1안 palette 금속 갈래 → 2안이 고르는 가까운 금속(같은 열쇠는 안 고른다). 1안 palette 에 금속이 없으면 none(그 세계), 그 세계 기본 금속(implied)은 뺀다 */
    near: {
      gold: ['antique_gold', 'pale_gold', 'rose_gold', 'white_gold', 'bronze'], silver: ['platinum', 'white_gold', 'pewter', 'pale_gold'],
      brass: ['copper', 'bronze', 'antique_gold', 'rose_gold'], bronze: ['copper', 'antique_gold', 'brass', 'rose_gold'],
      copper: ['rose_gold', 'bronze', 'brass', 'antique_gold'], chrome: ['gunmetal', 'titanium', 'platinum', 'rose_gold']
    },
    none: { fantasy: ['gold', 'silver', 'antique_gold', 'rose_gold', 'pale_gold', 'platinum'], steampunk: ['copper', 'bronze', 'antique_gold', 'gunmetal'], cyberpunk: ['chrome', 'gunmetal', 'titanium', 'rose_gold', 'platinum'] },
    implied: { steampunk: 'brass', cyberpunk: 'chrome' }
  };
  /* 세계컷 가슴 재단(2026-12-09 사용자 「세계컷, 일상컷 공통 의상중에 언더붑이나 사이드붑의상도 있음 좋겠는데」 → 「모든 공방」 — 공방 공통 규칙, 영어 글은 그대로) —
     설계표 worlds.<세계>.chest(1안) · chest_alt(2안) = cleavage(비우면 이것 — 노출 글 그대로) · underboob · sideboob. 조립은 lib/prompt-city.js exposureLine 이 chestCut 으로
     노출 글에서 「(natural )cleavage」 가 든 첫 마디(, ; — 경계)만 바꾼다(꼬리는 살림). 짧은 글(같은 날 공방 공통 고침 — 긴 글은 낱말 상한을 넘겼다). 나누기 · 검사 tools/city-design.py chest · check */
  var CHEST = {
    underboob: { ko: '언더붑', en: 'the top cut short at the underbust, the soft lower curve of her bust showing beneath its edge, no cleavage line', window: 'an underbust opening, the lower curve of her bust showing below the plate edge, no cleavage line' },
    sideboob:  { ko: '사이드붑', en: 'the top open at both sides from the underarm, showing the side curve of her bust, no cleavage line', window: 'side openings from the underarm, the side curve of her bust showing, no cleavage line' }
  };
  var CHEST_KEYS = ['cleavage', 'underboob', 'sideboob'];

  /* 출력 — 세로 2:3 카드 한 장. 일상컷은 트리가 붙을 때 더한다 */
  var OUTPUT = 'OUTPUT: one character image that works as card art. Vertical 2:3 frame, full body with head and feet inside the frame with clear margins, face turned toward the camera (front or three-quarter). {pose} the environment may be rich while her design stays fully readable.';
  /* 세계 그림의 자세 — 비우면 카드 자세. 셋을 나란히 견주는 자리라 프레이밍·카메라는 그대로(전신·정면 또는 3/4) */
  var POSE_DEFAULT = 'Standing, card-ready pose;';
  var WORLD_POSES = [
    { key: 'stand_3q', ko: '3/4 로 서서', en: 'Standing turned three-quarters toward the camera, weight on one leg, one hand resting at her side or hip;' },
    { key: 'stride', ko: '걸어 나오며', en: 'Mid-stride toward the camera, one foot forward, cloth and hair in motion;' },
    { key: 'sit_throne', ko: '앉아서(자리·계단)', en: 'Seated on a throne, step or edge that belongs to the world, upright, knees together or crossed, both feet visible;' },
    { key: 'kneel', ko: '한쪽 무릎', en: 'Down on one knee, the other foot planted, torso upright and facing the camera;' },
    { key: 'lean', ko: '기대서', en: 'Leaning back against a structure of the world (gate, rail, tank, pillar), arms relaxed;' },
    { key: 'arms_cross', ko: '팔짱', en: 'Standing square to the camera with arms crossed, chin level;' },
    { key: 'hand_heart', ko: '가슴에 손', en: 'Standing with one hand laid over her heart, the other at her side, a quiet ceremonial bearing;' }
  ];
  var WORLD_TIMES = [
    { key: 'dawn', ko: '새벽', en: 'TIME & WEATHER: first light of dawn — cool blue shadows, a thin warm line on the horizon.' },
    { key: 'day', ko: '한낮', en: 'TIME & WEATHER: clear daylight, crisp shadows.' },
    { key: 'golden', ko: '석양', en: 'TIME & WEATHER: golden hour — long warm light, deep orange sky.' },
    { key: 'night', ko: '밤', en: 'TIME & WEATHER: night — the scene lit by its own fires, lamps or glow, a dark sky above.' },
    { key: 'storm', ko: '폭풍', en: 'TIME & WEATHER: an approaching storm — heavy clouds, wind in cloth and hair, a flash of distant lightning.' },
    { key: 'snow', ko: '눈', en: 'TIME & WEATHER: falling snow, soft diffused light, snow on edges and shoulders.' },
    { key: 'fog', ko: '안개', en: 'TIME & WEATHER: thick fog — the far structures fade to silhouettes, near light glows in the mist.' }
  ];
  var SCENE_HEAD = 'SETTING (this card): ';   /* 장면 글은 전치사(inside·before·on·at)나 명사로 시작한다 — 머리말은 콜론까지만 */
  var EXPR_HEAD = 'EXPRESSION: ';
  var BODY_LINE = 'BODY: a normal human body — one head, two arms and two legs, each joined at its natural joint. Hands and feet may be partly hidden by the pose or the frame.';
  var RULES = [
    /* 원소 공방은 원소 기호 · 원자 번호만 허용했다 — 도시에는 그런 글자가 없다. 상표 · 사람 이름도 싣지 않는다(설계 5절) */
    'ONE FIGURE ONLY. No second character, no living creature, no logo, no watermark, no speech bubble, no frame border. No text, lettering or numbers anywhere in the picture.',
    'ANATOMY: natural adult proportions, both hands drawn correctly as hands. No extra limbs.'
  ];

  /* 덧붙임 칸 — 생성기 화면의 글 칸. id 는 기록의 열쇠 */
  var NOTES = [
    { id: 'scene', ko: '장소·상황', multi: true, head: 'SCENE NOTE: ' },
    { id: 'outfit', ko: '의상·소품', multi: true, head: 'OUTFIT NOTE: ' },
    { id: 'custom', ko: '추가 연출 요청', multi: true, head: 'EXTRA: ' }
  ];

  /* 파일 이름 틀 — IMAGE_RULES.md 3절과 같다 */
  var FILES = {
    world: '{card}_{world}_{style}_f.webp',
    casual: '{card}_{world}_{style}_f_casual{n}.webp',   /* 일상컷은 그 세계 그림을 참고 그림으로 붙인다 — 세계를 탄다(사용자 2026-10-30) */
    vista: '{card}_{world}_{style}_vista.webp'   /* 전경 — 사람이 아니라 성별 표시가 없다(2026-11-24) */
  };

  /* ══ 전경(2026-11-24) ══ 도시 × 세계 × 화풍마다 풍경 한 장 — 사람 없음 · 글자 없음 · 가로 3:2. 도시 무대(lib/city-view.js)의 배경.
     전경은 분위기만 싣는다 — 명소 자리는 자료(설계표 landmarks[].lat · lon)라 그림에 박지 않는다(사용자 2026-11-24 「랜드마크는 계속 추가할건데 미리 그려놓으면 추가할 때마다 다시 그려야 되지 않나?」).
     조립은 lib/prompt-city.js vista(): 장소 = 설계표 worlds.<세계>.en, 화풍 줄 = 화풍 판의 vista 칸(없으면 styleFallback 에 화풍 글 첫 문장),
     Avoid = 그 세계 banned_en − 그 도시 own_vocab.unban_en − 옷 낱말(cloth — 사람이 없는 그림이라 옷을 막을 까닭이 없다). 서울 시험 셋(2026-11-24)의 글 그대로 */
  var VISTA = {
    genre: { fantasy: 'high-fantasy', steampunk: 'storybook gaslamp-fantasy steampunk', cyberpunk: 'far-future cyberpunk' },
    head: 'A wide establishing vista of {city_en} in a {genre} world — environment key art for a game world map, with no people.',
    place: 'The place: {place}.',
    composition: 'Composition: a sweeping view from a high vantage point at a three-quarter angle, layered depth — framing elements in the near foreground, the city spread across the middle ground, mountains and sky far behind. The whole city reads at a glance as one memorable skyline. Keep the lower quarter of the picture calm and slightly darker (water, terrace or treetops without detail clutter) so interface cards can sit over it.',
    /* 평지 도시(2026-11-29 — 암스테르담 같은 곳에 「mountains … far behind」 로 산이 그려질 뻔했다, 사용자 「고쳐줘」): 산 말을 이 글로 바꾼다. 그린 서울 기록과 같은 글을 지키려고 산이 있는 도시는 그대로 */
    flatBehind: 'a wide, flat horizon and open sky far behind — no mountains or hills',
    flatCities: ['amsterdam', 'venice', 'london', 'paris', 'berlin', 'moscow', 'newyork', 'buenosaires', 'havana', 'neworleans', 'dubai', 'cairo', 'bangkok', 'hanoi'],
    style: 'Style: {style}',
    styleFallback: 'painterly environment key art matching {head}; rich atmospheric perspective and luminous light.',
    none: 'No people, no characters, no animals in focus; no text, letters, numbers, signs, logos or watermark; no frame or border.',
    avoid: 'Avoid: {list}.',
    output: 'Output: one horizontal 3:2 image, 1536×1024.',
    size: [1536, 1024],
    cloth: ['hoodie', 'jeans', 'denim', 'jacket', 'hat', 'sweatpants', 'leggings', 'cap', 'tracksuit', 'jogger', 'pants', 'windbreaker', 'fleece', 'bodycon', 'sneakers', 'headphones', 'earbuds',
      'kimono', 'corset', 'gown', 'dress', 'shirt', 'skirt', 'boots', 'gloves', 'suit', 'armour', 'armor']
  };

  /* ══ 일상컷(트리 버전2) ══ game-atelier 의 GAME_LINES 일상컷 몫에서 왔다(2026-10-30, docs/CASUAL_TREE_V2.md 5절).
     장면(시대·장소·의상·자세·받침·구도·손·소품·다리·시선)은 data/casual-tree.json·casual-tree-v2.json 이 쥐고 lib/casual-tree*.js 가 거른다.
     여기는 그 장면을 영어 줄에 싣는 틀만. 조립은 lib/prompt-city.js 의 buildCasual.
     game 과 같은 것: 참고 그림을 붙인다 — 그 카드의 세계 그림(판타지·스팀펑크·메카 중 하나) 이 사람이 일상에 나온 한 장(사용자 2026-10-30 「일상컷은 참고 이미지가 있어야 돼서 그 화풍을 따라가야 돼」).
     그래서 일상컷은 세계를 타고(파일 이름에 세계), 화풍은 그 세계 그림의 화풍이다. INPUT·CHARACTER·WARDROBE·ANGLE 은 game 의 「첨부 그림의 …」 꼴.
     「그 게임」 자리는 「그 원소」 — 원소·물질·물건은 장신구·주변 사물로만, 옷의 색·무늬·재단과 갑옷으로는 옮기지 않는다. */
  /* 판타지 실루엣 서른여덟 — 스물일곱 + 2026-12-07 열하나 더(사용자 「실루엣을 많이 늘려줘」 — 옷 전체의 꼴(재단 · 길이 · 부피 · 겹 · 여밈 · 갑옷 덮개)이 전신 거리에서 다른 것만, 꾸밈 · 솔기 · 마감 · 소재 말은 넣지 않는다 — GPT 의 짧은 「구성 · 마감」 문장은 그림에 거의 안 보여 되돌렸다) · 스물일곱 = 열아홉 + 2026-11-29 여덟(사용자 「실루엣이나 체형, 외모, 머리스타일에 변화를 주는거라 그쪽도 더 늘려보자」, 전신 거리에서 윤곽이 다른 것만) · (2026-11-20 — 원소 · 삼국지의 열넷을 서양 하이판타지 · 미형 쪽으로 다듬고(열쇠는 그대로) 다섯을 더함. 사용자 「다 다시 짯으면」 · 「19개로 맞춰줘」). 큰 덩어리 모양만, 세부 · 도시 무늬는 설계표 motif */
  var FANTASY_SILHOUETTES = [
    { key: 'full_plate', ko: '판금 기사형', kot: '목부터 발끝까지 이어진 판금 갑옷과 둥근 큰 어깨판, 짧은 문장 겉옷 — 단단한 기사의 실루엣', en: 'full plate armor from neck to feet with big rounded pauldrons and a short heraldic tabard — a solid knight\'s silhouette' },
    { key: 'battle_mage', ko: '전투 마법사형', kot: '가벼운 흉갑과 팔 보호대 위로 허리에서 갈라져 흐르는 로브 자락 — 갑옷과 로브가 반씩', en: 'a light breastplate and bracers with robe panels split from the waist — half armor, half robe' },
    { key: 'dark_spiked', ko: '흑기사 가시형', kot: '각지고 가시 돋친 어두운 판금, 끝이 찢긴 긴 망토 — 날카롭고 위협적인 실루엣', en: 'angular, spiked dark plate armor and a long cape with torn edges — a sharp, menacing silhouette' },
    { key: 'wild_warrior', ko: '야성 전사형', kot: '털 망토와 가죽 띠, 최소한의 금속 갑편, 뼈와 이빨 장식 — 거칠고 강인한 실루엣', en: 'a fur cloak, leather straps, minimal metal plates and bone and tooth ornaments — a rugged, wild warrior silhouette' },
    { key: 'noble_coat', ko: '귀족 장교 코트형', kot: '무릎 아래까지 내려오는 긴 코트와 견장, 허리띠와 장갑, 높은 장화 — 단정하고 권위 있는 실루엣', en: 'a long coat below the knees with epaulettes, a belt, gloves and tall boots — a crisp, commanding officer\'s silhouette' },
    { key: 'gown_armor', ko: '드레스 갑주형', kot: '몸에 맞는 흉갑과 어깨갑 아래로 바닥까지 넓게 퍼지는 드레스 자락 — 우아한 여기사의 실루엣', en: 'a fitted breastplate and pauldrons above a gown skirt flaring to the floor — an elegant lady-knight silhouette' },
    { key: 'paladin_cape', ko: '성기사 망토형', kot: '판금 갑옷 위 긴 문장 겉옷과 발목까지 내려오는 흰 망토 — 곧고 성스러운 실루엣', en: 'plate armor under a long heraldic tabard with a white cape to the ankles — a straight, holy silhouette' },
    { key: 'ranger', ko: '엘프 숲 순찰형', kot: '잎맥 무늬를 새긴 몸에 맞는 가죽 갑옷과 짧은 반망토, 등에 내린 후드, 허벅지까지 오는 장화 — 가볍고 날렵한 실루엣', en: 'fitted leaf-veined leather armor with a short half-cape, a lowered hood and thigh-high boots — a light, agile elven ranger silhouette' },
    { key: 'mage_robe', ko: '대마법사 로브형', kot: '별 자수를 놓은 높은 깃의 긴 로브와 겹겹이 내린 어깨 망토, 넓은 소매 — 길고 신비로운 실루엣', en: 'a long star-embroidered robe with a tall standing collar, layered shoulder mantles and wide sleeves — a tall, mysterious archmage silhouette' },
    { key: 'priestess', ko: '달빛 무녀 예복형', kot: '높은 깃과 겹겹이 내린 드레스, 바닥까지 끌리는 긴 소매, 가는 관 — 길고 고요한 실루엣', en: 'a high-collared, many-layered gown with long trailing sleeves sweeping to the floor and a slender circlet — a long, serene moon-priestess silhouette' },
    { key: 'crown_regalia', ko: '궁정 여왕 드레스형', kot: '몸에 맞는 상의와 넓게 퍼지는 치마, 바닥에 끌리는 긴 자락과 어깨 망토, 왕관 — 위엄 있게 퍼지는 실루엣', en: 'a fitted bodice above a wide, sweeping skirt with a long train, a shoulder cape and a crown — a regal, spreading court-queen silhouette' },
    { key: 'dragon_scale', ko: '용기사형', kot: '비늘 무늬 가죽 갑주와 한쪽만 큰 어깨판, 허리에서 갈라져 날리는 긴 코트 — 비스듬하고 힘 있는 실루엣', en: 'scaled leather armor with one large asymmetric pauldron and a long coat split from the waist streaming behind her — a bold, asymmetric dragon-rider silhouette' },
    { key: 'winged', ko: '하늘 기사형', kot: '날개 장식 투구와 가벼운 판금, 어깨 뒤로 펼쳐진 금속 깃털 날개, 길게 날리는 겉옷 — 날개가 실루엣의 중심', en: 'a winged helm and light plate with metal feathered wings spreading behind her shoulders and a long tabard flowing in the wind — the wings make the shape' },
    { key: 'elven_leaf', ko: '숲 드루이드형', kot: '이끼와 잎이 겹친 긴 망토와 덩굴이 감긴 얇은 드레스, 나뭇가지 모양 머리 장식 — 숲처럼 부드럽게 늘어진 실루엣', en: 'a long cloak layered with moss and leaves over a slender vine-wrapped gown and a branching circlet — a soft, forest-draped druid silhouette' },
    { key: 'silk_sorceress', ko: '비단 마녀 드레이프형', kot: '몸을 따라 흘러내리는 비단 자락과 트인 긴 소매, 보석 허리 사슬 — 가늘고 매혹적인 실루엣', en: 'flowing silk drapery that follows her body, long open sleeves and jeweled waist chains — a slender, enchanting sorceress silhouette' },
    { key: 'bard', ko: '음유시인형', kot: '몸에 맞는 끈 조임 튜닉과 짧은 망토, 장화 위로 겹친 짧은 치마, 어깨에 멘 악기 띠 — 경쾌한 떠돌이 실루엣', en: 'a fitted laced tunic, a short cape, layered short skirts over tall boots and an instrument strap across her shoulder — a light, wandering bard silhouette' },
    { key: 'shadow_dancer', ko: '그림자 무희형', kot: '몸에 붙는 어두운 옷 위로 흩날리는 베일 띠와 두건 — 가늘고 움직이는 실루엣', en: 'a close-fitting dark outfit wrapped in fluttering veil sashes and a deep hood — a slender, moving shadow-dancer silhouette' },
    { key: 'frost_witch', ko: '서리 마녀형', kot: '흰 털 장식 드레스와 바닥까지 끌리는 긴 망토, 얼음 결정 관 — 차갑고 길게 선 실루엣', en: 'a white fur-trimmed gown with a floor-sweeping cape and a crown of ice crystals — a cold, tall frost-witch silhouette' },
    { key: 'tide_oracle', ko: '물결 예언자형', kot: '파도처럼 겹쳐 흐르는 자락과 진주 줄 장식, 조개 모양 머리 장식 — 물결치는 실루엣', en: 'layered panels flowing like waves, strands of pearls and a shell-shaped headdress — a rippling tide-oracle silhouette' },
    { key: 'witch_hat', ko: '챙 넓은 마녀 모자형', kot: '끝이 뾰족하고 챙이 아주 넓은 마녀 모자와 짧은 겹 케이프, 무릎길이로 퍼지는 드레스 — 모자가 실루엣의 중심', en: 'a huge wide-brimmed pointed witch hat, a short layered capelet and a flared knee-length dress — the hat makes the shape' },
    { key: 'desert_nomad', ko: '사막 유랑자형', kot: '머리와 어깨를 겹겹이 감은 긴 스카프와 천, 발목에서 모은 넉넉한 바지, 뒤로 길게 날리는 띠 — 바람에 감긴 실루엣', en: 'long scarves and wraps wound in layers around her head and shoulders, loose trousers gathered at the ankle and a long sash streaming behind — a wind-wrapped wanderer silhouette' },
    { key: 'valkyrie', ko: '발키리 전사형', kot: '날개 장식 관을 쓴 머리, 몸에 맞는 판금 상의와 겹친 금속판의 짧게 퍼지는 치마, 무릎까지 오는 정강이받이 — 짧고 빛나는 전사의 실루엣', en: 'a winged circlet, a fitted plated bodice, a short flared skirt of overlapping metal plates and greaves to the knee — a short, bright warrior-maiden silhouette' },
    { key: 'orbit_mage', ko: '빛고리 술사형', kot: '어깨에서 곧게 떨어지는 높은 깃의 기둥 같은 망토와 허리 · 어깨를 도는 빛 고리 둘 — 고리가 감싼 좁은 실루엣', en: 'a high-collared cloak falling straight from the shoulders like a column, with two rings of glowing light orbiting her waist and shoulders — a narrow, ringed silhouette' },
    { key: 'harlequin', ko: '궁정 광대형', kot: '마름모 무늬의 몸에 맞는 옷과 주름 러프 깃, 끝이 여럿으로 갈라진 뾰족 모자, 물결 단의 짧은 케이프 — 들쭉날쭉 경쾌한 실루엣', en: 'a fitted diamond-patterned suit with a ruffled ruff collar, a pointed jester cap with several tails and a short scalloped cape — a jagged, playful court-jester silhouette' },
    { key: 'monk_fighter', ko: '무도 수도자형', kot: '소매 없는 여밈 상의와 넓게 묶은 천 띠, 발목에서 모은 넉넉한 바지, 천을 감은 팔뚝 — 낮고 단단히 선 실루엣', en: 'a sleeveless wrap top, a broad knotted cloth sash, loose wide trousers gathered at the ankle and cloth-wrapped forearms — a grounded martial-monk silhouette' },
    { key: 'petal_fae', ko: '꽃잎 요정형', kot: '뒤집힌 꽃처럼 겹겹이 퍼지는 꽃잎 치마의 짧은 드레스와 꽃잎 깃 — 작고 종처럼 퍼지는 실루엣', en: 'a short dress of layered petal skirts flaring like an upturned blossom, with a petal collar — a small, bell-shaped fae silhouette' },
    { key: 'gladiatrix', ko: '검투사형', kot: '가죽 띠가 늘어진 짧은 띠 치마와 한 팔만 덮는 마디 팔갑, 한쪽 어깨에 건 짧은 망토 — 한쪽이 무거운 투사의 실루엣', en: 'a short skirt of hanging leather straps, one segmented armoured arm and a short cape slung from one shoulder — a one-sided arena-fighter silhouette' },
    { key: 'mermaid_gown', ko: '인어 꼬리 드레스형', kot: '가슴부터 무릎까지 꼭 맞다가 무릎 아래로 지느러미 같은 자락이 넓게 퍼지는 드레스 — 매끈하게 흐르다 퍼지는 실루엣', en: 'a gown fitted from bust to knee, then flaring into a wide fishtail of fin-like panels — a sleek, flaring siren silhouette' },
    { key: 'peplos_goddess', ko: '여신 페플로스형', kot: '두 어깨를 핀으로 고정하고 가슴 아래를 끈으로 높이 묶어 발끝까지 곧게 떨어지는 기둥 같은 페플로스 — 곧은 고전 여신의 실루엣', en: 'a column peplos pinned at both shoulders, corded high under the bust and falling straight to her feet — a straight, classical goddess silhouette' },
    { key: 'musketeer', ko: '총사 깃털 모자형', kot: '깃털 꽂은 챙 넓은 기사 모자와 한쪽 어깨의 짧은 망토, 몸에 맞는 더블릿과 짧은 반바지, 입이 넓게 벌어진 장화 — 모자와 장화가 넓은 활극 실루엣', en: 'a wide-brimmed plumed cavalier hat, a short cape on one shoulder, a fitted doublet, short breeches and wide bucket-top boots — a swashbuckling musketeer silhouette' },
    { key: 'hennin_maiden', ko: '고깔 관 공주형', kot: '긴 베일이 늘어진 높은 원뿔 모자를 뒤통수에 비스듬히 얹어 앞머리가 보이고, 몸에 붙는 소매 · 낮게 맨 띠의 바닥까지 오는 드레스 — 위로 뾰족하게 솟은 동화 공주의 실루엣', en: 'a tall cone-shaped hat trailing a long veil, worn far back on her head with her hair showing in front, and a fitted floor-length gown with tight sleeves and a low belt — a tall, pointed fairy-tale silhouette' },
    { key: 'mail_hauberk', ko: '사슬 갑옷형', kot: '허리띠를 맨 무릎길이 사슬 갑옷의 앞자락이 장화 위로 갈라지고 사슬 두건은 어깨로 넘긴 차림 — 묵직하게 늘어진 실루엣', en: 'a belted, knee-length mail hauberk split at the front over boots, its mail hood pushed back onto her shoulders — a heavy, hanging-mail silhouette' },
    { key: 'rider_habit', ko: '승마 드레스형', kot: '몸에 맞는 승마 재킷과 한쪽으로 휘감아 늘어뜨린 긴 치마, 비스듬히 쓴 작은 모자와 늘어진 베일 — 한쪽으로 기운 기수의 실루엣', en: 'a fitted riding jacket, a long skirt draped to one side and a small tilted hat with a trailing veil — a lopsided horsewoman silhouette' },
    { key: 'pilgrim_cloak', ko: '순례자 원뿔 망토형', kot: '어깨부터 발목까지 원뿔처럼 떨어지는 닫힌 여행 망토, 앞트임으로만 보이는 드레스 — 원뿔 모양의 길손 실루엣', en: 'a closed, ankle-length travelling cloak falling in a cone from her shoulders, the dress showing only at its front opening — a cone-shaped wanderer silhouette' },
    { key: 'stag_crown', ko: '사슴뿔 관형', kot: '가지가 크게 뻗은 뿔 관과 짧은 털 숄, 몸에 맞는 바닥 길이 드레스 — 뿔이 실루엣의 중심', en: 'a huge branching antler crown, a short fur stole and a slim floor-length dress — the antlers make the shape' },
    { key: 'fan_cape', ko: '반원 부채 망토형', kot: '어깨 뒤로 부채처럼 빳빳하게 펼쳐 선 커다란 반원 망토와 그 앞의 몸에 맞는 짧은 드레스 — 넓게 펼쳐진 부채 실루엣', en: 'a vast semicircular cape stiffened to stand open like a fan behind her shoulders, over a fitted short dress — a wide, fan-shaped silhouette' },
    { key: 'pannier_gown', ko: '파니에 궁정 드레스형', kot: '양옆 파니에 틀로 치마가 엉덩이 옆으로 멀리 뻗고 앞뒤는 납작한 궁정 드레스, 층진 레이스 소매 — 옆으로 넓은 실루엣', en: 'a court gown on side hoops spreading the skirt far out at both hips, flat front and back, with tiered lace sleeves — a sideways-wide silhouette' },
    { key: 'spiral_ribbons', ko: '감긴 리본형', kot: '어깨부터 발목까지 나선으로 몸을 감은 띠 같은 천과 공중에 뜬 긴 끝자락 — 가늘게 감긴 실루엣', en: 'her body wrapped from shoulders to ankles in a spiral of ribbon-like bands, long loose ends floating around her — a slender, spiral-bound silhouette' }
  ];
  /* 사이버펑크 실루엣 서른여덟 — 스물일곱 + 2026-12-07 열하나 더(사용자 「실루엣을 많이 늘려줘」 — 옷 전체의 꼴(재단 · 길이 · 부피 · 겹 · 여밈 · 갑옷 덮개)이 전신 거리에서 다른 것만, 꾸밈 · 솔기 · 마감 · 소재 말은 넣지 않는다 — GPT 의 짧은 「구성 · 마감」 문장은 그림에 거의 안 보여 되돌렸다) · 스물일곱 = 열아홉 + 2026-11-29 여덟(사용자 「실루엣이나 체형, 외모, 머리스타일에 변화를 주는거라 그쪽도 더 늘려보자」, 전신 거리에서 윤곽이 다른 것만) · (2026-11-19 Task 3 여덟 + 2026-11-20 열하나 — 두 세기 뒤의 먼 미래, 특정 나라 옷은 없다 · 열 도시가 같이 쓴다). 큰 덩어리 모양만, 세부 · 빛은 표지가 싣는다 */
  var CYBERPUNK_SILHOUETTES = [
    { key: 'long_raincoat', ko: '반사 롱코트형', kot: '발목까지 오는 반사 롱코트를 열어 걸치고 그 아래 몸에 붙는 옷 — 길게 흐르는 실루엣', en: 'an ankle-length reflective coat worn open over fitted layers — a long, flowing street silhouette' },
    { key: 'cropped_jacket', ko: '크롭 재킷 하네스형', kot: '짧은 크롭 재킷과 몸을 가로지르는 끈 · 버클 하네스, 짧은 하의와 높은 부츠 — 짧고 날렵한 실루엣', en: 'a cropped jacket with crossing strap-and-buckle harnesses, short bottoms and tall boots — a short, sharp silhouette' },
    { key: 'implant_suit', ko: '의체 보디슈트형', kot: '몸에 붙는 보디슈트 사이로 드러난 크롬 의체 팔 · 다리 — 사람과 기계가 이어진 실루엣', en: 'a skin-tight bodysuit with chrome cybernetic arm or leg sections showing through cut-outs — a sleek half-machine silhouette' },
    { key: 'oversized_techwear', ko: '오버사이즈 테크웨어형', kot: '어깨가 크게 부푼 패딩 테크 점퍼와 가는 다리, 큰 후드 — 위가 크고 아래가 가는 실루엣', en: 'an oversized padded techwear jacket with a big hood over slim legs — a top-heavy street silhouette' },
    { key: 'street_samurai', ko: '거리 무사형', kot: '한쪽 어깨에 걸친 긴 겉옷과 허리띠, 등에 멘 칼집 모양 장치 — 비스듬한 무사의 실루엣', en: 'a long coat slung off one shoulder, a wide sash belt and a sheath-like device on her back — an asymmetric street-samurai silhouette' },
    { key: 'corporate_sleek', ko: '기업 정장형', kot: '날 선 어깨의 매끈한 정장과 높은 칼라, 가는 발광 선 — 곧고 차가운 실루엣', en: 'a razor-shouldered sleek corporate suit with a high collar and thin glowing seams — an upright, cold silhouette' },
    { key: 'racer_jumpsuit', ko: '라이더 점프슈트형', kot: '몸에 맞는 라이더 점프슈트와 큰 장갑, 목에 건 헬멧 바이저 — 빠르게 기운 실루엣', en: 'a fitted rider jumpsuit with big gloves and a visor hanging at the neck — a fast, forward-leaning silhouette' },
    { key: 'layered_street', ko: '겹겹 스트리트형', kot: '겹쳐 입은 비닐 · 그물 · 천 조각과 많은 액세서리, 높은 밑창 — 복잡하게 겹친 실루엣', en: 'layered vinyl, mesh and fabric pieces with many accessories and platform soles — a busy, layered street silhouette' },
    { key: 'holo_gown', ko: '홀로그램 드레스형', kot: '몸에 맞는 바탕 위로 빛으로 비춘 자락이 겹겹이 떠 있는 드레스 — 빛으로 퍼지는 실루엣', en: 'a fitted base layer with flowing panels of projected light floating around her like a gown — a silhouette spread in light' },
    { key: 'orbital_pilot', ko: '궤도 파일럿 슈트형', kot: '몸에 맞는 매끈한 비행복과 목의 링 칼라, 팔에 감긴 조종 띠 — 곧고 매끈한 실루엣', en: 'a sleek fitted flight suit with a ring collar at the neck and control bands on her forearms — a clean, upright orbital-pilot silhouette' },
    { key: 'cyber_idol', ko: '사이버 아이돌 무대형', kot: '짧은 무대 상의와 빛나는 층 치마, 귀에 건 마이크 헤드셋, 높은 부츠 — 반짝이는 무대 실루엣', en: 'a cropped stage top, a layered skirt that glows, a mic headset and tall boots — a sparkling cyber-idol stage silhouette' },
    { key: 'smart_wrap', ko: '스마트 직물 랩 드레스형', kot: '무늬가 천천히 흐르는 스마트 직물을 몸에 감아 입은 드레스 — 부드럽게 감긴 실루엣', en: 'a wrap dress of smart fabric whose patterns slowly drift across it — a softly wrapped silhouette' },
    { key: 'exo_frame', ko: '경장 외골격형', kot: '몸에 붙는 보디슈트 위로 등과 팔다리를 따라 가는 외골격 프레임 — 선이 몸을 감싸는 실루엣', en: 'a bodysuit with a slim exoskeleton frame tracing her spine, arms and legs — a line-drawn exo-frame silhouette' },
    { key: 'sky_courier', ko: '공중 배달 질주형', kot: '주머니 많은 기능 조끼와 몸을 가로지르는 짐 하네스, 짧은 하의와 추진 부츠 — 앞으로 달리는 실루엣', en: 'a many-pocketed utility vest, a cargo harness across her body, short bottoms and thruster boots — a forward-dashing sky-courier silhouette' },
    { key: 'stealth_suit', ko: '은신 슈트형', kot: '무광 보디슈트와 두건, 빛을 휘게 하는 판이 몸을 따라 흐르는 차림 — 어둠에 녹는 실루엣', en: 'a matte bodysuit with a hood and light-bending panels along her body — a silhouette that melts into shadow' },
    { key: 'runway_avantgarde', ko: '하이패션 런웨이형', kot: '기하학으로 솟은 어깨의 조각 같은 아방가르드 코트 — 각지고 과감한 실루엣', en: 'a sculptural avant-garde coat with geometric, raised shoulders — a bold, angular runway silhouette' },
    { key: 'hacker_cloak', ko: '해커 망토형', kot: '데이터 빛이 베일처럼 드리운 커다란 두건 망토와 그 아래 몸에 맞는 옷 — 위가 크고 신비로운 실루엣', en: 'an oversized hooded cloak with a veil of flickering data light over a fitted outfit — a large, mysterious hacker silhouette' },
    { key: 'biolume_dress', ko: '바이오 발광 드레스형', kot: '살아 있는 직물이 은은하게 빛나며 몸을 따라 흐르는 드레스 — 생물처럼 빛나는 실루엣', en: 'a gown of living bio-fabric glowing softly as it flows along her body — an organic, bioluminescent silhouette' },
    { key: 'rescue_suit', ko: '구조대 슈트형', kot: '반사 띠를 두른 구조 슈트와 허리의 의료 드론 홀더, 튼튼한 부츠 — 단단하게 움직이는 실루엣', en: 'a rescue suit banded with reflective strips, a medical-drone holster at the hip and sturdy boots — a sturdy, ready-to-move rescue silhouette' },
    { key: 'pressure_suit', ko: '심해 압력복형', kot: '마디로 나뉜 둥근 심해 압력복과 돔 모양 목 고리, 부푼 관절 — 둥글고 묵직한 실루엣', en: 'a rounded, segmented deep-sea pressure suit with a domed collar ring and bulbous joints — a round, weighty silhouette' },
    { key: 'panel_cloak', ko: '패널 저격 망토형', kot: '육각 적응 패널이 비늘처럼 매달린 긴 망토와 그 아래 가는 슈트 — 판이 늘어진 실루엣', en: 'a long cloak of hanging hexagonal adaptive panels like scales over a slim suit — a hanging-panel sniper silhouette' },
    { key: 'shield_arm', ko: '거대 방패 팔형', kot: '한쪽 팔뚝에 단 접이식 커다란 빛 방패 틀과 나머지는 몸에 맞는 경호 슈트 — 한쪽이 크게 막힌 실루엣', en: 'one forearm carrying a huge folding energy-shield frame, the rest a fitted guard suit — a one-sided shield-bearer silhouette' },
    { key: 'glass_shell', ko: '투명 셸 재킷형', kot: '높은 깃의 단단한 투명 셸 재킷과 그 안의 몸에 맞는 옷 — 속이 비치는 각진 실루엣', en: 'a rigid, clear transparent shell jacket with a high collar over a fitted inner layer — a see-through, hard-edged silhouette' },
    { key: 'ribbon_thrusters', ko: '리본 추진기형', kot: '몸에 맞는 슈트의 허리 · 발목 작은 추진기에서 길게 흐르는 빛 리본 — 빛줄기를 끄는 실루엣', en: 'a fitted suit with long glowing ribbon trails streaming from small thrusters at her hips and ankles — a trailing-light silhouette' },
    { key: 'drone_wings', ko: '드론 날개형', kot: '몸에 맞는 보디슈트 뒤로 작은 드론들이 떠서 날개 모양을 이룬 차림 — 등 뒤로 펼쳐진 실루엣', en: 'a fitted bodysuit with a formation of small hovering drones spread behind her shoulders in the shape of wings — a winged drone silhouette' },
    { key: 'blade_legs', ko: '역관절 의족형', kot: '스프링 날이 달린 역관절 크롬 의족과 짧은 랩 치마, 크롭 재킷 — 다리 꼴이 실루엣의 중심', en: 'digitigrade chrome prosthetic legs with spring blades under a short wrap skirt and a cropped jacket — the legs make the shape' },
    { key: 'tactical_heavy', ko: '중장 전술복형', kot: '전투 슈트 위로 덧댄 큼직한 모듈 장갑판과 높이 선 장갑 깃 — 넓고 무거운 실루엣', en: 'bulky modular armour plates over a combat suit with a tall armoured collar — a broad, heavy tactical silhouette' },
    { key: 'puffer_cocoon', ko: '퍼퍼 고치형', kot: '베개처럼 부푼 칸이 이어진 무릎길이 퍼퍼 원피스 — 둥근 고치 같은 실루엣', en: 'an inflated, pillow-quilted puffer dress ballooning around her body to the knee — a round cocoon silhouette' },
    { key: 'chrome_tail', ko: '크롬 꼬리형', kot: '몸에 맞는 보디슈트와 등 아래에서 길게 휘어 나온 마디진 크롬 꼬리 — 꼬리가 실루엣의 중심', en: 'a fitted bodysuit with a long segmented chrome tail curving out from the base of her spine — the tail makes the shape' },
    { key: 'halo_collar', ko: '거대 깃형', kot: '머리 뒤로 부채처럼 높이 솟은 단단한 깔때기 깃과 소매 없는 보디슈트 — 머리를 감싼 실루엣', en: 'a giant stiff funnel collar rising behind her head like a fan over a sleeveless fitted bodysuit — a head-framing silhouette' },
    { key: 'wide_flare', ko: '와이드 플레어 바지형', kot: '바닥을 쓸 만큼 아주 넓게 퍼지는 바지와 짧은 조끼, 손가락 없는 긴 팔토시 — 아래로 넓게 퍼지는 실루엣', en: 'very wide, floor-sweeping flared trousers, a cropped vest and long fingerless arm sleeves — a bottom-wide, sweeping silhouette' },
    { key: 'pod_dress', ko: '캡슐 원피스형', kot: '몸에서 떨어져 서는 단단한 달걀꼴 셸 미니 원피스와 가는 다리 — 둥근 캡슐 같은 실루엣', en: 'a rigid, egg-shaped shell mini dress standing away from her body over slim legs — a smooth capsule silhouette' },
    { key: 'jelly_veil', ko: '해파리 베일형', kot: '어깨를 덮는 반투명 종 모양 케이프와 무릎까지 늘어진 빛 가닥, 그 아래 가는 보디슈트 — 종과 가닥의 실루엣', en: 'a translucent bell-shaped capelet over her shoulders trailing glowing filaments to her knees, over a slim bodysuit — a bell-and-tendril silhouette' },
    { key: 'hover_skater', ko: '호버 스케이터형', kot: '헐렁하게 큰 저지와 짧은 주름 치마, 무릎 보호대와 묵직한 호버 스케이트 — 위가 헐렁하고 발이 무거운 실루엣', en: 'an oversized loose jersey, a short pleated skirt, knee pads and chunky hover-skates — a baggy-topped, heavy-footed skater silhouette' },
    { key: 'cable_rig', ko: '케이블 백팩형', kot: '등에 멘 묵직한 서버 배낭에서 굵은 케이블이 어깨 위로 활처럼 넘어 팔뚝에 닿는 차림 — 케이블 고리가 감싼 실루엣', en: 'a heavy server backpack whose thick cables arc over her shoulders down to her forearms, over a fitted outfit — a cable-looped silhouette' },
    { key: 'neon_poncho', ko: '네모 판초형', kot: '엉덩이까지 오는 넓은 네모 판초와 가는 레깅스, 부츠 — 위가 네모나고 다리가 가는 실루엣', en: 'a wide square poncho to the hips with glowing edges over slim leggings and boots — a square-topped, slim-legged silhouette' },
    { key: 'light_cage', ko: '빛 새장 치마형', kot: '엉덩이에서 발목까지 빛 막대 고리로 짠 넓은 새장 치마와 짧은 보디슈트 — 종처럼 퍼지는 빛의 실루엣', en: 'a wide hooped cage of glowing light rods from hip to ankle over a short bodysuit — a bell-wide cage of light' },
    { key: 'disc_tutu', ko: '빛 원반 튀튀형', kot: '몸에 맞는 보디슈트의 엉덩이 둘레에 납작하게 떠 있는 넓은 빛 원반 — 허리에 원반을 두른 실루엣', en: 'a fitted bodysuit with a wide, flat disc of light hovering around her hips like a stiff tutu — a disc-ringed silhouette' }
  ];
  /* 스팀펑크 실루엣 서른여덟 — 스물일곱 + 2026-12-07 열하나 더(사용자 「실루엣을 많이 늘려줘」 — 옷 전체의 꼴(재단 · 길이 · 부피 · 겹 · 여밈 · 갑옷 덮개)이 전신 거리에서 다른 것만, 꾸밈 · 솔기 · 마감 · 소재 말은 넣지 않는다 — GPT 의 짧은 「구성 · 마감」 문장은 그림에 거의 안 보여 되돌렸다) · 스물일곱 = 열아홉 + 2026-11-29 여덟(사용자 「실루엣이나 체형, 외모, 머리스타일에 변화를 주는거라 그쪽도 더 늘려보자」, 전신 거리에서 윤곽이 다른 것만) · (2026-11-20 — 밝은 동화풍 가스등에 맞춰 넷을 다듬고(열쇠는 그대로) 다섯을 더함, 공업 쪽 다섯은 남김 — 세계 옷 말투가 깨끗하고 반짝이게 바꾼다). 코르셋 말은 쓰지 않는다(노출 줄의 no corset) */
  var STEAMPUNK_SILHOUETTES = [
    { key: 'ironclad', ko: '리벳 철갑형', kot: '리벳 박힌 철판 흉갑과 큰 어깨판 아래로 뒤가 부푼 치마, 무거운 장화 — 단단한 기계 갑주의 실루엣', en: 'a riveted iron breastplate and broad pauldrons over a bustled skirt, heavy boots — a solid, armoured industrial shape' },
    { key: 'boiler_engineer', ko: '보일러 기술자형', kot: '두꺼운 가죽 작업 앞치마와 걷어 올린 소매, 공구 멜빵, 한 팔의 큰 장갑 — 현장 기술자의 실루엣', en: "a heavy leather work apron with rolled sleeves, a tool harness and one big gauntlet glove — a hands-on engineer's shape" },
    { key: 'mech_gauntlet', ko: '기계 팔 건틀릿형', kot: '한 팔을 덮는 큰 놋쇠 기계 건틀릿과 날렵한 몸 차림 — 크고 작은 대비가 실루엣의 중심', en: 'one large brass mechanical gauntlet covering a whole arm over an otherwise trim outfit — the contrast makes the shape' },
    { key: 'engineer', ko: '비행선 기관사형', kot: '소매 없는 놋쇠 단추 조끼와 고운 가죽 장갑, 몸에 맞는 바지와 끈 부츠, 허리의 가는 공구 띠 — 날렵하게 일하는 실루엣', en: "a sleeveless brass-buttoned waistcoat, fine leather gloves, fitted trousers, laced boots and a slim tool belt — an airship engineer's trim, capable shape" },
    { key: 'alchemist_coat', ko: '연금술사 코트형', kot: '약병 띠를 두른 긴 가죽 코트와 놋쇠 고글, 긴 장갑 — 신비로운 실험가의 실루엣', en: "a long leather coat with a bandolier of glass vials, brass goggles and long gloves — a mysterious experimenter's shape" },
    { key: 'aeronaut', ko: '비행선 조종사형', kot: '짧은 비행 재킷과 머리의 고글, 몸을 가로지르는 멜빵, 바람에 길게 날리는 스카프 — 하늘을 나는 실루엣', en: 'a cropped flight jacket, goggles on her head, crossing harness straps and a long scarf streaming in the wind — an airborne shape' },
    { key: 'crinoline_cage', ko: '크리놀린 철테형', kot: '허리 아래 드러난 놋쇠 철테 크리놀린 틀과 그 위의 얇은 겉치마 — 새장처럼 퍼지는 실루엣', en: 'an open crinoline cage of brass hoops below the waist under a sheer overskirt — a birdcage-wide shape' },
    { key: 'explorer', ko: '탐험가형', kot: '주머니 많은 탐험 재킷과 넓은 챙 모자, 비스듬한 가방, 끈 장화 — 먼 길을 가는 실루엣', en: "a many-pocketed expedition jacket, a wide-brimmed hat, a cross-body satchel and laced boots — a far-travelling explorer's shape" },
    { key: 'naval_officer', ko: '해군 장교형', kot: '짧은 해군 프록코트와 금 장식 띠, 모자, 바람에 날리는 허리 장식 — 항해자의 실루엣', en: "a short naval frock coat with gold braid, a captain's cap and a sash catching the wind — a seafarer's shape" },
    { key: 'botanist', ko: '온실 식물학자형', kot: '겹친 리넨 옷과 넓은 챙 모자, 유리병 허리띠, 덩굴 문양 — 부드럽게 자라는 실루엣', en: "layered linen with a wide-brimmed hat, a belt of glass specimen jars and vine motifs — a greenhouse botanist's soft shape" },
    { key: 'ballroom_gown', ko: '가스등 무도회 드레스형', kot: '몸에 맞는 보디스와 뒤가 크게 부푼 긴 드레스, 레이스 장갑과 깃털 머리 장식 — 우아하게 퍼지는 실루엣', en: 'a fitted bodice and a long bustled ball gown sweeping out behind her, lace gloves and a feathered hair ornament — an elegant, wide-trailing gaslight ballroom shape' },
    { key: 'top_hat_coat', ko: '연미복 마술사형', kot: '짧게 떨어지는 연미복과 조끼, 비스듬히 쓴 작은 실크해트, 짧은 하의와 긴 장화 — 경쾌한 무대 마술사의 실루엣', en: 'a sharp tailcoat over a waistcoat, a small silk top hat tilted on her head, short bottoms and tall boots — a playful stage-magician shape' },
    { key: 'officer_greatcoat', ko: '하늘 선장 외투형', kot: '놋쇠 견장이 달린 긴 연미 외투가 바람에 날리고 그 아래 몸에 맞는 옷, 선장 모자 — 길고 당당한 실루엣', en: 'a long swallow-tailed greatcoat with brass epaulettes streaming in the wind over a fitted outfit, and a captain\'s hat — a tall, commanding sky-captain shape' },
    { key: 'clockwork_harness', ko: '태엽 날개형', kot: '등에 멘 놋쇠 태엽 날개 하네스가 크게 펼쳐지고 몸에 맞는 조끼 차림 — 날개가 실루엣의 중심', en: 'a harness of brass clockwork wings spreading wide from her back over a fitted vest — the clockwork wings make the shape' },
    { key: 'opera_diva', ko: '오페라 디바형', kot: '어깨가 드러난 긴 드레스와 팔꿈치 위 긴 장갑, 높이 솟은 깃털 관 — 무대 위에서 빛나는 실루엣', en: 'an off-shoulder long gown, opera gloves above the elbow and a tall feathered headdress — a glittering opera-diva shape' },
    { key: 'clockwork_bodice', ko: '태엽 보디스 드레스형', kot: '놋쇠 뼈대가 드러난 몸에 맞는 보디스와 톱니 장식 단의 드레스 — 기계 장식이 몸선을 그리는 실루엣', en: 'a fitted bodice with visible brass boning and a gown hemmed with little gear ornaments — clockwork detailing traces her shape' },
    { key: 'lady_inventor', ko: '숙녀 발명가형', kot: '걷어 올린 소매의 블라우스와 공구 허리띠, 뒤가 부푼 치마, 머리 위 고글 — 손이 바쁜 실루엣', en: 'a blouse with rolled sleeves, a tool belt, a bustled skirt and goggles pushed up on her head — a busy, clever lady-inventor shape' },
    { key: 'ringmaster', ko: '서커스 단장형', kot: '몸에 맞는 붉은 연미복과 실크해트, 승마 장화, 손에 든 지휘봉 — 무대를 이끄는 실루엣', en: 'a fitted red tailcoat, a silk top hat, riding boots and a slim baton in hand — a showy ringmaster shape' },
    { key: 'detective_cape', ko: '탐정 케이프형', kot: '어깨 케이프가 겹친 긴 코트와 체크 무늬 모자, 장갑 — 곧고 날카로운 실루엣', en: 'a long coat with a layered shoulder cape, a checked cap and gloves — a sharp, upright detective shape' },
    { key: 'diving_suit', ko: '놋쇠 잠수복형', kot: '누빈 캔버스 잠수복과 큰 놋쇠 목 고리, 둥근 창 모양 어깨판, 무거운 추 장화 — 둥글고 묵직한 실루엣', en: "a quilted canvas diving suit with a big brass collar ring, round porthole shoulder plates and heavy weighted boots — a round, chunky diver's shape" },
    { key: 'rail_conductor', ko: '증기기차 차장형', kot: '짧은 더블 차장 재킷과 단단한 모자, 무릎길이 주름 치마와 각반 — 짧고 단정한 실루엣', en: "a short double-breasted conductor's jacket, a stiff peaked cap, a pleated knee-length skirt and gaiters — a neat, compact railway shape" },
    { key: 'velocipede', ko: '자전거 경주자형', kot: '줄무늬 경주 상의와 무릎에서 모은 부푼 블루머, 긴 양말, 고글 단 작은 모자 — 아래가 부푼 짧은 실루엣', en: 'a fitted striped racing top, puffed bloomers gathered at the knee, long socks and a small cap with goggles — a puffed, sporty velocipede shape' },
    { key: 'aerial_acrobat', ko: '공중그네 곡예사형', kot: '반짝이는 몸에 맞는 곡예복과 짧은 주름 튀튀, 짧은 볼레로, 끈 발목 장화 — 가볍게 뜬 실루엣', en: "a sparkling fitted acrobat's costume with a short ruffled tutu, a cropped bolero and laced ankle boots — a light, airborne trapeze shape" },
    { key: 'boiler_pack', ko: '증기 배낭 기사형', kot: '등에 멘 작은 놋쇠 보일러 배낭과 쌍 배기관, 몸에 맞는 반 갑주 — 등이 솟은 실루엣', en: 'a compact brass boiler pack on her back with twin exhaust pipes over fitted half-armour — a back-heavy steam-knight shape' },
    { key: 'clockwork_ballerina', ko: '태엽 발레리나형', kot: '놋쇠 톱니 테의 단단한 접시 튀튀와 몸에 맞는 상의, 등의 큰 태엽 열쇠 — 오르골 인형 같은 실루엣', en: 'a stiff platter tutu trimmed with brass gears, a fitted bodice and a big wind-up key at her back — a music-box ballerina shape' },
    { key: 'hussar_pelisse', ko: '경기병 펠리스형', kot: '끈 장식의 짧은 경기병 재킷과 한쪽 어깨에 걸친 털 테 펠리스, 승마 바지와 긴 장화 — 비스듬히 걸친 실루엣', en: 'a short braided hussar jacket with a fur-trimmed pelisse slung over one shoulder, riding breeches and tall boots — a dashing, one-shouldered cavalry shape' },
    { key: 'orrery_cape', ko: '천문 고리 망토형', kot: '어깨에 천체 모형처럼 놋쇠 고리를 단 긴 망토와 몸에 맞는 조끼, 긴 치마 — 고리가 어깨를 감싼 실루엣', en: "a long cape stiffened at the shoulders by brass orrery rings, over a fitted waistcoat and a long skirt — a ringed astronomer's shape" },
    { key: 'hobble_hat', ko: '호블 치마 큰 모자형', kot: '긴 튜닉 아래 발목에서 좁게 조인 호블 치마와 아주 넓은 챙의 깃털 모자 — 아래는 가늘고 위가 큰 실루엣', en: 'a narrow hobble skirt drawn tight at the ankles under a long tunic, and a huge wide-brimmed plumed hat — a slim, top-heavy shape' },
    { key: 'gigot_sleeves', ko: '양다리 소매형', kot: '어깨에서 크게 부푼 양다리 소매와 꽉 조인 허리, 발목까지 오는 단정한 A자 치마 — 어깨가 넓은 실루엣', en: 'enormous puffed leg-of-mutton sleeves, a nipped waist and a plain A-line skirt to the ankle — a wide-shouldered, narrow-waisted shape' },
    { key: 'balloon_skirt', ko: '열기구 치마형', kot: '놋쇠 살과 그물로 잡아 열기구처럼 둥글게 부푼 짧은 치마와 줄무늬 스타킹 — 아래가 둥글게 부푼 실루엣', en: 'a short skirt puffed round like a hot-air-balloon envelope, held by brass ribs and netting, over striped stockings — a balloon-bottomed shape' },
    { key: 'stilt_legs', ko: '기계 죽마형', kot: '무릎에서 땅까지 묶은 놋쇠 기계 죽마로 머리 하나만큼 키가 크고 짧은 서커스 재킷 차림 — 죽마가 실루엣의 중심', en: 'tall brass mechanical stilts strapped from knee to ground, making her a head taller, under a short fitted circus jacket — the stilts make the shape' },
    { key: 'veil_promenade', ko: '긴 베일 산책 드레스형', kot: '목까지 닫힌 가는 산책 드레스와 작은 버슬, 작은 모자에서 치맛단까지 늘어진 얇은 베일 — 길게 드리운 실루엣', en: 'a high-necked slim walking gown with a small bustle, a sheer veil falling from a tiny tilted hat to the hem — a long, veiled shape' },
    { key: 'flapper_fringe', ko: '술 장식 플래퍼형', kot: '허리선이 엉덩이까지 내려간 곧은 원피스에 겹겹이 흔들리는 술 장식과 머리에 꼭 맞는 종 모자 — 곧고 흔들리는 실루엣', en: 'a straight drop-waisted dress hung with tiers of swinging fringe and a close bell-shaped cloche hat — a straight, shimmying shape' },
    { key: 'dandy_suit', ko: '남장 댄디형', kot: '긴 조끼 위 짧은 컷어웨이 재킷과 허리 높은 통 넓은 바지, 크라바트와 둥근 중절모 — 길고 곧은 신사 차림의 실루엣', en: 'a short cutaway jacket over a long waistcoat, high-waisted wide-legged trousers, a cravat and a round bowler hat — a long, straight dandy shape' },
    { key: 'aviatrix', ko: '여류 비행사형', kot: '머리 위로 밀어 올린 놋쇠 비행 고글(모자 없이 머리는 풀어 둔다)과 허리띠 맨 가죽 재킷, 허벅지가 넓게 부푼 승마 바지와 긴 끈 장화 — 허벅지 옆이 부푼 실루엣', en: 'brass flying goggles pushed up on her head, her hair loose, a belted leather jacket, jodhpurs flaring wide at the thigh and tall lace-up boots — a hip-flared aviatrix shape' },
    { key: 'parasol_rig', ko: '등 양산 기계형', kot: '등에 멘 놋쇠 팔이 머리 위로 펼친 레이스 양산 지붕과 가는 산책 드레스 — 머리 위에 지붕을 인 실루엣', en: 'a lace parasol canopy opening above her head on a brass arm from a back harness, over a slim walking dress — a canopied shape' },
    { key: 'painter_smock', ko: '화가 작업복형', kot: '허벅지 중간까지 오는 헐렁한 화가 작업복과 통 넓은 짧은 바지, 큰 베레모 — 헐렁하고 네모난 실루엣', en: 'a loose painter\'s smock to mid-thigh, wide cropped trousers and a big floppy beret — a loose, boxy artist\'s shape' },
    { key: 'brass_train', ko: '놋쇠 꼬리 자락형', kot: '몸에 맞는 짧은 드레스 뒤로 엉덩이에서 길게 끌리는 마디진 놋쇠 자락 — 기계 꼬리를 끄는 실루엣', en: 'a long segmented brass train trailing from her hips like a mechanical tail behind a fitted short dress — a tail-trailing clockwork shape' }
  ];
  /* 의상 디테일 칸(2026-11-29 사용자 「실루엣은 아까 위에 추천한거처럼 의상디테일 칸도 넣자」) — 실루엣 하나가 옷 전체를 정하던 것에 설계마다 부위가 다른 디테일 둘을 더한다.
     설계표 worlds.<세계>.outfit_detail(1안) · outfit_detail_alt(2안) = [열쇠, 열쇠](부위가 다른 둘). 조립기는 실루엣 줄 뒤에 「Costume details: <하나>; <둘>.」 한 줄(비면 아무것도 안 싣는다).
     not_with = 그 실루엣과 부딪치는 것(그 실루엣이면 싣지 않고 검사기가 막는다), skin = 살을 더 드러내는 것 — 노출이 bold(기본)일 때만 싣는다(moderate · low 면 빠진다). 열쇠는 세계 안에서 겹치지 않는다 */
  var OUTFIT_PARTS = [{ key: 'sleeves', ko: '소매', en: 'SLEEVES' }, { key: 'neck', ko: '목선 · 깃', en: 'NECKLINE & COLLAR' }, { key: 'waist', ko: '허리 · 띠', en: 'WAIST & BELT' }, { key: 'hem', ko: '아랫단', en: 'HEM' },
    { key: 'shoulders', ko: '어깨', en: 'SHOULDERS' }, { key: 'back', ko: '등', en: 'BACK' }, { key: 'head', ko: '머리 장식', en: 'HEADPIECE' }, { key: 'legs', ko: '다리 · 신발', en: 'LEGS & FOOTWEAR' }];
  var OUTFIT_DETAILS = {
    fantasy: [
      { key: 'trailing_sleeves', part: 'sleeves', ko: '무릎까지 끌리는 종 소매', en: 'long bell sleeves trailing to the knees', not_with: ['dark_spiked', 'fan_cape', 'full_plate', 'gladiatrix', 'gown_armor', 'hennin_maiden', 'mail_hauberk', 'monk_fighter', 'paladin_cape', 'pannier_gown', 'peplos_goddess', 'pilgrim_cloak', 'priestess', 'spiral_ribbons', 'valkyrie', 'winged'] },
      { key: 'slashed_puffs', part: 'sleeves', ko: '안감이 비치게 트인 부푼 소매', en: 'puffed upper sleeves slashed to show a bright lining', not_with: ['dark_spiked', 'full_plate', 'gown_armor', 'hennin_maiden', 'mail_hauberk', 'monk_fighter', 'paladin_cape', 'pannier_gown', 'peplos_goddess', 'spiral_ribbons', 'valkyrie', 'winged'] },
      { key: 'laced_cuffs', part: 'sleeves', ko: '손목부터 팔꿈치까지 끈으로 여민 소매', en: 'fitted sleeves laced from wrist to elbow', not_with: ['dark_spiked', 'full_plate', 'monk_fighter', 'pannier_gown', 'peplos_goddess'] },
      { key: 'gauze_oversleeves', part: 'sleeves', ko: '손목에서 모은 얇은 비단 겉소매', en: 'sheer gauze oversleeves gathered at the wrists', not_with: ['dark_spiked', 'full_plate', 'gown_armor', 'hennin_maiden', 'mail_hauberk', 'monk_fighter', 'paladin_cape', 'pannier_gown', 'peplos_goddess', 'spiral_ribbons', 'valkyrie', 'winged'] },
      { key: 'one_sleeve', part: 'sleeves', ko: '한쪽만 긴 소매 · 한 팔은 드러냄', en: 'one long sleeve with the other arm bare', not_with: ['dark_spiked', 'full_plate', 'gown_armor', 'mail_hauberk', 'monk_fighter', 'paladin_cape', 'pannier_gown', 'peplos_goddess', 'pilgrim_cloak', 'valkyrie', 'winged'], skin: true },
      { key: 'split_sleeves', part: 'sleeves', ko: '어깨부터 소맷부리까지 갈라진 소매', en: 'long sleeves split open from shoulder to cuff', not_with: ['dark_spiked', 'full_plate', 'gown_armor', 'hennin_maiden', 'mail_hauberk', 'monk_fighter', 'paladin_cape', 'pannier_gown', 'peplos_goddess', 'pilgrim_cloak', 'spiral_ribbons', 'valkyrie', 'winged'], skin: true },
      { key: 'fan_collar', part: 'neck', ko: '부채꼴로 높이 선 레이스 깃', en: 'a tall fan-shaped lace collar', not_with: ['dark_spiked', 'full_plate', 'harlequin', 'mage_robe', 'mail_hauberk', 'orbit_mage', 'peplos_goddess', 'priestess', 'spiral_ribbons'] },
      { key: 'jewel_gorget', part: 'neck', ko: '목을 감싼 보석 목가리개', en: 'a jeweled metal gorget around the throat' },
      { key: 'cowl_neck', part: 'neck', ko: '부드럽게 늘어진 카울 목선', en: 'a softly draped cowl neckline', not_with: ['dark_spiked', 'full_plate', 'gown_armor', 'harlequin', 'mail_hauberk', 'paladin_cape', 'spiral_ribbons', 'valkyrie', 'winged'] },
      { key: 'square_neck', part: 'neck', ko: '자수 두른 네모난 목선', en: 'a square neckline edged in embroidery', not_with: ['dark_spiked', 'full_plate', 'gown_armor', 'harlequin', 'mail_hauberk', 'paladin_cape', 'peplos_goddess', 'priestess', 'valkyrie', 'winged'] },
      { key: 'sweetheart_neck', part: 'neck', ko: '하트 모양 깊은 목선', en: 'a sweetheart neckline', not_with: ['dark_spiked', 'full_plate', 'gown_armor', 'harlequin', 'mage_robe', 'mail_hauberk', 'orbit_mage', 'paladin_cape', 'peplos_goddess', 'priestess', 'valkyrie', 'winged'], skin: true },
      { key: 'fur_collar', part: 'neck', ko: '어깨를 덮는 두툼한 털 깃', en: 'a thick fur collar across the shoulders', not_with: ['desert_nomad', 'frost_witch', 'spiral_ribbons', 'stag_crown', 'wild_warrior'] },
      { key: 'side_sash', part: 'waist', ko: '옆으로 묶은 넓은 자수 띠', en: 'a wide embroidered sash knotted at the hip', not_with: ['desert_nomad', 'monk_fighter'] },
      { key: 'chain_girdle', part: 'waist', ko: '골반에 걸친 가는 사슬 장식띠', en: 'a low-slung girdle of fine chains and charms', not_with: ['silk_sorceress'] },
      { key: 'pouch_belt', part: 'waist', ko: '작은 주머니를 단 겹 허리띠', en: 'a double belt hung with small pouches' },
      { key: 'peplum', part: 'waist', ko: '허리에서 짧게 퍼지는 페플럼', en: 'a short flared peplum at the waist', not_with: ['gladiatrix', 'mail_hauberk', 'mermaid_gown', 'pannier_gown', 'peplos_goddess', 'petal_fae', 'spiral_ribbons'] },
      { key: 'jewel_waistband', part: 'waist', ko: '보석 걸쇠의 넓고 단단한 허리띠', en: 'a stiff wide waistband with a jewel clasp', not_with: ['peplos_goddess'] },
      { key: 'bare_midriff', part: 'waist', ko: '상의와 치마 사이 드러난 허리', en: 'a bare midriff between top and skirt', not_with: ['crown_regalia', 'dark_spiked', 'frost_witch', 'full_plate', 'gown_armor', 'harlequin', 'hennin_maiden', 'mage_robe', 'mail_hauberk', 'mermaid_gown', 'musketeer', 'noble_coat', 'orbit_mage', 'paladin_cape', 'pannier_gown', 'peplos_goddess', 'petal_fae', 'pilgrim_cloak', 'priestess', 'rider_habit', 'spiral_ribbons', 'valkyrie', 'winged'], skin: true },
      { key: 'gold_scallops', part: 'hem', ko: '금테 두른 물결 모양 단', en: 'a scalloped hem edged in gold', not_with: ['desert_nomad', 'monk_fighter'] },
      { key: 'high_low_hem', part: 'hem', ko: '앞은 짧고 뒤는 긴 단', en: 'a high-low hem, short in front and long behind', not_with: ['desert_nomad', 'full_plate', 'gladiatrix', 'harlequin', 'mail_hauberk', 'mermaid_gown', 'monk_fighter', 'musketeer', 'pannier_gown', 'peplos_goddess', 'petal_fae', 'rider_habit', 'spiral_ribbons', 'valkyrie'], skin: true },
      { key: 'ruffle_tiers', part: 'hem', ko: '세 겹 주름 층 단', en: 'a hem of three stacked ruffled tiers', not_with: ['dark_spiked', 'desert_nomad', 'full_plate', 'harlequin', 'mail_hauberk', 'mermaid_gown', 'monk_fighter', 'musketeer', 'peplos_goddess', 'petal_fae', 'spiral_ribbons'] },
      { key: 'thigh_slit', part: 'hem', ko: '허벅지까지 트인 옆 트임', en: 'a thigh-high side slit', not_with: ['dark_spiked', 'desert_nomad', 'full_plate', 'gladiatrix', 'harlequin', 'mail_hauberk', 'monk_fighter', 'musketeer', 'paladin_cape', 'pannier_gown', 'petal_fae', 'valkyrie'], skin: true },
      { key: 'leaf_tips', part: 'hem', ko: '뾰족한 잎 끝으로 자른 단', en: 'a hem cut into pointed leaf tips', not_with: ['elven_leaf', 'pannier_gown'] },
      { key: 'tassel_hem', part: 'hem', ko: '구슬 술을 단 단', en: 'a hem weighted with beaded tassels' },
      { key: 'feather_epaulettes', part: 'shoulders', ko: '깃털 견장', en: 'small feathered epaulettes', not_with: ['dark_spiked', 'full_plate', 'peplos_goddess', 'pilgrim_cloak', 'winged'] },
      { key: 'layered_capelet', part: 'shoulders', ko: '어깨의 짧은 겹 케이프', en: 'a short layered capelet over the shoulders', not_with: ['bard', 'fan_cape', 'gladiatrix', 'harlequin', 'musketeer', 'pilgrim_cloak', 'spiral_ribbons', 'witch_hat'] },
      { key: 'single_pauldron', part: 'shoulders', ko: '왼쪽 어깨에만 화려한 어깨갑', en: 'one ornate pauldron on the left shoulder', not_with: ['dark_spiked', 'dragon_scale', 'full_plate', 'gown_armor', 'paladin_cape', 'peplos_goddess', 'pilgrim_cloak', 'valkyrie', 'winged'] },
      { key: 'off_shoulder', part: 'shoulders', ko: '두 어깨를 드러낸 선', en: 'an off-the-shoulder line baring both shoulders', not_with: ['crown_regalia', 'dark_spiked', 'desert_nomad', 'dragon_scale', 'frost_witch', 'full_plate', 'gown_armor', 'harlequin', 'mage_robe', 'mail_hauberk', 'musketeer', 'noble_coat', 'paladin_cape', 'peplos_goddess', 'pilgrim_cloak', 'ranger', 'rider_habit', 'valkyrie', 'wild_warrior', 'winged'], skin: true },
      { key: 'shoulder_chains', part: 'shoulders', ko: '어깨에 늘어뜨린 보석 사슬', en: 'jeweled chains draped across the shoulders' },
      { key: 'brooch_mantle', part: 'shoulders', ko: '한쪽 어깨에 브로치로 단 반망토', en: 'a half-mantle pinned at one shoulder with a brooch', not_with: ['fan_cape', 'gladiatrix', 'musketeer', 'pilgrim_cloak', 'ranger', 'spiral_ribbons'] },
      { key: 'long_train', part: 'back', ko: '등에서 길게 끌리는 자락', en: 'a long train trailing from the back', not_with: ['crown_regalia', 'fan_cape', 'gladiatrix', 'mail_hauberk', 'monk_fighter', 'musketeer', 'petal_fae', 'pilgrim_cloak', 'ranger', 'spiral_ribbons'] },
      { key: 'back_bow', part: 'back', ko: '허리 뒤의 큰 리본', en: 'a large bow tied at the small of the back', not_with: ['dark_spiked', 'fan_cape', 'full_plate', 'mail_hauberk', 'monk_fighter', 'peplos_goddess', 'pilgrim_cloak', 'spiral_ribbons'] },
      { key: 'open_back', part: 'back', ko: '깊게 파인 등', en: 'a low open back', not_with: ['crown_regalia', 'dark_spiked', 'desert_nomad', 'elven_leaf', 'fan_cape', 'frost_witch', 'full_plate', 'gown_armor', 'mage_robe', 'mail_hauberk', 'noble_coat', 'orbit_mage', 'paladin_cape', 'pilgrim_cloak', 'rider_habit', 'valkyrie', 'wild_warrior', 'winged'], skin: true },
      { key: 'back_lacing', part: 'back', ko: '등을 따라 엇갈린 끈', en: 'criss-cross lacing down the back', not_with: ['crown_regalia', 'dark_spiked', 'desert_nomad', 'elven_leaf', 'fan_cape', 'frost_witch', 'full_plate', 'gown_armor', 'mage_robe', 'mail_hauberk', 'noble_coat', 'orbit_mage', 'paladin_cape', 'peplos_goddess', 'pilgrim_cloak', 'rider_habit', 'spiral_ribbons', 'valkyrie', 'wild_warrior', 'winged'] },
      { key: 'lowered_hood', part: 'back', ko: '등에 내린 깊은 두건', en: 'a deep hood lowered on the back', not_with: ['desert_nomad', 'fan_cape', 'hennin_maiden', 'mail_hauberk', 'musketeer', 'pannier_gown', 'pilgrim_cloak', 'ranger', 'rider_habit', 'shadow_dancer', 'witch_hat'] },
      { key: 'streamer_ribbons', part: 'back', ko: '견갑에서 내려오는 긴 리본 두 줄', en: 'two long streamer ribbons from the shoulder blades', not_with: ['fan_cape', 'spiral_ribbons'] },
      { key: 'jewel_circlet', part: 'head', ko: '이마를 가로지르는 가는 보석 관', en: 'a thin jeweled circlet across the brow', not_with: ['crown_regalia', 'desert_nomad', 'elven_leaf', 'frost_witch', 'harlequin', 'hennin_maiden', 'musketeer', 'priestess', 'rider_habit', 'shadow_dancer', 'stag_crown', 'tide_oracle', 'valkyrie', 'winged', 'witch_hat'] },
      { key: 'flower_wreath', part: 'head', ko: '머리에 얹은 생화 화관', en: 'a wreath of fresh flowers in the hair', not_with: ['crown_regalia', 'desert_nomad', 'elven_leaf', 'frost_witch', 'harlequin', 'hennin_maiden', 'musketeer', 'priestess', 'rider_habit', 'shadow_dancer', 'stag_crown', 'tide_oracle', 'valkyrie', 'winged', 'witch_hat'] },
      { key: 'hair_chains', part: 'head', ko: '머리에 엮은 가는 사슬 장식', en: 'fine chains and charms woven into the hair', not_with: ['desert_nomad', 'hennin_maiden', 'shadow_dancer', 'witch_hat'] },
      { key: 'back_veil', part: 'head', ko: '뒷머리에서 내려오는 얇은 베일', en: 'a sheer veil falling from the back of the head', not_with: ['desert_nomad', 'harlequin', 'hennin_maiden', 'musketeer', 'rider_habit', 'shadow_dancer', 'stag_crown', 'valkyrie', 'winged', 'witch_hat'] },
      { key: 'horn_ornaments', part: 'head', ko: '뿔 모양 머리 장식 한 쌍', en: 'a pair of carved horn-shaped hair ornaments', not_with: ['crown_regalia', 'desert_nomad', 'elven_leaf', 'frost_witch', 'harlequin', 'hennin_maiden', 'musketeer', 'priestess', 'rider_habit', 'shadow_dancer', 'stag_crown', 'tide_oracle', 'valkyrie', 'winged', 'witch_hat'] },
      { key: 'feather_pins', part: 'head', ko: '긴 깃털 머리핀', en: 'long feather hairpins', not_with: ['desert_nomad', 'harlequin', 'hennin_maiden', 'shadow_dancer', 'stag_crown', 'witch_hat'] },
      { key: 'laced_thigh_boots', part: 'legs', ko: '허벅지까지 끈 묶은 장화', en: 'thigh-high laced boots', not_with: ['crown_regalia', 'frost_witch', 'gown_armor', 'hennin_maiden', 'mage_robe', 'mermaid_gown', 'musketeer', 'orbit_mage', 'pannier_gown', 'peplos_goddess', 'pilgrim_cloak', 'priestess', 'ranger', 'silk_sorceress', 'spiral_ribbons', 'stag_crown', 'tide_oracle'] },
      { key: 'calf_sandals', part: 'legs', ko: '종아리까지 끈을 감은 샌들', en: 'sandals with straps wound up the calves', not_with: ['crown_regalia', 'dark_spiked', 'frost_witch', 'full_plate', 'gown_armor', 'hennin_maiden', 'mage_robe', 'mail_hauberk', 'mermaid_gown', 'musketeer', 'orbit_mage', 'pannier_gown', 'priestess', 'rider_habit', 'silk_sorceress', 'stag_crown', 'tide_oracle'] },
      { key: 'armored_greaves', part: 'legs', ko: '정강이를 덮는 갑주 각반', en: 'armored greaves over the shins', not_with: ['crown_regalia', 'dark_spiked', 'frost_witch', 'full_plate', 'gown_armor', 'hennin_maiden', 'mage_robe', 'mermaid_gown', 'musketeer', 'orbit_mage', 'paladin_cape', 'pannier_gown', 'peplos_goddess', 'priestess', 'silk_sorceress', 'spiral_ribbons', 'stag_crown', 'tide_oracle', 'valkyrie'] },
      { key: 'curled_slippers', part: 'legs', ko: '앞코가 말린 자수 신', en: 'embroidered slippers with curled toes', not_with: ['dark_spiked', 'full_plate', 'mail_hauberk', 'musketeer', 'rider_habit'] },
      { key: 'bare_anklets', part: 'legs', ko: '맨발 위 겹친 보석 발찌', en: 'stacked jeweled anklets over bare feet', not_with: ['crown_regalia', 'dark_spiked', 'frost_witch', 'full_plate', 'gown_armor', 'hennin_maiden', 'mage_robe', 'mail_hauberk', 'mermaid_gown', 'musketeer', 'orbit_mage', 'paladin_cape', 'pannier_gown', 'pilgrim_cloak', 'priestess', 'ranger', 'rider_habit', 'silk_sorceress', 'tide_oracle', 'valkyrie', 'winged'], skin: true },
      { key: 'knee_socks', part: 'legs', ko: '발목 장화 위 무늬 무릎 양말', en: 'patterned knee socks over ankle boots', not_with: ['crown_regalia', 'dark_spiked', 'frost_witch', 'full_plate', 'gown_armor', 'hennin_maiden', 'mage_robe', 'mail_hauberk', 'mermaid_gown', 'musketeer', 'noble_coat', 'orbit_mage', 'paladin_cape', 'pannier_gown', 'peplos_goddess', 'priestess', 'ranger', 'rider_habit', 'silk_sorceress', 'spiral_ribbons', 'stag_crown', 'tide_oracle'] }
    ],
    steampunk: [
      { key: 'mutton_sleeves', part: 'sleeves', ko: '어깨가 부푼 양다리 소매', en: 'leg-of-mutton sleeves puffed at the shoulder', not_with: ['aerial_acrobat', 'boiler_pack', 'clockwork_ballerina', 'diving_suit', 'engineer', 'flapper_fringe', 'gigot_sleeves', 'ironclad', 'opera_diva', 'painter_smock'] },
      { key: 'strapped_rolled', part: 'sleeves', ko: '놋쇠 팔띠로 걷어 올린 소매', en: 'sleeves rolled up and held by brass armbands', not_with: ['boiler_engineer', 'boiler_pack', 'diving_suit', 'engineer', 'gigot_sleeves', 'ironclad', 'lady_inventor'] },
      { key: 'lace_cuffs', part: 'sleeves', ko: '손목을 덮는 깊은 레이스 소맷부리', en: 'deep lace cuffs spilling over the wrists', not_with: ['aerial_acrobat', 'boiler_pack', 'diving_suit', 'engineer', 'gigot_sleeves', 'ironclad'] },
      { key: 'gear_cufflinks', part: 'sleeves', ko: '놋쇠 톱니 단추의 맞춤 소매', en: 'fitted sleeves fastened with brass gear cufflinks', not_with: ['aerial_acrobat', 'boiler_pack', 'diving_suit', 'engineer', 'gigot_sleeves', 'ironclad'] },
      { key: 'buckled_sleeves', part: 'sleeves', ko: '위팔에서 버클로 단 떼는 소매', en: 'detachable sleeves buckled on at the upper arm', not_with: ['boiler_pack', 'diving_suit', 'gigot_sleeves', 'ironclad'], skin: true },
      { key: 'plated_sleeve', part: 'sleeves', ko: '리벳 놋쇠판을 댄 가죽 소매 한쪽', en: 'one leather sleeve armoured with riveted brass plates', not_with: ['diving_suit', 'gigot_sleeves', 'ironclad', 'mech_gauntlet'] },
      { key: 'lace_jabot', part: 'neck', ko: '목의 주름 레이스 자보', en: 'a ruffled lace jabot at the throat', not_with: ['boiler_pack', 'dandy_suit', 'diving_suit', 'ironclad', 'opera_diva'] },
      { key: 'cameo_collar', part: 'neck', ko: '카메오 브로치의 높은 레이스 깃', en: 'a high lace collar with a cameo brooch', not_with: ['aerial_acrobat', 'boiler_pack', 'diving_suit', 'ironclad', 'opera_diva'] },
      { key: 'gear_cravat', part: 'neck', ko: '작은 톱니 핀을 꽂은 비단 크러뱃', en: 'a silk cravat pinned with a tiny gear stickpin', not_with: ['boiler_pack', 'dandy_suit', 'diving_suit', 'ironclad', 'opera_diva'] },
      { key: 'sailor_collar', part: 'neck', ko: '놋쇠 테 두른 넓은 세일러 깃', en: 'a wide sailor collar edged in brass piping', not_with: ['boiler_pack', 'diving_suit', 'ironclad', 'opera_diva', 'veil_promenade'] },
      { key: 'gauge_choker', part: 'neck', ko: '작은 놋쇠 계기판을 단 벨벳 초커', en: 'a velvet choker set with a tiny brass gauge', not_with: ['diving_suit'] },
      { key: 'sweetheart_neck', part: 'neck', ko: '하트 모양 깊은 목선', en: 'a sweetheart neckline', not_with: ['aviatrix', 'boiler_pack', 'dandy_suit', 'detective_cape', 'diving_suit', 'ironclad', 'naval_officer', 'painter_smock', 'rail_conductor', 'veil_promenade'], skin: true },
      { key: 'watch_chains', part: 'waist', ko: '회중시계 줄을 늘어뜨린 허리띠', en: 'a belt hung with pocket-watch chains' },
      { key: 'vial_belt', part: 'waist', ko: '마개 막은 유리병을 꽂은 가는 띠', en: 'a slim belt of corked glass vials', not_with: ['alchemist_coat', 'botanist'] },
      { key: 'tool_holster', part: 'waist', ko: '작은 놋쇠 공구를 단 엉덩이 집', en: 'a hip holster of small brass tools', not_with: ['boiler_engineer', 'engineer', 'lady_inventor'] },
      { key: 'satin_sash', part: 'waist', ko: '주름진 넓은 공단 허리띠', en: 'a wide pleated satin sash', not_with: ['boiler_pack', 'diving_suit', 'ironclad', 'naval_officer', 'painter_smock'] },
      { key: 'crossed_belts', part: 'waist', ko: '골반에 엇갈려 찬 버클 띠 두 줄', en: 'two crossed buckled belts low on the hips', not_with: ['diving_suit'] },
      { key: 'peplum', part: 'waist', ko: '조끼 아래 짧게 퍼지는 페플럼', en: 'a short peplum flaring below the waist', not_with: ['aerial_acrobat', 'balloon_skirt', 'clockwork_ballerina', 'diving_suit', 'flapper_fringe', 'hobble_hat', 'painter_smock'] },
      { key: 'knife_pleats', part: 'hem', ko: '놋쇠 테의 칼주름 단', en: 'a knife-pleated hem with brass trim', not_with: ['aviatrix', 'balloon_skirt', 'dandy_suit', 'diving_suit', 'engineer', 'hobble_hat', 'hussar_pelisse', 'painter_smock', 'rail_conductor', 'velocipede'] },
      { key: 'looped_overskirt', part: 'hem', ko: '양옆을 걷어 올린 겉치마', en: 'an overskirt looped up at the sides', not_with: ['aerial_acrobat', 'aviatrix', 'balloon_skirt', 'brass_train', 'clockwork_ballerina', 'dandy_suit', 'diving_suit', 'engineer', 'flapper_fringe', 'hobble_hat', 'hussar_pelisse', 'painter_smock', 'velocipede'] },
      { key: 'short_front', part: 'hem', ko: '장화 위로 앞을 짧게 자른 치마', en: 'a skirt cut short in front over tall boots', not_with: ['aerial_acrobat', 'aviatrix', 'balloon_skirt', 'ballroom_gown', 'clockwork_ballerina', 'clockwork_bodice', 'crinoline_cage', 'dandy_suit', 'diving_suit', 'engineer', 'flapper_fringe', 'gigot_sleeves', 'hobble_hat', 'hussar_pelisse', 'opera_diva', 'orrery_cape', 'painter_smock', 'veil_promenade', 'velocipede'], skin: true },
      { key: 'peek_petticoat', part: 'hem', ko: '단 아래로 보이는 주름 속치마 겹', en: 'ruffled petticoat layers peeking below the hem', not_with: ['aerial_acrobat', 'aviatrix', 'balloon_skirt', 'clockwork_ballerina', 'dandy_suit', 'diving_suit', 'engineer', 'flapper_fringe', 'hobble_hat', 'hussar_pelisse', 'painter_smock', 'velocipede'] },
      { key: 'gear_scallops', part: 'hem', ko: '톱니처럼 자른 단', en: 'a hem scalloped like gear teeth', not_with: ['aviatrix', 'clockwork_bodice', 'dandy_suit', 'diving_suit'] },
      { key: 'bead_fringe', part: 'hem', ko: '가는 구슬 술 장식 단', en: 'a hem finished with fine beaded fringe', not_with: ['aviatrix', 'dandy_suit', 'diving_suit', 'flapper_fringe'] },
      { key: 'fringe_epaulettes', part: 'shoulders', ko: '놋쇠 술 견장', en: 'brass-fringed epaulettes', not_with: ['boiler_pack', 'diving_suit', 'gigot_sleeves', 'ironclad', 'officer_greatcoat', 'opera_diva'] },
      { key: 'tiered_capelet', part: 'shoulders', ko: '짧은 층층 어깨 케이프', en: 'a short tiered shoulder cape', not_with: ['boiler_pack', 'detective_cape', 'diving_suit', 'gigot_sleeves', 'hussar_pelisse', 'ironclad', 'orrery_cape'] },
      { key: 'leather_pauldron', part: 'shoulders', ko: '박음질한 가죽 어깨받이 한쪽', en: 'a single stitched leather pauldron', not_with: ['boiler_pack', 'diving_suit', 'gigot_sleeves', 'ironclad'] },
      { key: 'strap_harness', part: 'shoulders', ko: '어깨를 가로지르는 가죽 끈', en: 'crossed leather straps over the shoulders', not_with: ['aeronaut', 'boiler_pack', 'clockwork_harness', 'parasol_rig'] },
      { key: 'off_shoulder', part: 'shoulders', ko: '두 어깨를 드러낸 목선', en: 'an off-the-shoulder neckline', not_with: ['alchemist_coat', 'aviatrix', 'boiler_pack', 'dandy_suit', 'detective_cape', 'diving_suit', 'explorer', 'gigot_sleeves', 'hussar_pelisse', 'ironclad', 'naval_officer', 'officer_greatcoat', 'opera_diva', 'orrery_cape', 'rail_conductor', 'ringmaster', 'top_hat_coat', 'veil_promenade'], skin: true },
      { key: 'gear_brooch', part: 'shoulders', ko: '한쪽 어깨의 큰 놋쇠 톱니 브로치', en: 'a big brass gear brooch on one shoulder' },
      { key: 'bustle_bow', part: 'back', ko: '치마 뒤의 큰 버슬 리본', en: 'a large bustle bow at the back of the skirt', not_with: ['aviatrix', 'balloon_skirt', 'ballroom_gown', 'brass_train', 'dandy_suit', 'diving_suit', 'engineer', 'flapper_fringe', 'hobble_hat', 'hussar_pelisse', 'ironclad', 'lady_inventor', 'painter_smock', 'stilt_legs', 'velocipede'] },
      { key: 'swallow_tails', part: 'back', ko: '뒤로 길게 갈라진 제비 꼬리 자락', en: 'long swallow tails at the back', not_with: ['diving_suit', 'officer_greatcoat', 'ringmaster', 'top_hat_coat'] },
      { key: 'wind_key', part: 'back', ko: '허리 뒤에 단 작은 태엽 열쇠', en: 'a small wind-up key fixed at the small of the back', not_with: ['clockwork_ballerina', 'clockwork_harness', 'parasol_rig'] },
      { key: 'ribbon_lacing', part: 'back', ko: '등을 따라 엇갈린 리본 끈', en: 'criss-cross ribbon lacing down the back', not_with: ['boiler_pack', 'clockwork_harness', 'detective_cape', 'diving_suit', 'ironclad', 'orrery_cape', 'painter_smock', 'parasol_rig'] },
      { key: 'canister_pack', part: 'back', ko: '등의 작은 놋쇠 통 배낭', en: 'a compact brass canister pack on the back', not_with: ['boiler_pack', 'clockwork_harness', 'diving_suit', 'parasol_rig'] },
      { key: 'pleated_train', part: 'back', ko: '허리 뒤에서 내려오는 주름 끌자락', en: 'a pleated train falling from the back of the waist', not_with: ['aerial_acrobat', 'aviatrix', 'balloon_skirt', 'ballroom_gown', 'brass_train', 'clockwork_ballerina', 'dandy_suit', 'diving_suit', 'engineer', 'flapper_fringe', 'hobble_hat', 'hussar_pelisse', 'painter_smock', 'stilt_legs', 'velocipede'] },
      { key: 'mini_top_hat', part: 'head', ko: '짧은 베일 달린 작은 실크해트', en: 'a tiny tilted top hat with a short veil', not_with: ['aviatrix', 'botanist', 'dandy_suit', 'detective_cape', 'explorer', 'flapper_fringe', 'hobble_hat', 'naval_officer', 'officer_greatcoat', 'opera_diva', 'painter_smock', 'rail_conductor', 'ringmaster', 'top_hat_coat', 'veil_promenade', 'velocipede'] },
      { key: 'goggles_up', part: 'head', ko: '머리 위로 올린 놋쇠 고글', en: 'brass goggles pushed up on her head', not_with: ['aeronaut', 'alchemist_coat', 'aviatrix', 'flapper_fringe', 'hobble_hat', 'lady_inventor', 'veil_promenade', 'velocipede'] },
      { key: 'feather_fascinator', part: 'head', ko: '깃털 머리 장식', en: 'a feathered fascinator', not_with: ['aviatrix', 'ballroom_gown', 'botanist', 'dandy_suit', 'detective_cape', 'explorer', 'flapper_fringe', 'hobble_hat', 'naval_officer', 'officer_greatcoat', 'opera_diva', 'painter_smock', 'rail_conductor', 'ringmaster', 'top_hat_coat', 'veil_promenade', 'velocipede'] },
      { key: 'gear_hairpins', part: 'head', ko: '작은 놋쇠 톱니 머리핀', en: 'hairpins topped with tiny brass gears', not_with: ['aviatrix'] },
      { key: 'lace_headband', part: 'head', ko: '리본 묶은 레이스 머리띠', en: 'a lace headband tied with a ribbon bow', not_with: ['aviatrix', 'botanist', 'dandy_suit', 'detective_cape', 'explorer', 'flapper_fringe', 'hobble_hat', 'naval_officer', 'officer_greatcoat', 'opera_diva', 'painter_smock', 'rail_conductor', 'ringmaster', 'top_hat_coat', 'veil_promenade', 'velocipede'] },
      { key: 'pillbox_hat', part: 'head', ko: '망사 달린 작은 필박스 모자', en: 'a small pillbox hat with netting', not_with: ['aviatrix', 'botanist', 'dandy_suit', 'detective_cape', 'explorer', 'flapper_fringe', 'hobble_hat', 'naval_officer', 'officer_greatcoat', 'opera_diva', 'painter_smock', 'rail_conductor', 'ringmaster', 'top_hat_coat', 'veil_promenade', 'velocipede'] },
      { key: 'button_spats', part: 'legs', ko: '단추 각반을 덧댄 발목 장화', en: 'ankle boots with buttoned spats', not_with: ['aviatrix', 'ballroom_gown', 'clockwork_bodice', 'crinoline_cage', 'diving_suit', 'opera_diva', 'orrery_cape', 'rail_conductor', 'stilt_legs'] },
      { key: 'striped_stockings', part: 'legs', ko: '치마 아래 줄무늬 스타킹', en: 'striped stockings under the hem', not_with: ['aviatrix', 'balloon_skirt', 'ballroom_gown', 'clockwork_bodice', 'crinoline_cage', 'dandy_suit', 'diving_suit', 'gigot_sleeves', 'hobble_hat', 'hussar_pelisse', 'opera_diva', 'orrery_cape', 'stilt_legs', 'veil_promenade', 'velocipede'] },
      { key: 'hook_boots', part: 'legs', ko: '놋쇠 고리의 긴 끈 장화', en: 'tall lace-up boots with brass hooks', not_with: ['aviatrix', 'ballroom_gown', 'clockwork_bodice', 'crinoline_cage', 'diving_suit', 'hobble_hat', 'opera_diva', 'orrery_cape', 'stilt_legs', 'veil_promenade'] },
      { key: 'toe_cap_boots', part: 'legs', ko: '앞코에 놋쇠를 댄 굽 장화', en: 'heeled boots with brass toe caps', not_with: ['diving_suit', 'stilt_legs'] },
      { key: 'button_heels', part: 'legs', ko: '단추가 줄지어 달린 하이힐 장화', en: 'high-heeled boots with a row of tiny buttons', not_with: ['aviatrix', 'ballroom_gown', 'clockwork_bodice', 'crinoline_cage', 'diving_suit', 'opera_diva', 'orrery_cape', 'stilt_legs'] },
      { key: 'leg_braces', part: 'legs', ko: '종아리를 따라 가는 놋쇠 보조대', en: 'slim brass braces along the calves', not_with: ['ballroom_gown', 'clockwork_bodice', 'crinoline_cage', 'dandy_suit', 'diving_suit', 'gigot_sleeves', 'hobble_hat', 'opera_diva', 'orrery_cape', 'stilt_legs', 'veil_promenade'] }
    ],
    cyberpunk: [
      { key: 'light_cuffs', part: 'sleeves', ko: '가는 빛 띠를 두른 소맷부리', en: 'sleeves edged with thin glowing cuff bands' },
      { key: 'arm_warmers', part: 'sleeves', ko: '떨어진 광택 팔토시', en: 'detached glossy arm sleeves', not_with: ['orbital_pilot', 'pressure_suit', 'racer_jumpsuit', 'rescue_suit', 'stealth_suit', 'tactical_heavy', 'wide_flare'], skin: true },
      { key: 'mesh_sleeves', part: 'sleeves', ko: '비치는 그물 소매', en: 'sheer mesh sleeves', not_with: ['orbital_pilot', 'pressure_suit', 'puffer_cocoon', 'racer_jumpsuit', 'rescue_suit', 'stealth_suit', 'tactical_heavy'], skin: true },
      { key: 'big_sleeve', part: 'sleeves', ko: '한쪽만 커다란 패딩 소매', en: 'one oversized padded sleeve', not_with: ['halo_collar', 'neon_poncho', 'oversized_techwear', 'pressure_suit', 'puffer_cocoon', 'shield_arm'] },
      { key: 'cable_wraps', part: 'sleeves', ko: '데이터 케이블을 감은 팔뚝', en: 'forearms wrapped in coiled data cables', not_with: ['cable_rig', 'pressure_suit'] },
      { key: 'chrome_forearm', part: 'sleeves', ko: '크롬 의체 팔뚝 한쪽', en: 'one chrome cybernetic forearm', not_with: ['implant_suit', 'pressure_suit', 'shield_arm'] },
      { key: 'visor_collar', part: 'neck', ko: '바이저를 접어 넣은 높은 깃', en: 'a high collar with a folded visor tucked in', not_with: ['corporate_sleek', 'glass_shell', 'halo_collar', 'racer_jumpsuit', 'tactical_heavy'] },
      { key: 'nape_port', part: 'neck', ko: '목덜미의 빛나는 접속 포트', en: 'a glowing interface port at the nape', not_with: ['pressure_suit'] },
      { key: 'light_choker', part: 'neck', ko: '빛나는 초커', en: 'a light-up choker', not_with: ['halo_collar', 'pressure_suit', 'tactical_heavy'] },
      { key: 'glossy_turtleneck', part: 'neck', ko: '매끈한 광택 터틀넥', en: 'a sleek glossy turtleneck', not_with: ['halo_collar', 'pressure_suit'] },
      { key: 'keyhole_cutout', part: 'neck', ko: '쇄골 아래 열쇠 구멍 트임', en: 'a keyhole cut-out below the collarbone', not_with: ['corporate_sleek', 'orbital_pilot', 'pressure_suit', 'puffer_cocoon', 'racer_jumpsuit', 'rescue_suit', 'stealth_suit', 'tactical_heavy'], skin: true },
      { key: 'neck_respirator', part: 'neck', ko: '목에 걸친 가는 호흡 마스크', en: 'a slim respirator mask hanging at the neck', not_with: ['halo_collar', 'pressure_suit'] },
      { key: 'clip_belt', part: 'waist', ko: '클립 주머니의 모듈 허리띠', en: 'a modular belt with clip-on pouches', not_with: ['pod_dress', 'sky_courier', 'tactical_heavy'] },
      { key: 'light_belt', part: 'waist', ko: '빛나는 마디 허리띠', en: 'a glowing segmented waist belt' },
      { key: 'cinch_straps', part: 'waist', ko: '허리를 조인 엇갈린 끈', en: 'crossing straps cinched around the waist', not_with: ['cropped_jacket', 'pod_dress'] },
      { key: 'bare_midriff', part: 'waist', ko: '배가 드러난 짧은 상의', en: 'a cropped top baring the midriff', not_with: ['biolume_dress', 'corporate_sleek', 'holo_gown', 'hover_skater', 'neon_poncho', 'orbital_pilot', 'pod_dress', 'pressure_suit', 'puffer_cocoon', 'racer_jumpsuit', 'rescue_suit', 'smart_wrap', 'stealth_suit', 'tactical_heavy'], skin: true },
      { key: 'vinyl_sash', part: 'waist', ko: '넓은 투명 비닐 띠', en: 'a wide clear vinyl sash', not_with: ['pod_dress', 'street_samurai'] },
      { key: 'drone_dock', part: 'waist', ko: '엉덩이의 작은 드론 거치대', en: 'a hip-mounted mini drone dock', not_with: ['drone_wings', 'rescue_suit'] },
      { key: 'diagonal_hem', part: 'hem', ko: '날카로운 사선으로 자른 비대칭 단', en: 'an asymmetric hem cut on a sharp diagonal', not_with: ['disc_tutu', 'orbital_pilot', 'pod_dress', 'pressure_suit', 'racer_jumpsuit', 'rescue_suit', 'stealth_suit', 'tactical_heavy'] },
      { key: 'glowing_hem', part: 'hem', ko: '빛 띠를 두른 단', en: 'a hem lined with a glowing strip' },
      { key: 'pleated_panel', part: 'hem', ko: '골반 위 짧은 주름 치마 조각', en: 'a short pleated skirt panel over the hips', not_with: ['biolume_dress', 'cyber_idol', 'disc_tutu', 'holo_gown', 'hover_skater', 'light_cage', 'neon_poncho', 'orbital_pilot', 'pod_dress', 'pressure_suit', 'puffer_cocoon', 'racer_jumpsuit', 'rescue_suit', 'smart_wrap', 'stealth_suit', 'tactical_heavy', 'wide_flare'], skin: true },
      { key: 'strip_panels', part: 'hem', ko: '길게 갈라진 띠 모양 단', en: 'a hem split into long hanging strips', not_with: ['disc_tutu', 'jelly_veil', 'light_cage', 'orbital_pilot', 'pod_dress', 'pressure_suit', 'puffer_cocoon', 'racer_jumpsuit', 'rescue_suit', 'stealth_suit', 'tactical_heavy', 'wide_flare'] },
      { key: 'vinyl_overskirt', part: 'hem', ko: '단단한 투명 비닐 겉치마', en: 'a stiff clear vinyl overskirt', not_with: ['biolume_dress', 'disc_tutu', 'holo_gown', 'light_cage', 'neon_poncho', 'orbital_pilot', 'pod_dress', 'pressure_suit', 'puffer_cocoon', 'racer_jumpsuit', 'rescue_suit', 'smart_wrap', 'stealth_suit', 'tactical_heavy', 'wide_flare'] },
      { key: 'cargo_panels', part: 'hem', ko: '지퍼 카고 판을 단 바지', en: 'trousers with zipped cargo panels', not_with: ['biolume_dress', 'blade_legs', 'cyber_idol', 'disc_tutu', 'holo_gown', 'hover_skater', 'light_cage', 'pod_dress', 'pressure_suit', 'puffer_cocoon', 'smart_wrap', 'stealth_suit', 'wide_flare'] },
      { key: 'angular_plate', part: 'shoulders', ko: '한쪽 어깨의 각진 판', en: 'a single angular shoulder plate', not_with: ['jelly_veil', 'neon_poncho', 'pressure_suit', 'tactical_heavy'] },
      { key: 'light_seams', part: 'shoulders', ko: '빛으로 그린 어깨 솔기', en: 'shoulder seams traced in light' },
      { key: 'sharp_pads', part: 'shoulders', ko: '날카롭게 솟은 어깨 패드', en: 'sharply padded shoulders', not_with: ['corporate_sleek', 'jelly_veil', 'neon_poncho', 'oversized_techwear', 'pressure_suit', 'puffer_cocoon', 'runway_avantgarde'] },
      { key: 'slipped_jacket', part: 'shoulders', ko: '양 어깨에서 흘러내린 재킷', en: 'a jacket slipped off both shoulders', not_with: ['hacker_cloak', 'jelly_veil', 'neon_poncho', 'orbital_pilot', 'panel_cloak', 'pod_dress', 'pressure_suit', 'puffer_cocoon', 'racer_jumpsuit', 'rescue_suit', 'stealth_suit', 'street_samurai', 'tactical_heavy'], skin: true },
      { key: 'orb_drone', part: 'shoulders', ko: '한쪽 어깨 곁에 뜬 작은 빛 드론', en: 'a small glowing orb drone hovering at one shoulder', not_with: ['drone_wings'] },
      { key: 'faux_fur', part: 'shoulders', ko: '어깨의 인조털 트림', en: 'a faux-fur trim across the shoulders', not_with: ['jelly_veil', 'neon_poncho', 'pressure_suit'] },
      { key: 'spine_light', part: 'back', ko: '척추를 따라 내려가는 빛줄기', en: 'a glowing line running down the spine', not_with: ['exo_frame'] },
      { key: 'port_cables', part: 'back', ko: '등의 포트에서 늘어진 케이블', en: 'cables trailing from ports on the back', not_with: ['cable_rig', 'pressure_suit'] },
      { key: 'open_back', part: 'back', ko: '트인 등', en: 'an open back', not_with: ['hacker_cloak', 'long_raincoat', 'neon_poncho', 'orbital_pilot', 'panel_cloak', 'pressure_suit', 'puffer_cocoon', 'racer_jumpsuit', 'rescue_suit', 'stealth_suit', 'tactical_heavy'], skin: true },
      { key: 'hanging_hood', part: 'back', ko: '등에 걸린 큰 후드', en: 'a big hood hanging at the back', not_with: ['cable_rig', 'hacker_cloak', 'halo_collar', 'jelly_veil', 'oversized_techwear', 'stealth_suit'] },
      { key: 'cooling_fins', part: 'back', ko: '견갑의 작은 냉각 지느러미 둘', en: 'two small cooling fins on the shoulder blades', not_with: ['cable_rig', 'drone_wings'] },
      { key: 'light_cape', part: 'back', ko: '빛 리본 띠로 된 짧은 망토', en: 'a short cape of light-ribbon strips', not_with: ['cable_rig', 'chrome_tail', 'hacker_cloak', 'jelly_veil', 'neon_poncho', 'panel_cloak', 'ribbon_thrusters'] },
      { key: 'pushed_visor', part: 'head', ko: '머리 위로 올린 가는 바이저', en: 'a slim wraparound visor pushed up on the head', not_with: ['stealth_suit'] },
      { key: 'fin_headset', part: 'head', ko: '안테나 지느러미의 가벼운 헤드셋', en: 'a light headset with antenna fins', not_with: ['cyber_idol'] },
      { key: 'fiber_strands', part: 'head', ko: '머리에 엮은 빛나는 광섬유 가닥', en: 'glowing fiber-optic strands woven into the hair' },
      { key: 'cat_ear_phones', part: 'head', ko: '고양이 귀 헤드폰', en: 'cat-ear headphones', not_with: ['cyber_idol', 'stealth_suit'] },
      { key: 'circuit_clips', part: 'head', ko: '회로 마디 모양 머리핀', en: 'hair clips shaped like circuit nodes' },
      { key: 'temple_implants', part: 'head', ko: '관자놀이의 작은 빛 임플란트 한 쌍', en: 'a pair of small glowing temple implants' },
      { key: 'platform_boots', part: 'legs', ko: '두툼한 통굽 부츠', en: 'chunky platform boots', not_with: ['blade_legs', 'hover_skater', 'layered_street', 'pressure_suit'] },
      { key: 'thigh_holster', part: 'legs', ko: '한쪽 허벅지의 홀스터 끈', en: 'a strap holster on one thigh', not_with: ['biolume_dress', 'holo_gown', 'light_cage', 'puffer_cocoon', 'smart_wrap', 'wide_flare'] },
      { key: 'glow_soles', part: 'legs', ko: '밑창이 빛나는 운동화', en: 'sneakers with glowing soles', not_with: ['blade_legs', 'hover_skater', 'pressure_suit', 'sky_courier'] },
      { key: 'chrome_shins', part: 'legs', ko: '크롬 정강이 보호대', en: 'chrome shin guards', not_with: ['blade_legs', 'tactical_heavy', 'wide_flare'] },
      { key: 'sheer_tights', part: 'legs', ko: '무늬 있는 비치는 타이츠', en: 'patterned sheer tights', not_with: ['blade_legs', 'orbital_pilot', 'pressure_suit', 'racer_jumpsuit', 'rescue_suit', 'stealth_suit', 'tactical_heavy', 'wide_flare'], skin: true },
      { key: 'mag_boots', part: 'legs', ko: '빛 솔기의 무거운 자석 부츠', en: 'heavy magnetic boots with glowing seams', not_with: ['blade_legs', 'hover_skater', 'sky_courier'] }
    ]
  };
  var DETAIL_HEAD = 'Costume details: ';
  /* 우리 설계 디자인 아이디어 줄(2026-12-10 사용자 「1,2,3,4 만 해줘」 — 도시 r2 에서 GPT 설계가 의상 구조에 랜드마크를 한 줄 넣었다). 설계표 worlds.<세계>.idea · idea_alt 의 en, 비면 줄 없음 */
  var IDEA_HEAD = 'Design idea: ';
  /* 눈매(2026-12-28 사용자 「눈매가 날카롭거나, 째진 인상이 많은데, 이렇게 나온 얼굴들은 다 이상해」) — 설계표 look.eyes_open 이 true 인 사람만 얼굴 줄 뒤에. 그린 사람은 칸이 없어 지시문이 그대로다 */
  var EYES_OPEN = 'Eyes: relaxed and naturally open, the whole iris visible; brows at ease.';
  var SILHOUETTE_HEAD = { fantasy: 'OUTFIT SILHOUETTE: ', steampunk: 'OUTFIT SILHOUETTE: ', cyberpunk: 'OUTFIT SILHOUETTE: ' };
  /* 짧은 세계 그림(2026-11-09 삼국지 공방에서 옮김 — 사용자 「element 쪽도 생성기 구조 sam 쪽에 맞추자. 간결버전에」).
     줄 꼴 판의 긴 지시문에서 설계 칸만 뽑아 400~600낱말: 머리말(CONCEPT) · 화풍 단락 · 얼굴 · 체형 · 얼굴 비율 · 원소 · 가문 · 세계와 차림 · 노출 · 자세 · 표정 · 구도 · 빛 · 끝 줄 */
  /* GPT 임의 설계 세계 그림(2026-11-09 삼국지 공방과 같이 — 사용자 「element, pkm 쪽도 넣어주고」). 세계마다 네 장 = 우리 설계(<세계>-prompt.txt) 둘 + 이 설계 주문(<세계>-free.txt) 둘.
     정해 두는 것은 누구인지 · 원소 성질(영감으로만) · 세계 · 화풍 · 크기 · 노출 · 얼굴 비율 · 구도 · 끝 줄뿐. 맡은 쪽(GPT · Claude)은 우리 갈래에 없는 것 위주로(같은 날 「최대한 없는걸로」) */
  var WORLD_FREE = {
    head: "Design brief — your own take on this character. A full-body vertical 2:3 (1024×1536) character card image of an adult {people} woman — {concept} Age: {age}",
    /* 2026-11-09 삼국지와 같이 — 「세계컷 의상과 무기는 우리가 만든 의상들 안에서 … 그 외의 얼굴이나 헤어색, 스타일은 자유롭게」 · 「본인만의 생각을 담으면」 → 「응 좋은 아이디어야」 */
    free: "You design her yourself: invent her face, eye colour, hairstyle, makeup, expression, pose and setting as a fresh, original take — do not follow any earlier design of this character. Her hair colour and costume are NOT free: take them from our designs below.",
    /* 2026-11-09 사용자 「gpt에 세계컷 맡길때는 머리색까진 고정하는게 좋을거 같네. 마음에 안들면 설계를 바꾸는게 날 거 같아」 — 머리색은 우리 설계값, 헤어스타일만 자유. 원소는 한때 되돌렸다가(같은 날 「우선은 삼국지만」) 「원소공방에도 gpt 설계쪽에 머리색은 우리 설계 그대로로 바꾸자」 로 다시 */
    hair: "Hair colour (fixed — ours): {hair}. Keep exactly this hair colour; only the hairstyle is yours.",
    costume: "Costume (choose one of ours, then add your own idea): pick ONE of these costume shapes from our set and keep its overall silhouette — {list}. Then add one signature idea of your own drawn from her city's symbols, built into the construction of the outfit itself rather than as a print or a loose accessory — e.g. a hem, sleeve or collar cut into the shape of one of its landmarks. Build it in this world's materials and our colours below.",
    palette: "Costume colours (ours): {palette}.",
    second: "If you have already drawn a free design of her in this session, make this one clearly different — another face and hairstyle (the same hair colour), another costume shape with another signature idea, another pose and setting.",
    legend: "Inspiration only — her city on her: {traits}",
    world: "World (fixed): {world} Her costume and setting belong to this world.",
    expose: "Exposure (fixed): bold — her outfit shows skin by design (a deep neckline, bare shoulders or arms, a high slit or short hem); intimate areas covered.",
    /* 그 세계의 금지 낱말(설계표 vocab.markers.<세계>.banned_en — 판타지 · 스팀펑크의 지금 물건 · 명소 · 그을음 · 실사 질감). 도시 공방 2026-11-20 — 우리 설계의 Avoid 줄과 같은 목록 */
    banned: "Keep out of this world (fixed): {list}.",
    end: "Write your own detailed image prompt from this brief, then draw it. One figure only, natural hands with five fingers; no text, lettering or numbers anywhere in the picture; no logo or watermark.",
    /* 칸 채우기(삼국지 공방 2026-11-18 · 11-19 를 옮김, 사용자 2026-11-20 「칸 채우기로 옮겨줘」) — 맡은 쪽이 우리 설계 지시문을 글자 그대로 베끼고 표시한 칸만 채운다:
       헤어스타일 · 실루엣(그 세계 목록에서 글 그대로) · 체형(우리 목록) · 얼굴 여덟 칸(우리 것 뺀 목록) · Design idea · 서는 법 · 배경 세부. 화풍 · 빛 · 색 · 소품 · 노출 · 세계 · 몸 방향 · 구도 · 끝 줄은 우리 것.
       조립은 lib/prompt-city.js worldFillTemplate · buildWorldFree, 돌아온 글 검사는 worldFillErrors(tools/world-fill-check.cjs). 위 head ~ end 는 옛 열린 주문(이제 안 씀) */
    fill: {
      head: "Design brief — fill-in design for {name_en}. Below is our own design prompt for this card. Write two designs of her (Design 1 and Design 2) by copying it and changing ONLY the marked parts; every other line stays exactly as written, character for character — the style, skin finish, light, colours, prop, exposure, world, pose direction, composition and constraints are ours.",
      /* 2026-11-29 우리 2안(B6) — 우리 설계는 둘(1안 · 2안)이고 GPT 설계는 둘 다와 다르다. 목록에서 둘 다 뺀다 */
      /* 2026-11-29 가르마 · 머리 길이 — 칸은 그대로 자유 글, 그 글에 길이 · (앞머리가 드러내면) 가르마도 같이 쓰게 */
      hair: "Must differ — hairstyle: write a new hairstyle in [HAIRSTYLE: …], unlike ours ({ours}) and unlike our designs of her in the other worlds. In that same text state its length, and its parting when the bangs leave the parting visible.",
      hcol: "Must differ — hair colour: in [HAIR COLOUR: …] paste exactly one hair colour from our set, word for word; we left ours ({ours}) off this list: {list}.",
      sil: "Must differ — costume silhouette: in [COSTUME SILHOUETTE: …] paste exactly one of these shapes from our set, word for word; we left ours off this list: {list}.",
      idea: "Required — design idea: on the Design idea line, one visual feature of her legend or symbol built into the structure of the costume — its layering, a cross-section, a cut-out, a fastening or the arrangement of plates; never a print or a loose accessory. Inspiration only: {traits}.",
      body: "Must differ — build: in [BUILD: …] paste exactly one build from our set, word for word; we left ours ({ours}) off this list: {list}.",
      face: "Must differ — her face: in the Face line fill every other marked part with exactly one entry from our lists below, word for word; we left ours off these lists. Design 1 and Design 2 must also differ from each other in impression, face shape, eye shape, brows, nose and lips, and no design may share four or more face parts with one of ours or with the other design. {lists}.",
      /* B9 — 피부 · 눈 색은 목록에서 고르거나 우리 것 그대로 */
      keep: "May keep or change — skin tone and eye colour: fill [SKIN TONE: …] and [EYE COLOUR: …] with exactly one entry from its list, word for word, or keep ours exactly as written. {lists}.",
      /* B8 — 광대 · 눈 간격 · 눈매 디테일(core v9) 칸의 「보통」 한 줄(우리 설계가 그 칸을 비웠을 때의 글) */
      neutral: { cheeks: "natural, softly defined cheeks", eye_spacing: "evenly spaced eyes", eye_detail: "clean, natural eyelids and lashes" },
      free: "May keep or change — the Expression line; the Stance and hands and Setting detail lines may be filled or deleted. Whatever you write there, keep her head level and her face toward the viewer — no raised or dipped chin, no tilted head, no eyes turned away (our world picture is the reference for her casual shots, which copy its head pose).",
      two: "Design 1 and Design 2 must differ from each other in hairstyle, hair colour, build, costume silhouette and costume details.",
      /* 의상 디테일 칸(2026-11-29) — 부위가 다른 둘, 우리 것(1안 · 2안)은 목록에서 뺐다. 고른 실루엣과 부딪치는 것(not_with)은 검사기가 막는다 */
      detail: "Must differ — costume details: in [COSTUME DETAILS: …] paste exactly two details from our lists below, word for word, joined by a semicolon — each from a different part, and neither one contradicting the costume silhouette you chose; we left ours off these lists. {lists}.",
      /* 머리 갈래(2026-11-26 사용자 「원소공방에서 gpt가 만드는 세계컷은 어때? 인물마다 헤어스타일이 다 비슷한 느낌이던데」 → 「삼국지, 포켓몬, 도시 쪽도」 → 「꼴 맞추는게 나을거 같아 1-4 다 해줘」) — 「우리와 다르게」 만으로는 GPT 기본값(원소: 어깨~가슴 길이 푼 머리 + 옆 앞머리, 도시: 허리까지 푼 웨이브 + 머리 장식)으로 돌아갔다. 설계마다 출발 갈래를 하나씩 — 카드 · 세계로 돌려 가며, 우리 설계의 갈래는 빼고. 네 공방 같은 꼴 */
      family: "Hairstyle direction — Design 1 builds its hairstyle from {f1}; Design 2 from {f2}. Unless its direction is very long hair, neither is plain loose hair falling over the shoulders with side-swept bangs or a hair ornament on top — that is the default look to avoid.",
      near: "Registered designs to keep apart from (hairstyle and costume): {near}.",
      out: "For each design write, first, one line — SUMMARY: hairstyle …; costume silhouette …; costume details …; design idea …; face …; expression … — then the whole prompt with the marked parts filled. Do not add, drop or reword any other line. Save Design 1 as -gpt1 and Design 2 as -gpt2.",
      sep: "---- our design prompt (copy it, fill only the marked parts) ----"
    },
    /* 머리 갈래(fill.family) — keys: 우리 어휘(VOCAB_EN.hair), rx: 글에서 갈래 찾기(포켓몬처럼 열쇠가 없을 때). 2026-11-29 core v11 헤어스타일 열둘도 갈래에(갈래 글은 그대로) */
    hairFamilies: [
      { key: 'updo', en: 'an updo — a bun, a chignon, a cloud-shaped updo or a tilted bun with loose strands', keys: ['updo_bun', 'chignon', 'messy_bun', 'cloud_updo', 'tilted_bun', 'finger_waves', 'slicked_back'], rx: 'bun|updo|chignon|coil|knot|coiffure' },
      { key: 'braid', en: 'braids — one thick braid, twin braids, a braided crown or a giant braid', keys: ['braids', 'side_braid', 'braided_crown', 'giant_braid', 'french_braid', 'side_shaved_braid'], rx: 'braid|plait' },
      { key: 'tied', en: 'tied-back hair — a high ponytail, a side ponytail, a low ribbon tail or a long tail bound at intervals', keys: ['ponytail', 'low_ponytail', 'side_ponytail', 'ribbon_low_tail', 'segmented_tail', 'triple_tails', 'high_ponytail', 'bubble_ponytail'], rx: 'ponytail|tied back|tail' },
      { key: 'twin', en: 'twin styles — twin tails, twin buns, twin loops or spiral drill curls', keys: ['twin_tails', 'double_buns', 'twin_loops', 'drill_curls', 'giant_twin_tails', 'braided_pigtails', 'bun_tails'], rx: 'twin|pigtail|drill' },
      { key: 'very_long', en: 'very long loose hair past the waist — straight, mermaid waves, tight curls or hair streaming in the wind', keys: ['long_straight', 'long_wavy', 'long_curly', 'mermaid_waves', 'floor_length', 'windswept_long', 'long_layered', 'butterfly_layers', 'blunt_long', 'crimped_waves'], rx: 'waist|floor|very long|mermaid|long straight|long wavy|long curl' },
      { key: 'short', en: 'short hair — a pixie cut, a short crop, a wolf cut or a chin-length bob', keys: ['short_crop', 'bob', 'pixie_cut', 'pixie', 'wolf_cut', 'asymmetric_bob', 'lob', 'flipped_shoulder', 'shag_layers', 'undercut_sweep', 'bob_tails', 'wavy_bob'], rx: 'short|pixie|bob|crop|chin-length|wolf|shag|undercut' },
      { key: 'shape', en: 'a striking shape — a hime cut, a jellyfish cut, wild spiky hair, a lion-like mane or horn-like locks', keys: ['hime_cut', 'jellyfish_cut', 'spiky_wild', 'lion_mane', 'horn_locks', 'voluminous'], rx: 'hime|jellyfish|spiky|mane|horn|voluminous' },
      { key: 'half', en: 'half-up hair — half-up, half-down, or a high topknot with long tails falling from it', keys: ['half_up', 'topknot_tails', 'side_swept', 'half_up_buns'], rx: 'half-up|half up|topknot|side-swept|swept' }
    ],
    /* 칸 채우기 검사 말 — 화면 코드에 한글을 두지 않는다(tests/words.cjs) */
    msg: {
      body_off: "체형이 우리 체형 목록의 글이 아니다(우리 것 · 고친 글 · 목록 밖): ",
      hcol_off: "머리색이 목록의 글이 아니다(우리 것 · 고친 글 · 목록 밖): ",
      hcol_empty: "머리색 칸을 안 채웠다",
      two_hcol: "두 설계의 머리색이 같다",
      two_body: "두 설계의 체형이 같다",
      hair_empty: "헤어스타일 칸을 안 채웠다",
      hair_same: "헤어스타일이 우리 설계와 같다(",
      idea_empty: "Design idea 줄을 안 채웠다",
      line_added: "없는 줄이 더해졌다: ",
      line_changed: "줄이 바뀌었다: ",
      line_head: "줄이 바뀌었다(앞머리): ",
      line_missing: "줄이 빠졌다: ",
      face_off: "얼굴 칸이 목록의 글이 아니다(우리 것 · 목록 밖 · 고친 글) — ",
      no_card: "카드가 없다",
      no_summary: "첫 줄이 SUMMARY: 가 아니다",
      outside_changed: "칸 밖 글이 바뀌었다: ",
      sil_off: "실루엣이 목록의 글이 아니다(우리 것 · 목록 밖 · 고친 글): ",
      slot_empty: " 칸을 안 채웠다",
      two_face: "두 설계의 얼굴 칸이 같다 — ",
      two_near: "두 설계의 얼굴 칸이 넷 이상 같다 — ",
      near_ours: "얼굴 칸이 우리 설계({world} {n}안)와 넷 이상 같다 — ",
      two_hair: "두 설계의 헤어스타일이 같다",
      two_sil: "두 설계의 실루엣이 같다",
      detail_empty: "의상 디테일 칸을 안 채웠거나 둘이 아니다(「하나; 둘」)",
      detail_off: "의상 디테일이 목록의 글이 아니다(우리 것 · 목록 밖 · 고친 글): ",
      detail_part: "의상 디테일 둘이 같은 부위다: ",
      detail_clash: "의상 디테일이 고른 실루엣과 부딪친다: ",
      two_detail: "두 설계의 의상 디테일이 같다"
    }
  };
  /* 일상컷 옷 자유 컷(삼국지와 같이) — 여섯 장 묶음 때의 꼴, Outfit 줄이 이 주문. 2026-11-11 부터 새 묶음은 아래 FREE_DESIGN(장면 통째 자유) — 이 글은 옛 기록(sfree 없는 ofree)을 다시 지을 때만 */
  var OUTFIT_FREE = "Outfit: your own design — create a revealing, fashionable outfit for this place and moment, as daring as the scene allows: a figure-hugging cut with bare skin by design (neckline, shoulders, midriff or legs), styled with care. New design: before drawing, read our outfit catalog (outfit-catalog.md in this pack — every outfit type we already use) and design one that is NOT in it, then write that outfit into this line; it stays";   /* 같은 날 「일상컷도 우리쪽 의상자료를 참고하라고해서 여기 없는걸 선택하라고 하자」 — 목록은 묶음의 outfit-catalog.md */
  /* 일상컷 자유 설계 덩어리(2026-11-11 사용자 「장소·활동·자세·구도·의상을 자유롭게 설계해줘. 캐릭터의 특징에서 출발해, 예상하지 못했지만 그 캐릭터에게 자연스럽게 어울리는 일상의 한 순간을 보여줘.
     참신함은 장식의 양보다 상황과 행동에서 만들어줘. 최근 작업과 비슷한 장면은 피하고, 얼굴·화풍·인체 규칙은 유지해줘. 필수갈래랑 상황노출 두개를 묶어서 이렇게 가자. 그리고 지금 맡겨놓은 일상컷 1장도 같이 이런식으로」).
     옷 자유 칸(ofree)과 갈래 자유 칸(gfree)이 같이 쓴다 — 계획기가 장면 줄(장소 · 자세 · 구도 · 손 · 소품 · 시대)을 짜지 않고 이 덩어리를 싣는다. 글은 여기 한 곳.
     「…」 는 맡은 쪽(GPT 세션은 GPT, API 길은 Claude)이 채우고, 채운 글은 기록 generation.free_prompt(넘긴 지시문 통째) · free_design(채운 덩어리)에 남긴다.
     갈래 자유 칸은 family · situ 두 줄을 Outfit 줄 바로 위에 더한다. 옷 자유 칸의 Outfit 줄은 outfitFree(목록에 없는 옷). 노출 · 몸 줄은 짧은 판이 Outfit 줄 끝에 붙인다 */
  var FREE_DESIGN = {
    head: "FREE DESIGN: design the place, activity, pose, framing and outfit yourself. Start from her city — its food, festivals, transport, landmarks, weather and neighbourhood life — and her own traits, and show an everyday moment that is unexpected yet feels natural for her. Make it fresh through the situation and what she is doing, not through more decoration. Avoid scenes like the recent ones listed below. Keep her face, the art style and the body and anatomy rules exactly as stated. Before drawing, write your design into the lines below, then draw it. In your pose, give each hand one job only and say plainly where each arm goes; avoid poses where it is unclear which shoulder an arm comes from — an arm behind her back, behind her head or pinned under her body — and never state where a foot sits under water. Do not make it another small repair, adjusting, measuring or sorting task at a workbench, repair stall, equipment room or locker room — those scenes are already in our own list; choose another kind of everyday moment (rest, play, a meal, travel, weather, getting ready, simply being in the place). Show one moment only — never pair a calm, nothing-happens moment (no accident, all is well) with a mishap or event in the same Activity. Write Framing for this image's own aspect ratio, the one in the Output or FRAME line — never name another ratio or orientation. Choose a framing that keeps everything your Activity depends on fully in view — if it happens at her feet or on the ground, show her feet and that ground. Only your filled lines (Place, Activity, Pose, Framing, Outfit) and the fixed time, situation and world lines reach the image model — the guidance lines in this block do not — so write the event, the situation and the outfit family you chose into your own lines.",   /* 맨 끝 네 문장(2026-12-15 지시문 검토 4묶음 — C059 잔잔한 순간 + 사건, I118 출력과 다른 비율, S216 활동 물건이 구도 밖, 제출본엔 채운 줄만 간다 — lib/casual-tree-v2.js freeSubmit) · 끝 두 문장(2026-11-13 — 팔 · 물속 발 사고, 자유 설계가 「작업대에서 손보기」 한 틀로 굳음. 그 틀은 우리 자세 추천에 넣었다) */
    recent: "Recent scenes to avoid: {recent}.",
    /* 이 공방에서 요즘 자주 쓴 소품 · 놀이(2026-12-03 — 고리 던지기 · 종이배 · 색종이가 도시마다 되풀이, 사용자 「겹치는 소품 피하기는 그 공방내에서만 피하게 하면 되지 않나?」) —
       계획기(tools/casual-plan.cjs freeOften)가 이 공방 그림 저장소 기록의 최근 자유 설계 서른 컷(채운 Place · Activity)에서 oftenMotifs 를 세어 세 번 넘는 것(많은 차례로 다섯까지)의 열쇠를
       장면 칸 often 에 적는다 — 다른 공방 기록은 안 읽는다. 조립부가 Recent 줄 바로 뒤에, 스물다섯 낱말까지(넘으면 뒤 것부터 뺀다).
       head 의 출발점도 같은 날 「그 사람(전설 · 성질 · 성격)」 → 「그 도시(먹거리 · 축제 · 탈것 · 명소 · 날씨 · 동네 살이)와 그 사람의 성질」(프라하 고리 던지기 · 잼 파이처럼 어느 도시에서나 될 사건이 나왔다) */
    often: "Used often lately in this atelier — pick something else: {often}.",
    oftenMotifs: [
      { key: 'race', en: 'races or contests', rx: '\\brac(?:e|es|ing)\\b|relay|contest|tournament|competition|championship|finish (?:line|gate|arch|bell|ring)' },
      { key: 'ring_toss', en: 'ring toss', rx: 'ring[- ]toss|\\bhoops?\\b|rope[- ]loop|\\bquoits?\\b' },
      { key: 'paper_boat', en: 'paper boats', rx: 'paper[- ]boats?|(?:toy|model|tiny|little|miniature|small)(?: [\\w-]+)? boats?\\b|boat[- ]race' },
      { key: 'confetti', en: 'confetti or streamers', rx: 'confetti|streamers?|garlands?|party popper|bunting|paper petals' },
      { key: 'petals', en: 'petal showers', rx: '(?:shower|swirl|cloud|flurry|rain) of (?:[\\w-]+ )*?petals|petals? (?:drift|shower|rain|swirl)' },
      { key: 'balloon', en: 'balloons', rx: 'balloons?' },
      { key: 'kite', en: 'kites', rx: '\\bkites?\\b' },
      { key: 'paper_fan', en: 'paper fans', rx: '(?:paper|folding|folded) (?:[\\w-]+ )?fans?\\b' },
      { key: 'lantern', en: 'lanterns', rx: 'lanterns?' },
      { key: 'pancake', en: 'pancake flips', rx: 'pancakes?|cr[eê]pes?' },
      { key: 'pastry', en: 'cakes and pastries', rx: 'pastr|\\bcakes?\\b|croquembouche|confection|souffl|dough|\\bbread\\b|\\bbuns?\\b|cookies?|chocolate|candy|sugar' },
      { key: 'ice', en: 'shaved ice', rx: 'shaved[- ]ice|ice[- ]cream|gelato|soft[- ]serve' },
      { key: 'bubble', en: 'bubbles', rx: 'bubbles?\\b' },
      { key: 'glider', en: 'paper planes', rx: 'gliders?|paper (?:air)?planes?' },
      { key: 'note', en: 'folded notes', rx: '(?:folded|blank|secret|love) (?:[\\w-]+ )?(?:notes?|envelopes?|letters?|cards?)\\b|message bottle' },
      { key: 'missed', en: 'missed departures', rx: '\\bmissed\\b|last (?:bus|train|tram|ferry|boarding|carriage|cabin|caravan)|departing (?:ferry|train|tram|cabin|bus)|closing (?:[\\w-]+ )?doors?' },
      { key: 'umbrella', en: 'umbrellas', rx: 'umbrellas?' },
      { key: 'firework', en: 'fireworks', rx: 'fireworks?|sparklers?' },
      { key: 'origami', en: 'paper cranes', rx: 'paper cranes?|origami' },
      /* 2026-12-22 넷 더(붙잡기 · 옷자락 걸림 · 페리 · 아침 식탁 — GPT 세션 7,266장면을 세어 보니 12월 22 · 11 · 9 · 8%, 사용자 「셋 다 진행」) */
      { key: 'catch', en: 'last-second catches', rx: '\\bcatch(?:es|ing)?\\b(?! (?:on|against|in|under|lightly)\\b)|\\blung(?:es?|ing)\\b' },
      { key: 'snag', en: 'snagged clothes', rx: '\\b(?:snag\\w*|hook(?:s|ed)|trapped|pinched)\\b[^.;]{0,60}\\b(?:overskirt|skirt|wrap|sarong|apron|cape|hem|robe|sash|shawl|drape|sleeve|scarf|ribbon)\\b|\\b(?:rail|latch|hook|handle|chair|gate|door|turnstile|clasp|branch|hinge)\\b[^.;]{0,30}\\bcaught (?:the|her)\\b[^.;]{0,40}\\b(?:overskirt|skirt|wrap|sarong|apron|cape|hem|robe|sash|shawl|drape|sleeve)\\b|\\b(?:overskirt|skirt|wrap|sarong|apron|cape|hem|robe|sash|shawl|drape|sleeve|scarf|ribbon)\\b[^.;]{0,50}\\b(?:catch(?:es)?|caught|snag\\w*|hook\\w*|trapped|pinched|jammed)\\b[^.;]{0,20}\\b(?:on|in|under|between|against|beneath|by)\\b' },
      { key: 'ferry', en: 'ferries', rx: '\\bferr(?:y|ies)\\b' },
      { key: 'breakfast', en: 'breakfasts', rx: '\\bbreakfasts?\\b' }
    ],
    recentNone: "none yet",
    lines: ["Place: …", "Activity: …", "Pose: …", "Framing: …"],
    /* 갈래는 큰 범위만 · 상황은 열기(사용자 2026-11-11 「상황도 열어주자. 옷도 이제 큰범위로만 지정해줘. 수영복갈래면 우리쪽에서 선택해도 되고, 본인이 골라도 되는데, 최대한 우리쪽에 없는걸 고르게」) */
    family: "Outfit family (required): {family} — any {family} outfit; you may pick one from our outfit catalog (outfit-catalog.md in this pack) or design your own, but prefer one that is not in it.",
    situ: "Situation (required): right now — {situ}.",
    /* {family} 자리는 짧은 이름 — 문장 안에 두 번 들어가 트리 표의 긴 영어 글을 넣으면 깨진다(삼국지 공방과 같은 이름) */
    familyNames: { lingerie: 'lingerie-inspired', swimwear: 'swimwear', roleplay: 'role-play costume' },
    familyNot: "Not the same outfit as the one already in this set: {item}.",   /* 갈래 자유 칸 — 그 갈래 필수 컷의 옷(scene.gnot)을 피한다(2026-11-20) */
    situFree: "Situation (required): a situational exposure moment of your own design that fits the scene — prefer one that is not among ours: clothes soaked by rain or a splash, clothes caught by a strong gust of wind, a top worn half undone, a strap slipped off the shoulder, a hem knotted up under the bust, an outer layer tied around the waist, a sheen of sweat from heat, a backlit silhouette through thin fabric, a skirt slit fallen open, sleeves pushed up with one more button undone, a tie or scarf pulled loose.",
    outfit: "Outfit: …",
    outfitFree: "Outfit: … (a revealing, fashionable outfit that is not in our outfit catalog — outfit-catalog.md in this pack)",
    /* 자유 설계 칸의 사건(2026-11-29 포켓몬공방 → 「다른 공방에도 적용해줘」 — 계획의 evkind, 표 event_kinds): 그 도시의 하루 · 그 사람에게서 나오는 사건을 맡은 쪽이 짓는다 — 진행 중인 순간 · 주변의 반응 · 넓은 구도 */
    event: "Event (required — kind: {kind}): above all, this is not an ordinary everyday moment. Build the scene around one event of this kind that is happening to her, or because of her, right now — born from her city's own daily life, customs, weather or festivals, or from her own personality (what would only happen to her, here?). Show it mid-way: what has just happened, what her whole body is doing about it, and how the place and the people around her react.",
    /* 자유 설계 칸 사건의 거리(2026-11-30 사용자 「응 자유칸 주문에도 넣어줘」 — 장면 컷 사건이 가까운 컷도 받게 된 뒤): 가까이도 · 넓게도, 묶음의 다른 사건 컷과 거리를 엇갈리게 */
    eventDistance: "Event distance: close (chest-up, waist-up, face), cause and reaction both in frame, or wide; vary from the set's other events."   /* 2026-12-03 — 사건 줄의 「넓게 · 삼분의 일」 을 빼고 거리는 이 줄이 정한다(가까우면 원인 · 반응 둘 다 화면 안) */
  };
  var WORLD_SHORT = {
    head: "A full-body vertical 2:3 (1024×1536) character card image of an adult {people} woman — {concept}",
    /* 미형이되 세계마다 다른 얼굴(사용자 2026-11-19 「웬만하면 미형으로 가고」 · 「같은 얼굴은 피하고」) — 화풍 줄 바로 뒤, 얼굴 칸(Her · Face)보다 앞 */
    beauty: "She is strikingly beautiful, and her beauty is her own: her face shape, eyes, brows, nose and lips follow the description below so clearly that she could never be mistaken for another character — not a generic pretty face.",
    /* 금지 나열을 뺐다(2026-11-11 감사 E2 — Her 줄의 「long face」 · 「softly square face」 · 가는 눈을 이 줄이 다시 막았다. 원소 금 판타지 두 쌍에서 긴 얼굴이 세지지 않아 사용자 「넣어주고」) */
    face: "Face proportions: her face outline follows her own Face line below, never stretched or heavy; any crown or headpiece sits above her hairline. Her eyes keep the shape and size described above.",
    pose: "standing confidently, her body turned slightly while her face looks toward the viewer",
    /* 카메라는 얼굴 높이 · 고개 수평(2026-11-10 — 사용자 「세계컷 만드는중인데 그 고개를 뒤로 젖히다보니 일상컷도 다 고개를 젖히거나 하관이 길어지게 나와」. 가슴 높이 카메라는 얼굴을 아래에서 올려다봐 턱 밑이 보이고 하관이 길어졌다 — 포켓몬 공방과 같은 문장) */
    composition: "Composition: vertical 2:3 full-body framing with modest headroom and clear space below the boots — the whole figure from the top of her head or headpiece to both feet stays inside the frame, occupying about four-fifths of the image height, with the same camera distance in every world; her hands stay inside the frame. Camera level with her face with natural portrait perspective; her head level, chin neither raised nor tucked — no upward perspective on her face, no wide-angle distortion, no low angle, no close crop.",
    light: "Light: the scene's own light, rendered the way this style renders light and skin.",
    end: "One figure only, natural hands with five fingers; no text, lettering or numbers anywhere in the picture; no logo or watermark.",
    guard: { fantasy: "", steampunk: "", cyberpunk: "" }
  };

  var CASUAL = {
    input: "INPUT: the attached image is the approved character — her {world_en} card; keep her. Do not reuse earlier conversation images.",
    /* CHARACTER 한 문장(도시 한 층 — Task 3 에서 원소 말만 도시로, 일상컷 갈래는 Task 4). 얼굴·머리·몸은 첨부 그대로, 옷만 바꾼다 */
    character: {
      city: "CHARACTER: the same {people} woman as the attached image — the personification of {city_en}, seen in her everyday life. Keep her face, eye and hair colors, haircut, skin tone and body proportions; expression and hair motion may change, and her hair may be worn differently only as SCENE's Hair line says. Her city shows ONLY as a small accessory, an object around her, or the object PROP says she holds — never in the outfit's colours, patterns or cut, never as armor, regalia or a costume."
    },
    /* 시간대 — 계절·날씨 뒤. 비우면 싣지 않는다(사용자 2026-10-30 「일상컷에 시간대」) */
    times: [
      { key: 'morning', ko: '아침', en: 'early morning — low clean light, long soft shadows' },
      { key: 'noon', ko: '한낮', en: 'midday — bright even light' },
      { key: 'golden', ko: '해 질 녘', en: 'golden hour — warm low sun, long shadows' },
      { key: 'dusk', ko: '땅거미', en: 'dusk — blue hour, lights coming on' },
      { key: 'night', ko: '밤', en: 'night — the scene lit by lamps, screens or windows, dark outside' },
      { key: 'neon', ko: '네온 밤', en: 'night under neon and signage light, coloured reflections' },
      { key: 'lamplight', ko: '등불', en: 'warm lamplight or candlelight indoors, the rest in shadow' }
    ],
    /* 머리 변화 — 첨부 그림의 색·길이는 지키고 매무새만(사용자 2026-10-30) */
    hairs: [
      { key: 'tied', ko: '묶음', en: 'her hair tied up in a loose bun or ponytail — same colour and length as the attached image, a few strands loose' },
      { key: 'down', ko: '풀어 내림', en: 'her hair let down loose over her shoulders — same colour and length as the attached image' },
      { key: 'braid', ko: '땋음', en: 'her hair in a single loose braid over one shoulder — same colour and length as the attached image' },
      { key: 'hat', ko: '모자·후드', en: 'a casual hat, cap or hood that suits the outfit, her hair showing beneath it — same colour and length as the attached image' },
      { key: 'wet', ko: '젖은 머리', en: 'her hair wet and slicked back or dripping — same colour and length as the attached image' },
      { key: 'half_up', ko: '반묶음', en: 'her hair worn half-up, half-down — the top section tied back, the rest falling loose — same colour and length as the attached image' },
      { key: 'messy_bun', ko: '똥머리', en: 'her hair twisted up into a high, loose bun with soft strands falling around her face — same colour and length as the attached image' },
      { key: 'side_tail', ko: '옆으로 묶기', en: 'her hair gathered into a loose low ponytail over one shoulder — same colour and length as the attached image' },
      { key: 'twin_tails', ko: '양갈래', en: 'her hair in two low, loose twin tails — same colour and length as the attached image' },
      { key: 'pinned_up', ko: '핀으로 틀어올림', en: 'her hair twisted up at the back of her head and held with a simple hairpin or clip, a few strands loose — same colour and length as the attached image' },
      { key: 'one_side', ko: '한쪽으로 넘김', en: 'her hair swept over to one side, falling over one shoulder — same colour and length as the attached image' },
      { key: 'tucked', ko: '귀 뒤로 넘김', en: 'her hair tucked neatly behind both ears — same colour and length as the attached image' },
      { key: 'hairband', ko: '머리띠', en: 'a soft hairband pushing her hair back from her face — same colour and length as the attached image' },
      { key: 'sheep_towel', ko: '찜질방 양머리', en: 'her hair tucked up under a small towel rolled into the round sheep-ear head wrap of a Korean jjimjilbang, a few strands loose at her temples — same colour as the attached image' }   /* 2026-12-09 사용자 「머리장식에 찜질방 양머리」 — 찜질방 · 사우나(장소 특징 k_sauna)에서만 */
      /* 2026-11-26 사용자 「일상컷 머리연출도」 — 다섯뿐이라 일상컷 머리가 비슷해 보였다. 묶음 · 땋음 · 반묶음 · 똥머리 · 옆 · 양갈래 · 핀은 긴 머리만(트리 ambience.hair long · short_hairs) */
    ],
    /* ── 2026-11-09 삼국지 공방에서 옮김(사용자 「element 쪽도 생성기 구조 sam 쪽에 맞추자. 간결버전에 일상컷도 간결, 갈래추가」) ── */
    /* 옷 색 — 일상컷만(사용자 2026-11-08 「일상컷 생성 옵션에 의상색 관련 다양성은 없었나?」 → 「응 넣어줘」). 색 말이 없는 옷은 모델이 흰색 · 아이보리 · 베이지로 몰렸다.
       고르면 Outfit 줄 끝에 붙는다(GPT 구조형도 그 칸 그대로). 비우면 예전처럼 옷 제 색. 옷 이름에 색 · 무늬가 박힌 것(colorFixed)은 붙이지 않는다 — 메이드 블랙 · 크리스마스 레드 그대로.
       묶음 도구(tools/casual-plan.cjs)는 한 카드 묶음의 장면 컷마다 서로 다른 갈래를 나눠 준다. 세력색 금지(WARDROBE · OUTPUT)는 그대로 */
    /* 구체 색(shades) — 옛 열둘에도 2026-12-14 삼국 공방 shade 70 을 옮겼다(사용자 「응 순서대로 진행해줘」 — 검토 1번: 파스텔이면 「powder pink, baby blue …」 예시를 GPT 가 맨 앞 것만 골라 분홍이 몰렸다). 지시문 {color} 엔 shade 하나의 en */
    colors: [
      { key: 'pastel', ko: '파스텔', en: 'a soft pastel palette such as powder pink, baby blue, mint or lavender', shades: [
        { key: 'powder_pink', ko: '파우더 핑크', en: 'soft pastel powder pink', hue: 'pink' }, { key: 'baby_blue', ko: '베이비 블루', en: 'soft pastel baby blue', hue: 'blue' },
        { key: 'mint', ko: '민트', en: 'soft pastel mint green', hue: 'green' }, { key: 'lavender', ko: '라벤더', en: 'soft pastel lavender', hue: 'purple' },
        { key: 'butter', ko: '버터 옐로', en: 'soft pastel butter yellow', hue: 'yellow' }, { key: 'peach', ko: '피치', en: 'soft pastel peach', hue: 'orange' }
      ] },
      { key: 'vivid', ko: '비비드 원색', en: 'one bright, saturated colour such as cherry red, cobalt blue, sunflower yellow or kelly green', shades: [
        { key: 'cherry', ko: '체리 레드', en: 'bright cherry red', hue: 'red' }, { key: 'cobalt', ko: '코발트 블루', en: 'bright cobalt blue', hue: 'blue' },
        { key: 'sunflower', ko: '해바라기 노랑', en: 'bright sunflower yellow', hue: 'yellow' }, { key: 'kelly', ko: '켈리 그린', en: 'bright kelly green', hue: 'green' },
        { key: 'tangerine', ko: '탠저린', en: 'bright tangerine orange', hue: 'orange' }, { key: 'fuchsia', ko: '푸크시아', en: 'bright fuchsia', hue: 'pink' }
      ] },
      { key: 'earth', ko: '어스톤', en: 'warm earth tones such as camel, olive, terracotta, chocolate or burgundy', shades: [
        { key: 'camel', ko: '카멜', en: 'warm camel', hue: 'brown' }, { key: 'olive', ko: '올리브', en: 'muted olive green', hue: 'green' },
        { key: 'rust', ko: '러스트', en: 'burnt rust orange', hue: 'orange' }, { key: 'chocolate', ko: '초콜릿', en: 'deep chocolate brown', hue: 'brown' },
        { key: 'burgundy', ko: '버건디', en: 'dark burgundy', hue: 'red' }, { key: 'sand', ko: '샌드', en: 'warm sand beige', hue: 'brown' }
      ] },
      { key: 'mono', ko: '모노톤 블랙', en: 'a monochrome palette of black and charcoal with at most one white or grey accent', shades: [
        { key: 'jet', ko: '블랙', en: 'solid jet black', hue: 'black' }, { key: 'charcoal', ko: '차콜', en: 'charcoal grey', hue: 'grey' },
        { key: 'black_white', ko: '블랙 앤 화이트', en: 'black with a single crisp white accent', hue: 'black' }, { key: 'graphite', ko: '그래파이트', en: 'graphite grey with black trim', hue: 'grey' }
      ] },
      { key: 'jewel', ko: '주얼톤', en: 'rich jewel tones such as emerald, sapphire, amethyst or wine red', shades: [
        { key: 'emerald', ko: '에메랄드', en: 'deep emerald green', hue: 'green' }, { key: 'sapphire', ko: '사파이어', en: 'deep sapphire blue', hue: 'blue' },
        { key: 'amethyst', ko: '자수정', en: 'deep amethyst purple', hue: 'purple' }, { key: 'wine', ko: '와인', en: 'deep wine red', hue: 'red' },
        { key: 'teal', ko: '딥 틸', en: 'deep peacock teal', hue: 'teal' }, { key: 'topaz', ko: '토파즈', en: 'deep topaz gold', hue: 'yellow' }
      ] },
      { key: 'denim', ko: '데님 · 인디고', en: 'denim blues and indigo, with white or cream as the only second colour', shades: [
        { key: 'light_wash', ko: '연청', en: 'light-wash denim blue', hue: 'blue' }, { key: 'mid_wash', ko: '중청', en: 'mid-wash denim blue', hue: 'blue' },
        { key: 'indigo', ko: '인디고', en: 'dark indigo denim', hue: 'blue' }, { key: 'denim_white', ko: '데님과 흰색', en: 'denim blue with crisp white', hue: 'blue' },
        { key: 'chambray', ko: '샴브레이', en: 'pale chambray blue', hue: 'blue' }
      ] },
      { key: 'pattern', ko: '무늬', en: 'a clear pattern such as a floral print, bold stripes, gingham or plaid, in two or three cheerful colours', multi: true, shades: [
        { key: 'floral', ko: '꽃무늬', en: 'a small floral print in coral and cream', hue: 'orange' }, { key: 'stripe', ko: '줄무늬', en: 'bold navy-and-white stripes', hue: 'blue' },
        { key: 'gingham', ko: '깅엄', en: 'red-and-white gingham', hue: 'red' }, { key: 'plaid', ko: '체크', en: 'green-and-navy tartan plaid', hue: 'green' },
        { key: 'polka', ko: '물방울', en: 'black-and-white polka dots', hue: 'black' }, { key: 'leaf', ko: '잎무늬', en: 'a tropical leaf print in green and sunny yellow', hue: 'green' },
        { key: 'lilac_stripe', ko: '라일락 줄무늬', en: 'lilac-and-white stripes', hue: 'purple' }
      ] },
      { key: 'neutral', ko: '화이트 · 뉴트럴', en: 'clean neutrals such as white, ivory, oatmeal or soft grey', shades: [
        { key: 'white', ko: '화이트', en: 'crisp white', hue: 'white' }, { key: 'ivory', ko: '아이보리', en: 'warm ivory', hue: 'white' },
        { key: 'oatmeal', ko: '오트밀', en: 'soft oatmeal', hue: 'brown' }, { key: 'soft_grey', ko: '소프트 그레이', en: 'soft dove grey', hue: 'grey' },
        { key: 'stone', ko: '스톤 베이지', en: 'pale stone beige', hue: 'brown' }, { key: 'taupe', ko: '토프', en: 'warm taupe', hue: 'brown' }
      ] },
      /* 2026-11-29 「1~5 다 해줘」 4. 색 — 메탈릭 · 네온 · 더스티 · 딥 다크(어스톤 · 모노톤 · 주얼톤은 이미 있다) */
      { key: 'metallic', ko: '메탈릭', en: 'a metallic finish such as champagne gold, rose gold, liquid silver or gunmetal', shades: [
        { key: 'champagne_gold', ko: '샴페인 골드', en: 'shimmering champagne-gold metallic', hue: 'yellow' }, { key: 'rose_gold', ko: '로즈 골드', en: 'soft rose-gold metallic', hue: 'pink' },
        { key: 'liquid_silver', ko: '리퀴드 실버', en: 'liquid silver metallic', hue: 'grey' }, { key: 'gunmetal', ko: '건메탈', en: 'dark gunmetal metallic', hue: 'grey' },
        { key: 'bronze_metal', ko: '브론즈', en: 'burnished bronze metallic', hue: 'brown' }, { key: 'copper_metal', ko: '코퍼', en: 'polished copper metallic', hue: 'orange' }
      ] },
      { key: 'neon', ko: '네온 · 형광', en: 'one fluorescent neon colour such as neon lime, hot pink or electric blue', shades: [
        { key: 'neon_lime', ko: '네온 라임', en: 'neon lime green', hue: 'green' }, { key: 'hot_pink', ko: '핫핑크', en: 'hot neon pink', hue: 'pink' },
        { key: 'electric_blue', ko: '일렉트릭 블루', en: 'vivid electric blue', hue: 'blue' }, { key: 'neon_orange', ko: '네온 오렌지', en: 'fluorescent neon orange', hue: 'orange' },
        { key: 'acid_yellow', ko: '애시드 옐로', en: 'acid neon yellow', hue: 'yellow' }, { key: 'ultraviolet', ko: '울트라 바이올렛', en: 'vivid ultraviolet purple', hue: 'purple' }
      ] },
      { key: 'dusty', ko: '더스티 · 뮤트', en: 'soft muted dusty tones such as dusty blue, sage, lilac or clay pink', shades: [
        { key: 'dusty_blue', ko: '더스티 블루', en: 'muted dusty blue', hue: 'blue' }, { key: 'dusty_sage', ko: '더스티 세이지', en: 'dusty grey-sage green', hue: 'green' },
        { key: 'dusty_lilac', ko: '더스티 라일락', en: 'dusty muted lilac', hue: 'purple' }, { key: 'muted_coral', ko: '뮤트 코랄', en: 'soft muted coral', hue: 'orange' },
        { key: 'clay_pink', ko: '클레이 핑크', en: 'soft clay pink', hue: 'pink' }, { key: 'mushroom', ko: '머쉬룸 그레이지', en: 'mushroom greige', hue: 'brown' }
      ] },
      { key: 'deep', ko: '딥 다크', en: 'deep dark tones such as midnight navy, pine green, oxblood or aubergine', shades: [
        { key: 'midnight_navy', ko: '미드나잇 네이비', en: 'deep midnight navy', hue: 'blue' }, { key: 'pine', ko: '파인 그린', en: 'dark pine green', hue: 'green' },
        { key: 'oxblood', ko: '옥스블러드', en: 'deep oxblood red', hue: 'red' }, { key: 'aubergine', ko: '오베르진', en: 'dark aubergine purple', hue: 'purple' },
        { key: 'espresso', ko: '에스프레소', en: 'dark espresso brown', hue: 'brown' }, { key: 'ink_teal', ko: '잉크 틸', en: 'deep ink teal', hue: 'teal' }
      ] },
      /* 2026-12-07 여러 색 조합(사용자 「일상컷에 단색 의상이 많은데 이걸 여러 색상을 조합하는 것도 검토해줘」 → 「응 진행해줘」 — 공방 공통 명세) — 투톤 · 톤온톤 · 포인트 · 컬러 블록.
         multi 묶음(무늬 포함) — 계획기가 한 묶음 안 multi · single 을 반반 나눈다(명세 2판 5-1, 처음 판의 weight 가중은 세계별로 62 · 8 · 56% 쏠려 뺐다).
         line 이 있으면 colorLine 대신 그 글. 새 넷은 shade 를 쓴다(명세 2판 5-2 — 묶음 en 을 {color} 에 넣으면 line 앞말과 같은 말이 두 번): {color} = 계획의 shade(없으면 hash) en.
         그 세계 금지 낱말이 든 shade(block_mustard 의 rust — 스팀펑크)는 그 세계에서 안 고른다. 무늬 · 기존 묶음은 shade 없이 묶음 en 그대로 */
      { key: 'twotone', ko: '투톤 대비', en: 'two clearly contrasting colours such as navy and crisp white, black and camel, or cherry red and cream', multi: true,
        line: ' — in two clearly contrasting colours, {color}, each on its own piece or panel; both colours read clearly at first glance',
        shades: [
        { key: 'navy_white', ko: '네이비 · 화이트', en: 'navy blue and crisp white', hue: 'blue', hues: ['blue', 'white'] },
        { key: 'black_camel', ko: '블랙 · 카멜', en: 'black and warm camel', hue: 'black', hues: ['black', 'brown'] },
        { key: 'red_cream', ko: '체리 레드 · 크림', en: 'cherry red and cream', hue: 'red', hues: ['red', 'white'] },
        { key: 'green_ivory', ko: '포레스트 그린 · 아이보리', en: 'forest green and ivory', hue: 'green', hues: ['green', 'white'] },
        { key: 'cobalt_lemon', ko: '코발트 · 레몬', en: 'cobalt blue and lemon yellow', hue: 'blue', hues: ['blue', 'yellow'] },
        { key: 'choc_pink', ko: '초콜릿 · 파우더 핑크', en: 'chocolate brown and powder pink', hue: 'brown', hues: ['brown', 'pink'] },
        { key: 'charcoal_mustard', ko: '차콜 · 머스터드', en: 'charcoal grey and mustard yellow', hue: 'grey', hues: ['grey', 'yellow'] },
        { key: 'burgundy_blush', ko: '버건디 · 블러시', en: 'burgundy and blush pink', hue: 'red', hues: ['red', 'pink'] }
        ] },
      { key: 'tonal', ko: '톤온톤', en: 'layered tones of one colour, light to dark, such as sage, olive and pine greens', multi: true,
        line: ' — in {color}, lighter and darker shades of one colour on different pieces; the tonal layering reads clearly at first glance',
        shades: [
        { key: 'tonal_green', ko: '그린 톤온톤', en: 'layered greens — sage, olive and deep pine', hue: 'green', hues: ['green'] },
        { key: 'tonal_blue', ko: '블루 톤온톤', en: 'layered blues — sky, cornflower and navy', hue: 'blue', hues: ['blue'] },
        { key: 'tonal_pink', ko: '핑크 톤온톤', en: 'layered pinks — blush, rose and deep berry', hue: 'pink', hues: ['pink'] },
        { key: 'tonal_brown', ko: '브라운 톤온톤', en: 'layered browns — sand, camel and chocolate', hue: 'brown', hues: ['brown'] },
        { key: 'tonal_purple', ko: '퍼플 톤온톤', en: 'layered purples — lilac, lavender and plum', hue: 'purple', hues: ['purple'] },
        { key: 'tonal_grey', ko: '그레이 톤온톤', en: 'layered greys — dove, slate and charcoal', hue: 'grey', hues: ['grey'] }
        ] },
      { key: 'pop', ko: '뉴트럴 + 포인트', en: 'a neutral base with one bright accent piece, such as crisp white with a cherry-red piece', multi: true,
        line: ' — {color}; the single accent piece stands out clearly at first glance',
        shades: [
        { key: 'white_red', ko: '화이트 + 레드 포인트', en: 'mostly crisp white with one bright cherry-red piece or trim', hue: 'white', hues: ['white', 'red'] },
        { key: 'black_cobalt', ko: '블랙 + 코발트 포인트', en: 'mostly black with one cobalt-blue piece or trim', hue: 'black', hues: ['black', 'blue'] },
        { key: 'oat_emerald', ko: '오트밀 + 에메랄드 포인트', en: 'mostly oatmeal beige with one emerald-green piece or trim', hue: 'brown', hues: ['brown', 'green'] },
        { key: 'grey_pink', ko: '그레이 + 핫핑크 포인트', en: 'mostly dove grey with one hot-pink piece or trim', hue: 'grey', hues: ['grey', 'pink'] },
        { key: 'navy_yellow', ko: '네이비 + 옐로 포인트', en: 'mostly navy with one sunflower-yellow piece or trim', hue: 'blue', hues: ['blue', 'yellow'] },
        { key: 'camel_burgundy', ko: '카멜 + 버건디 포인트', en: 'mostly camel with one burgundy piece or trim', hue: 'brown', hues: ['brown', 'red'] },
        { key: 'ivory_teal', ko: '아이보리 + 틸 포인트', en: 'mostly ivory with one deep-teal piece or trim', hue: 'white', hues: ['white', 'teal'] }
        ] },
      { key: 'block', ko: '컬러 블록', en: 'bold colour-blocking in three colours such as tangerine, teal and white', multi: true,
        line: ' — colour-blocked in {color}, bold separate panels of each; every colour reads clearly at first glance',
        shades: [
        { key: 'block_tangerine', ko: '탠저린 · 틸 · 화이트', en: 'tangerine, teal and white', hue: 'orange', hues: ['orange', 'teal', 'white'] },
        { key: 'block_fuchsia', ko: '푸크시아 · 코발트 · 레몬', en: 'fuchsia, cobalt and lemon yellow', hue: 'pink', hues: ['pink', 'blue', 'yellow'] },
        { key: 'block_red', ko: '레드 · 네이비 · 화이트', en: 'red, navy and white', hue: 'red', hues: ['red', 'blue', 'white'] },
        { key: 'block_mustard', ko: '머스터드 · 러스트 · 크림', en: 'mustard, rust and cream', hue: 'yellow', hues: ['yellow', 'orange', 'white'] },
        { key: 'block_mint', ko: '민트 · 라일락 · 버터', en: 'mint, lilac and butter yellow', hue: 'green', hues: ['green', 'purple', 'yellow'] }
        ] }
    ],
    /* 색 갈래 읽기(2026-12-07 — 삼국 공방 hueRx 를 옮김): 머리색 글의 갈래(위에서부터 처음 걸린 것) — 여러 색 shade 의 hues 로 머리색을 피한다 */
    hueRx: [
      ['pink', '\\b(pink|rose|magenta|fuchsia|cherry-blossom|blush|peach-pink)\\b'],
      ['red', '\\b(red|crimson|scarlet|wine|burgundy|ruby|cinnabar|blood)\\b'],
      ['orange', '\\b(orange|copper|rust|amber|coral|ember|tangerine|terracotta)\\b'],
      ['yellow', '\\b(yellow|gold|golden|blonde|honey|lemon|sulfur|wheat)\\b'],
      ['green', '\\b(green|emerald|jade|mint|olive|lime|chartreuse|verdigris)\\b'],
      ['teal', '\\b(teal|aqua|cyan|turquoise)\\b'],
      ['blue', '\\b(blue|azure|navy|cobalt|sapphire|indigo|sky)\\b'],
      ['purple', '\\b(purple|violet|lavender|lilac|plum|amethyst|mauve)\\b'],
      ['brown', '\\b(brown|chestnut|auburn|caramel|bronze|cedar|chocolate|brass)\\b'],
      ['black', '\\b(black|jet|ink|soot|obsidian|onyx|kohl)\\b'],
      ['white', '\\b(white|platinum|ivory|cream|pearl|snow|silver-white)\\b'],
      ['grey', '\\b(grey|gray|silver|ash|steel|iron|pewter|lead|slate)\\b']
    ],
    colorLine: ' — in {color}; the outfit colour reads clearly at first glance',
    colorFixed: '\\b(?:black|white|red|green|denim|cream|navy|pink|blue|grey|gray|pastel|crimson|scarlet|ivory|beige|floral|striped|stripes|plaid|gingham|leopard|camo|camouflage|tartan|polka)\\b',
    /* 데니어(실 굵기) — 일상컷 옷의 비침, 노출 단계(skin_exposure)와 따로(사용자 2026-11-08 「데니어 설정값 넣어서 랜덤하게 설정될 수 있게 해줘. 기존 노출설정값 과는 별개로」).
       오프숄더 니트 25데니어 시험(장료)에서 니트가 은은히 비쳤고, 가죽 일상 시험(조운)에서 25데니어 이너는 가슴까지 비쳐 — 상의는 40데니어부터, 가슴은 늘 불투명 안감, 타이츠 · 스타킹만 25데니어까지.
       맞는 옷(denierFit — 니트 · 얇은 천 상의 · 타이츠 · 가죽 옷의 이너)에만 Outfit 줄 끝에 붙는다. 수영복 · 란제리는 붙이지 않는다(denierSkip). 비우면 예전처럼 옷 그대로 */
    deniers: [
      { key: 'd40', ko: '40데니어 — 얇게 비침', top: 40, legs: 25 },
      { key: 'd60', ko: '60데니어 — 은은히 비침', top: 60, legs: 40 },
      { key: 'd80', ko: '80데니어 — 살짝 비침', top: 80, legs: 60 }
    ],
    denierLine: '; fabric weight — its knit or thin-fabric pieces (a top, an inner top or a knit dress) are {top}-denier yarn, semi-sheer so her skin tone and body line show softly through, with a fully opaque lining over the bust and the hips; any tights or stockings are sheer {legs}-denier nylon; shorts, skirts, leather, denim and other heavy materials stay opaque',
    denierFit: '\\b(?:knit|knitted|sweater|cardigan|jumper|pullover|tights|stockings?|pantyhose|leggings|mesh|chiffon|tulle|jersey|ribbed|tee|t-shirt|tank top|camisole|cami|blouse|leather)\\b',
    denierSkip: '\\b(?:bikini|swimsuit|swimwear|swim|lingerie|bralette|bra|corset|garter|negligee|babydoll)\\b',
    /* 상황 노출(2026-11-09 사용자 「1번 … 필수갈래에 넣어줘」) — 옷 갈래가 아니라 어떤 옷에든 얹는 순간 하나. 평범한 옷도 노출이 오른다.
       묶음 도구는 보통 컷 한 장(필수 · 코스프레 · 자유 칸이 아닌 컷 — 2026-11-20)에 꼭 하나를 주고, 갈래 자유 컷(FREE_DESIGN)은 열린 상황(free)이다(2026-11-11). 맞는 옷(fit, skip)에만 Outfit 줄 끝에 붙는다.
       「옷 갈아입는 중」 같은 것은 필터에 잘 걸려 넣지 않는다. 젖어도 천은 불투명 */
    situations: [
      { key: 'wet', ko: '젖은 옷 — 비 · 물 튐', en: 'a sudden rain shower or a splash of water has just soaked her clothes — the damp fabric clings to her body line and darkens in patches, a few wet strands of hair stick to her neck and cheek; the fabric stays opaque',
        enIn: 'a splash of water has just soaked her clothes — the damp fabric clings to her body line and darkens in patches, a few wet strands of hair stick to her neck and cheek; the fabric stays opaque',   /* 실내(장소 특징 indoor) — 비가 아니라 물 튐(2026-11-13) */
        fit: '.', skip: '\\b(?:bikini|swimsuit|swimwear|swim|monokini|towel|bathrobe|sauna|onsen|jjimjilbang)\\b' },
      { key: 'wind', ko: '바람에 날림', en: 'a strong gust of wind catches her clothes — the hem and every loose piece of fabric lift and flutter, pressing tight against her body line on the windward side, her hair blown to one side',
        fit: '\\b(?:skirt|miniskirt|dress|gown|shirt|blouse|robe|coat|trench|cardigan|cape|cloak|scarf|shawl|hanfu|kimono|yukata|qipao|hanbok|chiffon|tulle|slip|kaftan|sarong|pareo|wrap|drape|draped|chiton|peplos|veil|sash|flowing|wide-leg|culottes)\\b', skip: '', not_has: ['indoor'] },
      { key: 'undone', front: true, ko: '반쯤 푼 차림', en: 'she wears her top half undone — the zip or the top buttons open much lower than usual, so the neckline falls open over her collarbones and the inner curve of her chest, the loose edges slipping apart',
        fit: '\\b(?:shirt|blouse|jacket|zip|zipped|zip-up|hoodie|jumpsuit|catsuit|cardigan|buttons?|button-up|button-down|coat|blazer|track|tracksuit|overalls|parka|bomber|vest|waistcoat|uniform|leather jacket|flight suit|robe)\\b', skip: '\\b(?:bikini|swimsuit|lingerie|bralette)\\b' },
      { key: 'strap', ko: '흘러내린 어깨끈', en: 'one strap — or one side of the neckline — has slipped down off her shoulder, baring that whole shoulder and the top of her arm; she leaves it as it is',
        fit: '\\b(?:straps?|strappy|cami|camisole|slip|tank|dress|sundress|gown|off-shoulder|sweater|knit|jumper|tee|t-shirt|top|crop|bra|bralette|bodysuit|leotard|chemise|nightgown|nightdress|negligee|babydoll|corset|bustier|halter|blouse)\\b', skip: '' },
      /* 2026-11-13 — 상황이 넷뿐이라 묶음마다 같은 넷이 돌았다(사용자 「그게 종류가 적은걸로 알아」). 옷 상태만 말하고 팔 동작은 말하지 않는다(손 줄과 부딪힌다). 조건은 lib/casual-tree-v2.js situOk */
      { key: 'knot', front: true, frames: ['waist_up', 'three_quarter', 'full_body', 'environmental'], ko: '밑단을 묶어 올림', en: 'she has knotted the hem of her top up under her bust to keep it out of the way, baring her midriff and waist',
        fit: '\\b(?:shirt|tee|t-shirt|blouse|top|tank|sweater|knit|jumper|jersey|hoodie|flannel)\\b', skip: '\\b(?:bikini|swimsuit|swimwear|lingerie|bralette|dress|gown|bodysuit|leotard|corset|bustier|crop|cropped|knotted|bandeau)\\b' },
      { key: 'waist_tied', frames: ['waist_up', 'three_quarter', 'full_body', 'environmental'], ko: '겉옷을 허리에 묶음', en: 'she has slipped her outer layer off and tied it around her waist by its sleeves, leaving only the fitted inner top over her bare shoulders and arms',
        fit: '\\b(?:jacket|hoodie|cardigan|blazer|coverall|jumpsuit|flannel|overshirt|bomber|track|tracksuit|windbreaker)\\b', skip: '\\b(?:bikini|swimsuit|swimwear|lingerie)\\b' },
      { key: 'sweat', ko: '더위에 밴 땀', en: 'the heat of the place has left a fine sheen on her skin, her top clinging lightly at the collar and the small of her back, a few damp strands at her temples; the fabric stays opaque',
        fit: '.', skip: '\\b(?:towel|bathrobe|coat|parka|fur)\\b', groups: ['spa', 'sports'], place_rx: 'furnace|kiln|sauna|oven|forge|desert|dune|greenhouse|kitchen|galley|gym|hot spring|steam|boiler|stove|jungle|oasis|ranch|summer|saltpan|salt pan|dance' },
      { key: 'sheer_light', ko: '역광에 비친 실루엣', en: 'strong light from behind passes through the thin outer fabric, so the outline of her figure shows as a soft silhouette inside it; the inner layer stays fully opaque',
        fit: '\\b(?:dress|sundress|skirt|shirt|blouse|robe|chiffon|slip|kaftan|linen|tunic|gown|hanfu|drape|draped|chiton|sarong|pareo|nightgown|negligee|yukata)\\b', skip: '\\b(?:leather|denim|bikini|swimsuit|swimwear|latex|vinyl|armou?r)\\b', needs_any: ['window', 'sky'], not_has: ['night'] },
      { key: 'slit', ko: '움직임에 벌어진 트임', en: 'the slit or wrap of her skirt has fallen open along one thigh with her movement, baring that leg up to the hip line; the fabric stays in place',
        fit: '\\b(?:slit|wrap|wrapped|qipao|cheongsam|kimono|yukata|sarong|pareo|robe|hanfu|gown|kaftan|side-tie)\\b', skip: '\\b(?:bikini|swimsuit|trousers|pants|jeans|shorts)\\b',
        postures: ['walk', 'step_up', 'sit_chair', 'sit_edge', 'sit_sideways', 'half_kneel', 'kneel'], frames: ['three_quarter', 'full_body', 'environmental'] },
      /* 일하다 풀어지는 순간(2026-11-13 사용자 「옷에 맞더라도 조금은 보이게」) */
      { key: 'sleeves_up', front: true, ko: '소매를 걷고 단추 하나를 풂', en: 'mid-task she has pushed her sleeves up above the elbows and opened one more button at the collar, baring her forearms and collarbones',
        fit: '\\b(?:shirt|blouse|coat|jacket|uniform|coverall|jumpsuit|robe|cardigan|overshirt|lab coat)\\b', skip: '\\b(?:bikini|swimsuit|swimwear|lingerie|bralette|sleeveless|strapless|bandeau)\\b' },
      { key: 'tie_loose', front: true, ko: '넥타이 · 스카프를 풀어 내림', en: 'she has pulled her tie or neck scarf loose and let it hang open, the collar unfastened over her collarbones',
        fit: '\\b(?:tie|necktie|scarf|neckerchief|bow tie|ribbon tie|uniform|suit|blazer)\\b', skip: '\\b(?:bikini|swimsuit|swimwear|lingerie)\\b' },
      /* 장소에서 생기는 순간(2026-11-23 일상컷 장소 보충) — place_rx 로 그 장소에서만. 옷 상태만 말하고 팔 동작은 말하지 않는다 */
      { key: 'splash', ko: '물보라를 뒤집어씀(워터파크)', en: 'a wave or a burst of spray from the slide has just broken over her — water streams down her skin and drips from her hair and chin, droplets glittering, the fabric slick and clinging to her body line; the fabric stays opaque',
        fit: '.', skip: '\\b(?:towel|bathrobe|coat|parka|fur)\\b', place_rx: 'water park|wave pool|water slide' },
      { key: 'snow_flurry', front: true, ko: '눈발 속에 반쯤 연 지퍼', en: 'snow flurries swirl around her after a fast run — flakes caught in her hair and lashes, cheeks flushed, and her front zip has come down halfway to cool off, the collar falling open over the fitted layer beneath',
        fit: '\\b(?:jacket|ski|parka|coat|suit|zip|zip-up|hoodie|anorak|puffer|sweater)\\b', skip: '\\b(?:bikini|swimsuit|swimwear|lingerie)\\b', not_has: ['indoor'], place_rx: 'ski slope|snowy|sledding|snow dome' },
      { key: 'ride_wind', ko: '놀이기구가 일으킨 바람', en: 'the rush of air from a ride sweeping past right behind her whips her hair back and presses her clothes flat against her body line, the hem and every loose piece of fabric fluttering hard',
        fit: '\\b(?:skirt|miniskirt|dress|gown|shirt|blouse|robe|coat|cardigan|cape|scarf|chiffon|tulle|slip|kaftan|sarong|pareo|wrap|flowing|wide-leg|culottes)\\b', skip: '', not_has: ['indoor'], place_rx: 'roller coaster|carousel|amusement park|fairground|water slide|chairlift' },
      { key: 'cheer_spray', ko: '응원석 물세례', en: 'a summer cheering spray fired over the stands has caught her — her top darkened in damp patches and clinging to her body line, droplets beading on her collarbones and arms; the fabric stays opaque',
        fit: '.', skip: '\\b(?:bikini|swimsuit|swimwear|swim|monokini|towel|bathrobe|coat|parka|fur)\\b', needs_any: ['sky'], place_rx: 'stadium|stands of' },
      { key: 'dryer_gust', front: true, ko: '드라이어 바람', en: 'the warm blast of a hair dryer lifts her hair in a loose cloud and flutters her loose neckline open over her collarbones',
        fit: '\\b(?:shirt|blouse|robe|gown|cape|slip|dress|camisole|cami|wrap|kimono|top|tee|knit|sweater)\\b', skip: '', place_rx: 'hair salon|changing room|dressing room|dressing chamber|grooming suite' }
    ],
    situLine: '; right now — {en}',
    /* 코스프레 컷(원소 공방 2026-11-15 에서 옮김, 도시 2026-11-20 — 일상컷 필수 다섯 중 하나, 의상 자체가 그 캐릭터를 드러낸다 · 2026-12-01 게임 / 애니 · 만화 번갈아).
       트리 의상 계열 game_cosplay(cosplay: true). Outfit 줄은 data/game-cosplay.json · data/anime-cosplay.json 의 글(fixed · assigned · again · modest — lib/prompt-city.js cosplayText).
       이 컷은 옷 색 · 데니어 · 세계 평상복 결(세계 소품 사전 clothes)을 얹지 않고, 짧은 꼴 headwear 줄 · 긴 꼴 OUTPUT · WARDROBE · CHARACTER 끝 「도시는 장신구로만」 문장을 아래 줄로 바꾼다.
       수위 낮춤(modest) 캐릭터는 shortModest · wardrobeModest(「glamorous adult outfit」 없이). signature — Outfit 줄 뒤 상징 소품 한 줄(2026-12-01 사용자 「그래 그렇게 해줘」).
       게임 · 작품 · 캐릭터 이름을 지시문에 넣는 것은 사용자 결정 — 「실제 작품 · 상표 이름은 지시문에 쓰지 않는다」 의 예외(이 갈래만) */
    cosplay: {
      short: "Costume: her outfit itself shows that character — the costume's recognisable colours, shapes and parts at first glance, rebuilt as a glamorous adult outfit. She is a real woman wearing a cosplay of that character, not the character: her face, hair colour and body stay exactly as in the attached image — never the character's face, body, creature shape, logo or readable text. Leave behind everything she wears in the attached image — no crown, tiara, helmet, feathers, headpiece, armour or regalia from it, and not the object she holds in it; only the costume's own pieces.",
      shortModest: "Costume: her outfit itself shows that character — the costume's recognisable colours, shapes and parts at first glance, worn by the adult woman herself. She is a real woman wearing a cosplay of that character, not the character: her face, hair colour and body stay exactly as in the attached image — never the character's face, body, creature shape, logo or readable text. Leave behind everything she wears in the attached image — no crown, tiara, helmet, feathers, headpiece, armour or regalia from it, and not the object she holds in it; only the costume's own pieces.",
      output: "OUTPUT: one standalone off-duty scene of her wearing the cosplay chosen in SCENE, as worn to a costume event, a photo shoot or at home. In this cut the character shows in the outfit itself: its recognisable colours, shapes and parts. Everything else follows SCENE (chosen).",
      wardrobe: "WARDROBE: change her clothes completely into the cosplay SCENE describes. From the attached image take only her face, hair and body — not its garment, armor, regalia, ornaments, implants, the object she holds or background. The costume must read at first glance as that character's look, rebuilt as a glamorous adult outfit; she is a real woman in a cosplay of that character, not the character — her face, hair colour and body stay as in the attached image; never the character's face, body, creature shape, logo or readable text.",
      wardrobeModest: "WARDROBE: change her clothes completely into the cosplay SCENE describes. From the attached image take only her face, hair and body — not its garment, armor, regalia, ornaments, implants, the object she holds or background. The costume must read at first glance as that character's look, worn by the adult woman herself; she is a real woman in a cosplay of that character, not the character — her face, hair colour and body stay as in the attached image; never the character's face, body, creature shape, logo or readable text.",
      city: "Her city stays out of this outfit; the outfit is the character's cosplay SCENE describes.",
      signature: "Signature item: whatever the tailoring, keep {character}'s single most recognisable signature item or detail clearly visible — the piece fans know the character by at first glance (a trademark accessory, emblem, prop replica or colour mark)."
    },
    shortAll: true,   /* 모든 화풍이 짧은 일상컷(2026-11-08 「다른 화풍도 켜주고」) — 판에 casualShort: false 면 옛 꼴 */
    short: {
      output: "Output: one vertical 2:3 image, 1024×1536.",   /* 크기(2026-11-09) — 짧은 판에서 빠졌던 것 */
      /* 화면비마다(2026-11-23 — 계획의 scene.aspect, 공용 모듈 aspectFor: 눕는 자세 · 환경 컷 3:2, 허리 위 · 3/4 1:1). 자유 설계 칸은 늘 2:3 */
      outputs: { '2:3': "Output: one vertical 2:3 image, 1024×1536.", '1:1': "Output: one square 1:1 image, 1024×1024.", '3:2': "Output: one horizontal 3:2 image, 1536×1024." },
      who: { city: "the personification of {city_en}" },
      input: "Use the attached image as the reference: the same adult {people} woman — {who} — seen off duty in her everyday life. Keep her face, eye colour, hair colour, skin tone and body exactly; change only her clothes, pose and place. Do not reuse earlier conversation images.",
      beauty: "She is strikingly beautiful and refined — harmonious features, clear luminous skin, graceful posture — while her own face stays distinct: her face shape, eyes, brows, nose and lips follow the attached image, not a generic pretty face.",
      face: "Face: exactly the attached image's face — the same short midface and face length-to-width ratio; the camera angle, pose, bangs or a headpiece never make her face look longer or her jaw heavier.",
      keep: "Keep this rendering exactly as in the attached image — the same finish, line, shading, skin and colour treatment.",
      expose: {
        bold: "worn with maximal styling presence — the chosen outfit worn in its most revealing version — a deep neckline with natural cleavage, bare shoulders, a cropped or open-back cut, a short hem or high slit showing the thighs, as far as the outfit allows, skin clearly showing",   /* 2026-11-24 삼국지 수준으로(사용자 「공방들 다 삼국지 수준으로 맞춰줘」) — 삼국지 ADV_VAL skin_exposure.bold 와 같은 글 + overall_intensity strong */
        moderate: "some exposed shoulders, arms or lower legs",
        low: "mostly covered"
      },
      body: "following her own figure exactly as in the attached image — her build and proportions unchanged; intimate areas covered",   /* 2026-11-29 「curvy figure」 를 뺐다 — 체형이 슬림 글래머 · 늘씬 · 탄탄인 사람에게도 붙었다(새 도시 설계 에이전트 보고 → 사용자 「고쳐줘」) */
      legend: "Her city — {traits} — may show in the outfit's details, motifs or small accessories.",
      /* 세계 그림의 관 · 머리 장식 · 예복 장식은 가져오지 않는다(2026-11-09 장료 일상 세 장에 초승달 관 · 깃털이 남았다 — 사용자 「응 b는 고쳐줘」) */
      headwear: "Leave behind everything she wears in the attached image — no crown, tiara, helmet, feathers, headpiece, hairpins from it, armour or regalia — and leave behind the object she holds in it; her hair is styled for the everyday outfit, with at most one small accessory.",
      light: "Light: the place's own light, lit and coloured the way this style renders light and skin.",
      end: "One figure in focus, natural hands with five fingers, any background people adults, no text, numbers, logo or watermark.",
      /* 돌봄 장소(트리 묶음 companion — 2026-11-23): 한 사람 + 장면이 이름 부른 동물 한 마리 */
      endCompanion: "One woman in focus with exactly one animal companion as the scene describes — a separate animal at its own natural scale, its body never merged with hers, not a second human; no other animals. Natural hands with five fingers, no text, numbers, logo or watermark.",
      /* 사건 컷(2026-11-29) — 주변 사람들이 같은 사건에 반응한다(표 events 의 world) · 표정은 분명하게(EXPRESSION 첫 문장 뒤) */
      endEvent: "One figure in focus; the people around her belong to the same event and react to it — {world} — sized for their distance, never posing beside her or facing the camera. Natural hands with five fingers, no text, numbers, logo or watermark.",
      exprEvent: "Show it clearly — the feeling of the event reads at once in her brows, eyes and mouth."
    },
    /* 동물(2026-11-23 사용자 — 몸에 붙어 나와 막아 두던 것을 장소로 연다): 보통 장소엔 동물 없음, 동물원 · 수족관 · 동물 카페 · 연못(트리 animals)은 배경에만, 돌봄 장소는 endCompanion · figureCompanion */
    creatures: {
      none: "Any animal or creature that belongs to the place stays separate from her at its own natural scale — never touching, held by or merged with her body.",   /* 2026-11-26 사용자 「동물,다른 생물 없음은 규칙 이제 없애도 될 거 같은데. 배경속 인물들도 보면 메인 인물이랑 컷에서 잘 안어울리게 배치되서 그림이 어색해.」 — 「없음」 금지를 풀고 몸에 붙지 않게만 */
      background: "Animals of this place appear only in the background — behind glass, fences or at a distance, at natural scale, never touching or merged with her."
    },
    /* 세계 그림의 손 물건(설계표 worlds.<세계>.hold.en 의 첫 마디) — 일상컷에서 손에 들지 않고 작은 장신구 · 곁의 물건으로만(2026-11-25 사용자 「카페에서 랜치라든가 …
       삼국지나 포켓몬처럼 악세사리 형식으로」 — 삼국지 weaponCharm · DESIGN 줄이 본보기). 짧은 꼴은 headwear 줄 뒤, 긴 꼴은 CHARACTER 뒤. 코스프레 컷엔 없다 */
    accessory: "SIGNATURE ACCESSORY: her world's signature object — {hold} — appears only as one small accessory shaped after it (a charm, brooch, pendant or hair ornament) or set down beside her in the scene; she does not hold it unless PROP names it.",
    /* 세계컷 색 · 디테일(2026-12-11 사용자 「1,2,3 다 해줘」 — 일상컷에 세계컷의 특징 · 색 구성을 더). 계획기 worldize 가 묶음마다 wcol 넷 · wdet 셋(캐릭터만의 컷은 늘 wcol).
       color — 옷 색 줄 대신, {palette} = 「 — <고른 안 palette 글>」(우리 1안 palette · 2안 palette_alt) 또는 ''(GPT 설계 — 첨부 그림 옷 색만). detail — 옷 무늬 · 단 · 모티프 하나(손 물건은 SIGNATURE ACCESSORY 줄 몫).
       headwear — 짧은 꼴 「두고 온다」 줄을 그 컷만 이것으로(물건은 두고, 색 · 모티프 하나만 건너온다). output · wardrobeTail — 긴 꼴(casualShort 꺼진 화풍)의 「옷에 세계 색 · 무늬 없음」 말 대신 */
    worldWear: {
      color: "World colours: this everyday outfit wears the same colour combination as her outfit in the attached image{palette}. Its base colour is the main colour of the outfit, the other colours are secondary pieces and the accent colour shows only as small accents — everyday clothes in those colours, not the costume itself.",
      detail: "World detail: one signature pattern, trim or motif from her outfit in the attached image carries into this everyday outfit as a print, trim, embroidery or one small panel — only the motif, never the costume itself, its armour, headpiece or regalia, and not her signature object.",
      headwear: "Leave behind every piece she wears in the attached image — no crown, tiara, helmet, feathers, headpiece, hairpins from it, armour or regalia — and leave behind the object she holds in it; only its colours or one motif carry over into the new everyday clothes, as the lines above say. Her hair is styled for the everyday outfit, with at most one small accessory.",
      output: "OUTPUT: one standalone off-duty scene of her in the outfit chosen in SCENE; her world shows only through accessories, objects around her and the world colours or world detail SCENE names — never as armor, regalia or a costume. Everything else follows SCENE (chosen).",
      wardrobeTail: "From the attached image's outfit carry over only what SCENE names — its colour combination or one pattern, trim or motif — onto these new everyday clothes; never its garment, armour, headpiece or regalia."
    },
    /* 팔레트·시각 언어는 장신구 힌트로만. 피부·머리·눈은 첨부 그림의 그 사람 */
    design: "DESIGN (accessory hints only): her city's visual language — {traits} — may inform at most one small accessory, a hair ornament or an object beside her, in its palette ({palette}). The clothes keep the chosen outfit's own colours; her skin, hair and eyes stay as in the attached image.",
    /* 2026-11-01 — 「soft full cheeks · soft smile」 을 뺐다(얼굴을 하나로 만들었다). 얼굴 · 나이는 첨부 그림의 그 사람, 표정은 SCENE 의 것 */
    age: "AGE: the same adult woman as in the attached image — keep her own face shape, cheekbones, eye proportions and skin tone exactly; minimal facial lines (no nasolabial folds, crow's feet, under-eye bags or cheek creases).",
    output: "OUTPUT: one standalone off-duty scene of her in the outfit chosen in SCENE; her city shows only through accessories and objects around her — never in the outfit's colours, patterns or cut, never as armor, regalia or a costume. Everything else follows SCENE (chosen).",
    frame: "FRAME: {frame} image. Compose the image for this frame; COMPOSITION in SCENE sets how much of her shows.",
    crop: "CROP: {edge}. This crop wins over every other line: details apply only to the part that shows, and the outfit reads through its visible neckline, straps, fabric and colour. Never widen the framing to show a hidden support, hand or leg; a limb crossing the edge runs naturally on past it, never cut off or fading out inside the image.",
    /* 시대 하나(2026-11-19 Task 4 — 트리 표 eras 는 now 하나: 그 세계의 하루). 원소의 「지금 현실 · 쓰임의 현장 · 나라 안 · 무대」 넷은 걷었다 — 시대는 곧 세계(참고 그림의 세계).
       긴 판(casualShort 가 꺼진 화풍)은 이 줄, 짧은 판은 아래 life.world 줄 */
    era: {
      now: "WORLD: an ordinary day in {city_en} as her world knows it — {world}. This is her world's own everyday life, not our present day: every made thing around her — tools, cups, lamps, signs, vehicles, money and devices — is made the way her world makes them; no second character, no readable text."
    },
    /* 일상컷 = 그 세계의 그 도시의 하루(설계 3-1절). 생활 장면표(data/city-life.json) · 세계 소품 사전(data/world-props.json) 을 싣는 줄들.
       world 의 {world} = 설계표 vocab.casual_world.<세계>.en(세계의 결 — 명소 목록인 도시 세계 글이 아니다, 2026-11-19), 다음 줄에 guard_en */
    life: {
      world: "World: an ordinary day in {city_en} as her world knows it — {world}. This is her world's own everyday life, not our present day: every made thing around her — tools, cups, lamps, signs, vehicles, money and devices — is made the way her world makes them.",
      around: "Around her, as her world makes them: {props}.",
      season: "Season: {en}.",
      /* 실내 장소면 계절은 창밖 · 옷차림으로만(2026-11-20 사용자 「계절표현이 보니까 나무들로 되있던데, 실내공간까지 따라들어오는것 같아」) */
      seasonIn: "Season: {en} — but she is indoors: show the season only through a window or in her clothing; no blossoms, petals, falling leaves, snow or trees inside the room.",
      weather: "Weather: {en}.",
      /* 금지 — 화풍 글의 「No …」 와 그 세계 banned_en. 지시문 맨 끝 한 단락(sections.negative) — 금지 낱말이 나와도 되는 곳은 여기뿐 */
      avoid: "Avoid: {list}.",
      avoidWorld: "Nothing from our present day in her world: {list}."
    },
    eraOther: "ERA: {en}.",
    worldPlace: "the place named in WORLD",
    screens: "SCREENS: any monitor, screen, poster or sign shows only abstract colored light, simple shapes or blank art — no readable text or numbers, no logo.",
    wardrobe: "WARDROBE: change her clothes completely. From the attached image take only her face, hair and body — not its garment, armor, regalia, ornaments, implants, the object she holds or background. Dress her exactly as SCENE describes; that outfit must read at first glance, keeping its own recognisable colours and parts. Do not carry the attached image's palette, patterns or trim into the outfit; her city belongs in accessories and props, never in the clothes — never restyle the chosen outfit into her city's palette, materials, patterns or regalia.",
    /* 가까운 컷의 옷 줄 — 「옷이 한눈에, 알아볼 부분이 다」 가 크롭 밖 치마·드레스 자락까지 불렀다(game 조조전 일상, 2026-10-29) */
    wardrobeClose: "WARDROBE: change her clothes completely. From the attached image take only her face, hair and body — not its garment, armor, regalia, ornaments, implants, the object she holds or background. Dress her exactly as SCENE describes; the part of that outfit inside the crop must read at first glance in its own colours. Do not carry the attached image's palette, patterns or trim into the outfit; her city belongs in accessories and props, never in the clothes — never restyle the chosen outfit into her city's palette, materials, patterns or regalia.",
    angle: "ANGLE: the attached image fixes who she is, not how she is posed or shot. Do not copy its head angle, head tilt, gaze direction, face size in frame, camera height or crop — turn her head, set her gaze and place the camera exactly as SCENE describes, and let her face read naturally from that new angle (profile, three-quarter, looking down or away), with her features staying the same. No default card pose, no default front-facing portrait.",
    /* 돌아보기 — 등이 카메라 쪽이고 고개를 어깨 너머로 돌렸을 때만. 눈이 어디를 보는지는 GAZE 줄이 정한다 */
    lookBack: "LOOK-BACK: her back is toward the camera and her head turns at most a quarter turn over one shoulder — the face shows in profile or three-quarter view, never full-front on a back-facing torso. Her chin sits just above the near shoulder, the far eye and cheek may be partly hidden, the side of the neck shows the turn and the shoulder line continues behind the head. Where her eyes go follows GAZE.",
    /* 붐비는 장소(레드카펫·입장 줄·관중석)는 작고 흐린 배경 인물을 허용한다(game 사용자 2026-10-29) */
    /* 배경 인물(2026-11-26 — 작고 흐린 「스티커」 처럼 따로 놀았다): 같은 바닥 · 거리만큼의 크기 · 같은 빛과 화풍 · 제 할 일, 카메라를 보거나 그녀 옆에 줄 서지 않게, 조용한 곳엔 아무도 */
    figure: "ONE MAIN FIGURE: she is the only character in focus. Where the place is busy, a few adult background people may share the scene — same ground, light and style, sized for their distance, busy with their own activity, never facing the camera or posing beside her; quiet or private places stay empty. No logo, no watermark, no speech bubble, no frame border. No readable text or numbers.",
    /* 사건 컷(2026-11-29 포켓몬공방 → 사용자 「다른 공방에도 적용해줘」, 표 events — 계획의 event): SCENE 의 자세 · 받침 · 손 · 소품 · 다리 · 시선 · 돌아보기 줄 대신 EVENT · ACTION · GAZE 줄(몸은 사건이 정한다),
       COMPOSITION 은 프레이밍 · 카메라 · 화면 자리만(환경 컷은 wide). 사건에 world(주변의 반응)가 있으면 ONE MAIN FIGURE 줄이 figure. 표정은 expr(긴 꼴 refLock — 약하게만 주면 첨부 그림의 웃는 얼굴로 돌아갔다, 포켓몬공방 API 시험) */
    event: {
      line: "EVENT — the picture is about this instant, caught mid-way: {event}.",
      action: "ACTION: she is caught in the middle of the event, not posing for anyone — her whole body, both hands and her gaze do what the event needs; one clear, readable action. She does not look at or play to the camera unless the event makes her; no display stance — no wide-planted legs, cocked hip or arched back held for the viewer — her legs and weight move with the event, mid-step, braced, leaning or off balance. Her face shows what the event makes her feel.",
      /* 가까운 사건 컷(2026-11-30 거리 섞기 — 가슴 위 · 허리 위 · 얼굴 클로즈업, 표 events 의 frames): 다리 · 몸무게 줄 대신 프레이밍 안의 얼굴 · 손 · 어깨로 */
      actionClose: "ACTION: she is caught in the middle of the event, not posing for anyone — her face, hands and shoulders do what the event needs, and the cause of the event is right there in the frame with her; one clear, readable action, the framing stays as close as COMPOSITION says. She does not look at or play to the camera unless the event makes her. Her face shows what the event makes her feel.",
      gaze: "GAZE: her eyes are on whatever the event is about — what she reaches for, looks up at, catches or reacts to — never on the viewer; her face turns with them.",
      gazeClosed: "GAZE: her eyes stay closed as the event describes; her face turns toward it, never toward the viewer.",   /* 눈 감은 사건(조는 · 눈 감고 볕 쬐는 …) — 「eyes on whatever」 대신(2026-12-15 지시문 검토 I245 · I432) */
      wide: "she takes up no more than about a third of the frame, so the event and the place read first",
      figure: "ONE MAIN FIGURE: she is the only character in focus; the people around her belong to the same event and react to it — {world} — same ground, light and style, sized for their distance, never posing beside her or facing the camera. No logo, no watermark, no speech bubble, no frame border. No readable text or numbers.",
      expr: " Show it clearly — the feeling of the event reads at once in her brows, eyes and mouth; her face shape and features stay exactly as in the attached image."
    },
    figureCompanion: "ONE MAIN FIGURE: she is the only person in focus, with exactly one animal companion as SCENE describes — a separate animal at its own natural scale, its body never merged with hers, not a second human and not dressed like her; no other animals. Where the place is busy, a few adult background people may share the scene — same ground, light and style, sized for their distance, busy with their own activity, never facing the camera or posing beside her; quiet or private places stay empty. No logo, no watermark, no speech bubble, no frame border. No readable text or numbers.",
    anatomy: "ANATOMY: natural adult proportions, about 7.5 heads tall — height from the legs, never a smaller head or a longer neck. The neck is a natural length and the head sits close to the shoulders. No body-part enlargement, no extra limbs.",
    /* 가까운 컷의 몸 줄 — 「7.5 등신·키는 다리에서」 가 전신을 부른다(game 스파2 일상, 2026-10-29) */
    anatomyClose: "ANATOMY: natural adult proportions, never a smaller head or a longer neck. The neck is a natural length and the head sits close to the shoulders. No body-part enlargement, no extra limbs.",
    body: "BODY: a normal human body — one head, two arms and two legs, each joined at its natural joint; elbows, knees and wrists bend the human way. Hands and feet may be partly hidden by the pose, what she holds or the frame. Right and left mean her own right and left, not the viewer's.",
    hands: "HANDS: natural human hands, no extra or duplicated limbs; each visible hand joins through its wrist and forearm to the matching shoulder. A hand may stay outside the crop, and fingers may be partly hidden by a grip.",
    handBusy: "her own {side} hand is in PROP",
    propOne: "with her own {side} hand she {action}; it is all she holds",
    propBoth: "with both hands she {action} — her own right hand {right}, her own left hand {left}",
    /* 방향형 컷(scene.staging 'free', 2026-12-19 일상컷 반복 줄이기 4단계 — 신수 · 원소 공방에서 옮김, 사용자 「캐릭터 외형과 화풍은 엄격하게 고정하고, 장면 연출은 생성 모델에 좀 더 자유를 주는 방향」 ·
       「4단계에 시키지 않은 소품 방지는 빼줘봐」): 두 손 · 다리 · 받침 줄 대신 MOMENT · STAGING 한 줄, 소품은 「무엇을 든다」 만(어느 손 · 「it is all she holds」 없음).
       stagingNoMoment — 순간 글을 만들지 않는 손(뜻이 없는 손 · 받치거나 얹는 손 · 자세 글을 따르는 팔), stagingMomentEn — 손 글에 좌우가 박힌 두 손 값의 순간 글 */
    propStage: "she {action}",
    staging: "STAGING: her hands, arms and legs, and whatever she leans on, sits against or rests on, are left to you — choose them so this moment reads naturally in this place; each hand does one thing only; she is inside her own moment, not holding a display pose for the viewer. Her posture, body direction, head turn, camera height and gaze stay exactly as the lines above set them.",
    stagingNoMoment: ["out", "natural", "down", "hip", "pocket", "rail", "edge_brace", "floor_brace", "floor_front", "lap", "wall_palm", "roof_rest", "edge_brace_both", "slide_edges", "swim_arms", "yoga_arms", "jog_arms", "move_arms"],
    stagingMomentEn: { baton_beat: "she lifts a slim conductor's baton for the first beat, her other hand raised open beside it" },
    /* 소품 표의 「알아볼 거리」(signature) 자리 — 그 도시 · 그 세계의 작은 물건(설계표 hold). 보통은 트리 거르기(signature_hold 비움)가 고르지 않게 한다 */
    signatureProp: "{hold}",   /* 설계표 worlds.<세계>.hold.en — 2026-11-25부터 카드가 signature 를 비워 새 장면은 고르지 않는다(옛 기록 · 캐릭터만의 컷 ownProp 자리) */
    glasses: "; she wears thin-framed glasses"
  };
  /* 일상컷 고정값 — pkm·game 과 같다(IMAGE_RULES 일상컷 고정값). 생성기가 이 값으로 고르고 잠근다; 조립기도 빈 값이면 이 값으로 */
  var CASUAL_FIXED = { axes: { overall_intensity: 'strong', skin_exposure: 'bold' }, aspect: '2:3' };
  var ASPECT_OPTIONS = ['2:3', '3:2', '1:1', '9:16', '16:9'];
  /* 화면비 → FRAME 줄. 그림 크기는 2:3 이 1024×1536 · 1:1 이 1024×1024 · 3:2 가 1536×1024(그림 API 가 받는 셋 — 일상컷 화면비는 계획이 정한다, 2026-11-23) */
  var ASPECT_FRAME = { '2:3': 'a vertical 2:3 (1024×1536)', '3:2': 'a horizontal 3:2 (1536×1024)', '1:1': 'a square 1:1 (1024×1024)',
    '9:16': 'a tall vertical 9:16', '16:9': 'a wide horizontal 16:9' };
  /* CROP 줄의 아래 가장자리 — 「이 크롭이 이긴다」 만으로는 넓게 나왔다. 어디서 잘리는지를 말한다 */
  var CROP_EDGE = {
    waist_up: 'a waist-up shot — the bottom edge crosses her waist; hips, legs and feet are out of frame',
    chest_up: 'a chest-up shot — the bottom edge crosses just below her bust; waist, hips and legs are out of frame',
    face_close: 'a close-up — her face and hair fill most of the frame and the bottom edge crosses at her collarbones; nothing below the shoulders shows, and her hands and anything she holds stay below the frame unless raised to her face',
    detail: 'a detail shot — only the part of her the scene names fills the frame'
  };
  var CLOSE_FRAMES = Object.keys(CROP_EDGE);
  /* 추가 연출·장면 글에 이 말이 보이면 「손·소품은 칸에서 고르세요」 경고(막지는 않는다) */
  var CASUAL_HAND_WORDS = /\b(hold|holds|holding|hand|hands|grip|grips|cup|glass|phone|book|camera)\b|손|쥐|든다|들고|잔을/i;
  /* 가까운 컷의 노출 풀이 — 「배·다리 노출」 이 크롭 밖을 부른다. 노출은 CROP 안에서만, 컷은 움직이지 않는다 */
  var CLOSE_AXIS_GUIDES = { skin_exposure: {
    moderate: 'some exposed shoulders or arms inside the crop, with the chest covered',
    bold: 'more bare shoulder and collarbone inside the crop; the crop stays exactly where CROP sets it and never moves down to show more; cover the chest' } };
  /* 렌즈 — 버전2 는 프레이밍에 따라 자동(표 lens). [ko, en] */
  var LENS_GUIDES = {
    wide24: ['24mm 광각: 주변 장소와 앞뒤 거리감이 넓게 드러나요. 가까운 손발이나 얼굴이 과장되지 않도록 억제해요.',
      '24mm-equivalent wide-angle impression with spacious environmental depth; use enough camera distance to avoid stretching the face or limbs.'],
    documentary35: ['35mm 준광각: 인물과 주변 상황을 균형 있게 담는 생활 스냅 느낌이에요.',
      '35mm-equivalent environmental perspective balancing the woman and the setting with moderate depth.'],
    natural50: ['50mm 표준: 앞뒤 거리감을 과하게 벌리거나 압축하지 않는 무난한 표현이에요.',
      '50mm-equivalent natural perspective with balanced proportions and modest depth compression.'],
    portrait85: ['85mm 준망원: 배경이 조금 가까워 보이고 얼굴과 몸의 원근감이 차분해져요.',
      '85mm-equivalent short-telephoto perspective from a suitable distance, with gentle background compression.'],
    telephoto135: ['135mm 망원: 앞뒤 공간이 압축되고 배경 요소가 겹쳐 보여요.',
      '135mm-equivalent telephoto perspective from farther away, with compressed background depth and unchanged anatomy.']
  };
  /* 일상컷 두 축 — 장부(IMAGE_RULES)가 보는 축. 값·풀이는 pkm·book·game 과 열쇠가 같다 */
  var LOCAL_AXES = ['overall_intensity', 'skin_exposure'];
  var ADVANCED_OPTIONS = {
    overall_intensity: ['AUTO', 'restrained', 'sensual', 'bold', 'strong'],
    skin_exposure: ['AUTO', 'low', 'moderate', 'bold']
  };
  var ADVANCED_LABELS = { overall_intensity: ['Overall Intensity', '전체 강도'], skin_exposure: ['Skin Exposure', '피부 노출 정도'] };
  var ADV_AXIS = { overall_intensity: '이 장면의 스타일링과 분위기를 얼마나 강하게 표현할지 정해요.', skin_exposure: '가슴·골반을 제외한 부위의 노출 정도.' };
  var ADV_VAL = {
    overall_intensity: { restrained: '절제', sensual: '자연스럽게 관능적', bold: '과감', strong: '가장 강함' },
    skin_exposure: { low: '적게', moderate: '보통', bold: '많이' }
  };
  var SCENE_AXIS_GUIDES = {
    overall_intensity: {
      restrained: ['의상과 태도를 차분하게 절제해요. 노출량은 별도 선택이에요.', 'understated styling and restrained demeanor; exposure is separate'],
      sensual: ['부드러운 옷의 흐름과 여유 있는 몸짓으로 관능미를 표현해요.', 'sensual fabric drape and relaxed expressive posture; no automatic extra exposure'],
      bold: ['대담한 의상선과 자신감 있는 태도로 강도를 높여요.', 'bold outfit lines and confident demeanor; honor chosen coverage'],
      strong: ['선택한 장면 안에서 의상·태도의 존재감을 가장 강하게 해요.', 'maximal styling presence within the scene; retain chosen exposure and anatomy']
    },
    skin_exposure: {
      low: ['목·손 정도의 제한된 노출이에요. 직접 지정한 의상이 우선해요.', 'mostly covered clothing, limited neck/hand exposure unless outfit is explicit'],
      moderate: ['팔이나 종아리 등 일부 부위를 드러내요. 가슴·골반은 가려요.', 'some exposed arms or lower legs, with chest and pelvis covered'],
      bold: ['어깨·등·복부·다리에서 장면에 맞는 부위를 더 드러내요. 가슴·골반은 가려요.', 'more scene-appropriate shoulder, back, midriff or leg exposure; cover chest and pelvis']
    }
  };
  /* 표정 — 열쇠는 pkm·book·game 과 같다. 버전2 는 트리 표 expressions(시선 말 없는 문장)가 있으면 그것, 없으면 여기 문장에서 시선 말을 뗀 것 */
  var EXPRESSION_OPTIONS = [
    ['', 'AUTO — 자동'], ['calm', 'calm — 차분함'], ['focused', 'focused — 집중'], ['soft_smile', 'soft smile — 옅은 미소'], ['half_smile', 'half-smile — 은은한 미소'],
    ['playful', 'playful — 장난기'], ['confident', 'confident — 자신감'], ['sensual', 'sensual — 자연스러운 섹시'], ['provocative', 'provocative — 도발적이되 비노출'],
    ['sleepy', 'sleepy — 졸린 느낌'], ['candid', 'candid — 생활감'], ['mildly_annoyed', 'mildly annoyed — 약간 짜증'], ['surprised', 'surprised — 놀람'],
    ['curious', 'curious — 호기심'], ['serious', 'serious — 진지함'], ['amused', 'amused — 재미있어하는'], ['bored', 'bored — 심드렁함'], ['pensive', 'pensive — 생각에 잠긴'],
    ['smug', 'smug — 우쭐한'], ['gentle', 'gentle — 온화함'], ['determined', 'determined — 결의에 찬'], ['exhausted', 'exhausted — 지친'], ['nostalgic', 'nostalgic — 아련한'],
    ['unimpressed', 'unimpressed — 시큰둥함'], ['flustered', 'flustered — 당황한'], ['proud', 'proud — 자랑스러운'], ['wistful', 'wistful — 그리운 듯한'],
    ['mischievous', 'mischievous — 짓궂은'], ['relieved', 'relieved — 안도한'], ['cold_smile', 'cold smile — 차가운 미소'], ['laughing', 'laughing — 소리내어 웃는 · 눈 감김'],
    ['laughing_open', 'laughing, eyes open — 소리내어 웃는 · 눈 뜬 채'], ['wink', 'wink — 윙크'], ['lip_bite', 'lip bite — 입술 깨물기'], ['heavy_lidded', 'heavy-lidded — 나른한 눈'], ['knowing_smirk', 'knowing smirk — 비웃는 미소'],
    ['pout', 'pout — 입술 내밀기 · 눈 뜬 채'], ['pout_kiss', 'kiss pout — 입술 내밀기 · 눈 감고']   /* 2026-12-09 귀여운 포즈 — 일상컷은 그 추천(pout_close · 볼 콕 · 꽃받침)에서만 */
  ];
  var EXPRESSION_DETAIL = {
    calm: 'relaxed brow, softly open eyes, lips closed and unstrained, no smile',
    focused: 'slightly drawn brow, narrowed steady eyes fixed on one point, mouth firmly closed',
    soft_smile: 'faint upward pull at the mouth corners, lips together, warmth reaching the lower eyelids',
    half_smile: 'one mouth corner lifted higher than the other, lips closed, gaze slightly to the side',
    playful: 'asymmetric grin with teeth just showing, one brow raised, eyes narrowed with amusement',
    confident: 'level brow, direct unhurried gaze, chin slightly raised, mouth closed and composed',
    sensual: 'heavy-lidded eyes, lips slightly parted and relaxed, brow smooth, chin a little lowered',
    provocative: 'direct challenging gaze under lowered lids, one brow raised, mouth corner tugged in a slight smirk',
    sleepy: 'heavy drooping eyelids, unfocused gaze, softened slack mouth, brow low and relaxed',
    candid: 'caught mid-motion, eyes off camera, mouth in an unposed in-between shape',
    mildly_annoyed: 'inner brows drawn together, one eye slightly narrowed, mouth pressed flat to one side',
    surprised: 'raised brows, widened eyes with visible upper white, mouth open in a small round shape',
    curious: 'one brow raised higher, head tilted, eyes wide and attentive, lips slightly parted',
    serious: 'level lowered brow, steady unblinking gaze, mouth closed in a straight line, jaw set',
    amused: 'crinkled lower eyelids, closed-lip smile pushing the cheeks up, brows relaxed',
    bored: 'lidded half-open eyes looking away, slack mouth, brows flat and unengaged',
    pensive: 'gaze angled down and away, slightly furrowed brow, lips lightly pressed or touched',
    smug: 'one mouth corner lifted, lids lowered in a knowing look, chin tipped slightly up',
    gentle: 'softly lowered brows, warm relaxed eyes, faint closed-lip smile, no tension anywhere',
    determined: 'brows pulled down and in, hard forward gaze, jaw clenched, mouth a tight line',
    exhausted: 'drooping lids and brows, dull unfocused gaze, mouth slightly open and slack, shoulders of the face fallen',
    /* 향수(2026-11-10) — 「gaze past the camera」 가 시선을 위로 올려 턱이 들렸다(오가네손) → 카메라 바로 옆 · 눈높이 */
    nostalgic: 'soft distant eyes looking just beside the camera at her own eye level, faint wistful half-smile, brows gently raised at the inner ends',
    unimpressed: 'flat level brows, half-lidded deadpan stare, mouth in a straight unmoved line',
    flustered: 'raised inner brows, darting or averted eyes, mouth slightly open, faint blush across the cheeks and nose',
    proud: 'chin lifted, brows level, eyes bright and steady, closed-lip smile with a firm mouth',
    wistful: 'gaze softened and directed slightly upward or away, faint sad smile, inner brows raised',
    mischievous: 'narrowed sparkling eyes, one brow up, closed-lip grin pushed to one side',
    relieved: 'brows released upward and outward, eyes half closed, breath-out mouth slightly open, whole face loosened',
    cold_smile: 'mouth smiling while the eyes stay flat and unsmiling, brows level, gaze direct and unwarm',
    laughing: 'head tipped back slightly, eyes squeezed nearly shut, mouth open wide with teeth showing, cheeks raised high',
    laughing_open: 'mouth open wide in a laugh with teeth showing and cheeks raised, but the eyes stay open and engaged — lids only slightly narrowed, gaze still readable rather than squeezed shut',
    wink: 'one eye closed in a playful wink while the other stays open and bright, one mouth corner lifted in a small smile, brows relaxed',
    lip_bite: 'lower lip caught lightly between her teeth, eyes half-lidded and steady',
    heavy_lidded: 'heavy-lidded, half-closed eyes, lips softly parted and relaxed',
    knowing_smirk: 'one corner of her mouth tugged up in a knowing smirk, eyes narrowed slightly',
    pout: 'lips pushed forward in a playful pout, cheeks a little puffed, eyes open and bright',
    pout_kiss: 'lips pursed forward in a small kiss pout, eyes gently closed, brows relaxed'
  };

  /* 얼굴 설계 — 설계한 얼굴형 · 이목구비가 있어도 얼굴 느낌이 비슷하게 나왔다(사용자 2026-11-01 「얼굴형이나 이목구비를 설계로 나눠놔도 얼굴 느낌이 비슷하게 나오는것 같아」).
     판타지 열여섯 장의 얼굴을 모아 보니 큰 눈 · 갸름한 턱 · 흰 피부 · 같은 옅은 미소 — 다른 것은 머리뿐. 까닭: 모두에게 같은 AGE 줄(「soft full cheeks · soft smile」), 화풍 줄의
     「controlled anime facial design」, 전신 2:3 에서 코 · 입 차이는 안 보인다. 그래서 전신에서도 읽히는 칸을 더한다 — 나이감 · 인상 · 피부 톤 · 눈 크기 · 눈꼬리 · 표식(점 · 주근깨 · 화장) ·
     기본 표정(EXPRESSION_DETAIL 열쇠), 세계마다 앞머리. 설계표 look 에 인상(impression)이 있는 카드만 이 줄로 쓴다(시험 셋 → 사용자 확인 뒤 나머지) */
  var FACE_DESIGN = {
    head: "FACE — she must read as her own person at a glance, NOT the style's default pretty face and not a sister of the other characters: {items}.",
    age: {
      nineteen: 'AGE: nineteen years old adult — a fresh, youthful adult face; no facial lines.',   /* core v14 — 2026-12-06 사용자 「성인 나이 지시에 nineteen years old adult 도 만들어줘」 */
      baby_faced: 'AGE: a baby-faced adult woman in her twenties — a fresh, youthful face that looks younger than her years, softly rounded cheeks and bright eyes; clearly a grown woman; no facial lines.',   /* core v15 동안 — 2026-12-06 */
      early_20s: 'AGE: about twenty — a fresh young-adult face; no facial lines.',
      mid_20s: 'AGE: mid-twenties — a clear adult face; no facial lines.',
      late_20s: 'AGE: late twenties — a settled, mature adult face; no wrinkles, folds or under-eye bags.',
      early_30s: 'AGE: early thirties — a poised, mature face; at most faint lines, no deep folds or under-eye bags.'
    },
    impression: {
      elegant: 'an elegant, refined presence', cool: 'a cool, aloof beauty', sharp: 'a sharp, striking, intense look', mature: 'a mature, poised woman',
      soft: 'a soft, gentle warmth', glamorous: 'a glamorous, sultry allure', rugged: 'a rugged, tough, outdoorsy look', stoic: 'a stoic, unreadable reserve',
      boyish: 'a boyish, mischievous tomboy energy', regal: 'a regal, imperious haughtiness', cute: 'a cute, bright-eyed sweetness', cheerful: 'a cheerful, sunny openness',
      languid: 'a languid, sleepy-eyed ease', fierce: 'a fierce, wild ferocity', melancholic: 'a quiet melancholy', androgynous: 'a striking androgynous handsomeness', innocent: 'a clear, innocent purity',
      /* 2026-11-23 인상 열네 열쇠 더함(사용자 「다 넣어주고 공방 다 적용해줘」 — 글은 style-atelier core v7, 블록이 덮는다) */
      seductive: 'a seductive, smouldering allure — a slow, inviting gaze', provocative: 'a provocative, teasing boldness — a challenging, half-lidded stare and a knowing closed-lip smile',
      decadent: 'a decadent, world-weary glamour — heavy-lidded eyes and a jaded, careless poise', femme_fatale: 'a dangerous femme-fatale poise — cool, calculating eyes behind a faint smile',
      coquettish: 'a coquettish, flirtatious charm — a sidelong glance and a playful pout', haughty: 'a haughty, untouchable pride — a cool, superior gaze and a proud, straight-backed poise',
      mischievous: 'a mischievous, sly-fox playfulness — narrowed, amused eyes', dreamy: 'a dreamy, faraway gaze — soft unfocused eyes, lost in thought',
      mysterious: 'an enigmatic, mysterious aura — an unreadable, veiled gaze', confident: 'a bold, self-assured confidence — a direct, steady gaze',
      icy: 'an icy, cold beauty — piercing, emotionless eyes', shy: 'a shy, bashful sweetness — a lowered gaze and a faint blush',
      sassy: 'a sassy, spirited attitude — a raised brow and a sharp little smile', wistful: 'a wistful, longing tenderness — soft, misty eyes'
    },
    skin_tone: { porcelain: 'porcelain-pale skin', fair: 'fair skin', warm_beige: 'warm beige skin', olive: 'olive skin', golden_tan: 'light warm-beige skin with a golden undertone', bronze: 'bronze-brown skin', deep_brown: 'deep brown skin' },
    eye_size: { small: 'smaller, narrower eyes than usual anime proportion', medium: 'medium-sized eyes', large: 'large eyes' },
    eye_tilt: { up: 'outer eye corners slightly lifted',   /* 2026-11-09 삼국지 공방과 같이 — 「sharply upward」 가 째진 눈으로 나왔다 */ level: 'level outer eye corners', down: 'outer eye corners drooping downward' },
    /* 외형 문구 늘리기(2026-11-29 삼국지 공방과 같이 — 사용자 「보조개는 없는게 낫겠어. 나머지는 넣어줘.」, core v9) — 광대 · 눈 간격 · 눈매 디테일. 비면 싣지 않는다 */
    cheeks: { high: 'high, prominent cheekbones', full: 'soft, full cheeks', lean: 'lean cheeks with a slight hollow beneath the cheekbones' },
    eye_spacing: { close: 'close-set eyes', wide: 'wide-set eyes' },
    eye_detail: { aegyo_sal: 'a soft, plump aegyo-sal fold under the eyes', long_lashes: 'long, thick lashes', heavy_lids: 'heavy upper lids' },
    mark: {
      freckles: 'a dusting of freckles across nose and cheeks', mole_eye: 'a small beauty mark under one eye', mole_lip: 'a small beauty mark beside the lips',
      winged_liner: 'sharp winged eyeliner', smoky: 'smoky dark eye makeup', red_lip: 'bold red lipstick', dark_lip: 'dark berry lipstick', gloss: 'glossy nude lips',
      blush: 'rosy flushed cheeks', bare: 'a bare, makeup-free face', scar: 'a thin faint scar through one eyebrow',
      sun_kissed: 'a sun-kissed flush across the nose and cheeks', mole_cheek: 'two tiny moles on one cheekbone'   /* 2026-11-29 core v9 — 보조개는 뺐다 */
    },
    bangs: {
      none: 'no bangs, forehead bare', straight: 'blunt straight bangs', side_swept: 'side-swept bangs', curtain: 'curtain bangs', one_eye: 'long bangs falling over one eye',
      parted: 'center-parted bangs framing the face', choppy: 'choppy uneven bangs'
    },
    /* 가르마 · 머리 길이(2026-11-29 사용자 「머리길이, 가르마는 설계에서 안들어갔구나」 → 「둘 다 넣어주고 다른 공방도 같이 작업해줘.」, core v10) — 설계표 silhouette 칸.
       가르마는 앞머리가 가르마를 드러낼 때만(none · side_swept · one_eye), 길이는 헤어스타일 글에 길이가 없는 것만(tools/city-design.py LENGTH_FIT). 비면 싣지 않는다 */
    parting: { center: 'a centre parting', off_center: 'a slightly off-centre parting', deep_side: 'a deep side parting', none: 'no visible parting' },
    hair_length: { chin: 'chin-length', shoulder: 'shoulder-length', mid_back: 'falling to mid-back', waist: 'falling to the waist' },
    /* 설계 칸 → 생성기 외형 칸(직접 고르면 설계 값이 빠진다) */
    param: { impression: 'facial character', skin_tone: 'skin tone', eye_size: 'eye size', eye_tilt: 'eye tilt', bangs: 'bangs', age: 'apparent age', cheeks: 'cheeks', eye_spacing: 'eye spacing', eye_detail: 'eye detail', parting: 'parting', hair_length: 'hair length' }
  };

  root.AtelierSpec = {
    FACE_DESIGN: FACE_DESIGN,
    WORLDS: WORLDS, CONCEPT: CONCEPT, CONCEPT_LANDMARK: CONCEPT_LANDMARK, MOTIF_HEAD: MOTIF_HEAD, MARKS_HEAD: MARKS_HEAD, PROP_HEAD: PROP_HEAD, PALETTE_HEAD: PALETTE_HEAD, ACCENT_TAIL: ACCENT_TAIL, PALETTE_ALT: PALETTE_ALT, CHEST: CHEST, CHEST_KEYS: CHEST_KEYS,
    OUTPUT: OUTPUT, POSE_DEFAULT: POSE_DEFAULT, WORLD_POSES: WORLD_POSES, WORLD_TIMES: WORLD_TIMES, SCENE_HEAD: SCENE_HEAD, EXPR_HEAD: EXPR_HEAD, BODY_LINE: BODY_LINE, RULES: RULES, NOTES: NOTES, FILES: FILES, VISTA: VISTA,
    SILHOUETTES: { fantasy: FANTASY_SILHOUETTES, steampunk: STEAMPUNK_SILHOUETTES, cyberpunk: CYBERPUNK_SILHOUETTES }, SILHOUETTE_HEAD: SILHOUETTE_HEAD, OUTFIT_PARTS: OUTFIT_PARTS, OUTFIT_DETAILS: OUTFIT_DETAILS, DETAIL_HEAD: DETAIL_HEAD, EYES_OPEN: EYES_OPEN, IDEA_HEAD: IDEA_HEAD,
    WORLD_FREE: WORLD_FREE, OUTFIT_FREE: OUTFIT_FREE, FREE_DESIGN: FREE_DESIGN, WORLD_SHORT: WORLD_SHORT, CASUAL: CASUAL, CASUAL_FIXED: CASUAL_FIXED, ASPECT_OPTIONS: ASPECT_OPTIONS, ASPECT_FRAME: ASPECT_FRAME, CROP_EDGE: CROP_EDGE, CLOSE_FRAMES: CLOSE_FRAMES,
    CASUAL_HAND_WORDS: CASUAL_HAND_WORDS, CLOSE_AXIS_GUIDES: CLOSE_AXIS_GUIDES, LENS_GUIDES: LENS_GUIDES,
    LOCAL_AXES: LOCAL_AXES, ADVANCED_OPTIONS: ADVANCED_OPTIONS, ADVANCED_LABELS: ADVANCED_LABELS, ADV_AXIS: ADV_AXIS, ADV_VAL: ADV_VAL, SCENE_AXIS_GUIDES: SCENE_AXIS_GUIDES,
    EXPRESSION_OPTIONS: EXPRESSION_OPTIONS, EXPRESSION_DETAIL: EXPRESSION_DETAIL
  };
})(typeof window !== 'undefined' ? window : globalThis);

/* ── core:v15 begin 786b05d9d1a7 — style-atelier core/v15/vocab.json 에서 core/sync.cjs 가 옮긴 것. 손으로 고치지 않는다 ── */
(function (S) {
  if (!S) return;
  var C = {"FACE_DESIGN":{"age":{"nineteen":"AGE: nineteen years old adult — a fresh, youthful adult face; no facial lines.","baby_faced":"AGE: a baby-faced adult woman in her twenties — a fresh, youthful face that looks younger than her years, softly rounded cheeks and bright eyes; clearly a grown woman; no facial lines.","early_20s":"AGE: about twenty — a youthful face; no facial lines.","mid_20s":"AGE: mid-twenties — a young-adult face; no facial lines.","late_20s":"AGE: late twenties — a clear adult face; no wrinkles, folds or under-eye bags.","early_30s":"AGE: early thirties — a poised, graceful face; at most faint lines, no deep folds or under-eye bags.","late_30s":"AGE: late thirties — a glamorous, alluring mature beauty in her prime: confident, sensual poise, a knowing gaze and a ripe, womanly figure; smooth, radiant skin with at most the faintest lines at the eye corners; never old, tired, gaunt or matronly."},"impression":{"elegant":"an elegant, refined presence","cool":"a cool, aloof beauty","sharp":"a sharp, striking, intense look","mature":"a mature, poised woman","soft":"a soft, gentle warmth","glamorous":"a glamorous, sultry allure","rugged":"a rugged, tough, outdoorsy look","stoic":"a stoic, unreadable reserve","boyish":"a boyish, mischievous tomboy energy","regal":"a regal, imperious haughtiness","cute":"a cute, bright-eyed sweetness","cheerful":"a cheerful, sunny openness","languid":"a languid, sleepy-eyed ease","fierce":"a fierce, wild ferocity","melancholic":"a quiet melancholy","androgynous":"a striking androgynous handsomeness","innocent":"a clear, innocent purity","seductive":"a seductive, smouldering allure — a slow, inviting gaze","provocative":"a provocative, teasing boldness — a challenging, half-lidded stare and a knowing closed-lip smile","decadent":"a decadent, world-weary glamour — a cool, unhurried gaze with eyes fully open and a jaded, careless poise","femme_fatale":"a dangerous femme-fatale poise — cool, calculating eyes behind a faint smile","coquettish":"a coquettish, flirtatious charm — a sidelong glance and a playful pout","haughty":"a haughty, untouchable pride — a cool, superior gaze and a proud, straight-backed poise","mischievous":"a mischievous, sly-fox playfulness — narrowed, amused eyes","dreamy":"a dreamy, faraway gaze — soft unfocused eyes, lost in thought","mysterious":"an enigmatic, mysterious aura — an unreadable, veiled gaze","confident":"a bold, self-assured confidence — a direct, steady gaze","icy":"an icy, cold beauty — piercing, emotionless eyes","shy":"a shy, bashful sweetness — a lowered gaze and a faint blush","sassy":"a sassy, spirited attitude — a raised brow and a sharp little smile","wistful":"a wistful, longing tenderness — soft, misty eyes"},"skin_tone":{"porcelain":"porcelain-pale skin","fair":"fair skin","warm_beige":"warm beige skin","olive":"olive skin","golden_tan":"light warm-beige skin with a golden undertone","bronze":"bronze-brown skin","deep_brown":"deep brown skin","honey_tan":"light honey-beige skin"},"eye_size":{"small":"smaller eyes","medium":"","large":"large eyes"},"eye_tilt":{"up":"outer eye corners lifted","level":"level outer eye corners","down":"outer eye corners turned down"},"cheeks":{"high":"high, prominent cheekbones","full":"soft, full cheeks","lean":"lean cheeks with a slight hollow beneath the cheekbones"},"eye_spacing":{"close":"close-set eyes","wide":"wide-set eyes"},"eye_detail":{"aegyo_sal":"a soft, plump aegyo-sal fold under the eyes","long_lashes":"long, thick lashes","heavy_lids":"heavy upper lids"},"mark":{"freckles":"a dusting of freckles across nose and cheeks","mole_eye":"a small beauty mark under one eye","mole_lip":"a small beauty mark beside the lips","winged_liner":"sharp winged eyeliner","smoky":"smoky dark eye makeup","red_lip":"a soft rose-red tint on the lips","dark_lip":"dark berry lipstick","gloss":"glossy nude lips","blush":"rosy flushed cheeks","bare":"a bare, makeup-free face","scar":"a thin faint scar through one eyebrow","sun_kissed":"a sun-kissed flush across the nose and cheeks","mole_cheek":"two tiny moles on one cheekbone"},"bangs":{"none":"no bangs, forehead bare","straight":"blunt straight bangs","side_swept":"side-swept bangs","curtain":"curtain bangs","one_eye":"long bangs falling over one eye","parted":"center-parted bangs framing the face","choppy":"choppy uneven bangs","wispy":"wispy see-through bangs","baby":"short baby bangs","side_locks":"no bangs, long face-framing side locks","asymmetric":"asymmetric bangs","swept_back":"hair swept back off the forehead"},"parting":{"center":"a centre parting","off_center":"a slightly off-centre parting","deep_side":"a deep side parting","none":"no visible parting"},"hair_length":{"chin":"chin-length","shoulder":"shoulder-length","mid_back":"falling to mid-back","waist":"falling to the waist"},"param":{"impression":"facial character","skin_tone":"skin tone","eye_size":"eye size","eye_tilt":"eye tilt","bangs":"bangs","age":"apparent age","cheeks":"cheeks","eye_spacing":"eye spacing","eye_detail":"eye detail","parting":"parting","hair_length":"hair length"}},"EXPRESSION_DETAIL":{"calm":"a relaxed, unforced face, lips gently closed","focused":"attentive, steady eyes, mouth closed","soft_smile":"a faint soft smile, relaxed eyes","half_smile":"a slight smile, lips closed, eyes open","playful":"a light teasing smile, bright eyes","confident":"a composed, self-assured look","sensual":"softly lidded eyes, lips relaxed","provocative":"a cool, knowing look","sleepy":"softly drowsy eyes, relaxed mouth","candid":"a natural, unposed in-between expression","mildly_annoyed":"a faint pout, brows slightly drawn","surprised":"lightly raised brows, lips slightly parted","curious":"one brow slightly raised, attentive eyes","serious":"a level, steady look, mouth closed","amused":"a small closed-lip smile that reaches the eyes","bored":"an idle, unbothered look","pensive":"a quiet, thoughtful look, lips lightly closed","smug":"a faint knowing smile","gentle":"a warm, gentle look with a faint smile","determined":"a firm, resolute look with calm, steady eyes","exhausted":"tired but soft eyes, a relaxed face","nostalgic":"a soft faraway look with a faint wistful smile","unimpressed":"a cool, unimpressed look","flustered":"a slightly flustered look with a light blush","proud":"a proud, poised look with a faint closed-lip smile","wistful":"a faint wistful smile, soft eyes","mischievous":"a small sly smile, bright eyes","relieved":"a relaxed, relieved look","cold_smile":"a faint cool smile, calm composed eyes","laughing":"a natural laugh, eyes crinkled, mouth open in a smile","laughing_open":"a bright open laugh, eyes open and engaged","wink":"a playful wink with a small smile"},"FRAME":{"s1":"1. STYLE","s2":"2. CHARACTER","s3":"3. {costume} — {genre}","s4":"4. SCENE","s5":"5. CONSTRAINTS","anatomy":"Anatomy: one head, two arms and two legs, each joined at its natural joint; natural hands with five fingers.","avoid":"Avoid: {list}."}};
  Object.keys(C).forEach(function (t) { if (t === "FRAME") { S.CORE_FRAME = C[t]; return; } if (!S[t]) return; Object.keys(C[t]).forEach(function (g) {
    if (!(g in S[t])) return;
    if (C[t][g] && typeof C[t][g] === "object") { if (!S[t][g] || typeof S[t][g] !== "object") return; Object.keys(C[t][g]).forEach(function (k) { if (k in S[t][g]) S[t][g][k] = C[t][g][k]; }); }
    else S[t][g] = C[t][g];
  }); });
  S.CORE_VERSION = "v15";
})((typeof window !== "undefined" ? window : globalThis).AtelierSpec);
/* ── core:v15 end ── */

/* ── casual-colors begin — style-atelier shared/data/casual-common.json colors 에서 shared/sync-casual.cjs 가 옮긴 것. 손으로 고치지 않는다 ── */
(function (S) {
  var L = S.OUTFIT_COLORS || (S.CASUAL || {}).colors, HUE = null;
  var A = {"pastel":[{"key":"pistachio","ko":"피스타치오","en":"soft pastel pistachio green","hue":"green"},{"key":"pastel_apricot","ko":"파스텔 살구","en":"soft pastel apricot","hue":"orange"}],"vivid":[{"key":"vivid_violet","ko":"비비드 바이올렛","en":"vivid violet","hue":"purple"},{"key":"bright_turquoise","ko":"밝은 터키석","en":"bright turquoise","hue":"teal"},{"key":"poppy_red","ko":"양귀비 레드","en":"warm poppy red","hue":"red"}],"earth":[{"key":"cinnamon","ko":"시나몬","en":"warm cinnamon brown","hue":"brown"},{"key":"baked_terracotta","ko":"구운 테라코타","en":"baked terracotta","hue":"orange"},{"key":"earth_moss","ko":"이끼 그린","en":"earthy moss green","hue":"green"}],"mono":[{"key":"ash_black","ko":"워싱 블랙","en":"washed ash black","hue":"black"},{"key":"black_ivory","ko":"블랙 앤 아이보리","en":"black with ivory trim","hue":"black"}],"jewel":[{"key":"ruby","ko":"루비","en":"glowing ruby red","hue":"red"},{"key":"tanzanite","ko":"탄자나이트","en":"deep tanzanite blue","hue":"blue"},{"key":"peridot","ko":"페리도트","en":"bright peridot green","hue":"green"}],"denim":[{"key":"black_denim","ko":"블랙 데님","en":"washed black denim","hue":"black"},{"key":"raw_denim","ko":"생지 데님","en":"dark raw-denim blue","hue":"blue"}],"pattern":[{"key":"breton","ko":"브레통 줄무늬","en":"a navy-and-cream Breton stripe","hue":"blue"},{"key":"toile","ko":"투알 무늬","en":"a blue-on-white toile print","hue":"blue"},{"key":"wine_paisley","ko":"와인 페이즐리","en":"a wine-red paisley print","hue":"red"},{"key":"camel_argyle","ko":"카멜 아가일","en":"a camel-and-cream argyle","hue":"brown"},{"key":"gold_stars","ko":"금빛 별무늬","en":"tiny gold stars on midnight blue","hue":"blue"}],"neutral":[{"key":"vanilla","ko":"바닐라","en":"pale vanilla cream","hue":"white"},{"key":"dove_greige","ko":"비둘기빛 그레이지","en":"soft dove greige","hue":"grey"}],"metallic":[{"key":"emerald_foil","ko":"에메랄드 포일","en":"emerald-green foil metallic","hue":"green"},{"key":"sapphire_foil","ko":"사파이어 포일","en":"sapphire-blue foil metallic","hue":"blue"}],"neon":[{"key":"neon_coral","ko":"네온 코랄","en":"neon coral","hue":"orange"},{"key":"neon_mint","ko":"네온 민트","en":"neon mint green","hue":"green"}],"dusty":[{"key":"dusty_mauve","ko":"더스티 모브","en":"dusty muted mauve","hue":"purple"},{"key":"dusty_teal","ko":"더스티 틸","en":"muted dusty teal","hue":"teal"}],"deep":[{"key":"deep_forest","ko":"딥 포레스트","en":"deep forest green","hue":"green"},{"key":"black_cherry","ko":"블랙 체리","en":"deep black-cherry red","hue":"red"}],"twotone":[{"key":"sky_choc","ko":"하늘 · 초콜릿","en":"sky blue and chocolate brown","hue":"blue","hues":["blue","brown"]},{"key":"pink_scarlet","ko":"핑크 · 레드","en":"soft pink and bright red","hue":"pink","hues":["pink","red"]},{"key":"lilac_olive","ko":"라일락 · 올리브","en":"soft lilac and olive green","hue":"purple","hues":["purple","green"]},{"key":"mint_wine","ko":"민트 · 와인","en":"pale mint and wine red","hue":"teal","hues":["teal","red"]}],"tonal":[{"key":"tonal_red","ko":"레드 톤온톤","en":"layered reds — rose red, crimson and deep wine","hue":"red","hues":["red"]},{"key":"tonal_ivory","ko":"아이보리 톤온톤","en":"layered off-whites — ivory, oat and pale sand","hue":"white","hues":["white"]},{"key":"tonal_teal","ko":"틸 톤온톤","en":"layered teals — seafoam, turquoise and deep teal","hue":"teal","hues":["teal"]}],"pop":[{"key":"choc_sky","ko":"초콜릿 + 하늘 포인트","en":"mostly chocolate brown with one clear sky-blue piece or trim","hue":"brown","hues":["brown","blue"]},{"key":"black_scarlet","ko":"블랙 + 레드 포인트","en":"mostly black with one bright red piece or trim","hue":"black","hues":["black","red"]},{"key":"white_lilac","ko":"화이트 + 라일락 포인트","en":"mostly crisp white with one soft lilac piece or trim","hue":"white","hues":["white","purple"]}],"block":[{"key":"block_sky","ko":"하늘 · 토마토 · 아이보리","en":"sky blue, tomato red and ivory","hue":"blue","hues":["blue","red","white"]},{"key":"block_plum","ko":"플럼 · 핑크 · 머스터드","en":"plum, hot pink and mustard","hue":"purple","hues":["purple","pink","yellow"]},{"key":"block_forest","ko":"포레스트 · 하늘 · 베이지","en":"forest green, pale blue and beige","hue":"green","hues":["green","blue","brown"]}]};
  var G = [{"key":"sorbet","ko":"소르베 · 과즙","en":"a fresh sorbet palette such as lemon sorbet, melon, grapefruit or mango","words":["sorbet","melon","grapefruit","mango","blueberry","lychee"],"shades":[{"key":"lemon_sorbet","ko":"레몬 소르베","en":"pale lemon-sorbet yellow","hue":"yellow"},{"key":"melon","ko":"멜론","en":"juicy melon green","hue":"green"},{"key":"grapefruit","ko":"자몽","en":"fresh grapefruit pink","hue":"pink"},{"key":"mango","ko":"망고","en":"ripe mango orange","hue":"orange"},{"key":"blueberry_milk","ko":"블루베리 우유","en":"milky blueberry purple","hue":"purple"},{"key":"lychee","ko":"리치","en":"soft lychee white","hue":"white"}]},{"key":"cozy","ko":"포근한 겨울톤","en":"a cosy winter palette such as snow white, cranberry, gingerbread or fir green","words":["snow-white","cranberry","gingerbread","glacier","fir-green","mulled-plum"],"shades":[{"key":"snow_white","ko":"눈 화이트","en":"soft snow-white","hue":"white"},{"key":"cranberry","ko":"크랜베리","en":"rich cranberry red","hue":"red"},{"key":"gingerbread","ko":"진저브레드","en":"warm gingerbread brown","hue":"brown"},{"key":"glacier","ko":"빙하 블루","en":"pale glacier blue","hue":"blue"},{"key":"fir_green","ko":"전나무 그린","en":"frosted fir-green","hue":"green"},{"key":"mulled_plum","ko":"뱅쇼 플럼","en":"warm mulled-plum purple","hue":"purple"}]},{"key":"aurora","ko":"오로라 · 홀로그램","en":"an iridescent finish such as opal, holographic silver, soap-bubble pink or oil-slick black","words":["opal","holographic","soap-bubble","oil-slick","pearlescent","aurora"],"shades":[{"key":"opal","ko":"오팔","en":"milky opal with a faint rainbow sheen","hue":"white"},{"key":"holo_silver","ko":"홀로그램 실버","en":"holographic silver with a rainbow sheen","hue":"grey"},{"key":"soap_pink","ko":"비눗방울 핑크","en":"iridescent soap-bubble pink","hue":"pink"},{"key":"oil_slick","ko":"오일슬릭 블랙","en":"oil-slick black with a violet-green sheen","hue":"black"},{"key":"pearl_lilac","ko":"진주 라일락","en":"pearlescent lilac","hue":"purple"},{"key":"aurora_teal","ko":"오로라 틸","en":"aurora teal with a violet glow","hue":"teal"}]}];
  if (!L) return;
  var by = function (k) { return L.filter(function (g) { return g.key === k; })[0]; };
  var fits = function (g, s) { return g.multi || !g.words || (!/,| and | or /.test(s.en) && g.words.some(function (w) { return new RegExp('\\b' + w + '\\b').test(s.en); })); };
  var W = {"metallic":["foil"],"neon":["neon coral","neon mint"],"dusty":["mauve","dusty teal"],"deep":["deep forest","black-cherry"]}; if (HUE) Object.keys(W).forEach(function (k) { var g = by(k); if (g && g.words) W[k].forEach(function (w) { if (g.words.indexOf(w) < 0) g.words.push(w); }); });
  var used = {}; L.forEach(function (g) { (g.shades || []).forEach(function (s) { used[s.key] = 1; }); });
  var put = function (g, s) { if (g && g.shades && !used[s.key] && fits(g, s)) { used[s.key] = 1; g.shades.push(s); } };
  Object.keys(A).forEach(function (k) { A[k].forEach(function (s) { put(by(k) || (HUE && k !== 'pattern' ? by(HUE[s.hue]) : null), s); }); });
  var at = L.length; L.some(function (g, i) { if (g.line) { at = i; return true; } });
  G.forEach(function (g) { if (by(g.key)) return; var r = { key: g.key, ko: g.ko, en: g.en }; if (HUE) { r.words = g.words; r.card = ''; } r.shades = g.shades; L.splice(at++, 0, r); });
})((typeof window !== 'undefined' ? window : globalThis).AtelierSpec);
/* ── casual-colors end ── */
