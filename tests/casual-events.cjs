/* 일상컷 사건(2026-11-29 포켓몬공방 → 사용자 「다른 공방에도 적용해줘」) — node tests/casual-events.cjs
   - 표(data/casual-tree-v2.json events · event_kinds · event_templates): 열쇠가 안 겹치고, 종류 · 표정 · 장소 특징 · 장소(생활 장면 포함) · 묶음 · 날씨 · 시간대(생활 장면표) · 프레이밍 · 세계 · 정규식이
     다 있는 값이고, 영어 칸에 한글이 없다. 종류마다 사건 셋 이상, 필수 노출 갈래마다 여덟 이상, 도시(cities) 마흔다섯마다 도시 사건 둘 이상(그 도시 장면에서 되고 다른 도시엔 안 됨)
   - 세계 낱말: 판타지 · 스팀펑크에 고를 수 있는 사건 글엔 그 세계 금지 낱말이 없다, eras · worlds 는 그 세계에서만
   - 계획기(tools/casual-plan.cjs eventize): 세계 묶음 열한 장(2026-11-30, 전엔 열 장)이면 인물 사건(도시 사건) 꼭 한 장 + 공통 사건 장면 컷 2 ~ 4장(넓은 컷 · 상황 노출 · 순간 · 코스프레 · 자유 설계와 안 겹침) + 자유 설계 두 칸 사건 종류 = 5 ~ 7장(전엔 4 ~ 6장,
     종류 안 겹침 · 필수 노출 갈래 둘까지 · 도시 사건 꼭 한 장(2026-11-30 오전 한 장까지 → 오후 필수 — 없으면 묶음 검사가 잡는다) · 그 도시에만 · 표정은 사건 exprs · 날씨는 사건에 맞게, 묶음 검사(check)가 틀린 사건 칸을 잡는다, 묶음이 덜 찬 계획엔 사건 없음, 쓴 횟수(sceneUsage)
   - 지시문(lib/prompt-city.js): 사건 컷엔 EVENT · ACTION · 사건 GAZE 줄, 자세 · 손 · 소품 · 다리 · 시선 · 돌아보기 줄 없음, 환경 컷은 삼분의 일, 주변 반응, 표정은 분명하게(짧은 꼴 · 긴 꼴),
     자유 설계 칸은 사건 종류 주문, 사건이 없는 컷은 사건을 넣기 전 조립기(커밋 a21ec4d)와 글자 하나까지 같다(저장소 내력이 없으면 그 부분만 건너뜀)
   - 거리 섞기 · 코스프레 컷 사건 · 상황 컷 순간(2026-11-30 사용자 「코스프레컷도 다른 필수컷처럼 전신 장면까지같이 포함시켜주고, 1~3번 추천대로 해줘」 · 「상황 노출 컷에도 작은 사건 넣어줘」):
     줄마다 frames 가 트리 프레이밍의 부분 · detail 없음 · 넓은 컷 셋을 다 받음, 가까운 사건은 가까운 컷에 넓히지 않고 · 묶음에 한 장까지, 사건 둘 이상인 묶음 대부분이 가까운 · 넓은 컷 섞임,
     코스프레 컷도 사건을 받고(코스튬 줄은 그대로) 옷을 덮는 사건(not_cosplay)은 안 받음, 가까운 사건 컷은 ACTION 줄이 가까운 꼴, 자유 설계 칸 사건 거리 줄, 상황 컷도 순간(부딪치는 순간 없음 · 묶음 한도) */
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
/* 기질(2026-12-03) — 생성기처럼 조립기도 lib/temper.js 를 본다(계획기와 같은 모듈). 반응이 있는 컷은 3. 지시문 · 3d 가 따로 본다 */
const TM = C.TM; W.AtelierTemper = TM;
const RX = (card, w, c) => TM.forScene(c, card.key + '_' + w);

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
    for (const x of r.frames || []) assert(frames.includes(x) && x !== 'detail', w + ' 프레이밍 ' + x);
    if (r.frames) assert(C.EVENT_FRAMES.every(f => r.frames.includes(f)) && (!r.frames.includes('face_close') || r.frames.includes('chest_up')), w + ' frames 는 넓은 컷 셋 + 가까운 컷(얼굴 클로즈업은 가슴 위와 같이) — ' + r.frames);
    for (const x of r.eras || []) assert(eras.includes(x), w + ' 시대 ' + x);
    for (const x of r.worlds || []) assert(WORLDS.includes(x), w + ' 세계 ' + x);
    for (const x of r.ofams || []) assert(tree.required.outfits.includes(x), w + ' ofams ' + x);
    for (const k of ['cweather', 'cseason']) if (r[k]) new RegExp(r[k]);
    assert((r.weather || ['']).includes('') && (r.times || ['']).includes(''), w + ' 날씨 · 시간대 조건엔 빈 값이 있어야 한다(계획기가 시간대 · 날씨를 나중에 맞춘다)');
  }
  for (const k of kinds) assert(EV.filter(r => r.kind === k).length >= 3, '종류 ' + k + ' 의 사건이 셋은 돼야 돌려 쓴다');
  /* 표정(2026-12-01 사용자 「이전에 삭제한 눈을 감고 크게 웃는 등의 과도한 표정 등을 덜 써줬으면 해」) — 공통 · 도시 · 세계 사건 · 틀 모두 웃음 터뜨리기 · 비명 · 입 벌림 · 눈 감기 글이 없고, exprs 에 laughing 이 없다 */
  const LOUD = /laugh|giggl|shriek|scream|squeal|gasp|\byell(s|ed|ing)?\b|mouth (wide|open)|eyes (squeezed|shut|closed)|jaw drop/i;
  for (const r of [...EV, ...TP]) {
    for (const f of ['en', 'world']) assert(!LOUD.test(r[f] || ''), '사건 ' + r.key + ' ' + f + ' 에 큰 표정 글 — ' + (r[f] || '').match(LOUD));
    assert(!(r.exprs || []).includes('laughing'), '사건 ' + r.key + ' 표정 laughing');
  }
  /* 세계 사건(2026-12-01) — 세계마다 그 세계에서만 고르는 사건(worlds 하나) 여섯 이상 */
  for (const w of WORLDS) assert(EV.filter(r => r.worlds && r.worlds.length === 1 && r.worlds[0] === w).length >= 6, '세계 ' + w + ' 사건 여섯');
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
  /* 거리(2026-11-30) — 가까이도 되는 줄이 셋에서 다섯 사이 */
  { const all = [...EV, ...TP], n = all.filter(r => r.frames).length; assert(n / all.length >= 0.3 && n / all.length <= 0.5, '가까이도 되는 사건 ' + n + ' / ' + all.length);
    assert(EV.filter(r => r.types && r.frames).length >= 100 && EV.filter(r => !r.types && r.frames).length >= 30 && TP.some(r => r.frames), '도시 · 공통 · 틀 모두 가까운 줄');
    assert(EV.filter(r => r.not_cosplay).length >= 20 && ['jacket_drape', 'flour_cloud', 'c_honolulu_lei_given'].every(k => EV.find(r => r.key === k).not_cosplay), '코스튬을 덮는 사건은 not_cosplay'); }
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
let typeN = 0, reqN = 0, tplN = 0, ofN = 0, multiN = 0, mixN = 0, closeN = 0, cosN = 0, cosEvN = 0, situN = 0, situMoN = 0;
let tagCutN = 0, tagEvN = 0;   /* 옷 활동 특징(act_*) 옷을 입은 공통 사건 컷 · 그 가운데 옷 특징 사건(2026-12-01) */
const OFX = tree2.outfit_features, actOf = c => [...(OFX.defaults[c.ofam] || []), ...(OFX.add[c.item] || [])].filter(x => /^act_/.test(x));
const cosEvCuts = [], situMoCuts = [];
const FREE_EV = { ofree: 0, gfree: 0 };   /* 사건 종류를 받은 자유 설계 칸(2026-12-03 — 묶음마다 한 칸, 씨앗으로 옷 자유 · 갈래 자유 반반) */
for (const [key, seeds] of RUNS) for (const seed of seeds) {
  const card = C.cardOf(key), done = [];
  for (const w of card.worlds) {
    card.world = w;
    const res = C.plan(card, TEN, [], { seed: seed + card.worlds.indexOf(w), others: done }), cuts = res.cuts, id = `${key} ${w} seed ${seed} `;
    assert.deepEqual(C.check(cuts, card, [], done), [], id + '묶음 규칙');
    const ev = cuts.filter(c => c.event), fk = cuts.filter(c => c.evkind), sub = C.eventSubject(card);
    const common = ev.filter(c => !C.isCharEvent(c));
    assert(common.length >= C.EVENT_MIN - 1 && common.length <= C.EVENT_N, id + '공통 사건 장면 컷 ' + common.length);
    assert(ev.filter(C.isReq).length <= C.REQ_EVENT_MAX, id + '필수 갈래(노출 갈래 · 코스프레) 사건 둘까지');
    { const cl = ev.filter(C.isCloseEvent); assert(cl.length <= C.CLOSE_EVENT_MAX, id + '가까운 사건 한 장까지 — ' + cl.map(c => c.n + ' ' + c.frame));
      if (ev.length >= 2) { multiN++; if (cl.length && ev.length > cl.length) mixN++; } closeN += cl.length; }
    { const cs = cuts.find(C.isCosplay); if (cs) { cosN++; if (cs.event) { cosEvN++; cosEvCuts.push({ card, w, c: cs }); } } }
    { const si = cuts.find(c => c.situ); if (si) { situN++; if (si.moment) { situMoN++; situMoCuts.push({ card, w, c: si }); } }
      assert(cuts.filter(c => c.moment).length <= C.MOMENT_MAX, id + '순간은 묶음에 ' + C.MOMENT_MAX + ' 장까지');
      for (const c of cuts.filter(x => x.moment && x.situ)) assert(C.momentSituOk(c, c.moment) && !(tree2.moments.find(m => m.key === c.moment).not_situ || []).includes(c.situ), id + c.n + '번 상황 ' + c.situ + ' 와 부딪치는 순간 ' + c.moment); }
    assert.equal(ev.filter(c => row(c.event).types).length, 1, id + '인물 사건(도시 사건) 꼭 한 장');
    for (const c of ev) {
      const r = row(c.event), cid = id + c.n + '번 ';
      assert((r.frames || C.EVENT_FRAMES).includes(c.frame), cid + '사건의 거리 — ' + c.frame + ' / ' + (r.frames || '넓은 컷만'));
      assert(!C.CLOSE_EVENT_FRAMES.includes(c.frame) || r.frames, cid + '가까운 컷엔 가까이도 되는 사건만');
      assert(!c.situ && !c.moment && !c.sfree && !c.evkind, cid + '상황 노출 · 순간 · 자유 설계와 안 겹친다');
      assert(!C.isCosplay(c) || (!r.not_cosplay && C.eventCosOk(c, r)), cid + '코스프레 컷엔 코스튬을 덮는 사건 · 다른 게임 물건 소품이 없다 — ' + c.event);
      assert(C2.eventOk(T2, { ...c, weather: '' }, r, sub) && C.eventFits(card, w, r, c.place), cid + '그 장면에 되는 사건 ' + c.event);
      assert(!r.types || r.types.includes(card.city), cid + '도시 사건은 그 도시만');
      assert(!r.ofams || r.ofams.includes(c.ofam), cid + '갈래 사건은 그 갈래 컷만');
      assert(!c.expr || r.exprs.includes(c.expr), cid + '표정은 사건 exprs — ' + c.expr);
      assert(!r.times || !c.time || r.times.includes(c.time), cid + '시간대 ' + c.time);
      assert(!c.cityWeather || (r.cweather ? new RegExp(r.cweather).test(c.cityWeather) : r.kind !== 'weather' && !C.EV_WEATHER_HEAVY.test(c.cityWeather)), cid + '날씨 ' + c.cityWeather);
      assert.equal(c.axes.action_level, 'mostly active', cid + '움직이는 컷');
      assert.equal(c.aspect, C.aspectOf(c), cid + '화면비 = 넓힌 프레이밍의 것');
      assert(C.worldOk(w, [P.eventOf(T2, c, PROPS, w).en, P.eventOf(T2, c, PROPS, w).world].join(' ')), cid + '그 세계 금지 낱말 없음');
      if (!r.types && actOf(c).length) { tagCutN++; if (C.isTagEvent(r)) tagEvN++; }
      if (r.types) typeN++; if (C.EXPOSE_TYPES.includes(C.requiredType(c))) reqN++; if (c.event.includes('.')) tplN++; if (r.ofams) ofN++;
    }
    for (const c of fk) assert(c.sfree && kinds.includes(c.evkind) && !c.event, id + c.n + '번 사건 종류는 자유 설계 칸에만');
    assert.equal(fk.length, 1, id + '자유 설계 두 칸 가운데 한 칸만 사건 종류(2026-12-03 — 다른 칸은 일상의 한 순간)');
    FREE_EV[fk[0].ofree ? 'ofree' : 'gfree']++;
    if (!FREE_EV.checked) { const two = cuts.map(c => c.sfree && !c.evkind ? { ...c, evkind: kinds.find(k => !cuts.some(y => C.eventKind(y) === k)) } : c);
      assert(C.check(two, card, [], done).some(e => /^사건 있는 자유 설계 칸/.test(e)), id + 'check — 새 계획 자유 설계 칸 사건 둘을 잡는다');
      assert(!C.check([], card, two.filter(c => c.sfree).map(c => ({ ...c, n: c.n + 20 })), done).some(e => /^사건 있는 자유 설계 칸/.test(e)), id + 'check — 옛 묶음(둘 다 사건)은 통과'); FREE_EV.checked = 1; }
    const ks = [...ev, ...fk].map(C.eventKind);
    assert.equal(new Set(ks).size, ks.length, id + '묶음 안에서 종류가 안 겹친다 — ' + ks);
    assert.deepEqual(res.events.map(x => x.n).sort((a, b) => a - b), [...ev, ...fk].map(c => c.n).sort((a, b) => a - b), id + 'res.events');
    totals.push(ev.length + fk.length); planned.push(common.length);
    if (samples.length < 3) samples.push({ card, w, res });
    done.push(...cuts);
  }
}
assert(planned.reduce((a, b) => a + b, 0) / planned.length >= 2.5, '공통 사건 장면 컷이 묶음마다 평균 2.5장 이상(전과 같다) — ' + planned);
assert(totals.every(n => n >= 4 && n <= 6) && totals.filter(n => n >= 5).length >= totals.length / 2, '사건 컷(인물 사건 · 자유 설계 종류 한 칸 포함)은 열한 장 중 4 ~ 6장(2026-12-03 — 자유 설계 칸 사건이 한 칸이 되어 전 5 ~ 7 에서 하나 줄었다) — ' + totals);
assert(typeN === totals.length && tplN >= 1 && ofN >= 2 && reqN >= planned.length / 2,   /* 갈래 사건 3 → 2(2026-12-15 — 허리 매듭 · 벨트 같은 갈래 사건이 넓은 컷에서만 되고 구도 몫이 바뀌어 표본에서 드물어졌다) */ '도시 사건 ' + typeN + ' · 틀 ' + tplN + ' · 갈래 사건 ' + ofN + ' · 필수 갈래 컷 사건 ' + reqN);
/* 옷마다 사건 먼저(2026-12-01 — 전엔 사건 컷 145장 중 1장): 활동 특징 옷을 입은 공통 사건 컷의 셋에 하나 이상이 그 옷 사건 */
assert(tagCutN >= 8 && tagEvN / tagCutN >= 1 / 3, '옷 활동 특징 사건 ' + tagEvN + ' / ' + tagCutN);
assert(mixN >= multiN * 0.8, '사건 둘 이상인 묶음 대부분이 가까운 · 넓은 컷 섞임 — ' + mixN + ' / ' + multiN);
assert(cosEvN >= 3 && situMoN >= 1, '코스프레 컷 사건 ' + cosEvN + ' / ' + cosN + ' · 상황 컷 순간 ' + situMoN + ' / ' + situN);
/* 같은 씨앗 같은 답 · 덜 찬 묶음엔 사건 없음 · 틀린 사건 칸을 잡는다 */
{
  const card = C.cardOf('seoul'); card.world = 'fantasy';
  const a = C.plan(card, TEN, [], { seed: 22 }).cuts;   /* 씨앗 21 → 22(2026-12-22 — 장소 · 사건이 늘어 난수 차례가 바뀌자 21 엔 frames 없는 사건 컷이 없다) */
  assert.deepEqual(a, C.plan(card, TEN, [], { seed: 22 }).cuts, '같은 씨앗 같은 답');
  assert(!C.plan(card, [1, 2, 3], [], { seed: 5 }).cuts.some(c => c.event || c.evkind), '묶음이 안 차는 계획엔 사건 없음');
  { const iT = a.findIndex(C.isCharEvent), x = a.map((c, j) => (j === iT ? (({ event, expr, ...y }) => y)(c) : c));
    assert(iT >= 0 && C.check(x, card, []).some(e => /^인물 사건 컷이 없다/.test(e)), '인물 사건이 없는 새 묶음을 잡는다');
    assert(!C.check(x, card, [], [], { size: C.CASUAL_N_OLD }).some(e => /인물 사건/.test(e)), '옛 열 장 묶음 규칙은 인물 사건을 안 본다'); }
  const iE = a.findIndex(c => c.event && !row(c.event).frames), iP = a.findIndex(c => !c.event && !c.sfree && !c.situ && !C.isCosplay(c)), iC = a.findIndex(C.isCosplay), iF = a.findIndex(c => c.evkind);
  const bad = (i, patch, re, why) => { const x = a.map((c, j) => (j === i ? { ...c, ...patch } : c)); assert(C.check(x, card, []).some(e => re.test(e)), why + ' — ' + C.check(x, card, []).join(' | ')); };
  const rE = row(a[iE].event);
  bad(iE, { event: 'no_such_event' }, /표\(events · event_templates\)에 없다/, '없는 사건');
  bad(iE, { expr: Object.keys(tree2.expressions).find(e => !rE.exprs.includes(e)) }, /exprs 밖/, '사건에 안 맞는 표정');
  bad(iE, { axes: { ...a[iE].axes, action_level: 'mostly posed' } }, /mostly active/, '움직임 축');
  bad(iE, { event: EV.find(r => r.types && r.types[0] === 'paris').key }, /에 안 맞는다/, '다른 도시 사건');
  bad(iE, { frame: 'face_close' }, /에 안 맞는다/, '클로즈업 사건');
  bad(iC, { event: 'jacket_drape' }, /게임 코스프레 컷에 안 얹는다/, '코스프레 컷에 코스튬을 덮는 사건');
  { const s = a.findIndex(c => c.situ); bad(s, { event: rE.key }, /얹지 않는다/, '상황 노출 컷에 사건'); }
  { const iCl = a.findIndex(C.isCloseEvent), iX = a.findIndex((c, j) => c.event && j !== iCl && !C.isCloseEvent(c)), k2 = EV.find(r => r.frames && !r.types).key;
    assert(iCl >= 0 && iX >= 0, '씨앗 21 묶음에 가까운 · 넓은 사건'); bad(iX, { frame: 'chest_up', event: k2 }, /가까운 사건 컷/, '가까운 사건 두 장'); }
  { const iS = a.findIndex(c => c.situ), mo = tree2.moments.find(m => (m.not_situ || []).includes(a[iS].situ)); bad(iS, { moment: mo.key }, /상황 노출 .* 와 부딪친다/, '상황과 부딪치는 순간'); }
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
      const r = P.eventOf(T2, c, PROPS, w), rx = RX(card, w, c);   /* 기질 반응이 있으면 사건 글의 기질 말이 빠지고 시선 · 표정 줄은 REACTION 이 맡는다(3d) */
      for (const p of [t, tl]) {
        const act0 = C.CLOSE_EVENT_FRAMES.includes(c.frame) ? E.actionClose : E.action, act = rx ? TM.stripAction(act0) : act0;   /* 반응이 있으면 ACTION 의 「Her face shows …」 는 반응이 대신(2판) */
        assert(p.includes(TS.CASUAL.event.line.replace('{event}', rx ? TM.stripEvent(r.en, rx) : r.en)) && p.includes(act) && !p.includes(act0 === E.action ? TM.stripAction(E.actionClose) : TM.stripAction(E.action)) && (!rx || !p.includes(act0)) && !BODY.test(p), id + 'EVENT · ACTION 줄(가까운 컷은 가까운 꼴), 몸 줄 없음 — ' + (p.match(BODY) || [''])[0]);
        const gz = p.match(/^GAZE: .*$/gm) || []; assert(rx ? !gz.length : gz.length === 1 && gz[0] === E.gaze, id + '시선 줄은 사건 시선 하나(반응이 있으면 없음)');
        assert(/^Place: /m.test(p) && /^Outfit: /m.test(p) && /^COMPOSITION: /m.test(p) && !/^Small moment: /m.test(p), id + '장소 · 옷 · 구도 줄은 그대로');
        assert(c.frame !== 'environmental' || p.includes(E.wide), id + '환경 컷은 삼분의 일');
        assert(!r.world || p.includes(r.world), id + '주변의 반응(world)');
        assert((!c.expr || !!rx) === !/^EXPRESSION: /m.test(p), id + '표정 줄은 사건 표정이 있을 때만(반응이 있으면 없음)');
      }
      if (c.expr && !rx) { assert(t.includes(TS.CASUAL.short.exprEvent) && tl.includes(E.expr.trim()) && !tl.includes('Show it mildly'), id + '표정은 분명하게(짧은 꼴 · 긴 꼴)'); }
      assert.equal(C.record(card, w, c).scene.axes.action_level, 'mostly active', id + '기록의 움직임 축(이 공방 지시문은 움직임 축을 싣지 않는다)');
      evPrompts++;
    } else if (c.evkind) {
      const kd = KD.find(k => k.key === c.evkind);
      assert(t.includes(TS.FREE_DESIGN.event.replace('{kind}', kd.en) + '\n' + TS.FREE_DESIGN.eventDistance + '\n') && t.indexOf('Event distance') < t.indexOf('\nPlace: …'), id + '자유 설계 칸의 사건 종류 주문 · 거리 줄(설계 줄 앞)');
      freePrompts++;
    } else assert(!/^EVENT — /m.test(t) && !t.includes(E.action) && !t.includes(E.actionClose) && !t.includes(E.gaze) && !t.includes(TS.CASUAL.short.exprEvent) && !t.includes('Event distance'), id + '사건 없는 컷엔 사건 줄이 없다');
  }
}
assert(evPrompts >= 6 && freePrompts >= 2, '지시문 본 사건 컷 ' + evPrompts + ' · 자유 설계 ' + freePrompts);   /* 자유 설계 칸 사건은 묶음에 한 칸(2026-12-03 — 전엔 둘이라 4) */
/* 코스프레 컷의 사건(2026-11-30) — 코스튬 줄(Outfit · 코스프레 OUTPUT · WARDROBE · CHARACTER 끝 · 짧은 꼴 코스튬 줄)은 사건을 뗀 같은 컷과 글자 하나까지 같고, 사건 줄이 붙는다.
   상황 컷의 순간 — 상황 줄(Outfit 줄의 상황 글)은 순간을 뗀 컷과 같고 Small moment 줄이 붙는다.
   낱말 수 — 이 공방 일상컷엔 낱말 상한이 없다(1150 · 1152 는 세계 그림). 짧은 꼴(기본 화풍)로 재어 적고, 표본 묶음의 가장 긴 일상컷(긴 줄 · 자유 설계 칸)을 넘지 않는지만 본다 */
