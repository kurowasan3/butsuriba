// 採点エンジン（js/grading.js）を、すべての問題の入力用の答え・選択肢の誤答で確かめる（v0.7.1）
//   node tools/check_grading.mjs
// - どの欄も、答えそのもの（表示用の書き方）を入れると「正解」になる
// - 選択式の誤答（content/choices.json の t）は、有効数字の丸め・単位の換算を入れた採点でも「正解」にならない
//   （丸めの境目で「判定できない」になる誤答は、選択式では誤答として出せないので数えて知らせる）
// - 問題文に「有効数字」とある問題は、整数の答えも桁数で丸める（sigHint）
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { parseSpec, fieldToText } from '../js/answer.js';
import { gradeField, sigHintOf } from '../js/grading.js';
import { problemSpec } from './choices_lib.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const content = path.join(ROOT, 'content');
const choices = JSON.parse(fs.readFileSync(path.join(content, 'choices.json'), 'utf8'));
const bad = [], unsure = [];
let nField = 0, nOpt = 0;
for (const u of fs.readdirSync(path.join(content, 'problems'))) {
  for (const id of fs.readdirSync(path.join(content, 'problems', u))) {
    const f = path.join(content, 'problems', u, id, 'problem.json');
    if (!fs.existsSync(f)) continue;
    const p = JSON.parse(fs.readFileSync(f, 'utf8'));
    const text = problemSpec(p);
    if (!text) continue;
    const spec = parseSpec(text);
    const sigHint = sigHintOf(JSON.stringify(p.statement));
    const fields = spec.parts.flatMap(pt => pt.fields);
    fields.forEach((fd, k) => {
      if (fd.kind === 'self') return;
      nField++;
      // 答えそのもの：入力用の答えの欄の書き方（単位つき）
      const own = fd.kind === 'expr' ? fd.src : fieldToText(fd).replace(/^[^：(（\[{]*：\s*/, '');
      const r = gradeField(fd, { mode: 'plain', text: own }, { sigHint });
      if (r.verdict !== 'correct') bad.push(`${p.id} 欄${k + 1}：答えそのもの「${own}」が ${r.verdict}`);
      const c = choices[p.id];
      const opts = c && c.t && c.t[k];
      if (!Array.isArray(opts)) return;
      opts.slice(1).forEach(t => {
        nOpt++;
        const g = gradeField(fd, { mode: 'plain', text: t }, { sigHint });
        if (g.verdict === 'correct') bad.push(`${p.id} 欄${k + 1}：誤答「${t}」が正解になる`);
        else if (g.verdict === 'unknown') unsure.push(`${p.id} 欄${k + 1}：誤答「${t}」は判定できない（${g.message || ''}）`);
      });
    });
  }
}
console.log(`採点エンジン：欄 ${nField}・選択肢の誤答 ${nOpt} を確かめた。食い違い ${bad.length}件・判定できない誤答 ${unsure.length}件`);
for (const x of [...bad, ...unsure].slice(0, 40)) console.log('  ' + x);
process.exitCode = bad.length || unsure.length ? 1 : 0;
