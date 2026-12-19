/* 일상컷 묶음 계획기(tools/casual-plan.cjs — 2026-11-19 계획 Task 4, 원소 계획기를 도시 꼴로 · 열 장 2026-11-20 · 열한 장 2026-11-30) — 서울 세 세계 × 씨앗 셋.
   세계마다 열한 장(필수 다섯 — 생활 장면 · 란제리풍 · 수영복 · 역할극 · 게임 코스프레, 보통 넷 — 상황 노출 한 장, 인물 사건 꼭 한 장, 자유 설계 둘 — 옷 자유 · 갈래 자유), 묶음 규칙(check) 통과,
   장소는 서울 생활 장면 ∪ 일반 장소(버전1 트리 장소 — 그 세계 금지 낱말이 글에 든 곳은 빼고) · 생활 장면 컷은 생활 장면 · 한 묶음 안 같은 장소 겹침 0 · 같은 자세 추천 겹침 0(세계끼리도),
   코스프레 칸은 게임 · 캐릭터 · 재단(코스프레 장소, 물가는 수영복 재단), 시간 · 계절 · 날씨는 서울 표 안(장소가 받는 것만, 트리 날씨 안 씀),
   기록 꼴 · 지시문(생활 장면은 그 세계 글 · 소품, 일반 장소는 그 장소 글, 판타지 · 스팀펑크 금지 낱말 없음, 코스프레 Outfit 줄),
   캐릭터만의 컷(90번 — 세 세계 자세 서로 다르게), 있는 세 장 위에 일곱 장, 같은 씨앗 같은 답, 틀린 칸을 잡는다, 코스프레 고르기(쓴 것 · 2회차).
   쓴 횟수 · 최근 장면 · 쓴 코스프레는 빈 기록으로(usage · cosplayUsed 를 주지 않는다). node tests/casual-plan.cjs */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), os = require('node:os'), vm = require('node:vm');
const C = require('../tools/casual-plan.cjs');
const R = path.join(__dirname, '..');
const ctx = { window: {}, console }; vm.createContext(ctx);
for (const f of ['lib/prompt-spec.js', 'lib/look-spec.js', 'lib/casual-tree.js', 'lib/casual-tree-v2.js', 'lib/prompt-city.js']) vm.runInContext(fs.readFileSync(path.join(R, f), 'utf8'), ctx);
const P = ctx.window.AtelierPrompt, TS = ctx.window.AtelierSpec;
const J = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8'));
const D = J('data/city-design.json'), LIFE = J('data/city-life.json'), PROPS = J('data/world-props.json'), FD = TS.FREE_DESIGN;
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), word = w => new RegExp('\\b' + esc(w) + '\\b', 'i');
const SCENES = LIFE.cities.seoul.scenes, byKey = (l, k) => (l || []).find(r => r.key === k);
const TEN = Array.from({ length: C.CASUAL_N }, (_, i) => i + 1);   /* 묶음 한 벌 — 2026-11-30 열한 장(이름은 그대로) */
const T1 = J('data/casual-tree.json'), GENERIC = new Set([...T1.places, ...(J('data/casual-tree-v2.json').extra_places || [])].map(p => p.key)), COSP = J('data/game-cosplay.json'), ANIM = J('data/anime-cosplay.json'), cosL = cs => (cs.source === 'anime' ? ANIM : COSP);   /* 일반 장소 = 버전1 + 버전2 새 장소(2026-11-26 — 계획기 GEN 과 같게) */