let cosWords = 0, situWords = 0, maxWords = 0, freeWords = 0;
assert(TS.FREE_DESIGN.eventDistance.split(/\s+/).length <= 20, '자유 설계 칸 거리 줄은 스무 낱말까지(pkm 교훈)');
assert(!/\b(?:legs?|weight|feet|foot|stance|mid-step)\b/i.test(E.actionClose), '가까운 사건 ACTION 줄엔 다리 · 몸무게 · 발 말이 없다');
{
  const COS = Object.values(TS.CASUAL.cosplay || {}).filter(v => typeof v === 'string');
  for (const { card, w, c } of cosEvCuts) for (const st of [S, longS]) {
    const c0 = { ...c }; delete c0.event; delete c0.expr;
    const p1 = P.buildCasual(D, st, card.key, c, opts(w, st)), p0 = P.buildCasual(D, st, card.key, c0, opts(w, st)), id = `${card.key} ${w} ${c.n}번 코스프레 `;
    const keep = p0.split('\n').filter(l => /^Outfit: /.test(l) || COS.some(v => l.includes(v.slice(0, 60))));
    assert(keep.length >= 2 && keep.every(l => p1.split('\n').includes(l)), id + '코스튬 줄 그대로 — ' + keep.filter(l => !p1.split('\n').includes(l)));
    assert(/^EVENT — /m.test(p1) && !/^EVENT — /m.test(p0), id + '사건 줄');
    if (st === S) cosWords = Math.max(cosWords, p1.split(/\s+/).length);
  }
  for (const { card, w, c } of situMoCuts) for (const st of [S, longS]) {
    const c0 = { ...c }; delete c0.moment;
    const p1 = P.buildCasual(D, st, card.key, c, opts(w, st)), p0 = P.buildCasual(D, st, card.key, c0, opts(w, st)), o1 = p1.match(/^Outfit: .*$/m)[0], mo = tree2.moments.find(m => m.key === c.moment);
    assert(o1 === p0.match(/^Outfit: .*$/m)[0] && p1.includes('Small moment: ' + mo.en + '.') && !p0.includes('Small moment: '), `${card.key} ${w} ${c.n}번 상황 컷 순간 줄 — ` + c.moment);
    if (st === S) situWords = Math.max(situWords, p1.split(/\s+/).length);
  }
  /* 공방 안 자주 쓴 것(2026-12-03) — 세 번 넘는 것만 · 많은 차례 · 다섯까지, 줄은 Recent 바로 뒤 · 스물다섯 낱말까지(가장 긴 이름 다섯 — 자유 설계 칸 낱말도 이것으로 잰다), 사건 줄엔 「삼분의 일」 이 없다, 출발점은 도시 */
  const FDo = TS.FREE_DESIGN, wc = t => String(t).split(/\s+/).length, OFTEN_ALL = FDo.oftenMotifs.slice().sort((a, b) => wc(b.en) - wc(a.en)).slice(0, C.OFTEN_MAX).map(m => m.key);
  assert.deepEqual([...C.oftenMotifs(['a paper boat race', 'a relay with confetti', 'ring toss, a tiny boat', 'the boat race final', 'confetti again', 'tea'])], ['race', 'paper_boat'], '세 번 넘는 것만 · 많은 차례');
  assert.equal(C.oftenMotifs(Array(5).fill('race kite balloon lantern bubbles umbrella fireworks')).length, C.OFTEN_MAX, '다섯까지');
  assert(!/third of the frame|wide enough/.test(FDo.event) && /^Event distance: close .*or wide/.test(FDo.eventDistance) && /Start from her city — /.test(FDo.head), '거리는 거리 줄이 · 출발점은 도시');
  for (const { card, w, res } of samples) for (const c of res.cuts) { const n = C.record(card, w, c.evkind ? { ...c, often: OFTEN_ALL } : c).prompt.split(/\s+/).length; if (c.evkind) freeWords = Math.max(freeWords, n); else maxWords = Math.max(maxWords, n); }
  { const x = samples.flatMap(o => o.res.cuts.map(c => ({ o, c }))).find(z => z.c.evkind), p = C.record(x.o.card, x.o.w, { ...x.c, often: OFTEN_ALL }).prompt, l = (p.match(/^Used often lately in this atelier — .*$/m) || [''])[0];
    assert(l && wc(l) <= 25 && /^Recent scenes to avoid: .*\nUsed often lately/m.test(p) && !/^Used often lately/m.test(C.record(x.o.card, x.o.w, x.c).prompt), '자주 쓴 것 줄 — ' + l);
    var oftenWords = wc(l); }
  assert(cosWords && situWords && Math.max(cosWords, situWords) <= maxWords * 1.05, '코스프레 + 사건 ' + cosWords + ' · 상황 + 순간 ' + situWords + ' 낱말(표본 가장 긴 컷 ' + maxWords + ')');
}
/* 3d. 기질(2026-12-03, lib/temper.js — 네 공방 같은 사본 · pkm tests/casual-events.cjs 3d 를 도시 꼴로) — 계획기(temperCuts)가 컷마다 temper · reaction 을 적고 묶음 check 를 지난다(2. 계획기).
   반응이 있는 컷은 REACTION 한 줄(얼굴 지킴 끝말), 시선 · 표정 줄 없음, 사건 컷은 ACTION 뒤 몸만(손은 사건 줄 몫), 보통 컷은 반응이 맡은 손 줄이 빠진다.
   자유 설계 칸은 Temperament 한 줄. 사건 글의 기질 말 빼기는 끊긴 글을 남기지 않는다. 배역이 없거나 다른 기질이면 반응을 뗀 컷과 글자 그대로 */
