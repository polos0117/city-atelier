/* 랜드마크 모형(2026-12-22 — 사용자 「파리 화면에 넣기」) — 도시 무대의 회전 무대 위에서 돌려 보는 작은 모형.
   목록은 data/landmark-models.json, 모형은 그림 저장소(0 번) models/landmark/<열쇠>.glb, 먼저 뜨는 정지 그림은 <열쇠>-<세계>.webp.
   짓는 것은 tools/landmark-model.py, 정지 그림은 tools/landmark-still.cjs(이 파일의 화면을 그대로 찍는다) — 둘 다 그림 API 를 안 쓴다.
   차례: 정지 그림 → 자리가 화면 가까이 오면 three.js 와 glb → 캔버스가 그 위에. WebGL 이 없거나 늦거나 실패하면 정지 그림 그대로.
   움직임 켬이면 천천히 돈다(보일 때만). 끔이면 끌거나 화살표를 눌렀을 때만 그린다. 세계를 바꾸면 모형은 그대로 두고 색만 갈아입는다. */
import { THREE_URL } from './globe.js?v=2';
const JSM = THREE_URL.replace(/build\/.*$/, 'examples/jsm/');
const START = -.62, SPIN = .16, PITCH = .13, FOV = 20;

export function landmarkURL(key, world) {
  const base = ((window.AtelierImg && window.AtelierImg.BASE) || '').replace(/img\/$/, '');
  return base + 'models/landmark/' + key + (world ? '-' + world + '.webp' : '.glb');
}

/* 세계마다 재질 — 열쇠는 glb 의 재질 이름. [색, 금속, 거칠기, 스스로 내는 빛, 빛 세기] */
const SKIN = {
  fantasy: { env: .7, key: 0xffe2ae, rim: 0xffb45c, frame: ['#c08a2c', .85, .38], trim: ['#ecc868', .85, .3], glass: ['#4a2c08', .1, .4, '#ffb040', 1.15], stone: ['#9a8a70', 0, .95], deck: ['#6e4a1c', .6, .55], base: ['#3a0a16', 0, .85] },
  steampunk: { env: .7, key: 0xffd0a8, rim: 0xff6a2a, frame: ['#8f4a2c', .8, .5], trim: ['#c08042', .85, .36], glass: ['#401a08', .1, .4, '#ff7a26', 1.25], stone: ['#4e4740', 0, .95], deck: ['#3c2a20', .6, .6], base: ['#1a1715', .2, .8] },
  cyberpunk: { env: .5, key: 0xb9c4ff, rim: 0xff3fae, frame: ['#453a86', .75, .34, '#24146a', .35], trim: ['#0b4a5c', .5, .35, '#12c8e2', .85], glass: ['#3c0c28', .1, .4, '#ff2fa4', 1.2], stone: ['#1d1a40', .3, .6], deck: ['#151232', .5, .5], base: ['#0b0922', .2, .75] }
};

function webgl() {
  try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; }
}
const motion = () => document.documentElement.dataset.motion === 'on';

/* slot: 모형 자리. o = { key, world, tilt(손가락 세로 끌기로도 위 · 아래에서 보기), onLive } → { world(w), destroy() }. slot.dataset.model = 'still' | 'live' */
export function mountLandmark(slot, o) {
  let alive = true, world = o.world, view = null, frame = 0, last = 0, seen = false, yaw = START, pitch = PITCH, speed = 0, drag = null, started = false;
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
    /* 높이와 둘레가 다 들어오는 거리 — 자리가 좁으면 더 물러선다 */
    const half = Math.tan(FOV * Math.PI / 360);
    view.far = Math.max(view.tall * .56 / half, view.round * 1.04 / (half * view.camera.aspect));
    view.camera.updateProjectionMatrix();
  }
  function draw() {
    const { camera, far, mid } = view;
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
      const lights = new THREE.Group(), sun = new THREE.DirectionalLight(0xffffff, 2.1), rim = new THREE.DirectionalLight(0xffffff, 3.2);
      sun.position.set(-260, 420, 500); rim.position.set(380, 160, -420); lights.add(sun, rim); scene.add(lights, gltf.scene);
      const mats = [], box = new THREE.Box3().setFromObject(gltf.scene);
      gltf.scene.traverse(n => { if (n.isMesh && !mats.includes(n.material)) mats.push(n.material); });
      view = { THREE, renderer, scene, camera, lights, sun, rim, mats, tall: box.max.y - box.min.y, mid: (box.max.y + box.min.y) / 2 - 5, round: Math.max(box.max.x, box.max.z), far: 1000 };
      dress(); size(); draw();
      slot.appendChild(canvas); slot.dataset.model = 'live'; last = performance.now(); wake(); if (o.onLive) o.onLive();
    } catch (e) {
      view = null; if (renderer) { renderer.domElement.remove(); renderer.dispose(); }
    }
  }

  /* 끌기 — 가로는 돌리기, 세로는 화면 밀기(touch-action: pan-y). 마우스는 세로로 조금 올려다 · 내려다본다 */
  const down = e => { if (!view || drag || e.button > 0) return; drag = { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp }; speed = 0; try { slot.setPointerCapture(e.pointerId); } catch (x) {} };
  const move = e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x, dt = Math.max(8, e.timeStamp - drag.t), turn = -dx * .0085;
    yaw += turn; speed = motion() ? Math.max(-5, Math.min(5, turn / dt * 1000)) : 0;
    if (o.tilt || e.pointerType === 'mouse') pitch = Math.max(-.02, Math.min(.7, pitch + (e.clientY - drag.y) * .004));
    drag.x = e.clientX; drag.y = e.clientY; drag.t = e.timeStamp; wake();
  };
  const up = e => { if (drag && e.pointerId === drag.id) { if (e.timeStamp - drag.t > 90) speed = 0; drag = null; last = performance.now(); wake(); } };
  const key = e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!d || !view) return; e.preventDefault(); yaw += d * .2; wake(); };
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
      alive = false; cancelAnimationFrame(frame); near.disconnect(); io.disconnect(); ro.disconnect(); look.disconnect();
      slot.removeEventListener('pointerdown', down); slot.removeEventListener('pointermove', move); slot.removeEventListener('pointerup', up); slot.removeEventListener('pointercancel', up); slot.removeEventListener('keydown', key);
      if (view) {
        view.scene.traverse(n => { if (n.isMesh) n.geometry.dispose(); }); view.mats.forEach(m => m.dispose());
        if (view.scene.environment) view.scene.environment.dispose();
        view.renderer.domElement.remove(); view.renderer.dispose(); view = null;
      }
      delete slot.dataset.model;
    }
  };
}
