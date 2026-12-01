/* 전체 도감 탭(Task 9 — DESIGN.md 5절, 계획 Task 9 Step 1 · Review Focus 4) — 폴드 덮개 344×882 터치 + PC 1280.
   여섯 판(세계 × 밝기): 도시 10줄 · 줄마다 도시 상징 색 띠(palette.hex[0] 맨 위) · 세계 세 칸 + 일상컷 수 · 그림 없는 칸은 「그림 없음」 + 생성기 길 ·
   설계 전 도시(이제 없다 — 도쿄 · 뉴욕은 2026-11-20, 로마 · 파리 · 런던 · 베이징 · 이스탄불 · 카이로 · 리우데자네이루는 2026-11-21 설계, 「설계 전」 판은 설계표를 가로채 리우를 미정으로 되돌려 본다)는 「설계 전」 · 위 머리(설계된 도시 · 세계 그림 · 일상컷 수) · 세계 고르개는 그 세계 칸만 강조 · 44px · 넘침 0 · 대비 4.5 · 콘솔 0 · 장식 영어 대문자 없음.
   줄 누르기: 설계 전이면 짧은 안내(주소 그대로), 서울이면 ?city=seoul 무대 → 돌아오면 도감.
   가짜 등록부(data/img.json 을 가로채기 — 실제 파일은 고치지 않는다): 서울 판타지 세계 그림 + 일상컷 둘(오늘) · 스팀펑크 그림(어제) · 사이버펑크 그림(사흘 전), ?today= 로 날짜를 정한다 —
   작은 그림 칸 · 일상컷 수 · 새 그림 점(오늘 · 어제만) · 그림 칸 → 한 장 · 줄을 열면 점 꺼짐 · 새로 고쳐도 꺼진 채 · 「새 그림 모두 확인」 · 날짜가 지나면 점 없음.
   Run: CHROMIUM_PATH=<chrome> NODE_PATH=<playwright> ESM_DIR=<preact 사본> node tests/dex-screen.cjs   (SHOT_DIR 이 있으면 사진) */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const H = require('./lib/harness.cjs');
const D = JSON.parse(fs.readFileSync(path.join(H.ROOT, 'data/city-design.json'), 'utf8')), S = JSON.parse(fs.readFileSync(path.join(H.ROOT, 'data/style.json'), 'utf8'));
const WORLDS = ['fantasy', 'steampunk', 'cyberpunk'], READY = D.cities.filter(c => Object.keys(c.worlds || {}).length).map(c => c.key);
const LMC = D.cities.filter(c => READY.includes(c.key) && (c.landmarks || []).length), LMN = LMC.reduce((s, c) => s + c.landmarks.length, 0);   /* 랜드마크가 있는 설계된 도시 · 랜드마크 수 */
const TEXT = '.th-dex h2, .th-stats b, .th-stats span, .th-legend, .th-tk-cols span, .th-tk-name b, .th-tk-name small, .th-seat.is-empty, .th-count b, .th-count small, .th-new, .th-seat-n, .th-tab, .th-worlds button';
const rgb = hex => 'rgb(' + hex.match(/[0-9a-f]{2}/gi).map(x => parseInt(x, 16)).join(', ') + ')';
const smallTargets = p => p.$$eval('button, a, select', els => els.filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height && (r.width < 44 || r.height < 44); }).map(e => e.outerHTML.slice(0, 90)));
const calm = p => p.evaluate(() => Promise.all(document.getAnimations().filter(a => a.effect && a.effect.getTiming().iterations !== Infinity).map(a => a.finished.catch(() => {}))));
/* 가짜 등록부 */
const DAY = '2026-11-19', ST = S.default, F = n => 'seoul_' + n + '_' + ST + '_f.webp';
const FAKE = { img: { seoul: { byStyle: { [ST]: { byForm: {
  fantasy: { f: F('fantasy'), casual: { f: [F('fantasy').replace('.webp', '_casual1.webp'), F('fantasy').replace('.webp', '_casual2.webp')] } },
  steampunk: { f: F('steampunk') }, cyberpunk: { f: F('cyberpunk') } } } } } },
  added: { [F('fantasy')]: DAY, [F('fantasy').replace('.webp', '_casual1.webp')]: DAY, [F('fantasy').replace('.webp', '_casual2.webp')]: DAY, [F('steampunk')]: '2026-11-18', [F('cyberpunk')]: '2026-11-16' },
  count: 5, where: {} };
const HF = 'seoul-haechi_fantasy_' + ST + '_f';
const FAKE_LM = JSON.parse(JSON.stringify(FAKE)); FAKE_LM.added[HF + '_casual1.webp'] = DAY; FAKE_LM.img['seoul-haechi'] = { byStyle: { [ST]: { byForm: { fantasy: { f: HF + '.webp', casual: { f: [HF + '_casual1.webp', HF + '_casual2.webp'] } } } } } };
const fakeLM = [{ url: /\/data\/img\.json/, body: JSON.stringify(FAKE_LM), contentType: 'application/json' }];
const fake = [{ url: /\/data\/img\.json/, body: JSON.stringify(FAKE), contentType: 'application/json' }];
/* 설계 전 판 — 설계표 사본에서 리우만 미정({})으로(2026-11-21 리우까지 열 곳 모두 설계) */
const DPRE = JSON.parse(JSON.stringify(D)); DPRE.cities.find(c => c.key === 'rio').worlds = {};
const PRE = [{ url: /\/data\/city-design\.json/, body: JSON.stringify(DPRE), contentType: 'application/json' }];
const newSeats = p => p.$$eval('.th-ticket .th-seat .th-new', es => es.map(e => e.closest('.th-ticket').dataset.city + ':' + e.closest('.th-seat').dataset.world));

