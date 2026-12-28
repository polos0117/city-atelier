#!/usr/bin/env node
/* 세계컷 GPT 설계 칸 채우기 검사(삼국지 공방 2026-11-18 에서 옮김 — 사용자 2026-11-20 「칸 채우기로 옮겨줘」).
   설계 주문(lib/prompt-city.js buildWorldFree)의 우리 설계 지시문에서 표시한 칸([HAIRSTYLE: …] · [COSTUME SILHOUETTE: …](그 세계 실루엣 목록 글 그대로) · [BUILD: …](우리 체형 목록 글 그대로) ·
   얼굴 칸 여덟(우리 것 뺀 목록 글 그대로, 두 장도 칸마다 다르게) · Design idea · Stance and hands · Setting detail)과 얼굴 · 표정 줄만 바뀌었는지, 헤어스타일이 우리와 다른지, 첫 줄이 SUMMARY 인지 본다. 틀리면 1.
   2026-11-29(우리 2안 · 세계컷 여섯 장): 우리 설계는 둘(1안 · 2안) — 헤어스타일 · 머리색 · 체형 · 실루엣 · 얼굴 칸은 둘 다와 달라야 하고(B6, 머리색 칸 B7 · 체형 B9),
   얼굴 칸은 열하나(광대 · 눈 간격 · 눈매 디테일 B8 — 두 설계끼리는 같아도 된다), 피부 · 눈 색은 우리 것 그대로도 된다(B9), 그 카드 모든 세계 우리 설계(1안 · 2안) · 다른 설계와 얼굴 칸 넷 이상 같으면 걸림.
   주문(<세계>-free.txt)은 우리 1안 지시문 위에 칸을 쳤다 — 그래서 기본 --variant 1.

   node tools/world-fill-check.cjs <카드> <세계> <채운 글> [--style <화풍>] [--other <다른 GPT 설계 글>] [--variant 1|2] [--design 1|2]
   2026-12-28 부터 주문서의 「Shares」 — 안마다 받은 몫(얼굴 칸 · 눈 색 · 머리 · 체형 · 실루엣 · 디테일)도 본다. 어느 안인지는 --design · 파일 이름 -gpt1/-gpt2 · 없으면 얼굴로 */
'use strict';
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const ROOT = path.join(__dirname, '..'), read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const ctx = { window: {}, console }; vm.createContext(ctx);
for (const f of ['lib/prompt-spec.js', 'lib/look-spec.js', 'lib/casual-tree.js', 'lib/casual-tree-v2.js', 'lib/prompt-city.js']) vm.runInContext(read(f), ctx);
ctx.window.AtelierTemper = require(path.join(ROOT, 'lib', 'temper.js'));   /* 기질(2026-12-03) — 생성기와 같은 지시문(표 · data/temper-cast.json 을 data/ 에서) */
const P = ctx.window.AtelierPrompt, D = JSON.parse(read('data/city-design.json')), S = JSON.parse(read('data/style.json'));
const a = process.argv.slice(2), opt = k => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : null; };
const [card, world, file] = a.filter((x, i) => !x.startsWith('--') && !(i > 0 && a[i - 1].startsWith('--')));
if (!card || !world || !file) { console.error('node tools/world-fill-check.cjs <카드> <세계> <채운 글> [--style <화풍>] [--other <글>] [--variant 1|2]'); process.exit(2); }
const text = fs.readFileSync(file, 'utf8'), other = opt('--other') ? fs.readFileSync(opt('--other'), 'utf8') : null, design = +(opt('--design') || (/-gpt([12])\.txt$/.exec(file) || [])[1] || 0);
const o1 = { style: opt('--style') || S.default, variant: +(opt('--variant') || 1) }, errs = Array.from(P.worldFillErrors(D, S, card, world, text, o1, other));
/* 안마다 받은 몫(2026-12-28, tools/gpt-deal.cjs) — 틀이 맞을 때 몫도 견준다 */
const picks = t => P.worldFillPicks(D, S, card, world, t, o1);
errs.push(...require('./gpt-deal.cjs').miss({ P, D, T: ctx.window.AtelierSpec }, card, world, picks(text), other ? picks(other) : null, design));
if (errs.length) { console.log('✗ ' + errs.join('\n✗ ')); process.exit(1); }
console.log('통과 — 칸만 채웠다');
