/* 일상컷 확장(2026-11-29 사용자 「일상컷 쪽에는 어떤걸 더 추가하는게 좋을까? … 사건을 추가했더니 좀 더 재밌는 장면들이 많이 나오던데, 이걸 다듬고 더 추가하는것도 좋을거 같아.
   그리고 갈래나 의상, 색상등을 더 늘릴 수 있음 좋을것 같아.」 → 「1~5 다 해줘.」) — 네 공방(pkm · element · sam · city) 같은 검사, 같은 공통 몫.
   node tests/casual-expand.cjs
   1. 사건 종류 열다섯(새 여섯) · 공통 사건 52 · 틀 스물 · 옷 특징 조건(outfit · not_outfit — 공용 모듈 eventOutfitOk)
   2. 새 갈래 여섯(15 ~ 17벌 — 시대 · 장소에서 닿는다 · 옷 특징 기본값 · 새 옷은 start_median) · 얇은 갈래 +5
   3. 옷 결 — 소재 +5 · 핏 +3 · 무늬 축(line color · 민무늬 무게 — 묶음에서 민무늬가 가장 많다 · 무늬 옷엔 축째 없음 · styleText 에 안 실림 · patternText)
   4. 옷 색 — 메탈릭 · 네온 · 더스티 · 딥 다크(구체 색이 있는 공방은 여섯씩, hue 는 hues 안) · 여러 색 조합 넷(2026-12-07 — multi · line · shades hues)
   5. 인물 · 세계 사건(2026-11-30 — 이 공방은 그 여성의 도시 문화): 도시마다 도시 사건 다섯 이상(가운데 값 이상) · 새 줄은 꼴이 다 차고(주변 반응 world 까지) 그 도시 생활 장면에서만,
      다른 도시 카드엔 안 걸림 · 계획기 묶음마다 도시 사건 꼭 한 장(2026-11-30 오후 「인물 사건은 필수로」 — 오전엔 한 장까지) · 같은 카드 세 세계가 서로 다른 도시 사건 · 묶음 규칙(check) 그대로
   6. 개인 사건 늘리기(2026-11-30): 도시마다 도시 사건 여덟 이상 · 새 줄 도시마다 셋 · 종류 고루 · 사는 세계 모두에서 고를 수 있음 · 카드 × 세계 후보 여섯 이상 · 열쇠 겹침 0 */
'use strict';
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm'), assert = require('node:assert/strict');
const ROOT = path.resolve(__dirname, '..'), J = p => JSON.parse(fs.readFileSync(path.join(ROOT, p), 'utf8'));
require('../lib/casual-tree.js'); require('../lib/casual-tree-v2.js');
const C2 = globalThis.AtelierCasualTreeV2;
const tree = J('data/casual-tree.json'), tree2 = J('data/casual-tree-v2.json'), t = C2.make(tree2, tree);
const ctx = { window: {}, console }; vm.createContext(ctx); vm.runInContext(fs.readFileSync(path.join(ROOT, 'lib/prompt-spec.js'), 'utf8'), ctx);
const SPEC = ctx.window.AtelierSpec;
const HAN = /[가-힣]/, by = (l, k) => (l || []).find(x => x.key === k);
const NEW_KINDS = ['romance', 'prank', 'craft_fail', 'breakdown', 'seasonal', 'work_moment'];
const COMMON = ['fog_swallow', 'heat_wave', 'ice_slip', 'filling_squirt', 'wet_paint', 'mop_skid', 'reunion_run', 'magic_trick', 'giant_bubble', 'drum_march', 'block_tower', 'arm_wrestle', 'ivy_door', 'drawer_keepsake', 'gate_squeeze', 'laundry_rush', 'surprise_party', 'cap_toss', 'book_doze', 'first_footprints',
  'umbrella_share', 'hand_almost', 'secret_letter', 'flower_offer', 'jacket_drape', 'note_slide', 'sneak_bite', 'hide_peek', 'bucket_ambush', 'tiptoe_sneak', 'snowball_ambush', 'pancake_flip', 'yarn_tangle', 'cake_lean', 'pot_boilover', 'paint_smear',
  'map_fork', 'key_snap', 'heel_stuck', 'chain_off', 'dead_end', 'blossom_branch', 'harvest_basket', 'snow_fair', 'goldfish_scoop', 'leaf_jump', 'kite_tug', 'first_customer', 'stack_peek', 'late_work', 'work_praise', 'break_doze'];
