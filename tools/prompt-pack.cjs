#!/usr/bin/env node
/* 지시문 묶음 — 브라우저 없이 생성기와 같은 지시문·기록을 파일로(2026-10-31, game-atelier 의 tools/prompt-pack.cjs 를 원소 꼴로 — 그쪽은 pkm 에서. 도시 꼴은 2026-11-19).
   GPT 세션은 브라우저를 못 띄운다 — 생성기 화면(lib/studio.js)이 부르는 조립부(lib/prompt-city.js 의 build · buildCasual)를
   같은 값으로 불러, 한 카드의 자리(사는 세계마다 세계 그림 한 장 + 일상컷 열 장 — IMAGE_RULES 2절)의 지시문과 기록을 쓴다.
   기록(<자리>-ui.json)은 생성기 「기록 내보내기」 와 같은 꼴에 생성기 저장값(storage)을 더한 것 — 그 storage 를 생성기에 넣으면 같은 지시문이 나온다(tests/prompt-pack-screen.cjs).

   node tools/prompt-pack.cjs init <카드> --dir <작업 폴더> [--plan <세계 하나의 plan.json> …]
     작업 폴더에 settings.json(고칠 수 있는 칸만)을 만든다 — 이미 있으면 덮지 않고 멈춘다.
     --plan 은 일상컷 계획기(tools/casual-plan.cjs <카드> --world <세계> --out)의 plan.json — 세계마다 하나, 여럿 준다. 일상 컷의 선택값은 계획에서만 온다.
   node tools/prompt-pack.cjs build --dir <작업 폴더>
     settings.json 을 읽어 자리마다 <자리>-prompt.txt · <자리>-ui.json 과 차례표 INDEX.md 를 쓴다.
     세계 그림 자리는 여섯 장 몫(2026-11-29 사용자 「세계컷은 세계별 1안 2장, 2안 2장, gpt1,2 각 1장. 총 6장」) — <세계>-prompt.txt(우리 1안, 시트 1 · 2) ·
     <세계>-prompt2.txt(우리 2안, 시트 3 · 4 — 설계표 look.alt 가 있을 때, 기록 <세계>-ui2.json) · <세계>-free.txt(GPT 설계 주문, 시트 5 · 6).
     틀린 칸(없는 열쇠 · 표에 없는 값 · 사유 없는 직접 입력 · 그 카드가 안 사는 세계 · 계획에 없는 컷)이 하나라도 있으면 아무것도 쓰지 않고 1 로 끝난다.
   node tools/prompt-pack.cjs submit <채운 일상컷 지시문 파일> [--out <파일>]
     자유 설계 칸(2026-12-15) — 「…」 를 채운 지시문에서 설계 주문 줄을 뺀 제출본 <파일>-submit.txt 를 쓴다. 그림은 이 글로 그리고, 기록 generation.free_prompt 에 채운 지시문 통째, submitted_prompt 에 이 글.

   자리 — <세계>(세계 그림 — 첨부 없이 한 장씩) · <세계>-casualN(일상컷 — 그 세계 그림 첨부). 화풍은 늘 기본(data/style.json default). 고칠 수 있는 칸:
     worlds.<세계>   notes(scene · outfit · custom — 직접 입력, why) · look(params · faceDesignOn · silhouetteOn · exposure — 표에 없는 외형은 직접 입력이라 why) ·
                     shot(scene — 설계표 장면 변주 열쇠 · time · pose · expr · frame(실루엣 — 세계마다 제 갈래 · free · 비우면 카드 설계값 sil.<세계>) — 표의 값)
     casual.<자리>   scene · outfit · custom(직접 입력 — why) · exposure(moderate · low — 그 컷만 피부 노출 축을 낮춘다, why 필요) · color(옷 색 갈래 — 비우면 계획) · denier(d40 · d60 · d80 · none) ·
                     situ(none — 상황 노출 컷 · 갈래 자유 컷이 노출을 낮춰도 막혔을 때만 상황을 뺀다, why 필요) · 나머지는 계획 그대로
                     자유 설계 칸(계획의 sfree — 옷 자유 · 갈래 자유)은 지시문의 FREE DESIGN 덩어리를 맡은 쪽이 채워 그린다(채운 글은 기록 generation.free_prompt · free_design)
                     게임 코스프레 칸(계획의 cosplay — 게임 · 캐릭터 · 재단은 계획기가 정한다)은 지시문 그대로 그리고, 그린 코스프레는 기록 generation.cosplay = { game, character, cut }(INDEX.md 안내)
     세계 그림의 노출은 worlds.<세계>.look.exposure. 낮추는 것은 필터 거절 뒤 노출 낮추기(사용자 2026-11-01 「필터 문제로 막히면 재시도 후, 노출 수위를 낮춰가며 재시도로」 — IMAGE_RULES 1절) 에만 */