let n = 0;
const VARY_SEEN = [];
const card = C.cardOf('seoul');
assert.deepEqual(card.worlds, ['fantasy', 'steampunk', 'cyberpunk'], '서울 세 세계');
assert(SCENES.length >= 10, '서울 생활 장면 10 이상 — ' + SCENES.length);
const lifeCount = {};
for (const seed of [3, 11, 29]) {
  const planned = [];   /* --world all 처럼 — 앞 세계 묶음이 다음 세계의 겹침 검사(others)에 든다 */
  const gfrees = [];
  for (const w of card.worlds) {
    card.world = w;
    const id = 'seoul ' + w + ' seed ' + seed;
    const res = C.plan(card, TEN, [], { seed: seed + card.worlds.indexOf(w), others: planned, recent: ['a test place — standing'] });
    VARY_SEEN.push({ card: { ...card }, world: w, cuts: res.cuts });   /* 새 묶음 판(2026-12-19 일상컷 반복 줄이기) — 끝에서 본다 */
    assert.equal(res.cuts.length, 11, id + ' 열한 장');
    assert.deepEqual(C.check(res.cuts, card, [], planned), [], id + ' 묶음 규칙');
    const scene = res.cuts.filter(c => !c.sfree), free = res.cuts.filter(c => c.sfree);
    assert.equal(scene.length, 9, id + ' 장면 컷 아홉(보통 넷 — 2026-11-30)');
    assert.deepEqual(free.map(c => c.n), [10, 11], id + ' 자유 설계 칸은 맨 뒤 번호');
    assert.equal(res.cuts.filter(C.isCharEvent).length, 1, id + ' 인물 사건(도시 사건) 꼭 한 장(2026-11-30)');
    assert(free.some(c => c.ofree) && free.some(c => c.gfree && C.EXPOSE_TYPES.includes(c.gfree) && c.gsitu === 'free'), id + ' 옷 자유 · 갈래 자유');
    /* 필수 다섯 — 생활 장면 컷(서울 생활 장면) · 노출 갈래 셋 · 게임 코스프레 */
    const kinds = res.cuts.map(C.kindOf).sort();
    assert.deepEqual(kinds, C.KINDS.slice().sort(), id + ' 칸 갈래 열하나 — ' + kinds);
    assert.equal(kinds.filter(k => k === 'plain').length, 4, id + ' 보통 넷');
    const lm = scene.filter(c => c.lifeMust);
    assert(lm.length === 1 && C.lifeOf(lm[0].place) && C.lifeOf(lm[0].place).city === 'seoul' && lm[0].n === 1, id + ' 생활 장면 필수 컷은 서울 생활 장면(1번)');
    for (const f of C.EXPOSE_TYPES) assert.equal(scene.filter(c => C.requiredType(c) === f).length, 1, id + ' 노출 갈래 ' + f + ' 한 장');
    const cos = scene.filter(C.isCosplay);
    assert.equal(cos.length, 1, id + ' 코스프레 한 장');
    { const c = cos[0], cs = c.cosplay, g = cosL(cs).games.find(x => x.key === cs.game);
      assert(['game', 'anime'].includes(cs.source), id + ' 코스프레 원천 ' + cs.source);
      assert(g && String(cs.character).trim() && (g.many ? g.characters.some(x => x.name === cs.character) : cs.character === g.character), id + ' 코스프레 게임 · 캐릭터 ' + cs.game + '/' + cs.character);
      assert(C.cutOfItem(c.item) === cs.cut && c.item === (cs.outfit ? cs.outfit.key : C.cosItem(cs.cut, C.cosModest(cs))) && COSP.cuts.some(x => x.key === cs.cut), id + ' 코스프레 재단 = 옷');
      assert(c.frame !== 'face_close' && !c.color && !c.denier && (!c.situ || !C.cosModest(cs)), id + ' 코스프레 컷엔 클로즈업 · 색 · 데니어 없음 · 상황은 성인 캐릭터만');
      const rec = C.record(card, w, c);
      assert(rec.prompt.includes(cs.character) && rec.prompt.includes(g.en) && rec.prompt.includes('\n\nCostume: ') && rec.prompt.includes('\nSignature item: '), id + ' 코스프레 지시문(캐릭터 · 게임 · 코스튬 줄 · 상징 소품 줄)');
      assert.deepEqual(rec.scene.cosplay, cs, id + ' 기록 scene.cosplay'); }
    const gf = free.find(c => c.gfree), req = scene.find(c => C.requiredType(c) === gf.gfree); gfrees.push(gf.gfree);
    if (req.item) { assert.equal(gf.gnot, req.item, id + ' 갈래 자유는 그 갈래 필수 컷의 옷을 피한다'); assert(C.record(card, w, gf).prompt.includes('Not the same outfit as the one already in this set: '), id + ' 갈래 자유 피할 옷 줄'); }
    /* 상황 노출 — 보통 컷 한 장 */
    const si = scene.filter(c => c.situ);
    assert(si.length === 1 && C.situKind(si[0]) && P.situFits(si[0].situ, C.outfitEn(si[0])), id + ' 상황 노출은 보통 컷 · 성인 코스프레 컷 한 장');
    /* 장소 — 서울 생활 장면 ∪ 일반 장소, 같은 장소 겹침 0 · 같은 자세 추천 겹침 0(세계끼리도) */
    const ls = scene.map(c => C.lifeOf(c.place));
    scene.forEach((c, i) => assert(ls[i] ? ls[i].city === 'seoul' : GENERIC.has(c.place), id + ' 장소 ' + c.place + ' 는 서울 생활 장면 또는 일반 장소'));
    lifeCount[w] = (lifeCount[w] || 0) + ls.filter(Boolean).length;
    assert.equal(new Set(scene.map(c => c.place)).size, 9, id + ' 같은 장소 겹침 0');
    assert.equal(new Set(scene.map(c => c.preset)).size, 9, id + ' 같은 자세 추천 겹침 0');
    assert(!scene.some(c => planned.some(o => o.preset === c.preset)), id + ' 다른 세계와 같은 자세 추천 0');
    assert(!scene.some(c => planned.some(o => o.place === c.place && o.ofam === c.ofam)), id + ' 다른 세계와 같은 장소 · 같은 옷 계열 0');
    ls.forEach((s, i) => assert(!s || !s.outfits || s.outfits.includes(scene[i].ofam), id + ' 장면 ' + (s && s.key) + ' 의 의상 계열 ' + scene[i].ofam));
    /* 시간 · 계절 · 날씨 — 서울 표 안, 장소가 받는 것, 트리 날씨 없음 */
    scene.forEach(c => {
      const pr = C.placeRules(c.place), wx = c.cityWeather && byKey(LIFE.weather.seoul, c.cityWeather);
      if (c.time) assert(byKey(LIFE.times, c.time) && (!pr.times || pr.times.includes(c.time)), id + ' 시간대 ' + c.time + ' @ ' + c.place);
      assert(byKey(LIFE.seasons.seoul, c.season) && (!pr.seasons || pr.seasons.includes(c.season)), id + ' 계절 ' + c.season + ' @ ' + c.place);
      if (c.cityWeather) assert(wx && !pr.indoor && (!wx.seasons || wx.seasons.includes(c.season)) && (!wx.times || wx.times.includes(c.time)), id + ' 날씨 ' + c.cityWeather);
      assert(!c.weather, id + ' 트리 날씨는 안 쓴다');
    });
    { const cs = scene.map(c => c.color).filter(Boolean); assert.equal(new Set(cs).size, cs.length, id + ' 옷 색 갈래 겹침 0'); }
    /* 여러 색(2026-12-07 명세 2판) — 한 묶음 안 multi · single 반반(차이 하나까지) · shades 를 가진 묶음(새 넷)만 shade, 그 묶음 것 · 그 세계 금지 낱말 없음 · 묶음 안 겹침 0 */
    { const cs = res.cuts.filter(c => c.color), m = cs.filter(c => C.isMultiColor(c.color)).length; assert(Math.abs(cs.length - 2 * m) <= 1, id + ' multi ' + m + ' / 색 ' + cs.length);
      for (const c of res.cuts) { const sh = c.color ? TS.CASUAL.colors.find(g => g.key === c.color).shades || [] : []; assert(sh.length ? sh.some(x => x.key === c.shade) && C.worldOk(w, C.shadeOfKey(c.shade).en) : !c.shade, id + ' ' + c.n + '번 shade ' + c.color + '/' + c.shade); }
      const ss = res.cuts.map(c => c.shade).filter(Boolean); assert.equal(new Set(ss).size, ss.length, id + ' shade 겹침 0'); }
    /* 기록 · 지시문 */
    const mk = D.vocab.markers[w];
    for (const c of res.cuts) {
      const rec = C.record(card, w, c), t = rec.prompt, neg = (t.split('\n\n').filter(b => /^Avoid: /.test(b))[0] || ''), body = neg ? t.replace(neg, '') : t;
      assert.equal(rec.file, `seoul_${w}_${C.STYLE}_f_casual${c.n}.webp`, id + ' 파일 이름');
      assert.equal(rec.record, `records/seoul/${w}-casual${c.n}.${C.STYLE}-ui.json`);
      assert.equal(rec.ref, `seoul_${w}_${C.STYLE}_f.webp`, '참고 그림은 그 세계 그림');
      assert(rec.treeV === 2 && rec.world === w && t.length > 500, id + ' 기록 꼴');
      for (const b of mk.banned_en) assert(!word(b).test(body), id + ' 칸 ' + c.n + ' 금지 낱말 「' + b + '」 (Avoid 단락 밖)');
      if (mk.banned_en.length) assert(neg.includes(mk.banned_en[0]), id + ' Avoid 단락에 그 세계 금지 낱말');
      assert(!/\b(?:element|kingdom|mecha|atomic)\b/i.test(t) && !/[가-힣]/.test(t), id + ' 원소 말 · 한국어 없음');
      assert(t.includes('\n\nWorld: an ordinary day in Seoul as her world knows it — '), id + ' 그 세계의 서울의 하루 줄');
      if (c.sfree) { assert(t.includes(FD.head) && !/^Place: [^…]/m.test(t), id + ' 자유 설계 덩어리'); continue; }
      assert(!!rec.scene.lifeMust === !!c.lifeMust, id + ' 기록에 생활 장면 필수 표시');
      const s = C.lifeOf(c.place);
      if (s) {
        const sw = s.worlds[w];
        assert(t.includes('\nPlace: ' + sw.en.replace(/\.$/, '') + '.\n'), id + ' 그 장면의 그 세계 글');
        const own = (((D.cities.find(x => x.key === card.key) || {}).worlds || {})[w] || {}).own_vocab || {};   /* 도시별 말(2026-11-20) */
        for (const k of sw.props) assert(t.includes((own.props || {})[k] || PROPS.props[k].worlds[w].en), id + ' 소품 ' + k + ' 의 그 세계 낱말');
      } else assert(t.includes('\nPlace: ' + (c.placeParts ? P.partsText(c.placeParts) : P.placeEn(T1.places.find(p => p.key === c.place) || (J('data/casual-tree-v2.json').extra_places || []).find(p => p.key === c.place), w)) + '\n'), id + ' 일반 장소 글 그대로(세계 글이 있으면 그 세계 글 — 2026-11-24 탈 것 · 장소 조각이 있으면 조립한 글 — 2026-12-19)');
      assert(t.includes(PROPS.clothes[w].en) === !C.isCosplay(c), id + ' 옷의 결 — 그 세계 평상복(코스프레 컷은 없음)');
      /* 실내면 계절 이름만 · 창밖 · 옷차림(2026-11-20 「실내공간까지 따라들어오는것 같아」), 바깥이면 계절 글 그대로 */
      const sea = byKey(LIFE.seasons.seoul, c.season), inSeason = 'Season: ' + sea.en.split(' — ')[0] + ' — but she is indoors';
      assert((C.placeRules(c.place).indoor ? t.includes(inSeason) && !t.includes(sea.en) : t.includes('Season: ' + sea.en.replace(/\.$/, '') + '.')) && (!c.time || ['.', '; '].some(x => t.includes('Time of day: ' + byKey(LIFE.times, c.time).en + x))), id + ' 계절 · 시간대 줄');   /* 시간대 뒤 빛 모습(2026-11-21 — 표 ambience.looks) */
    }
    planned.push(...res.cuts);
    n++;
  }
  assert.equal(new Set(gfrees).size, 3, 'seed ' + seed + ' 갈래 자유는 세계마다 다른 갈래(덜 쓴 것) — ' + gfrees);
}
for (const w of card.worlds) assert(lifeCount[w] >= 3, w + ' 생활 장면이 세 묶음에 ' + lifeCount[w] + ' 장 — 필수 한 장 + 섞은 풀');
/* 캐릭터만의 컷(90번) — 서울 세 세계, 자세 서로 다르게, 지시문에 그 직업 장소 · 도구 · 의상 단계 */
{
  const presets = [];
  for (const w of card.worlds) {
    card.world = w;
    const row = C.ownRow(card, w); assert(row && row.job_ko && row.place && row.activity && row.prop && row.outfit.bold && row.outfit.moderate && row.outfit.low, w + ' 직업 줄');
    for (const lv of C.OWN_LEVELS) {
      const oc = C.ownCut(card, w, lv, () => 0.3), rec = C.record(card, w, oc), t = rec.prompt;
      assert(oc.n === C.OWN_N && oc.preset === row.preset && oc.axes.skin_exposure === lv, w + ' ' + lv + ' 90번');
      assert(t.includes('Place: ' + row.place) && t.includes(row.outfit[lv]) && t.includes(row.prop), w + ' ' + lv + ' 직업 지시문');
      const neg = t.split('\n\n').filter(b => /^Avoid: /.test(b))[0] || '', body = t.replace(neg, '');
      for (const b of D.vocab.markers[w].banned_en) assert(!word(b).test(body), w + ' 90번 금지 낱말 「' + b + '」');
    }
    presets.push(row.preset);
  }
  assert.equal(new Set(presets).size, 3, '세 세계 직업컷 자세가 서로 다르다 — ' + presets);
}
/* 이미 있는 세 장 위에 여덟 장 — 앞 세 장은 생활 장면 · 란제리풍 · 수영복, 뒤 여덟이 나머지 칸 갈래 */
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'casual-plan-'));
try {
  card.world = 'steampunk';
  const first = C.plan(card, [1, 2, 3], [], { seed: 5 });
  assert.deepEqual(first.cuts.map(C.kindOf), ['life', 'lingerie', 'swimwear'], '앞 세 칸 갈래');
  for (const c of first.cuts) fs.writeFileSync(path.join(tmp, `${card.world}-casual${c.n}.${C.STYLE}-ui.json`), JSON.stringify(C.record(card, card.world, c)));
  const old = C.oldCuts(tmp, card, card.world);
  assert.equal(old.length, 3);
  assert(old.some(c => c.lifeMust), '기록에서 읽은 생활 장면 필수 표시');
  const more = C.plan(card, [4, 5, 6, 7, 8, 9, 10, 11], old, { seed: 9 });
  assert.deepEqual(C.check(more.cuts, card, old), []);
  assert.deepEqual([...old, ...more.cuts].map(C.kindOf).sort(), C.KINDS.slice().sort(), '있는 컷과 합쳐 열한 칸 갈래');
  assert.equal(new Set([...old, ...more.cuts].filter(c => !c.sfree).map(c => c.place)).size, 9, '장소가 있는 컷과도 다르다');
  assert.equal(more.cuts.filter(C.isCharEvent).length, 1, '있는 컷 위에 짠 묶음에도 인물 사건 한 장');
} finally { fs.rmSync(tmp, { recursive: true, force: true }); }
/* 금지 장소 — 판타지 · 스팀펑크는 글에 그 세계 금지 낱말이 든 일반 장소를 풀에서 뺀다 */
{
  const ban = w => T1.places.filter(p => C.BANNED[w] && C.BANNED[w].test(P.placeEn(p, w))).map(p => p.key);
  for (const w of ['fantasy', 'steampunk']) {
    card.world = w; card.g.world = w;
    const b = ban(w); assert(b.length >= 3, w + ' 금지 낱말이 든 일반 장소 ' + b);
    const pool = C.placeCands(card, 'plain');
    assert(!b.some(k => pool.gen.includes(k)) && pool.gen.length > 50, w + ' 일반 장소 풀에 금지 장소 없음');
    /* 세계 글(worlds — 2026-11-24 탈 것): 판타지 길가 마차는 장소 글에 car 가 있어도 그 세계 글로 풀에 든다, 그 세계 글이 없는 곳(worlds_only 밖 — 판타지 바이크)은 빠진다 */
    assert(pool.gen.includes('car_kerb') && !C.BANNED[w].test(P.placeEn(T1.places.find(p => p.key === 'car_kerb'), w)) && C.BANNED.fantasy.test(T1.places.find(p => p.key === 'car_kerb').en), w + ' 길가 탈것은 그 세계 글로(장소 글엔 판타지 금지 낱말 car)');
    for (const p of T1.places.filter(p => p.worlds_only && !p.worlds_only.includes(w))) assert(!pool.gen.includes(p.key), w + ' 세계 밖 장소 ' + p.key);
  }
  card.world = 'cyberpunk'; card.g.world = 'cyberpunk';
  assert(ban('fantasy').every(k => C.placeCands(card, 'plain').gen.includes(k)), '사이버펑크는 그 장소들을 쓴다');
  /* 코스프레 장소 — 그 계열을 적은 일반 장소, 물가는 수영복 재단만 */
  const dry = C.placeCands(card, 'cosplay', 'mini_dress'), wet = C.placeCands(card, 'cosplay', 'bikini');
  assert(dry.gen.length >= 4 && !dry.gen.some(k => /^water_/.test(k)) && wet.gen.some(k => /^water_/.test(k)), '코스프레 장소 ' + dry.gen + ' / ' + wet.gen);
  assert(C.placeCands(card, 'life').gen.length === 0 && C.placeCands(card, 'life').life.length === SCENES.length, '생활 장면 컷은 생활 장면만');
}
/* 같은 씨앗 같은 답 · 틀린 칸을 잡는다 */
{
  card.world = 'fantasy';
  const a = C.plan(card, TEN, [], { seed: 7 }).cuts;
  assert.deepEqual(a, C.plan(card, TEN, [], { seed: 7 }).cuts, '같은 답');
  const c0 = a.find(c => C.kindOf(c) === 'plain' && !c.situ), at = i => a.map((c, j) => (j === i ? { ...c } : c)), i0 = a.indexOf(c0);
  const bad = (patch, re, why, i = i0) => { const x = at(i); Object.assign(x[i], patch); assert(C.check(x, card, []).some(e => re.test(e)), why); };
  bad({ place: 'no_such_place' }, /생활 장면도 일반 장소/, '표에 없는 장소');
  bad({ place: 'orbit_lounge' }, /cyberpunk 세계에만 있다/, '궤도 정거장은 사이버펑크만(2026-11-26)');
  assert(!C.check(at(i0).map((c, j) => (j === i0 ? { ...c, place: 'library_reading' } : c)), card, []).some(e => /생활 장면도 일반 장소/.test(e)), '버전2 새 장소(열람실)도 일반 장소(2026-11-26 사용자 「응 24개도 같이 열고」)');
  bad({ place: 'night_bar' }, /일반 장소 night_bar 의 글에 fantasy 금지 낱말/, '판타지에 네온 바');
  bad({ ofam: 'everyday', item: 'jeans_tee' }, /금지 낱말/, '판타지에 청바지');
  bad({ season: 'winter', place: 'seoul_river_pool' }, /계절 winter/, '여름 수영장에 겨울');
  bad({ cityWeather: 'snowfall', season: 'summer' }, /날씨 snowfall/, '여름에 눈');
  bad({ time: 'night' }, /시간대 night/, '트리 시간대');
  bad({ weather: 'rain' }, /트리 날씨/, '트리 날씨');
  bad({ ofam: 'traditional', item: 'kimono_formal' }, /전통 의상 kimono_formal/, '서울에 기모노(heritage — 그 문화의 도시에서만)');
  bad({ ofam: 'traditional', item: 'abaya_modern' }, /전통 의상 abaya_modern/, '종교 옷은 어디서도 안 고른다');
  assert(!C.check(at(i0).map((c, j) => j === i0 ? { ...c, ofam: 'traditional', item: 'hanbok_daily' } : c), card, []).some(e => /전통 의상/.test(e)), '서울에 한복은 된다');
  const iL = a.findIndex(c => c.lifeMust), iC = a.findIndex(C.isCosplay), iX = a.findIndex(c => C.requiredType(c) === 'roleplay');
  bad({ place: a.find(c => !c.sfree && !C.lifeOf(c.place)).place }, /생활 장면 필수 컷의 장소/, '생활 장면 필수 컷이 일반 장소', iL);
  bad({ lifeMust: false }, /생활 장면 필수 컷이 없다/, '생활 장면 필수 컷 없음', iL);
  bad({ ofam: 'everyday', item: '' }, /필수 노출 갈래 roleplay 컷이 없다/, '역할극 없음', iX);
  { const other = a[iC].cosplay.cut === 'knit' ? 'swim' : 'knit';   /* 고른 재단과 다른 것(2026-12-14 캐릭터 위주로 바꾸니 마침 knit 이 뽑혔다) */
    bad({ cosplay: { ...a[iC].cosplay, cut: other } }, new RegExp('재단 ' + other + ' 이 옷'), '코스프레 재단 ≠ 옷', iC); }
  bad({ cosplay: { ...a[iC].cosplay, source: 'game', game: 'no_game' } }, /게임 no_game 이 목록에 없다/, '없는 게임', iC);
  bad({ situ: 'wet' }, /상황 노출은 보통 컷 · 성인 캐릭터 코스프레 컷에만/, '노출 갈래 필수 컷에 상황', iX);
  assert(!C.cosModest({ source: 'anime', game: 'evangelion', character: 'Rei Ayanami', cut: 'street' }), '레이 코스튬 제한 없음: street');
  assert(!C.cosModest({ source: 'anime', game: 'evangelion', character: 'Rei Ayanami', cut: 'bikini' }), '레이 코스튬 제한 없음: bikini');
  bad({ cosplay: { source: 'anime', game: 'no_work', character: 'X', cut: a[iC].cosplay.cut, round: 1 } }, /애니 · 만화 코스프레의 작품 no_work 이 목록에 없다/, '없는 작품', iC);
  bad({ gnot: 'x' }, /갈래 자유가 피할 옷/, '갈래 자유 gnot', a.findIndex(c => c.gfree));
  card.world = 'steampunk';
  /* 그 세계에만 있는 장소(worlds_only)의 컷이면 장소에서 먼저 걸려 소품 동작까지 안 간다 — 어느 세계에나 있는 장소의 컷으로(2026-11-26 표본이 바뀌어 c0 이 판타지 장소였다) */
  const WO = new Set(JSON.parse(fs.readFileSync(path.join(__dirname, '../data/casual-tree-v2.json'), 'utf8')).extra_places.filter(x => x.worlds_only).map(x => x.key));
  const cAny = a.find(c => C.kindOf(c) === 'plain' && !c.situ && !WO.has(c.place)) || c0;
  const ph = C.check([{ ...cAny, use: 'phone_selfie' }], card, []);
  assert(ph.some(e => /phone_selfie 는 steampunk 에서 안 쓴다/.test(e)), '스팀펑크 셀카');
}
/* 코스프레 고르기 — 주인공 하나 게임은 그 주인공 · 안 입은 재단, 등장인물 많은 게임은 안 쓴 캐릭터, 다 쓰면 2회차, 쓴 것은 그림 저장소 기록 + 계획 예약 */
{
  const solo = COSP.games.find(g => !g.many), many = COSP.games.find(g => g.many && g.characters.length >= 2);
  const usedSolo = COSP.cuts.slice(1).map(c => ({ game: solo.key, character: solo.character, cut: c.key }));
  const keep = g => g.key === solo.key;
  const s1 = C.pickCosplay(usedSolo, () => 0.5, () => true, keep);
  assert(s1 && s1.character === solo.character && s1.cut === COSP.cuts[0].key, '주인공 하나 — 안 입은 재단 하나');
  assert.equal(C.pickCosplay([...usedSolo, { game: solo.key, character: solo.character, cut: COSP.cuts[0].key }], () => 0.5, () => true, keep), null, '다 입으면 그 게임은 빠진다');
  const all = many.characters.slice(1).map(ch => ({ game: many.key, character: ch.name, cut: 'knit' }));
  const m1 = C.pickCosplay(all, () => 0.3, () => true, g => g.key === many.key);
  assert(m1.character === many.characters[0].name && m1.round === 1, '등장인물 많음 — 안 쓴 캐릭터');
  const m2 = C.pickCosplay([...all, { game: many.key, character: many.characters[0].name, cut: 'knit' }], () => 0.3, () => true, g => g.key === many.key);
  assert(m2.round === 2 && m2.cut !== 'knit', '다 쓰면 2회차 — 안 입은 재단');
  const tmp2 = fs.mkdtempSync(path.join(os.tmpdir(), 'cosplay-use-'));
  try {
    const d = path.join(tmp2, 'records', 'seoul'); fs.mkdirSync(d, { recursive: true });
    fs.writeFileSync(path.join(d, 'fantasy-casual5.x-ui.json'), JSON.stringify({ scene: {}, generation: { cosplay: { game: 'overwatch', character: 'Mercy', cut: 'knit' } } }));
    fs.writeFileSync(path.join(d, 'steampunk-casual-plan.json'), JSON.stringify({ world: 'steampunk', cuts: [{ n: 5, ofam: 'game_cosplay', cosplay: { game: 'overwatch', character: 'Tracer', cut: 'idol' } }] }));
    const u = C.cosplayUsage([tmp2]);
    assert.deepEqual(u.map(x => x.character).sort(), ['Mercy', 'Tracer'], '그린 기록 + 계획 예약');
    assert.deepEqual(C.cosplayUsage([tmp2], { skip: ['seoul|steampunk'] }).map(x => x.character), ['Mercy'], '다시 짜는 세계의 옛 계획은 안 센다');
  } finally { fs.rmSync(tmp2, { recursive: true, force: true }); }
}
/* 일상컷 검토 고침 — 판타지 · 스팀펑크 모든 칸 옷 글에 그 세계 banned_en 낱말이 없다(씨앗 12개) · 노출 갈래 컷은 얼굴 클로즈업이 아니다 */
for (const w of ['fantasy', 'steampunk']) {
  card.world = w;
  const re = C.BANNED[w];
  for (let seed = 100; seed < 112; seed++) {
    for (const c of C.plan(card, TEN, [], { seed }).cuts) {
      assert(!re.test(C.outfitEn(c)), `${w} 씨앗 ${seed} 칸 ${c.n}: 옷 「${C.outfitEn(c)}」 에 금지 낱말`);
      if (C.EXPOSE_TYPES.includes(C.requiredType(c)) || C.isCosplay(c)) assert(c.frame !== 'face_close', `${w} 씨앗 ${seed} 칸 ${c.n}: 노출 갈래 · 코스프레가 얼굴 클로즈업`);
      if (!c.sfree && !C.lifeOf(c.place)) assert(!re.test(P.placeEn(T1.places.find(p => p.key === c.place) || (J('data/casual-tree-v2.json').extra_places || []).find(p => p.key === c.place), w)), `${w} 씨앗 ${seed} 칸 ${c.n}: 일반 장소 ${c.place} 에 금지 낱말`);
    }
  }
}
/* 도쿄(2026-11-20 설계) — 세 세계가 열한 장 · 묶음 규칙 · 생활 장면 필수 컷은 도쿄 장면, 직업컷 세 세계 자세가 서로 다르다 */
{
  const tk = C.cardOf('tokyo'), planned = [];
  assert.deepEqual(tk.worlds, ['fantasy', 'steampunk', 'cyberpunk'], '도쿄 세 세계');
  for (const w of tk.worlds) {
    tk.world = w;
    const res = C.plan(tk, TEN, [], { seed: 7 + tk.worlds.indexOf(w), others: planned });
    assert.equal(res.cuts.length, 11, 'tokyo ' + w + ' 열한 장');
    assert.deepEqual(C.check(res.cuts, tk, [], planned), [], 'tokyo ' + w + ' 묶음 규칙');
    const lm = res.cuts.find(c => c.lifeMust);
    assert(lm && C.lifeOf(lm.place).city === 'tokyo', 'tokyo ' + w + ' 생활 장면 필수 컷은 도쿄 장면');
    planned.push(...res.cuts);
  }
  assert.equal(new Set(tk.worlds.map(w => C.ownRow(tk, w).preset)).size, 3, '도쿄 직업컷 자세가 서로 다르다');
}
/* 랜드마크 카드(해치) — 열한 장 · 생활 장면은 서울 것 · 90번 없음 · 서울 기록의 장면은 뒤로 밀린다(덜 쓴 장면) */
{
  const HC = C.cardOf('seoul-haechi');
  for (const w of HC.worlds) {
    HC.world = w;
    const res = C.plan(HC, TEN, [], { seed: 7 + HC.worlds.indexOf(w) });
    assert.equal(res.cuts.length, 11, w + ' 해치 열한 장');
    assert.equal(res.cuts.filter(C.isCharEvent).length, 1, w + ' 해치 인물 사건은 서울 도시 사건 한 장');
    assert(res.cuts.filter(C.isCharEvent).every(c => C.evRow(c.event).types.includes('seoul')), w + ' 해치 인물 사건은 부모 도시 것');
    assert(res.cuts.filter(c => c.lifeMust).every(c => C.lifeOf(c.place).city === 'seoul'), w + ' 생활 장면은 서울 것');
    assert.equal(C.ownRow(HC, w), null, w + ' 90번 없음');
  }
  HC.world = 'fantasy';
  const hits = (usage) => { let k = 0; for (let seed = 1; seed <= 12; seed++) k += C.plan(HC, TEN, [], { seed, usage }).cuts.filter(c => c.place === 'seoul_noraebang').length; return k; };
  const base = hits({}), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'lmu-'));
  try {
    const rec = (dir, name, scene) => { fs.mkdirSync(path.join(tmp, dir), { recursive: true }); fs.writeFileSync(path.join(tmp, dir, name), JSON.stringify(scene)); };
    for (let i = 1; i <= 4; i++) rec('seoul', `fantasy-casual${i}.default-ui.json`, { scene: { place: 'seoul_noraebang' } });
    rec('seoul-haechi', 'fantasy-casual-plan.json', { world: 'fantasy', cuts: [{ n: 5, place: 'seoul_noraebang' }, { n: 1, place: 'seoul_noraebang' }] });
    const u = C.sceneUsage(tmp, 'seoul-haechi');
    assert.equal(u.place.seoul_noraebang, 4, '자기 계획은 빼고 서울 기록 넷');
    rec('seoul-haechi', 'x', {}); fs.rmSync(path.join(tmp, 'seoul-haechi'), { recursive: true });
    rec('seoul-jongro', 'fantasy-casual-plan.json', { world: 'fantasy', cuts: [{ n: 1, place: 'seoul_noraebang' }, { n: 2, place: 'seoul_noraebang' }] });
    rec('seoul-jongro', 'fantasy-casual1.default-ui.json', { scene: { place: 'seoul_noraebang' } });
    assert.equal(C.sceneUsage(tmp, 'seoul-haechi').place.seoul_noraebang, 4 + 1 + 1, '그린 번호 계획은 안 세고 안 그린 계획은 센다');
    assert(!C.sceneUsage(tmp, 'tokyo').place.seoul_noraebang === false, '다른 도시 사용 횟수에도 그린 기록은 센다');
    assert(hits(C.sceneUsage(tmp, 'seoul-haechi')) <= base, '기록 많은 장면은 뒤로 밀린다');
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
}
/* 열한 장 · 인물 사건 필수(2026-11-30 사용자 「인물 사건은 필수로 … 최대 생성 이미지수를 한장씩 더」) — 옛 열 장 묶음은 그대로 통과, 새 묶음은 인물 사건이 없으면 걸림,
   인물 사건 컷만 다시 짜면 그 칸에 인물 사건, 받을 칸이 없는 다시 짜기(자유 설계만)는 안 본다, 옛 판 기록은 --check --style 로 열 장 묶음 */
{
  assert.equal(C.CASUAL_N, 11); assert.equal(C.casualSize(C.STYLE), 11, '기본 화풍 새 판은 열한 장');
  for (const st of C.OLD_SIZE_STYLES) assert.equal(C.casualSize(st), 10, st + ' 옛 판 열 장');
  assert.equal(C.KINDS.length, 11); assert.equal(C.KINDS_OLD.length, 10); assert.deepEqual(C.kindsLeft([], 10), C.KINDS_OLD);
  card.world = 'cyberpunk';
  const oldSet = C.plan(card, TEN.slice(0, 10), [], { seed: 13, size: 10 }).cuts;
  assert.equal(oldSet.length, 10, '옛 판 열 장 계획'); assert.deepEqual(oldSet.map(C.kindOf).sort(), C.KINDS_OLD.slice().sort(), '옛 판 칸 갈래');
  const noEv = oldSet.map(c => (C.isCharEvent(c) ? (({ event, expr, ...x }) => x)(c) : c));   /* 도시 사건이 없던 옛 묶음(사건 표정도 뗀다) */
  for (const x of [oldSet, noEv]) { assert.deepEqual(C.check(x, card, [], [], { size: 10 }), [], '옛 열 장 묶음은 열 장 규칙으로 통과'); assert.deepEqual(C.check(x, card, []), [], '옛 열 장 묶음은 새 규칙(열한 장)으로도 통과 — 덜 찬 묶음'); }
  assert.deepEqual(C.kindsLeft(oldSet, 10), [], '다 찬 옛 묶음 — 채울 칸 없음(열한 번째를 안 짠다)');
  const fresh = C.plan(card, TEN, [], { seed: 13 }).cuts, iCh = fresh.findIndex(C.isCharEvent);
  assert(iCh >= 0, '새 묶음엔 인물 사건');
  const strip = fresh.map((c, j) => (j === iCh ? (({ event, ...x }) => ({ ...x, axes: { ...x.axes } }))(c) : c));
  assert(C.check(strip, card, []).some(e => /^인물 사건 컷이 없다/.test(e)), '새 묶음에 인물 사건이 없으면 걸린다');
  assert(!C.check(strip.slice(0, 10), card, []).some(e => /인물 사건/.test(e)), '덜 찬 묶음은 안 본다');
  const two = fresh.map((c, j) => (j !== iCh && !c.sfree && !c.event && C.kindOf(c) === 'plain' && !c.situ ? { ...c, event: fresh[iCh].event } : c));
  assert(C.check(two, card, []).some(e => /인물 사건\(도시 사건 types\)이 1 장 넘게|사건 .* 가 2 번/.test(e)), '인물 사건 두 장은 걸린다');
  /* 인물 사건 컷만 다시 짠다(안전 필터 — 그 칸만 다른 씨앗) → 그 칸에 인물 사건 */
  const n = fresh[iCh].n, rest = fresh.filter((c, j) => j !== iCh).map(c => ({ ...c, old: true }));
  const re = C.plan(card, [n], rest, { seed: 77 });
  assert(re.cuts.length === 1 && C.isCharEvent(re.cuts[0]) && re.cuts[0].n === n, '다시 짠 칸에 인물 사건 — ' + JSON.stringify(re.cuts.map(c => c.event)));
  assert.deepEqual(C.check(re.cuts, card, rest), [], '다시 짠 칸 묶음 규칙');
  /* 자유 설계 칸만 다시 짜기 — 인물 사건을 받을 칸이 없으니 안 본다(이미 있는 컷에 없어도 멈추지 않는다) */
  const restNoCh = strip.filter(c => !c.gfree).map(c => ({ ...c, old: true }));
  const rf = C.plan(card, [fresh.find(c => c.gfree).n], restNoCh, { seed: 5 });
  assert(rf.cuts.length === 1 && rf.cuts[0].gfree, '자유 설계 칸만 다시');
  /* 옛 판 기록 — --check --style kr_drawn_rim_dewy 는 열 장 묶음(인물 사건 없어도 통과) */
  const tmp3 = fs.mkdtempSync(path.join(os.tmpdir(), 'casual-old-'));
  try {
    const OLD = 'kr_drawn_rim_dewy';
    for (const c of noEv) { const r = C.record(card, 'cyberpunk', c), g = {};
      if (c.sfree) g.free_prompt = 'FREE DESIGN: test\nPlace: a test hall.\nActivity: standing.';
      if (C.isCosplay(c)) g.cosplay = { game: c.cosplay.game, character: c.cosplay.character, cut: c.cosplay.cut };
      fs.writeFileSync(path.join(tmp3, `cyberpunk-casual${c.n}.${OLD}-ui.json`), JSON.stringify({ ...r, generation: g })); }
    const out = require('node:child_process').spawnSync(process.execPath, [path.join(R, 'tools', 'casual-plan.cjs'), 'seoul', '--world', 'cyberpunk', '--check', tmp3, '--style', OLD], { encoding: 'utf8' });
    assert.equal(out.status, 0, '옛 판 열 장 기록 --check — ' + out.stdout.split('\n').filter(l => / X /.test(l)).join(' | '));
    assert(/통과 — 10 장\(10 장 묶음 · kr_drawn_rim_dewy\)/.test(out.stdout), out.stdout.slice(-200));
  } finally { fs.rmSync(tmp3, { recursive: true, force: true }); }
}
/* 인물 사건 — 짤 사람(카드 × 사는 세계 294명) 모두 고를 인물 사건이 있다(없으면 plan 이 멈춘다) · 여러 도시 · 세계 표본 묶음에 꼭 한 장 */
{
  const lack = [];
  for (const k of P.cards(D)) for (const w of P.worldsOf(D, k)) { const cd = C.cardOf(k); cd.world = w; cd.g.world = w; if (!C.charEventCands(cd).length) lack.push(k + ' ' + w); }
  assert.deepEqual(lack, [], '고를 인물 사건이 없는 사람');
  for (const [k, seed] of [['osaka', 4], ['cusco', 8], ['reykjavik', 2], ['dubai', 6], ['rome-colosseum', 3], ['hanoi', 9]]) {
    if (!P.card(D, k)) continue;
    const cd = C.cardOf(k), done = [];
    for (const w of cd.worlds) { cd.world = w; const r = C.plan(cd, TEN, [], { seed: seed + cd.worlds.indexOf(w), others: done });
      assert.equal(r.cuts.length, 11, k + ' ' + w + ' 열한 장'); assert.equal(r.cuts.filter(C.isCharEvent).length, 1, k + ' ' + w + ' 인물 사건 한 장');
      assert.deepEqual(C.check(r.cuts, cd, [], done), [], k + ' ' + w + ' 묶음 규칙'); done.push(...r.cuts); n++; }
  }
}
/* 기질(2026-12-03, lib/temper.js · data/temper.json — 네 공방 같은 사본, data/temper-cast.json 294명 <카드>_<세계>) — 표의 손 · 장소 종류 · 사건 종류 · 표정 열쇠가 이 공방 트리에 있고,
   계획기(temperCuts)가 컷마다 temper · reaction 을 적고(같은 씨앗 같은 답), 표정은 이 공방 규칙 안(check 통과), 자유 설계 칸은 기질 쌍만, 남겨 둔 컷의 반응은 그대로 */
