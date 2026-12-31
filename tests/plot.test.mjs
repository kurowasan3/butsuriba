// グラフのエンジン（v0.7.2・Phase 2-2）のテスト
//   1. 登録簿の calculus（傾き・面積の意味）が、物理モデルの軌跡で本当に成り立つ（全シミュレーション・既定の条件と端の条件）
//   2. 注記の値は場面から計算され、条件を変えると変わる（データに数値を持たない）
//   3. 軸の量は単位つきの観測量だけ（無い量・単位の無い量は使えない）
//   4. 解析式のグラフ（fn-plot）：場面のパラメータと defs だけを使い、モデルの軌跡と一致する
//   5. 数値データと表示範囲の分離：view を変えても点列・注記の値は変わらない
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import { resolveScene, variantScene } from '../js/sim/scene.js';
import * as A from '../js/sim/plot/analysis.js';
import { plotData } from '../js/sim/plot/data.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const close = (a, b, tol) => Math.abs(a - b) <= tol;

// 1. calculus
let nrel = 0;
for (const sim of Object.values(sims)) {
  for (const rel of sim.calculus || []) {
    nrel++;
    const presets = [{}];
    for (const [k, d] of Object.entries(sim.params)) if (!d.discrete && d.min != null) presets.push({ [k]: d.min + (d.max - d.min) * 0.8 });
    for (const preset of presets) {
      const sc = await resolveScene(sims, { id: sim.id, preset });
      const tr = sc.trace, xs = rel.x === 't' ? tr.t : tr.obs[rel.x], ys = tr.obs[rel.y];
      if (rel.slope) {
        const tgt = tr.obs[rel.slope], scale = Math.max(1e-12, ...tgt.map(Math.abs));
        let worst = 0;
        for (let i = Math.floor(xs.length * 0.1); i < xs.length * 0.9; i += Math.max(1, Math.floor(xs.length / 25))) {
          // 衝突のように量が跳ぶ時刻の前後は、傾きが定まらないので除く
          const jump = (j) => j > 0 && j < tgt.length && Math.abs(tgt[j] - tgt[j - 1]) > 0.05 * scale;
          let near = false; for (let j = i - 6; j <= i + 6; j++) if (jump(j)) near = true;
          if (near) continue;
          const s = A.slopeAt(xs, ys, xs[i]);
          if (s == null) continue;
          worst = Math.max(worst, Math.abs(s * (rel.slopeFactor ?? 1) - tgt[i]) / scale);
        }
        ok(worst < 0.02, `${sim.id}：${rel.y}-${rel.x} の傾き＝${rel.slope}（条件 ${JSON.stringify(preset)}、ずれ ${(worst * 100).toFixed(2)}%）`);
      }
      if (rel.area) {
        const tgt = tr.obs[rel.area], n = xs.length, scale = Math.max(1e-12, ...tgt.map(Math.abs));
        const i1 = Math.floor(n * 0.15), i2 = Math.floor(n * 0.85);
        const area = rel.x === 't' ? A.areaUnder(xs, ys, [xs[i1], xs[i2]]) : A.areaUnder(xs.slice(i1, i2 + 1), ys.slice(i1, i2 + 1));
        const d = (tgt[i2] - tgt[i1]);
        ok(close(area * (rel.areaFactor ?? 1), d, 0.02 * scale), `${sim.id}：${rel.y}-${rel.x} の面積＝${rel.area} の変化（条件 ${JSON.stringify(preset)}、${(area * (rel.areaFactor ?? 1)).toPrecision(4)} と ${d.toPrecision(4)}）`);
      }
    }
  }
}
ok(nrel >= 20, `calculus の関係の数 ${nrel}`);
// 同じページに複数のグラフ：clipPath の id が重ならない（重なると最初の枠で切られる。v0.7.3 で修正）
{
  const { plotSVG } = await import('../js/sim/plot/svgplot.js');
  const sa = await resolveScene(sims, { id: 'mech.spring' });
  const ids = [plotSVG(plotData(sa, { x: 't', y: ['x'] })), plotSVG(plotData(sa, { x: 't', y: ['v'] }))].map(s => s.match(/clipPath id="([^"]+)"/)[1]);
  ok(ids[0] !== ids[1], `グラフごとに clipPath の id が違う（${ids.join('・')}）`);
}

