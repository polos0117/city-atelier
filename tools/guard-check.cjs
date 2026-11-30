#!/usr/bin/env node
/* 글 원본 가드(2026-11-30 사용자 「추천대로 1, 2랑 GPT 막기 먼저 만들어줘」 — 「gpt는 저번에 텍스트 잘못고쳐서 사고친 이력이 있거든」).
   지시문의 글 원본 · 설계표(PROTECTED)는 Claude 세션만 고친다. GPT 세션(작성자 polos0117 — 두 메일 다)이 고친 커밋은 워크플로(.github/workflows/guard.yml)가 되돌린다.
   일상컷 코드 · 자료(lib/prompt-city.js · tools/casual-plan.cjs · data/casual-*.json · data/city-life.json …) · 그림 등록(data/img.json)은 GPT 가 고쳐도 된다.

   node tools/guard-check.cjs [<base>]
     GPT 세션이 push 전에 — base(기본 origin/main)와 견줘 손댄 PROTECTED 파일(커밋 · 작업 트리)을 적고, 있으면 1 로 끝난다.
   node tools/guard-check.cjs --revert [--from <rev>] [--max N]
     워크플로가 — from(기본 이 파일을 더한 커밋) 뒤 main 의 커밋(최근 N 개, 기본 300)을 새것부터 보고, 작성자가 Claude · github-actions[bot] 가 아니고
     메시지에 [allow-text] 가 없는 커밋이 PROTECTED 를 바꿨으면 그 파일을 그 커밋 앞으로 되돌려 github-actions 로 커밋한다
     (「가드: GPT 세션이 바꾼 글 원본을 되돌림 — <파일> (<sha>) [skip actions]」 — push 는 워크플로가). 그 뒤 커밋(가드 커밋도)이 같은 파일을 또 고쳤으면 그 커밋의 바뀜만 거꾸로 붙인다(3way — 새것부터라 GPT 커밋이 잇달아도 맨 앞까지 풀린다).
     이미 되돌린 커밋(가드 커밋 메시지의 sha)은 다시 보지 않는다 — 시간표로 다시 돌아도 같다. 합치기(merge) 커밋은 건너뛴다(그 안의 GPT 커밋을 따로 본다).
   사용자가 손으로 글 원본을 고칠 때는 커밋 메시지에 [allow-text] 를 넣으면 가드가 건드리지 않는다. */
'use strict';
const cp = require('node:child_process'), fs = require('node:fs'), path = require('node:path');
const PROTECTED = ['data/city-design.json', 'data/style.json', 'lib/prompt-spec.js', 'lib/look-spec.js'];
const EXEMPT = ['Claude', 'github-actions[bot]'];
const ALLOW = '[allow-text]', BOT = { name: 'github-actions[bot]', email: '41898282+github-actions[bot]@users.noreply.github.com' };
const HANDLED_RE = /^가드: GPT 세션이 바꾼 글 원본을 되돌림 — .* \(([0-9a-f]{7,40})\) \[skip actions\]$/;

function git(dir, args, opt = {}) {
  const r = cp.spawnSync('git', args, { cwd: dir, encoding: 'utf8', input: opt.input, maxBuffer: 1 << 28 });
  if (r.status !== 0 && !opt.ok) throw new Error('git ' + args.join(' ') + '\n' + r.stderr);
  return opt.ok ? r : r.stdout;
}
const lines = s => s.split('\n').filter(Boolean);

/* 로컬 검사 — base 와 견준 PROTECTED 바뀜 */
function changedSince(dir, base) { return lines(git(dir, ['diff', '--name-only', base, '--', ...PROTECTED])); }

function boundary(dir) {
  const r = lines(git(dir, ['log', '--diff-filter=A', '--format=%H', '--', 'tools/guard-check.cjs'], { ok: true }).stdout || '');
  return r.length ? r[r.length - 1] : '';
}
function info(dir, c) {
  const [parents, name, ...msg] = git(dir, ['show', '-s', '--format=%P%n%an%n%B', c]).split('\n');
  return { sha: c, parents: parents.split(' ').filter(Boolean), author: name, msg: msg.join('\n') };
}
/* 이 커밋이 바꾼 PROTECTED(되돌려야 하면) — 아니면 [] */
function offending(dir, x) {
  if (EXEMPT.includes(x.author) || x.msg.includes(ALLOW) || x.parents.length !== 1) return [];
  return lines(git(dir, ['diff-tree', '--no-commit-id', '--name-only', '-r', x.parents[0], x.sha, '--', ...PROTECTED]));
}
function handledSet(dir, commits) {
  const out = new Set();
  for (const c of commits) { const x = info(dir, c); if (x.author !== BOT.name) continue; const m = x.msg.split('\n')[0].match(HANDLED_RE); if (m) out.add(m[1]); }
  return out;
}