'use strict';
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm'), crypto = require('node:crypto');
const ROOT = path.join(__dirname, '..');
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const ctx = { window: {}, console }; vm.createContext(ctx);
for (const f of ['lib/prompt-spec.js', 'lib/look-spec.js', 'lib/casual-tree.js', 'lib/casual-tree-v2.js', 'lib/prompt-city.js']) vm.runInContext(read(f), ctx);
ctx.window.AtelierTemper = require(path.join(ROOT, 'lib', 'temper.js'));   /* 기질(2026-12-03) — 생성기와 같은 지시문(표 · data/temper-cast.json 을 data/ 에서) */
const T = ctx.window.AtelierSpec, C2 = ctx.window.AtelierCasualTreeV2, P = ctx.window.AtelierPrompt;
const D = JSON.parse(read('data/city-design.json')), S = JSON.parse(read('data/style.json'));
const tree = JSON.parse(read('data/casual-tree.json')), tree2 = JSON.parse(read('data/casual-tree-v2.json'));
const Deal = require('./gpt-deal.cjs');   /* GPT 설계 안마다의 몫(2026-12-28) */
const PLAN = require('./casual-plan.cjs'), STYLE = S['default'];
const sha = s => crypto.createHash('sha256').update(s).digest('hex');
const DEFS = (T.PARAM_DEFS || []).filter(d => T.IDENTITY_GROUPS.includes(d.group) && !T.IDENTITY_EXCLUDED.includes(d.key));
const keys = rows => rows.map(r => Array.isArray(r) ? r[0] : r.key).filter(v => v && v !== '__custom__');
const TEXT = T.NOTES.map(n => n.id);
const SHOT = { scene: null, time: T.WORLD_TIMES, pose: T.WORLD_POSES, expr: Object.keys(T.EXPRESSION_DETAIL || {}).map(k => [k]), frame: null };   /* frame — 실루엣(2026-11-09, 세계마다 제 갈래 · free · 비우면 카드 설계값) */
const FIXED = { overall_intensity: 'strong', skin_exposure: 'bold' };

function cardOf(key) { return PLAN.cardOf(key); }
const worldFile = (key, w) => P.fileName(key, w, STYLE);
/* 자리 — 세계마다 세계 그림(우리 1안, 2안이 있으면 2안도), 그 뒤에 그 세계의 일상컷(계획에서).
   2안 자리(2026-11-29)는 slot <세계>2 · 파일 <세계>-prompt2.txt · <세계>-ui2.json — 올릴 파일 이름 · 기록 자리는 1안과 같다(고른 한 장만 올린다) */
const fileOf = (s, what) => s.kind === 'world' && s.variant === 2 ? s.world + '-' + what + '2' + (what === 'ui' ? '.json' : '.txt') : s.slot + '-' + what + (what === 'ui' ? '.json' : '.txt');
function slots(card, plans) {
  const out = [];
  for (const w of card.worlds) {
    out.push({ slot: w, kind: 'world', world: w, attach: [], variant: 1 });
    if (P.altOf(D, card.key, w)) out.push({ slot: w + '2', kind: 'world', world: w, attach: [], variant: 2 });
    for (const p of plans.filter(p => p.world === w)) for (const c of p.cuts) out.push({ slot: w + '-casual' + c.n, kind: 'casual', world: w, attach: [worldFile(card.key, w)], cut: c });
  }
  return out;
}
const readPlans = list => (list || []).map(f => ({ ...JSON.parse(fs.readFileSync(f, 'utf8')), path: path.resolve(f) }));