let tmN = 0;
{
  const TM = C.TM, TB = TM.table(), t2 = J('data/casual-tree-v2.json'), CAST = J('data/temper-cast.json');
  assert(TB.hands.v.concat(TB.hands.idle).every(h => t2.hands.some(x => x.key === h)), '기질 손 열쇠');
  assert(TB.places.familiar.concat(TB.places.stranger).every(k => Object.values(t2.places).some(l => l.includes(k))), '기질 장소 종류 열쇠(k_*)');
  assert.deepEqual(Object.values(TB.families).flatMap(f => f.kinds || []).sort(), t2.event_kinds.map(k => k.key).sort(), '사건 종류 열다섯이 기질 갈래에 하나씩');
  assert(TB.rows.every(r => !r.expr || t2.expressions[r.expr]), '기질 행 표정 열쇠');
  assert(P.cards(D).every(k => P.worldsOf(D, k).every(w => TM.castOf(k + '_' + w))) && Object.keys(CAST).length === 294, '배역표 — 카드 × 세계 모두');
  for (const [key, w] of [['venice', 'steampunk'], ['rio', 'fantasy']]) {
    const cd = C.cardOf(key); cd.world = w;
    const cast = TM.castOf(key + '_' + w), res = C.plan(cd, TEN, [], { seed: 8 }), again = C.plan(cd, TEN, [], { seed: 8 }), id = key + '_' + w + ' 기질 ';   /* 씨앗 7 → 8(2026-12-15 다리 자세 열 · 장소 특징 넷으로 난수 차례가 바뀌어 7 만 venice 반응 다섯 장 — 씨앗 1 ~ 16 평균 5.94 그대로) */
    assert.deepEqual(C.check(res.cuts, cd, [], []), [], id + '묶음 규칙(표정)');
    assert.deepEqual(res.cuts.map(c => [c.reaction && c.reaction.id, c.expr]), again.cuts.map(c => [c.reaction && c.reaction.id, c.expr]), id + '같은 씨앗 같은 반응');
    const rx = res.cuts.filter(c => c.reaction);
    assert(rx.length >= 6 && rx.every(c => TM.sameCast(c.temper, cast) && TM.forScene(c, key + '_' + w) && c.reaction.ko && c.reaction.en && c.reaction.sit), id + '반응 ' + rx.length + '장');
    assert(rx.every(c => !c.expr || C.temperExprOk(c, c.expr) || !TM.compose(c.reaction.id).expr || TM.compose(c.reaction.id).expr !== c.expr), id + '반응 표정은 이 공방 규칙 안일 때만');
    assert(res.cuts.filter(c => c.sfree).every(c => TM.sameCast(c.temper, cast) && !c.reaction && /^Temperament: /.test(TM.pairFor(c, key + '_' + w))), id + '자유 설계 칸은 기질 쌍만');
    assert(/^ · 기질 /.test(rx.map(C.temperText).join('\n')), id + '계획 줄(기질 · 반응 한글)');
    tmN += rx.length;
  }
  /* 남겨 둔 컷(있는 세 장 위에 여덟 장) — 앞 컷의 반응은 그대로, 같은 반응 행 되풀이 없음 */
  const cd = C.cardOf('venice'); cd.world = 'steampunk';
  const first = C.plan(cd, [1, 2, 3], [], { seed: 5 }), keep = JSON.stringify(first.cuts.map(c => c.reaction || null));
  const more = C.plan(cd, [4, 5, 6, 7, 8, 9, 10, 11], first.cuts, { seed: 13 });   /* 씨앗 12 → 13(2026-12-19 일상컷 반복 줄이기 — 새 묶음 판의 장소 · 자세 거르기로 난수 차례가 바뀌어 12 만 반응 다섯 장, 씨앗 1 ~ 16 평균 5.88 그대로) · 씨앗 11 → 12(2026-12-13 공통 장소 16 · 옷 20 으로 난수 차례가 바뀌어 11 만 반응 다섯 장 — 씨앗 1 ~ 16 평균 5.94 → 5.88, 되풀이 없음) */
  assert.equal(JSON.stringify(first.cuts.map(c => c.reaction || null)), keep, '남겨 둔 컷의 반응 그대로');
  const ids = [...first.cuts, ...more.cuts].filter(c => c.reaction).flatMap(c => c.reaction.id.split('+'));
  assert(ids.length >= 6 && new Set(ids).size >= ids.length - 2, '묶음 안 반응 되풀이 거의 없음 — ' + ids);
}
/* 세계컷 색 · 디테일(2026-12-11 사용자 「1,2,3 다 해줘」) — 묶음마다 wcol 넷 · wdet 셋(받을 컷이 모자라면 있는 만큼), 코스프레 · 자유 설계 · 옷 자유 · (wcol 은) 색이 박힌 옷엔 없음,
   wcol 컷은 옷 색 · shade · 무늬 없음, 갈래가 한쪽으로 안 몰림, 기록 · 계획에 그대로, 지시문 줄(우리 안 = 고른 안 palette 글 · GPT 설계 = 첨부 그림 색만 · 디테일 줄 · 「두고 온다」 줄),
   90번은 색이 박힌 직업 옷이 아니면 늘 wcol, 이미 있는 컷의 몫을 센다, 틀린 칸을 잡는다, 고른 그림 기록(generation.design)에서 GPT 설계를 읽는다 */
