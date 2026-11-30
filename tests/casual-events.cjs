/* 일상컷 사건(2026-11-29 포켓몬공방 → 사용자 「다른 공방에도 적용해줘」) — node tests/casual-events.cjs
   - 표(data/casual-tree-v2.json events · event_kinds · event_templates): 열쇠가 안 겹치고, 종류 · 표정 · 장소 특징 · 장소(생활 장면 포함) · 묶음 · 날씨 · 시간대(생활 장면표) · 프레이밍 · 세계 · 정규식이
     다 있는 값이고, 영어 칸에 한글이 없다. 종류마다 사건 셋 이상, 필수 노출 갈래마다 여덟 이상, 도시(cities) 마흔다섯마다 도시 사건 둘 이상(그 도시 장면에서 되고 다른 도시엔 안 됨)
   - 세계 낱말: 판타지 · 스팀펑크에 고를 수 있는 사건 글엔 그 세계 금지 낱말이 없다, eras · worlds 는 그 세계에서만
   - 계획기(tools/casual-plan.cjs eventize): 세계 묶음 열한 장(2026-11-30, 전엔 열 장)이면 인물 사건(도시 사건) 꼭 한 장 + 공통 사건 장면 컷 2 ~ 4장(넓은 컷 · 상황 노출 · 순간 · 코스프레 · 자유 설계와 안 겹침) + 자유 설계 두 칸 사건 종류 = 5 ~ 7장(전엔 4 ~ 6장,
     종류 안 겹침 · 필수 노출 갈래 둘까지 · 도시 사건 꼭 한 장(2026-11-30 오전 한 장까지 → 오후 필수 — 없으면 묶음 검사가 잡는다) · 그 도시에만 · 표정은 사건 exprs · 날씨는 사건에 맞게, 묶음 검사(check)가 틀린 사건 칸을 잡는다, 묶음이 덜 찬 계획엔 사건 없음, 쓴 횟수(sceneUsage)
   - 지시문(lib/prompt-city.js): 사건 컷엔 EVENT · ACTION · 사건 GAZE 줄, 자세 · 손 · 소품 · 다리 · 시선 · 돌아보기 줄 없음, 환경 컷은 삼분의 일, 주변 반응, 표정은 분명하게(짧은 꼴 · 긴 꼴),
     자유 설계 칸은 사건 종류 주문, 사건이 없는 컷은 사건을 넣기 전 조립기(커밋 a21ec4d)와 글자 하나까지 같다(저장소 내력이 없으면 그 부분만 건너뜀) */
'use strict';
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), os = require('node:os'), vm = require('node:vm'), cp = require('node:child_process');
const R = path.join(__dirname, '..');
const C = require('../tools/casual-plan.cjs');
const J = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8'));
const load = files => { const ctx = { window: {}, console }; vm.createContext(ctx); for (const [name, src] of files) vm.runInContext(src, ctx, { filename: name }); return ctx.window; };
const LIBS = ['lib/prompt-spec.js', 'lib/look-spec.js', 'lib/casual-tree.js', 'lib/casual-tree-v2.js', 'lib/prompt-city.js'];
const W = load(LIBS.map(f => [f, fs.readFileSync(path.join(R, f), 'utf8')])), P = W.AtelierPrompt, TS = W.AtelierSpec, C2 = W.AtelierCasualTreeV2;
const D = J('data/city-design.json'), S = J('data/style.json'), tree = J('data/casual-tree.json'), tree2 = J('data/casual-tree-v2.json'), LIFE = J('data/city-life.json'), PROPS = J('data/world-props.json'), COSP = J('data/game-cosplay.json');
const T2 = C2.make(P.lifeTree(tree2, tree, LIFE), tree), WORLDS = ['fantasy', 'steampunk', 'cyberpunk'];
const EV = tree2.events, KD = tree2.event_kinds, kinds = KD.map(k => k.key), TP = tree2.event_templates, HAN = /[가-힣]/;
const CITIES = D.cities.map(c => c.key), row = k => C.evRow(k);