const NEW_TP = ['hide_behind', 'sneak_taste', 'broke_apart', 'craft_mess', 'shy_offer', 'gift_wrap', 'work_show', 'stopped_working'];
const NEW_FAMS = ['streetwear', 'office', 'outdoor', 'party', 'winter_knit', 'gothic'];
const out = {};

/* 1. 사건 */
{
  const kinds = tree2.event_kinds.map(k => k.key);
  assert.equal(kinds.length, 15, '종류 열다섯'); for (const k of NEW_KINDS) assert(kinds.includes(k), '새 종류 ' + k);
  for (const k of COMMON) assert(by(tree2.events, k), '공통 사건 ' + k);
  for (const k of NEW_KINDS) assert(tree2.events.filter(r => r.kind === k).length >= 5, '새 종류 ' + k + ' 의 사건 다섯 이상');
  assert(tree2.event_templates.length >= 20, '틀 스물'); for (const k of NEW_TP) assert(by(tree2.event_templates, k), '새 틀 ' + k);
  for (const k of NEW_TP) { const tp = by(tree2.event_templates, k); assert(tree2.props.filter(pr => C2.propFits(t, tp, pr)).length >= 2, '틀 ' + k + ' 에 맞는 소품'); }
  /* 그림으로 안 읽히던 사건(소리 · 화면 밖) — 고쳤거나 그 공방 글 */
  for (const k of ['doorbell_rush', 'cue_dash', 'costume_contest', 'window_rush']) { const r = by(tree2.events, k); if (r) assert(!/has just (rung|been called)|something extraordinary|her name has just been called/.test(r.en), '보이는 순간으로 — ' + k); }
  /* 옷 특징 조건 — 돌 틈에 낀 굽은 하이힐 옷만, 전력 질주 · 다이빙에 하이힐 · 맨옷 X */
  const street = C2.allPlaces(t).find(p => (tree2.places[p.key] || []).includes('k_street') && (tree2.places[p.key] || []).includes('sky') && (p.eras || []).includes('now'));
  const heel = by(tree2.events, 'heel_stuck'), c0 = { place: street.key, era: 'now', frame: 'environmental', weather: '', time: '' };
  assert(C2.eventOk(t, { ...c0, ofam: 'evening' }, heel) && !C2.eventOk(t, { ...c0, ofam: 'everyday' }, heel), '돌 틈 굽 — heels 옷만');
  const rx = { ...heel, key: 'x', outfit: null, not_outfit: ['heels'] };
  assert(C2.eventOk(t, { ...c0, ofam: 'everyday' }, rx) && !C2.eventOk(t, { ...c0, ofam: 'evening' }, rx), 'not_outfit — heels 옷 빼고');
  const dive = by(tree2.events, 'dive_commit'); if (dive) assert.deepEqual([].concat(dive.outfit || []), ['swimsuit'], '다이빙은 수영복 특징만');
  out.events = tree2.events.length; out.kinds = kinds.length; out.tp = tree2.event_templates.length;
  out.byKind = kinds.map(k => k + ' ' + tree2.events.filter(r => r.kind === k).length).join(' · ');
}