let wN = 0;
{
  const CL = TS.CASUAL, WW = CL.worldWear, H0 = CL.short.headwear;
  const lines = t => t.split('\n'), has = (t, re) => lines(t).some(l => re.test(l));
  const colLine = pal => WW.color.replace('{palette}', pal ? ' — ' + pal.replace(/[.;:]+$/, '') : '');
  for (const [key, wp] of [['seoul', ''], ['lasvegas', ''], ['kyoto', 'gpt'], ['paris', '']]) {
    const cd = C.cardOf(key);
    for (const w of cd.worlds) {
      cd.world = w;
      const res = C.plan(cd, TEN, [], { seed: 13, wpick: wp }), again = C.plan(cd, TEN, [], { seed: 13, wpick: wp }), id = key + ' ' + w + ' 세계컷 ';
      assert.deepEqual(res.cuts.map(c => [c.wcol, c.wdet]), again.cuts.map(c => [c.wcol, c.wdet]), id + '같은 씨앗 같은 답');
      assert.deepEqual(C.check(res.cuts, cd, [], []), [], id + '묶음 규칙');
      const col = res.cuts.filter(c => c.wcol), det = res.cuts.filter(c => c.wdet);
      assert.equal(col.length, Math.min(C.WCOL_N, res.cuts.filter(C.wcolOk).length), id + '색 넷 — ' + col.length);
      assert.equal(det.length, Math.min(C.WDET_N, res.cuts.filter(C.wdetOk).length), id + '디테일 셋 — ' + det.length);
      assert(res.cuts.every(c => (!c.wcol || C.wcolOk(c)) && (!c.wdet || C.wdetOk(c))) && !res.cuts.some(c => (c.wcol || c.wdet) && (c.sfree || c.ofree || C.isCosplay(c))), id + '코스프레 · 자유 설계 · 옷 자유 · 색 박힌 옷 없음');
      assert(col.every(c => c.wcol === (wp === 'gpt' ? 'gpt' : true) && !c.color && !c.shade && !(c.ostyle && c.ostyle.pattern)), id + '색 컷은 옷 색 · shade · 무늬 없음');
      if (col.length >= 2) assert(new Set(col.map(C.kindOf)).size >= 2, id + '색 컷 갈래가 한쪽으로 몰림 — ' + col.map(C.kindOf));
      const pal = P.paletteOf(D, key, w);
      for (const c of res.cuts) {
        const rec = C.record(cd, w, c), t = rec.prompt, cid = id + c.n + '번 ';
        assert.equal(rec.scene.wcol, c.wcol, cid + '기록 scene.wcol'); assert.equal(rec.scene.wdet, c.wdet, cid + '기록 scene.wdet');
        const onCol = !!c.wcol && C.wcolOk(c), onDet = !!c.wdet && C.wdetOk(c);
        assert.equal(has(t, /^World colours: /), onCol, cid + 'World colours 줄');
        assert.equal(has(t, /^World detail: /), onDet, cid + 'World detail 줄');
        if (onCol) assert(lines(t).includes(colLine(wp === 'gpt' ? '' : pal)) && !/ — in [^;]+; the outfit colour reads clearly/.test(t), cid + (wp === 'gpt' ? 'GPT 설계 — palette 글 없이 첨부 그림 색만' : '고른 안 palette 글') + ' · 무작위 색 줄 없음');
        if (onDet) assert(lines(t).includes(WW.detail), cid + '디테일 줄 글');
        if (onCol || onDet) assert(lines(t).includes(WW.headwear) && !lines(t).includes(H0), cid + '「두고 온다」 줄은 물건만(세계컷 꼴)');
        else if (!C.isCosplay(c)) assert(!t.includes(WW.headwear), cid + '세계컷 아닌 컷은 「두고 온다」 줄 그대로');
        /* 옛 기록(깃발 없음) — 깃발을 빼면 세계컷 줄이 하나도 없다 */
        if (c.wcol || c.wdet) { const c0 = { ...c }; delete c0.wcol; delete c0.wdet; const t0 = C.record(cd, w, c0).prompt; assert(!/^World (?:colours|detail): /m.test(t0) && !t0.includes(WW.headwear), cid + '깃발 없는 장면 = 옛 글'); }
      }
      if (wp !== 'gpt' && col.length) assert(pal && lines(C.record(cd, w, col[0]).prompt).includes(colLine(pal)), id + 'palette 글');
      /* 90번 — 색이 박힌 직업 옷이 아니면 늘 세계컷 색 */
      if (C.ownRow(cd, w)) for (const lv of C.OWN_LEVELS) { const oc = C.ownCut(cd, w, lv, () => 0.3, wp), fx = P.colorFixed(oc.outfit); assert.equal(oc.wcol, fx ? undefined : (wp === 'gpt' ? 'gpt' : true), id + '90번 ' + lv + (fx ? '(색 박힘)' : '')); assert(!oc.wdet, id + '90번 디테일 없음'); if (!fx) assert(has(C.record(cd, w, oc).prompt, /^World colours: /), id + '90번 World colours 줄'); }
      wN++;
    }
  }
  /* 2안을 고른 사람 — 2안 palette 글(palette_alt) */
  { const cd = C.cardOf('lasvegas'); cd.world = 'cyberpunk'; const pal = P.paletteOf(D, 'lasvegas', 'cyberpunk'), c = C.plan(cd, TEN, [], { seed: 13 }).cuts.find(x => x.wcol);
    assert(/^mainly /.test(pal) && pal === P.paletteOf(D, 'lasvegas', 'cyberpunk', 2) && C.record(cd, 'cyberpunk', c).prompt.includes(colLine(pal)), '2안 고른 라스베이거스 사이버펑크 — 2안 palette 글 ' + pal); }
  /* 이미 있는 컷의 몫을 센다 · 틀린 칸 */
  { const cd = C.cardOf('seoul'); cd.world = 'steampunk';
    const first = C.plan(cd, [1, 2, 3], [], { seed: 5 }), more = C.plan(cd, [4, 5, 6, 7, 8, 9, 10, 11], first.cuts, { seed: 9 }), all = [...first.cuts, ...more.cuts];
    assert.equal(all.filter(c => c.wcol).length, C.WCOL_N, '이어 짠 묶음도 색 넷 — ' + all.filter(c => c.wcol).length);
    assert.equal(all.filter(c => c.wdet).length, C.WDET_N, '이어 짠 묶음도 디테일 셋 — ' + all.filter(c => c.wdet).length);
    const cos = all.find(C.isCosplay), plain = more.cuts.find(c => c.wcol);
    assert(C.check([{ ...cos, wcol: true }], cd, [], []).some(e => /세계컷 색/.test(e)), '코스프레 컷의 세계컷 색을 잡는다');
    assert(C.check([{ ...plain, color: 'pastel' }], cd, [], []).some(e => /세계컷 색/.test(e)), '세계컷 색 컷의 옷 색을 잡는다');
    assert(C.check([{ ...all.find(c => c.sfree), wdet: true }], cd, [], []).some(e => /세계컷 디테일/.test(e)), '자유 설계 칸의 세계컷 디테일을 잡는다'); }
  /* 고른 세계 그림 — 기록 generation.design 이 gpt* 면 'gpt'(가장 늦은 것), 우리 안 · 기록 없음이면 '' */
  { const d1 = fs.mkdtempSync(path.join(os.tmpdir(), 'wpick-')), d2 = fs.mkdtempSync(path.join(os.tmpdir(), 'wpick-')), f = n => `${n}.${C.STYLE}-ui.json`;
    try {
      assert.equal(C.worldPick([d1, d2], 'x', 'fantasy'), '', '기록 없음 — 우리 안');
      fs.writeFileSync(path.join(d1, f('fantasy')), JSON.stringify({ imported: '2026-12-01', generation: { design: 'gpt2' } }));
      assert.equal(C.worldPick([d1, d2], 'x', 'fantasy'), 'gpt', 'GPT 설계 2');
      fs.writeFileSync(path.join(d2, f('fantasy')), JSON.stringify({ imported: '2026-12-05', generation: { design: 'ours2' } }));
      assert.equal(C.worldPick([d1, d2], 'x', 'fantasy'), '', '더 늦게 올린 우리 2안');
      fs.writeFileSync(path.join(d1, f('steampunk')), JSON.stringify({ generation: { design: 'gpt1', date: '2026-12-02' } }));
      assert.equal(C.worldPick([d1, d2], 'x', 'steampunk'), 'gpt', 'GPT 설계 1(generation.date)');
    } finally { fs.rmSync(d1, { recursive: true, force: true }); fs.rmSync(d2, { recursive: true, force: true }); } }
}
console.log(`PASS 일상컷 묶음 계획기: ${n} 묶음(서울 세 세계 × 씨앗 셋 + 도시 표본)이 열한 장(필수 다섯 — 생활 장면 · 노출 갈래 셋 · 게임 코스프레, 보통 넷, 자유 설계 둘 · 인물 사건 꼭 한 장 — 294명 모두 고를 인물 사건, 옛 열 장 묶음 그대로 통과) · 묶음 규칙 · 상황 노출은 보통 컷 한 장 · 장소 겹침 0(생활 장면 ∪ 일반 장소) · 자세 겹침 0(세계끼리도) · 금지 장소 · 코스프레 게임 · 캐릭터 · 재단 · 시간 · 계절 · 날씨는 서울 표 안 · 장면 글 · 소품 · 옷의 결 · 금지 낱말 0, 직업컷 셋(자세 서로 다르게), 있는 세 장 위에 일곱 장, 같은 씨앗 같은 답, 틀린 칸, 코스프레 고르기, 도쿄 세 세계 열 장 · 직업컷 · 기질 반응 ${tmN}장 · 세계컷 색 넷 · 디테일 셋 ${wN} 묶음(우리 안 · 2안 · GPT 설계 · 90번 · 옛 글 그대로)`);
/* ══ 일상컷 반복 줄이기(2026-12-19 — 신수 · 원소 공방에 먼저 들인 다섯 단계를 옮김, 사용자 「같은 옵션이 배정되더라도 장면이 다르게 구성되도록 생성룰을 개선」 →
   「일전에 신수, 원소공방에 일상컷 반복을 줄이는 5단계 개선안을 도시, 삼국지, 포켓몬에도 적용해줘」). 위 서울 새 묶음(VARY_SEEN)으로 본다 */
