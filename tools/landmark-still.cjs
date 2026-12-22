/* 랜드마크 모형의 정지 그림 찍기 — lib/landmark-model.js 의 화면을 그대로 세계마다 찍는다(바탕 투명 webp). 그림 API 를 안 쓴다.
   node tools/landmark-still.cjs paris-eiffeltower --img ../city-atelier-img      (all = 목록 전부)
   모형(glb)이나 SKIN(세계 재질) · 첫 각도를 바꾸면 다시 찍는다. 크기는 모형이 위아래 · 양옆 같이 꼭 차는 비율(data-fit)이라 어느 자리에서도(object-fit: contain) 모형과 같다. */
const fs = require('node:fs'), path = require('node:path');
const H = require('../tests/lib/harness.cjs');
(async () => {
  const [key, , dir = path.join(H.ROOT, '..', 'city-atelier-img')] = process.argv.slice(2);
  const list = JSON.parse(fs.readFileSync(path.join(H.ROOT, 'data/landmark-models.json'), 'utf8')).models, keys = key === 'all' ? Object.keys(list) : [key];
  if (!keys.every(k => list[k])) { console.error('node tools/landmark-still.cjs <도시>-<랜드마크> [--img <그림 저장소>]'); process.exit(1); }
  const out = path.join(dir, 'models', 'landmark');
  const s = await H.serve(), b = await H.launch();
  try {
    const { page } = await H.open(b, s.base, '/index.html', { viewport: { width: 700, height: 920 }, reduced: true, fulfill: keys.map(k => ({ url: new RegExp('/models/landmark/' + k + '\\.glb'), body: fs.readFileSync(path.join(out, k + '.glb')), contentType: 'model/gltf-binary' })) });
    await page.evaluate(() => {   /* 찍을 수 있게 그림판을 남긴다 */
      const get = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (kind, o) { return get.call(this, kind, /webgl/.test(kind) ? Object.assign({}, o, { preserveDrawingBuffer: true }) : o); };
      document.body.innerHTML = '<div id="s" style="position:relative;width:600px;height:880px"></div>';
      document.documentElement.dataset.motion = 'off';
    });
    for (const key of keys) for (const w of ['fantasy', 'steampunk', 'cyberpunk']) {
      const url = await page.evaluate(async ([k, world, yaw, pitch]) => {
        const { mountLandmark } = await import('/lib/landmark-model.js'), slot = document.getElementById('s'), m = mountLandmark(slot, { key: k, world, yaw, pitch });
        for (let i = 0; i < 300 && slot.dataset.model !== 'live'; i++) await new Promise(r => setTimeout(r, 50));
        const c = slot.querySelector('canvas'); if (!c) throw new Error('모형이 뜨지 않았다'); c.style.cssText = 'width:100%;height:100%';
        const fit = +slot.dataset.fit, k2 = Math.min(1000 / fit, 880); slot.style.height = Math.round(k2) + 'px'; slot.style.width = Math.round(k2 * fit) + 'px';
        await new Promise(r => setTimeout(r, 150));
        const d = c.toDataURL('image/webp', .9); m.destroy(); return d;
      }, [key, w, list[key].yaw, list[key].pitch]);
      const file = path.join(out, key + '-' + w + '.webp'), buf = Buffer.from(url.split(',')[1], 'base64');
      fs.writeFileSync(file, buf); console.log(file, Math.round(buf.length / 1024) + ' KB');
    }
  } finally { await b.close(); s.close(); }
})().catch(e => { console.error(e); process.exit(1); });
