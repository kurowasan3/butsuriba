// 問題からシミュレーションへの連携：案内（simulation.note）に書いた数値を、問題の答えの式と、モデルを動かした値の両方で確かめる
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { buildTrace } from '../js/sim/core/trace.js';
import { merge, toModel } from '../js/sim/core/params.js';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('✗', m); } };
const near = (a, b, rel) => Math.abs(a - b) <= rel * Math.abs(b);
const sims = JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8'));
const simOf = id => (Array.isArray(sims) ? sims : sims.simulations).find(s => s.id === id);
const problem = id => { for (const u of fs.readdirSync(path.join(root, 'content/problems'))) { const f = path.join(root, 'content/problems', u, id, 'problem.json'); if (fs.existsSync(f)) return JSON.parse(fs.readFileSync(f, 'utf8')); } };
// 問題の設定（preset）に change を重ねてモデルを用意する
async function open(id, change = {}) {
  const ref = problem(id).simulation, sim = simOf(ref.id);
  const M = (await import(`../js/sim/models/${sim.model}.js`)).default;
  return { M, p: toModel(sim, merge(sim, { ...ref.preset, ...change })) };
}

// PHY-GRV-009：周期の比 3/4・5/4、最も近い点 d/R = 2(3/4)^(2/3) − 1（地球の半径は R/2）
{
  const run = async c => { const { M, p } = await open('PHY-GRV-009', c); const tr = buildTrace(M, p); return { T: M.measureTrace(tr).period, r: Math.min(...tr.obs.r), R: p.r0 * 6.37e6 }; };
  const a = await run({}), c = await run({ vratio: 1 }), b = await run({ vratio: 1.07 });
  ok(near(a.T / c.T, 3 / 4, 0.02), `GRV-009：減速した軌道の周期 ${(a.T / c.T).toFixed(3)} 倍`);
  ok(near(b.T / c.T, 5 / 4, 0.02), `GRV-009：加速した軌道の周期 ${(b.T / c.T).toFixed(3)} 倍`);
  ok(near(a.r / a.R, 2 * 0.75 ** (2 / 3) - 1, 0.02) && a.r / a.R > 0.5, `GRV-009：最も近い点 ${(a.r / a.R).toFixed(3)} R（地表は 0.5 R）`);
}
// PHY-GRV-014：遠地点 6R、P から √2 倍・A から √2 倍で脱出、A での速さは円軌道の 1/√2 倍
{
  const { M, p } = await open('PHY-GRV-014'); const far = Math.max(...buildTrace(M, p).obs.r) / 6.37e6;
  ok(near(far, 6, 0.04), `GRV-014：遠地点は地球半径の ${far.toFixed(2)} 倍`);
  const m = async c => { const { M, p } = await open('PHY-GRV-014', c); return M.measures(p); };
  ok((await m({ vratio: 1.42 })).bound === 0 && (await m({ vratio: 1.4 })).bound === 1, 'GRV-014：1.42 倍で脱出、1.40 倍では脱出しない');
  const A = await open('PHY-GRV-014', { r0: 6, vratio: 0.71 }); const lo = Math.min(...buildTrace(A.M, A.p).obs.r) / 6.37e6;
  ok(near(lo, 2, 0.03), `GRV-014：A（距離 6・0.71 倍）から出ると近地点は ${lo.toFixed(2)} 倍`);
  const vP = (await m({})).vcirc, vA = (await m({ r0: 6 })).vcirc;
  ok(near(vA * (Math.SQRT2 - Math.SQRT1_2) / (vP * (Math.SQRT2 - Math.sqrt(1.5))), (Math.sqrt(3) / 6) / (1 - Math.sqrt(3) / 2), 1e-3), 'GRV-014：必要な Δv の比が答えと一致');
}
// ELM-ACC-408：コンデンサーの電圧の倍率 √(L/C)/R
{
  const q = async c => { const { M, p } = await open('ELM-ACC-408', c); let m = 0; for (let i = 0; i < 4000; i++) m = Math.max(m, Math.abs(M.at(p, i / 4000 / p.f).vC)); return { q: m / p.V0, th: Math.sqrt(p.L / p.C) / p.R, f0: M.measures(p).f0 }; };
  const a = await q({}), b = await q({ R: 2 });
  ok(near(a.q, a.th, 0.02) && near(a.q, 3.2, 0.02), `ACC-408：倍率 ${a.q.toFixed(2)}（式 ${a.th.toFixed(2)}）`);
  ok(near(b.q / a.q, 0.5, 0.02), 'ACC-408：抵抗を2倍にすると倍率は約半分');
  ok(near(a.f0, 0.5, 0.02), `ACC-408：共振周波数 ${a.f0.toFixed(3)} Hz`);
}
// PHY-ACC-003：ω₁・2ω₁ で φ = ∓30°、√2ω₁ で 0
{
  const phi = async f => { const { M, p } = await open('PHY-ACC-003', { f }); return M.measures(p).phi; };
  const a = await phi(0.5), b = await phi(1), c = await phi(0.7);
  ok(Math.abs(a + 30) < 1 && Math.abs(b - 30) < 1, `ACC-003：φ = ${a.toFixed(1)}°、${b.toFixed(1)}°`);
  ok(Math.abs(c) < 3, `ACC-003：0.7 Hz で φ = ${c.toFixed(1)}°`);
}
// PHY-OPT-026：n = 1.48 のガラスで、液体が 1.42 なら全反射、1.43 なら全反射しない。入射角 θ₂ = 45° + θ₁
{
  const crit = async n2 => { const { M, p } = await open('PHY-OPT-026', { n2 }); const c = M.measures(p).crit; return c; };
  const th2 = 45 + Math.asin(Math.SQRT1_2 / 1.48) * 180 / Math.PI;
  const { preset } = problem('PHY-OPT-026').simulation;
  ok(Math.abs(th2 - preset.theta1) < 0.6, `OPT-026：θ₂ = ${th2.toFixed(2)}°`);
  const a = await crit(1.42), b = await crit(1.43);
  ok(a < preset.theta1 && b > preset.theta1, `OPT-026：臨界角 ${a.toFixed(2)}°（1.42）、${b.toFixed(2)}°（1.43）`);
}
// 案内のある問題は、ここで確かめたものだけ（足したら、このテストにも足す）
{
  const checked = ['PHY-GRV-009', 'PHY-GRV-014', 'ELM-ACC-408', 'PHY-ACC-003', 'PHY-OPT-026'], got = [];
  for (const u of fs.readdirSync(path.join(root, 'content/problems'))) for (const id of fs.readdirSync(path.join(root, 'content/problems', u))) { const f = path.join(root, 'content/problems', u, id, 'problem.json'); if (fs.existsSync(f) && fs.readFileSync(f, 'utf8').includes('"note"') && problem(id).simulation?.note) got.push(id); }
  ok(JSON.stringify(got.sort()) === JSON.stringify(checked.sort()), `案内のある問題をすべて確かめた（${got}）`);
}
console.log(`sim_links.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