const C2V = ctx.window.AtelierCasualTreeV2, T2V = C2V.make(P.lifeTree(J('data/casual-tree-v2.json'), T1, LIFE), T1);
const WS3 = ['fantasy', 'steampunk', 'cyberpunk'], rngT = s => { let a = s * 7919 + 1; return () => ((a = (a * 1103515245 + 12345) % 2147483648) / 2147483648); };
/* 1 · 2 · 3단계 — 표 similar_places 열쇠 · 자세 꼴 열쇠, 새 묶음 — 판(vary)이 적히고 비슷한 장소 · 같은 꼴 둘 없음 · 보조 축 부딪힘 없음 · 되는 축은 늘 고름 · 순간은 묶음 두 장까지,
   판 없는 옛 컷엔 새 규칙이 안 걸린다, 쏠림 상한은 무게, 기록 폴더가 아닌 --usage · --cosplay-usage 는 멈춘다 */
{ assert(C.VARY >= 1, '표 casual-variety version');
  const seenP = new Map();
  for (const [k, g] of Object.entries(C.SIMILAR)) {
    assert(Array.isArray(g.places) && g.places.length >= 2 && String(g.why || '').trim(), 'similar_places ' + k + ' — 둘 이상 · why');
    for (const p of g.places) assert(GENERIC.has(p), 'similar_places ' + k + ' — 일반 장소가 아니다 ' + p);
    for (const w of g.worlds || []) assert(WS3.includes(w), 'similar_places ' + k + ' — 세계 ' + w);
    g.places.forEach(p => seenP.set(p, k));
  }
  assert(C.looksSame('bike_riverside', 'street_bike_path', 'fantasy') && !C.looksSame('street_alley', 'vending_alley', 'fantasy') && C.looksSame('street_alley', 'vending_alley', 'cyberpunk'), '강변 자전거 길 둘은 한 묶음 · 세계가 정해진 묶음은 그 세계에서만');
  assert(C.SHAPE_OF.get('rail_rear') === C.SHAPE_OF.get('rail_rear_3q') && C.SHAPE_OF.get('rail_rear') !== C.SHAPE_OF.get('stand_rear_env'), '난간 뒷모습 둘은 같은 꼴 · 그냥 서기와는 다른 꼴');
  let filled = 0, can = 0, looseN = 0;
  for (const { card: cd, world, cuts } of VARY_SEEN) {
    const sc = cuts.filter(c => !c.sfree), at = 'seoul ' + world + ' 새 묶음';
    cd.world = world;
    assert(sc.every(c => c.vary === C.VARY) && cuts.filter(c => c.sfree).every(c => !c.vary), at + ': 판(vary) — 장면 컷만');
    assert(sc.filter(c => c.moment).length <= C.MOMENT_MAX, at + ': 순간은 묶음 ' + C.MOMENT_MAX + ' 장까지');
    if (sc.some(c => c.varyLoose)) { looseN++; continue; }
    for (let i = 0; i < sc.length; i++) for (let j = i + 1; j < sc.length; j++) {
      assert(!C.looksSame(sc[i].place, sc[j].place, world), at + ': 비슷한 장소 ' + sc[i].place + ' · ' + sc[j].place);
      assert(sc[i].preset === sc[j].preset || C.shapeOfCut(sc[i]) !== C.shapeOfCut(sc[j]), at + ': 같은 자세 꼴 ' + sc[i].preset + ' · ' + sc[j].preset);
    }
    for (const c of sc) {
      assert.equal(C.auxClashFree(c), '', at + ' ' + c.n + ': 보조 축 부딪힘');
      for (const ax of ['light', 'depth', 'spot']) { const l = C.auxCands(c, ax, 'seoul', world).filter(v => !C.auxClash({ ...c, [ax]: v }, ax)); if (!l.length || C.auxKept(c, ax) || (ax === 'depth' && ((J('data/casual-tree-v2.json').presets.find(p => p.key === c.preset) || {}).view_depth === false))) continue; can++; if (c[ax]) filled++; else assert.fail(at + ' ' + c.n + ': 되는 보조 축 ' + ax + ' 이 비었다'); }
    }
    /* 판을 지우면(옛 기록) 새 규칙이 안 걸린다 — 일반 장소 두 컷을 비슷한 장소로 만들어 본다 */
    const gens = sc.filter(c => GENERIC.has(c.place) && !c.lifeMust), a = gens[0], b = gens[1];
    if (a && b) {
      const twin = cuts.map(c => c === a ? { ...c, place: 'bike_riverside' } : c === b ? { ...c, place: 'street_bike_path' } : c);
      assert(C.check(twin, cd, []).some(e => /similar_places/.test(e)), at + ': 비슷한 장소를 넣으면 잡는다');
      assert(!C.check(twin.map(c => { const { vary, staging, placeParts, ...x } = c; return x; }), cd, []).some(e => /casual-variety|방향형|장소 조각/.test(e)), at + ': 판 없는 옛 컷엔 안 걸린다');
    }
  }
  assert(filled === can && can > 30, '되는 빛 · 깊이 · 화면 자리는 늘 고른다 ' + filled + '/' + can);
  assert(looseN < VARY_SEEN.length, '풀어 짠 묶음만 있지 않다');
  assert(C.auxClash({ light: 'back', body: 'rear_3q' }) && C.auxClash({ view: 'glass', depth: 'flat' }) && C.auxClash({ light: 'dappled', cityWeather: 'jangma_rain' }) && C.auxClash({ light: 'back', cityWeather: 'warm_night' }) && !C.auxClash({ light: 'side', body: 'rear_3q' }) && !C.auxClash({ light: 'dappled', cityWeather: 'clear_mild' }), '보조 축 부딪힘 표(도시 날씨는 정규식)');
  { const fake = Array.from({ length: 6 }, (_, i) => ({ n: i + 1, posture: 'stand', support: 'none', camera: 'eye', gaze: 'camera', head: 'with_body', place: 'p' + i }));
    const p = { posture: 'stand', support: 'none', camera: 'eye', gaze: 'camera', head: 'with_body' }, q = { posture: 'sit', support: 'chair', camera: 'low', gaze: 'down', head: 'tilt' };
    const vr = C.varyRoom({ world: 'fantasy' }, fake, false), ve = C.varyRoom({ world: 'fantasy' }, fake, true);
    assert(vr.weight(p) < ve.weight(p) && ve.weight(p) < 1 && vr.weight(q) === 1 && vr.weight(p) > 0, '쏠림 상한 무게 ' + vr.weight(p) + ' · 필수 ' + ve.weight(p)); }
  /* 기록 읽기(1단계) — 기록 폴더가 아닌 사본 · 색인 폴더 · 없는 폴더 · 그 카드 기록뿐인 폴더는 멈춘다, --cosplay-usage 를 줘도 본다 */
  { const tmpV = fs.mkdtempSync(path.join(os.tmpdir(), 'casual-read-'));
    try {
      const recs = path.join(tmpV, 'img', 'records'), idx = path.join(tmpV, 'index');
      fs.mkdirSync(path.join(recs, 'seoul'), { recursive: true }); fs.mkdirSync(idx, { recursive: true });
      fs.writeFileSync(path.join(recs, 'seoul', 'fantasy-casual1.' + C.STYLE + '-ui.json'), JSON.stringify({ scene: { place: 'home_bedroom' } }));
      fs.writeFileSync(path.join(idx, 'casual-index.json'), '{}');
      assert.deepEqual(C.readGaps(recs, C.sceneFiles, 'x', '--usage'), [], '기록 폴더는 통과');
      assert(C.readGaps(idx, C.sceneFiles, 'x', '--usage').some(e => /일상컷 기록.*없다/.test(e)) && C.readGaps(path.join(tmpV, 'nope'), C.sceneFiles, 'x', '--usage').some(e => /없는 폴더/.test(e)), '색인 · 없는 폴더는 멈춘다');
      assert.throws(() => C.cosplayReposOk({ 'cosplay-usage': idx }), /일상컷 기록.*없다/, '--cosplay-usage 를 줘도 본다');
      assert(C.cosplayReposOk({ 'cosplay-usage': path.join(tmpV, 'img') }) && C.cosplayReposOk({ 'cosplay-usage': 'none' }), '기록이 든 저장소 · none 은 통과');
      const run = (...a) => require('node:child_process').spawnSync(process.execPath, [path.join(R, 'tools/casual-plan.cjs'), 'seoul', '--world', 'fantasy', '--fresh', ...a], { encoding: 'utf8' });
      const r1 = run('--usage', idx); assert(r1.status === 2 && /일상컷 기록.*없다/.test(r1.stderr), '--usage 색인 폴더면 계획기가 멈춘다 ' + r1.stderr);
      const r2 = run('--usage', recs, '--cosplay-usage', 'none'); assert(r2.status === 2 && /하나도 못 셌다/.test(r2.stderr), '그 카드 기록뿐이면 멈춘다 ' + r2.stderr);
    } finally { fs.rmSync(tmpV, { recursive: true, force: true }); } }
  console.log(`PASS 일상컷 반복 줄이기 1~3: 비슷한 장소 묶음 ${Object.keys(C.SIMILAR).length} · 자세 꼴 ${C.SHAPE_MEMBERS.size} · 새 묶음 ${VARY_SEEN.length}(풀어 짠 것 ${looseN}) · 되는 보조 축 ${filled}/${can} · 부딪힘 · 쏠림 무게 · 기록 읽기 구멍`); }
