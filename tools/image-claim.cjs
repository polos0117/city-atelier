#!/usr/bin/env node
/* 이미지 작업 잠금 — GPT 세션이 같은 카드를 둘이 그리지 않게(docs/IMAGE_AUTOMATION.md). 도시 공방은 하루 · 실행마다의 몫이 없다(원소 공방과 같다 — 사용자 2026-10-31). 원소 공방의 같은 도구에서 왔다(2026-11-19 도시 꼴). 2026-11-20 몫은 「한 도시의 한 세계」 — 열쇠 <도시>_<세계>(seoul_fantasy), 사용자 「세가지 세계를 다 한 번에 만드는게 아니고 한 세계씩」.
   pkm-atelier 의 image-runner 가 하는 일 가운데 「누가 무엇을 그리나」 만 — 지시문은 tools/prompt-pack.cjs, 검수 · 올리기는 문서대로 한다.

   잠금은 그림 저장소(옆의 city-atelier-img)의 records/automation/claims/<도시>.json 하나다. 바꿀 때마다 그 파일만 커밋해 일반 push 한다 —
   그 사이 다른 세션이 밀었으면 push 가 거절되고 이 도구는 제 커밋을 되돌린 뒤 멈춘다(다시 받고 처음부터).

     node tools/image-claim.cjs status                                   # 잠금 · 오늘 쓴 몫 · 다음 차례  (<몫> = <도시>_<세계>, 예 seoul_fantasy)
     node tools/image-claim.cjs next                                     # 다음에 그릴 도시와 빈 자리(읽기만)
     node tools/image-claim.cjs claim <도시> --execution <실행 ID>        # 잡는다 — 잡힌 도시만 못 잡는다(몫 없음)
     node tools/image-claim.cjs block <도시> --execution <실행 ID> --reason <까닭>   # 멈춘다(안전 거절 · 도구 오류 …). 잠금은 그대로 남는다
     node tools/image-claim.cjs done <도시> --execution <실행 ID>         # 끝 — data/img.json 에 빈 자리가 없어야 한다(코드 저장소를 pull 한 뒤).
                                                                         등록은 늦게 될 수 있어 다음 실행이 끝내도 된다(누가 끝냈는지 남는다)
     node tools/image-claim.cjs release <도시> --execution <실행 ID> --approval <사용자 말>   # 멈춘 잠금을 푼다 — 사용자가 정한 뒤에만
   --img <그림 저장소 경로>(기본 ../city-atelier-img) · --no-push(시험용 — 커밋만)
   환경 변수 CITY_DATA_ROOT — data/ 를 읽는 자리를 바꾼다(검사용, 기본은 이 저장소) */
'use strict';
const fs = require('node:fs'), path = require('node:path'), cp = require('node:child_process');
const ROOT = path.join(__dirname, '..');
const read = f => JSON.parse(fs.readFileSync(path.join(process.env.CITY_DATA_ROOT || ROOT, f), 'utf8'));
/* 몫 — null 이면 없다. 도시 공방도 원소처럼 없다 */
/* 2026-11-30 열한 장(사용자 「갈래나 의상 등의 늘은거에 비해 일상컷 수가 적으니 최대 생성 이미지수를 한장씩 더」 — 보통 칸 하나 더). 옛 판 화풍(OLD_SIZE_STYLES — 계획기와 같다)은 열 장 그대로 — 다 찬 옛 묶음을 빈 자리로 내지 않는다 */
const CASUAL_N_OLD = 10, OLD_SIZE_STYLES = ['kr_drawn_rim_dewy', 'painterly_concept', 'real_oil'], casualSize = st => OLD_SIZE_STYLES.includes(st) ? CASUAL_N_OLD : CASUAL_N;
const DAILY_MAX = null, EXECUTION_MAX = null, CASUAL_N = 11;   /* 2026-11-20 열 장(사용자 「포켓몬도 11장 까지 만드니까 그렇게 늘려도 되고」) — 필수 다섯(생활 장면 · 란제리풍 · 수영복 · 역할극 · 게임 코스프레) + 보통 셋(그 가운데 상황 노출 한 장) + 자유 설계 칸 둘(계획기 tools/casual-plan.cjs). 전엔 일곱(2026-11-11) */

