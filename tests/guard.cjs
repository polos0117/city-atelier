/* 글 원본 가드(tools/guard-check.cjs · .github/workflows/guard.yml — 2026-11-30) — 임시 git 저장소에서 가드를 돌려 본다.
   polos0117 이 글 원본을 바꿈 → 되돌림 · Claude → 그대로 · polos0117 이 일상컷 자료 → 그대로 · [allow-text] → 그대로 · 다시 돌려도 같음 ·
   GPT 커밋 뒤 Claude 가 같은 파일 다른 곳을 고침 → GPT 바뀜만 풀림 · GPT 커밋 잇달아 둘 → 맨 앞까지 · 경계 앞 옛 커밋은 안 봄 · 로컬 검사. node tests/guard.cjs */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), os = require('node:os'), cp = require('node:child_process');
const TOOL = path.join(__dirname, '..', 'tools', 'guard-check.cjs');
const G = require(TOOL);
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'city-guard-'));
const git = (args, env) => { const r = cp.spawnSync('git', args, { cwd: dir, encoding: 'utf8', env: { ...process.env, ...env } }); assert.equal(r.status, 0, 'git ' + args.join(' ') + '\n' + r.stderr); return r.stdout.trim(); };
const W = (f, s) => { fs.mkdirSync(path.dirname(path.join(dir, f)), { recursive: true }); fs.writeFileSync(path.join(dir, f), s); };
const R = f => fs.readFileSync(path.join(dir, f), 'utf8');
const WHO = {
  gpt: { GIT_AUTHOR_NAME: 'polos0117', GIT_AUTHOR_EMAIL: '87516005+polos0117@users.noreply.github.com' },
  gpt2: { GIT_AUTHOR_NAME: 'polos0117', GIT_AUTHOR_EMAIL: 'someone@example.com' },
  claude: { GIT_AUTHOR_NAME: 'Claude', GIT_AUTHOR_EMAIL: 'noreply@anthropic.com' }
};
const commit = (who, msg, files) => { for (const [f, s] of Object.entries(files)) W(f, s); git(['add', '-A']); git(['-c', 'user.name=x', '-c', 'user.email=x@x', 'commit', '-q', '-m', msg], WHO[who]); return git(['rev-parse', 'HEAD']); };
const quiet = fn => { const log = console.log; console.log = () => {}; try { return fn(); } finally { console.log = log; } };
const run = from => quiet(() => G.revert(dir, { from }));
const LONG = n => Array.from({ length: 30 }, (_, i) => 'line ' + i + (i === n ? ' X' : '')).join('\n') + '\n';
let n = 0;

git(['init', '-q', '-b', 'main']);
/* 경계 앞 — 옛 GPT 커밋(가드가 생기기 전)은 보지 않는다 */
const base0 = { 'data/city-design.json': '{"v":0}\n', 'data/style.json': '{"s":0}\n', 'lib/prompt-spec.js': LONG(-1), 'lib/look-spec.js': '// look 0\n', 'data/casual-index.json': '{"c":0}\n', 'data/img.json': '{"img":{}}\n' };
commit('claude', '처음', base0);
commit('gpt', 'old GPT edit before guard', { 'data/style.json': '{"s":"old-gpt"}\n' });
const from = commit('claude', '가드 더함', { 'tools/guard-check.cjs': '// guard\n' });
assert.equal(G.boundary(dir), from, '경계 = 가드 파일을 더한 커밋'); n++;

