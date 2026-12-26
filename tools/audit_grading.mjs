// 自動採点の対応状況を数える（docs/audit-phase3.md の数字）。node tools/audit_grading.mjs
// 採点なしの小問の理由は、答えの TeX の文字の並びからの推定（1件ずつ確かめたものではない）
import fs from 'fs'; import path from 'path';
const root = decodeURIComponent(new URL('..', import.meta.url).pathname).replace(/\/$/, '');
const { parseSpec } = await import(root + '/js/answer.js');
const dirs = fs.readdirSync(root + '/content/problems');
const ps = [];
for (const d of dirs) for (const id of fs.readdirSync(`${root}/content/problems/${d}`)) {
  const f = `${root}/content/problems/${d}/${id}/problem.json`; if (fs.existsSync(f)) ps.push(JSON.parse(fs.readFileSync(f, 'utf8')));
}
const C = (o) => Object.fromEntries(Object.entries(o).sort((a, b) => b[1] - a[1]));
let parts = 0, graded = 0, selfOnly = 0; const byKind = {}, units = {}, unitParts = { with: 0, without: 0 }, lvl = {}, gradedLvl = {};
const why = {}, whyLv = {}; const examples = {};
const add = (o, k, n = 1) => { o[k] = (o[k] || 0) + n; };
let roundedAsk = 0, roundedGraded = 0, sci = 0;
for (const p of ps) {
  for (const a of p.answer.parts) {
    parts++; add(lvl, p.level);
    const tex = a.tex || '';
    if (a.grading) {
      let spec; try { spec = parseSpec(`(${a.id}) ` + a.grading); } catch (e) { add(byKind, 'parse-error'); continue; }
      // 「記述」だけの小問（自己採点で聞く欄）は、自動採点に数えない
      if (spec.parts[0].fields.every(f => f.kind === 'self')) { selfOnly++; continue; }
      graded++; add(gradedLvl, p.level);
      for (const f of spec.parts[0].fields) { add(byKind, f.kind); const u = f.kind === 'expr' ? f.value.unit : ''; if (u) { add(units, u); unitParts.with++; } else unitParts.without++; }
      if (/\*10\^/.test(a.grading)) sci++;
      continue;
    }
    // 採点なしの理由（答えの TeX からの推定）
    const plain = tex.replace(/\$[^$]*\$/g, 'M').replace(/\\\[[\s\S]*?\\\]/g, 'M');
    let r;
    const mathOnly = (tex.match(/\$[^$]*\$/g) || []).join(' ');
    const textLen = plain.replace(/M|[\s，．、。,.]/g, '').length;
    if (/証明|示せ|導出|説明|理由/.test(tex) || textLen > 40) r = 'explanation（記述・説明・導出）';
    else if (/\\(le|ge|leqq|geqq|leq|geq|neq|lt|gt)(?![a-z])|<|>/.test(mathOnly)) r = 'inequality（不等式・条件）';
    else if (/'|\\prime/.test(mathOnly)) r = 'prime（プライム付きの文字）';
    else if (/向き|方向|右|左|上向き|下向き|時計/.test(plain)) r = 'direction（向き・方向）';
    else if (/グラフ|図/.test(tex)) r = 'graph/figure（図示・グラフ）';
    else if (/\\mathrm\{(N\/C|V\/m|MeV|km\/s|kHz|N\\cdot m|N·m)/.test(mathOnly)) r = 'unit-missing（単位表に無い単位）';
    else if (/(^|[^a-z\\])e([^a-z]|$)/.test(mathOnly.replace(/\\[a-z]+/gi, ''))) r = 'symbol-e（電気素量 e）';
    else if (textLen > 0 && mathOnly) r = 'mixed（数式と文章の混在）';
    else if (mathOnly) r = 'math-ungraded（数式だが採点なし）';
    else r = 'text（文章のみ）';
    add(why, r); add(whyLv, (p.level >= 4 ? 'L45 ' : 'L03 ') + r); (examples[r] = examples[r] || []).length < 3 && examples[r].push(`${p.id}(${a.id}) ${tex.slice(0, 70)}`);
    if (/有効数字/.test(JSON.stringify(p.statement))) roundedAsk++;
  }
}
let sigAsk = 0, sigProblems = 0;
for (const p of ps) { const s = JSON.stringify(p.statement); if (/有効数字/.test(s)) { sigProblems++; } }
console.log(JSON.stringify({ problems: ps.length, parts, graded, selfOnly, ratio: (graded / parts * 100).toFixed(1), gradedProblems: ps.filter(p => p.answer.parts.some(a => a.grading)).length,
  byKind: C(byKind), unitParts, units: C(units), sci, sigProblems, why: C(why), whyLv: C(whyLv), lvl, gradedLvl }, null, 1));
for (const [k, v] of Object.entries(examples)) console.log(k, '\n  ' + v.join('\n  '));
