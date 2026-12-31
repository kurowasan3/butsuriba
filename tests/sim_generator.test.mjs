// 交流発電機（elm.generator）の検査：磁束・起電力・電流・力のモーメント・電力の関係を、解析解と数値微分・積分で確かめる
//   node tests/sim_generator.test.mjs
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { buildTrace } from '../js/sim/core/trace.js';
import { merge, toModel } from '../js/sim/core/params.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('✗', m); } };
const near = (a, b, rel = 1e-9, abs = 0) => Math.abs(a - b) <= rel * Math.max(Math.abs(a), Math.abs(b)) + abs;
// 登録簿との整合（status・params・observables・labels・measures・plots・描画器）
async function registry(id, model, { minPlots = 2, optional = [] } = {}) {
  const s = sims[id];
  ok(!!s && s.status === 'ready', `${id}：登録簿にあり status: ready`);
  if (!s) return null;
  ok(model.id === id, `${id}：モデルの id が登録簿と一致`);
  for (const [k, d] of Object.entries(s.params)) {
    ok(d.label && d.unit != null && d.min <= d.default && d.default <= d.max && d.step > 0, `${id}：パラメータ ${k} にラベル・単位・範囲・刻み・既定値`);
    const n = (d.default - d.min) / d.step; ok(Math.abs(n - Math.round(n)) < 1e-6, `${id}：${k} の既定値が刻みに乗る`);
  }
  ok(s.plots.length >= minPlots, `${id}：グラフが ${minPlots} 個以上`);
  for (const k of Object.keys(s.observables)) ok(!!(s.labels || {})[k], `${id}：observables の ${k} にラベル`);
  const p = toModel(s, merge(s)), tr = buildTrace(model, p);
  for (const sp of s.plots) {
    const o = Array.isArray(sp) ? { x: sp[0], ys: [sp[1]] } : { ...sp, ys: sp.ys || [sp.y] };
    for (const k of [o.x, ...o.ys]) ok(k === 't' || k in s.observables, `${id}：グラフの量 ${k} が observables にある`);
    if (o.mark) ok(Number.isFinite(tr.states[0][o.mark]), `${id}：グラフの目印 ${o.mark} が状態にある`);
  }
  const ms = model.measures(p);
  for (const [k, d] of Object.entries(s.measures || {})) ok((k in ms || optional.includes(k)) && d.label && d.unit != null, `${id}：測定値 ${k} をモデルが出し、ラベルと単位がある`);
  const file = { elm: 'electromagnetism', thermo: 'thermo', atom: 'atomic' }[id.split('.')[0]];
  const mod = await import(`../js/sim/render/${file}.js`), R = Object.values(mod).find(v => v && typeof v === 'object' && v[id])?.[id];
  ok(!!R && typeof R.bounds === 'function' && typeof R.draw === 'function', `${id}：描画器がある`);
  if (!tr.static) { const secs = tr.tEnd / (model.playRate ? model.playRate(p) : 1); ok(secs >= 2 && secs <= 20, `${id}：既定の条件で、1倍の再生が ${secs.toFixed(1)} 秒（2〜20 秒）`); }
  return { s, p, tr };
}
const P = (id, v = {}) => toModel(sims[id], merge(sims[id], v));
import model, { parts } from '../js/sim/models/electromagnetism/generator.js';
const ID = 'elm.generator';
const reg = await registry(ID, model, { minPlots: 3 });