function initSettings(card, planPaths) {
  const plans = readPlans(planPaths);
  for (const p of plans) {
    if (p.card !== card.key) throw new Error('계획이 다른 카드 것이다: ' + p.card);
    if (!card.worlds.includes(p.world)) throw new Error(card.key + ' 는 ' + p.world + ' 에 안 산다');
  }
  if (new Set(plans.map(p => p.world)).size !== plans.length) throw new Error('한 세계에 계획 하나');
  return {
    _: 'tools/prompt-pack.cjs 의 설정 — 고칠 수 있는 칸만 있다. 직접 입력(글 칸 · 표에 없는 외형)엔 why 에 까닭을 적는다. 고친 뒤 build',
    card: card.key, style: STYLE, plans: plans.map(p => p.path),
    worlds: Object.fromEntries(card.worlds.map(w => [w, { notes: {}, look: { params: {}, faceDesignOn: true, silhouetteOn: true, exposure: T.EXPOSURE_DEFAULT }, shot: {}, why: '' }])),
    casual: Object.fromEntries(slots(card, plans).filter(s => s.kind === 'casual').map(s => [s.slot, { scene: '', outfit: '', custom: '', color: '', denier: '', situ: '', why: '' }]))
  };
}

function validate(set, card, plans) {
  const errs = [], list = slots(card, plans);
  const unknown = (obj, allowed, where) => Object.keys(obj || {}).forEach(k => { if (!allowed.includes(k)) errs.push(where + ' 에 없는 칸 ' + k); });
  if (set.card !== card.key) errs.push('settings.card 가 ' + card.key + ' 가 아니다');
  if (set.style !== STYLE) errs.push('화풍은 기본(' + STYLE + ') 하나다 — data/style.json');
  unknown(set.worlds, card.worlds, 'worlds');
  for (const w of card.worlds) {
    const x = (set.worlds || {})[w], where = 'worlds.' + w;
    if (!x) { errs.push(where + ' 가 없다'); continue; }
    unknown(x, ['notes', 'look', 'shot', 'why'], where);
    unknown(x.notes, TEXT, where + '.notes');
    let manual = TEXT.some(k => ((x.notes || {})[k] || '').trim());
    const l = x.look || {};
    unknown(l, ['params', 'faceDesignOn', 'silhouetteOn', 'exposure'], where + '.look');
    if (!T.EXPOSURE_KEYS.includes(l.exposure)) errs.push(where + '.look.exposure 는 ' + T.EXPOSURE_KEYS.map(k => k || "''").join(' · ') + ' 중 하나');
    for (const k of ['faceDesignOn', 'silhouetteOn']) if (typeof l[k] !== 'boolean') errs.push(where + '.look.' + k + ' 는 true · false');
    for (const [k, v] of Object.entries(l.params || {})) {
      const base = k.replace(/_custom$/, ''), d = DEFS.find(x => x.key === base);
      if (!d) { errs.push(where + '.look.params 에 없는 외형 ' + k); continue; }
      if (typeof v !== 'string' || !v) { errs.push(where + '.look.params.' + k + ' 는 글'); continue; }
      if (k !== base) { manual = true; if ((l.params || {})[base] !== '__custom__') errs.push(where + '.look.params.' + k + ' 는 ' + base + ' 가 __custom__ 일 때만'); continue; }
      if (v === '__custom__') { if (!((l.params || {})[k + '_custom'] || '').trim()) errs.push(where + '.look.params.' + k + '_custom 이 비었다'); continue; }
      if (!keys(d.options).includes(v) && !(T.COLOR_KEYS[k] && /^#[0-9a-f]{6}$/i.test(v))) errs.push(where + '.look.params.' + k + ' 의 값 ' + v + ' 가 표에 없다(직접 입력은 __custom__ + ' + k + '_custom)');
    }
    unknown(x.shot, Object.keys(SHOT), where + '.shot');
    const sh = x.shot || {}, norm = P.normShot(D, card.key, w, sh);
    for (const k of Object.keys(SHOT)) if (sh[k] && norm[k] !== sh[k]) errs.push(where + '.shot.' + k + ' 의 값 ' + sh[k] + ' 가 표에 없다');
    if (manual && !(x.why || '').trim()) errs.push(where + ' 에 직접 입력이 있는데 why 가 비었다');
  }
  const cs = list.filter(s => s.kind === 'casual').map(s => s.slot);
  unknown(set.casual, cs, 'casual');
  for (const s of cs) {
    const x = (set.casual || {})[s];
    if (!x) { errs.push('casual.' + s + ' 가 없다'); continue; }
    unknown(x, [...TEXT, 'exposure', 'color', 'denier', 'situ', 'why'], 'casual.' + s);
    if (x.color != null && x.color !== '' && !(T.CASUAL.colors || []).some(g => g.key === x.color)) errs.push('casual.' + s + '.color 는 ' + T.CASUAL.colors.map(g => g.key).join(' · ') + ' 중 하나(비우면 계획기가 고른 갈래)');
    if (x.denier != null && x.denier !== '' && x.denier !== 'none' && !(T.CASUAL.deniers || []).some(g => g.key === x.denier)) errs.push('casual.' + s + '.denier 는 ' + T.CASUAL.deniers.map(g => g.key).join(' · ') + ' · none 중 하나');
    if (x.situ != null && x.situ !== '') { if (x.situ !== 'none') errs.push('casual.' + s + '.situ 는 none(빼기)만 — 상황은 계획기가 정한다'); else if (!(x.why || '').trim()) errs.push('casual.' + s + '.situ 를 뺐는데 why(막힌 까닭)가 비었다'); }
    if (x.exposure != null && x.exposure !== '') { if (!['moderate', 'low'].includes(x.exposure)) errs.push('casual.' + s + '.exposure 는 moderate · low(낮추기만)'); else if (!(x.why || '').trim()) errs.push('casual.' + s + '.exposure 를 낮췄는데 why(막힌 까닭)가 비었다'); }
    if (TEXT.some(k => (x[k] || '').trim()) && !(x.why || '').trim()) errs.push('casual.' + s + ' 에 직접 입력이 있는데 why 가 비었다');
  }
  for (const p of plans) {
    if (p.card !== card.key || !card.worlds.includes(p.world)) { errs.push('계획 ' + p.path + ' 이 이 카드 · 세계 것이 아니다'); continue; }
    if (p.style && p.style !== STYLE) errs.push('계획 ' + p.world + ' 의 화풍 ' + p.style + ' 가 기본이 아니다');
    for (const cut of p.cuts) {
      if (cut.sfree) continue;   /* 자유 설계 칸은 장면을 짜지 않는다(2026-11-11) */
      const { n, ...sc } = cut, fixed = C2.repair(C2.make(P.lifeTree(tree2, tree, PLAN.LIFE), tree), { ...sc }, card.g);
      for (const k of C2.ORDER) if ((fixed[k] || '') !== (sc[k] || '')) errs.push(`계획 ${p.world} 컷 ${n} 의 ${k}=${sc[k]} 가 트리에 안 맞는다`);
    }
  }
  return errs;
}

/* 생성기 저장값(lib/studio.js 의 save() 꼴) — 그 카드 · 세계 · 자리 하나 */
function storageOf(card, s, x, scene) {
  const nk = card.key + '|' + (s.kind === 'casual' ? 'casual' : s.world);
  const st = { card: card.key, out: s.kind === 'casual' ? 'casual' : 'world', world: s.world, style: STYLE, notes: {}, looks: {}, shots: {}, walked: {}, casualN: s.cut ? s.cut.n : 1, scenes: {} };
  if (s.kind === 'world') { st.notes[nk] = x.notes || {}; st.looks[nk] = s.variant === 2 ? { ...x.look, variant: 2 } : x.look; st.shots[nk] = P.normShot(D, card.key, s.world, x.shot); }   /* 2안 — 생성기 설계 단계의 「2안」 과 같은 값(look.variant) */
  if (scene) st.scenes[card.key] = scene;
  return st;
}
function recordOf(card, set, s) {
  if (s.kind === 'world') {
    const x = set.worlds[s.world], opts = { style: STYLE, notes: x.notes || {}, look: s.variant === 2 ? { ...x.look, variant: 2 } : x.look, shot: P.normShot(D, card.key, s.world, x.shot) };
    return { ...P.record(D, S, card.key, s.world, opts), record: `records/${card.key}/${s.world}.${STYLE}-ui.json`, storage: storageOf(card, s, x) };
  }
  const { n, ...cut } = s.cut, x = set.casual[s.slot];
  const scene = { ...cut, axes: { ...FIXED, ...(cut.axes || {}) }, aspect: cut.aspect || '2:3', unlocked: cut.unlocked || [] };   /* 화면비는 계획대로(2026-11-23 — 옛 계획은 2:3) */
  for (const k of TEXT) if ((x[k] || '').trim()) scene[k] = x[k]; else delete scene[k];
  if (x.exposure) scene.axes.skin_exposure = x.exposure;
  if (x.color) { scene.color = x.color; delete scene.wcol; }   /* 옷 색 · 데니어 · 상황(2026-11-09 삼국지에서) — 손으로 준 옷 색이면 세계컷 색(2026-12-11)은 뺀다 */
  if (x.denier === 'none') delete scene.denier; else if (x.denier) scene.denier = x.denier;
  if (x.situ === 'none') { delete scene.situ; delete scene.gsitu; }
  return { ...P.casualRecord(D, S, card.key, scene, { world: s.world, style: STYLE, tree, tree2, life: PLAN.LIFE, props: PLAN.PROPS, cosplay: PLAN.COSPLAY, anime: PLAN.ANIME }, n), record: PLAN.recordRel(card.key, s.world, n), storage: storageOf(card, s, x, scene) };
}

/* 세계컷 여섯 장(2026-11-29) — 세계마다 시트 1 · 2 = 우리 1안, 3 · 4 = 우리 2안(없으면 비움), 5 = GPT 설계 1, 6 = GPT 설계 2 */
function sixOf(card) {
  const out = [];
  for (const w of card.worlds) {
    const alt = P.altOf(D, card.key, w);
    out.push({ world: w, sheet: 1, ko: '우리 1안', file: w + '-prompt.txt', design: 'ours1' }, { world: w, sheet: 2, ko: '우리 1안', file: w + '-prompt.txt', design: 'ours1' },
      { world: w, sheet: 3, ko: alt ? '우리 2안' : '(2안 없음)', file: alt ? w + '-prompt2.txt' : '—', design: alt ? 'ours2' : '—' }, { world: w, sheet: 4, ko: alt ? '우리 2안' : '(2안 없음)', file: alt ? w + '-prompt2.txt' : '—', design: alt ? 'ours2' : '—' },
      { world: w, sheet: 5, ko: 'GPT 설계 1', file: w + '-free.txt(Design 1)', design: 'gpt1' }, { world: w, sheet: 6, ko: 'GPT 설계 2', file: w + '-free.txt(Design 2)', design: 'gpt2' });
  }
  return out;
}
/* 그 자리의 그림 크기(2026-11-23) — 세계 그림은 2:3, 일상컷은 기록의 scene.aspect(계획) */
const sizeOf = (s, rec) => { const a = s.kind === 'world' ? '2:3' : ((rec.scene || {}).aspect || '2:3'), wh = C2.aspectSize(T2V, a); return a + ' ' + wh[0] + '×' + wh[1]; };
const T2V = { v2: tree2, v1: tree };
function build(dir) {
  const set = JSON.parse(fs.readFileSync(path.join(dir, 'settings.json'), 'utf8'));
  const card = cardOf(set.card), plans = readPlans(set.plans);
  const errs = validate(set, card, plans);
  if (errs.length) { for (const e of errs) console.error('  X ' + e); console.error('settings.json 에 ' + errs.length + ' 가지 — 아무것도 안 썼다'); return 1; }
  const out = slots(card, plans).map(s => ({ s, rec: recordOf(card, set, s) }));
  for (const { s, rec } of out) if (!rec.prompt) { console.error('  X ' + s.slot + ' 지시문이 비었다'); return 1; }
  for (const { s, rec } of out) {
    fs.writeFileSync(path.join(dir, fileOf(s, 'prompt')), rec.prompt);
    fs.writeFileSync(path.join(dir, fileOf(s, 'ui')), JSON.stringify(rec, null, 1) + '\n');
    /* GPT 설계 주문(2026-11-09, 2026-11-20 칸 채우기) — 세계마다 <세계>-free.txt 하나(우리 1안 지시문 위에 칸 — 목록은 1안 · 2안 둘 다 뺀다, 2026-11-29) */
    if (s.kind === 'world' && s.variant === 1) fs.writeFileSync(path.join(dir, s.slot + '-free.txt'), P.buildWorldFree(D, S, card.key, s.world, { style: STYLE, variant: 1, dealt: Deal.brief({ P, D, T }, card.key, s.world) }));
  }
  /* 옷 목록(2026-11-09 「일상컷도 우리쪽 의상자료를 참고하라고해서 여기 없는걸 선택하라고 하자」) — 옷 자유 컷은 이 목록에 없는 옷을 짓는다 */
  fs.writeFileSync(path.join(dir, 'outfit-catalog.md'), '# Our outfit catalog — every outfit type we already use for casual cuts\n\nFor a free-design cut, design an outfit that is NOT on this list.\n\n' + (tree.outfits || []).map(f => '## ' + f.key + ' — ' + f.en + '\n' + (f.items || []).map(i => '- ' + i.en).join('\n')).join('\n\n') + '\n');
  const rows = out.map(({ s, rec }, i) => `| ${i + 1} | ${s.slot} | ${s.kind === 'world' ? (s.variant === 2 ? '세계 그림 — 우리 2안 · 시트 3 · 4(첨부 없이)' : '세계 그림 — 우리 1안 · 시트 1 · 2(첨부 없이)') : s.cut.sfree ? (s.cut.gfree ? '일상 — 갈래 자유(덩어리 채우기)' : '일상 — 옷 자유(덩어리 채우기)') : PLAN.isCosplay(s.cut) ? '일상 — 게임 코스프레' : '일상(버전2)'} | ${s.attach.join(' + ') || '없음'} | ${sizeOf(s, rec)} | ${rec.file} | ${rec.record} | ${fileOf(s, 'prompt')} · ${sha(rec.prompt).slice(0, 12)} |`);
  fs.writeFileSync(path.join(dir, 'INDEX.md'), `# ${card.key}(${card.c.ko}) — 지시문 묶음\n\n만든 때 ${new Date().toISOString()} · 화풍 ${STYLE} · 사는 세계 ${card.worlds.join(' · ')} · 계획 ${plans.map(p => p.world).join(' · ') || '없음(일상 자리 없음)'}\n\n` +
    '**세계 그림 → 멈춤 → 일상컷**. 세계 그림은 세계마다 **여섯 장**(2026-11-29 사용자 「세계컷은 세계별 1안 2장, 2안 2장, gpt1,2 각 1장. 총 6장으로 바꿔줘」 — 기준 그림 없이 한 장씩, 아래 「세계컷 여섯 장」 표): **시트 1 · 2 = 우리 1안 `<세계>-prompt.txt` 그대로 두 번 · 3 · 4 = 우리 2안 `<세계>-prompt2.txt` 그대로 두 번 · 5 = GPT 설계 1 · 6 = GPT 설계 2**(`<세계>-free.txt` 주문 하나로 두 설계 — 칸 채우기: 주문 아래 우리 1안 지시문을 통째로 주고 맡은 쪽은 표시한 칸만 채운다 — [HAIRSTYLE: …] · [HAIR COLOUR: …] · [BUILD: …] · [COSTUME SILHOUETTE: …](목록 글 그대로 — 우리 1안 · 2안 것은 목록에 없다) · Design idea, Face 줄 열한 칸([IMPRESSION] · [SKIN TONE] · [FACE SHAPE] · [CHEEKS] · [EYE SHAPE] · [EYE SPACING] · [EYE DETAIL] · [EYE COLOUR] · [BROWS] · [NOSE] · [LIPS] — 우리 두 안과 다르게 목록 글 그대로, 피부 · 눈 색만 우리 것 그대로도 된다, 우리 어느 안 · 다른 설계와 얼굴 칸 넷 이상 같으면 안 된다), 표정 줄은 고쳐도 되고 Stance and hands · Setting detail 은 채우거나 지운다. 나머지 줄은 글자 그대로. 두 장 다 첫 줄 SUMMARY: 다음에 채운 지시문 전체 **값은 주문서 「Shares」 의 제 설계 몫에서만 고른다**(2026-12-28 — 다른 설계 몫 · 목록 밖은 걸린다) — 그리기 전에 `node tools/world-fill-check.cjs <카드> <세계> <채운 글> --other <다른 장>` 이 통과해야 한다). 2안이 없는 사람(그린 사람 — 다시 그릴 때 사용자가 부탁하면 `python3 -I -X utf8 tools/city-design.py alt <카드> <세계>` 로 더한다)은 시트 3 · 4 가 빈다(번호는 그대로). 여섯 장을 번호대로 붙여 보이고 **멈추고 묻는다** — 고르기 전엔 일상컷으로 넘어가지 않고 세계 그림도 올리지 않는다. 고른 장만 올리고 기록 `generation.design` 에 `ours1`(시트 1 · 2) · `ours2`(3 · 4) · `gpt1`(5) · `gpt2`(6) 를 적는다(GPT 장이면 실제로 넘긴 지시문 `generation.free_prompt` 도). 고른 안은 그림 등록 워크플로가 기록의 `generation.design` 을 읽어 설계표 `look.pick` 에 적는다(GPT 세션은 설계표를 손대지 않는다) — **2안을 골랐으면** 올린 뒤 코드 저장소에 「고른 안」 커밋이 생기고 pull 한 다음 일상컷 계획을 짠다(계획기 · 생성기 · 도시 무대가 고른 안을 읽는다). 기록은 2안 자리의 `<세계>-ui2.json` 을 그 이름(`<세계>.<화풍>-ui.json`)으로.\n\n' +
    '## 세계컷 여섯 장\n\n| 세계 | 시트 | 설계 | 지시문 | generation.design |\n|---|---|---|---|---|\n' + sixOf(card).map(r => `| ${r.world} | ${r.sheet} | ${r.ko} | ${r.file} | ${r.design} |`).join('\n') + '\n\n' +
    '**일상컷 자유 설계 칸 두 장**(2026-11-11 — 사용자 「장소·활동·자세·구도·의상을 자유롭게 설계해줘 … 필수갈래랑 상황노출 두개를 묶어서 이렇게 가자. 그리고 지금 맡겨놓은 일상컷 1장도 같이 이런식으로」) — 계획에 「옷 자유」 · 「갈래 자유」 로 적힌 컷은 장면 줄 대신 `FREE DESIGN:` 덩어리다. 그 사람(첨부 그림 · 지시문의 그 도시 줄)에서 출발해 장소 · 활동 · 자세 · 구도 · 의상을 지어 **덩어리의 「…」 줄(Place · Activity · Pose · Framing · Outfit)을 채운 뒤** 그린다 — 「Recent scenes to avoid」 와 비슷한 장면은 피하고, 옷은 이 묶음의 `outfit-catalog.md`(우리가 쓰는 옷 전부)에 **없는 것**. 갈래 자유 컷은 `Outfit family (required)` · `Situation (required)` 두 줄을 둘 다 지킨다. 덩어리 밖의 줄(얼굴 · 화풍 · 몸 · 첨부 그림)은 낱말 하나 고치지 않는다. **그릴 때는 `node tools/prompt-pack.cjs submit <채운 지시문 파일>` 이 쓰는 제출본(`-submit.txt` — 설계 주문 줄을 뺀 글, 2026-12-15 지시문 검토 4묶음)을 그림 모델에 넘긴다** — Framing 이 출력과 다른 비율 · 방향을 말하면 거절하니 고쳐 다시. 채운 글은 기록에 남긴다 — `generation.free_prompt`(채운 지시문 통째) · `generation.free_design`(채운 덩어리) · `generation.submitted_prompt`(넘긴 제출본), `casual-plan.cjs --check` 가 본다.\n\n' +
    '**게임 코스프레 컷**(원소 공방 2026-11-15 에서 옮김 · 도시 2026-11-20 — 일상컷 필수 다섯 중 하나) — 계획에 「게임 코스프레」 로 적힌 컷은 의상 자체가 그 게임 캐릭터를 드러내는 코스튬 컷이다(그녀가 그 캐릭터의 코스프레를 입은 것 — 얼굴 · 머리색 · 몸은 첨부 그림 그대로). 게임 · 캐릭터 이름이 지시문에 들어가는 것은 이 갈래만의 예외(사용자 결정). 캐릭터 · 재단은 **계획기가 정했다**(Outfit 줄에 이미 있다) — 지시문 그대로 그리고 캐릭터를 바꾸지 않는다. 기록에 **`generation.cosplay = { "game": "<게임 열쇠>", "character": "<그린 캐릭터 영어 이름>", "cut": "<재단 열쇠>" }`** 를 꼭 남긴다(장면 `scene.cosplay` 의 game · character · cut 그대로) — 계획기가 이 공방 그림 저장소의 이 칸과 아직 안 그린 계획 파일의 예약을 읽어 다음에 안 쓴 캐릭터 · 재단을 고른다(`casual-plan.cjs --check` 가 본다).\n\n' +
    '차례대로 그린다. 「크기」 칸은 표준 크기다 — 같은 비율로 더 크게 온 그림(ChatGPT 화면의 1:1 1254×1254 등)은 맞는 그림이니 다시 만들지 말고, WebP 로 바꿀 때 표준 크기로 줄인다(2026-11-24). 세계 그림은 기준 그림 없이 한 장씩, 일상컷은 그 세계 그림(이 세션의 원본, 이미 등록된 것이면 그림 저장소의 webp)을 붙인다. `<자리>-prompt.txt` 를 고치지 않고 그대로 낸다(임의 설계 주문으로 제 지시문을 쓰는 것 · 자유 설계 칸의 덩어리를 채우는 것만 예외).\n\n' +
    '| 차례 | 자리 | 갈래 | 첨부 | 크기 | 올릴 파일 | 기록 자리 | 지시문 · sha256 |\n|---|---|---|---|---|---|---|---|\n' + rows.join('\n') + '\n');
  console.log(`${card.key}(${card.c.ko}) — ${out.length} 자리 → ${dir}`);
  return 0;
}

/* 자유 설계 제출본(2026-12-15 지시문 검토 4묶음, 사용자 「4번 묶음 진행」) — 「…」 를 채운 일상컷 지시문 → 그림 모델에 보낼 글(설계 주문 줄 — 머리 · 피할 최근 장면 · 자주 쓴 소품 · 사건 종류 · 기질 · 옷 갈래 … — 을 뺀 것,
   lib/casual-tree-v2.js freeSubmit). 채운 줄이 빠졌거나 Framing 이 출력과 다른 비율 · 방향을 말하면(freeCheck — 검토 I118) 쓰지 않고 1. 기록: free_prompt = 채운 지시문 통째, submitted_prompt = 이 글 */
function submit(file, out) {
  const text = fs.readFileSync(file, 'utf8').replace(/\s+$/, '');
  if (!/^FREE DESIGN: /m.test(text)) { console.error('FREE DESIGN 덩어리가 없다 — 자유 설계 칸만 제출본을 만든다: ' + file); return 1; }
  const errs = C2.freeCheck(text);
  if (errs.length) { console.error('틀림\n  ' + errs.join('\n  ')); return 1; }
  const sub = C2.freeSubmit(text), dst = out || file.replace(/(\.txt)?$/, '-submit.txt'), w = s => s.split(/\s+/).filter(Boolean).length;
  fs.writeFileSync(dst, sub + '\n');
  console.log('→ ' + dst + ' — ' + w(sub) + ' 낱말(채운 지시문 ' + w(text) + ')');
  return 0;
}
function main(argv) {
  const cmd = argv[0], o = { plan: [] };
  for (let i = 1; i < argv.length; i++) {
    if (argv[i] === '--plan') o.plan.push(argv[++i]); else if (argv[i].startsWith('--')) o[argv[i].slice(2)] = argv[++i]; else o.key = argv[i];
  }
  if (cmd === 'submit') return submit(o.key, o.out);
  if (!o.dir || !['init', 'build'].includes(cmd)) { console.error(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 20).join('\n')); return 2; }
  if (cmd === 'build') return build(o.dir);
  const card = cardOf(o.key), f = path.join(o.dir, 'settings.json');
  if (fs.existsSync(f)) { console.error(f + ' 가 이미 있다 — 덮지 않는다'); return 1; }
  fs.mkdirSync(o.dir, { recursive: true });
  fs.writeFileSync(f, JSON.stringify(initSettings(card, o.plan), null, 1) + '\n');
  console.log('→ ' + f);
  return 0;
}
module.exports = { slots, initSettings, validate, recordOf, build, cardOf, fileOf, sixOf };
if (require.main === module) { try { process.exit(main(process.argv.slice(2))); } catch (e) { console.error(e.message); process.exit(1); } }