/* 1. 표 */
{
  const places = new Set(C2.allPlaces(T2).map(p => p.key)), groups = new Set(C2.allPlaces(T2).map(p => p.group)), feats = new Set(Object.values(T2.v2.places).flat());
  const exprs = Object.keys(tree2.expressions), weathers = [''].concat(tree2.weather.map(w => w.key)), times = [''].concat(LIFE.times.map(x => x.key)), frames = Object.keys(tree2.frames), eras = tree.eras.map(e => e.key);
  assert.equal(kinds.length, 15, '사건 종류 열다섯 — 아홉 + 2026-11-29 여섯(설렘 · 장난 · 손재주 실패 · 고장 · 계절 행사 · 일하다 생긴 일, 네 공방 같다)'); assert.equal(new Set(kinds).size, kinds.length, '종류 열쇠가 겹친다');
  assert.equal(new Set([...EV, ...TP].map(r => r.key)).size, EV.length + TP.length, '사건 · 틀 열쇠가 겹친다');
  for (const k of KD) assert(k.ko && HAN.test(k.ko) && k.en && !HAN.test(k.en), '종류 ' + k.key + ' 이름');
  for (const r of [...EV, ...TP]) {
    const w = '사건 ' + r.key;
    assert(kinds.includes(r.kind), w + ' 종류 ' + r.kind);
    assert(r.ko && HAN.test(r.ko) && r.en && !HAN.test(r.en) && !/[.]$/.test(r.en) && (!r.world || (!HAN.test(r.world) && !/[.]$/.test(r.world))), w + ' 글(영어 칸에 한글 · 끝 마침표 없음)');
    assert(r.exprs && r.exprs.length >= 2 && r.exprs.every(e => exprs.includes(e)), w + ' 표정 ' + r.exprs);
    for (const k of ['needs', 'needs_any', 'not_has']) for (const f of r[k] || []) assert(feats.has(f), w + ' 장소 특징 ' + f);
    for (const p of r.places || []) assert(p[0] === '@' ? groups.has(p.slice(1)) : places.has(p), w + ' 장소 ' + p);
    for (const x of r.weather || []) assert(weathers.includes(x), w + ' 날씨 ' + x);
    for (const x of r.times || []) assert(times.includes(x), w + ' 시간대(생활 장면표) ' + x);
    for (const x of r.frames || []) assert(frames.includes(x), w + ' 프레이밍 ' + x);
    for (const x of r.eras || []) assert(eras.includes(x), w + ' 시대 ' + x);
    for (const x of r.worlds || []) assert(WORLDS.includes(x), w + ' 세계 ' + x);
    for (const x of r.ofams || []) assert(tree.required.outfits.includes(x), w + ' ofams ' + x);
    for (const k of ['cweather', 'cseason']) if (r[k]) new RegExp(r[k]);
    assert((r.weather || ['']).includes('') && (r.times || ['']).includes(''), w + ' 날씨 · 시간대 조건엔 빈 값이 있어야 한다(계획기가 시간대 · 날씨를 나중에 맞춘다)');
  }
  for (const k of kinds) assert(EV.filter(r => r.kind === k).length >= 3, '종류 ' + k + ' 의 사건이 셋은 돼야 돌려 쓴다');
  for (const o of tree.required.outfits) assert(EV.filter(r => (r.ofams || []).includes(o)).length >= 8, '필수 갈래 ' + o + ' 의 사건');
  /* 틀 — {her} 는 영어 칸에, {prop} 은 한국어 칸에. 그 세계 글로 채운다(P.eventOf) */
  assert(TP.length >= 10, '틀 열둘 안팎');
  for (const tp of TP) {
    assert(/\{prop\}/.test(tp.ko) && /\{her(_gift)?\}/.test(tp.en), '틀 ' + tp.key);
    const pr = tree2.props.find(p => (!tp.rx || new RegExp(tp.rx, 'i').test(p.en)) && !(tp.not_rx && new RegExp(tp.not_rx, 'i').test(p.en)) && !new RegExp(tree2.event_prop_skip, 'i').test(p.en) && PROPS.props[p.key]);
    assert(pr, '틀 ' + tp.key + ' 에 맞는 세계 소품');
    const r = row(tp.key + '.' + pr.key), x = P.eventOf(T2, { event: tp.key + '.' + pr.key }, PROPS, 'fantasy');
    assert(r && r.kind === tp.kind && !/\{/.test(r.en + r.ko), '틀 풀이 ' + tp.key);
    const fw = PROPS.props[pr.key].worlds.fantasy.en.split(' — ')[0].replace(/[.;:]+$/, '').trim();
    assert(!/\{/.test(x.en) && (/\{her_gift\}/.test(tp.en) ? x.en.includes(fw) : x.en.includes('her ' + fw.replace(/^(a|an|the)\s+/i, ''))), '틀 사건은 그 세계 소품 글로 — ' + x.en);
  }
  assert.equal(row('nope.cup'), null); assert.equal(row(TP[0].key + '.nope'), null);
  assert.deepEqual([...C.EVENT_FRAMES], ['environmental', 'full_body', 'three_quarter']);
  /* 도시 사건(types) — 마흔다섯 도시마다 둘 이상, 그 도시 생활 장면에서 되고, 다른 도시 카드엔 안 된다 */
  for (const r of EV.filter(x => x.types)) {
    assert(r.types.length === 1 && CITIES.includes(r.types[0]), '사건 ' + r.key + ' 도시 ' + r.types);
    const city = r.types[0], scenes = new Set(LIFE.cities[city].scenes.map(s => P.lifeKey(city, s.key)));
    assert(r.places && r.places.length && r.places.every(p => scenes.has(p)), '도시 사건 ' + r.key + ' 의 장소는 그 도시 생활 장면');
    const card = C.cardOf(city), sub = C.eventSubject(card), other = C.eventSubject(C.cardOf(city === 'seoul' ? 'paris' : 'seoul'));
    assert(sub.types.includes(city) && sub.types.includes(D.cities.find(c => c.key === city).country), city + ' subject.types = [도시, 나라]');
    const ok = WORLDS.filter(w => r.places.some(p => { const at = { era: 'now', place: p, frame: 'environmental', ofam: 'everyday', weather: '', time: '' }; return C2.eventOk(T2, at, r, sub) && C.eventFits({ ...card, world: w }, w, r, p) && !C2.eventOk(T2, at, r, other); }));
    assert(ok.length >= (r.worlds ? r.worlds.length : 3), '도시 사건 ' + r.key + ' 는 그 도시 장면 · 세계에서 되고 다른 도시엔 안 된다 — ' + ok);
  }
  for (const city of CITIES) assert(EV.filter(r => (r.types || []).includes(city)).length >= 2, city + ' 도시 사건 둘 이상');
  { const hc = C.cardOf('seoul-haechi'); assert.equal(hc.city, 'seoul'); assert(C.eventSubject(hc).types.includes('seoul'), '랜드마크 카드는 부모 도시 사건'); }
  /* 세계 낱말 — 그 세계에 고를 수 있는 사건(손으로 쓴 것)의 글엔 그 세계 금지 낱말이 없다. eras 는 금지 낱말이 없는 세계(사이버펑크)만, worlds 는 그 세계만 */
  const seoul = C.cardOf('seoul');
  for (const w of WORLDS) for (const r of EV) {
    const fits = C.eventFits({ ...seoul, world: w }, w, r);
    if (fits) assert(C.worldOk(w, [r.en, r.world].join(' ')), w + ' 사건 ' + r.key + ' 에 금지 낱말');
    if (r.eras && w !== 'cyberpunk') assert(!fits, w + ' eras 사건 ' + r.key + ' 은 사이버펑크만');
    if (r.worlds && !r.worlds.includes(w)) assert(!fits, w + ' worlds 사건 ' + r.key);
  }
  { const fake = { key: 'x', kind: 'mishap', en: 'her smartphone screen has just cracked' };
    assert(!C.eventFits({ ...seoul, world: 'fantasy' }, 'fantasy', fake) && !C.eventFits({ ...seoul, world: 'steampunk' }, 'steampunk', fake) && C.eventFits({ ...seoul, world: 'cyberpunk' }, 'cyberpunk', fake), '스마트폰 사건은 사이버펑크만'); }
  /* 날씨 · 계절 정규식 — 그런 날씨가 없는 도시엔 안 된다(방콕에 첫눈 없음) */
  { const fs0 = EV.find(r => r.key === 'first_snow'), bk = C.cardOf('bangkok'), so = C.cardOf('seoul');
    assert(!C.eventFits({ ...bk, world: 'fantasy' }, 'fantasy', fs0) && C.eventFits({ ...so, world: 'fantasy' }, 'fantasy', fs0), '첫눈은 눈이 오는 도시만'); }
  /* 일반 장소 대부분에 고를 사건 — 넓은 컷 */
  const gen = [...C.GEN].filter(k => tree2.places[k]), sub0 = C.eventSubject(seoul);
  const here = gen.map(k => EV.filter(r => C2.eventOk(T2, { place: k, era: 'now', frame: 'environmental', ofam: 'everyday', weather: '', time: '' }, r, sub0)).length);
  assert(here.filter(n => n >= 1).length / here.length > 0.95 && here.filter(n => n >= 3).length / here.length > 0.8, '일반 장소 대부분에 사건이 셋은 — ' + here.filter(n => n < 3).length + ' / ' + here.length);
}

/* 2. 계획기 */
const TEN = Array.from({ length: C.CASUAL_N }, (_, i) => i + 1), RUNS = [['seoul', [3, 11]], ['paris', [5]], ['reykjavik', [7]], ['tokyo', [2]], ['hanoi', [4]], ['cusco', [6]], ['seoul-haechi', [8]]];   /* 묶음 한 벌 — 2026-11-30 열한 장 */
const totals = [], planned = [], samples = [];
let typeN = 0, reqN = 0, tplN = 0, ofN = 0;
for (const [key, seeds] of RUNS) for (const seed of seeds) {
  const card = C.cardOf(key), done = [];
  for (const w of card.worlds) {
    card.world = w;
    const res = C.plan(card, TEN, [], { seed: seed + card.worlds.indexOf(w), others: done }), cuts = res.cuts, id = `${key} ${w} seed ${seed} `;
    assert.deepEqual(C.check(cuts, card, [], done), [], id + '묶음 규칙');
    const ev = cuts.filter(c => c.event), fk = cuts.filter(c => c.evkind), sub = C.eventSubject(card);
    const common = ev.filter(c => !C.isCharEvent(c));
    assert(common.length >= C.EVENT_MIN - 1 && common.length <= C.EVENT_N, id + '공통 사건 장면 컷 ' + common.length);
    assert(ev.filter(c => C.EXPOSE_TYPES.includes(C.requiredType(c))).length <= C.REQ_EVENT_MAX, id + '필수 노출 갈래 사건 둘까지');
    assert.equal(ev.filter(c => row(c.event).types).length, 1, id + '인물 사건(도시 사건) 꼭 한 장');
    for (const c of ev) {
      const r = row(c.event), cid = id + c.n + '번 ';
      assert(C.EVENT_FRAMES.includes(c.frame), cid + '넓은 컷 — ' + c.frame);
      assert(!c.situ && !c.moment && !c.sfree && !C.isCosplay(c) && !c.evkind, cid + '상황 노출 · 순간 · 자유 설계 · 코스프레와 안 겹친다');
      assert(C2.eventOk(T2, { ...c, weather: '' }, r, sub) && C.eventFits(card, w, r, c.place), cid + '그 장면에 되는 사건 ' + c.event);
      assert(!r.types || r.types.includes(card.city), cid + '도시 사건은 그 도시만');
      assert(!r.ofams || r.ofams.includes(c.ofam), cid + '갈래 사건은 그 갈래 컷만');
      assert(!c.expr || r.exprs.includes(c.expr), cid + '표정은 사건 exprs — ' + c.expr);
      assert(!r.times || !c.time || r.times.includes(c.time), cid + '시간대 ' + c.time);
      assert(!c.cityWeather || (r.cweather ? new RegExp(r.cweather).test(c.cityWeather) : r.kind !== 'weather' && !C.EV_WEATHER_HEAVY.test(c.cityWeather)), cid + '날씨 ' + c.cityWeather);
      assert.equal(c.axes.action_level, 'mostly active', cid + '움직이는 컷');
      assert.equal(c.aspect, C.aspectOf(c), cid + '화면비 = 넓힌 프레이밍의 것');
      assert(C.worldOk(w, [P.eventOf(T2, c, PROPS, w).en, P.eventOf(T2, c, PROPS, w).world].join(' ')), cid + '그 세계 금지 낱말 없음');
      if (r.types) typeN++; if (C.EXPOSE_TYPES.includes(C.requiredType(c))) reqN++; if (c.event.includes('.')) tplN++; if (r.ofams) ofN++;
    }
    for (const c of fk) assert(c.sfree && kinds.includes(c.evkind) && !c.event, id + c.n + '번 사건 종류는 자유 설계 칸에만');
    assert.equal(fk.length, 2, id + '자유 설계 두 칸 모두 사건 종류');
    const ks = [...ev, ...fk].map(C.eventKind);
    assert.equal(new Set(ks).size, ks.length, id + '묶음 안에서 종류가 안 겹친다 — ' + ks);
    assert.deepEqual(res.events.map(x => x.n).sort((a, b) => a - b), [...ev, ...fk].map(c => c.n).sort((a, b) => a - b), id + 'res.events');
    totals.push(ev.length + fk.length); planned.push(common.length);
    if (samples.length < 3) samples.push({ card, w, res });
    done.push(...cuts);
  }
}
assert(planned.reduce((a, b) => a + b, 0) / planned.length >= 2.5, '공통 사건 장면 컷이 묶음마다 평균 2.5장 이상(전과 같다) — ' + planned);
assert(totals.every(n => n >= 4 && n <= 7) && totals.filter(n => n >= 5).length >= totals.length - 2, '사건 컷(인물 사건 · 자유 설계 종류 포함)은 열한 장 중 5 ~ 7장 — ' + totals);
assert(typeN === totals.length && tplN >= 1 && ofN >= 3 && reqN >= planned.length / 2, '도시 사건 ' + typeN + ' · 틀 ' + tplN + ' · 갈래 사건 ' + ofN + ' · 필수 갈래 컷 사건 ' + reqN);
/* 같은 씨앗 같은 답 · 덜 찬 묶음엔 사건 없음 · 틀린 사건 칸을 잡는다 */
{
  const card = C.cardOf('seoul'); card.world = 'fantasy';
  const a = C.plan(card, TEN, [], { seed: 21 }).cuts;
  assert.deepEqual(a, C.plan(card, TEN, [], { seed: 21 }).cuts, '같은 씨앗 같은 답');
  assert(!C.plan(card, [1, 2, 3], [], { seed: 5 }).cuts.some(c => c.event || c.evkind), '묶음이 안 차는 계획엔 사건 없음');
  { const iT = a.findIndex(C.isCharEvent), x = a.map((c, j) => (j === iT ? (({ event, expr, ...y }) => y)(c) : c));
    assert(iT >= 0 && C.check(x, card, []).some(e => /^인물 사건 컷이 없다/.test(e)), '인물 사건이 없는 새 묶음을 잡는다');
    assert(!C.check(x, card, [], [], { size: C.CASUAL_N_OLD }).some(e => /인물 사건/.test(e)), '옛 열 장 묶음 규칙은 인물 사건을 안 본다'); }
  const iE = a.findIndex(c => c.event), iP = a.findIndex(c => !c.event && !c.sfree && !c.situ && !C.isCosplay(c)), iC = a.findIndex(C.isCosplay), iF = a.findIndex(c => c.evkind);
  const bad = (i, patch, re, why) => { const x = a.map((c, j) => (j === i ? { ...c, ...patch } : c)); assert(C.check(x, card, []).some(e => re.test(e)), why + ' — ' + C.check(x, card, []).join(' | ')); };
  const rE = row(a[iE].event);
  bad(iE, { event: 'no_such_event' }, /표\(events · event_templates\)에 없다/, '없는 사건');
  bad(iE, { expr: Object.keys(tree2.expressions).find(e => !rE.exprs.includes(e)) }, /exprs 밖/, '사건에 안 맞는 표정');
  bad(iE, { axes: { ...a[iE].axes, action_level: 'mostly posed' } }, /mostly active/, '움직임 축');
  bad(iE, { event: EV.find(r => r.types && r.types[0] === 'paris').key }, /에 안 맞는다/, '다른 도시 사건');
  bad(iE, { frame: 'face_close' }, /에 안 맞는다/, '클로즈업 사건');
  bad(iC, { event: rE.key }, /얹지 않는다/, '코스프레 컷에 사건');
  bad(iP, { evkind: kinds[0] }, /자유 설계 칸에만/, '장면 컷에 사건 종류');
  bad(iF, { evkind: rE.kind }, /사건 종류 .* 가 2 번/, '종류 겹침');
  bad(iP, { event: rE.key }, /사건 .* 가 2 번|에 안 맞는다/, '같은 사건 두 번');
}
/* 쓴 횟수 — 그림 저장소 기록의 사건(틀은 틀 하나)과 종류를 센다 */
{
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'casual-events-'));
  try {
    const put = (card, name, scene) => { fs.mkdirSync(path.join(tmp, card), { recursive: true }); fs.writeFileSync(path.join(tmp, card, name), JSON.stringify({ scene })); };
    put('tokyo', 'fantasy-casual1.x-ui.json', { place: 'street_park', event: 'slip_catch.cup' });
    put('tokyo', 'fantasy-casual2.x-ui.json', { place: 'street_park', event: 'slip_catch.book' });
    put('tokyo', 'fantasy-casual3.x-ui.json', { sfree: true, evkind: 'festival' });
    const u = C.sceneUsage(tmp, 'seoul');
    assert.equal(u.event.slip_catch, 2, '틀 사건은 틀 하나로'); assert.equal(u.evkind.mishap, 2); assert.equal(u.evkind.festival, 1, '자유 설계 칸의 종류');
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
}

/* 3. 지시문 */
const BODY = /^(?:POSTURE|SUPPORT|RIGHT HAND|LEFT HAND|BOTH HANDS|PROP|LEGS|LOOK-BACK): /m, E = TS.CASUAL.event;
const longS = JSON.parse(JSON.stringify(S)); longS.styles[S.default].versions.forEach(v => { v.casualShort = false; });
const opts = (w, styles = S) => ({ world: w, style: styles.default, tree, tree2, life: LIFE, props: PROPS, cosplay: COSP });
let evPrompts = 0, freePrompts = 0;
for (const { card, w, res } of samples) {
  const mk = D.vocab.markers[w];
  for (const c of res.cuts) {
    const t = C.record(card, w, c).prompt, tl = P.buildCasual(D, longS, card.key, c, opts(w, longS)), id = `${card.key} ${w} ${c.n}번 `;
    const neg = t.split('\n\n').filter(b => /^Avoid: /.test(b))[0] || '', body = t.replace(neg, '');
    for (const b of mk.banned_en) assert(!new RegExp('\\b' + b.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + 's?\\b', 'i').test(body), id + '금지 낱말 「' + b + '」');
    /* 무늬(2026-11-29 「1~5 다 해줘」 4) — 옷 색 줄(「 — in … ; the outfit colour」)에 「with <무늬>」 */
    { const o = c.ostyle && tree2.outfit_style.axes.pattern.options.find(y => y.key === c.ostyle.pattern), m = t.match(/ — in ([^;\n]*); the outfit colour reads clearly/);
      if (m && o && o.en && c.color !== 'pattern') assert(m[1].endsWith(' with ' + o.en) || m[1].endsWith(' and ' + o.en), id + '옷 색 줄에 무늬 — ' + m[1]); }
    if (c.event) {
      const r = P.eventOf(T2, c, PROPS, w);
      for (const p of [t, tl]) {
        assert(p.includes(TS.CASUAL.event.line.replace('{event}', r.en)) && p.includes(E.action) && !BODY.test(p), id + 'EVENT · ACTION 줄, 몸 줄 없음 — ' + (p.match(BODY) || [''])[0]);
        const gz = p.match(/^GAZE: .*$/gm) || []; assert(gz.length === 1 && gz[0] === E.gaze, id + '시선 줄은 사건 시선 하나');
        assert(/^Place: /m.test(p) && /^Outfit: /m.test(p) && /^COMPOSITION: /m.test(p) && !/^Small moment: /m.test(p), id + '장소 · 옷 · 구도 줄은 그대로');
        assert(c.frame !== 'environmental' || p.includes(E.wide), id + '환경 컷은 삼분의 일');
        assert(!r.world || p.includes(r.world), id + '주변의 반응(world)');
        assert(!c.expr === !/^EXPRESSION: /m.test(p), id + '표정 줄은 사건 표정이 있을 때만');
      }
      if (c.expr) { assert(t.includes(TS.CASUAL.short.exprEvent) && tl.includes(E.expr.trim()) && !tl.includes('Show it mildly'), id + '표정은 분명하게(짧은 꼴 · 긴 꼴)'); }
      assert.equal(C.record(card, w, c).scene.axes.action_level, 'mostly active', id + '기록의 움직임 축(이 공방 지시문은 움직임 축을 싣지 않는다)');
      evPrompts++;
    } else if (c.evkind) {
      const kd = KD.find(k => k.key === c.evkind);
      assert(t.includes(TS.FREE_DESIGN.event.replace('{kind}', kd.en)) && t.indexOf('Event (required') < t.indexOf('\nPlace: …'), id + '자유 설계 칸의 사건 종류 주문(설계 줄 앞)');
      freePrompts++;
    } else assert(!/^EVENT — /m.test(t) && !t.includes(E.action) && !t.includes(E.gaze) && !t.includes(TS.CASUAL.short.exprEvent), id + '사건 없는 컷엔 사건 줄이 없다');
  }
}
assert(evPrompts >= 6 && freePrompts >= 4, '지시문 본 사건 컷 ' + evPrompts + ' · 자유 설계 ' + freePrompts);
/* 사건이 없는 컷은 사건을 넣기 전 조립기(a21ec4d)와 같은 글 — 짧은 꼴 · 긴 꼴, 사건 칸을 뗀 사건 컷 · 사건 종류를 뗀 자유 설계 칸까지 */
let same = 0;
{
  let old = null;
  try { old = load(LIBS.map(f => [f, cp.execFileSync('git', ['show', 'a21ec4d:' + f], { cwd: R, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] })])).AtelierPrompt; } catch (e) { old = null; }
  if (!old) console.log('  (건너뜀) 저장소 내력에 a21ec4d 가 없어 옛 조립기와 견주지 못했다');
  else for (const { card, w, res } of samples) for (const c0 of res.cuts) {
    const c = { ...c0 }; delete c.event; delete c.evkind;
    if (c.ostyle) { c.ostyle = { ...c.ostyle }; delete c.ostyle.pattern; } if (['metallic', 'neon', 'dusty', 'deep'].includes(c.color)) delete c.color;   /* 무늬 · 새 색 묶음(2026-11-29)은 옛 조립기에 없다 — 빼고 견준다 */
    for (const st of [S, longS]) { assert.equal(P.buildCasual(D, st, card.key, c, opts(w, st)), old.buildCasual(D, st, card.key, c, opts(w, st)), `${card.key} ${w} ${c.n}번 사건 없는 글이 옛 조립기와 다르다`); same++; }
    if (!c0.event && !c0.evkind) { const r1 = P.casualRecord(D, S, card.key, c, opts(w), c.n), r0 = old.casualRecord(D, S, card.key, c, opts(w), c.n); delete r1.date; delete r0.date; assert.equal(JSON.stringify(r1), JSON.stringify(r0), '기록도 같다'); }
  }
}
console.log('PASS 일상컷 사건: 사건 ' + EV.length + '개(도시 사건 ' + EV.filter(r => r.types).length + ' — 도시 ' + CITIES.length + '곳 둘 이상) · 틀 ' + TP.length + ' · 종류 ' + kinds.length + ' · 묶음 ' + totals.length + '(장면 컷 사건 ' + planned.join('') + ' · 모두 ' + totals.join('') +
  ' · 도시 ' + typeN + ' · 틀 ' + tplN + ' · 갈래 ' + ofN + ') · 틀린 칸 잡기 · 쓴 횟수 · 지시문(사건 컷 ' + evPrompts + ' · 자유 설계 ' + freePrompts + ') · 사건 없는 글 = 옛 조립기 ' + same + '장');