(async () => {
  const srv = await H.serve(), br = await H.launch(), fonts = !!process.env.SHOT_DIR;
  /* 등록부는 늘 빈 것으로(2026-11-20 — GPT 가 서울 사이버펑크를 올려 진짜 등록부가 차기 시작했다. 그림 있는 판은 칸마다 따로 fulfill) */
  const EMPTY_IMG = { url: /\/data\/img\.json/, body: JSON.stringify({ img: {}, added: {}, count: 0, where: {} }), contentType: 'application/json' };
  const open = (url, o = {}) => H.open(br, srv.base, url, Object.assign({ touch: true, fonts }, o, { fulfill: (o.fulfill || []).concat(EMPTY_IMG) }));
  let checks = 0;
  try {
    /* 여섯 판 — 등록부 그대로(비어 있다: Review Focus 4 — 그림이 하나도 없는 도시) */
    for (const w of WORLDS) for (const t of ['dark', 'light']) {
      const o = await open('/index.html?tab=dex&w=' + w), p = o.page, at = w + '-' + t;
      if (t === 'light') { await p.evaluate(() => localStorage.setItem('city_room_v1', 'light')); await p.reload(); }
      await p.waitForSelector('.th-ticket'); await p.evaluate(() => document.fonts.ready); await calm(p);
      assert.equal(await p.getAttribute('.th-tab[data-tab="dex"]', 'aria-current'), 'page', at + ' 도감 탭');
      assert.equal(await p.locator('.th-worlds button').count(), 3, at + ' 세계 고르개'); assert.equal(await p.locator('.th-head .tb-open').count(), 1, at + ' 도구 단추');
      const rows = await p.$$eval('.th-ticket', ts => ts.map(t => ({ city: t.dataset.city, stub: getComputedStyle(t.querySelector('.th-stub')).backgroundImage, name: t.querySelector('.th-tk-name b').textContent,
        country: t.querySelector('.th-tk-name small').textContent, seats: [...t.querySelectorAll('.th-seat')].map(s => ({ w: s.dataset.world, cls: s.className, tag: s.tagName, href: s.getAttribute('href'), text: s.textContent })),
        count: t.querySelector('.th-count b').textContent })));
      assert.deepEqual(rows.map(r => r.city), D.cities.map(c => c.key), at + ' 도시 10줄(설계표 차례)');
      for (const r of rows) {
        const c = D.cities.find(x => x.key === r.city);
        assert(r.stub.startsWith('linear-gradient(' + rgb(c.palette.hex[0])), at + ' ' + r.city + ' 색 띠 = palette.hex[0] ' + r.stub.slice(0, 60));
        c.palette.hex.forEach(x => assert(r.stub.includes(rgb(x)), at + ' ' + r.city + ' 띠에 상징 색 셋'));
        assert.equal(r.name, c.ko); assert.equal(r.country, c.country);
        assert.deepEqual(r.seats.map(s => s.w), WORLDS, at + ' ' + r.city + ' 세계 세 칸');
        assert.equal(r.count, '0', at + ' 일상컷 수 0');
        for (const s of r.seats) {
          assert.equal(/is-cur/.test(s.cls), s.w === w, at + ' 고른 세계 칸만 강조 ' + r.city + ':' + s.w);
          if (READY.includes(r.city)) {
            assert(/is-empty/.test(s.cls) && s.tag === 'A' && s.href === 'prompt.html?card=' + r.city + '&o=world&world=' + s.w, at + ' 그림 없음 → 생성기 길 ' + JSON.stringify(s));
            assert.equal(s.text.replace(/\s/g, ''), '그림없음');
          } else { assert(/is-pre/.test(s.cls) && s.tag === 'SPAN' && !s.href, at + ' 설계 전 칸 ' + r.city); assert.equal(s.text.replace(/\s/g, ''), '설계전'); }
        }
      }
      assert.deepEqual(READY, ['seoul', 'tokyo', 'beijing', 'paris', 'london', 'rome', 'newyork', 'istanbul', 'cairo', 'rio', 'busan', 'bangkok', 'barcelona', 'sydney', 'mexicocity', 'daejeon', 'venice', 'prague', 'dubai', 'hongkong', 'sanfrancisco', 'vienna', 'edinburgh', 'kyoto', 'capetown', 'moscow', 'buenosaires', 'havana', 'marrakech', 'reykjavik', 'taipei', 'lisbon', 'berlin', 'gyeongju', 'lasvegas', 'amsterdam', 'budapest', 'seville', 'hanoi', 'osaka', 'jaipur', 'neworleans', 'vancouver', 'cusco', 'honolulu'], '설계된 도시는 마흔다섯 곳 모두(암스테르담 · 부다페스트 · 세비야 · 하노이 · 오사카 · 자이푸르 · 뉴올리언스 · 밴쿠버 · 쿠스코 · 호놀룰루 2026-11-29 · 부에노스아이레스 · 아바나 · 마라케시 · 레이캬비크 · 타이베이 · 리스본 · 베를린 · 경주 · 라스베이거스 2026-11-27 · 빈 · 에든버러 · 교토 · 케이프타운 · 모스크바 2026-11-26 · 다섯 도시 2026-11-25 · 대전 2026-11-23 · 도쿄 · 뉴욕 2026-11-20 · 로마 · 파리 · 런던 · 베이징 · 이스탄불 · 카이로 · 리우데자네이루 2026-11-21)');
      assert.deepEqual(await p.$$eval('.th-stats b', bs => bs.map(b => b.textContent.replace(/\s/g, ''))), [READY.length + '/45', '0/135', '0/' + LMN * 3, '0'], at + ' 위 머리(랜드마크 그림 칸 더함 — 2026-12-01)');
      assert.match(await p.textContent('.th-stats div:nth-child(3) span'), new RegExp('^랜드마크 ' + LMN + '곳'), at + ' 랜드마크 수');
      assert.equal(await p.locator('.th-lm').count(), 0, at + ' 랜드마크 줄은 접혀 있다(도시만)');
      assert.equal(await p.locator('.th-new').count(), 1, at + ' 새 그림 점은 범례 하나뿐');
      assert.match(await p.getAttribute('.th-tk-cols span.is-cur', 'style'), new RegExp('--w-' + w + '\\)'), at + ' 고른 세계 머리 강조');
      assert.deepEqual(await smallTargets(p), [], at + ' 44px');
      assert(await H.noOverflow(p), at + ' 가로 넘침');
      for (const [txt, c] of await H.contrast(p, TEXT)) assert(c >= 4.5, at + ' 대비 ' + c + ' — ' + txt);
      assert(!/[A-Z]{3,}/.test(await p.evaluate(() => document.body.innerText)), at + ' 장식 영어 대문자');
      if ((w === 'fantasy' && t === 'dark') || (w === 'cyberpunk' && t === 'light')) await H.shot(p, 'dex-' + at);
      assert.deepEqual(o.errors, [], at + ' 콘솔'); checks += 14; await o.ctx.close();
    }

    /* 줄 누르기 — 설계 전은 짧은 안내, 서울은 무대(돌아오면 도감). 2026-11-21 리우까지 열 곳이 다 설계돼 설계표(data/city-design.json)를 가로채 리우를 미정({})으로 되돌린다 — 실제 파일은 안 고친다 */
    { const o = await open('/index.html?tab=dex&w=fantasy', { fulfill: PRE }), p = o.page; await p.waitForSelector('.th-ticket');
      for (const wk of WORLDS) { const c = await p.getAttribute('.th-ticket[data-city="rio"] .th-seat[data-world="' + wk + '"]', 'class'); assert(/is-pre/.test(c), '가로챈 설계표 — 리우 ' + wk + ' 설계 전 칸'); }
      assert.deepEqual(await p.$$eval('.th-stats b', bs => bs.map(b => b.textContent.replace(/\s/g, ''))).then(x => x[0]), (READY.length - 1) + '/45', '가로챈 설계표 — 설계된 도시 마흔넷(리우만 비움)');
      await p.tap('.th-ticket[data-city="rio"] .th-seat[data-world="steampunk"]');   /* 설계 전 예 — 사본의 리우 */
      assert.match(await p.textContent('.th-ticket[data-city="rio"] .th-tk-note'), /리우데자네이루.*설계 전/, '설계 전 줄 — 짧은 안내');
      assert.equal(await p.evaluate(() => location.search), '?tab=dex&w=fantasy', '설계 전 줄은 주소 그대로');
      await p.tap('.th-ticket[data-city="rio"] .th-tk-name'); assert.equal(await p.locator('.th-tk-note').count(), 0, '다시 누르면 안내 닫힘');
      await p.tap('.th-ticket[data-city="seoul"] .th-count');
      await p.waitForSelector('.th-role'); assert.equal(await p.locator('.th-role').count(), 3, '서울 무대 세 칸');
      assert.equal(await p.evaluate(() => location.search), '?tab=dex&city=seoul&w=fantasy');
      assert.equal(await p.textContent('.th-back'), '← 전체 도감');
      await p.tap('.th-back'); await p.waitForSelector('.th-ticket');
      assert.equal(await p.evaluate(() => location.search), '?tab=dex&w=fantasy', '돌아오면 도감');
      /* 세계 고르개 — 도감은 세 세계를 다 보이고 강조만 옮긴다 */
      await p.tap('.th-worlds [data-world="cyberpunk"]');
      assert.deepEqual(await p.$$eval('.th-ticket[data-city="seoul"] .th-seat', ss => ss.map(s => s.classList.contains('is-cur'))), [false, false, true], '세계 고르개 → 그 칸 강조');
      assert.equal(await p.locator('.th-seat').count(), D.cities.length * 3, '세 세계 다');
      assert.deepEqual(o.errors, [], '줄 누르기 콘솔'); checks += 9; await o.ctx.close(); }

    /* 랜드마크 일상컷은 그 도시 줄 일상컷 수에 더한다 */
    { const o = await open('/index.html?tab=dex&today=' + DAY, { fulfill: fakeLM }), p = o.page; await p.waitForSelector('.th-ticket');
      assert.equal(await p.textContent('.th-ticket[data-city="seoul"] .th-count b'), '4', '서울 일상컷 = 도시 2 + 해치 2');
      await p.tap('.th-head .tb-open'); assert.equal(await p.textContent('.tb-seen'), '새 그림 모두 확인 5', '랜드마크 새 일상컷도 센다(도시 넷 + 해치 하나)'); checks += 2; await o.ctx.close(); }
    /* 랜드마크 새 그림 표시(2026-11-22) — 도감 서울 줄 이름 밑 「랜드마크 새」 · 도시 무대 해치 판타지 칸 점(도시를 열어도 안 꺼짐) · 해치 그림을 열면 꺼짐 */
    { const o = await open('/index.html?tab=dex&today=' + DAY, { fulfill: fakeLM }), p = o.page; await p.waitForSelector('.th-ticket');
      assert.equal(await p.textContent('.th-ticket[data-city="seoul"] .th-new-mark'), '랜드마크 새', '도감 서울 줄 — 랜드마크 새');
      assert.equal(await p.locator('.th-new-mark').count(), 1, '랜드마크 새는 서울 줄 하나뿐');
      await p.tap('.th-ticket[data-city="seoul"] .th-tk-name'); await p.waitForSelector('.th-marks');
      assert.equal(await p.locator('.th-mark[data-card="seoul-haechi"] .th-mark-fig .th-new').count(), 1, '무대 해치 칸에 새 점 — 도시를 열어도 안 꺼짐');
      assert.deepEqual(await smallTargets(p), [], '랜드마크 줄 44px'); assert(await H.noOverflow(p), '랜드마크 점 넘침 없음');
      await p.tap('.th-mark[data-card="seoul-haechi"] .th-mark-fig'); await p.waitForSelector('.th-card'); await p.waitForFunction(() => /seoul-haechi_/.test(localStorage.getItem('city_seen_v1') || ''));
      await p.goto(srv.base + '/index.html?tab=dex&today=' + DAY); await p.waitForSelector('.th-ticket');
      assert.equal(await p.locator('.th-new-mark').count(), 0, '해치를 열면 랜드마크 새가 꺼진다');
      assert.deepEqual(o.errors, [], '랜드마크 새 콘솔'); checks += 6; await o.ctx.close(); }

    /* 화풍 고르개(2026-11-29 기본 화풍 새 판 — 사용자 「화풍 버전을 올리면 이전 이미지는 화풍 셀렉트에 따라서, 어차피 옮겨가서 비워도 괜찮을거 같아」):
       칸은 고른 화풍 그림만(비우면 기본 = 새 판) · 옛 판은 고르개로 · 주소 st · 옛 판 그림을 바로 열면 그 판의 줄 · 새 판이 비면 짧은 안내 */
    { const OLD = 'kr_drawn_rim_dewy', G = (w, st) => 'seoul_' + w + '_' + st + '_f.webp';
      assert(S.styles[OLD] && OLD !== ST, '옛 판이 살아 있다');
      const oldB = { byForm: Object.fromEntries(WORLDS.map(w => [w, { f: G(w, OLD), ...(w === 'fantasy' ? { casual: { f: [G(w, OLD).replace('.webp', '_casual1.webp'), G(w, OLD).replace('.webp', '_casual2.webp')] } } : {}) }])) };
      const both = { img: { seoul: { byStyle: { [ST]: { byForm: { fantasy: { f: G('fantasy', ST) } } }, [OLD]: oldB } } }, added: {}, count: 6, where: {} };
      const onlyOld = { img: { seoul: { byStyle: { [OLD]: oldB } } }, added: {}, count: 5, where: {} };
      const fx = j => [{ url: /\/data\/img\.json/, body: JSON.stringify(j), contentType: 'application/json' }];
      const seatsOf = p => p.$$eval('.th-ticket[data-city="seoul"] .th-seat', ss => ss.map(s => ((s.querySelector('img') || {}).src || '').split('/').pop() || (s.classList.contains('is-empty') ? '-' : '?')));
      const o = await open('/index.html?tab=dex&w=fantasy', { fulfill: fx(both) }), p = o.page; await p.waitForSelector('.th-dex-style select');
      assert.equal(await p.inputValue('.th-dex-style select'), ST, '고르개 기본 = 새 판');
      const opts = await p.$$eval('.th-dex-style option', os => os.map(x => ({ v: x.value, t: x.textContent })));
      assert.deepEqual(opts.map(x => x.v), [ST, OLD], '고를 것 — 기본(새 판) · 그림 있는 옛 판');
      assert(/^기본 · 1장 · .*2판$/.test(opts[0].t) && /^3장 · /.test(opts[1].t) && !/[A-Z]{3,}/.test(opts.map(x => x.t).join()), '고르개 글 ' + JSON.stringify(opts));
      assert.deepEqual(await seatsOf(p), [G('fantasy', ST), '-', '-'], '새 판 칸만 — 옛 판 그림으로 채우지 않는다');
      assert.deepEqual(await p.$$eval('.th-stats b', bs => bs.map(b => b.textContent.replace(/\s/g, ''))).then(x => x.slice(1)), ['1/135', '0/' + LMN * 3, '0'], '위 머리도 고른 화풍');
      assert.equal(await p.locator('.th-dex-style-empty').count(), 0, '새 판에 그림이 있으면 안내 없음');
      assert.deepEqual(await smallTargets(p), [], '고르개 44px'); assert(await H.noOverflow(p), '고르개 넘침 없음');
      await p.selectOption('.th-dex-style select', OLD);
      await p.waitForFunction(o => new URLSearchParams(location.search).get('st') === o, OLD);
      assert.deepEqual(await seatsOf(p), WORLDS.map(w => G(w, OLD)), '옛 판을 고르면 옛 판 그림');
      assert.equal(await p.textContent('.th-ticket[data-city="seoul"] .th-count b'), '2', '일상컷 수도 옛 판');
      await p.tap('.th-ticket[data-city="seoul"] .th-tk-name'); await p.waitForSelector('.th-role');
      assert.deepEqual(await p.$$eval('.th-role .th-fig img', is => is.map(i => i.src.split('/').pop())), WORLDS.map(w => G(w, OLD)), '도시 무대도 고른 화풍(전역 st)');
      await p.tap('.th-back'); await p.waitForSelector('.th-dex-style select');
      await p.selectOption('.th-dex-style select', ST);
      await p.waitForFunction(() => !new URLSearchParams(location.search).get('st'));
      assert.deepEqual(await seatsOf(p), [G('fantasy', ST), '-', '-'], '기본으로 돌아오면 주소에서 st 가 빠지고 새 판');
      /* 즐겨찾기 · 주소로 옛 판 그림을 바로 열면(st 없이) 그 판의 줄 — 세계 그림 셋 + 일상컷 둘 */
      await p.goto(srv.base + '/index.html?tab=dex&city=seoul&card=seoul&pic=' + encodeURIComponent(G('fantasy', OLD))); await p.waitForSelector('.th-card');
      assert(/\/seoul_fantasy_kr_drawn_rim_dewy_f\.webp$/.test(await p.getAttribute('.th-card figure img', 'src')) && (await p.textContent('.th-card-n')).trim() === '1 / 5', '옛 판 한 장 — 옛 판 줄');
      assert.deepEqual(o.errors, [], '화풍 고르개 콘솔'); checks += 15; await o.ctx.close();
      const q = await open('/index.html?tab=dex&w=fantasy', { fulfill: fx(onlyOld) }), pq = q.page; await pq.waitForSelector('.th-dex-style-empty');
      assert.equal(await pq.inputValue('.th-dex-style select'), ST, '새 판이 비어도 기본은 새 판');
      assert(/^기본 · 0장 · /.test(await pq.textContent('.th-dex-style option[value="' + ST + '"]')), '비어 있는 새 판 0장');
      assert.deepEqual(await seatsOf(pq), ['-', '-', '-'], '새 판이 비면 칸도 빈다(옛 판으로 채우지 않는다)');
      assert.match(await pq.textContent('.th-dex-style-empty'), /아직 없다/, '비었다는 짧은 안내');
      for (const [txt, c] of await H.contrast(pq, '.th-dex-style, .th-dex-style select, .th-dex-style-empty')) assert(c >= 4.5, '고르개 대비 ' + c + ' — ' + txt);
      assert.deepEqual(q.errors, [], '빈 새 판 콘솔'); checks += 5; await q.ctx.close(); }

    /* 가짜 등록부 — 그림 · 일상컷 · 새 그림 점 · 열면 꺼짐 · 새로 고쳐도 · 한 장 */
    { const o = await open('/index.html?tab=dex&w=fantasy&today=' + DAY, { fulfill: fake }), p = o.page; await p.waitForSelector('.th-seat.has-pic'); await p.evaluate(() => document.fonts.ready);
      const seats = await p.$$eval('.th-ticket[data-city="seoul"] .th-seat', ss => ss.map(s => ({ w: s.dataset.world, tag: s.tagName, img: (s.querySelector('img') || {}).src || '', n: (s.querySelector('.th-seat-n') || {}).textContent || '' })));
      WORLDS.forEach((w, i) => { assert.equal(seats[i].tag, 'BUTTON', w + ' 그림 칸'); assert(seats[i].img.endsWith('/thumb/' + F(w)), w + ' 작은 그림 ' + seats[i].img); });
      assert.deepEqual(seats.map(s => s.n), ['2', '', ''], '세계별 일상컷 수');
      assert.equal(await p.textContent('.th-ticket[data-city="seoul"] .th-count b'), '2', '서울 일상컷 수');
      assert.deepEqual(await p.$$eval('.th-stats b', bs => bs.map(b => b.textContent.replace(/\s/g, ''))), [READY.length + '/45', '3/135', '0/' + LMN * 3, '2'], '위 머리 — 설계된 도시 · 그림 셋 · 랜드마크 그림 없음 · 일상컷 둘');
      assert.deepEqual(await newSeats(p), ['seoul:fantasy', 'seoul:steampunk'], '새 그림 점 — 오늘 · 어제만(사흘 전 사이버펑크는 아님)');
      assert.deepEqual(await smallTargets(p), [], '그림 칸 44px'); assert(await H.noOverflow(p), '그림 칸 넘침');
      for (const [txt, c] of await H.contrast(p, '.th-new, .th-seat-n, .th-count b')) assert(c >= 4.5, '새 점 대비 ' + c + ' — ' + txt);
      await calm(p); await H.shot(p, 'dex-fake-fantasy-dark');
      // 도구 상자 수
      await p.tap('.th-head .tb-open'); assert.equal(await p.textContent('.tb-seen'), '새 그림 모두 확인 4', '새 그림 넷(세계 그림 둘 · 일상컷 둘)');
      await p.keyboard.press('Escape'); await p.waitForSelector('.tb-sheet', { state: 'detached' });
      // 그림 칸 → 한 장, 줄(무대)을 열었으니 점 꺼짐
      await p.tap('.th-ticket[data-city="seoul"] .th-seat[data-world="fantasy"]'); await p.waitForSelector('.th-card');
      assert.equal(await p.evaluate(() => location.search), '?tab=dex&city=seoul&card=seoul&pic=' + encodeURIComponent(F('fantasy')) + '&w=fantasy', '그림 칸 → 한 장');
      await p.goBack(); await p.waitForSelector('.th-ticket');
      assert.deepEqual(await newSeats(p), [], '열어 보면 점이 꺼진다');
      await p.reload(); await p.waitForSelector('.th-seat.has-pic');
      assert.deepEqual(await newSeats(p), [], '새로 고쳐도 꺼진 채');
      await p.tap('.th-head .tb-open'); assert.equal(await p.textContent('.tb-seen'), '새 그림 모두 확인 0'); assert(await p.locator('.tb-seen').isDisabled(), '없으면 누를 수 없다');
      assert.deepEqual(o.errors, [], '가짜 등록부 콘솔'); checks += 15; await o.ctx.close(); }

    /* 「새 그림 모두 확인」 · 날짜가 지나면 점 없음 */
    { const o = await open('/index.html?tab=dex&w=steampunk&today=' + DAY, { fulfill: fake }), p = o.page; await p.waitForSelector('.th-seat.has-pic');
      assert.equal((await newSeats(p)).length, 2, '새 기기 — 점 둘');
      await p.tap('.th-head .tb-open'); await p.tap('.tb-seen');
      assert.equal(await p.textContent('.tb-seen'), '새 그림 모두 확인 0', '모두 확인 뒤 0');
      assert.deepEqual(await smallTargets(p), [], '도구 상자 44px');
      await p.keyboard.press('Escape'); await p.waitForSelector('.tb-sheet', { state: 'detached' });
      assert.deepEqual(await newSeats(p), [], '모두 확인 — 점 꺼짐');
      await p.reload(); await p.waitForSelector('.th-seat.has-pic'); assert.deepEqual(await newSeats(p), [], '모두 확인 — 새로 고쳐도');
      const q = await o.ctx.newPage(); await q.goto(srv.base + '/index.html?tab=dex&today=2026-11-21'); await q.waitForSelector('.th-seat.has-pic');
      await q.evaluate(() => localStorage.removeItem('city_seen_v1')); await q.reload(); await q.waitForSelector('.th-seat.has-pic');
      assert.deepEqual(await newSeats(q), [], '이틀 지나면 새 그림 아님');
      assert.deepEqual(o.errors, [], '모두 확인 콘솔'); checks += 6; await o.ctx.close(); }

    /* 전체 도감의 랜드마크(2026-12-01 — 사용자 「그 도시에 안들어가더라도 랜드마크 이미지를 볼 수 있는 도감방식」):
       도시마다 접기 단추 「랜드마크 n · 그림 p」 · 펴면 랜드마크 줄(세 칸 — 그림 → 한 장 · 그림 없음 → 생성기 card=<도시>-<랜드마크> · 새 점 · 일상컷 수) ·
       머리 보기 고르개 셋(도시만 · 랜드마크 펼치기 · 랜드마크만 — 주소 lm) · 한 장에 갔다 뒤로 와도 보기 · 펼친 도시 · 스크롤 그대로 · 세계 강조 · 화풍 · 44px · 넘침 0 */
    { const YS = 'daejeon-yuseongspa', YF = YS + '_cyberpunk_' + ST + '_f.webp', OLD = 'kr_drawn_rim_dewy';
      const L2 = JSON.parse(JSON.stringify(FAKE_LM)); L2.img[YS] = { byStyle: { [ST]: { byForm: { cyberpunk: { f: YF } } } } }; L2.img['seoul-gyeongbokgung'] = { byStyle: { [OLD]: { byForm: { steampunk: { f: 'seoul-gyeongbokgung_steampunk_' + OLD + '_f.webp' } } } } };
      const fx2 = [{ url: /\/data\/img\.json/, body: JSON.stringify(L2), contentType: 'application/json' }];
      const lmCards = p => p.$$eval('.th-lm', ls => ls.map(l => l.dataset.card));
      const mode = p => p.$$eval('.th-lm-mode button', bs => bs.filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.lm).join());
      const q = () => p.evaluate(() => location.search);
      const o = await open('/index.html?tab=dex&w=cyberpunk&today=' + DAY, { fulfill: fx2 }), p = o.page; await p.waitForSelector('.th-ticket');
      // 도시만(기본) — 접기 단추는 랜드마크가 있는 도시에만, 「랜드마크 n · 그림 p」
      assert.equal(await mode(p), 'city', '보기 기본 = 도시만');
      assert.deepEqual(await p.$$eval('.th-lm-toggle', bs => bs.map(b => b.dataset.city)), LMC.map(c => c.key), '접기 단추 — 랜드마크가 있는 도시만');
      assert.equal((await p.textContent('.th-lm-toggle[data-city="seoul"]')).replace(/^[\u25B8\u25BE]/, ''), '랜드마크 8 · 그림 1', '서울 — 여덟 곳 가운데 그림 있는 곳 하나(고른 화풍만 — 옛 판 경복궁은 안 센다)');
      assert.equal((await p.textContent('.th-lm-toggle[data-city="daejeon"]')).replace(/^[\u25B8\u25BE]/, ''), '랜드마크 3 · 그림 1');
      assert.deepEqual(await p.$$eval('.th-stats b', bs => bs.map(b => b.textContent.replace(/\s/g, ''))).then(x => x[2]), '2/' + LMN * 3, '위 머리 — 랜드마크 그림 둘(해치 · 유성온천)');
      assert.equal(await p.locator('.th-lm').count(), 0, '처음엔 접힘');
      // 도시 하나 펴기 — 그 도시 랜드마크 줄만, 주소 그대로
      await p.tap('.th-lm-toggle[data-city="seoul"]');
      assert.equal(await p.getAttribute('.th-lm-toggle[data-city="seoul"]', 'aria-expanded'), 'true', '서울 펼침');
      assert.deepEqual(await lmCards(p), D.cities.find(c => c.key === 'seoul').landmarks.map(l => 'seoul-' + l.key), '서울 랜드마크 여덟 줄(설계표 차례)');
      assert.equal(await q(), '?tab=dex&w=cyberpunk', '도시마다 접기는 주소를 안 바꾼다');
      const hs = await p.$$eval('.th-lm[data-card="seoul-haechi"] .th-seat', ss => ss.map(s => ({ tag: s.tagName, href: s.getAttribute('href'), cur: s.classList.contains('is-cur'), n: (s.querySelector('.th-seat-n') || {}).textContent || '', img: (s.querySelector('img') || {}).src || '', dot: !!s.querySelector('.th-new'), lazy: (s.querySelector('img') || {}).loading })));
      assert.equal(hs[0].tag, 'BUTTON'); assert(hs[0].img.endsWith('/thumb/' + HF + '.webp') && hs[0].lazy === 'lazy', '해치 판타지 작은 그림(늦게 읽기)'); assert.equal(hs[0].n, '2', '해치 판타지 일상컷 수'); assert(hs[0].dot, '해치 새 그림 점(오늘)');
      assert.deepEqual(hs.slice(1).map(x => x.href), ['prompt.html?card=seoul-haechi&o=world&world=steampunk', 'prompt.html?card=seoul-haechi&o=world&world=cyberpunk'], '그림 없음 → 생성기(랜드마크 카드)');
      assert.deepEqual(hs.map(x => x.cur), [false, false, true], '세계 고르개 강조도 랜드마크 칸에');
      assert.equal((await p.$$eval('.th-lm[data-card="seoul-gyeongbokgung"] .th-seat', ss => ss.map(s => s.tagName))).join(), 'A,A,A', '옛 판 경복궁은 기본 화풍에선 그림 없음');
      assert.equal(await p.textContent('.th-lm[data-card="seoul-haechi"] .th-count b'), '2', '해치 일상컷 수');
      assert.deepEqual(await newSeats(p), ['seoul:fantasy', 'seoul:steampunk'], '도시 표 점은 도시 그림만(랜드마크 점은 랜드마크 줄에)');
      assert.deepEqual(await smallTargets(p), [], '펼친 랜드마크 44px'); assert(await H.noOverflow(p), '펼친 랜드마크 넘침 0');
      for (const [txt, c] of await H.contrast(p, '.th-lm-name, .th-lm-toggle, .th-lm .th-seat.is-empty, .th-lm .th-count b, .th-lm-mode button, .th-stats span')) assert(c >= 4.5, '랜드마크 대비 ' + c + ' — ' + txt);
      await p.tap('.th-lm-toggle[data-city="seoul"]'); assert.equal(await p.locator('.th-lm').count(), 0, '다시 누르면 접힘');
      // 대전 펴고 깊이 내려가 랜드마크 칸 → 한 장 → 뒤로: 펼친 도시 · 스크롤 그대로
      await p.tap('.th-lm-toggle[data-city="daejeon"]'); await p.locator('.th-lm[data-card="' + YS + '"]').scrollIntoViewIfNeeded();
      await p.evaluate(() => scrollBy(0, 37)); const y0 = await p.evaluate(() => scrollY); assert(y0 > 600, '깊은 자리 ' + y0);
      await p.tap('.th-lm[data-card="' + YS + '"] .th-seat[data-world="cyberpunk"]'); await p.waitForSelector('.th-card');
      assert.equal(await q(), '?tab=dex&city=daejeon&card=' + YS + '&pic=' + encodeURIComponent(YF) + '&w=cyberpunk', '랜드마크 칸 → 한 장(city=도시 · card=랜드마크)');
      assert.match(await p.textContent('.th-card figcaption'), /대전 · 유성온천/, '한 장 = 그 랜드마크');
      await p.tap('.th-back'); await p.waitForSelector('.th-ticket');
      assert.equal(await q(), '?tab=dex&w=cyberpunk', '뒤로 — 도감');
      assert.equal(await p.getAttribute('.th-lm-toggle[data-city="daejeon"]', 'aria-expanded'), 'true', '뒤로 와도 대전은 펼친 채');
      assert.equal(await p.getAttribute('.th-lm-toggle[data-city="seoul"]', 'aria-expanded'), 'false', '서울은 접힌 채');
      assert(Math.abs(await p.evaluate(() => scrollY) - y0) <= 2, '뒤로 와도 그 자리 ' + y0 + ' → ' + await p.evaluate(() => scrollY));
      // 보기 고르개 — 랜드마크 펼치기: 모두 펴고(도시마다 펼침 기억은 비운다), 도시 하나 접기 · 주소 lm=open
      await p.evaluate(() => scrollTo(0, 0)); await p.tap('.th-lm-mode [data-lm="open"]');
      assert.equal(await q(), '?tab=dex&w=cyberpunk&lm=open', '펼치기 → 주소 lm=open'); assert.equal(await mode(p), 'open');
      assert.equal(await p.locator('.th-lm').count(), LMN, '랜드마크 모두 ' + LMN);
      assert.equal(await p.locator('.th-lm-toggle[aria-expanded="false"]').count(), 0, '접기 단추 모두 펼침');
      assert.equal(await p.locator('.th-ticket').count(), D.cities.length, '도시 표도 그대로');
      await p.tap('.th-lm-toggle[data-city="tokyo"]'); assert.equal(await p.locator('.th-lm').count(), LMN - 3, '펼치기에서도 도시 하나 접기');
      assert.deepEqual(await smallTargets(p), [], '펼치기 44px'); assert(await H.noOverflow(p), '펼치기 넘침 0');
      // 그 보기로 한 장 → 뒤로: 보기 · 접은 도쿄 그대로
      await p.locator('.th-lm[data-card="seoul-haechi"]').scrollIntoViewIfNeeded(); const y1 = await p.evaluate(() => scrollY);
      await p.tap('.th-lm[data-card="seoul-haechi"] .th-seat[data-world="fantasy"]'); await p.waitForSelector('.th-card');
      assert.equal(await q(), '?tab=dex&city=seoul&card=seoul-haechi&pic=' + encodeURIComponent(HF + '.webp') + '&w=cyberpunk&lm=open', '한 장 주소에도 lm');
      await p.goBack(); await p.waitForSelector('.th-ticket');
      assert.equal(await q(), '?tab=dex&w=cyberpunk&lm=open'); assert.equal(await mode(p), 'open', '뒤로 — 펼치기 그대로');
      assert.equal(await p.getAttribute('.th-lm-toggle[data-city="tokyo"]', 'aria-expanded'), 'false', '뒤로 — 접은 도쿄 그대로');
      assert(Math.abs(await p.evaluate(() => scrollY) - y1) <= 2, '뒤로 — 스크롤 그대로');
      assert.equal(await p.locator('.th-lm[data-card="seoul-haechi"] .th-new').count(), 0, '해치를 열었으니 새 점 꺼짐');
      // 랜드마크만 — 도시 표 없이 도시 머리 아래 랜드마크 줄, 칸 머리 「랜드마크」
      await p.tap('.th-lm-mode [data-lm="only"]');
      assert.equal(await q(), '?tab=dex&w=cyberpunk&lm=only'); assert.equal(await mode(p), 'only');
      assert.equal(await p.locator('.th-ticket').count(), 0, '랜드마크만 — 도시 표 없음');
      assert.deepEqual(await p.$$eval('.th-lm-group', gs => gs.map(g => g.dataset.city)), LMC.map(c => c.key), '도시 머리 — 랜드마크가 있는 도시만(설계표 차례)');
      assert.deepEqual(await lmCards(p), LMC.flatMap(c => c.landmarks.map(l => c.key + '-' + l.key)), '랜드마크 줄 모두(도시별로)');
      assert.equal(await p.textContent('.th-tk-cols span:nth-child(2)'), '랜드마크', '칸 머리');
      assert.equal(await p.textContent('.th-lm-group[data-city="seoul"] .th-lm-sum'), '랜드마크 8 · 그림 1');
      assert.deepEqual(await smallTargets(p), [], '랜드마크만 44px'); assert(await H.noOverflow(p), '랜드마크만 넘침 0');
      for (const [txt, c] of await H.contrast(p, '.th-lm-city b, .th-lm-city small, .th-lm-sum, .th-lm-name, .th-tk-cols span')) assert(c >= 4.5, '랜드마크만 대비 ' + c + ' — ' + txt);
      await p.reload(); await p.waitForSelector('.th-lm-group'); assert.equal(await mode(p), 'only', '새로 고쳐도 랜드마크만');
      await p.tap('.th-lm-group[data-city="daejeon"] .th-lm-city'); await p.waitForSelector('.th-role');
      assert.equal(await q(), '?tab=dex&city=daejeon&w=cyberpunk&lm=only', '도시 머리 → 그 도시 무대');
      await p.tap('.th-back'); await p.waitForSelector('.th-lm-group');
      // 화풍 고르개도 랜드마크 줄에 — 옛 판이면 경복궁 스팀펑크가 그림
      await p.selectOption('.th-dex-style select', OLD); await p.waitForFunction(o => new URLSearchParams(location.search).get('st') === o, OLD);
      assert.deepEqual(await p.$$eval('.th-lm[data-card="seoul-gyeongbokgung"] .th-seat', ss => ss.map(s => s.tagName)), ['A', 'BUTTON', 'A'], '옛 판 — 경복궁 스팀펑크 그림');
      assert.equal(await p.locator('.th-lm[data-card="seoul-haechi"] .th-seat.has-pic').count(), 0, '옛 판 — 해치(새 판 그림)는 그림 없음');
      assert.equal(await q(), '?tab=dex&w=cyberpunk&st=' + OLD + '&lm=only', '화풍 · 보기 같이');
      // 도시만으로 — 주소에서 lm 이 빠지고 펼친 도시 없음
      await p.tap('.th-lm-mode [data-lm="city"]');
      assert.equal(await q(), '?tab=dex&w=cyberpunk&st=' + OLD, '도시만 → 주소에서 lm 빠짐'); assert.equal(await p.locator('.th-lm').count(), 0, '도시만 — 모두 접힘(대전 펼침 기억은 보기를 바꿀 때 비운다)');
      assert.deepEqual(o.errors, [], '랜드마크 콘솔'); checks += 52; await o.ctx.close();
      /* 사진 — 폰 344 · PC 1280(기기 배율 2) */
      if (process.env.SHOT_DIR) {
        for (const [name, vp, url] of [['dex-lm-phone', H.COVER, '/index.html?tab=dex&w=fantasy&lm=open&today=' + DAY], ['dex-lm-desktop', H.WIDE, '/index.html?tab=dex&w=fantasy&lm=only&today=' + DAY]]) {
          const s2 = await open(url, { viewport: vp, scale: 2, touch: vp === H.COVER, fulfill: fx2 }); await s2.page.waitForSelector('.th-lm'); await s2.page.evaluate(() => document.fonts.ready); await calm(s2.page);
          await s2.page.screenshot({ path: path.join(process.env.SHOT_DIR, name + '.png'), fullPage: vp !== H.COVER }); await s2.ctx.close();
        }
      } }

    /* PC 1280 — 깨지지 않음 */
    { const o = await open('/index.html?tab=dex&w=fantasy&today=' + DAY, { viewport: H.WIDE, touch: false, fulfill: fake }), p = o.page; await p.waitForSelector('.th-seat.has-pic');
      assert.equal(await p.locator('.th-ticket').count(), D.cities.length); assert(await H.noOverflow(p), '1280 넘침');
      const box = await p.$$eval('.th-ticket', ts => ts.map(t => t.getBoundingClientRect()).map(r => [Math.round(r.width), Math.round(r.height)]));
      assert(box.every(([w, h]) => w === box[0][0] && h >= 52 && h < 80), '1280 표 한 장 꼴 ' + JSON.stringify(box));
      const nameFit = await p.$$eval('.th-tk-name b', bs => bs.every(b => b.scrollWidth <= b.clientWidth + 1));
      assert(nameFit, '도시 이름이 잘리지 않음');
      await H.shot(p, 'dex-1280');
      assert.deepEqual(o.errors, [], '1280 콘솔'); checks += 5; await o.ctx.close(); }
    /* 폴드 덮개에서도 이름이 잘리지 않음(리우데자네이루) */
    { const o = await open('/index.html?tab=dex&w=fantasy'), p = o.page; await p.waitForSelector('.th-ticket'); await p.evaluate(() => document.fonts.ready);
      assert(await p.$$eval('.th-tk-name b', bs => bs.every(b => b.scrollWidth <= b.clientWidth + 1)), '344 도시 이름이 잘리지 않음');
      await o.ctx.close(); checks += 1; }
  } finally { await br.close(); srv.close(); }
  console.log('PASS 도감: 여섯 판(10줄 · 색 띠 · 세 칸 · 그림 없음 → 생성기 · 설계 전 · 머리 · 세계 강조 · 44px · 넘침 · 대비 · 콘솔) · 줄 누르기 · 가짜 등록부(그림 · 일상컷 · 새 점 · 열면 꺼짐 · 새로 고침 · 모두 확인 · 날짜) · 화풍 고르개(새 판 · 옛 판 · 빈 새 판) · 랜드마크(접기 · 보기 셋 · 랜드마크 칸 → 한 장 · 뒤로 그대로 · 화풍 · 세계) · 1280 — ' + checks + '가지');
})().catch(e => { console.error(e); process.exit(1); });