/* 2. 갈래 · 옷 */
{
  const OF = tree2.outfit_features;
  for (const k of NEW_FAMS) {
    const f = by(tree.outfits, k); assert(f, '새 갈래 ' + k);
    assert(f.ko && HAN.test(f.ko) && f.en && !HAN.test(f.en), k + ' 이름');
    assert(f.items.length >= 15, k + ' 옷 ' + f.items.length);   /* 위쪽 한도(20벌)는 뺐다(2026-12-15) — 옷을 더 넣을 때마다 깨졌다(스트리트 21 · 클럽 22). 모자라지 않은지만 본다 */
    for (const it of f.items) { assert(it.ko && HAN.test(it.ko) && it.en && !HAN.test(it.en) && it.start_median, k + '.' + it.key + ' 글 · start_median'); for (const x of [...(OF.add[it.key] || []), ...(OF.remove[it.key] || [])]) assert((C2.FEATURES.includes(x) || /^act_/.test(x)), it.key + ' 특징 ' + x); }
    assert(Array.isArray(OF.defaults[k]) && OF.defaults[k].every(x => (C2.FEATURES.includes(x) || /^act_/.test(x))), k + ' 옷 특징 기본값');
    /* 닿는가 — 시대 → 장소 → 갈래 */
    let n = 0; for (const era of C2.choices(t, {}, 'era', null)) for (const pl of C2.choices(t, { era }, 'place', null)) if (C2.choices(t, { era, place: pl }, 'ofam', null).includes(k)) n++;
    assert(n >= 10, k + ' 이 닿는 시대 × 장소 ' + n);
    out[k] = f.items.length + '벌 · ' + n + '곳';
    /* 놀이터(아이들) — 클럽 · 스트리트 · 고딕은 안 간다 */
    if (['party', 'streetwear', 'gothic'].includes(k)) assert(!tree.places.some(p => p.outfits.includes(k) && (tree2.places[p.key] || []).includes('k_kids')), k + ' 놀이터 X');
  }
  const keys = tree.outfits.flatMap(f => f.items.map(i => i.key)), THIN = ['hw_waffle_set', 'ba_waffle_robe', 'ac_tennis_dress', 'ev_one_shoulder', 'sc_grunge', 'ed_balloon_sleeve', 'br_mermaid', 'rt_flapper', 'dt_ribbed_maxi', 'ad_desert', 'dr_toga_one', 'rs_crochet_cover', 'ww_coverall'];
  for (const k of NEW_FAMS.flatMap(f => by(tree.outfits, f).items.map(i => i.key)).concat(THIN)) assert.equal(keys.filter(x => x === k).length, 1, '새 옷 열쇠가 겹친다 ' + k);   /* 옛 표의 겹침(pkm pirate_captain)은 그대로 */
  for (const k of ['hw_waffle_set', 'ba_waffle_robe', 'ac_tennis_dress', 'ev_one_shoulder', 'sc_grunge', 'ed_balloon_sleeve', 'br_mermaid', 'rt_flapper', 'dt_ribbed_maxi', 'ad_desert', 'dr_toga_one', 'rs_crochet_cover', 'ww_coverall']) assert(keys.includes(k), '얇은 갈래 옷 ' + k);
  out.branches = tree.outfits.length; out.items = keys.length;
}

/* 3. 옷 결 · 무늬 */
{
  const S = tree2.outfit_style, A = S.axes;
  for (const k of ['washed_denim', 'crushed_velvet', 'sequin', 'vinyl', 'faux_fur']) assert(by(A.material.options, k), '소재 ' + k);
  for (const k of ['oversized_cropped', 'bodycon', 'relaxed_wide']) assert(by(A.fit.options, k), '핏 ' + k);
  const P = A.pattern; assert(P && P.line === 'color' && S.order.includes('pattern'), '무늬 축(line color)');
  const plain = by(P.options, 'plain'); assert(plain && plain.en === '' && plain.weight > 1 && !plain.fams, '민무늬 — 글 없음 · 무게');
  for (const o of P.options) assert(o.ko && HAN.test(o.ko) && !HAN.test(o.en), '무늬 ' + o.key);
  assert(P.options.length >= 10, '무늬 ' + P.options.length);
  /* 무늬 옷(줄무늬 · 꽃무늬 · 레이스 …)엔 축째 없음, 코스프레 · 무대엔 민무늬뿐 */
  const fam = f => by(tree.outfits, f), itemOf = (f, rx) => (fam(f) || { items: [] }).items.find(i => rx.test(i.en));
  const st = itemOf('swimwear', /\b(striped|stripes|floral|print)\b/); if (st) assert.equal(C2.styleOpts(t, { ofam: 'swimwear', item: st.key, frame: 'full_body' }, 'pattern').length, 0, '무늬 수영복엔 무늬 없음 — ' + st.key);
  const co = fam('costume').items.find(i => !new RegExp(P.clash, 'i').test(i.en + ' ' + fam('costume').en));
  if (co) assert.deepEqual(C2.styleOpts(t, { ofam: 'costume', item: co.key, frame: 'full_body' }, 'pattern').map(o => o.key), ['plain'], '무대 의상엔 민무늬만');
  /* 묶음 — 민무늬가 가장 많고 무늬도 여럿, styleText 엔 안 실림, patternText 는 글 */
  let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
  const sc = [], items = tree.outfits.filter(f => ['everyday', 'resort', 'office', 'streetwear', 'winter_knit', 'homewear', 'retro', 'party'].includes(f.key)).flatMap(f => f.items.map(i => ({ ofam: f.key, item: i.key, frame: 'full_body' })));
  for (let i = 0; i < 400; i++) sc.push({ ...items[Math.floor(rnd() * items.length)] });
  C2.spreadStyles(t, sc, rnd, []);
  const cnt = {}; sc.forEach(s => { const k = (s.ostyle || {}).pattern || '-'; cnt[k] = (cnt[k] || 0) + 1; });
  const top = Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a])[0];
  assert.equal(top, 'plain', '민무늬가 가장 많다 ' + JSON.stringify(cnt));
  assert(cnt.plain / sc.length > 0.3 && Object.keys(cnt).filter(k => k !== 'plain' && k !== '-').length >= 6, '무늬 퍼짐 ' + JSON.stringify(cnt));
  const pat = sc.find(s => s.ostyle && s.ostyle.pattern && s.ostyle.pattern !== 'plain');
  assert(!C2.styleText(t, pat).includes(by(P.options, pat.ostyle.pattern).en), 'styleText 에 무늬 없음');
  assert.equal(C2.patternText(t, pat), by(P.options, pat.ostyle.pattern).en, 'patternText');
  assert.equal(C2.patternText(t, pat, 'pattern'), '', '색 묶음이 무늬면 없음');
  assert.equal(C2.patternText(t, { ...pat, ostyle: { pattern: 'plain' } }), '', '민무늬는 글 없음');
  out.pattern = Object.entries(cnt).sort((a, b) => b[1] - a[1]).map(([k, v]) => k + ' ' + v).join(' · ');
  out.material = A.material.options.length; out.fit = A.fit.options.length;
}

