/* 지시문 묶음 = 생성기 화면 — tools/prompt-pack.cjs 가 쓴 기록의 저장값(storage)을 생성기에 넣으면 화면이 같은 지시문 · 같은 파일 이름을 만든다.
   도시 꼴(2026-11-19 Task 3 · 4): 서울 × 세 세계의 세계 그림 + 세계마다 일상 열한 장(2026-11-30, 계획기 tools/casual-plan.cjs — 생활 장면 ∪ 일반 장소, 게임 코스프레 · 자유 설계 칸 둘 포함, 2026-11-20).
   한 세계 그림은 외형 · 장면 · 실루엣 · 노출 · 덧붙임을 고친 설정으로, 일상 두 칸은 직접 입력 · 노출 낮추기로, 나머지는 기본 설정 그대로. 틀린 설정은 안 쓴다.
   Run: CHROMIUM_PATH=<chrome> NODE_PATH=<playwright 가 든 node_modules> node tests/prompt-pack-screen.cjs   (PORT 로 자리 바꾸기, 기본 8795) */
const assert = require('node:assert/strict'), http = require('node:http'), fs = require('node:fs'), path = require('node:path'), os = require('node:os');
const { chromium } = require('playwright');
const K = require('../tools/prompt-pack.cjs'), C = require('../tools/casual-plan.cjs');
const ROOT = path.resolve(__dirname, '..'), PORT = +(process.env.PORT || 8795), BASE = 'http://127.0.0.1:' + PORT;
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.webp': 'image/webp', '.png': 'image/png' };
const server = http.createServer((q, s) => {
  const p = decodeURIComponent(new URL(q.url, BASE).pathname), file = path.join(ROOT, p === '/' ? 'index.html' : p);
  if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { s.writeHead(404); return s.end(); }
  s.writeHead(200, { 'content-type': MIME[path.extname(file)] || 'application/octet-stream' }); fs.createReadStream(file).pipe(s);
});
(async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'prompt-pack-'));
  await new Promise(r => server.listen(PORT, r));
  const br = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
  try {
    let n = 0, casualSel = 0;
    const key = 'seoul', card = K.cardOf(key), dir = path.join(tmp, key);
    assert.deepEqual(card.worlds, ['fantasy', 'steampunk', 'cyberpunk'], '서울은 세 세계');
    fs.mkdirSync(dir);
    /* 일상 — 세계마다 계획기 열한 장(2026-11-30, 씨앗 21, 앞 세계 묶음이 다음 세계 겹침 검사에) */
    const plans = [], planned = [], TEN = Array.from({ length: C.CASUAL_N }, (_, i) => i + 1);
    for (const pw of card.worlds) {
      const pc = C.cardOf(key); pc.world = pw;
      const res = C.plan(pc, TEN, [], { seed: 21, others: planned, recent: ['a test place — standing'] }), f = path.join(tmp, 'plan-' + pw + '.json');
      planned.push(...res.cuts);
      fs.writeFileSync(f, JSON.stringify({ card: key, world: pw, seed: 21, tree: 2, style: C.STYLE, required: res.required, slots: TEN, cuts: res.cuts }));
      plans.push(f);
    }
    const set = K.initSettings(card, plans), w = 'cyberpunk';
    const cs = Object.keys(set.casual); set.casual[cs[1]].custom = 'Her right hand rests on the counter; her left hand holds her hair back.'; set.casual[cs[1]].why = '검사';
    set.casual[cs[2]].exposure = 'low'; set.casual[cs[2]].why = '필터 거절 뒤 노출 낮추기 검사';
    set.worlds[w].look.params = { 'hair color': '#8a8f99', hairstyle: '__custom__', hairstyle_custom: 'a low braided knot' };
    set.worlds[w].notes = { custom: 'rain sliding off a neon awning' }; set.worlds[w].shot = { scene: 'alley', time: 'night', pose: 'kneel', frame: 'long_raincoat' }; set.worlds[w].why = '검사';
    set.worlds[w].look.exposure = 'moderate';
    fs.writeFileSync(path.join(dir, 'settings.json'), JSON.stringify(set));
    const log = console.log; console.log = () => {};
    try { assert.equal(K.build(dir), 0, key + ' build'); } finally { console.log = log; }
    const list = K.slots(card, plans.map(f => JSON.parse(fs.readFileSync(f, 'utf8'))));
    assert.equal(list.length, card.worlds.length * 13, '세계마다 세계 그림 1안 · 2안 + 일상 열한 장(2026-11-29 — 옛 판에서 그린 서울도 2안 · 2026-11-30 열한 장)');
    assert.equal(list.filter(s => s.cut && C.isCosplay(s.cut)).length, card.worlds.length, '세계마다 게임 코스프레 한 장');
    assert.equal(list.filter(s => s.cut && s.cut.sfree).length, card.worlds.length * 2, '세계마다 자유 설계 칸 둘(옷 자유 · 갈래 자유)');
    for (const s of list) {
      const rec = JSON.parse(fs.readFileSync(path.join(dir, K.fileOf(s, 'ui')), 'utf8'));
      assert.equal(fs.readFileSync(path.join(dir, K.fileOf(s, 'prompt')), 'utf8'), rec.prompt);
      assert(rec.atelier === 'city' && rec.file === key + '_' + s.world + '_' + rec.style + '_f' + (s.cut ? '_casual' + s.cut.n : '') + '.webp', s.slot + ' 기록 꼴 ' + rec.file);
      if (s.slot === cs[2]) assert(/, mostly covered, /.test(rec.prompt), '일상 노출 낮추기가 지시문에(Outfit 줄의 「mostly covered」)');
      if (s.slot === cs[1]) assert(rec.prompt.includes('Her right hand rests on the counter'), '일상 직접 입력이 지시문에');
      if (s.cut && !s.cut.sfree) { const ls = C.lifeOf(s.cut.place); assert(ls ? rec.prompt.includes(ls.worlds[s.world].en.replace(/\.$/, '')) : rec.prompt.includes('\nPlace: '), s.slot + ' 그 장면의 그 세계 글 · 일반 장소 글'); }
      if (s.cut && C.isCosplay(s.cut)) assert(rec.prompt.includes(s.cut.cosplay.character) && rec.storage.scenes[key].cosplay, s.slot + ' 코스프레 캐릭터가 지시문 · 저장값에');
      if (!s.cut && s.world === w) assert(/Exposure \(moderate\)/.test(rec.prompt) && rec.prompt.includes('a low braided knot') && rec.prompt.includes('rain sliding off a neon awning'), '고친 설정이 지시문에');
      const ctx = await br.newContext({ viewport: { width: 344, height: 882 } });
      await ctx.addInitScript(v => { if (!sessionStorage.getItem('__seeded')) { localStorage.setItem('city_studio_v1', v); sessionStorage.setItem('__seeded', '1'); } }, JSON.stringify(rec.storage));
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, r => r.abort());
      const page = await ctx.newPage();
      await page.goto(BASE + '/prompt.html?card=' + key + '&o=' + rec.storage.out + '&world=' + s.world);
      await page.waitForFunction(() => window.AtelierStudio && window.AtelierStudio.prompt && window.AtelierStudio.prompt().length > 0);
      assert.equal(await page.evaluate(() => window.AtelierStudio.prompt()), rec.prompt, key + ' ' + s.slot + ' 화면과 묶음 지시문이 다르다');
      assert.equal(await page.locator('#file-name, .hres .file').first().textContent().then(x => x.includes(rec.file)), true, s.slot + ' 화면 파일 이름');
      assert.equal(await page.evaluate(() => window.AtelierStudio.state().casualN || 1), s.cut ? s.cut.n : rec.storage.casualN || 1, s.slot + ' 일상 번호');
      /* 일상 번호 고르개(2026-11-30) — 묶음 열한 장이 다 고르개에(전엔 아홉까지), 지금 번호가 골라져 있다 */
      /* 덧붙임 칸에 번호 고르개 — 마지막 장면 컷(9번, 자유 설계 칸엔 덧붙임 칸이 없다)에서 그 칸을 연다(폰 화면엔 칸 단추가 숨어 있어 data-open 단추를 눌러 준다 — 화면의 누름 처리 그대로) */
      if (s.cut && !s.cut.sfree && s.cut.n === C.CASUAL_N - 2) await page.evaluate(() => { const b = document.createElement('button'); b.dataset.open = 'notes'; document.body.appendChild(b); b.click(); b.remove(); });
      if (s.cut && await page.locator('select[data-casualn]').count()) { const ov = await page.locator('select[data-casualn] option').evaluateAll(os => os.map(o => +o.value));
        assert.deepEqual(ov, TEN, s.slot + ' 일상 번호 고르개 1 ~ ' + C.CASUAL_N); if (s.cut.n <= C.CASUAL_N) assert.equal(+(await page.locator('select[data-casualn]').inputValue()), s.cut.n, s.slot + ' 고르개 번호'); casualSel++; }
      await ctx.close(); n++;
    }
    /* 우리 2안(2026-11-29) — 2안이 있는 카드는 세계마다 <세계>-prompt.txt(1안) · <세계>-prompt2.txt(2안), 2안 저장값(look.variant 2)을 생성기에 넣어도 같은 지시문 */
    const ak = K.cardOf('honolulu'), adir = path.join(tmp, 'alt');
    fs.mkdirSync(adir); fs.writeFileSync(path.join(adir, 'settings.json'), JSON.stringify(K.initSettings(ak, [])));
    { const log2 = console.log; console.log = () => {}; try { assert.equal(K.build(adir), 0, 'honolulu build'); } finally { console.log = log2; } }
    const alist = K.slots(ak, []);
    assert.equal(alist.length, ak.worlds.length * 2, '세계마다 1안 · 2안');
    assert(fs.readFileSync(path.join(adir, 'INDEX.md'), 'utf8').includes('| fantasy | 3 | 우리 2안 | fantasy-prompt2.txt | ours2 |'), 'INDEX 여섯 장 표');
    for (const s of alist) {
      const rec = JSON.parse(fs.readFileSync(path.join(adir, K.fileOf(s, 'ui')), 'utf8'));
      assert.equal(fs.readFileSync(path.join(adir, K.fileOf(s, 'prompt')), 'utf8'), rec.prompt);
      assert.equal(rec.variant, s.variant, s.slot + ' 기록의 안');
      const ctx = await br.newContext({ viewport: { width: 344, height: 882 } });
      await ctx.addInitScript(v => { if (!sessionStorage.getItem('__seeded')) { localStorage.setItem('city_studio_v1', v); sessionStorage.setItem('__seeded', '1'); } }, JSON.stringify(rec.storage));
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, r => r.abort());
      const page = await ctx.newPage();
      await page.goto(BASE + '/prompt.html?card=honolulu&o=world&world=' + s.world);
      await page.waitForFunction(() => window.AtelierStudio && window.AtelierStudio.prompt && window.AtelierStudio.prompt().length > 0);
      assert.equal(await page.evaluate(() => window.AtelierStudio.prompt()), rec.prompt, 'honolulu ' + s.slot + ' 화면과 묶음 지시문이 다르다(2안)');
      await ctx.close(); n++;
    }
    /* 틀린 칸은 아무것도 안 쓴다 — 옛 세계 mecha 칸도 */
    const bad = path.join(tmp, 'bad');
    fs.mkdirSync(bad);
    const b = K.initSettings(card, []);
    b.worlds.fantasy.look.params = { 'hair color': 'not-a-value' }; b.worlds.steampunk.shot = { pose: 'nope' }; b.worlds.cyberpunk.notes = { custom: 'x' }; b.worlds.mecha = {};
    fs.writeFileSync(path.join(bad, 'settings.json'), JSON.stringify(b));
    const err = console.error, said = []; console.error = m => said.push(m);
    try { assert.equal(K.build(bad), 1); } finally { console.error = err; }
    assert(!fs.existsSync(path.join(bad, 'fantasy-prompt.txt')), '틀리면 쓰지 않는다');
    for (const re of [/hair color 의 값 not-a-value/, /shot\.pose 의 값 nope/, /worlds\.cyberpunk 에 직접 입력/, /worlds 에 없는 칸 mecha/]) assert(said.some(m => re.test(m)), re + ' 를 알린다');
    console.log(`PASS 지시문 묶음 ↔ 생성기 화면: 서울 ${n} 자리(일상 번호 고르개 ${casualSel} · 세계 그림 셋 + 세계마다 일상 열한 장 — 게임 코스프레 · 자유 설계 둘 포함, 고친 설정 셋)를 폰 화면(344×882)에 넣으면 같은 지시문 · 같은 파일 이름 · 같은 번호 · 틀린 설정(옛 mecha 칸 포함)은 안 쓴다`);
  } finally { await br.close(); server.close(); fs.rmSync(tmp, { recursive: true, force: true }); }
})().catch(e => { console.error(e); process.exit(1); });
