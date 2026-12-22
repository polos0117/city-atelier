/* 전체 도감(Task 9, DESIGN.md 5절) — 도시마다 표 한 장. 왼쪽 도시 색 띠(palette.hex 셋) · 도시 이름 · 나라 · 세계 세 칸 · 일상컷 수.
   칸: 그림이 있으면 작은 그림(누르면 한 장) + 그 세계 일상컷 수 · 없으면 「그림 없음」 → 생성기 길(prompt.html?card=<도시>&o=world&world=<세계>) ·
   설계 전 도시는 「설계 전」(누를 것 없음). 새 그림 점(.th-new)은 오늘 · 어제 등록분 중 이 기기에서 아직 안 연 것(lib/img.js isNew) — 그 줄(도시 무대)을 열면 꺼진다.
   줄을 누르면 그 도시 무대, 설계 전이면 그 줄 아래 짧은 안내. 세계 고르개는 그 세계 칸만 강조(도감은 세 세계를 다 보인다). 낱말은 lib/words.js
   랜드마크(2026-12-01 — 사용자 「그 도시에 안들어가더라도 랜드마크 이미지를 볼 수 있는 도감방식」): 도시 표 아래 「랜드마크 n · 그림 p」 접기 단추 →
   랜드마크마다 한 줄(이름 · 같은 세계 세 칸 · 일상컷 수 — 칸은 도시 칸과 같다: 그림 → 한 장 · 「그림 없음」 → 생성기 card=<도시>-<랜드마크> · 새 그림 점).
   머리의 보기 고르개(주소 lm): 도시만(빈 값) · 랜드마크 펼치기(open — 모두 펴고 도시마다 접을 수 있다) · 랜드마크만(only — 도시 머리 아래 랜드마크 줄만).
   도시마다 접고 편 것은 이 탭에 기억(city_dex_lm_v1 — 보기를 바꾸면 비운다) — 한 장에 갔다 돌아와도 그대로 */
import { h } from 'https://esm.sh/preact@10.24.3';
import { useState, useRef } from 'https://esm.sh/preact@10.24.3/hooks';
import { ready, picOf, landmarksOf, styleOf } from './city-view.js?v=model10';
import { ModelView, ModelButton, modelOf, modelsOf } from './model-view.js?v=8';   /* 랜드마크 줄의 「모형」 단추(2026-12-22) */

const W = (k, v) => window.W(k, v), IMG = () => window.AtelierImg;

/* 한 도시 한 세계의 그림 파일 전부(모든 화풍 — st 를 주면 그 화풍만 · 세계 그림 · 일상컷)와 그 화풍의 일상컷 수 */
export function worldFiles(entry, w, st) {
  const I = IMG(), bs = I.styleMap(entry), out = [];
  for (const k in bs) { if (st && k !== st) continue; const b = I.formOf(bs[k], w); if (b) out.push(...[b.f, b.m].filter(Boolean), ...I.cuts(b, 'casual', 'f'), ...I.cuts(b, 'casual', 'm')); }
  return out;
}
function casualOf(entry, w, st) {
  const I = IMG();
  return I.cutCount(I.formOf(I.styleMap(entry)[st], w), 'casual');
}
/* 화풍 고르개(2026-11-29 기본 화풍 새 판) — 기본 화풍(비어도) + 세계 그림이 한 장이라도 있는 화풍. n = 세계 그림 수. 고를 것이 둘 이상일 때만 보이고, 고른 화풍이 비면 짧은 안내 */
export function styleChoices(data) {
  const I = IMG(), S = data.s || { styles: {} }, n = {};
  for (const k in data.img) { const bs = I.styleMap(data.img[k]); for (const st in bs) for (const w in I.formMap(bs[st])) if ((I.formOf(bs[st], w) || {}).f) n[st] = (n[st] || 0) + 1; }
  return Object.keys(S.styles || {}).filter(k => k === S['default'] || (n[k] && !S.styles[k].retired)).map(k => ({ key: k, name: String(S.styles[k].name || k).replace(/\s*\([^)]*\)/g, ''), n: n[k] || 0, def: k === S['default'] }));   /* 괄호 속 덧말은 뺀다(좁은 고르개) */
}
/* 새 그림 전부 — 도구 상자 「새 그림 모두 확인」 이 쓴다 */
export function freshFiles(data, day) {
  const out = [];
  for (const c of data.d.cities) for (const k of [c.key, ...landmarksOf(c).map(m => m.key)]) for (const w of data.d.vocab.worlds) out.push(...worldFiles(data.img[k], w).filter(f => IMG().isNew(f, day)));
  return out;
}

