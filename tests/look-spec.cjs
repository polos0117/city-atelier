/* 외형 표 — lib/look-spec.js 는 game-atelier 의 외형 선택지를 글자 그대로 옮긴 것(원소 몫 색만 더함)이고, 설계표의 look 값은 전부 그 어휘에 있다.
   Run: node tests/look-spec.cjs   (옆에 ../game-atelier 가 있으면 game 표와 대조, 없으면 스스로만 본다) */
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict'), path = require('node:path');
const load = files => { const ctx = { window: {} }; vm.createContext(ctx); for (const f of files) vm.runInContext(fs.readFileSync(f, 'utf8'), ctx); return ctx.window; };
const S = load(['lib/prompt-spec.js', 'lib/look-spec.js']).AtelierSpec;
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

/* 1. 표가 다 있다 */
for (const k of ['PARAM_DEFS', 'IDENTITY_GROUPS', 'IDENTITY_EXCLUDED', 'FACE_KEYS', 'FACE_PARAM', 'SIL_PARAM', 'LOOK_KO', 'VOCAB_EN', 'PARAM_GUIDES', 'PARAM_GROUP_HELP', 'HAIR_LENGTH_LIMITS', 'EYE_CONTOURS', 'COLOR_HEX', 'COLOR_KEYS', 'AGE_DEFAULT', 'AGE_LINES', 'EXPOSURE', 'EXPOSURE_KEYS', 'EXPOSURE_DEFAULT', 'EXPOSURE_LAYER', 'LOOK_LINES'])
  assert(S[k] != null, k + ' 가 없다');
assert(S.PARAM_DEFS.length >= 30 && same(S.IDENTITY_GROUPS, ['base', 'build', 'face', 'hair']), '외형 선택지 네 묶음');
assert(!JSON.stringify(S.PARAM_DEFS).includes('게임') && !JSON.stringify(S.PARAM_GUIDES).includes('게임'), '게임 말이 남았다');
for (const w of ['fantasy', 'steampunk', 'cyberpunk']) assert(['outer', 'open'].includes(S.EXPOSURE_LAYER[w]), w + ' 노출 갈래');
assert(!JSON.stringify(S.EXPOSURE).includes('FORM'), '노출 문장에 FORM 이 남았다');
/* 혼자 실려도 표만 든다(tests/words.cjs 가 그렇게 돌린다) */
assert(load(['lib/look-spec.js']).AtelierSpec.PARAM_DEFS.length === S.PARAM_DEFS.length, '혼자 실리기');

/* 2. game 표와 글자 그대로(원소 몫 EXTRA 만 더해졌다) */
const GAME = path.join('..', 'game-atelier', 'lib', 'prompt-spec.js');
if (fs.existsSync(GAME)) {
  const G = load([GAME]).AtelierSpec, neutral = s => s.replace(/게임 설계표/g, '나라 설계표').replace(/게임 팔레트/g, '나라 팔레트');
  for (const k of ['IDENTITY_GROUPS', 'IDENTITY_EXCLUDED', 'FACE_KEYS', 'FACE_PARAM', 'SIL_PARAM', 'PARAM_GROUP_HELP', 'HAIR_LENGTH_LIMITS', 'EYE_CONTOURS', 'COLOR_HEX', 'COLOR_KEYS', 'AGE_DEFAULT', 'AGE_LINES'])
    assert.equal(JSON.stringify(S[k]), neutral(JSON.stringify(G[k])), k + ' 가 game 표와 다르다 — node tools/port-look-spec.cjs');
  assert.equal(JSON.stringify(S.PARAM_DEFS), neutral(JSON.stringify(G.PARAM_DEFS)), 'PARAM_DEFS 가 game 표와 다르다');
  assert.equal(JSON.stringify(S.PARAM_GUIDES), neutral(JSON.stringify(G.PARAM_GUIDES)), 'PARAM_GUIDES 가 game 표와 다르다');
  for (const axis of Object.keys(S.VOCAB_EN)) for (const [k, v] of Object.entries(G.VOCAB_EN[axis] || {})) assert.equal(S.VOCAB_EN[axis][k], v, axis + '.' + k + ' 가 game 어휘와 다르다');
  for (const k of ['silhouette', 'face', 'identity', 'measurement']) assert.equal(S.LOOK_LINES[k], G.GAME_LINES[k], k + ' 줄');
  console.log('  game 표와 같다(PARAM_DEFS ' + S.PARAM_DEFS.length + ' · 어휘 ' + Object.keys(S.VOCAB_EN).length + ' 묶음)');
} else console.log('  (알림) ../game-atelier 가 없어 game 표와 대조하지 않았다');

/* 3. 설계표의 look — 설계한 도시(worlds 가 빈 {} 가 아닌)는 세계마다 그 사람의 외형 전부(face 여섯 + silhouette 셋 + why), 값은 전부 어휘에 있다.
   세 세계가 완전히 다른 사람이라 공통 칸이 없다(설계 6절) — 세계끼리 다른지는 tools/city-design.py 가 본다 */
