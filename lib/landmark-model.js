/* 랜드마크 모형(2026-12-22 — 사용자 「파리 화면에 넣기」) — 도시 무대의 회전 무대 위에서 돌려 보는 작은 모형.
   목록은 data/landmark-models.json, 모형은 그림 저장소(0 번) models/landmark/<열쇠>.glb, 먼저 뜨는 정지 그림은 <열쇠>-<세계>.webp.
   짓는 것은 tools/landmark-model.py, 정지 그림은 tools/landmark-still.cjs(이 파일의 화면을 그대로 찍는다) — 둘 다 그림 API 를 안 쓴다.
   차례: 정지 그림 → 자리가 화면 가까이 오면 three.js 와 glb → 캔버스가 그 위에. WebGL 이 없거나 늦거나 실패하면 정지 그림 그대로.
   움직임 켬이면 천천히 돈다(보일 때만). 끔이면 끌거나 화살표를 눌렀을 때만 그린다. 세계를 바꾸면 모형은 그대로 두고 색만 갈아입는다. */
import { THREE_URL } from './globe.js?v=2';
const JSM = THREE_URL.replace(/build\/.*$/, 'examples/jsm/');
const START = -.62, SPIN = .16, PITCH = .13, FOV = 20, MARGIN = 1.04, ZOOM = 6;

export function landmarkURL(key, world) {
  const base = ((window.AtelierImg && window.AtelierImg.BASE) || '').replace(/img\/$/, '');
  return base + 'models/landmark/' + key + (world ? '-' + world + '.webp' : '.glb');
}

/* 세계마다 재질 — 열쇠는 glb 의 재질 이름. [색, 금속, 거칠기, 스스로 내는 빛, 빛 세기] */
const SKIN = {
  fantasy: { env: .5, key: 0xffe2ae, rim: 0xffb45c, white: ['#e4dcc8', 0, .8], sky: ['#4f86a8', 0, .8], rose: ['#b06a6c', 0, .8], mint: ['#6c9f80', 0, .8], cream: ['#c9ae78', 0, .85], patina: ['#4c8f7c', .25, .6], red: ['#7e3120', 0, .85], steel: ['#9aa3ad', .55, .38], rock: ['#5f5648', 0, .95], wall: ['#a98350', 0, .85], roof: ['#1f3b70', .45, .45], water: ['#0f3a5e', .35, .3], leaf: ['#2c5426', 0, .95], grass: ['#41602a', 0, 1], frame: ['#c08a2c', .85, .38], trim: ['#ecc868', .85, .3], glass: ['#4a2c08', .1, .4, '#ffb040', 1.15], stone: ['#7f6c50', 0, .95], deck: ['#6e4a1c', .6, .55], base: ['#3a0a16', 0, .85] },
  steampunk: { env: .55, key: 0xffd0a8, rim: 0xff6a2a, white: ['#c9b491', .05, .8], sky: ['#5b6f74', .05, .8], rose: ['#8d5444', .05, .8], mint: ['#66705a', .05, .8], cream: ['#a5865c', .05, .85], patina: ['#3f7a68', .45, .55], red: ['#74351f', .1, .8], steel: ['#8b7f74', .8, .42], rock: ['#4c4640', 0, .95], wall: ['#76533c', .1, .85], roof: ['#3d6a5c', .6, .5], water: ['#1c3236', .45, .3], leaf: ['#3a4024', 0, .95], grass: ['#5c4f33', 0, 1], frame: ['#8f4a2c', .8, .5], trim: ['#c08042', .85, .36], glass: ['#401a08', .1, .4, '#ff7a26', 1.25], stone: ['#4e4740', 0, .95], deck: ['#3c2a20', .6, .6], base: ['#1a1715', .2, .8] },
  cyberpunk: { env: .5, key: 0xb9c4ff, rim: 0xff3fae, white: ['#8f8ad6', .2, .5, '#4a44a8', .3], sky: ['#1c4a94', .2, .55, '#124aa8', .4], rose: ['#7a1f64', .2, .55, '#a01878', .4], mint: ['#126a74', .2, .55, '#0c8a90', .4], cream: ['#4a3f8e', .2, .6, '#2c2080', .35], patina: ['#12607e', .35, .45, '#0a6f92', .45], red: ['#5a1650', .2, .55, '#6a0f58', .4], steel: ['#5b6a9c', .7, .35, '#1c2c74', .35], rock: ['#252046', .1, .85], wall: ['#2c2768', .25, .6, '#1a1260', .3], roof: ['#6a1b62', .4, .4, '#7a1466', .35], water: ['#071a44', .6, .2, '#0a3cae', .35], leaf: ['#0b4450', .1, .7, '#0c7a80', .45], grass: ['#151440', .1, .9], frame: ['#453a86', .75, .34, '#24146a', .35], trim: ['#0b4a5c', .5, .35, '#12c8e2', .85], glass: ['#3c0c28', .1, .4, '#ff2fa4', 1.2], stone: ['#1d1a40', .3, .6], deck: ['#151232', .5, .5], base: ['#0b0922', .2, .75] }
};