/* 보기(주소 lm) — '' 도시만 · open 랜드마크 펼치기 · only 랜드마크만. 도시마다 접고 편 것(over)은 그 보기에서만 */
export const LM_MODES = ['', 'open', 'only'];
const LM_KEY = 'city_dex_lm_v1';
function readOver(lm) { try { const s = JSON.parse(sessionStorage.getItem(LM_KEY) || 'null'); return s && s.m === lm && s.o && typeof s.o === 'object' ? s.o : {}; } catch (e) { return {}; } }
function saveOver(lm, o) { try { sessionStorage.setItem(LM_KEY, JSON.stringify({ m: lm, o })); } catch (e) {} }

export function DexView({ data, world, st, lm, day, onCity, onCard, onStyle, onLm }) {
  st = styleOf(data.s, st);   /* 비었으면 기본 화풍 — 칸은 그 화풍 그림만(2026-11-29 새 판은 비어서 시작, 옛 판은 고르개로) */
  lm = LM_MODES.includes(lm) ? lm : '';
  const [shown, setShown] = useState(null);   /* 화면 가득 보는 모형 { key, marks(그 도시 모형들) } */
  const [pre, setPre] = useState(''), worlds = data.d.vocab.worlds, cities = data.d.cities, choices = styleChoices(data), cur = choices.find(x => x.key === st);
  const [over, setOver] = useState(() => readOver(lm)), overFor = useRef(lm);
  if (overFor.current !== lm) { overFor.current = lm; setOver(readOver(lm)); }   /* 뒤로 가기로 보기가 바뀌면 그 보기의 기억 */
  /* 한 칸(도시 · 랜드마크 같은 꼴) — 그림 있음 · 그림 없음(생성기) · 설계 전 */
  const seats = (key, on) => worlds.map(w => {
    const e = data.img[key], pic = on ? picOf(data.img, key, w, st) : null;
    return { w, pic, n: pic ? casualOf(e, w, st) : 0, fresh: on && worldFiles(e, w, st).some(f => IMG().isNew(f, day)) };
  });
  const rows = cities.map(c => {
    const on = ready(c), seat = seats(c.key, on);
    /* 랜드마크 줄 — 일상컷 수는 그 랜드마크 세 세계(그림이 없어도 센다 — 도시 줄 일상컷 수에 더하던 그대로) */
    const lms = on ? landmarksOf(c).map(m => ({ m, seats: seats(m.key, true), casual: worlds.reduce((t, w) => t + casualOf(data.img[m.key], w, st), 0) })) : [];
    /* 랜드마크 새 그림(2026-11-22) — 도시 칸 점과 따로, 도시 이름 밑에 「랜드마크 새」 */
    const mfresh = lms.some(r => r.seats.some(x => x.fresh));
    return { c, on, seats: seat, lms, mfresh, casual: seat.reduce((s, x) => s + x.n, 0) + lms.reduce((s, r) => s + r.casual, 0) };
  });
  const sum = (f) => rows.reduce((s, r) => s + f(r), 0);
  const stat = (n, all, label) => h('div', null, h('b', { class: 'th-disp' }, n, all != null ? h('small', null, W('dex.stat.of', { n: all })) : null), h('span', null, label));
  const open = c => { if (ready(c)) onCity(c.key); else setPre(p => p === c.key ? '' : c.key); };
  const wname = w => W('world.' + w);
  const lmAll = sum(r => r.lms.length), lmPics = sum(r => r.lms.reduce((s, x) => s + x.seats.filter(y => y.pic).length, 0));
  const isOpen = k => (k in over ? !!over[k] : lm === 'open');
  const flip = k => { const o = Object.assign({}, over, { [k]: !isOpen(k) }); setOver(o); saveOver(lm, o); };
  const pickLm = k => { if (k === lm) return; setOver({}); saveOver(k, {}); overFor.current = k; onLm && onLm(k); };
  const lmSum = r => W('dex.lm.toggle', { n: r.lms.length, p: r.lms.filter(x => x.seats.some(y => y.pic)).length });

  /* 칸 하나 — card = 그 칸의 카드 열쇠(도시 또는 <도시>-<랜드마크>), name = 읽어 줄 이름, city = 부모 도시 */
  const seatEl = (card, name, city, on, { w, pic, n, fresh }) => {
    const cls = 'th-seat' + (w === world ? ' is-cur' : ''), st2 = '--rc:var(--w-' + w + ')', dot = fresh ? h('em', { class: 'th-new' }, W('dex.new')) : null;
    if (!on) return h('span', { key: w, class: cls + ' is-pre', 'data-world': w, style: st2 }, W('dex.seat.pre'));
    if (!pic) return h('a', { key: w, class: cls + ' is-empty', 'data-world': w, style: st2, 'aria-label': W('dex.seat.draw', { city: name, world: wname(w) }),
      href: 'prompt.html?card=' + encodeURIComponent(card) + '&o=world&world=' + w }, W('dex.seat.empty'), dot);
    return h('button', { key: w, type: 'button', class: cls + ' has-pic', 'data-world': w, style: st2, 'aria-label': W('dex.seat.open', { city: name, world: wname(w) }), onClick: () => onCard(card, pic, city) },
      h('img', { src: IMG().thumbURL(pic), alt: '', loading: 'lazy', decoding: 'async', onError: e => { e.currentTarget.onerror = null; e.currentTarget.src = IMG().imgURL(pic); } }),
      n ? h('span', { class: 'th-seat-n', title: W('dex.seat.casual', { n }) }, n) : null, dot);
  };
  const count = n => h('span', { class: 'th-count' }, h('b', { class: 'th-disp' }, n), h('small', null, W('dex.unit')));
  /* 랜드마크 줄 — 도시 표와 같은 칸 자리(색 띠 자리에 도시 색 가는 선) */
  const lmList = (c, r, id) => h('ol', { class: 'th-lms', id }, r.lms.map(x => h('li', { key: x.m.key, class: 'th-lm', 'data-card': x.m.key, 'data-city': c.key, style: '--pc:' + c.palette.hex[0] },
    h('span', { class: 'th-lm-stub', 'aria-hidden': 'true' }),
    modelOf(data, x.m.key) ? h('div', { class: 'th-lm-named' }, h('b', { class: 'th-lm-name' }, x.m.ko), h(ModelButton, { name: x.m.ko, onOpen: () => setShown({ key: x.m.key, marks: modelsOf(data, landmarksOf(c)) }) })) : h('b', { class: 'th-lm-name' }, x.m.ko),
    x.seats.map(s => seatEl(x.m.key, c.ko + ' · ' + x.m.ko, c.key, true, s)),
    count(x.casual))));

  const cityItem = ({ c, on, seats: ss, lms, mfresh, casual }) => {
    const id = 'th-lms-' + c.key, unf = lms.length && isOpen(c.key);
    return h('li', { key: c.key, class: 'th-tkgroup', 'data-city': c.key },
      h('div', { class: 'th-ticket' + (on ? '' : ' is-pre'), 'data-city': c.key, onClick: e => { if (!e.target.closest('a, button')) open(c); } },
        h('span', { class: 'th-stub', 'aria-hidden': 'true', style: 'background:linear-gradient(' + c.palette.hex[0] + ' 0 34%,' + c.palette.hex[1] + ' 34% 67%,' + c.palette.hex[2] + ' 67%)' }),
        h('button', { type: 'button', class: 'th-tk-name', 'aria-label': W('dex.city.open', { city: c.ko }), 'aria-expanded': on ? undefined : pre === c.key, onClick: () => open(c) },
          h('b', { class: 'th-disp', style: 'font-size:' + Math.min(17, Math.floor(80 / c.ko.length)) + 'px' }, c.ko), h('small', null, c.country),
          mfresh ? h('em', { class: 'th-new th-new-mark', title: W('dex.new.mark.label') }, W('dex.new.mark')) : null),
        ss.map(s => seatEl(c.key, c.ko, c.key, on, s)),
        count(casual),
        pre === c.key ? h('p', { class: 'th-tk-note', role: 'status' }, W('globe.pre.note', { city: c.ko })) : null),
      lms.length ? h('button', { type: 'button', class: 'th-lm-toggle', 'data-city': c.key, 'aria-expanded': unf ? 'true' : 'false', 'aria-controls': unf ? id : undefined,
        'aria-label': W(unf ? 'dex.lm.fold' : 'dex.lm.unfold', { city: c.ko, n: lms.length }), onClick: () => flip(c.key) },
        h('i', { 'aria-hidden': 'true' }, unf ? '\u25BE' : '\u25B8'), lmSum({ lms })) : null,
      unf ? lmList(c, { lms }, id) : null);
  };
  /* 랜드마크만 — 랜드마크가 있는 도시마다 머리(도시 색 · 이름 → 무대 · 「랜드마크 n · 그림 p」) 아래 랜드마크 줄 */
  const lmItem = r => h('li', { key: r.c.key, class: 'th-lm-group', 'data-city': r.c.key, style: '--pc:' + r.c.palette.hex[0] },
    h('div', { class: 'th-lm-head' },
      h('button', { type: 'button', class: 'th-lm-city', 'aria-label': W('dex.city.open', { city: r.c.ko }), onClick: () => onCity(r.c.key) },
        h('b', { class: 'th-disp' }, r.c.ko), h('small', null, r.c.country)),
      h('span', { class: 'th-lm-sum' }, lmSum(r))),
    lmList(r.c, r, 'th-lms-' + r.c.key));

  return h('div', { class: 'th-dexwrap' },
    h('section', { class: 'th-dex' },
      h('h2', { class: 'th-disp' }, W('tab.dex')),
      h('div', { class: 'th-stats' },
        stat(sum(r => r.on ? 1 : 0), cities.length, W('dex.stat.cities')),
        stat(sum(r => r.seats.filter(x => x.pic).length), cities.length * worlds.length, W('dex.stat.pics')),
        stat(lmPics, lmAll * worlds.length, W('dex.stat.lm', { n: lmAll })),
        stat(sum(r => r.casual), null, W('dex.stat.casual'))),
      choices.length > 1 ? h('label', { class: 'th-dex-style' }, h('span', null, W('dex.style')),
        h('select', { value: st, onChange: e => onStyle && onStyle(e.currentTarget.value) },
          choices.map(x => h('option', { key: x.key, value: x.key }, W(x.def ? 'dex.style.default' : 'dex.style.opt', { name: x.name, n: x.n }))))) : null,
      cur && !cur.n ? h('p', { class: 'th-dex-style-empty', role: 'status' }, W('dex.style.empty')) : null,
      lmAll ? h('div', { class: 'th-lm-mode', role: 'group', 'aria-label': W('dex.lm.mode') }, LM_MODES.map(k =>
        h('button', { key: k || 'city', type: 'button', 'data-lm': k || 'city', 'aria-pressed': lm === k ? 'true' : 'false', onClick: () => pickLm(k) }, W('dex.lm.mode.' + (k || 'city'))))) : null,
      h('div', { class: 'th-legend', 'aria-hidden': 'true' },
        h('span', null, h('i', { class: 'is-empty' }), W('city.nopic')),
        h('span', null, h('i', { class: 'is-pre' }), W('globe.pre')),
        h('span', null, h('i', null, h('em', { class: 'th-new' }, W('dex.new'))), W('dex.lg.new')))),
    h('div', { class: 'th-tk-cols', 'aria-hidden': 'true' }, h('span'), h('span', null, W(lm === 'only' ? 'dex.col.lm' : 'dex.col.city')),
      worlds.map(w => h('span', { key: w, class: w === world ? 'is-cur' : undefined, style: '--rc:var(--w-' + w + ')' }, W('dex.col.' + w))), h('span', null, W('dex.col.casual'))),
    h('ol', { class: 'th-tickets' + (lm === 'only' ? ' is-lm-only' : ''), 'data-lm': lm || 'city' },
      lm === 'only' ? rows.filter(r => r.lms.length).map(lmItem) : rows.map(cityItem)),
    shown ? h(ModelView, { key: 'mv', id: shown.key, marks: shown.marks, world, worlds, onClose: () => setShown(null) }) : null);
}