/* 4. 옷 색 */
{
  const list = SPEC.OUTFIT_COLORS || (SPEC.CASUAL || {}).colors, hues = (SPEC.CASUAL || {}).hues || ['pink', 'red', 'orange', 'yellow', 'green', 'teal', 'blue', 'purple', 'brown', 'black', 'white', 'grey'];
  for (const k of ['metallic', 'neon', 'dusty', 'deep']) {
    const c = by(list, k); assert(c && HAN.test(c.ko) && !HAN.test(c.en), '색 ' + k);
    if (list.some(x => !x.multi && x.shades && x.shades.length)) assert(c.shades.length === 6 && c.shades.every(s => s.key && HAN.test(s.ko) && !HAN.test(s.en) && hues.includes(s.hue)), '구체 색 ' + k);
  }
  const ks = list.flatMap(c => (c.shades || []).map(s => s.key)); assert.equal(new Set(ks).size, ks.length, '구체 색 열쇠 겹침');
  /* 여러 색 조합(2026-12-07 — 공방 공통 명세) — 새 묶음 넷(투톤 · 톤온톤 · 포인트 · 컬러 블록) + 무늬가 multi · weight, 새 넷은 line({color}) · shades(hue = hues 첫 갈래 · hues 는 hue 표 안). 무게 칸은 2판에서 뺐다 */
  const MULTI_NEW = { twotone: 8, tonal: 6, pop: 7, block: 5 };
  assert.equal(list.filter(c => c.multi).map(c => c.key).sort().join(), ['pattern', ...Object.keys(MULTI_NEW)].sort().join(), 'multi 묶음 = 무늬 + 새 넷');
  for (const c of list) assert(c.weight == null, '무게 칸 없음(명세 2판 — 계획기는 multi · single 반반) — ' + c.key);
  for (const [k, n] of Object.entries(MULTI_NEW)) {
    const c = by(list, k); assert(c && HAN.test(c.ko) && !HAN.test(c.en) && /\{color\}/.test(c.line) && /^ — /.test(c.line), '여러 색 묶음 ' + k);
    assert(c.shades.length === n && c.shades.every(s => s.key && HAN.test(s.ko) && !HAN.test(s.en) && s.hues.length && s.hues.every(h => hues.includes(h)) && s.hue === s.hues[0]), '여러 색 shade ' + k);
  }
  out.colors = list.length; out.multi = list.filter(c => c.multi).length;
}

