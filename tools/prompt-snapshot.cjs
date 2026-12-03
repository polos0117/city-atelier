#!/usr/bin/env node
/* 1안 대조 도구(2026-11-30 사용자 「추천대로 1, 2랑 GPT 막기 먼저 만들어줘」) — 설계표 · 어휘 · 조립기를 고치기 전후에 이 공방이 낼 수 있는 지시문을 통째로 찍어 견준다.
   오늘까지 작업마다 저마다 쓰던 전후 대조(「그린 222명 1안 지시문 글자 하나 안 바뀜」)를 한 도구로. 조립기는 생성기와 같은 lib/*.js 를 vm 으로 읽는다(tools/prompt-pack.cjs 와 같은 길).

   node tools/prompt-snapshot.cjs save <out.json> [--styles all|default] [--kinds world,casual,gpt,vista] [--cards seoul,tokyo-…]
     열쇠 = 카드|세계|화풍|안|갈래|… — 값은 sha256, 앞쪽 몇 개(SAMPLE_N)는 글도 같이(texts).
       world  — <카드>|<세계>|<화풍>|v1|world|exp=<노출>   카드(도시 · 랜드마크) × 사는 세계 × 화풍 × 안(1 · 2안이 있으면 2) × 노출(T.EXPOSURE_KEYS — '' 는 exp=none)
       casual — <카드>|<세계>|<화풍>|v<고른 안>|casual|seed=<씨앗>|n=<번호>   일상컷 계획기(tools/casual-plan.cjs plan — 쓴 횟수 · 코스프레 기록 없이 · 씨앗 고정) 한 묶음(CASUAL_N — 2026-11-30 열한 장). 카드 × 세계마다 씨앗 하나
       gpt    — <카드>|<세계>|<화풍>|g|gpt   GPT 칸 채우기 주문(buildWorldFree — 세계컷 시트 5 · 6, 1안 지시문 위 칸이지만 목록이 1안 · 2안 값을 다 빼서 2안이 바뀌면 같이 바뀐다 — 그래서 안은 g, --variant 1 에 안 든다)
       vista  — <도시>|<세계>|<화풍>|-|vista   전경(도시 열쇠만 — 「전경은 옛 판 그대로」 라 대조만)
     drawn — 「<카드>|<세계>」: { any: 화풍 아무거나 그림 있음(1안 잠금), now: 기본 화풍(새 판)에 그림 있음(2안 잠금) } — data/img.json(tools/city-design.py drawn_set 과 같은 셈)
     --styles 기본 all(살아 있는 화풍 넷), --kinds 기본 world,casual,gpt,vista, --cards 는 그 카드만(검사 · 빠른 확인). 설계표는 CITY_DESIGN_FILE 이 있으면 그 사본(검사용).
   node tools/prompt-snapshot.cjs diff <a.json> <b.json> [--drawn] [--undrawn] [--variant 1|2] [--kind world] [--style <열쇠>] [--show N] [--expect-none]
     바뀜 · 더함 · 뺌을 그린(any) / 안 그린 × 안 × 갈래로 묶어 세고, 바뀐 열쇠 앞 N 개(기본 20)를 적는다. --drawn 은 b 의 drawn.any 인 사람만,
     --expect-none 이면 거른 안에 바뀜 · 더함 · 뺌이 하나라도 있으면 1 로 끝난다(1안 지키기: diff before.json after.json --drawn --variant 1 --expect-none).
   걸리는 때(2026-11-30 · 294명 · 화풍 넷): save(전부) 약 63초 · 22884 지시문(세계 9408 · 일상 11760 · GPT 1176 · 전경 540) · 파일 약 4.6 MB, --styles default --kinds world 약 1초 · --kinds world,gpt,vista 약 3초.
   일상컷이 시간의 거의 다다 — 세계컷 · 설계만 고쳤으면 --kinds world,gpt 로 충분하다(.claude/skills/design-expand) */
'use strict';
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm'), crypto = require('node:crypto');
const ROOT = path.join(__dirname, '..');
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const SAMPLE_N = 40, SEEDS = [7], KINDS = ['world', 'casual', 'gpt', 'vista'];
const sha = s => crypto.createHash('sha256').update(String(s)).digest('hex');