const D = JSON.parse(fs.readFileSync('data/city-design.json', 'utf8'));
let nLook = 0, nWorld = 0, nAlt = 0;
const checkBox = (where, grp, box, full) => {
  const keys = grp === 'face' ? Object.keys(S.FACE_PARAM) : Object.keys(S.SIL_PARAM);
  /* 얼굴 설계 칸(2026-11-01)은 lib/prompt-spec.js FACE_DESIGN 어휘 — 표정은 EXPRESSION_DETAIL */
  const FD = S.FACE_DESIGN || null, own = grp === 'face' ? ['age', 'impression', 'skin_tone', 'eye_size', 'eye_tilt', 'mark', 'expr', 'cheeks', 'eye_spacing', 'eye_detail'] : ['bangs', 'parting', 'hair_length'];   /* 광대 · 눈 간격 · 눈매 디테일(2026-11-29 core v9) — 눈 크기 보통은 빈 글(core v8)이라 열쇠가 있는지만 본다 */
  for (const k of Object.keys(box)) {
    if (own.includes(k)) { assert(FD && (k === 'expr' ? S.EXPRESSION_DETAIL[box[k]] : FD[k] && box[k] in FD[k]), where + ' look.' + grp + '.' + k + ' = ' + box[k] + ' 는 얼굴 설계 어휘에 없다'); nLook++; continue; }
    assert(keys.includes(k), where + ' look.' + grp + '.' + k + ' 는 모르는 칸'); assert(S.VOCAB_EN[k] && S.VOCAB_EN[k][box[k]], where + ' look.' + grp + '.' + k + ' = ' + box[k] + ' 는 어휘에 없다'); nLook++; }
  if (full) for (const k of keys) assert(box[k], where + ' look.' + grp + '.' + k + ' 가 비었다');
};
/* 눈 크기 · 눈꼬리가 그 세계 눈 모양과 부딪치지 않는다 — 삼국지 · 원소 tests/look-spec.cjs 와 같은 짝(감사 E7) */
const CLASH = [['eye_size', 'small', ['round_large', 'almond_wide', 'doe', 'double_lid']], ['eye_size', 'large', ['narrow_upturned', 'phoenix', 'monolid_long', 'fox']],
  ['eye_tilt', 'down', ['narrow_upturned', 'phoenix', 'cat', 'fox']], ['eye_tilt', 'up', ['droopy_soft']]];   /* 새 눈 doe · double_lid · fox(2026-11-29 core v9) */
/* 랜드마크 카드도 같은 어휘(2026-11-25 — 서울 랜드마크 앞머리 wispy · swept_back · baby 가 어휘에 없어 지시문에 날 열쇠로 샜는데 도시만 봐서 못 잡았다) */
for (const c of D.cities) for (const card of [c].concat(c.landmarks || [])) for (const [w, body] of Object.entries(card.worlds || {})) {
  const where = '도시 ' + c.key + (card === c ? '' : '-' + card.key) + ' ' + w, lk = body.look || {};
  assert(lk.face && lk.silhouette && lk.why, where + ' look(face · silhouette · why)');
  checkBox(where, 'face', lk.face, true); checkBox(where, 'silhouette', lk.silhouette, true);
  for (const [a, v, shapes] of CLASH) assert(!(lk.face[a] === v && shapes.includes(lk.face.eyes)), where + ' ' + a + ' ' + v + ' 가 눈 모양 ' + lk.face.eyes + ' 와 부딪친다');
  nWorld++;
  /* 우리 2안(2026-11-29) — look.alt 의 값도 같은 어휘(빈 글은 그 칸을 지운다 — 광대 · 눈 간격 · 눈매 디테일만), 합친 2안도 다 차 있고 눈이 안 부딪친다 */
  if (lk.alt) {
    const m = g => { const r = Object.assign({}, lk[g]); for (const [k, v] of Object.entries(lk.alt[g] || {})) { if (v === '') { assert(['cheeks', 'eye_spacing', 'eye_detail', 'parting', 'hair_length'].includes(k), where + ' 2안 ' + k + ' 는 비울 수 없다'); delete r[k]; } else r[k] = v; } return r; };
    const f2 = m('face'), s2 = m('silhouette');
    checkBox(where + ' 2안', 'face', f2, true); checkBox(where + ' 2안', 'silhouette', s2, true);
    for (const [a, v, shapes] of CLASH) assert(!(f2[a] === v && shapes.includes(f2.eyes)), where + ' 2안 ' + a + ' ' + v + ' 가 눈 모양 ' + f2.eyes + ' 와 부딪친다');
    nAlt++;
  }
}
/* 가르마 · 머리 길이(2026-11-29 core v10) — 설계 어휘 = core 글, 생성기 외형 칸(직접 고르면 설계 값이 빠진다) 열쇠가 PARAM_DEFS 에 있다 */
assert(same(S.FACE_DESIGN.parting, { center: 'a centre parting', off_center: 'a slightly off-centre parting', deep_side: 'a deep side parting', none: 'no visible parting' }) &&
  same(S.FACE_DESIGN.hair_length, { chin: 'chin-length', shoulder: 'shoulder-length', mid_back: 'falling to mid-back', waist: 'falling to the waist' }), '가르마 · 머리 길이 어휘(core v10)');
for (const g of ['parting', 'hair_length']) assert(S.PARAM_DEFS.some(d => d.key === S.FACE_DESIGN.param[g]), g + ' → 생성기 외형 칸 ' + S.FACE_DESIGN.param[g]);
assert(nAlt >= 294, '2안 ' + nAlt + '명 — 모두(2026-11-29 그림 없는 72명 → 기본 화풍 새 판에 옛 판에서 그린 222명도)');
assert(nWorld >= 3, '설계한 도시 × 세계 ' + nWorld + ' — 서울 셋은 있어야 한다');
/* 화면 이름(LOOK_KO)은 설계 칸과 같은 열쇠 */
assert(same(Object.keys(S.LOOK_KO.face), Object.keys(S.FACE_PARAM)) && same(Object.keys(S.LOOK_KO.sil), Object.keys(S.SIL_PARAM)), 'LOOK_KO 열쇠');
console.log('PASS 외형 표: 선택지 ' + S.PARAM_DEFS.length + ' · 어휘 ' + Object.keys(S.VOCAB_EN).length + ' 묶음 · 노출 · 설계표 look ' + nLook + '칸(도시 × 세계 ' + nWorld + ' · 2안 ' + nAlt + ') 어휘에 다 있음');