/* 5. 인물 · 세계 사건 — 도시 사건(types: [도시]) */
{
  const { execFileSync } = require('node:child_process');
  const C = require('../tools/casual-plan.cjs'), D = J('data/city-design.json'), LIFE = J('data/city-life.json'), CITIES = D.cities.map(c => c.key);
  const cityEv = tree2.events.filter(r => r.types), per = CITIES.map(k => cityEv.filter(r => r.types.includes(k)).length), sorted = [...per].sort((a, b) => a - b), med = sorted[Math.floor(sorted.length / 2)];
  CITIES.forEach((k, i) => assert(per[i] >= 5 && per[i] >= med, k + ' 도시 사건 ' + per[i] + ' (다섯 이상 · 가운데 값 ' + med + ' 이상)'));
  /* 새 줄(이 일 앞 커밋 7ff5b50 에 없던 도시 사건) — 저장소 내력이 없으면 도시 사건 모두를 본다 */
  let old = null; try { old = new Set(JSON.parse(execFileSync('git', ['show', '7ff5b50:data/casual-tree-v2.json'], { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 << 20 })).events.map(r => r.key)); } catch (e) { old = null; }
  const fresh = cityEv.filter(r => !old || !old.has(r.key)), kinds = tree2.event_kinds.map(k => k.key), exprs = Object.keys(tree2.expressions);
  if (old) assert(fresh.length >= 120, '새 도시 사건 ' + fresh.length);
  for (const r of fresh) {
    const city = r.types[0], scenes = new Set(LIFE.cities[city].scenes.map(x => city + '_' + x.key)), w = '새 도시 사건 ' + r.key;
    assert(r.key === 'c_' + city + '_' + r.key.slice(city.length + 3) && r.types.length === 1, w + ' 열쇠 c_<도시>_…');
    assert(kinds.includes(r.kind) && r.exprs.length >= 2 && r.exprs.every(e => exprs.includes(e)), w + ' 종류 · 표정');
    assert(HAN.test(r.ko) && !HAN.test(r.en) && r.world && !HAN.test(r.world), w + ' 글 · 주변 반응(world — 그림에서 보이는 반응)');
    assert(/\b(just|is|are|has|have)\b/.test(r.en) && /\bshe\b|\bher\b/.test(r.en), w + ' 보이는 순간 — 지금 일어나는 원인과 그 사람의 반응');
    assert(r.places.length && r.places.every(p => scenes.has(p)), w + ' 장소는 그 도시 생활 장면');
    assert(!r.prop && !r.outfit && !r.not_outfit && !r.needs && !r.ofams, w + ' 소품 · 옷 조건 없음(장면이 정한다)');
  }
  /* 계획기 — 도시 열다섯 × 세 세계(씨앗 고정) */
  const TEN = Array.from({ length: C.CASUAL_N }, (_, i) => i + 1), RUN = ['seoul', 'cairo', 'reykjavik', 'busan', 'havana', 'jaipur', 'prague', 'honolulu', 'vienna', 'osaka', 'cusco', 'dubai', 'lisbon', 'sydney', 'beijing'];
  let sets = 0, withCity = 0, freshUsed = 0;
  for (const key of RUN) {
    const card = C.cardOf(key), done = [], seenEv = [];
    for (const wd of card.worlds) {
      card.world = wd;
      const cuts = C.plan(card, TEN, [], { seed: 5 + card.worlds.indexOf(wd), others: done }).cuts, id = key + ' ' + wd + ' ';
      assert.deepEqual(C.check(cuts, card, [], done), [], id + '묶음 규칙');
      const ty = cuts.filter(c => c.event && C.evRow(c.event).types);
      assert(ty.length === 1 && C.TYPE_EVENT_MAX === 1, id + '도시 사건은 묶음에 꼭 한 장 — ' + ty.map(c => c.event));
      for (const c of ty) { assert(C.evRow(c.event).types.includes(key), id + '다른 도시 사건 ' + c.event); seenEv.push(c.event); if (fresh.some(r => r.key === c.event)) freshUsed++; }
      sets++; if (ty.length) withCity++;
      done.push(...cuts);
    }
    assert.equal(new Set(seenEv).size, seenEv.length, key + ' 세 세계가 같은 도시 사건 — ' + seenEv);
  }
  assert(withCity === sets && freshUsed >= 10, '도시 사건 묶음 ' + withCity + ' / ' + sets + ' · 새 사건 ' + freshUsed);
  /* 다른 도시 카드엔 안 걸림 — 새 줄 모두 */
  const other = C.eventSubject(C.cardOf('seoul')), other2 = C.eventSubject(C.cardOf('paris'));
  for (const r of fresh) { const sub = r.types[0] === 'seoul' ? other2 : other; assert(!r.places.some(p => C2.eventOk(t, { era: 'now', place: p, frame: 'environmental', ofam: 'everyday', weather: '', time: '' }, r, sub)), r.key + ' 다른 도시에 걸림'); }
  out.city = cityEv.length + '(새 ' + fresh.length + ' · 도시마다 ' + sorted[0] + ' ~ ' + sorted[sorted.length - 1] + ' · 가운데 ' + med + ') · 묶음 ' + sets + ' 중 도시 사건 ' + withCity + '(한 장씩 · 새 ' + freshUsed + ')';
}