/* 1. polos0117 이 설계표를 바꿈 → 되돌림 */
const bad1 = commit('gpt', 'Fix design text', { 'data/city-design.json': '{"v":"gpt"}\n', 'data/img.json': '{"img":{"a":1}}\n' });
/* 2. Claude 가 화풍표를 바꿈 → 그대로 */
commit('claude', '화풍 판', { 'data/style.json': '{"s":"claude"}\n' });
/* 3. polos0117 이 일상컷 자료 → 그대로 */
commit('gpt2', 'index casual scenes', { 'data/casual-index.json': '{"c":"gpt"}\n' });
/* 4. [allow-text] → 그대로 */
commit('gpt', '사용자가 손으로 고침 [allow-text]', { 'lib/look-spec.js': '// look hand\n' });
let res = run(from);
assert.equal(R('data/city-design.json'), '{"v":0}\n', 'GPT 가 바꾼 설계표는 그 커밋 앞으로'); n++;
assert.equal(R('data/img.json'), '{"img":{"a":1}}\n', '같은 커밋의 그림 등록은 그대로'); n++;
assert.equal(R('data/style.json'), '{"s":"claude"}\n', 'Claude 커밋은 그대로 — 경계 앞 옛 GPT 커밋도 안 봄'); n++;
assert.equal(R('data/casual-index.json'), '{"c":"gpt"}\n', '일상컷 자료는 GPT 가 고쳐도 된다'); n++;
assert.equal(R('lib/look-spec.js'), '// look hand\n', '[allow-text] 는 그대로'); n++;
assert.deepEqual(res.done.map(d => [d.sha, d.files]), [[bad1, ['data/city-design.json']]], '되돌린 커밋은 하나'); n++;
const head = git(['log', '-1', '--format=%an <%ae>%n%s']).split('\n');
assert.equal(head[0], 'github-actions[bot] <41898282+github-actions[bot]@users.noreply.github.com>', '가드 커밋은 github-actions'); n++;
assert.equal(head[1], `가드: GPT 세션이 바꾼 글 원본을 되돌림 — data/city-design.json (${bad1.slice(0, 12)}) [skip actions]`, '가드 커밋 메시지'); n++;
assert.equal(git(['status', '--porcelain']), '', '작업 트리 깨끗'); n++;

/* 5. 다시 돌려도 같다(가드 커밋의 sha 로 이미 되돌린 것을 안다) */
const h1 = git(['rev-parse', 'HEAD']);
res = run(from);
assert.equal(res.done.length, 0, '두 번째는 되돌릴 것 없음'); n++;
assert.equal(git(['rev-parse', 'HEAD']), h1, '새 커밋 없음'); n++;

/* 6. GPT 가 지시문 표 한 곳 → 뒤에 Claude 가 같은 파일 다른 곳 → GPT 바뀜만 풀리고 Claude 것은 남는다 */
commit('gpt', 'tweak prompt wording', { 'lib/prompt-spec.js': LONG(3) });
commit('claude', '지시문 다른 줄', { 'lib/prompt-spec.js': LONG(3).replace('line 25\n', 'line 25 claude\n') });
res = run(from);
assert.equal(R('lib/prompt-spec.js'), LONG(-1).replace('line 25\n', 'line 25 claude\n'), 'GPT 바뀜만 풀림'); n++;

/* 7. GPT 커밋이 잇달아 둘 → 맨 앞(첫 GPT 커밋 앞)까지 */
const before7 = R('data/city-design.json');
commit('gpt', 'design pass 1', { 'data/city-design.json': '{"v":"p1"}\n' });
commit('gpt2', 'design pass 2', { 'data/city-design.json': '{"v":"p2"}\n' });
res = run(from);
assert.equal(res.done.length, 2, '둘 다 되돌림'); n++;
assert.equal(R('data/city-design.json'), before7, '첫 GPT 커밋 앞으로'); n++;
assert.equal(run(from).done.length, 0, '다시 돌려도 같다'); n++;

/* 8. 로컬 검사 — base 와 견준 글 원본 바뀜(작업 트리도) */
const tip = git(['rev-parse', 'HEAD']);
assert.deepEqual(G.changedSince(dir, tip), [], '바뀜 없음'); n++;
W('lib/look-spec.js', '// local edit\n'); W('data/casual-index.json', '{"c":"local"}\n');
assert.deepEqual(G.changedSince(dir, tip), ['lib/look-spec.js'], '글 원본만 적는다'); n++;
const r = cp.spawnSync(process.execPath, [TOOL, tip], { cwd: dir, encoding: 'utf8' });
assert.equal(r.status, 1, '있으면 1 로 끝남'); assert.match(r.stdout, /lib\/look-spec\.js/); n++;
assert.deepEqual(G.PROTECTED, ['data/city-design.json', 'data/style.json', 'lib/prompt-spec.js', 'lib/look-spec.js'], '지키는 파일'); n++;

fs.rmSync(dir, { recursive: true, force: true });
console.log(`guard — ${n} 가지 통과`);
