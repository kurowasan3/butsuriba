// 8問について、正しい別の書き方は正解・誤答は正解にならないことを、問題データの入力用の答えで確かめる（期待値は手計算）
import fs from 'fs'; import path from 'path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const { parseSpec } = await import(ROOT + '/js/answer.js');
const { gradeField, sigHintOf } = await import(ROOT + '/js/grading.js');
const { problemSpec } = await import(ROOT + '/tools/choices_lib.mjs');
const load = (id) => JSON.parse(fs.readFileSync(fs.readdirSync(ROOT + '/content/problems').map(u => `${ROOT}/content/problems/${u}/${id}/problem.json`).find(fs.existsSync), 'utf8'));
// [問題ID, 欄の番号（0から）, 入力, 期待（correct か not）]
const CASES = [
  ['ATM-RCT-101', 1, '4.87', 'correct'], ['ATM-RCT-101', 1, '4.87 MeV', 'correct'], ['ATM-RCT-101', 1, '7.80e-13 J', 'correct'], ['ATM-RCT-101', 1, '4.78 MeV', 'not'], ['ATM-RCT-101', 1, '4.87 J', 'not'],
  ['ATM-RCT-101', 3, '3.6e10', 'correct'], ['ATM-RCT-101', 3, '3.6×10^10 /s', 'correct'], ['ATM-RCT-101', 3, '3.6e10 Hz', 'correct'], ['ATM-RCT-101', 3, '3.6e10 s', 'not'], ['ATM-RCT-101', 3, '1.8e10', 'not'],
  ['ELM-CAP-301', 2, '3.0×10^4', 'correct'], ['ELM-CAP-301', 2, '3.0e4 V/m', 'correct'], ['ELM-CAP-301', 2, '3.0e4 N/C', 'correct'], ['ELM-CAP-301', 2, '30 kV/m', 'correct'], ['ELM-CAP-301', 2, '3.0e4 V', 'not'], ['ELM-CAP-301', 2, '1.5e4 V/m', 'not'],
  ['ELM-CAP-301', 5, '3.0×10^4 V/m', 'correct'], ['ELM-CAP-301', 5, '6.0×10^4 V/m', 'not'],
  ['WAV-STS-204', 2, '1.2×10^-2', 'correct'], ['WAV-STS-204', 2, '1.2e-2 kg/m', 'correct'], ['WAV-STS-204', 2, '12 g/m', 'correct'], ['WAV-STS-204', 2, '1.2e-2 kg', 'not'], ['WAV-STS-204', 2, '2.4e-2 kg/m', 'not'],
  ['ATM-SAI-207', 5, '1.6×10^-3', 'correct'], ['ATM-SAI-207', 5, '1.6e-3 kg/m^2', 'correct'], ['ATM-SAI-207', 5, '1.6 g/m^2', 'correct'], ['ATM-SAI-207', 5, '1.6e-3 kg/m', 'not'], ['ATM-SAI-207', 5, '3.2e-3', 'not'],
  ['ATM-THM-208', 7, '1.8×10^11', 'correct'], ['ATM-THM-208', 7, '1.8e11 C/kg', 'correct'], ['ATM-THM-208', 7, '1.8e11 kg/C', 'not'], ['ATM-THM-208', 7, '1.6e11 C/kg', 'not'],
  ['ELM-DCC-308', 3, '0.80', 'correct'], ['ELM-DCC-308', 3, '0.8 W/K', 'correct'], ['ELM-DCC-308', 3, '0.80 J/(s·K)', 'correct'], ['ELM-DCC-308', 3, '0.80 J/K', 'not'], ['ELM-DCC-308', 3, '1.6', 'not'],
  ['ELM-DCC-308', 4, '0.010', 'correct'], ['ELM-DCC-308', 4, '1.0e-2 K/s', 'correct'], ['ELM-DCC-308', 4, '0.010 K', 'not'], ['ELM-DCC-308', 4, '0.020', 'not'],
  ['WAV-STR-101', 3, '125', 'correct'], ['WAV-STR-101', 3, '1.3×10^2', 'correct'], ['WAV-STR-101', 3, '1.25e2 Hz', 'correct'], ['WAV-STR-101', 3, '0.125 kHz', 'correct'], ['WAV-STR-101', 3, '1.2×10^2', 'not'], ['WAV-STR-101', 3, '250', 'not'], ['WAV-STR-101', 3, '83', 'not'],
  ['MEC-ENE-401', 3, '196', 'correct'], ['MEC-ENE-401', 3, '2.0×10^2', 'correct'], ['MEC-ENE-401', 3, '1.96e2 W', 'correct'], ['MEC-ENE-401', 3, '2e2', 'not'], ['MEC-ENE-401', 3, '1.9×10^2', 'not'], ['MEC-ENE-401', 3, '392', 'not'],
  ['MEC-ENE-401', 4, '245', 'correct'], ['MEC-ENE-401', 4, '2.5×10^2', 'correct'], ['MEC-ENE-401', 4, '157', 'not'], ['MEC-ENE-401', 4, '2.4e2', 'not'],
];
let pass = 0, fail = 0; const lines = [];
for (const [id, k, input, want] of CASES) {
  const p = load(id); const spec = parseSpec(problemSpec(p)); const fields = spec.parts.flatMap(pt => pt.fields);
  const fd = fields[k]; const r = gradeField(fd, { mode: 'plain', text: input }, { sigHint: sigHintOf(JSON.stringify(p.statement)) });
  const ok = want === 'correct' ? r.verdict === 'correct' : r.verdict !== 'correct';
  ok ? pass++ : fail++;
  lines.push(`${ok ? '✓' : '✗'} ${id} 欄${k + 1}（${fd.src}）に「${input}」→ ${r.verdict}（期待：${want === 'correct' ? '正解' : '正解にならない'}）`);
}
// 典型的な誤答・選択肢の誤答が正解にならない
const choices = JSON.parse(fs.readFileSync(ROOT + '/content/choices.json', 'utf8'));
let wn = 0, wbad = 0;
for (const id of ['ATM-RCT-101', 'ELM-CAP-301', 'WAV-STS-204', 'ATM-SAI-207', 'ATM-THM-208', 'ELM-DCC-308', 'WAV-STR-101', 'MEC-ENE-401']) {
  const p = load(id); const spec = parseSpec(problemSpec(p)); const fields = spec.parts.flatMap(pt => pt.fields); const sig = sigHintOf(JSON.stringify(p.statement));
  (choices[id].t || []).forEach((opts, k) => (opts || []).slice(1).forEach(t => { wn++; if (gradeField(fields[k], { mode: 'plain', text: t }, { sigHint: sig }).verdict === 'correct') { wbad++; lines.push(`✗ ${id} 欄${k + 1} の選択肢の誤答「${t}」が正解になる`); } }));
  for (const pt of p.answer.parts) for (const w of pt.wrong || []) { wn++; }
}
lines.push(`8問の別表現・誤答：${pass} 件 期待どおり、${fail} 件 期待と違う。選択肢の誤答 ${wn} 個のうち正解になったもの ${wbad} 個（典型的な誤答 wrong は8問には登録なし）`);
console.log(lines.join('\n'));
process.exitCode = fail || wbad ? 1 : 0;