for (const v of [{}, { N: 300, B: 0.8, S: 250, f: 2.5, R: 40, r: 0 }, { N: 10, B: 0.01, S: 10, f: 0.2, R: 1, r: 20 }]) {
  const p = P(ID, v), Q = parts(p), tag = JSON.stringify(v);
  // 起電力の最大値 V₀ = NBSω
  ok(near(Q.V0, p.N * p.B * p.S * 1e-4 * 2 * Math.PI * p.f, 1e-12), `V₀ = NBSω ${tag}`);
  const T = 1 / p.f, h = T * 1e-6;
  let maxErr = 0, sumP = 0, sumPR = 0, nMinus = 0, lenz = true;
  const n = 2000;
  for (let k = 0; k < n; k++) {
    const t = T * (k + 0.37) / n, a = model.at(p, t);
    // V = −d(NΦ)/dt（ファラデーの法則。数値微分）
    const d = -(model.at(p, t + h).NPhi - model.at(p, t - h).NPhi) / (2 * h);
    maxErr = Math.max(maxErr, Math.abs(d - a.emf) / Q.V0);
    // I = V/(R + r)、VI = Mω = I²(R + r)
    if (!near(a.I, a.emf / (p.R + p.r), 1e-12, 1e-15) || !near(a.P, a.Pm, 1e-9, 1e-15) || !near(a.P, a.heat, 1e-9, 1e-15)) nMinus++;
    if (a.torque < -1e-15) lenz = false;
    // 磁場から受ける力のモーメントは回転（ω > 0）と逆向き
    if (a.Tm > 1e-15) lenz = false;
    sumP += a.P / n; sumPR += a.I * a.I * p.R / n;
  }
  ok(maxErr < 1e-6, `誘導起電力 V = −d(NΦ)/dt（ずれ ${maxErr.toExponential(1)}）${tag}`);
  ok(nMinus === 0, `I = V/(R+r)、電力 VI = 外からの仕事率 Mω = 発熱 I²(R+r) がどの時刻でも成り立つ ${tag}`);
  ok(lenz, `回すのに要る力のモーメントは負にならず、磁場からの力のモーメントは回転を妨げる（レンツの法則）${tag}`);
  ok(near(sumP, Q.Pavg, 1e-6), `1周期の平均の電力 = V₀²/{2(R+r)}（${sumP.toPrecision(5)}）${tag}`);
  ok(near(sumPR, model.measures(p).PRavg, 1e-6), `負荷で使われる平均の電力 = V₀²R/{2(R+r)²} ${tag}`);
  // 力のモーメントを、コイルの辺にはたらく力 IlB から別に計算する（辺の長さ a・b、S = ab）
  const a = model.at(p, T * 0.13), th = a.th * Math.PI / 180, side = Math.sqrt(p.S * 1e-4), u = [-Math.sin(th), Math.cos(th)];
  // +u の辺（紙面から出る向きの電流 I）にはたらく力 = N I l (ẑ × B x̂) = N I l B ŷ、−u の辺は逆向き
  const F = p.N * a.I * side * p.B, tz = (side / 2) * u[0] * F + (-side / 2) * u[0] * (-F);
  ok(near(tz, a.Tm, 1e-9, 1e-15), `辺の力 IlB から求めた力のモーメントが、モデルの値と一致 ${tag}`);
}
// 依存のしかた：回転数を2倍 → 起電力の最大値は2倍、平均の電力は4倍。巻き数を2倍でも同じ
{
  const b = model.measures(P(ID)), f2 = model.measures(P(ID, { f: 2 })), N2 = model.measures(P(ID, { N: 200 }));
  ok(near(f2.V0 / b.V0, 2, 1e-12) && near(f2.Pavg / b.Pavg, 4, 1e-12), '回転数を2倍にすると、起電力の最大値は2倍・平均の電力は4倍');
  ok(near(N2.V0 / b.V0, 2, 1e-12) && near(N2.Tmax / b.Tmax, 4, 1e-12), '巻き数を2倍にすると、起電力は2倍・力のモーメントの最大値は4倍');
  ok(near(b.Ve, b.V0 / Math.SQRT2, 1e-12), '実効値 = 最大値/√2');
}
// 極限：負荷の抵抗がとても大きい（ほぼ開放）→ 電流と、回すのに要る力のモーメントは 0 に近づく
{
  const p = { ...P(ID), R: 1e9 }, a = model.at(p, 0.25);
  ok(Math.abs(a.I) < 1e-8 && Math.abs(a.torque) < 1e-8 && a.emf > 1, '電流が流れなければ、起電力はあっても回すのに力のモーメントは要らない');
  const a0 = model.at(P(ID), 0);
  ok(Math.abs(a0.emf) < 1e-12 && near(a0.NPhi, P(ID).N * P(ID).B * P(ID).S * 1e-4, 1e-12), '磁束が最大の瞬間（θ = 0）に起電力は 0');
}
// グラフ：電力と力のモーメントは比例（傾き ω）
{
  const { tr, p } = reg; const w = 2 * Math.PI * p.f;
  ok(tr.states.every(s => near(s.P, s.torque * w, 1e-9, 1e-15)), 'P–M のグラフは原点を通る直線で、傾きは ω');
}
console.log(`sim_generator.test：${pass} 件 OK、${fail} 件 NG`);
process.exit(fail ? 1 : 0);
