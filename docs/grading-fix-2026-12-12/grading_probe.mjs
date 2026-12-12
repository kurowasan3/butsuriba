// 50問の自動採点の試験：正しい別表現は「正解」、誤答は「正解にならない」ことを機械的に確かめる
import fs from 'fs';
import path from 'path';
const R = new URL('../..', import.meta.url).pathname.replace(/\/$/, '');
const { parseSpec } = await import(R + '/js/answer.js');
const { gradeField, sigHintOf } = await import(R + '/js/grading.js');
const { parseUnit, convert } = await import(R + '/js/units.js');
const { parse, toTeX } = await import(R + '/js/parser.js');
const { problemSpec } = await import(R + '/tools/choices_lib.mjs');
const choices = JSON.parse(fs.readFileSync(R + '/content/choices.json', 'utf8'));
const order = fs.readFileSync('' + new URL('./order.txt', import.meta.url).pathname + '', 'utf8').trim().split('\n');
const ALT = { m: ['cm', 'mm', 'km'], s: ['ms'], J: ['kJ', 'eV'], A: ['mA'], V: ['mV', 'kV'], F: ['μF', 'pF'], W: ['kW', 'mW'], N: ['kN', 'mN'], Hz: ['kHz'], 'Ω': ['kΩ', 'mΩ'], kg: ['g'], C: ['μC', 'mC'], 'm/s': ['km/h', 'cm/s'], 'rad/s': [], 'J/K': ['kJ/K'], 'kg·m/s': ['N·s'], eV: ['keV', 'J'], 'μF': ['F'], 'm/s^2': ['cm/s^2'] };
const fmt = (x, k) => { const s = x.toExponential(k - 1); const [m, e] = s.split('e'); return [s, `${m}*10^(${Number(e)})`, `${m}×10^${Number(e)}`]; };
const out = {};
for (const id of order) {
  const f = fs.readdirSync(R + '/content/problems').map(u => path.join(R, 'content/problems', u, id, 'problem.json')).find(fs.existsSync);
  const p = JSON.parse(fs.readFileSync(f, 'utf8'));
  const text = problemSpec(p);
  const res = { tried: 0, bad: [], unknown: [], notes: [] };
  out[id] = res;
  if (!text) { res.notes.push('入力用の答えなし（自己採点のみ）'); continue; }
  const sig = sigHintOf(JSON.stringify(p.statement));
  const spec = parseSpec(text);
  const parts = p.answer.parts.filter(x => 'grading' in x);
  const fields = spec.parts.flatMap((pt, i) => pt.fields.map(fd => ({ fd, n: pt.n, tex: (parts[i] || {}).tex || '' })));
  const ch = choices[id];
  const want = (fd, txt, expect, why) => {
    res.tried++;
    const r = gradeField(fd, { mode: 'plain', text: txt }, { sigHint: sig });
    const ok = expect === 'correct' ? r.verdict === 'correct' : r.verdict !== 'correct';
    if (!ok) res.bad.push(`${why}：「${txt}」→ ${r.verdict}${r.message ? '（' + r.message + '）' : ''}`);
    else if (expect === 'correct' && r.verdict === 'unknown') res.unknown.push(`${why}：「${txt}」`);
  };
  fields.forEach((x, k) => {
    const fd = x.fd, tag = `(${x.n || '-'})${fd.label ? ' ' + fd.label : ''}`;
    if (fd.kind === 'self') return;
    if (fd.kind !== 'expr') { want(fd, fd.src || '', 'correct', tag + ' 答えそのもの'); }
    else {
      const v = fd.value, num = v && [...(v.ast ? [] : [])];
      let isNum = false, val = NaN;
      try { val = v.fn({}); isNum = Number.isFinite(val); } catch { isNum = false; }
      const body = fd.src.replace(/\s*\[[^\]]*\]\s*$/, '').replace(/倍$/, '');
      want(fd, fd.src, 'correct', tag + ' 答えそのもの');
      if (isNum) {
        const unit = v.unit;
        // 答えの表記にある単位（入力用の答えに単位がないとき）
        const texUnit = (x.tex.match(/\\mathrm\{([^}]+)\}\$?\s*$/) || x.tex.match(/\\,\\mathrm\{([^}]+)\}/) || [])[1];
        if (unit) {
          want(fd, `${body} ${unit}`, 'correct', tag + ' 単位つき');
          const U = parseUnit(unit);
          for (const au of ALT[unit] || []) {
            const AU = parseUnit(au); if (!AU || !U) continue;
            const cv = convert(val, U, AU); if (cv == null) continue;
            want(fd, `${cv.toPrecision(6)} ${au}`, 'correct', tag + ` 単位の換算（${au}）`);
          }
        } else if (texUnit && !/倍/.test(x.tex) && parseUnit(texUnit.replace(/\\/g, '').replace(/\{|\}/g, '').replace(/\^\{?(-?\d)\}?/g, '^$1').replace(/\\cdot/g, '·'))) {
          want(fd, `${body} ${texUnit.replace(/\\cdot/g, '·').replace(/[{}\\]/g, '')}`, 'correct', tag + ` 答えの表記の単位（${texUnit}）を付けた`);
        }
        // 指数表記・有効数字2〜3桁の書き方
        for (const k2 of [2, 3]) for (const s of fmt(val, k2)) want(fd, s, 'correct', tag + ` 有効数字${k2}桁の指数表記`);
        if (val !== 0) { want(fd, String(-val), 'wrong', tag + ' 符号を逆'); want(fd, String(val * 2), 'wrong', tag + ' 2倍'); want(fd, String(val / 2), 'wrong', tag + ' 半分'); want(fd, String(val * 10), 'wrong', tag + ' 10倍'); }
      } else {
        // 文字式：LaTeX で書いた同じ式・符号違い・2倍
        try { const t = toTeX(v.ast); want(fd, t, 'correct', tag + ' LaTeX で書いた同じ式'); } catch (e) { res.notes.push(tag + ' LaTeX に直せない：' + e.message); }
        want(fd, `-(${body})`, 'wrong', tag + ' 符号を逆');
        want(fd, `2(${body})`, 'wrong', tag + ' 2倍');
      }
    }
    // 選択肢の誤答
    const opts = ch && ch.t && ch.t[k];
    if (Array.isArray(opts)) opts.slice(1).forEach(t => want(fd, t, 'wrong', tag + ' 選択肢の誤答'));
  });
  // 問題データの典型的な誤答
  for (const pt of p.answer.parts) for (const w of pt.wrong || []) {
    const i = parts.indexOf(pt); const fs2 = spec.parts[i] ? spec.parts[i].fields.filter(f => f.kind !== 'self') : [];
    if (fs2.length === 1) want(fs2[0], w.value, 'wrong', `(${pt.id}) 典型的な誤答`);
  }
}
fs.writeFileSync(process.argv[2] || 'grading_probe.json', JSON.stringify(out, null, 1));
let tried = 0, bad = 0, unk = 0;
for (const [id, r] of Object.entries(out)) { tried += r.tried; bad += r.bad.length; unk += r.unknown.length; if (r.bad.length) { console.log(id); r.bad.forEach(b => console.log('   ✗', b)); } }
console.log(`試した入力 ${tried}・期待と違う ${bad}・正しいのに判定不能 ${unk}`);