function load() {
  const ctx = { window: {}, console }; vm.createContext(ctx);
  for (const f of ['lib/prompt-spec.js', 'lib/look-spec.js', 'lib/casual-tree.js', 'lib/casual-tree-v2.js', 'lib/prompt-city.js']) vm.runInContext(read(f), ctx);
  ctx.window.AtelierTemper = require(path.join(ROOT, 'lib', 'temper.js'));   /* 기질(2026-12-03) — 생성기와 같은 지시문(세계컷 기본 자세 · 일상컷 반응) */
  const D = JSON.parse(process.env.CITY_DESIGN_FILE ? fs.readFileSync(process.env.CITY_DESIGN_FILE, 'utf8') : read('data/city-design.json'));
  return { T: ctx.window.AtelierSpec, P: ctx.window.AtelierPrompt, D, S: JSON.parse(read('data/style.json')) };
}
/* 그린 사람 — tools/city-design.py drawn_set 과 같다(세계 칸에 그림이 하나라도) */
function drawnOf(S) {
  const img = (JSON.parse(read('data/img.json')).img) || {}, out = {};
  for (const [k, v] of Object.entries(img)) for (const [sk, st] of Object.entries(v.byStyle || {})) for (const [w, fw] of Object.entries(st.byForm || {})) {
    if (!fw) continue;
    const r = out[k + '|' + w] || (out[k + '|' + w] = { any: false, now: false });
    r.any = true; if (sk === S['default']) r.now = true;
  }
  return out;
}

function save(file, o) {
  const t0 = Date.now(), { T, P, D, S } = load();
  const styles = (o.styles || 'all') === 'default' ? [S['default']] : Object.keys(S.styles);
  const kinds = (o.kinds || KINDS.join(',')).split(',').filter(Boolean);
  for (const k of kinds) if (!KINDS.includes(k)) throw new Error('--kinds 는 ' + KINDS.join(' · ') + ' 가운데');
  const hash = {}, texts = {}, count = {};
  const put = (key, text) => { hash[key] = sha(text); const kd = key.split('|')[4]; count[kd] = (count[kd] || 0) + 1; if (count[kd] <= SAMPLE_N) texts[key] = String(text); };
  const only = o.cards ? String(o.cards).split(',') : null, cards = P.cards(D).filter(k => !only || only.includes(k));
  if (only) for (const k of only) if (!P.cards(D).includes(k)) throw new Error('없는 카드 ' + k);
  for (const k of cards) for (const w of P.worldsOf(D, k)) {
    const vs = P.altOf(D, k, w) ? [1, 2] : [1];
    for (const st of styles) {
      if (kinds.includes('world')) for (const v of vs) for (const e of T.EXPOSURE_KEYS) put([k, w, st, 'v' + v, 'world', 'exp=' + (e || 'none')].join('|'), P.build(D, S, k, w, { style: st, variant: v, look: { exposure: e } }));
      if (kinds.includes('gpt')) put([k, w, st, 'g', 'gpt'].join('|'), P.buildWorldFree(D, S, k, w, { style: st, variant: 1 }));
      if (kinds.includes('vista') && P.city(D, k)) put([k, w, st, '-', 'vista'].join('|'), P.buildVista(D, S, k, w, { style: st }));
    }
  }
  if (kinds.includes('casual')) casual(P, D, S, styles, cards, put);
  const out = { made: new Date().toISOString(), head: gitHead(), styles, kinds, cards: only || 'all', design: process.env.CITY_DESIGN_FILE ? path.resolve(process.env.CITY_DESIGN_FILE) : 'data/city-design.json',
    drawn: drawnOf(S), count, ms: Date.now() - t0, hash, texts };
  fs.writeFileSync(file, JSON.stringify(out));
  console.log(`${file} — ${Object.keys(hash).length} 지시문(${Object.entries(count).map(([k, n]) => k + ' ' + n).join(' · ')}) · 화풍 ${styles.length} · ${((Date.now() - t0) / 1000).toFixed(1)}초`);
  return 0;
}
/* 일상컷 — 계획기 plan(쓴 횟수 · 최근 장면 · 코스프레 기록 없이, 씨앗 고정)으로 한 묶음(열한 장)을 짜고 prompt-pack 과 같은 장면으로 지시문.
   계획기는 같은 설계표(CITY_DESIGN_FILE)를 읽는다. 계획은 화풍과 무관 — 화풍마다 지시문만 다시 */
