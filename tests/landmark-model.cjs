/* 랜드마크 모형(2026-12-22, lib/landmark-model.js · data/landmark-models.json) — 브라우저 검사.
   (a) 목록의 열쇠는 설계표에 있는 랜드마크, 근거 주소가 있다
   (b) 파리 무대에 모형 자리 하나, 모형 없는 도시(베네치아)엔 없다. 정지 그림이 먼저, glb 가 오면 캔버스
   (c) 끌면 돌아간다 · 화살표로도 · 움직임 끔이면 가만히 있다가 끌 때만
   (d) 세계를 바꾸면 캔버스는 그대로(다시 안 받는다), 색만 바뀐다
   (e) WebGL 없음 · glb 404 → 정지 그림 그대로, 정지 그림까지 없으면 자리째 숨는다
   (g) 도감 랜드마크 줄 · (h) 랜드마크 한 장 · (i) 도시 전경의 「모형」 단추 → 화면 가득 보기(lib/model-view.js)
   (j) 모형이 둘인 도시 — 고르는 단추 · 크게
   (f) 344×882 넘침 없음 · 무대를 떠나면 캔버스가 지워진다 · 콘솔 오류 0
   진짜 glb 가 옆 그림 저장소(../city-atelier-img)에 있으면 그것으로, 없으면 아주 작은 상자로 본다. */
const assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const H = require('./lib/harness.cjs');
const file = JSON.parse(fs.readFileSync(path.join(H.ROOT, 'data/landmark-models.json'), 'utf8')), list = file.models;
assert.deepEqual(Object.keys(file), ['note', 'models'], '모형 줄은 models 안에만');
const design = JSON.parse(fs.readFileSync(path.join(H.ROOT, 'data/city-design.json'), 'utf8'));
const keys = design.cities.flatMap(c => (c.landmarks || []).map(l => c.key + '-' + l.key));
for (const k in list) { assert(keys.includes(k), '설계표에 없는 랜드마크 ' + k); if (list[k].fact) assert(/^https:\/\//.test(list[k].src || ''), k + ' 근거 주소'); }

function box() {   /* 세모 하나 — 재질 frame */
  const bin = Buffer.alloc(36); [[-60, 0, 0], [60, 0, 0], [0, 330, 0]].flat().forEach((v, i) => bin.writeFloatLE(v, i * 4));
  const doc = { asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0 }], meshes: [{ primitives: [{ attributes: { POSITION: 0 }, material: 0 }] }], materials: [{ name: 'frame', doubleSided: true }],
    accessors: [{ bufferView: 0, componentType: 5126, count: 3, type: 'VEC3', min: [-60, 0, 0], max: [60, 330, 0] }], bufferViews: [{ buffer: 0, byteLength: 36 }], buffers: [{ byteLength: 36 }] };
  let j = Buffer.from(JSON.stringify(doc)); j = Buffer.concat([j, Buffer.alloc((4 - j.length % 4) % 4, 32)]);
  const u = (...a) => { const b = Buffer.alloc(a.length * 4); a.forEach((v, i) => b.writeUInt32LE(v, i * 4)); return b; };
  return Buffer.concat([u(0x46546C67, 2, 28 + j.length + bin.length), u(j.length, 0x4E4F534A), j, u(bin.length, 0x004E4942), bin]);
}
const real = path.join(H.ROOT, '..', 'city-atelier-img', 'models', 'landmark'), glbFile = path.join(real, 'paris-eiffeltower.glb');
const GLB = { url: /\/models\/landmark\/[^?]+\.glb/, body: fs.existsSync(glbFile) ? fs.readFileSync(glbFile) : box(), contentType: 'model/gltf-binary' };
const STILLS = ['fantasy', 'steampunk', 'cyberpunk'].filter(w => fs.existsSync(path.join(real, 'paris-eiffeltower-' + w + '.webp')))
  .map(w => ({ url: new RegExp('paris-eiffeltower-' + w + '\\.webp'), body: fs.readFileSync(path.join(real, 'paris-eiffeltower-' + w + '.webp')), contentType: 'image/webp' }));
/* 다른 모형 · 정지 그림도 있으면 제 것으로 */
if (fs.existsSync(real)) for (const f of fs.readdirSync(real)) if (!f.startsWith('paris-eiffeltower')) STILLS.unshift({ url: new RegExp('/models/landmark/' + f.replace('.', '\\.')), body: fs.readFileSync(path.join(real, f)), contentType: /glb$/.test(f) ? 'model/gltf-binary' : 'image/webp' });
const S = '.th-model-slot', live = p => p.waitForSelector(S + '[data-model="live"]', { timeout: 15000 });