/* 6. 개인 사건 늘리기(2026-11-30 사용자 「… 개인 사건부터 더 늘려줘.」) — 도시마다 도시 사건 다섯 → 여덟 이상. 묶음의 인물 사건은 그대로 한 장(TYPE_EVENT_MAX 1).
   새 줄(5ae4b00 에 없던 도시 사건)은 도시마다 셋 이상 · 그 도시 카드가 사는 세계 모두(worlds 가 있으면 그 세계)에서 고를 수 있고(charEventCands) · 종류가 고루 ·
   같은 도시의 글이 겹치지 않는다. 카드 98장(도시 + 랜드마크) × 세계 모두 고를 인물 사건 여섯 이상. 사건 열쇠는 표 전체에서 하나씩 */
{
  const { execFileSync } = require('node:child_process');
  const C = require('../tools/casual-plan.cjs'), D = J('data/city-design.json'), CITIES = D.cities.map(c => c.key);
  const keys = tree2.events.map(r => r.key);
  assert.equal(new Set(keys).size, keys.length, '사건 열쇠 겹침 — ' + keys.filter((k, i) => keys.indexOf(k) !== i));
  const cityEv = tree2.events.filter(r => r.types), per = Object.fromEntries(CITIES.map(k => [k, cityEv.filter(r => r.types.includes(k))]));
  for (const k of CITIES) assert(per[k].length >= 8, k + ' 도시 사건 ' + per[k].length + ' (여덟 이상)');
  let old = null; try { old = new Set(JSON.parse(execFileSync('git', ['show', '5ae4b00:data/casual-tree-v2.json'], { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 << 20 })).events.map(r => r.key)); } catch (e) { old = null; }
  const fresh = cityEv.filter(r => !old || !old.has(r.key)), byKind = {};
  if (old) { assert(fresh.length >= 135, '새 도시 사건 ' + fresh.length); for (const k of CITIES) assert(fresh.filter(r => r.types[0] === k).length >= 3, k + ' 새 도시 사건 셋 이상'); }
  for (const r of fresh) byKind[r.kind] = (byKind[r.kind] || 0) + 1;
  assert(Object.keys(byKind).length >= 10 && Math.max(...Object.values(byKind)) <= fresh.length * 0.25, '새 줄 종류가 고루 — ' + JSON.stringify(byKind));
  for (const k of CITIES) { const en = per[k].map(r => r.en), ko = per[k].map(r => r.ko); assert(new Set(en).size === en.length && new Set(ko).size === ko.length, k + ' 같은 글 사건'); }
  let cards = 0, minCands = Infinity;
  for (const c of D.cities) for (const key of [c.key, ...(c.landmarks || []).map(l => c.key + '-' + l.key)]) {
    const card = C.cardOf(key);
    for (const wd of card.worlds) {
      const cs = C.charEventCands({ ...card, world: wd }); cards++; minCands = Math.min(minCands, cs.length);
      assert(cs.length >= 6, key + ' ' + wd + ' 고를 인물 사건 ' + cs.length + ' (여섯 이상)');
      if (key === c.key) for (const r of fresh.filter(r => r.types[0] === c.key && (!r.worlds || r.worlds.includes(wd)))) assert(cs.includes(r.key), r.key + ' 는 ' + wd + ' 에서 고를 수 있다(장소 · 넓은 컷 · 금지 낱말)');
    }
  }
  out.personal = '도시마다 ' + Math.min(...CITIES.map(k => per[k].length)) + ' 이상(새 ' + fresh.length + ' — ' + Object.keys(byKind).length + '종류) · 카드 × 세계 ' + cards + ' 모두 후보 ' + minCands + ' 이상';
}

console.log('PASS 일상컷 확장: 사건 ' + out.events + '(종류 ' + out.kinds + ' — ' + out.byKind + ') · 틀 ' + out.tp + ' · 갈래 ' + out.branches + '(옷 ' + out.items + ' — ' + NEW_FAMS.map(k => k + ' ' + out[k]).join(' · ') + ') · 소재 ' + out.material + ' · 핏 ' + out.fit + ' · 무늬(400컷) ' + out.pattern + ' · 색 묶음 ' + out.colors + '(여러 색 ' + out.multi + ')' + ' · 도시 사건 ' + out.city + ' · 개인 사건 ' + out.personal);