function webgl() {
  try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; }
}
const motion = () => document.documentElement.dataset.motion === 'on';

/* 모형이 자리에 꼭 차는 거리 — 높이마다 가장 먼 반지름(shape)으로 둘러싼 통이 다 들어오게. 납작한 것도 뾰족한 것도 같은 여백.
   돌려주는 fit = 위아래 · 양옆이 같이 꼭 차는 자리 비율(정지 그림을 이 비율로 찍으면 어느 자리에서도 모형과 크기가 같다) */
function frameOf(shape, pitch, aspect) {
  const half = Math.tan(FOV * Math.PI / 360), c = Math.cos(pitch), s = Math.sin(pitch), pts = [];
  for (const [y, r] of shape) for (let i = 0; i < 24; i++) { const a = i / 12 * Math.PI, z = r * Math.cos(a); pts.push([r * Math.sin(a), y, z]); }
  let mid = (shape[0][0] + shape[shape.length - 1][0]) / 2, far = 0, fit = 1;
  for (let k = 0; k < 4; k++) {
    const p = pts.map(([x, y, z]) => [Math.abs(x), (y - mid) * c - z * s, (y - mid) * s + z * c]), v = Math.max(...p.map(q => Math.abs(q[1]) * MARGIN / half + q[2]));
    fit = Math.max(...p.map(q => q[0] * MARGIN / (half * (v - q[2]))));
    far = Math.max(v, ...p.map(q => q[0] * MARGIN / (half * aspect) + q[2]));
    const t = p.map(q => q[1] / (far - q[2])); mid += (Math.max(...t) + Math.min(...t)) / 2 * far / c;
  }
  return { mid, far, fit };
}