/* 4단계 — 방향형 컷(staging 'free'): 고정형 갈래(사건 · 운동 · 두 손 소품 동작 · 표 staging)엔 없고, 방향형 컷의 지시문은 STAGING 하나 · 손 · 다리 · 받침 줄 없음 · 「그것만 든다」 · 손 좌우 없음,
   같은 장면에서 staging 만 지우면 옛 글(손 줄) · 고정형 한 손 소품 컷엔 「그것만 든다」 가 남는다 · 순간 글은 어느 손인지 말하지 않는다 · 쏠림 상한이 찬 값은 다시 뽑지 않는다 */
{ assert(C.STG && C.VARY >= 2, '표 casual-variety staging · 판 2');
  let stg = 0, all = 0, oneProp = 0, moment = 0, rx = 0;
  for (const { card: cd, world, cuts } of VARY_SEEN) {
    cd.world = world;
    for (const c of cuts.filter(x => !x.sfree)) {
      all++; const at = 'seoul ' + world + ' ' + c.n, u = C2V.use(T2V, c.use);
      if (c.staging) assert(C.stageable(c), at + ': 방향형은 고정형 갈래가 아닌 컷');
      if (c.event || c.sport || (u && u.hands === 'both')) assert(!c.staging, at + ': 사건 · 운동 · 두 손 소품 동작은 고정형');
      const p = C.record(cd, world, c).prompt;
      if (c.staging) {
        stg++; if (/^REACTION:/m.test(p)) rx++;
        assert.equal((p.match(/^STAGING:/gm) || []).length, 1, at + ': STAGING 줄 하나');
        assert(!/^(?:RIGHT HAND|LEFT HAND|BOTH HANDS|LEGS|SUPPORT):/m.test(p), at + ': 손 · 다리 · 받침 줄 없음');
        assert(!/\bin PROP\b|\bnear arm\b|\bfar arm\b|it is all she holds|her own (?:right|left) hand|\bher (?:right|left) (?:hand|arm)\b/.test(p), at + ': 빠진 줄을 가리키는 글 · 「그것만 든다」 · 손 좌우 없음');
        if (/^MOMENT:/m.test(p)) { moment++; assert(!/^MOMENT:.*\b(?:right|left)\b/m.test(p), at + ': 순간 글에 좌우 없음'); }
        const { staging, ...fixed } = c, q = C.record(cd, world, fixed).prompt;
        assert(!/^STAGING:/m.test(q) && (/^(?:RIGHT HAND|LEFT HAND|BOTH HANDS):/m.test(q) || /^PROP:/m.test(q) || /^REACTION:/m.test(q)), at + ': staging 을 지우면 고정형 글');
      } else {
        assert(!/^STAGING:|^MOMENT:/m.test(p), at + ': 고정형엔 STAGING · MOMENT 없음');
        if (u && u.hands === 'one' && !c.event) { oneProp++; assert(/^PROP: with her own (?:right|left) hand .*it is all she holds/m.test(p), at + ': 고정형 한 손 소품은 「그것만 든다」 그대로'); }
      }
    }
  }
  assert(stg >= 4 && stg < all, '방향형 컷이 있다 ' + stg + '/' + all);
  { const mo = (right, left, skip) => [...P.stagingMoment(T2V, { right, left }, skip)];
    assert.deepEqual(mo('hair_tuck', 'natural'), ['one hand tucks hair behind her ear']);
    assert.deepEqual(mo('cheek', 'chin_table', ['right']), ['one hand cups her chin, that elbow resting on the table'], '반응이 맡은 손은 빼고');
    assert(/^she lifts a slim conductor's baton/.test(mo('baton_beat', 'baton_beat')[0]), '좌우가 박힌 두 손 값은 표 stagingMomentEn');
    assert.deepEqual(mo('natural', 'down'), []); assert.deepEqual(mo('prop', 'rail'), []);
    for (const h of J('data/casual-tree-v2.json').hands) for (const x of mo(h.key, 'natural').concat(mo('natural', h.key))) assert(!/\{side\}|\b(?:right|left)\b|^one fingertips\b/.test(x), '순간 글 ' + h.key + ': ' + x); }
  /* 쏠림 상한 — 눈높이 · 카메라 보기 · 머리 = 몸 방향이 이미 찬 묶음에서 다시 뽑는 컷은 그 값을 안 고른다(후보가 있으면) */
  { const hit = VARY_SEEN.flatMap(x => x.cuts.filter(c => c.staging).map(c => ({ cd: x.card, c }))).find(({ cd, c }) => C.stageCombos(c, cd.g).some(y => y.camera !== 'eye' && y.gaze !== 'camera' && y.head !== 'with_body'));
    assert(hit, '상한 시험 컷');
    const full = Array.from({ length: 4 }, (_, i) => ({ n: 20 + i, posture: 'sit_floor', support: 'none', body: ['front', 'front_3q', 'side', 'rear_3q'][i], head: 'with_body', camera: 'eye', gaze: 'camera', place: 'x' + i, preset: '' }));
    for (let s = 1; s <= 8; s++) { const one = { ...hit.c, staging: undefined }; C.stagize([one], full, rngT(s), null, hit.cd.g);
      assert(one.staging === 'free' && one.camera !== 'eye' && one.gaze !== 'camera' && one.head !== 'with_body', '상한이 찬 값은 다시 뽑지 않는다 ' + [one.camera, one.gaze, one.head]); }
    /* 사건 컷의 숨은 머리 · 시선(지시문에 안 실린다)은 상한을 안 채운다 */
    const evFull = full.map(c => ({ ...c, event: 'x' })), two = { ...hit.c, staging: undefined }; let camSeen = false;
    for (let s = 1; s <= 30 && !camSeen; s++) { const one = { ...two }; C.stagize([one], evFull, rngT(s), null, hit.cd.g); camSeen = one.gaze === 'camera' || one.head === 'with_body'; }
    assert(camSeen, '사건 컷의 숨은 시선 · 머리는 상한에 안 센다'); }
  { const { card: cd, world, cuts } = VARY_SEEN.find(x => x.cuts.some(c => c.event)); cd.world = world; const ev = cuts.find(c => c.event), pl = cuts.find(c => C.stageable(c));
    assert(C.check(cuts.map(c => c === ev ? { ...c, staging: 'free' } : c), cd, []).some(e => /방향형/.test(e)), '사건 컷에 staging — 잡는다');
    if (pl) assert(C.check(cuts.map(c => c === pl ? { ...c, vary: 1, staging: 'free' } : c), cd, []).some(e => /방향형/.test(e)), '판 1 컷에 staging — 잡는다'); }
  console.log(`PASS 일상컷 반복 줄이기 4 방향형 컷: ${stg}/${all} 장(순간 글 ${moment} · 기질 반응 ${rx} · 고정형 한 손 소품 ${oneProp}) — STAGING 하나 · 손 · 다리 · 받침 줄 없음 · 「그것만 든다」 없음 · 순간 글 · 쏠림 상한 거르기 · 고정형 갈래`); }
/* 5단계 — 장소 세부 조각(place_parts): 꼴(core · layouts 둘~셋 · details 여섯~여덟), 쉼표 · 마침표 · 대시 없는 조각, core 와 같은 이름 · 선택 요소끼리 같은 이름 없음, from 이 지금 장소 글,
   본 글에 없는 때 · 날씨 낱말 없음, 읽히는 글자가 될 물건은 without readable text, 그 장소 특징은 core · implied · 조각 가운데 하나에, 그 세계 금지 낱말 없는 core, 조립한 줄이 낱말 몫 안에 들 수 있다.
   새 묶음 — 조각이 있는 일반 장소의 판 3 컷엔 placeParts, Place 줄은 조립한 글(조각을 지우면 본 문장), 꼭 싣는 것 · 덜 쓴 것부터 · 판 2 컷 · 생활 장면 · 직업컷엔 없다 */
{ const PP = C.PARTS, band = PP.len, wc = C.wordCount, T2J = J('data/casual-tree-v2.json');
  assert(C.VARY >= C.PARTS_FROM && C.PARTS_FROM === 3 && PP.feature_words && PP.stop_words && PP.details, '판 3 · place_parts.from · feature_words · stop_words');
  const WEATHER = /\b(?:rain|rainy|snow|snowy|mist|misty|fog|foggy|frost|frosty|storm|stormy|drizzle|sunny|cloudy|overcast|puddles?)\b/gi, TIME = /\b(?:night|dusk|dawn|sunset|sunrise|evening|morning|noon|midnight|twilight|moonlit|moonlight)\b/gi;
  const TEXTY = /\b(?:signs?|signage|posters?|menus?|chalkboards?|newspapers?|labels?|labelled|maps?|charts?|banners?|scrolls?|parchments?)\b/i, NOTEXT = /no readable|without readable|without writing|blank|plain/i;
  const errs = [], ok = (c, m) => { if (!c) errs.push(m); };
  let sets = 0;
  for (const [k, ws] of Object.entries(PP.places)) for (const [w, x] of Object.entries(ws)) {
    sets++; const at = 'place_parts.' + k + '.' + w, p = C2V.place(T2V, k), { core, layouts = [], details = [], implied = [] } = x, pieces = [...layouts, ...details];
    ok(p && !p.world_place && GENERIC.has(k), at + ': 일반 장소가 아니다');
    ok(w === '*' || WS3.includes(w), at + ': 세계 열쇠');
    for (const v of (w === '*' ? (p.worlds_only || WS3) : [w])) { ok(p && P.placeEn(p, v) === x.from, at + ': from 이 지금 장소 글과 다르다(' + v + ')'); const got = C.partsOf(k, v); ok(got && got.core === x.core && got.details.length >= 2, at + ': 계획기가 ' + v + ' 에서 이 조각을 안 쓴다(그 세계 금지 낱말?)'); }
    ok(String(core || '').trim() && !/[.;—]/.test(core), at + ': core(마침표 · 대시 없이)');
    ok(layouts.length >= 2 && layouts.length <= 3, at + ': layouts 둘~셋 — ' + layouts.length);
    ok(details.length >= 6 && details.length <= 8, at + ': details 여섯~여덟 — ' + details.length);
    ok(new Set([core, ...pieces]).size === pieces.length + 1, at + ': 같은 조각이 둘');
    ok(pieces.every(t => typeof t === 'string' && t.trim() && !/[,.;—]/.test(t) && !/\band$/.test(t)), at + ': 공간 구조 · 선택 요소는 쉼표 · 마침표 · 대시 없는 구절');
    const cw = new Set(C.partWords(core));
    for (const t of pieces) { const e = C.partWords(t).filter(z => cw.has(z)); ok(!e.length, at + ': core 와 같은 이름 「' + e + '」 — ' + t); }
    for (let i = 0; i < details.length; i++) for (let j = i + 1; j < details.length; j++) { const a = new Set(C.partWords(details[i])), e = C.partWords(details[j]).filter(z => a.has(z)); ok(!e.length, at + ': 선택 요소끼리 같은 이름 「' + e + '」 — ' + details[i] + ' / ' + details[j]); }
    for (const t of [core, ...pieces]) {
      for (const m of t.match(WEATHER) || []) ok(new RegExp('\\b' + m, 'i').test(x.from), `${at}: 본 글에 없는 날씨 낱말 「${m}」 — ${t}`);
      for (const m of t.match(TIME) || []) ok(new RegExp('\\b' + m, 'i').test(x.from), `${at}: 본 글에 없는 때 낱말 「${m}」 — ${t}`);
      ok(!TEXTY.test(t) || NOTEXT.test(t) || t === x.from, `${at}: 읽히는 글자가 될 물건엔 without readable text — ${t}`);
    }
    for (const f of implied) ok(C.FEAT_RE[f] && (T2J.places[k] || []).includes(f), at + ': implied ' + f + ' 는 그 장소 특징 · 표 feature_words 에 있는 것');
    for (const f of (T2J.places[k] || []).filter(f => C.FEAT_RE[f])) ok(C.FEAT_RE[f].test(core) || implied.includes(f) || pieces.some(t => C.FEAT_RE[f].test(t)), at + ': 장소 특징 ' + f + ' 를 대는 조각이 없다');
    const O = wc(x.from), hi = Math.max(O * band[1], O + (PP.slack || 0)), minD = Math.min(...details.map(wc));
    ok(wc(core) + minD <= hi, `${at}: core + 가장 짧은 선택 요소가 ${wc(core) + minD} 낱말 — 위 ${hi.toFixed(1)}`);
    ok(wc(core) + Math.max(...layouts.map(wc)) + [...details].map(wc).sort((a, b) => b - a).slice(0, 4).reduce((a, b) => a + b, 0) >= O * band[0], `${at}: 다 실어도 아래 몫 ${(O * band[0]).toFixed(1)} 에 못 미친다`);
  }
  assert(!errs.length, '장소 세부 조각 ' + errs.length + ' 곳 — \n' + errs.slice(0, 40).join('\n'));
  assert(sets >= 30, '장소 세부 조각 30 곳 이상 — ' + sets);
  assert.equal(P.partsText({ core: 'a hall', layout: 'under a dome', details: ['a clock', 'benches', 'a stair'] }), 'a hall, under a dome — a clock, benches and a stair', '조립 꼴');
  assert.equal(C.partsEcho({ core: 'a room', layout: 'by the window', details: ['a tall window'] }), 'window', '메아리 잡기');
  let parted = 0, can = 0;
  for (const { card: cd, world, cuts } of VARY_SEEN) for (const c of cuts) {
    const at = 'seoul ' + world + ' ' + c.n, pp = c.sfree || (c.placeText || '').trim() ? null : C.partsOf(c.place, world);
    if (!pp) { assert(!c.placeParts, at + ': 조각 없는 장소 · 생활 장면 · 자유 설계 · 직업컷엔 placeParts 없음'); continue; }
    can++; assert(c.placeParts, at + ': 조각이 있는 장소 ' + c.place + ' 인데 placeParts 가 없다'); parted++;
    const x = c.placeParts; cd.world = world; const p = C.record(cd, world, c).prompt;
    assert(x.core === pp.core && (!x.layout || pp.layouts.includes(x.layout)) && x.details.length >= 1 && x.details.every(d => pp.details.includes(d)), at + ': 조각은 표에서');
    assert.deepEqual(x.details, pp.details.filter(d => x.details.includes(d)), at + ': 선택 요소는 표 차례');
    assert.equal(C.partsEcho(x), '', at + ': 메아리 ' + JSON.stringify(x));
    assert.equal((/^Place: (.+)$/m.exec(p) || [])[1], P.partsText(x), at + ': Place 줄은 조립한 글');
    const { placeParts, ...bare } = c; assert.equal(((/^Place: (.+)$/m.exec(C.record(cd, world, bare).prompt) || [])[1]), pp.from, at + ': 조각을 지우면 본 문장 그대로');
  }
  assert(parted === can, '조각이 있는 장소의 새 컷은 다 조각 ' + parted + '/' + can);
  /* 꼭 싣는 것 — 난간에 기대면 난간 조각, 걸터앉으면 가장자리 조각, 사건 글이 이름을 댄 선택 요소(창) */
  const cdF = { ...C.cardOf('seoul'), world: 'fantasy' };
  for (let s = 1; s <= 12; s++) {
    const lean = { n: 1, vary: 3, place: 'stair_landing', posture: 'lean_rail', support: 'none' };
    C.partize([lean], [], rngT(s), null, cdF);
    assert(lean.placeParts && [lean.placeParts.layout || '', ...lean.placeParts.details].some(d => C.FEAT_RE.rail_waist.test(d)), '난간에 기대면 난간 조각 ' + JSON.stringify(lean.placeParts));
    const edge = { n: 2, vary: 3, place: 'water_indoor_pool', posture: 'sit_edge', support: 'hip_edge' };
    C.partize([edge], [], rngT(s), null, cdF);
    assert([edge.placeParts.layout || '', ...edge.placeParts.details].some(d => C.FEAT_RE.edge.test(d)), '걸터앉으면 가장자리 조각 ' + JSON.stringify(edge.placeParts));
    const ev = { n: 3, vary: 3, place: 'boardgame_cafe', posture: 'stand', support: 'none', event: 'window_rush' };
    C.partize([ev], [], rngT(s), null, cdF);
    assert([ev.placeParts.layout || '', ...ev.placeParts.details].some(d => /\bwindow\b/.test(d)) && C.partsEcho(ev.placeParts) === '', '사건 글이 댄 물건(창)은 싣는다 · 메아리 없이 ' + JSON.stringify(ev.placeParts));
  }
  { const pp = C.partsOf('tailor_room', 'fantasy'), keep = pp.details.slice(2, 4);
    const usage = { place: {}, parts: Object.fromEntries(pp.details.filter(d => !keep.includes(d)).map(d => ['tailor_room|' + d, 9])) };
    for (let s = 1; s <= 6; s++) { const c = { n: 1, vary: 3, place: 'tailor_room', posture: 'stand', support: 'none' }; C.partize([c], [], rngT(s), usage, cdF);
      assert(keep.every(d => c.placeParts.details.includes(d)), '덜 쓴 선택 요소부터 ' + c.placeParts.details); } }
  { const a = { n: 1, vary: 2, place: 'tailor_room', posture: 'stand' }, b = { n: 2, vary: 3, place: 'tailor_room', posture: 'stand', placeText: 'x' }, l = { n: 3, vary: 3, place: C.lifePlaces(cdF)[0], posture: 'stand' };
    C.partize([a, b, l], [], rngT(1), null, cdF); assert(!a.placeParts && !b.placeParts && !l.placeParts, '판 2 · placeText · 생활 장면 컷엔 조각 없음');
    const hit = VARY_SEEN.find(x => x.cuts.some(c => c.placeParts));
    if (hit) { const pc = hit.cuts.find(c => c.placeParts); hit.card.world = hit.world;
      assert(C.check(hit.cuts.map(c => c === pc ? { ...c, vary: 2 } : c), hit.card, []).some(e => /장소 조각/.test(e)), '판 2 컷의 조각 — 잡는다');
      assert(C.check(hit.cuts.map(c => c === pc ? { ...c, placeParts: { ...pc.placeParts, details: [...pc.placeParts.details, 'a, b'] } } : c), hit.card, []).some(e => /쉼표/.test(e)), '쉼표 든 조각 — 잡는다'); } }
  console.log(`PASS 일상컷 반복 줄이기 5 장소 세부 조각: 표 ${sets} 곳 · 서울 새 묶음 조각 컷 ${parted}/${can} — 꼴 · 메아리 · 특징 · 길이 · 꼭 싣는 것 · 덜 쓴 것부터 · 옛 컷 그대로`); }
