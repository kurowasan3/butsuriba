// data/*.json のすべての数式を KaTeX で描画できるか確かめる
//   node tools/check_katex.cjs [フォルダ（省略時は data）]
const fs = require('fs');
const path = require('path');
const katex = require(path.join(__dirname, '..', 'vendor', 'katex.min.js'));

const dir = process.argv[2] ? path.resolve(process.argv[2]) : path.join(__dirname, '..', 'data');
const unesc = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
let total = 0, bad = [];
for (const f of fs.readdirSync(dir).filter((f) => f.startsWith('f-'))) {
  const data = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  for (const [id, b] of Object.entries(data)) {
    if (id === '_meta') continue;
    // 選択式の選択肢（ch）：1つ1つが TeX の数式そのもの（Lemma と同じ）
    for (const opts of Array.isArray(b.ch) ? b.ch : []) {
      for (const t of opts || []) {
        total++;
        try { katex.renderToString(t, { throwOnError: true, displayMode: true, strict: false }); }
        catch (e) { bad.push([id, 'ch', e.message.replace(/^KaTeX parse error: /, '').slice(0, 120), t.slice(0, 100)]); }
      }
    }
    // 文字列の項目（q・a・s・k）と、図の説明・別解・予測の選択肢などの中の HTML をすべて集める
    const strs = [];
    const walk = (v, k) => { if (typeof v === 'string') { if (k !== 'in' && k !== 'src' && !/^(role|kind|format|alt|id|answer|measure|show|sim)$/.test(k)) strs.push([k, v]); } else if (v && typeof v === 'object') for (const [kk, vv] of Object.entries(v)) walk(vv, `${k}.${kk}`.replace(/^\./, '').split('.').pop()); };
    walk({ ...b, ch: undefined }, '');   // ch は上で確かめた
    for (const [k, html] of strs) {
      // 表示数式 \[...\] と 行内 $...$ を取り出す（\text{} の中の $ を考慮）
      const segs = [];
      let s = html.replace(/\\\[([\s\S]*?)\\\]/g, (_, m) => { segs.push([m, true]); return ' '; });
      let i = 0;
      while (i < s.length) {
        if (s[i] === '$') {
          let j = i + 1, depth = 0;
          while (j < s.length) {
            if (s[j] === '\\') { j += 2; continue; }
            if (s[j] === '{') depth++;
            else if (s[j] === '}') depth--;
            else if (s[j] === '$' && depth === 0) break;
            j++;
          }
          if (j >= s.length) { bad.push([id, k, '閉じていない $', s.slice(i, i + 60)]); break; }
          segs.push([s.slice(i + 1, j), false]);
          i = j + 1;
        } else i++;
      }
      for (const [m, disp] of segs) {
        total++;
        try { katex.renderToString(unesc(m), { throwOnError: true, displayMode: disp, strict: false }); }
        catch (e) { bad.push([id, k, e.message.replace(/^KaTeX parse error: /, '').slice(0, 120), unesc(m).slice(0, 100)]); }
      }
    }
  }
}
// 概念・法則（knowledge.json）の式・条件・根拠・導出
const kp = path.join(dir, 'knowledge.json');
if (fs.existsSync(kp)) {
  const K = JSON.parse(fs.readFileSync(kp, 'utf8'));
  // v0.7：予測 → 実験の登録（問い・選択肢・説明）
  for (const x of K.experiments || []) {
    const parts = [['問い', x.html], ...x.choices.map(c => [`選択肢${c.id}`, c.html]), ['説明', x.explain.html]];
    for (const [k, html] of parts) {
      const segs = [];
      let s2 = String(html).replace(/\\\[([\s\S]*?)\\\]/g, (_, m) => { segs.push([m, true]); return ' '; });
      s2.replace(/\$([^$]+)\$/g, (_, m) => { segs.push([m, false]); return ' '; });
      for (const [m, disp] of segs) {
        total++;
        try { katex.renderToString(unesc(m), { throwOnError: true, displayMode: disp, strict: false }); }
        catch (e) { bad.push([`exp:${x.id}`, k, e.message.replace(/^KaTeX parse error: /, '').slice(0, 120), unesc(m).slice(0, 100)]); }
      }
    }
  }
  for (const l of K.laws) {
    const parts = [['式', l.html], ['条件', l.condHtml || ''], ['根拠', l.basisHtml || ''], ...(l.steps || []).map((x, i) => [`導出${i + 1}`, x])];
    for (const [k, html] of parts) {
      const segs = [];
      let s2 = html.replace(/\\\[([\s\S]*?)\\\]/g, (_, m) => { segs.push([m, true]); return ' '; });
      s2.replace(/\$([^$]+)\$/g, (_, m) => { segs.push([m, false]); return ' '; });
      for (const [m, disp] of segs) {
        total++;
        try { katex.renderToString(unesc(m), { throwOnError: true, displayMode: disp, strict: false }); }
        catch (e) { bad.push([`law:${l.id}`, k, e.message.replace(/^KaTeX parse error: /, '').slice(0, 120), unesc(m).slice(0, 100)]); }
      }
    }
  }
}
console.log(`数式 ${total}個を検査、描画できないもの ${bad.length}個`);
for (const b of bad.slice(0, 80)) console.log(b.join(' | '));
process.exitCode = bad.length ? 1 : 0;