/* ── 공방마다 다른 것: 그림 저장소 이름 · 차례 · 한 도시의 빈 자리 ── */
const IMG_REPO = 'city-atelier-img', WHAT = '도시 세계';
const P = (() => { const vm = require('node:vm'), ctx = { window: {}, console }; vm.createContext(ctx);
  for (const f of ['lib/prompt-spec.js', 'lib/look-spec.js', 'lib/prompt-city.js']) vm.runInContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), ctx);
  return ctx.window.AtelierPrompt; })();
/* 차례는 설계표 차례(서울이 처음) × 세계 차례(판타지 → 스팀펑크 → 사이버펑크) — 한 도시의 세계를 다 그린 뒤 다음 도시로(IMAGE_RULES 2절). 설계 미정 도시(worlds 가 빈)는 몫이 없다 */
function order() {
  const D = read('data/city-design.json'), wk = (D.vocab || {}).world_ko || {};
  return Array.from(P.cards(D)).flatMap(k => P.worldsOf(D, k).map(w => ({ key: k + '_' + w, city: k, world: w, title: (c => c ? (c.tier === 'landmark' ? c.cityKo + ' ' : '') + c.ko : k)(P.card(D, k)) + ' ' + (wk[w] || w) })));
}
/* 몫의 빈 자리 — 세계 그림 + 일상컷 열한 장(옛 판 화풍은 열 장 — casualSize, 번호는 세계마다). 열쇠가 도시만이면 그 도시의 세계 전부. 캐릭터만의 컷(casual90)은 일상 장수에 세지 않는다 */
function missing(key) {
  const D = read('data/city-design.json'), st = read('data/style.json')['default'];
  const i = key.indexOf('_'), city = i < 0 ? key : key.slice(0, i), only = i < 0 ? null : key.slice(i + 1);
  const by = (((((read('data/img.json').img || {})[city] || {}).byStyle || {})[st]) || {}).byForm || {}, out = [];
  for (const w of P.worldsOf(D, city).filter(w => !only || w === only)) {
    const key = city;
    const b = by[w] || {};
    if (!b.f) out.push(`${key}_${w}_${st}_f.webp`);
    out.push(...casualGap(key, st, (b.casual || {}).f || [], casualSize(st)).map(n => `${key}_${w}_${st}_f_casual${n}.webp`));
  }
  return out;
}
/* 전경(_vista) — 몫(missing)에 들지 않는다. 그리고 옛 판에 그대로 둔다(사용자 2026-11-30 「전경은 옛 판 그대로 둬」): 기본 화풍 새 판(kr_drawn_rim_dewy_r2)으로 다시 그리지 않는다 —
   그 도시 그 세계에 어느 화풍 판이든 전경이 있으면 찬 것. 아무 판에도 없을 때만 기본 화풍 이름으로 빈 자리를 낸다(전경은 도시에만 — 랜드마크 카드에는 없다).
   화면(lib/city-view.js vistaOf)은 고른 화풍에 전경이 없으면 다른 판 것을 깐다 — 그대로 */
function vistaGap(city) {
  const D = read('data/city-design.json'), st = read('data/style.json')['default'];
  if (city.includes('-') || city.includes('_')) return [];
  const bs = (((read('data/img.json').img || {})[city] || {}).byStyle) || {};
  return P.worldsOf(D, city).filter(w => !Object.values(bs).some(x => ((((x || {}).byForm || {})[w]) || {}).vista)).map(w => `${city}_${w}_${st}_vista.webp`);
}
/* 일상컷 — 모자란 장수만큼 비어 있는 가장 작은 번호(1·2·4 가 있으면 3·5) */
function casualGap(key, st, files, want) {
  const taken = new Set(files.map(f => Number((/_casual(\d+)\.webp$/.exec(f) || [])[1])).filter(n => n && n < 90)), out = [];
  for (let n = 1; taken.size + out.length < want; n++) if (!taken.has(n)) out.push(n);
  return out;
}
/* ── 여기부터 다른 공방(game · book · element)과 같다 ── */