/* slot: 모형 자리. o = { key, world, yaw · pitch(처음 보는 방향 · 높이), tilt(화면 가득 볼 때 — 손가락 세로 끌기로 보는 높이, 두 손가락 · 휠로 짚은 곳을 크게, 두 손가락으로 옮기기), onLive } → { world(w), destroy() }. slot.dataset.model = 'still' | 'live' */
export function mountLandmark(slot, o) {
  let alive = true, world = o.world, view = null, frame = 0, last = 0, seen = false, yaw = o.yaw == null ? START : o.yaw, pitch = o.pitch || PITCH, zoom = 1, cx = .5, cy = .5, speed = 0, drag = null, started = false;
  slot.dataset.model = 'still';

  function dress() {
    const T = view.THREE, s = SKIN[world] || SKIN.fantasy;
    for (const m of view.mats) {
      const [color, metal, rough, glow, power] = s[m.name] || s.frame;
      m.color.set(color); m.metalness = metal; m.roughness = rough; m.envMapIntensity = s.env;
      m.emissive.set(glow || '#000000'); m.emissiveIntensity = power || 0;
    }
    view.sun.color = new T.Color(s.key); view.rim.color = new T.Color(s.rim);
  }
  function size() {
    const w = slot.clientWidth, h = slot.clientHeight; if (!w || !h) return;
    view.renderer.setSize(w, h, false); view.camera.aspect = w / h;
    view.at = null;
  }
  function draw() {
    const { camera } = view;
    if (!view.at || view.at.pitch !== pitch) { view.at = Object.assign(frameOf(view.shape, pitch, camera.aspect), { pitch }); slot.dataset.fit = view.at.fit.toFixed(4); }
    const mid = view.at.mid, far = view.at.far;
    if (zoom > 1) camera.setViewOffset(1000, 1000, 1000 * cx - 500 / zoom, 1000 * cy - 500 / zoom, 1000 / zoom, 1000 / zoom); else camera.clearViewOffset();
    camera.near = view.at.far / 60; camera.far = view.at.far * 3; camera.updateProjectionMatrix();
    camera.position.set(Math.sin(yaw) * Math.cos(pitch) * far, mid + Math.sin(pitch) * far, Math.cos(yaw) * Math.cos(pitch) * far);
    camera.lookAt(0, mid, 0);
    view.lights.rotation.y = yaw;   /* 빛은 보는 쪽을 따라온다 — 어느 쪽에서도 옆선이 산다 */
    view.renderer.render(view.scene, camera);
  }
  function tick(now) {
    frame = 0; if (!alive || !view) return;
    const dt = Math.min(.05, (now - last) / 1000 || 0); last = now;
    if (!drag) { yaw += (speed + (motion() ? SPIN : 0)) * dt; speed *= Math.exp(-dt * 3.2); if (Math.abs(speed) < .02) speed = 0; }
    draw();
    if (seen && (motion() || speed)) wake();
  }
  function wake() { if (!frame && alive && view && seen) { frame = requestAnimationFrame(tick); } }

  async function start() {
    if (started || !webgl()) return; started = true;
    let renderer = null;
    try {
      const [THREE, { GLTFLoader }, { RoomEnvironment }] = await Promise.all([import(THREE_URL), import(JSM + 'loaders/GLTFLoader.js'), import(JSM + 'environments/RoomEnvironment.js')]);
      const gltf = await new GLTFLoader().loadAsync(landmarkURL(o.key));
      if (!alive) return;
      renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
      renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      const canvas = renderer.domElement; canvas.className = 'lm-canvas';
      const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(FOV, 1, 10, 8000), pm = new THREE.PMREMGenerator(renderer);
      scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; pm.dispose();
      const lights = new THREE.Group(), sun = new THREE.DirectionalLight(0xffffff, 2.7), rim = new THREE.DirectionalLight(0xffffff, 3.2);
      lights.add(sun, sun.target, rim); scene.add(lights, gltf.scene);
      const mats = [], box = new THREE.Box3().setFromObject(gltf.scene), S = 14, reach = new Array(S + 1).fill(0), v = new THREE.Vector3();
      gltf.scene.updateMatrixWorld(true);
      gltf.scene.traverse(n => {
        if (!n.isMesh) return; n.castShadow = n.receiveShadow = true; if (!mats.includes(n.material)) mats.push(n.material);
        const p = n.geometry.attributes.position;
        for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(n.matrixWorld); const k = Math.round((v.y - box.min.y) / (box.max.y - box.min.y) * S); reach[k] = Math.max(reach[k], Math.hypot(v.x, v.z)); }
      });
      const shape = reach.map((r, k) => [box.min.y + (box.max.y - box.min.y) * k / S, r]);
      /* 그림자 — 빛 자리와 그림자 상자는 모형 크기에 맞춘다 */
      const R = Math.max(box.max.y - box.min.y, 2 * Math.max(...reach)) * .62, cy = (box.max.y + box.min.y) / 2, cam = sun.shadow.camera;
      sun.position.set(-.62 * R * 2, cy + .95 * R * 2, .62 * R * 2); sun.target.position.set(0, cy, 0); rim.position.set(.65 * R, cy + .3 * R, -.7 * R);
      renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.normalBias = R * .004; sun.shadow.bias = -.0004;
      cam.left = cam.bottom = -R; cam.right = cam.top = R; cam.near = R * .1; cam.far = R * 4;
      view = { THREE, renderer, scene, camera, lights, sun, rim, mats, shape, at: null };
      dress(); size(); draw();
      slot.appendChild(canvas); slot.dataset.model = 'live'; last = performance.now(); wake(); if (o.onLive) o.onLive();
    } catch (e) {
      view = null; if (renderer) { renderer.domElement.remove(); renderer.dispose(); }
    }
  }

  /* 끌기 — 가로는 돌리기, 세로는 화면 밀기(touch-action: pan-y). 마우스는 세로로 조금 올려다 · 내려다본다 */
  const touches = new Map(); let pinch = 0, hand = null;
  /* 크게 — 손가락(포인터) 밑에 있던 곳이 그대로 손가락 밑에 남는다. cx · cy = 전체 그림에서 지금 보는 한가운데(0~1) */
  const spot = (x, y) => { const r = slot.getBoundingClientRect(); return [(x - r.left) / r.width - .5, (y - r.top) / r.height - .5]; };
  const middle = () => { const [a, b] = [...touches.values()]; return spot((a.x + b.x) / 2, (a.y + b.y) / 2); };
  const zoomTo = (z, from, to) => {
    z = Math.max(1, Math.min(ZOOM, z)); const keep = c => Math.max(.5 / z, Math.min(1 - .5 / z, c));
    cx = keep(cx + from[0] / zoom - to[0] / z); cy = keep(cy + from[1] / zoom - to[1] / z); zoom = z; wake();
  };
  const gap = () => { const [a, b] = [...touches.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
  const down = e => { if (!view || e.button > 0) return;
    if (o.tilt) { touches.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (touches.size === 2) { pinch = gap(); hand = middle(); drag = null; speed = 0; return; } }
    if (drag || touches.size > 2) return; drag = { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp }; speed = 0; try { slot.setPointerCapture(e.pointerId); } catch (x) {} };
  const move = e => {
    if (touches.has(e.pointerId)) touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (touches.size === 2) { const g = gap(); const m = middle(); if (pinch) zoomTo(zoom * g / pinch, hand, m); pinch = g; hand = m; return; }
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x, dt = Math.max(8, e.timeStamp - drag.t), turn = -dx * .0085;
    yaw += turn; speed = motion() ? Math.max(-5, Math.min(5, turn / dt * 1000)) : 0;
    if (o.tilt || e.pointerType === 'mouse') pitch = Math.max(-.02, Math.min(.7, pitch + (e.clientY - drag.y) * .004));
    drag.x = e.clientX; drag.y = e.clientY; drag.t = e.timeStamp; wake();
  };
  const up = e => { touches.delete(e.pointerId); pinch = 0; if (drag && e.pointerId === drag.id) { if (e.timeStamp - drag.t > 90) speed = 0; drag = null; last = performance.now(); wake(); } };
  const key = e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!d || !view) return; e.preventDefault(); yaw += d * .2; wake(); };
  const wheel = e => { if (!view) return; e.preventDefault(); const p = spot(e.clientX, e.clientY); zoomTo(zoom * Math.exp(-e.deltaY * .0015), p, p); };
  if (o.tilt) slot.addEventListener('wheel', wheel, { passive: false });
  slot.addEventListener('pointerdown', down); slot.addEventListener('pointermove', move); slot.addEventListener('pointerup', up); slot.addEventListener('pointercancel', up); slot.addEventListener('keydown', key);

  /* 가까이 오면 받기 시작, 화면 밖이면 멈춤 */
  const near = new IntersectionObserver(es => { if (es.some(x => x.isIntersecting)) { near.disconnect(); start(); } }, { rootMargin: '300px' });
  const io = new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; last = performance.now(); wake(); });
  const ro = new ResizeObserver(() => { if (view) { size(); draw(); } });
  const look = new MutationObserver(() => { last = performance.now(); wake(); });
  near.observe(slot); io.observe(slot); ro.observe(slot); look.observe(document.documentElement, { attributes: true, attributeFilter: ['data-motion'] });

  return {
    world(w) { if (w === world) return; world = w; if (view) { dress(); draw(); } },
    destroy() {
      alive = false; cancelAnimationFrame(frame); near.disconnect(); io.disconnect(); ro.disconnect(); look.disconnect(); slot.removeEventListener('wheel', wheel);
      slot.removeEventListener('pointerdown', down); slot.removeEventListener('pointermove', move); slot.removeEventListener('pointerup', up); slot.removeEventListener('pointercancel', up); slot.removeEventListener('keydown', key);
      if (view) {
        view.scene.traverse(n => { if (n.isMesh) n.geometry.dispose(); }); view.mats.forEach(m => m.dispose());
        if (view.scene.environment) view.scene.environment.dispose();
        view.renderer.domElement.remove(); view.renderer.dispose(); view = null;
      }
      delete slot.dataset.model; delete slot.dataset.fit;
    }
  };
}