let tmEv = 0, tmPlain = 0, tmFree = 0, tmCuts = 0;
{
  const L = TM.table().lines, HAND = { right: /^RIGHT HAND: /m, left: /^LEFT HAND: /m };
  for (const { card, w, res } of samples) {
    const cast = TM.castOf(card.key + '_' + w); assert(cast, card.key + '_' + w + ' 기질(data/temper-cast.json)');
    for (const c of res.cuts) {
      const id = `${card.key} ${w} ${c.n}번 기질 `;
      if (c.sfree) { if (TM.sameCast(c.temper, cast)) { for (const st of [S, longS]) assert(P.buildCasual(D, st, card.key, c, opts(w, st)).includes('\n' + TM.pairFor(c, card.key + '_' + w) + '\n') && TM.pairFor(c, card.key + '_' + w).startsWith('Temperament: '), id + '자유 설계 칸 Temperament 한 줄'); tmFree++; } continue; }
      const rx = RX(card, w, c); if (!rx) continue;
      tmCuts++;
      assert(c.temper && c.temper.base === cast.base && c.reaction.id && c.reaction.ko && c.reaction.en, id + '계획에 기질 · 반응');
      for (const st of [S, longS]) {
        const p = P.buildCasual(D, st, card.key, c, opts(w, st)), lines = p.match(/^REACTION: .*$/gm) || [];
        assert(lines.length === 1 && lines[0].endsWith(L.guard), id + 'REACTION 한 줄 · 얼굴 지킴\n' + p);
        assert(!/^GAZE: /m.test(p) && !/^EXPRESSION: /m.test(p) && !p.includes(TS.CASUAL.short.exprEvent), id + '시선 · 표정 줄(꼬리 포함)은 반응이 대신');
        if (c.event) {
          assert(!/\b(hands?|arms?|fists?|fingers?)\b/.test(lines[0].split(' ' + L.guard)[0]), id + '사건 반응은 몸만 — ' + lines[0]);
          assert(p.indexOf('REACTION: ') > p.indexOf(C.CLOSE_EVENT_FRAMES.includes(c.frame) ? E.actionClose : E.action), id + '반응은 ACTION 뒤(사건 시선 자리)');
        } else for (const sd of TM.dropSides(rx, c, false, T2.v2).drop) assert(!HAND[sd].test(p), id + sd + ' 손 줄은 반응이 맡는다');
      }
      if (c.event) tmEv++; else tmPlain++;
      /* 배역이 없거나 다른 기질 — 반응을 뗀 컷과 글자 그대로(표정은 계획이 고른 그대로) */
      const c0 = { ...c }; delete c0.temper; delete c0.reaction;
      const p0 = P.buildCasual(D, S, card.key, c0, opts(w));
      assert.equal(P.buildCasual(D, S, card.key, { ...c, temper: { base: cast.base === 'shy' ? 'bold' : 'shy', second: '' } }, opts(w)), p0, id + '다른 기질이면 반응 없음');
      const CAST = TM.castAll(); TM.use({ cast: {} }); const pn = P.buildCasual(D, S, card.key, c, opts(w)); TM.use({ cast: CAST });
      assert.equal(pn, p0, id + '배역이 없으면 반응 없음');
    }
  }
  assert(tmEv >= 1 && tmPlain >= 3 && tmFree >= 2, '기질 견본 — 사건 ' + tmEv + ' · 보통 ' + tmPlain + ' · 자유 설계 ' + tmFree);
  /* 기질 말 빼기 — 사건 · 틀 글이 끊기지 않는다(쉼표 · 줄표 · 접속사로 끝나거나 겹치지 않는다) */
  for (const [k, en] of EV.map(r => [r.key, r.en]).concat(TP.map(t => [t.key, t.en.replace(/\{her\}/g, 'her lantern')]))) { const x = TM.stripEvent(en); assert(x.split(' ').length >= 5 && !/(,\s*,|—\s*$|,\s*$|\bwith\s*[,.]|\b(?:and|into|a|an|the)\s*$|\binto (?:at|with|and)\b)/.test(x), '기질 말 빼기 ' + k + ' — ' + x); }
  assert.equal(TM.stripEvent('she yelps — she is blinking hard behind one raised hand, with a squeak'), 'she yelps', '빼기 견본');
  assert.equal(TM.stripEvent('she spins round in surprise, cheeks pink, with a startled grin'), 'she spins round', '빼기 견본 2');
  /* 기질 말 빼기 3판(2026-12-03 v2 다시 짓기 — 「응 고쳐주고」) — 사건 행(틀 풀이 포함) 모두를 보통 반응 · 눈 감은 반응 두 갈래로 빼고, ACTION 틀의 사건 표정 말도 빼 본다.
     기능어(and · is · she · the …)로 끝나거나, 접속사 뒤 구두점 · 겹친 쉼표 · 겹친 줄표 · 겹친 낱말이 원문보다 늘거나, 원문의 4할 아래로 줄면 안 된다 */
  {
    const FW = /\b(?:and|then|or|but|while|as|is|are|was|were|has|have|had|she|the|a|an|with|to|of|into|toward|towards|at|from|by|for|so|that|its|their)\s*$/i;
    const PUN = [/\b(?:and|then|or|but|while|as|with|she is|is)\s*[,;—.]/gi, /,\s*,/g, /\s,/g, / {2}/g, /—\s*—/g, /,\s*—|—\s*,/g, /^[\s,;—]/g, /[,;—]\s*$/g, /\b(\w+)\s+\1\b/gi];
    const cnt = (re, s) => (s.match(re) || []).length;
    const bad = (o, s) => (FW.test(s) && s.slice(-24) !== o.slice(-24) ? ['끝 ' + s.match(FW)[0].trim()] : []).concat(PUN.filter(re => cnt(re, s) > cnt(re, o)).map(re => re.source), s.length < 0.4 * o.length ? ['짧아짐'] : []);
    const MODES = [['보통', { en: 'she leans in' }], ['눈 감음', { en: 'her eyes half closed with bliss' }]];
    const ROWS3 = tree2.events.map(r => [r.key, r.en]).concat((tree2.event_templates || []).map(x => [x.key, String(x.en).replace(/\{her(?:_gift)?\}/g, 'her lantern')]));
    let n3 = 0;
    for (const [k, en] of ROWS3) for (const [m, rx] of MODES) { if (!en) continue; const s = TM.stripEvent(en, rx), d = bad(en, s); assert(!d.length, '기질 말 빼기 3판 ' + m + ' ' + k + ' [' + d.join(' · ') + '] — ' + s); n3++; }
    const acts = [...fs.readFileSync(path.join(__dirname, '../lib/prompt-spec.js'), 'utf8').matchAll(/"(ACTION: [^"]*Her face shows what the event makes her feel\.[^"]*)"/g)].map(x => x[1]);
    assert(acts.length >= 1, 'ACTION 틀(사건 표정 말)');
    for (const a of acts) { const s = TM.stripAction(a), d = bad(a, s); assert(!s.includes('Her face shows') && !d.length, '사건 표정 말 빼기 [' + d.join(' · ') + '] — ' + s); n3++; }
    const glow = 'the water has started to glow where she touched it — she is crouched at the edge, trailing her fingers through it and staring at the blue light spreading in rings';
    assert.equal(TM.stripEvent(glow, MODES[1][1]), 'the water has started to glow where she touched it — she is crouched at the edge, trailing her fingers through it', '눈 감음 — 「… and staring at」 통째로(끝 and 없음)');
    assert.equal(TM.stripEvent('someone has called out that her costume looks real — she has stopped mid-step and is glancing down at it, the corner of her mouth lifting', MODES[1][1]), 'someone has called out that her costume looks real — she has stopped mid-step', '눈 감음 — 「and is …」 통째로(끝 is 없음)');
    assert.equal(TM.stripEvent('the lantern has just flickered on — she is staring at the lantern', { en: 'her eyelids droop shut' }), 'the lantern has just flickered on', '눈 감음 — 응시 절 빼기');
    assert(/staring at/.test(TM.stripEvent('she is staring at the lantern', { en: 'her eyelids droop shut' })), '응시가 사건 글 거의 전부면 남긴다');
    assert(/all looking up at her/.test(TM.stripEvent('the pigeons have gathered round her feet, all looking up at her', MODES[1][1])), '둘레 것들(all · everyone)의 응시는 그대로');
    console.log('  기질 말 빼기 3판 — ' + n3 + '번(사건 ' + ROWS3.length + ' × 보통 · 눈 감음 + ACTION 틀 ' + acts.length + ') 끊김 0');
  }
  /* 반응 없는 사건 컷의 표정(3판 — pkm 핑복 11번) — 그 사건 줄 exprs 안에서 고르거나 비운다(앞 반응이 남긴 표정 그대로 두지 않는다) */
  {
    const ev3 = tree2.events.filter(r => (r.exprs || []).length >= 2).slice(0, 16), cuts3 = ev3.map((r, i) => ({ n: i + 1, event: r.key, expr: '__old' }));
    TM.assignCuts({ cast: { base: 'cheerful', second: '' }, cuts: cuts3, seed: 'ev-expr-3', tree2, eventRowOf: k => ev3.find(r => r.key === k) || null });
    const bare = cuts3.filter(x => !x.reaction);
    assert(bare.length >= 2 && bare.every(x => x.expr === '' || ev3.find(r => r.key === x.event).exprs.includes(x.expr)), '반응 없는 사건 컷 표정은 사건 줄 exprs 안 — ' + JSON.stringify(bare.map(x => [x.event, x.expr])));
  }
}
/* 덮는 옷(표 winter_wear.covered, 2026-12-29) — 산타 롬퍼 · 북극곰 점프수트 · 긴소매 수영복에 「가장 드러난 판」 글 · 상황 노출이 안 붙고, 다른 옷은 그대로 */
const covered = (tree2.winter_wear || {}).covered || {};
{
  assert(Object.keys(covered).length >= 16 && Object.values(covered).every(v => ['low', 'moderate'].includes(v)), '덮는 옷 표');
  const { card, w, res } = samples[0], base = res.cuts.find(c => c.frame === 'full_body' && !C.isCosplay(c) && !c.sfree && !c.ofree);
  let seen = 0;
  for (const k of Object.keys(covered).concat('santa_party')) {
    const it = tree.outfits.flatMap(f => f.items.map(i => [f.key, i])).find(x => x[1].key === k); assert(it, '덮는 옷이 옷 표에 없다 ' + k);
    const c = { ...base, ofam: it[0], item: k, place: it[0] === 'swimwear' ? 'water_infinity' : 'home_living' }; for (const x of ['event', 'evkind', 'temper', 'reaction', 'placeParts', 'vary', 'staging', 'ostyle', 'moment']) delete c[x];
    const t = P.buildCasual(D, S, card.key, c, opts(w)); if (!t.includes(it[1].en.split(',')[0])) continue;   /* 그 자리에 안 맞아 빠진 옷 */
    assert.equal(/most revealing version/.test(t), !covered[k], k + (covered[k] ? ' — 덮는 옷에 드러난 판 글' : ' — 보통 옷의 노출 글은 그대로')); seen++;
  }
  assert(seen >= 10, '덮는 옷을 글로 본 수 ' + seen);
}
/* 사건이 없는 컷은 사건을 넣기 전 조립기(a21ec4d)와 같은 글 — 짧은 꼴 · 긴 꼴, 사건 칸을 뗀 사건 컷 · 사건 종류를 뗀 자유 설계 칸까지 */
let same = 0;
/* 자유 설계 칸의 출발점(2026-12-03 — 「그 사람」 → 「그 도시」)은 옛 조립기와 견줄 때 옛 글로 되돌려 본다 — 나머지는 글자 그대로 */
/* 2026-12-03 누운 자세 다리 글(LEGS) · 배경 사람은 어른 · 아이 자리 빈 곳(People) — 옛 조립기에 없다: 두 쪽에서 그 줄 · 말을 빼고 견준다. 놀이터(덮인 옷 줄 — 데니어도 뺀다)는 건너뛴다 */
const since1203 = t => t.split(', any background people adults').join('').split('a few adult background people').join('a few background people').split('\n').filter(l => !/^(LEGS|People): /.test(l)).join('\n');
const cityStart = t => t.split('Start from her city — its food, festivals, transport, landmarks, weather and neighbourhood life — and her own traits, and show').join('Start from who she is — her legend, traits and personality — and show');
{
  let old = null;
  try { old = load(LIBS.map(f => [f, cp.execFileSync('git', ['show', 'a21ec4d:' + f], { cwd: R, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] })])).AtelierPrompt; } catch (e) { old = null; }
  const col1214 = t => t.replace(/ — in [^;\n]*; the outfit colour reads/g, ' — in <colour>; the outfit colour reads');   /* 옷 색 묶음 글 · 구체 색(2026-12-14 1b)은 옛 조립기와 다르다 — 색 구절만 빼고 견준다 */
  if (!old) console.log('  (건너뜀) 저장소 내력에 a21ec4d 가 없어 옛 조립기와 견주지 못했다');
  else for (const { card, w, res } of samples) for (const c0 of res.cuts) {
    if (!['full_body', 'environmental'].includes(c0.frame)) continue;   /* 발이 안 보이는 컷은 2026-12-15 글이 바뀌었다(짧은 꼴 CROP 줄 · 신발 조각 · 팔꿈치) */
    if (C.isCosplay(c0)) continue;   /* 코스프레 컷은 2026-12-01 글이 바뀌었다(애니 · 만화 · 상징 소품 줄 · 수위 낮춤 — tests/casual-cosplay.cjs 가 본다) */
    const c = { ...c0 }; delete c.event; delete c.evkind; delete c.temper; delete c.reaction; delete c.wcol; delete c.wdet;   /* 기질(2026-12-03)도 옛 조립기에 없다 — 기질 없는 컷은 글자 그대로(3d) · 세계컷 색 · 디테일(2026-12-11)도 — 깃발 없는 글은 tests/casual-plan.cjs 가 본다 */
    delete c.shade;   /* 구체 색(2026-12-14 1b — shade 70)도 옛 조립기에 없다 */
    delete c.staging; delete c.placeParts; delete c.vary; delete c.varyLoose;   /* 방향형 컷 · 장소 조각(2026-12-19 일상컷 반복 줄이기)도 옛 조립기에 없다 — 칸 없는 글은 tests/casual-plan.cjs 가 본다 */
    if (c.ostyle) { c.ostyle = { ...c.ostyle }; delete c.ostyle.pattern; delete c.ostyle.placement; if (/^w_/.test(c.ostyle.material || '')) delete c.ostyle.material; }   /* + 배색 위치 · 세계 원단(2026-12-14) */ if (['metallic', 'neon', 'dusty', 'deep', 'twotone', 'tonal', 'pop', 'block'].includes(c.color)) { delete c.color; delete c.shade; }   /* 무늬 · 새 색 묶음(2026-11-29 · 여러 색 2026-12-07)은 옛 조립기에 없다 — 빼고 견준다 */
    if (covered[c.item]) continue;   /* 덮는 옷(2026-12-29)은 노출 문구를 일부러 낮췄다 — 아래에서 따로 본다 */
    if (/^Coverage: /m.test(P.buildCasual(D, S, card.key, c, opts(w, S)))) continue;
    for (const st of [S, longS]) { assert.equal(col1214(since1203(cityStart(P.buildCasual(D, st, card.key, c, opts(w, st))))), col1214(since1203(old.buildCasual(D, st, card.key, c, opts(w, st)))), `${card.key} ${w} ${c.n}번 사건 없는 글이 옛 조립기와 다르다`); same++; }
    if (!c0.event && !c0.evkind) { const r1 = P.casualRecord(D, S, card.key, c, opts(w), c.n), r0 = old.casualRecord(D, S, card.key, c, opts(w), c.n); delete r1.date; delete r0.date; r1.prompt = col1214(since1203(r1.prompt)); r0.prompt = col1214(since1203(r0.prompt)); assert.equal(cityStart(JSON.stringify(r1)), JSON.stringify(r0), '기록도 같다'); }
  }
}
assert(FREE_EV.ofree && FREE_EV.gfree && FREE_EV.checked, '사건 종류 칸은 옷 자유 · 갈래 자유 둘 다 — ' + JSON.stringify(FREE_EV));
console.log('  기질 — 반응 컷 ' + tmCuts + '(사건 ' + tmEv + ' · 보통 ' + tmPlain + ') · 자유 설계 Temperament ' + tmFree);
/* 3e. 사건 몸 · 기질 반응(2026-12-07 — 타이베이 판타지 2판 검수: 5번 「미끄러지며 문틀을 잡는」 사건에 앉아 기대기 자세 · 「안 움직이고 고개만」 반응, 4번 「쪼그려 손 내밂」 사건에 바닥 앉기).
   계획기는 사건 컷의 자세를 사건 몸 갈래로 맞추고(poseBy · eventPose) 지시문에 안 실리는 손 · 다리 · 시선 칸을 비운다. 몸을 쓰는 사건엔 「안 움직임」 반응 행을 안 고른다.
   사건 컷 REACTION 줄은 사건 동작을 멈추지 않는다는 틀(lines.reaction_event) */