(async () => {
  const s = await H.serve(), b = await H.launch(), errs = [];
  const open = async (url, opt) => { const o = await H.open(b, s.base, url, Object.assign({ fulfill: [...STILLS, GLB] }, opt)); await o.page.waitForSelector('.th-cast'); return o; };
  const snap = p => p.locator(S).screenshot().then(x => x.toString('base64'));
  try {
    /* 셋씩 나란히 — 소프트웨어로 그리는 검사 브라우저가 밀리지 않게 */
    const jobs = [
      async () => {   /* (b) (d) (f) */
        const o = await open('/index.html?city=paris&w=fantasy'), p = o.page;
        assert.equal(await p.locator('.th-model').count(), 1);
        assert.equal(await p.locator('.lm-still').count(), 1, '정지 그림이 먼저');
        await p.locator('.th-model').scrollIntoViewIfNeeded(); await live(p);
        assert(await H.noOverflow(p), '넘침');
        await H.shot(p, 'model-fantasy');
        for (const w of ['steampunk', 'cyberpunk']) {
          await p.locator('.th-worlds button[data-world="' + w + '"]').evaluate(x => x.click()); await p.waitForTimeout(1000);
          assert.equal(await p.locator('.lm-canvas').count(), 1, w + ' 캔버스 그대로');
          await p.locator('.th-model').scrollIntoViewIfNeeded(); await H.shot(p, 'model-' + w);
        }
        assert.equal(o.requests.filter(u => /\/models\/landmark\/.*\.glb/.test(u)).length, 1, 'glb 는 한 번만');
        await p.locator('.th-back').first().evaluate(x => x.click()); await p.waitForTimeout(200);
        assert.equal(await p.locator('.lm-canvas').count(), 0, '떠나면 지운다'); errs.push(...o.errors); await o.ctx.close();
      },
      async () => {   /* (c) */
        const o = await open('/index.html?city=paris&w=fantasy', { reduced: true }), p = o.page;
        await p.locator(S).scrollIntoViewIfNeeded(); await live(p); await p.waitForTimeout(300);
        const one = await snap(p); await p.waitForTimeout(400); assert.equal(await snap(p), one, '움직임 끔이면 가만히');
        const r = await p.locator(S).boundingBox(), y = Math.max(r.y, 0) + 60;
        await p.mouse.move(r.x + 200, y); await p.mouse.down(); await p.mouse.move(r.x + 90, y, { steps: 5 }); await p.mouse.up(); await p.waitForTimeout(200);
        const two = await snap(p); assert.notEqual(two, one, '끌면 돈다');
        await p.locator(S).focus(); await p.keyboard.press('ArrowRight'); await p.waitForTimeout(200); assert.notEqual(await snap(p), two, '화살표로 돈다');
        errs.push(...o.errors); await o.ctx.close();
      },
      async () => {   /* (b) 없는 도시 */
        const o = await open('/index.html?city=venice&w=fantasy'); assert.equal(await o.page.locator('.th-model').count(), 0); errs.push(...o.errors); await o.ctx.close();
      },
      ...[{ noWebGL: true }, { fulfill: [{ url: GLB.url, status: 404 }, ...STILLS] }].map(opt => async () => {   /* (e) */
        const o = await open('/index.html?city=paris&w=steampunk', opt), p = o.page;
        await p.locator('.th-model').scrollIntoViewIfNeeded(); await p.waitForTimeout(1500);
        assert.equal(await p.locator(S).getAttribute('data-model'), 'still'); assert(await p.locator('.lm-still').isVisible()); errs.push(...o.errors); await o.ctx.close();
      }),
      async () => {
        const o = await open('/index.html?city=paris&w=fantasy', { failURL: /\/models\/landmark\// }), p = o.page;
        await p.locator('.th-marks').scrollIntoViewIfNeeded(); await p.waitForTimeout(1200); assert.equal(await p.locator('.th-model').isVisible(), false, '둘 다 없으면 숨는다'); await o.ctx.close();
      },
      async () => {   /* (g) 도감 랜드마크 줄 → 화면 가득 → 세계 바꾸기 → Esc · (h) 랜드마크 한 장 */
        const o = await H.open(b, s.base, '/index.html?tab=dex&w=fantasy&lm=only', { touch: true, fulfill: [...STILLS, GLB] }), p = o.page;
        await p.waitForSelector('.th-lm'); assert.equal(await p.locator('.th-lm .lm-open').count(), Object.keys(list).length, '모형 있는 랜드마크에만 단추');
        const btn = p.locator('.th-lm[data-card="paris-eiffeltower"] .lm-open'); await btn.scrollIntoViewIfNeeded(); await H.shot(p, 'dex-row');
        const r = await btn.boundingBox(); assert(r.width >= 44 && r.height >= 44, '44px'); assert(await H.noOverflow(p), '도감 넘침');
        await btn.tap(); await p.waitForSelector('.lm-view'); await live(p); await p.waitForTimeout(200); await H.shot(p, 'view-fantasy');
        assert(await p.evaluate(() => { const c = document.querySelector('.lm-close').getBoundingClientRect(), t = document.querySelector('.lm-view .th-card-worlds button').getBoundingClientRect(), top = r => document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2).closest('.lm-view'); return !!top(c) && !!top(t) && t.bottom <= innerHeight; }), '맨 위에서 눌린다');
        await p.tap('.lm-view [data-world="cyberpunk"]'); await p.waitForTimeout(300); await H.shot(p, 'view-cyberpunk');
        assert.equal(await p.evaluate(() => document.documentElement.dataset.world), 'fantasy', '화면의 세계는 그대로');
        await p.keyboard.press('Escape'); await p.waitForSelector('.lm-view', { state: 'detached' });
        assert.equal(await p.evaluate(() => document.activeElement.classList.contains('lm-open')), true, '닫으면 단추로 돌아온다');
        await p.locator('.th-lm[data-card="paris-eiffeltower"] .th-seat.has-pic').first().tap(); await p.waitForSelector('.th-card .lm-open'); await H.shot(p, 'card'); const at = p.url();
        await p.tap('.th-card .lm-open'); await live(p); await p.keyboard.press('ArrowRight'); assert.equal(p.url(), at, '모형을 돌릴 때 장이 안 넘어간다');
        await p.tap('.lm-close'); await p.waitForSelector('.lm-view', { state: 'detached' }); errs.push(...o.errors); await o.ctx.close();
      },
      async () => {   /* (i) 전경이 있는 도시 무대 — 첫 화면에 단추 */
        const o = await open('/index.html?city=paris&w=steampunk', { touch: true }), p = o.page; assert.equal(await p.locator('.th-vista').count(), 1, '파리 전경');
        const r = await p.locator('.th-model-btn').boundingBox(); assert(r.y + r.height < 882 && r.height >= 44, '첫 화면에'); await H.shot(p, 'vista');
        await p.tap('.th-model-btn'); await p.waitForSelector('.lm-view .lm-canvas', { timeout: 15000 }); assert(await H.noOverflow(p)); await p.waitForTimeout(200); await H.shot(p, 'view-steampunk');
        await p.tap('.lm-close'); assert.equal(await p.locator('.lm-view').count(), 0); errs.push(...o.errors); await o.ctx.close();
      },
      async () => {   /* (j) 모형이 둘인 도시(런던) — 고르는 단추 · 휠로 크게 · 납작한 모형 */
        const o = await open('/index.html?city=london&w=fantasy'), p = o.page, n = Object.keys(list).filter(k => k.startsWith('london-')).length;
        assert.equal(await p.locator('.th-model .lm-pick button').count(), n); await p.locator('.th-model .lm-pick').scrollIntoViewIfNeeded(); await live(p);
        await p.locator('.th-model .lm-pick button').nth(1).click(); await live(p); assert.equal(await p.locator('.th-model').getAttribute('data-card'), 'london-towerbridge'); assert.equal(await p.locator('.th-model .lm-canvas').count(), 1, '바꾸면 앞 모형은 지운다');
        await p.locator('.th-model').scrollIntoViewIfNeeded(); await p.waitForTimeout(200); await H.shot(p, 'london-inline'); assert(await H.noOverflow(p), '런던 넘침');
        await p.locator('.th-model-btn').evaluate(x => x.click()); await p.locator('.lm-view [data-model-key="london-towerbridge"]').click();
        await p.waitForSelector('.lm-view .th-model-slot[data-model="live"]', { timeout: 15000 }); await p.waitForTimeout(200); await H.shot(p, 'london-view');
        assert(await p.locator('.lm-view button').evaluateAll(b => b.every(x => { const r = x.getBoundingClientRect(); return r.width >= 44 && r.height >= 44 && r.right <= innerWidth; })), '단추 44px');
        const box = await p.locator('.lm-view .th-model-slot').boundingBox(); await p.mouse.move(box.x + 100, box.y + 200); await p.mouse.wheel(0, -600); await p.waitForTimeout(200); await H.shot(p, 'london-zoom'); assert(await H.noOverflow(p), '크게 넘침'); assert.equal(await p.locator('.lm-view .lm-canvas').count(), 1);
        errs.push(...o.errors); await o.ctx.close();
      },
      async () => { const own = k => Object.keys(list).filter(x => x.split('-')[0] === k.split('-')[0]).length, only = Object.keys(list).find(k => own(k) === 1); if (!only) return;   // 모형이 하나뿐인 도시(없으면 볼 것 없음)
        const o = await open('/index.html?city=' + only.split('-')[0] + '&w=steampunk'), p = o.page; await p.locator('.th-model-btn').evaluate(x => x.click()); await p.waitForSelector('.lm-view .lm-canvas', { timeout: 15000 }); assert.equal(await p.locator('.lm-view .lm-pick').count(), 0, '하나면 고르는 단추 없음'); await p.waitForTimeout(200); await H.shot(p, 'single-view'); errs.push(...o.errors); await o.ctx.close(); }
    ];
    await Promise.all([0, 1, 2].map(async () => { while (jobs.length) await jobs.shift()(); }));
    assert.deepEqual(errs, [], '콘솔 오류');
    console.log('PASS landmark-model — 자리 · 정지 그림 → 모형 · 끌기 · 화살표 · 세계 갈아입기 · WebGL 없음 · 404 · 떠나면 지움');
  } finally { await b.close(); s.close(); }
})().catch(e => { console.error(e); process.exit(1); });
