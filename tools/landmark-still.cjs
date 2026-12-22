/* 랜드마크 모형의 정지 그림 찍기 — lib/landmark-model.js 의 화면을 그대로 세계마다 찍는다(바탕 투명 webp). 그림 API 를 안 쓴다.
   node tools/landmark-still.cjs paris-eiffeltower --img ../city-atelier-img
   모형(glb)이나 SKIN(세계 재질) · 첫 각도를 바꾸면 다시 찍는다. 크기는 세로에 맞춰 화면과 같다(.lm-still object-fit: cover). */
const fs = require('node:fs'), path = require('node:path');
const H = require('../tests/lib/harness.cjs');
(async () => {
  const [key, , dir = path.join(H.ROOT, '..', 'city-atelier-img')] = process.argv.slice(2);
  if (!/^[a-z]+-[a-z]+$/.test(key || '')) { console.error('node tools/landmark-still.cjs <도시>-<랜드마크> [--img <그림 저장소>]'); process.exit(1); }
  const out = path.join(dir, 'models', 'landmark'), glb = fs.readFileSync(path.join(out, key + '.glb'));
  const s = await H.serve(), b = await H.launch();
  try {
    const { page } = await H.open(b, s.base, '/index.html', { viewport: { width: 700, height: 920 }, reduced: true, fulfill: [{ url: /\/models\/landmark\/[^?]+\.glb/, body: glb, contentType: 'model/gltf-binary' }] });
    await page.evaluate(() => {   /* 찍을 수 있게 그림판을 남긴다 */
      const get = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (kind, o) { return get.call(this, kind, /webgl/.test(kind) ? Object.assign({}, o, { preserveDrawingBuffer: true }) : o); };
      document.body.innerHTML = '<div id="s" style="position:relative;width:600px;height:880px"></div>';
      document.documentElement.dataset.motion = 'off';
    });
    for (const w of ['fantasy', 'steampunk', 'cyberpunk']) {
      const url = await page.evaluate(async ([k, world]) => {
        const { mountLandmark } = await import('/lib/landmark-model.js?v=1'), slot = document.getElementById('s'), m = mountLandmark(slot, { key: k, world });
        for (let i = 0; i < 300 && slot.dataset.model !== 'live'; i++) await new Promise(r => setTimeout(r, 50));
        const c = slot.querySelector('canvas'); if (!c) throw new Error('모형이 뜨지 않았다'); c.style.cssText = 'width:100%;height:100%';
        await new Promise(r => setTimeout(r, 100));
        const d = c.toDataURL('image/webp', .9); m.destroy(); return d;
      }, [key, w]);
      const file = path.join(out, key + '-' + w + '.webp'), buf = Buffer.from(url.split(',')[1], 'base64');
      fs.writeFileSync(file, buf); console.log(file, Math.round(buf.length / 1024) + ' KB');
    }
  } finally { await b.close(); s.close(); }
})().catch(e => { console.error(e); process.exit(1); });
