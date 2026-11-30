/* 1안 대조 도구(tools/prompt-snapshot.cjs — 2026-11-30) — 두 번 찍으면 같다 · 설계표 사본(CITY_DESIGN_FILE)에서 한 사람 값 하나를 바꾸면 그 사람만 바뀐다 ·
   그린 사람 1안을 건드리면 --drawn --variant 1 --expect-none 이 1 로 끝난다 · 일상컷 길(서울 — 씨앗 고정이라 같은 답). 빠르게 기본 화풍 하나로. node tests/prompt-snapshot.cjs */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), os = require('node:os'), cp = require('node:child_process');
const R = path.join(__dirname, '..'), TOOL = path.join(R, 'tools', 'prompt-snapshot.cjs');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'city-snap-'));
const run = (args, env) => cp.spawnSync(process.execPath, [TOOL, ...args], { cwd: R, encoding: 'utf8', env: { ...process.env, ...env } });
const ok = (args, env) => { const r = run(args, env); assert.equal(r.status, 0, args.join(' ') + '\n' + r.stdout + r.stderr); return r.stdout; };
const J = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const person = k => k.split('|').slice(0, 2).join('|');
const QUICK = ['--styles', 'default', '--kinds', 'world,gpt,vista'];
let n = 0;

const a = path.join(tmp, 'a.json'), b = path.join(tmp, 'b.json');
ok(['save', a, ...QUICK]); ok(['save', b, ...QUICK]);
const A = J(a);
assert(Object.keys(A.hash).length > 2000, '세계 지시문 다 찍힘 — ' + Object.keys(A.hash).length); n++;
assert(Object.keys(A.hash).some(k => k.endsWith('|v2|world|exp=bold')) && Object.keys(A.hash).some(k => k.endsWith('|g|gpt')) && Object.keys(A.hash).some(k => k.endsWith('|-|vista')), '열쇠 꼴(2안 · GPT 주문 · 전경)'); n++;
assert(Object.keys(A.texts).length > 0 && Object.values(A.drawn).some(x => x.any), '글 표본 · 그린 사람'); n++;
assert.match(ok(['diff', a, b, '--expect-none']), /바뀜 0 · 더함 0 · 뺌 0/, '두 번 찍으면 같다'); n++;

/* 설계표 사본에서 한 사람(카드 × 세계)의 1안 눈 색 하나를 바꾼다 */
const D0 = J(path.join(R, 'data/city-design.json'));
const bodyOf = (D, key, w) => { const [c, l] = key.split(/-(.+)/); const city = D.cities.find(x => x.key === c); return ((l ? city.landmarks.find(x => x.key === l) : city).worlds || {})[w]; };
function flip(who) {
  const D = JSON.parse(JSON.stringify(D0)), [k, w] = who.split('|'), f = bodyOf(D, k, w).look.face;
  const vals = [...new Set(D0.cities.flatMap(c => Object.values(c.worlds || {}).map(b => b.look.face.eye_color)).filter(Boolean))];
  f.eye_color = vals.find(v => v !== f.eye_color);
  const file = path.join(tmp, 'design-' + who.replace('|', '-') + '.json'), out = path.join(tmp, 'flip-' + who.replace('|', '-') + '.json');
  fs.writeFileSync(file, JSON.stringify(D));
  ok(['save', out, ...QUICK], { CITY_DESIGN_FILE: file });
  return out;
}
const B = A.drawn, all = [...new Set(Object.keys(A.hash).map(person))];
const undrawn = all.find(p => !(B[p] || {}).any), drawn = all.find(p => (B[p] || {}).any);
assert(undrawn && drawn, '그린 사람 · 안 그린 사람이 다 있다');
for (const who of [undrawn, drawn]) {
  const f = flip(who), X = J(f), changed = Object.keys(A.hash).filter(k => A.hash[k] !== X.hash[k]);
  assert(changed.length > 0, who + ' 바뀜이 있다'); n++;
  assert.deepEqual([...new Set(changed.map(person))], [who], who + ' 만 바뀐다'); n++;
  assert(changed.some(k => k.split('|')[3] === 'v1' && k.split('|')[4] === 'world'), who + ' 1안 세계 지시문이 바뀐다'); n++;
  assert.deepEqual(Object.keys(X.hash).sort(), Object.keys(A.hash).sort(), who + ' 열쇠는 그대로'); n++;
  const guard = run(['diff', a, f, '--drawn', '--variant', '1', '--expect-none']);
  assert.equal(guard.status, who === drawn ? 1 : 0, who + ' --drawn --variant 1 --expect-none\n' + guard.stdout); n++;
  if (who === drawn) { assert.match(guard.stdout, new RegExp('바뀜 ' + who.replace('|', '\\|') + '\\|')); assert.equal(run(['diff', a, f, '--undrawn', '--expect-none']).status, 0, '안 그린 쪽만 보면 같다'); n++; }
  else { const s = ok(['diff', a, f, '--kind', 'world', '--variant', '1']); assert.match(s, /안 그린 · v1 · world: 바뀜 [1-9]/, '묶음 셈'); n++; }
}

/* 일상컷 — 서울만(씨앗 고정 · 계획기가 같은 설계표 사본을 읽는다) */
const c1 = path.join(tmp, 'c1.json'), c2 = path.join(tmp, 'c2.json');
ok(['save', c1, '--styles', 'default', '--kinds', 'casual', '--cards', 'seoul']); ok(['save', c2, '--styles', 'default', '--kinds', 'casual', '--cards', 'seoul']);
const C1 = J(c1);
assert.equal(C1.count.casual, 3 * require('../tools/casual-plan.cjs').CASUAL_N, '서울 세 세계 × 열한 장(2026-11-30) — ' + C1.count.casual); n++;
assert(Object.values(C1.texts).every(t => !/^ERR /.test(t)) && Object.keys(C1.hash).every(k => /^seoul\|(fantasy|steampunk|cyberpunk)\|[^|]+\|v[12]\|casual\|seed=\d+\|n=\d+$/.test(k)), '일상컷 열쇠 꼴 · 오류 없음'); n++;
assert.match(ok(['diff', c1, c2, '--expect-none']), /바뀜 0/, '일상컷도 두 번 찍으면 같다'); n++;
assert.equal(run(['save', path.join(tmp, 'x.json'), '--kinds', 'nope']).status, 1, '없는 갈래는 멈춘다'); n++;

fs.rmSync(tmp, { recursive: true, force: true });
console.log(`prompt-snapshot — ${n} 가지 통과`);