// 2. 注記の値は場面から
const s1 = await resolveScene(sims, { id: 'mech.spring', preset: { k: 10, m: 1, A: 0.2 } });
const s2 = await variantScene(sims, s1, { A: 0.4 });
const spec = { x: 't', y: ['v'], annotate: [{ kind: 'slope', at: [0.5] }, { kind: 'area', at: [0, 0.5] }, { kind: 'point', which: 'min' }] };
const d1 = plotData(s1, spec), d2 = plotData(s2, spec);
const w = Math.sqrt(10), x05 = 0.2 * Math.cos(w * 0.5);
ok(close(d1.annotations[0].value, -w * w * x05, 1e-3) && d1.annotations[0].meaning.key === 'a', `v-t の傾き＝加速度 a（${d1.annotations[0].value}）`);
ok(close(d1.annotations[1].value, x05 - 0.2, 1e-4) && d1.annotations[1].meaning.key === 'x', `v-t の面積＝変位（${d1.annotations[1].value}）`);
ok(close(d1.annotations[2].value, -0.2 * w, 1e-3), `v の最小値＝−Aω（${d1.annotations[2].value}）`);
ok(close(d2.annotations[0].value, 2 * d1.annotations[0].value, 1e-3), '振幅を2倍にすると傾きも2倍（数値はデータに書かず、場面から計算）');
ok(A.annotationText(d1.annotations[0]).includes('加速度') && A.annotationText(d1.annotations[0]).includes('m/s²'), `注記の文：${A.annotationText(d1.annotations[0])}`);
const pv = await resolveScene(sims, { id: 'thermo.pv', preset: { proc: 0, ratio: 2 } });
const dpv = plotData(pv, { x: 'V', y: ['P'], annotate: [{ kind: 'area' }] });
ok(close(dpv.annotations[0].value, 8.31 * 300 * Math.log(2), 3) && dpv.annotations[0].meaning.key === 'W', `P-V の面積＝仕事 W（${dpv.annotations[0].value}）`);

// 3. 軸の量
let threw = false; try { plotData(s1, { x: 't', y: ['nothing'] }); } catch { threw = true; }
ok(threw, '登録簿に無い量は軸にできない');
ok(d1.axes.x.unit === 's' && d1.axes.y[0].unit === 'm/s' && d1.axes.y[0].label, '軸に量と単位がある');
const sb = await resolveScene(sims, { id: 'wave.beats' });
ok(plotData(sb, { x: 't', y: ['y'] }).axes.y[0].unit === '1', '無次元の量は単位 1 と明示');

// 4. 解析式
const fnSpec = { x: 't', y: ['x'], fn: { expr: 'A\\cos(\\sqrt{k/m}\\,t)', x: { key: 't', range: [0, 3] }, y: { key: 'x' } } };
const df = plotData(s1, fnSpec);
let worst = 0;
for (let i = 0; i < df.fn.xs.length; i += 20) worst = Math.max(worst, Math.abs(df.fn.ys[i] - s1.model.at(s1.p, df.fn.xs[i]).x));
ok(worst < 1e-9, `解析式 A cos(√(k/m) t) がモデルの x(t) と一致（ずれ ${worst}）`);
ok(df.fnMatches === true, '解析式とモデルの一致を plotData が確かめる');
const bad = plotData(s1, { ...fnSpec, fn: { ...fnSpec.fn, expr: 'A\\cos(2\\sqrt{k/m}\\,t)' } });
ok(bad.fnMatches === false, '式がモデルと食い違うと fnMatches が false');
threw = false; try { plotData(s1, { ...fnSpec, fn: { ...fnSpec.fn, expr: 'B\\cos(t)' } }); } catch { threw = true; }
ok(threw, '場面に無い文字（独立した数値）は使えない');
const def = plotData(s1, { x: 't', y: ['v'], fn: { defs: { 'ω': '\\sqrt{k/m}' }, expr: '-Aω\\sin(ω t)', x: { key: 't', range: [0, 2] }, y: { key: 'v' } } });
ok(def.fnMatches === true, 'defs（パラメータから作る量）を使った式');

// 5. 表示範囲の分離
const v1 = plotData(s1, { ...spec, view: { x: [0, 1], y: [-1, 1] } });
ok(JSON.stringify(v1.series[0].ys) === JSON.stringify(d1.series[0].ys) && v1.annotations[0].value === d1.annotations[0].value, 'view を変えても点列と注記の値は同じ');
ok(JSON.stringify(v1.view) === JSON.stringify({ x: [0, 1], y: [-1, 1] }), 'view は表示範囲としてだけ持つ');

// 6. 比較（条件を変えた重ね描き）
const dc = plotData(s1, { x: 't', y: ['x'], compare: [{ preset: { k: 40 }, label: 'k を4倍' }] }, { variants: [await variantScene(sims, s1, { k: 40 })] });
ok(dc.series.length === 2 && dc.series[1].label === 'k を4倍', '比較の系列が増える');
const per = (s) => { const f = A.features(s.xs, s.ys).zeros; return f[2] - f[0]; };
ok(close(per(dc.series[0]) / per(dc.series[1]), 2, 0.02), 'k を4倍にすると周期は 1/2（比較の系列もモデルから）');

console.log(`plot.test：${passed} 件 OK、${failed} 件 NG（calculus の関係 ${nrel} 個）`);
process.exit(failed ? 1 : 0);