let poseN = 0;
{
  const E = C2.eventRowOf;
  for (const { res } of samples) for (const c of res.cuts.filter(x => x.event && !x.sfree)) {
    poseN++;
    assert.equal(c.poseBy, 'event', c.n + '번 사건 컷 poseBy');
    for (const k of Object.keys(C2.EVENT_BODY_OFF)) assert(!c[k], c.n + '번 사건 컷 ' + k + ' 칸은 비운다(지시문에 안 실린다)');
    const fam = C2.eventPose(E(T2, c.event));
    assert.equal(c.eventPose || '', fam, c.n + '번 eventPose');
    if (c.reaction && c.reaction.id) {
      const row = TM.rowById(String(c.reaction.id).split('+')[0]), tags = TM.cutTags(c, { tree2: T2.v2, eventRow: E(T2, c.event), situation: 'event' });
      assert(!(tags.includes('busy') && TM.stillRow(row)), c.n + '번 몸을 쓰는 사건에 「안 움직임」 반응 ' + row.id);
    }
  }
  assert(poseN >= 5, '사건 컷 견본 ' + poseN);
  const base = samples.map(x => x.res.cuts.find(c => c.event && !c.sfree)).find(Boolean);
  for (const [ev, from, fams] of [['mop_skid', 'sit_lean', ['stand', 'walk']], ['stray_follow', 'sit_floor', ['squat', 'half_kneel']]]) {
    assert.equal(C2.eventPose(E(T2, ev)), ev === 'mop_skid' ? 'move' : 'crouch', ev + ' 몸 갈래');
    const c = { ...base, event: ev, posture: from, right: 'prop', left: 'prop', use: 'cup_wrap', gaze: 'camera' };
    C.reposeEvents([c]);
    assert.equal(c.poseBy, 'event'); assert(!c.right && !c.left && !c.use && !c.gaze, ev + ' 손 · 소품 · 시선 칸 비움');
    const po = (T2.v2.postures || []).find(x => x.key === c.posture);
    assert(c.posture === from ? false : (fams.includes(c.posture) || (po && fams.includes(po.family))), ev + ' 자세 ' + from + ' → ' + c.posture);
  }
  const still = TM.rowById('aloof.ev.mishap');
  assert(TM.stillRow(still) && !TM.fits(still, ['stand', 'upright', 'event', 'busy']) && TM.fits(TM.rowById('aloof.face.1'), ['stand', 'upright', 'event', 'busy']), '「안 움직임」 행은 몸 쓰는 사건에 안 맞고 얼굴 행은 맞다');
  const L = TM.table().lines, rl = TM.reactionLine(TM.compose('aloof.face.1'), TM.dropSides(TM.compose('aloof.face.1'), {}, true));
  assert(rl.startsWith('REACTION: ') && rl.includes('never stops or replaces it') && rl.endsWith(L.guard), '사건 컷 REACTION 틀 — ' + rl);
  assert(!TM.reactionLine(TM.compose('aloof.face.1'), TM.dropSides(TM.compose('aloof.face.1'), {}, false)).includes('never stops'), '보통 컷은 그대로');
}
console.log('PASS 일상컷 사건: 사건 ' + EV.length + '개(도시 사건 ' + EV.filter(r => r.types).length + ' — 도시 ' + CITIES.length + '곳 둘 이상) · 틀 ' + TP.length + ' · 종류 ' + kinds.length + ' · 묶음 ' + totals.length + '(장면 컷 사건 ' + planned.join('') + ' · 모두 ' + totals.join('') +
  ' · 도시 ' + typeN + ' · 틀 ' + tplN + ' · 갈래 ' + ofN + ') · 옷 특징 사건 ' + tagEvN + '/' + tagCutN + ' · 거리 섞임 ' + mixN + '/' + multiN + ' · 가까운 사건 ' + closeN + ' · 코스프레 컷 사건 ' + cosEvN + '/' + cosN + ' · 상황 컷 순간 ' + situMoN + '/' + situN + ' · 틀린 칸 잡기 · 쓴 횟수 · 지시문(사건 컷 ' + evPrompts + ' · 자유 설계 ' + freePrompts + ' · 낱말 코스프레 + 사건 ' + cosWords + ' · 상황 + 순간 ' + situWords + ' · 자유 설계 칸 ' + freeWords + ' / 가장 긴 장면 컷 ' + maxWords + ' · 자주 쓴 것 줄 ' + oftenWords + ' / 25 · 자유 설계 칸 사건 옷 자유 ' + FREE_EV.ofree + ' · 갈래 자유 ' + FREE_EV.gfree + ') · 사건 없는 글 = 옛 조립기 ' + same + '장');