function git(repo, ...a) { return cp.execFileSync('git', ['-C', repo, ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim(); }
const kst = d => new Date(d.getTime() + 9 * 3600e3).toISOString().slice(0, 10);
const claimRel = key => path.join('records', 'automation', 'claims', key + '.json');
function claims(img) {
  const dir = path.join(img, 'records', 'automation', 'claims');
  if (!fs.existsSync(dir)) return {};
  return Object.fromEntries(fs.readdirSync(dir).filter(f => f.endsWith('.json')).map(f => [f.slice(0, -5), JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'))]));
}
const last = c => c && c.runs && c.runs[c.runs.length - 1];
const open = c => { const r = last(c); return r && (r.status === 'working' || r.status === 'blocked') ? r : null; };
function used(all, now) {
  const runs = Object.values(all).flatMap(c => c.runs || []);
  return { kst: runs.filter(r => r.date_kst === kst(now)).length, utc: runs.filter(r => r.date_utc === now.toISOString().slice(0, 10)).length, runs };
}
function nextOf(all) {
  for (const x of order()) { if (open(all[x.key])) continue; const m = missing(x.key); if (m.length) return { ...x, missing: m }; }
  return null;
}
/* 그 파일만 커밋해 일반 push — 거절되면 제 커밋을 되돌리고 멈춘다 */
function publish(img, key, body, message, push) {
  git(img, 'fetch', '-q', 'origin', 'main');
  if (git(img, 'rev-parse', 'HEAD') !== git(img, 'rev-parse', 'origin/main')) throw new Error(IMG_REPO + ' 이 origin/main 과 다르다 — pull(또는 제 변경 정리) 뒤 다시');
  if (git(img, 'diff', '--cached', '--name-only')) throw new Error(IMG_REPO + ' 에 올려 둔(staged) 변경이 있다 — 정리한 뒤 다시');
  const rel = claimRel(key), file = path.join(img, rel), before = fs.existsSync(file) ? fs.readFileSync(file) : null;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, JSON.stringify(body, null, 1) + '\n');
  git(img, 'add', '--', rel);
  git(img, 'commit', '-q', '-m', message, '--', rel);
  if (!push) return git(img, 'rev-parse', 'HEAD');
  try { git(img, 'push', '-q', 'origin', 'HEAD:main'); }
  catch (e) {
    git(img, 'reset', '-q', '--soft', 'HEAD~1'); git(img, 'restore', '-q', '--staged', '--', rel);
    if (before) fs.writeFileSync(file, before); else fs.rmSync(file);
    throw new Error('push 가 거절됐다(그 사이 다른 세션이 밀었다) — 제 커밋은 되돌렸다. pull 한 뒤 status 부터 다시: ' + String(e.stderr || e.message).trim());
  }
  return git(img, 'rev-parse', 'HEAD');
}

function main(argv) {
  const cmd = argv[0], o = { push: true };
  for (let i = 1; i < argv.length; i++) {
    if (argv[i] === '--no-push') o.push = false; else if (argv[i].startsWith('--')) o[argv[i].slice(2)] = argv[++i]; else o.key = argv[i];
  }
  const img = path.resolve(o.img || path.join(ROOT, '..', IMG_REPO));
  if (!fs.existsSync(path.join(img, '.git'))) throw new Error(img + ' 가 없다 — ' + IMG_REPO + ' 를 코드 저장소 옆에 받는다');
  const all = claims(img), now = new Date();
  if (cmd === 'status' || cmd === 'next') {
    const nx = nextOf(all);
    if (cmd === 'next') { console.log(JSON.stringify(nx ? { next: nx.key, title: nx.title, missing: nx.missing } : { next: null, reason: '빈 자리가 있는 ' + WHAT + '이 없다(잠긴 것 빼고)' }, null, 1)); return 0; }
    const u = used(all, now);
    console.log(`오늘 잡은 ${WHAT}: Asia/Seoul ${u.kst}${DAILY_MAX ? '/' + DAILY_MAX : ''} · UTC ${u.utc}${DAILY_MAX ? '/' + DAILY_MAX : ''}${DAILY_MAX ? '' : ' (몫 없음)'}`);
    for (const [k, c] of Object.entries(all)) { const r = last(c); console.log(`  ${k} — ${r.status} · ${r.execution} · ${r.claimed_at}${r.reason ? ' · ' + r.reason : ''}${r.status === 'working' && !missing(k).length ? ' · 빈 자리 없음 — done 으로 끝낸다' : ''}`); }
    console.log('다음 차례: ' + (nx ? `${nx.key}(${nx.title}) — 빈 자리 ${nx.missing.length}` : '없음'));
    return 0;
  }
  if (!['claim', 'block', 'done', 'release'].includes(cmd) || !o.key || !o.execution) { console.error(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 15).join('\n')); return 2; }
  if (!order().some(x => x.key === o.key)) throw new Error('없는 ' + WHAT + ': ' + o.key);
  const c = all[o.key] || { key: o.key, runs: [] }, r = open(c);
  if (cmd === 'claim') {
    if (r) throw new Error(o.key + ' 는 이미 잡혀 있다(' + r.status + ' · ' + r.execution + ') — 시간이 지났다고 가져가지 않는다');
    const mine = Object.values(all).flatMap(x => x.runs || []).filter(x => x.execution === o.execution);
    if (EXECUTION_MAX && mine.length >= EXECUTION_MAX) throw new Error('이 실행(' + o.execution + ')은 벌써 ' + mine.map(x => x.key).join(',') + ' 를 잡았다 — 실행마다 ' + EXECUTION_MAX + '개');
    const u = used(all, now);
    if (DAILY_MAX && (u.kst >= DAILY_MAX || u.utc >= DAILY_MAX)) throw new Error('오늘 몫(' + DAILY_MAX + ')을 다 썼다 — Asia/Seoul ' + u.kst + ' · UTC ' + u.utc);
    const m = missing(o.key);
    if (!m.length) throw new Error(o.key + ' 는 빈 자리가 없다');
    c.runs.push({ key: o.key, execution: o.execution, status: 'working', claimed_at: now.toISOString(), date_kst: kst(now), date_utc: now.toISOString().slice(0, 10), missing: m });
  } else if (!r) throw new Error(o.key + ' 는 잡혀 있지 않다');
  else if (cmd === 'release') {
    if (!o.approval) throw new Error('--approval(사용자가 풀라고 한 말)이 있어야 한다');
    Object.assign(r, { status: 'released', approval: o.approval, released_by: o.execution, released_at: now.toISOString() });
  } else if (cmd === 'block' && r.execution !== o.execution) throw new Error(o.key + ' 를 이 실행이 잡고 있지 않다(' + r.execution + ')');
  else if (cmd === 'block') {
    if (!o.reason) throw new Error('--reason 이 있어야 한다');
    Object.assign(r, { status: 'blocked', reason: o.reason, blocked_at: now.toISOString() });
  } else {
    const m = missing(o.key);
    if (m.length) throw new Error('아직 빈 자리 ' + m.length + ' — 등록(코드 저장소 data/img.json)을 pull 한 뒤: ' + m.join(', '));
    if (r.status === 'blocked') throw new Error(o.key + ' 는 멈춰 있다(' + r.reason + ') — 사용자가 정한 뒤 release');
    Object.assign(r, { status: 'complete', done_at: now.toISOString(), done_by: o.execution });
  }
  const sha = publish(img, o.key, c, `잠금: ${o.key} ${cmd} (${o.execution}) [skip actions]`, o.push);
  console.log(JSON.stringify({ key: o.key, status: last(c).status, commit: sha, missing: last(c).missing }, null, 1));
  return 0;
}
module.exports = { missing, vistaGap, order, claims, nextOf, used, casualGap, casualSize, DAILY_MAX, EXECUTION_MAX, CASUAL_N, CASUAL_N_OLD, OLD_SIZE_STYLES };
if (require.main === module) { try { process.exit(main(process.argv.slice(2))); } catch (e) { console.error(e.message); process.exit(1); } }
