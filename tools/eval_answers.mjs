// problem.json の採点用の答えを、文字の値を入れて数にする（tools/anscheck.py が使う）
//   echo '{"id":"PHY-MOM-001","sets":[{"m":1.2,"v_0":3}]}' | node tools/eval_answers.mjs
import fs from 'fs';
import { parseSpec } from '../js/answer.js';
import { freeVars, compile } from '../js/parser.js';
const { id, sets } = JSON.parse(fs.readFileSync(0, 'utf8'));
const root = new URL('../content/problems/', import.meta.url);
const dir = fs.readdirSync(root).find(u => fs.existsSync(new URL(`${u}/${id}/problem.json`, root)));
if (!dir) throw new Error(`${id} がありません`);
const p = JSON.parse(fs.readFileSync(new URL(`${dir}/${id}/problem.json`, root), 'utf8'));
// 採点器は e をネイピア数と読む。値が渡されたとき（反発係数・電気素量など）は、ふつうの文字として扱う
const useE = sets.every(s => 'e' in s);
const swapE = (a) => a && typeof a === 'object' ? (Array.isArray(a) ? a.map(swapE) : a.t === 'const' && a.n === 'e' ? { t: 'var', n: 'e' }
  : Object.fromEntries(Object.entries(a).map(([k, v]) => [k, swapE(v)]))) : a;
const out = [];
for (const x of p.answer.parts) {
  if (!x.grading) continue;
  parseSpec(`(1) ${x.grading}`).parts[0].fields.forEach((f, i) => {
    let items = f.kind === 'expr' ? [f.value] : f.kind === 'tuple' || f.kind === 'set' ? f.items : null;
    if (items && useE) items = items.map(v => { const ast = swapE(v.ast); return { ...v, ast, fn: compile(ast) }; });
    const r = { part: x.id, no: i + 1, label: f.label, kind: f.kind, src: f.src, unit: f.kind === 'expr' ? f.value.unit || '' : '' };
    if (items) {
      r.vars = [...items.reduce((s, v) => freeVars(v.ast, s), new Set())];
      r.values = sets.map(s => items.map(v => { try { return r.vars.every(n => n in s) ? v.fn(s) : null; } catch { return null; } }));
    } else if (f.kind === 'ratio') { r.vars = []; r.values = sets.map(() => f.items); }
    out.push(r);
  });
}
console.log(JSON.stringify(out));
