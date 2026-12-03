/* 일상컷 코스프레(2026-12-01 — 애니 · 만화 번갈아 · 재단 스물넷 · 수위 낮춤 · 상징 소품, tools/casual-plan.cjs · lib/prompt-city.js):
   두 목록 꼴(재단 같음 · 열쇠 안 겹침) · 트리 옷 gc_<재단>(+ 성인판 gc_<재단>_adult) · 옷 특징(노출 · 성인판 allure, 덮는 재단 없음) ·
   번갈아(카드 열두 × 세 세계 — 두 원천 다, 카드마다 차이 1 이하, 전체 고르게) · 재단 무게(성인 — 덮는 재단 넷에 하나꼴 · 원작 그대로가 덮는 재단 가운데 가장 많이, 수위 낮춤 — 덮는 재단만) ·
   수영복 버전은 물가만 · 수위 낮춤 묶음(덮는 재단 · 노출 low · 상황 · 도발 자세 없음 · modest_text) · 성인 덮는 재단은 en_adult · 상징 소품 줄 · 원천마다 따로 센 쓴 것 · 옛 기록(source 없음 = 게임).
   node tests/casual-cosplay.cjs */
'use strict';
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), os = require('node:os'), vm = require('node:vm');
const C = require('../tools/casual-plan.cjs');
const R = path.join(__dirname, '..');
const ctx = { window: {}, console }; vm.createContext(ctx);
for (const f of ['lib/prompt-spec.js', 'lib/look-spec.js', 'lib/casual-tree.js', 'lib/casual-tree-v2.js', 'lib/prompt-city.js']) vm.runInContext(fs.readFileSync(path.join(R, f), 'utf8'), ctx);
const P = ctx.window.AtelierPrompt, C2 = ctx.window.AtelierCasualTreeV2;
const J = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8'));
const G = J('data/game-cosplay.json'), A = J('data/anime-cosplay.json'), tree = J('data/casual-tree.json'), tree2 = J('data/casual-tree-v2.json'), LIFE = J('data/city-life.json');
const T2 = C2.make(P.lifeTree(tree2, tree, LIFE), tree);
const rng = s => { let a = s >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const TEN = Array.from({ length: C.CASUAL_N }, (_, i) => i + 1);

/* 1. 목록 · 트리 옷 · 옷 특징 */
assert.deepEqual(A.cuts, G.cuts, '두 목록의 재단이 같다');
assert.equal(G.cuts.length, 24, '재단 스물넷'); assert.equal(C.COS_COVERED.length, 7, '덮는 재단 일곱');
assert.deepEqual(G.games.map(g => g.key).filter(k => A.games.some(w => w.key === k)), [], '게임 · 작품 열쇠가 안 겹친다');
const fam = tree.outfits.find(o => o.key === C.COS_FAM), items = new Set(fam.items.map(i => i.key));
for (const c of G.cuts) {
  assert(items.has('gc_' + c.key), '트리 옷 gc_' + c.key);
  const f = C2.features(T2, C.COS_FAM, 'gc_' + c.key);
  assert.equal(f.includes('allure'), !c.modest_ok, 'gc_' + c.key + ' allure 는 노출 재단만');
  if (c.en_adult) { assert(items.has('gc_' + c.key + '_adult') && C2.features(T2, C.COS_FAM, 'gc_' + c.key + '_adult').includes('allure'), '성인판 gc_' + c.key + '_adult(allure)'); assert.equal(C.cutOfItem('gc_' + c.key + '_adult'), c.key); }
}
assert.deepEqual(C.cutsFor({ modest: true }), C.COS_COVERED, 'modest 는 덮는 재단만'); assert.equal(C.cutsFor({}).length, 24, '성인은 스물넷');
assert.equal(C.cosItem('street', false), 'gc_street_adult'); assert.equal(C.cosItem('street', true), 'gc_street'); assert.equal(C.cosItem('faithful', false), 'gc_faithful', '원작 그대로는 성인판이 없다');

/* 2. 재단 무게 — 빈 기록에서 2000 번 */
{
  const adult = { anime: 0, covered: 0, faithful: 0, coveredBy: {} }, mod = { n: 0, bad: 0 }, r = rng(11);
  for (let i = 0; i < 2000; i++) {
    const x = C.pickCosplay([], r, () => true, () => true, i % 2 ? 'anime' : 'game', ch => !ch.modest);
    adult.anime++; if (C.COS_COVERED.includes(x.cut)) { adult.covered++; adult.coveredBy[x.cut] = (adult.coveredBy[x.cut] || 0) + 1; }
    const y = C.pickCosplay([], r, () => true, g => g.key === 'evangelion', 'anime', ch => !!ch.modest); mod.n++; if (!C.COS_COVERED.includes(y.cut)) mod.bad++;
  }
  const share = adult.covered / adult.anime, top = Object.entries(adult.coveredBy).sort((a, b) => b[1] - a[1])[0][0];
  assert(share > 0.18 && share < 0.32, '성인 덮는 재단 넷에 하나꼴 — ' + share.toFixed(3));
  assert.equal(top, 'faithful', '덮는 재단 가운데 원작 그대로가 가장 많다 — ' + JSON.stringify(adult.coveredBy));
  assert.equal(mod.bad, 0, '수위 낮춤 캐릭터는 덮는 재단만');
  console.log(`  재단 무게: 성인 덮는 재단 ${(share * 100).toFixed(1)}% · ${JSON.stringify(adult.coveredBy)}`);
}

/* 3. 번갈아 — 카드 열두 × 세 세계(앞 세계 것을 그 카드의 쓴 것으로) */
{
  assert.equal(C.cosplaySource({ key: 'x' }, [{ game: 'tekken_8' }]), 'anime', 'source 없는 옛 기록 = 게임 → 다음은 애니');
  assert.equal(C.cosplaySource({ key: 'x' }, [{ source: 'anime', game: 'frieren' }]), 'game');
  const cards = P.cards(J('data/city-design.json')).filter(k => !k.includes('-')).slice(0, 12), tot = { game: 0, anime: 0 }, used = [];
  for (const k of cards) {
    const cd = C.cardOf(k), mine = [];
    for (const w of cd.worlds) { cd.world = w; cd.g.world = w; const x = C.planCosplay(cd, used, mine, rng(k.length * 7 + cd.worlds.indexOf(w)));
      assert(x && C.cosGame(x), k + ' ' + w + ' 코스프레'); mine.push(x); used.push(x); tot[x.source]++; }
    const n = { game: mine.filter(x => x.source === 'game').length, anime: mine.filter(x => x.source === 'anime').length };
    assert(Math.abs(n.game - n.anime) <= 1, k + ' 세 세계 번갈아 — ' + JSON.stringify(n));
  }
  assert(tot.game > 0 && tot.anime > 0 && Math.abs(tot.game - tot.anime) <= 8, '전체 고르게 — ' + JSON.stringify(tot));
}

/* 4. 수영복 버전은 물가만 · 물가엔 수영복 재단만 */
{
  const cd = C.cardOf('seoul'); cd.world = 'cyberpunk'; cd.g.world = 'cyberpunk';
  const sw = C.placeCands(cd, 'cosplay', 'swim'), all = [...sw.life, ...sw.gen];
  assert(all.length > 0 && all.every(C.isWater), '수영복 버전 장소는 물가만 — ' + all);
  assert(!C.cosCutOk('swim', 'home_bedroom') && C.cosCutOk('bikini', 'home_bedroom') && !C.cosCutOk('street', all[0]) && C.cosCutOk('micro_bikini', all[0]), '물가 규칙');
}

/* 5. 묶음 — 수위 낮춤(바이올렛 · 일상) · 수위 낮춤 수영복 · 성인(프리렌 · 일상) */
{
  const cd = C.cardOf('seoul'), VIOLET = { source: 'anime', game: 'violet_evergarden', character: 'Violet Evergarden', cut: 'street', round: 1 }, FR = { source: 'anime', game: 'frieren', character: 'Frieren', cut: 'street', round: 1 };
  const street = G.cuts.find(c => c.key === 'street');
  for (const [w, pick, seed] of [['fantasy', VIOLET, 3], ['cyberpunk', { ...VIOLET, cut: 'swim' }, 4], ['steampunk', FR, 5]]) {
    cd.world = w; const res = C.plan(cd, TEN, [], { seed, cosPick: pick }), c = res.cuts.find(C.isCosplay), modest = C.cosModest(pick), id = w + ' ' + pick.character + ' ' + pick.cut;
    assert.deepEqual(C.check(res.cuts, cd, []), [], id + ' 묶음 규칙');
    assert.equal(c.item, C.cosItem(pick.cut, modest), id + ' 옷');
    const rec = C.record(cd, w, c), out = (/\nOutfit: [^\n]*/.exec(rec.prompt) || [''])[0];
    assert(new RegExp('\\nSignature item: whatever the tailoring, keep ' + pick.character + "'s").test(rec.prompt), id + ' 상징 소품 줄');
    if (modest) {
      assert(!c.situ && c.axes.skin_exposure === 'low' && !C2.sceneFeatures(T2, c).includes('allure') && !['lip_bite', 'heavy_lidded', 'knowing_smirk'].includes(c.expr), id + ' 수위 낮춤 — 상황 · 노출 · 도발 없음');
      assert(out.includes(A.modest_text.replace(/\.$/, '')) && out.includes('a faithful cosplay of ' + pick.character), id + ' text.modest + modest_text');
      if (pick.cut === 'street') assert(out.includes(street.en) && !out.includes(street.en_adult), id + ' 수위 낮춤 + 일상 → en');
      if (pick.cut === 'swim') assert(C.isWater(c.place), id + ' 수영복 버전은 물가 — ' + c.place);
      assert(!/glamorous adult outfit/.test(rec.prompt), id + ' 수위 낮춤 코스튬 줄');
    } else {
      assert(out.includes(street.en_adult) && !out.includes(street.en) && /a daring adult cosplay of Frieren/.test(out), id + ' 성인 + 일상 → en_adult');
      assert(C.situKind(c) && C2.sceneFeatures(T2, c).includes('allure'), id + ' 성인 — 상황 · 도발 자세를 받는다');
    }
  }
  /* 수위 낮춤 캐릭터 + 노출 재단 · 상황은 걸린다, 성인 캐릭터 + 상황(맞는 옷)은 된다 */
  cd.world = 'fantasy';
  const base = C.plan(cd, TEN, [], { seed: 3, cosPick: VIOLET }).cuts, i = base.findIndex(C.isCosplay), at = patch => base.map((c, j) => (j === i ? { ...c, ...patch } : c));
  assert(C.check(at({ situ: 'wet' }), cd, []).some(e => /상황 노출 없음/.test(e)), '수위 낮춤 + 상황');
  assert(C.check(at({ item: 'gc_street_adult' }), cd, []).some(e => /옷은 gc_street/.test(e)), '수위 낮춤 + 성인판 옷');
  assert(C.check(at({ axes: { ...base[i].axes, skin_exposure: 'bold' } }), cd, []).some(e => /노출 low/.test(e)), '수위 낮춤 + 노출 bold');
  const noSitu = base.map(c => (c.situ ? (({ situ, ...x }) => x)(c) : c)).map((c, j) => (j === i ? { ...c, cosplay: FR, item: 'gc_street_adult', axes: { ...c.axes, skin_exposure: 'bold' }, situ: 'wind' } : c));
  assert(!C.check(noSitu, cd, []).some(e => /상황 노출은 보통 컷/.test(e)), '성인 코스프레 컷의 상황 노출은 된다');
}

/* 6. 쓴 것 — 원천마다 따로 · 옛 기록(source 없음) = 게임 */
{
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'city-cos-'));
  try {
    const d = path.join(tmp, 'records', 'seoul'); fs.mkdirSync(d, { recursive: true });
    fs.writeFileSync(path.join(d, 'fantasy-casual5.x-ui.json'), JSON.stringify({ scene: { cosplay: { game: 'overwatch', character: 'Mercy', cut: 'knit', round: 1 } }, generation: { cosplay: { game: 'overwatch', character: 'Mercy', cut: 'knit' } } }));
    fs.writeFileSync(path.join(d, 'steampunk-casual-plan.json'), JSON.stringify({ world: 'steampunk', cuts: [{ n: 5, ofam: 'game_cosplay', cosplay: { source: 'anime', game: 'frieren', character: 'Fern', cut: 'faithful' } }] }));
    const u = C.cosplayUsage([tmp]);
    assert.deepEqual(u.map(x => [x.source, x.card, x.world, x.character]).sort(), [['anime', 'seoul', 'steampunk', 'Fern'], ['game', 'seoul', 'fantasy', 'Mercy']], '원천 · 카드 · 세계');
    assert.deepEqual(Object.keys(C.cosplayTally(u, 'anime')), ['frieren']); assert.deepEqual(Object.keys(C.cosplayTally(u, 'game')), ['overwatch'], '원천마다 따로 센다');
    assert.equal(C.cosplayRow({ generation: { cosplay: { game: 'tekken_8', character: 'Asuka Kazama', cut: 'bodysuit' } } }).source, 'game', '옛 기록 = 게임');
    /* 옛 계획 칸(재단 열하나 · source 없음)은 그대로 규칙을 지킨다 */
    const cd = C.cardOf('seoul'); cd.world = 'cyberpunk';
    const old = C.plan(cd, TEN, [], { seed: 9, cosPick: { game: 'street_fighter_2', character: 'Chun-Li', cut: 'bodysuit', round: 1 } }).cuts;
    assert.deepEqual(C.check(old, cd, []), [], '옛 꼴 코스프레 칸(source 없음) 묶음 규칙');
    assert(C.record(cd, 'cyberpunk', old.find(C.isCosplay)).prompt.includes('a daring adult cosplay of Chun-Li from '), '옛 칸 지시문 — 게임 목록');
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
}
console.log('PASS 일상컷 코스프레: 두 목록 · 트리 옷 · 옷 특징 · 재단 무게 · 번갈아(카드 열두 × 세 세계) · 수영복 버전 물가 · 수위 낮춤 / 성인 묶음 · en / en_adult · 상징 소품 줄 · 원천마다 쓴 것 · 옛 기록');