function revert(dir, o = {}) {
  const from = o.from || boundary(dir);
  if (!from) throw new Error('경계 커밋을 못 찾았다(tools/guard-check.cjs 를 더한 커밋) — 옛 커밋을 되돌리지 않게 멈춘다. --from <rev> 로 준다');
  const range = lines(git(dir, ['rev-list', '--topo-order', '-n', String(o.max || 300), from + '..HEAD']));
  const handled = handledSet(dir, range), done = [];
  for (const c of range) {
    if ([...handled].some(h => c.startsWith(h))) continue;
    const x = info(dir, c);
    if (x.parents.length > 1 && !EXEMPT.includes(x.author)) console.log('  합치기 커밋 ' + c.slice(0, 12) + ' — 건너뜀(그 안의 커밋을 따로 본다)');
    const files = offending(dir, x);
    if (!files.length) continue;
    const parent = x.parents[0], bad = [];
    for (const f of files) {
      const later = lines(git(dir, ['rev-list', c + '..HEAD', '--', f])).length;
      if (!later) {
        const had = git(dir, ['cat-file', '-e', parent + ':' + f], { ok: true }).status === 0;
        if (had) git(dir, ['checkout', parent, '--', f]); else git(dir, ['rm', '-q', '--', f]);
      } else {
        const patch = git(dir, ['diff', '--binary', parent, c, '--', f]);
        const r = git(dir, ['apply', '-R', '--3way', '--index'], { input: patch, ok: true });
        if (r.status !== 0) { bad.push(f); git(dir, ['checkout', 'HEAD', '--', f], { ok: true }); }
      }
    }
    const ok = files.filter(f => !bad.includes(f));
    if (bad.length) console.log(`  X ${c.slice(0, 12)} — 뒤 커밋과 엉켜 되돌리지 못함: ${bad.join(' · ')} (Claude 세션에 맡긴다)`);
    if (!ok.length) continue;
    git(dir, ['add', '--', ...ok]);
    const msg = `가드: GPT 세션이 바꾼 글 원본을 되돌림 — ${ok.join(' · ')} (${c.slice(0, 12)}) [skip actions]`;
    git(dir, ['-c', 'user.name=' + BOT.name, '-c', 'user.email=' + BOT.email, 'commit', '-q', '--allow-empty', '-m', msg, '-m', `작성자 ${x.author} · 「${x.msg.split('\n')[0]}」 — 글 원본은 Claude 세션만 고친다(tools/guard-check.cjs · AGENTS.md). 손으로 고친 것이면 메시지에 ${ALLOW}.`]);
    done.push({ sha: c, files: ok, bad });
    console.log(`  되돌림 ${c.slice(0, 12)} (${x.author}) — ${ok.join(' · ')}`);
  }
  console.log(`가드 — 커밋 ${range.length} 개 봄 · 되돌린 커밋 ${done.length}`);
  return { done, failed: done.some(d => d.bad.length) };
}

function main(argv) {
  const o = {}, pos = [];
  for (let i = 0; i < argv.length; i++) { if (argv[i] === '--revert') o.revert = true; else if (argv[i].startsWith('--')) o[argv[i].slice(2)] = argv[++i]; else pos.push(argv[i]); }
  const dir = o.repo || process.cwd();
  if (o.revert) return revert(dir, o).failed ? 1 : 0;
  const base = pos[0] || 'origin/main', files = changedSince(dir, base);
  if (!files.length) { console.log(`${base} 와 견줘 손댄 글 원본 없음 — ${PROTECTED.join(' · ')}`); return 0; }
  console.log(`X GPT 세션이 손대면 안 되는 파일을 ${base} 와 다르게 바꿨다 — push 하면 가드 워크플로가 되돌린다:\n${files.map(f => '  ' + f).join('\n')}\n` +
    `되돌리기: git checkout ${base} -- ${files.join(' ')}  · 글을 고쳐야 하면 사용자에게 Claude 세션에 맡겨 달라고 한다(AGENTS.md 「GPT 세션이 손대면 안 되는 파일」)`);
  return 1;
}
module.exports = { PROTECTED, EXEMPT, ALLOW, revert, changedSince, offending, boundary };
if (require.main === module) { try { process.exit(main(process.argv.slice(2))); } catch (e) { console.error(e.message); process.exit(2); } }
