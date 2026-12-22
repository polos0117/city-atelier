/* 랜드마크 모형 보기(2026-12-22 — 사용자 「전경 그림이 있으면 안보이는거 같은데. 도감에서 에펠탑 랜드마크 볼 때, 따로 버튼 만들어서 볼 수 있게」).
   화면 가득 모형 하나 — 가로 끌기 = 돌리기, 세로 끌기 = 위 · 아래에서 보기, 두 손가락 · 휠 = 크게, 아래 세계 단추로 재질 바꾸기. 닫기 · Esc.
   여는 곳: 도감 랜드마크 줄 · 랜드마크 한 장 · 도시 무대 전경. 모형이 있는 랜드마크만(data/landmark-models.json) 단추가 보인다.
   부르는 쪽은 겹겹의 무대 안이 아니라 바깥 틀에 둔다(전경 무대는 제 층을 만들어 탭 밑에 깔린다) */
import { h } from 'https://esm.sh/preact@10.24.3';
import { useState, useEffect, useLayoutEffect, useRef } from 'https://esm.sh/preact@10.24.3/hooks';
import { mountLandmark, landmarkURL } from './landmark-model.js?v=7';
const W = (k, v) => window.W(k, v);

export const modelOf = (data, key) => ((data.models || {}).models || {})[key] || null;
/* 그 도시의 모형들 — landmarksOf(c) 에서 모형이 있는 것만 [{ key, ko, fact, yaw, pitch, wide }]. 이름은 괄호 앞까지만(좁은 화면에서 제목이 세 줄이 된다) */
export const modelsOf = (data, marks) => marks.filter(m => modelOf(data, m.key)).map(m => Object.assign({}, modelOf(data, m.key), m, { ko: m.ko.replace(/\s*\(.*\)$/, '') }));
/* 같은 도시에 모형이 둘 이상이면 고르는 단추 */
export const ModelPick = ({ marks, id, onPick }) => marks.length < 2 ? null :
  h('div', { class: 'lm-pick', role: 'group', 'aria-label': W('model.pick') }, marks.map(m =>
    h('button', { key: m.key, type: 'button', 'data-model-key': m.key, 'aria-pressed': m.key === id ? 'true' : 'false', onClick: () => onPick(m.key) }, m.ko)));

/* 여는 단추 — cls 는 자리마다의 옷 */
export const ModelButton = ({ name, cls, wide, onOpen, tabIndex }) =>
  h('button', { type: 'button', class: 'lm-open ' + (cls || ''), 'aria-haspopup': 'dialog', 'aria-label': W('model.open', { name }), tabIndex, onClick: onOpen }, W(wide ? 'model.open.wide' : 'model.btn'));

/* marks = 그 도시의 모형들(modelsOf), id = 처음 볼 것 */
export function ModelView({ id: first, marks, world, worlds, onClose }) {
  const [id, setId] = useState(first), { ko: name, fact, yaw, pitch } = marks.find(m => m.key === id) || marks[0];
  const box = useRef(null), slot = useRef(null), ctl = useRef(null), close = useRef(onClose), [w, setW] = useState(world), [gone, setGone] = useState(false), [live, setLive] = useState(false);
  close.current = onClose;
  useEffect(() => { setGone(false); setLive(false); const c = mountLandmark(slot.current, { key: id, world: w, yaw, pitch, tilt: true, onLive: () => setLive(true) }); ctl.current = c; return () => { ctl.current = null; c.destroy(); }; }, [id]);
  useEffect(() => { setGone(false); if (ctl.current) ctl.current.world(w); }, [w]);
  useLayoutEffect(() => {
    const from = document.activeElement, root = document.documentElement, was = root.style.overflow;
    root.style.overflow = 'hidden'; slot.current.focus({ preventScroll: true });
    const key = e => {
      if (e.key === 'Escape') { e.stopPropagation(); e.preventDefault(); close.current(); return; }
      if (e.key !== 'Tab') return;   /* 초점은 이 안에서 돈다 */
      const f = [...box.current.querySelectorAll('[tabindex="0"], button')], i = f.indexOf(document.activeElement), n = i + (e.shiftKey ? -1 : 1);
      if (i < 0 || n < 0 || n >= f.length) { e.preventDefault(); f[e.shiftKey ? f.length - 1 : 0].focus(); }
    };
    addEventListener('keydown', key, true);
    return () => { removeEventListener('keydown', key, true); root.style.overflow = was; if (from && from.isConnected && from.focus) from.focus({ preventScroll: true }); };
  }, []);
  return h('div', { class: 'lm-view', ref: box, role: 'dialog', 'aria-modal': 'true', 'aria-label': W('city.model', { name }), 'data-card': id },
    h('div', { class: 'lm-view-head' }, h('div', null, h('b', { class: 'th-disp' }, name), fact ? h('span', null, fact) : null),
      h('button', { type: 'button', class: 'lm-close', onClick: onClose }, W('card.zoom.close'))),
    h(ModelPick, { marks, id, onPick: setId }),
    h('div', { class: 'th-model-slot', ref: slot, tabIndex: 0, role: 'img', 'aria-label': W('city.model.label', { name, world: W('world.' + w) }) },
      h('img', { class: 'lm-still', src: landmarkURL(id, w), alt: '', draggable: false, hidden: gone, onError: () => setGone(true) })),
    gone && !live ? h('p', { class: 'lm-fail', role: 'status' }, W('model.fail')) : null,
    h('p', { class: 'lm-hint' }, W('model.hint')),
    h('div', { class: 'th-card-worlds', role: 'group', 'aria-label': W('model.worlds') }, worlds.map(k =>
      h('button', { key: k, type: 'button', 'data-world': k, 'aria-pressed': k === w ? 'true' : 'false', style: '--rc:var(--w-' + k + ')', onClick: () => setW(k) }, W('world.' + k)))));
}
