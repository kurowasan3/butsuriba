// 解説の描画結果（縦書き式で別行立てにした式・答の枠に分けた答え。v0.7.4）の数式が、すべて KaTeX で描けるか
//   描画で式を作り直す（太字を外す・左辺を付ける・別行立てにする）ので、問題データの数式の検査とは別に確かめる
import { createRequire } from 'module';
import { renderAll } from './solution_render.test.mjs';
const require = createRequire(import.meta.url);
const katex = require('../vendor/katex.min.js');
const unesc = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
let n = 0; const bad = [];
const warn = console.warn; console.warn = () => {};
for (const [id, r] of Object.entries(renderAll())) {
  for (const m of r.html.matchAll(/\\\[([\s\S]*?)\\\]|\$([^$]+)\$/g)) {
    n++;
    try { katex.renderToString(unesc(m[1] ?? m[2]), { throwOnError: true, displayMode: !!m[1], strict: 'ignore' }); }
    catch (e) { bad.push(`${id}: ${(m[1] ?? m[2]).slice(0, 60)} … ${e.message.slice(0, 60)}`); }
  }
}
console.warn = warn;
console.log(`solution_katex.test：数式 ${n} 個、描けないもの ${bad.length} 個`);
if (bad.length) { console.log(bad.slice(0, 20).join('\n')); process.exit(1); }