function casual(P, D, S, styles, cards, put) {
  const PLAN = require('./casual-plan.cjs'), tree = JSON.parse(read('data/casual-tree.json')), tree2 = JSON.parse(read('data/casual-tree-v2.json'));
  const TEN = Array.from({ length: PLAN.CASUAL_N }, (_, i) => i + 1), FIXED = { overall_intensity: 'strong', skin_exposure: 'bold' };
  for (const k of cards) {
    const card = PLAN.cardOf(k), planned = [];
    for (const w of card.worlds) for (const seed of SEEDS) {
      card.world = w;
      let cuts;
      try { cuts = PLAN.plan(card, TEN, [], { seed: seed + card.worlds.indexOf(w), others: planned }).cuts; } catch (e) { for (const st of styles) put([k, w, st, 'v' + P.variantOf(D, k, w), 'casual', 'seed=' + seed, 'n=0'].join('|'), 'ERR ' + e.message); continue; }
      planned.push(...cuts);
      for (const c of cuts) {
        const { n, ...cut } = c, scene = { ...cut, axes: { ...FIXED, ...(cut.axes || {}) }, aspect: cut.aspect || '2:3', unlocked: cut.unlocked || [] };
        for (const st of styles) put([k, w, st, 'v' + P.variantOf(D, k, w), 'casual', 'seed=' + seed, 'n=' + n].join('|'),
          P.buildCasual(D, S, k, scene, { world: w, style: st, tree, tree2, life: PLAN.LIFE, props: PLAN.PROPS, cosplay: PLAN.COSPLAY, anime: PLAN.ANIME }));
      }
    }
  }
}
function gitHead() { try { return require('node:child_process').execSync('git rev-parse --short HEAD', { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim(); } catch (e) { return ''; } }

/* 열쇠 → { card, world, style, variant, kind } */
function parts(key) { const p = key.split('|'); return { card: p[0], world: p[1], style: p[2], variant: p[3], kind: p[4] }; }
function diff(fa, fb, o) {
  const A = JSON.parse(fs.readFileSync(fa, 'utf8')), B = JSON.parse(fs.readFileSync(fb, 'utf8'));
  const drawn = B.drawn || A.drawn || {}, isDrawn = x => !!(drawn[x.card + '|' + x.world] || {}).any;
  const keep = key => {
    const x = parts(key);
    if (o.drawn && !isDrawn(x)) return false;
    if (o.undrawn && isDrawn(x)) return false;
    if (o.variant && x.variant !== 'v' + o.variant) return false;
    if (o.kind && !String(o.kind).split(',').includes(x.kind)) return false;
    if (o.style && x.style !== o.style) return false;
    return true;
  };
  const keys = new Set([...Object.keys(A.hash), ...Object.keys(B.hash)].filter(keep));
  const res = { changed: [], added: [], removed: [] }, groups = {};
  for (const key of [...keys].sort()) {
    const a = A.hash[key], b = B.hash[key], what = a == null ? 'added' : b == null ? 'removed' : a !== b ? 'changed' : '';
    if (!what) continue;
    res[what].push(key);
    const x = parts(key), g = (isDrawn(x) ? '그린' : '안 그린') + ' · ' + x.variant + ' · ' + x.kind;
    (groups[g] || (groups[g] = { changed: 0, added: 0, removed: 0 }))[what]++;
  }
  const n = res.changed.length + res.added.length + res.removed.length, show = Number(o.show || 20);
  console.log(`${fa} → ${fb} — 거른 열쇠 ${keys.size} · 바뀜 ${res.changed.length} · 더함 ${res.added.length} · 뺌 ${res.removed.length}`);
  for (const [g, c] of Object.entries(groups).sort()) console.log(`  ${g}: 바뀜 ${c.changed} · 더함 ${c.added} · 뺌 ${c.removed}`);
  const people = new Set([...res.changed, ...res.added, ...res.removed].map(k => { const x = parts(k); return x.card + '|' + x.world; }));
  if (people.size) console.log(`  사람(카드|세계) ${people.size}: ${[...people].slice(0, show).join(' ')}${people.size > show ? ' …' : ''}`);
  for (const k of res.changed.slice(0, show)) console.log('  바뀜 ' + k);
  for (const k of res.added.slice(0, Math.min(show, 5))) console.log('  더함 ' + k);
  for (const k of res.removed.slice(0, Math.min(show, 5))) console.log('  뺌 ' + k);
  if (o['expect-none'] && n) { console.log(`X --expect-none — 거른 안에서 ${n} 개가 달라졌다`); return 1; }
  if (o['expect-none']) console.log('통과 — 거른 안에서 달라진 지시문 없음');
  return 0;
}

const FLAGS = new Set(['drawn', 'undrawn', 'expect-none']);
function main(argv) {
  const cmd = argv[0], pos = [], o = {};
  for (let i = 1; i < argv.length; i++) { if (argv[i].startsWith('--')) { const k = argv[i].slice(2); o[k] = FLAGS.has(k) ? true : argv[++i]; } else pos.push(argv[i]); }
  if (cmd === 'save' && pos.length === 1) return save(pos[0], o);
  if (cmd === 'diff' && pos.length === 2) return diff(pos[0], pos[1], o);
  console.error(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 17).join('\n'));
  return 2;
}
module.exports = { save, diff, parts, drawnOf };
if (require.main === module) { try { process.exit(main(process.argv.slice(2))); } catch (e) { console.error(e.stack || e.message); process.exit(1); } }
