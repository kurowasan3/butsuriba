// 解説の描画（js/problem/solution.js）の回帰テスト（v0.7.2・Phase 2-1）
//   node tests/solution_render.test.mjs            全問の解説の描画結果を、固定した結果（tests/golden/solution_render.json）と比べる
//   node tests/solution_render.test.mjs --update   描画を意図して変えたときに、固定した結果を書き直す（差分は人が確かめる）
//   node tests/solution_render.test.mjs --dump DIR 全問の描画結果を DIR/<ID>.html に書き出す（差分の目視用）
// 固定するのは問題ごとの描画結果のハッシュと、枠の数・見出しの並び（変わったときに何が変わったか分かるように）。
import fs from 'fs'; import path from 'path'; import crypto from 'crypto';
import { fileURLToPath } from 'url';
import { formatSolution, solutionSections } from '../js/problem/solution.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GOLD = path.join(root, 'tests/golden/solution_render.json');

export function renderAll() {
  const idx = JSON.parse(fs.readFileSync(path.join(root, 'data/index.json'), 'utf8'));
  const out = {};
  const files = new Map();
  for (const e of idx.problems) {
    const f = 'f-' + e.f + '.json'; if (!files.has(f)) files.set(f, JSON.parse(fs.readFileSync(path.join(root, 'data', f), 'utf8')));
    const b = files.get(f)[e.id];
    const html = solutionSections(formatSolution(b.s), { answers: b.ap });
    const heads = [...html.matchAll(/<div class="sh">([^<]*)<\/div>/g)].map(m => m[1]);
    out[e.id] = { h: crypto.createHash('sha256').update(html).digest('hex').slice(0, 16), n: (html.match(/<section class="solsec/g) || []).length, heads, html };
  }
  return out;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const cur = renderAll();
  const di = process.argv.indexOf('--dump');
  if (di > 0) {
    const dir = process.argv[di + 1]; fs.mkdirSync(dir, { recursive: true });
    for (const [id, r] of Object.entries(cur)) fs.writeFileSync(path.join(dir, id + '.html'), r.html);
    console.log(`${Object.keys(cur).length} 問を ${dir} に書き出しました`);
    process.exit(0);
  }
  const strip = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { h: v.h, n: v.n, heads: v.heads }]));
  if (process.argv.includes('--update')) {
    fs.writeFileSync(GOLD, JSON.stringify(strip(cur), null, 0).replace(/\},"/g, '},\n"') + '\n');
    console.log(`固定した結果を書き直しました（${Object.keys(cur).length} 問）→ ${path.relative(root, GOLD)}`);
    process.exit(0);
  }
  const gold = JSON.parse(fs.readFileSync(GOLD, 'utf8'));
  const diff = [];
  for (const id of new Set([...Object.keys(gold), ...Object.keys(cur)])) {
    const a = gold[id], b = cur[id];
    if (!a || !b) { diff.push(`${id}：${a ? '描画できない' : '固定した結果に無い'}`); continue; }
    if (a.h !== b.h) diff.push(`${id}：描画が変わった（枠 ${a.n}→${b.n}、見出し ${a.heads.join('')}→${b.heads.join('')}）`);
  }
  if (diff.length) {
    console.log(diff.slice(0, 30).join('\n') + (diff.length > 30 ? `\n…ほか ${diff.length - 30} 問` : ''));
    console.log(`解説の描画が ${diff.length} 問で固定した結果と違います。意図した変更なら、差分を確かめてから --update で書き直してください`);
    process.exit(1);
  }
  console.log(`解説の描画：全 ${Object.keys(cur).length} 問が固定した結果と同じ`);
}
