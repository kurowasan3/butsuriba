// 物理図のエンジン（js/figs/・v0.7.2・Phase 2-3）のテスト
//   1. 7つの図の型を、パラメータと時刻をいろいろ変えて描き、どれも検査（物理の関係・描いた形）を通る
//   2. わざと矛盾させた図（向き・作用点・極性・実像と虚像・過程の向き・波長など）を、検査が見つける
//   3. 図の数値は場面（同じ物理条件）から作られる：同じ場面のグラフ・シミュレーションの値と一致
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import { renderSceneFigure, FIGURE_TYPES } from '../js/figs/index.js';
import { resolveScene } from '../js/sim/scene.js';
import { plotData } from '../js/sim/plot/data.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };

// 1. いろいろな条件
const grid = {
  spring: { sim: 'mech.spring', presets: [{}, { m: 0.3, k: 80, A: 0.1 }, { m: 5, k: 2, A: 0.5 }], ts: [0, 0.37, 1.2, 2.9] },
  fbd: { sim: 'mech.incline', presets: [{}, { theta: 45 }, { theta: 10, mu: 0.1, muk: 0.05 }, { theta: 70, mu: 0.2, muk: 0.2 }, { theta: 0 }], ts: [0, 0.3], opts: [{}, { components: true }] },
  wave: { sim: 'wave.traveling', presets: [{}, { dir: -1 }, { lambda: 0.5, f: 2 }, { lambda: 4, A: 0.5, xP: 6.3 }], ts: [0, 0.4, 1.33] },
  standing: { sim: 'wave.standing', presets: [{}, { n: 1 }, { n: 6, L: 3 }, { n: 3, v: 20 }], ts: [0, 0.01, 0.13] },
  rays: { sim: 'optics.lens', presets: [{}, { a: 0.6 }, { a: 1.5 }, { a: 4, f: 2 }, { f: -1 }, { f: -2, a: 0.5 }, { a: 1 }, { f: 0.3, a: 6, h: 1 }], ts: [0] },
  circuit: { sim: 'elm.rc', presets: [{}, { mode: 0 }, { E: 12, R: 1, C: 1000 }, { mode: 0, E: 1, R: 100, C: 10 }], ts: [0, 0.2, 1, 4] },
  pv: { sim: 'thermo.pv', presets: [0, 1, 2, 3].flatMap(proc => [{ proc, ratio: 2 }, { proc, ratio: 0.4 }]), ts: [0] },
  'field-motion': { sim: 'elm.hall', presets: [-1, 1].flatMap(s => [1, -2.5].flatMap(I => [0.5, -1.2, 0].map(B => ({ s, I, B })))).concat([{ n: 1e28, metal: 1 }, { taum: 100, tauH: 1 }]), ts: [0], opts: [{ stage: 'initial' }, { stage: 'steady' }, { stage: 'steady', values: true }] },
  levels: { sim: 'atom.hydrogen', presets: [[3, 2], [2, 1], [1, 3], [1, 0], [2, 2], [7, 1], [6, 5], [4, 0], [5, 7]].map(([ni, nf]) => ({ ni, nf })).concat([{ E1: 54.4, ni: 2, nf: 1 }, { h: 6.63, c: 3, e: 1.6 }]), ts: [0], opts: [{}, { ionization: true }, { photon: false, nmax: 4 }] },
  doppler2d: { sim: 'wave.doppler2d', presets: [{}, { D: 1 }, { D: 300, vs: 60 }, { vs: 200, D: 50 }, { vox: 10, voy: -5 }, { vs: 0, vox: 30, D: 20 }, { f0: 100, vs: 5, D: 500 }], ts: [0.3, 0.49, 0.5, 0.51, 0.8], opts: [{}, { fronts: 2 }] },
  cycle: { sim: 'thermo.cycle', presets: [0, 1, 2].flatMap(shape => [1, -1].map(dir => ({ shape, dir }))).concat([{ shape: 0, rP: 0.4, rV: 3 }, { shape: 1, cv: 2.5, rT: 0.2, rV: 4 }, { shape: 2, rc: 15, rP: 6 }]), ts: [0], opts: [{}, { heat: false }] },
  trajectory: { sim: 'mech.projectile', presets: [{}, { v0: 20, theta: 30, g: 10 }, { theta: 0, h0: 20 }, { theta: -30, h0: 30 }, { theta: 90 }, { theta: -90, h0: 10 }, { theta: 60, h0: 15, g: 1.6 }, { v0: 0, h0: 5 }, { theta: 0, h0: 0 }], ts: [0, 0.25, 0.5, 0.77, 1], opts: [{}, { marks: 0 }, { marks: 4, show: ['v'] }] },
};
let nfig = 0;
for (const [type, g] of Object.entries(grid)) {
  for (const preset of g.presets) for (const tf of g.ts) for (const opts of g.opts || [{}]) {
    const sc0 = await resolveScene(sims, { id: g.sim, preset });
    const t = tf * (sc0.trace.tEnd || 1);
    let errs;
    try { errs = (await renderSceneFigure(sims, { sim: { id: g.sim, preset, t }, figure: { type, ...opts } })).check(); } catch (e) { errs = [e.message]; }
    nfig++;
    ok(errs.length === 0, `${type} ${JSON.stringify(preset)} t=${t.toFixed(3)} ${JSON.stringify(opts)}：${errs.join(' / ')}`);
  }
}
ok(Object.keys(FIGURE_TYPES).length === 12, '図の型は12');
// スマートフォンの幅（viewBox を狭くする）でも、同じ検査を通る
for (const [type, g] of Object.entries(grid)) {
  const r = await renderSceneFigure(sims, { sim: { id: g.sim, preset: g.presets[1] || {}, t: 0.2 }, figure: { type } }, { width: 320 });
  const errs = r.check();
  ok(errs.length === 0 && /viewBox="0 0 3\d\d /.test(r.out.svg), `${type}：幅 320 で ${errs.join(' / ') || r.out.svg.match(/viewBox="[^"]+"/)[0]}`);
}

// 2. わざと矛盾させる
async function mutated(spec, mutate) {
  const r = await renderSceneFigure(sims, spec);
  const T = FIGURE_TYPES[spec.figure.type];
  const out = { ...r.out, facts: structuredClone({ ...r.out.facts }), f: r.out.f };
  mutate(out);
  return T.check(r.scene, out);
}
const neg = (v) => [-v[0], -v[1]];
const flipArrowSvg = (svg, phys) => svg.replace(new RegExp(`(data-phys="${phys}"[^>]*?)data-x1="([-\\d.]+)" data-y1="([-\\d.]+)" data-x2="([-\\d.]+)" data-y2="([-\\d.]+)"`), (m, a, x1, y1, x2, y2) => `${a}data-x1="${x2}" data-y1="${y2}" data-x2="${x1}" data-y2="${y1}"`);
const cases = [
  ['ばね：ばねの力の向きを逆にする', { sim: { id: 'mech.spring', t: 0.3 }, figure: { type: 'spring' } }, (o) => { const F = o.facts.all.find(a => a.phys === 'F'); F.vec = neg(F.vec); }],
  ['ばね：描いた速度の矢印だけ逆向き（描き方の誤り）', { sim: { id: 'mech.spring', t: 0.3 }, figure: { type: 'spring' } }, (o) => { o.svg = flipArrowSvg(o.svg, 'v'); }],
  ['ばね：ばねの力をおもりの中心にはたらかせる', { sim: { id: 'mech.spring', t: 0.3 }, figure: { type: 'spring' } }, (o) => { const F = o.facts.all.find(a => a.phys === 'F'); F.from = [o.facts.block.x, 0]; }],
  ['斜面：摩擦力を下向きにする', { sim: { id: 'mech.incline', preset: { theta: 45 }, t: 0.3 }, figure: { type: 'fbd' } }, (o) => { const f = o.facts.arrows.find(a => a.phys === 'f'); f.dir = neg(f.dir); f.vec = neg(f.vec); }],
  ['斜面：重力を接する面にはたらかせる', { sim: { id: 'mech.incline' }, figure: { type: 'fbd' } }, (o) => { const W = o.facts.arrows.find(a => a.phys === 'W'); W.from = o.facts.arrows.find(a => a.phys === 'N').from; }],
  ['斜面：垂直抗力を鉛直上向きにする', { sim: { id: 'mech.incline' }, figure: { type: 'fbd' } }, (o) => { const N = o.facts.arrows.find(a => a.phys === 'N'); N.dir = [0, 1]; }],
  ['斜面：垂直抗力の大きさを mg にする', { sim: { id: 'mech.incline' }, figure: { type: 'fbd' } }, (o) => { const N = o.facts.arrows.find(a => a.phys === 'N'); N.value = o.facts.m * o.facts.g; }],
  ['進行波：描いた波長を変える', { sim: { id: 'wave.traveling', t: 0.4 }, figure: { type: 'wave' } }, (o) => { o.facts.lambda *= 1.2; }],
  ['進行波：点 P の速度を逆向きにする', { sim: { id: 'wave.traveling', t: 0.4 }, figure: { type: 'wave' } }, (o) => { const v = o.facts.arrows.find(a => a.phys === 'vP'); v.vec = neg(v.vec); o.svg = flipArrowSvg(o.svg, 'vP'); }],
  ['進行波：進む向きの矢印を逆にする', { sim: { id: 'wave.traveling', t: 0.4 }, figure: { type: 'wave' } }, (o) => { const v = o.facts.arrows.find(a => a.phys === 'v'); v.vec = neg(v.vec); }],
  ['進行波：描いた波形の位相をずらす', { sim: { id: 'wave.traveling', t: 0.4 }, figure: { type: 'wave' } }, (o) => { o.svg = o.svg.replace(/(<path class="fg-wave" d=")M([\d.]+) ([\d.]+)/, (m, a, x, y) => `${a}M${x} ${+y + 40}`); }],
  ['定常波：節を1つ消す', { sim: { id: 'wave.standing', t: 0.02 }, figure: { type: 'standing' } }, (o) => { o.facts.nodes = o.facts.nodes.slice(1); }],
  ['定常波：包絡線を A にする（2A でない）', { sim: { id: 'wave.standing', t: 0.02 }, figure: { type: 'standing' } }, (o) => { o.facts.env = o.facts.env.map(e => e / 2); }],
  ['レンズ：虚像を実線（実像）で描く', { sim: { id: 'optics.lens', preset: { a: 0.6 } }, figure: { type: 'rays' } }, (o) => { o.svg = o.svg.replace('class="fg-image fg-virtual"', 'class="fg-image fg-real"').replace('data-real="0"', 'data-real="1"'); }],
  ['レンズ：像の位置をずらす', { sim: { id: 'optics.lens' }, figure: { type: 'rays' } }, (o) => { o.facts.b *= 1.1; }],
  ['レンズ：虚像の延長の点線を消す', { sim: { id: 'optics.lens', preset: { a: 0.6 } }, figure: { type: 'rays' } }, (o) => { o.facts.rays.forEach(r => delete r.ext); o.svg = o.svg.replace(/fg-ray-ext/g, 'fg-ray'); }],
  ['回路：電流の矢印を逆にする', { sim: { id: 'elm.rc', t: 0.3 }, figure: { type: 'circuit' } }, (o) => { const a = o.facts.arrows[0]; a.vec = neg(a.vec); }],
  ['回路：極板の電荷の符号を逆に描く', { sim: { id: 'elm.rc', t: 0.3 }, figure: { type: 'circuit' } }, (o) => { o.svg = o.svg.replace('data-phys="qtop" data-sign="1"', 'data-phys="qtop" data-sign="-1"'); }],
  ['回路：放電なのに電池をつないだまま', { sim: { id: 'elm.rc', preset: { mode: 0 }, t: 0.3 }, figure: { type: 'circuit' } }, (o) => { o.facts.net.battery.active = true; o.facts.net.bypass.active = false; }],
  ['P-V：向きの矢印を逆にする', { sim: { id: 'thermo.pv' }, figure: { type: 'pv' } }, (o) => { o.facts.arrows[0].vec = neg(o.facts.arrows[0].vec); }],
  ['P-V：圧縮なのに仕事を正の塗りにする', { sim: { id: 'thermo.pv', preset: { proc: 1, ratio: 0.5 } }, figure: { type: 'pv' } }, (o) => { o.svg = o.svg.replace('fg-work-neg', 'fg-work-pos'); }],
  ['軌道：vy の成分を逆向きにする', { sim: { id: 'mech.projectile', t: 0.4 }, figure: { type: 'trajectory' } }, (o) => { const a = o.facts.all.find(a => a.phys === 'vy'); a.vec = neg(a.vec); }],
  ['軌道：時刻 t でも vy を初速の成分のまま描く', { sim: { id: 'mech.projectile', t: 0.4 }, figure: { type: 'trajectory' } }, (o) => { o.facts.state = { ...o.facts.state, vy: o.facts.p.v0 * Math.sin(o.facts.p.theta) }; }],
  ['軌道：速度を接線からずらす（vx を 1.2 倍）', { sim: { id: 'mech.projectile', t: 0.4 }, figure: { type: 'trajectory' } }, (o) => { const v = o.facts.all.find(a => a.phys === 'v'); v.vec = [v.vec[0] * 1.2, v.vec[1]]; }],
  ['軌道：描いた速度の矢印だけ逆向き', { sim: { id: 'mech.projectile', t: 0.4 }, figure: { type: 'trajectory' } }, (o) => { o.svg = flipArrowSvg(o.svg, 'v'); }],
  ['軌道：最高点を少し後の時刻にずらす', { sim: { id: 'mech.projectile' }, figure: { type: 'trajectory' } }, (o) => { const a = o.facts.apex; o.facts.apex = { ...a, t: a.t + 0.1, vy: a.vy - o.facts.p.g * 0.1 }; }],
  ['軌道：落下点を到達距離からずらす', { sim: { id: 'mech.projectile' }, figure: { type: 'trajectory' } }, (o) => { o.facts.landing = { ...o.facts.landing, x: o.facts.landing.x * 1.05 }; }],
  ['軌道：水平投射に最高点を描く', { sim: { id: 'mech.projectile', preset: { theta: 0, h0: 20 } }, figure: { type: 'trajectory' } }, (o) => { o.facts.apex = o.facts.path[0]; }],
  ['軌道：点の時間間隔を不ぞろいにする', { sim: { id: 'mech.projectile' }, figure: { type: 'trajectory' } }, (o) => { o.facts.marks[2] = o.facts.path[5]; }],
  ['ホール：ローレンツ力を逆向きにする', { sim: { id: 'elm.hall' }, figure: { type: 'field-motion' } }, (o) => { const a = o.facts.arrows.find(a => a.phys === 'FB'); a.vec = neg(a.vec); }],
  ['ホール：電子の速度を電流と同じ向きに描く', { sim: { id: 'elm.hall' }, figure: { type: 'field-motion' } }, (o) => { const a = o.facts.arrows.find(a => a.phys === 'v'); a.vec = neg(a.vec); o.svg = flipArrowSvg(o.svg, 'v'); }],
  ['ホール：キャリアを正孔として扱う（q の符号だけ変える）', { sim: { id: 'elm.hall' }, figure: { type: 'field-motion' } }, (o) => { o.facts.q = -o.facts.q; }],
  ['ホール：側面の電荷を入れかえる', { sim: { id: 'elm.hall' }, figure: { type: 'field-motion' } }, (o) => { o.facts.charges = { top: o.facts.charges.bottom, bottom: o.facts.charges.top }; }],
  ['ホール：描いた側面の電荷だけ入れかえる', { sim: { id: 'elm.hall' }, figure: { type: 'field-motion' } }, (o) => { o.svg = o.svg.replace('data-phys="qtop" data-sign="1"', 'data-phys="qtop" data-sign="-1"'); }],
  ['ホール：電場を逆向きにする', { sim: { id: 'elm.hall' }, figure: { type: 'field-motion' } }, (o) => { const a = o.facts.arrows.find(a => a.phys === 'E'); a.vec = neg(a.vec); }],
  ['ホール：電位の高い面を逆にする', { sim: { id: 'elm.hall' }, figure: { type: 'field-motion' } }, (o) => { o.svg = o.svg.replace('data-face="w"', 'data-face="0"'); }],
  ['ホール：定常なのに電場による力を小さくする', { sim: { id: 'elm.hall' }, figure: { type: 'field-motion' } }, (o) => { o.facts.FE *= 0.5; }],
  ['ホール：B < 0 なのに ⊙ で描く', { sim: { id: 'elm.hall', preset: { B: -0.5 } }, figure: { type: 'field-motion' } }, (o) => { o.svg = o.svg.replace(/data-phys="Bsym" data-sign="-1"/g, 'data-phys="Bsym" data-sign="1"'); }],
  ['ホール：流しはじめに側面の電荷を描く', { sim: { id: 'elm.hall' }, figure: { type: 'field-motion', stage: 'initial' } }, (o) => { o.facts.charges = { top: 1, bottom: -1 }; }],
  ['準位：放出の矢印を上向きにする', { sim: { id: 'atom.hydrogen' }, figure: { type: 'levels' } }, (o) => { const a = o.facts.arrows.find(a => a.phys === 'transition'); a.from = [a.from[0], a.from[1] + a.vec[1]]; a.vec = neg(a.vec); }],
  ['準位：放出を吸収と分類する', { sim: { id: 'atom.hydrogen' }, figure: { type: 'levels' } }, (o) => { o.facts.t = { ...o.facts.t, kind: 'absorption' }; }],
  ['準位：ΔE の符号を逆にする', { sim: { id: 'atom.hydrogen' }, figure: { type: 'levels' } }, (o) => { o.facts.t = { ...o.facts.t, dE: -o.facts.t.dE }; }],
  ['準位：放出の光子を入ってくる向きにする', { sim: { id: 'atom.hydrogen' }, figure: { type: 'levels' } }, (o) => { o.facts.photon = { ...o.facts.photon, dir: 'in' }; }],
  ['準位：光子のエネルギーを準位差と違う値にする', { sim: { id: 'atom.hydrogen' }, figure: { type: 'levels' } }, (o) => { o.facts.photon = { ...o.facts.photon, E: o.facts.photon.E * 1.1, nu: o.facts.photon.nu * 1.1, lam: o.facts.photon.lam / 1.1 }; o.svg = o.svg.replace(/(data-phys="photon" data-dir="out" data-E=")([^"]+)"/, (m, a, v) => `${a}${+v * 1.1}"`); }],
  ['準位：波長を λ = c/ν と合わない値にする', { sim: { id: 'atom.hydrogen' }, figure: { type: 'levels' } }, (o) => { o.facts.photon = { ...o.facts.photon, lam: o.facts.photon.lam * 1.02 }; }],
  ['準位：存在しない準位（n = 9）への遷移', { sim: { id: 'atom.hydrogen', preset: { ni: 3, nf: 1 } }, figure: { type: 'levels' } }, (o) => { o.facts.t = { ...o.facts.t, nf: 9 }; }],
  ['準位：n = 2 の準位の値をずらす', { sim: { id: 'atom.hydrogen' }, figure: { type: 'levels' } }, (o) => { o.facts.levels = o.facts.levels.map(l => l.n === 2 ? { ...l, E: l.E * 1.05 } : l); }],
  ['準位：描いた n = 3 の線だけずらす', { sim: { id: 'atom.hydrogen' }, figure: { type: 'levels' } }, (o) => { o.svg = o.svg.replace(/data-phys="level3" data-E="[^"]+"/, 'data-phys="level3" data-E="-1.4"'); }],
  ['準位：イオン化のエネルギーを E₁/2 にする', { sim: { id: 'atom.hydrogen', preset: { ni: 1, nf: 0 } }, figure: { type: 'levels', ionization: true } }, (o) => { o.facts.ion = { ...o.facts.ion, value: o.facts.ion.value / 2 }; }],
  ['2次元ドップラー：観測者を通る波面の半径をずらす', { sim: { id: 'wave.doppler2d', t: 41 }, figure: { type: 'doppler2d' } }, (o) => { const w = o.facts.fronts.find(w => w.obs); w.r *= 1.03; }],
  ['2次元ドップラー：いまの音源の位置を中心に波面を描く', { sim: { id: 'wave.doppler2d', t: 41 }, figure: { type: 'doppler2d' } }, (o) => { o.facts.fronts = o.facts.fronts.map(w => ({ ...w, c: [o.facts.S[0], 0] })); }],
  ['2次元ドップラー：視線を「いまの音源」から引く', { sim: { id: 'wave.doppler2d', t: 41 }, figure: { type: 'doppler2d' } }, (o) => { o.facts.Se = o.facts.S; }],
  ['2次元ドップラー：速度そのもの（視線方向の成分でなく）で振動数を出す', { sim: { id: 'wave.doppler2d', t: 41 }, figure: { type: 'doppler2d' } }, (o) => { o.facts.f = o.facts.f0 * o.facts.V / (o.facts.V - Math.hypot(...o.facts.u)); }],
  ['2次元ドップラー：視線方向の成分の矢印を逆向きにする', { sim: { id: 'wave.doppler2d', t: 41 }, figure: { type: 'doppler2d' } }, (o) => { const a = o.facts.arrows.find(a => a.phys === 'ur'); a.vec = neg(a.vec); }],
  ['2次元ドップラー：間引きを書かない', { sim: { id: 'wave.doppler2d', t: 41 }, figure: { type: 'doppler2d' } }, (o) => { o.svg = o.svg.replace(/波面は \d+ 周期に1つだけ表示/, '波面'); }],
  ['2次元ドップラー：遠ざかるのに f > f₀', { sim: { id: 'wave.doppler2d', t: 44 }, figure: { type: 'doppler2d' } }, (o) => { o.facts.f = 2 * o.facts.f0 - o.facts.f; }],
  ['サイクル：過程の向きの矢印を逆にする', { sim: { id: 'thermo.cycle' }, figure: { type: 'cycle' } }, (o) => { const a = o.facts.arrows.find(a => a.phys === 'dir1'); a.vec = neg(a.vec); }],
  ['サイクル：吸収の熱を放出の矢印で描く', { sim: { id: 'thermo.cycle' }, figure: { type: 'cycle' } }, (o) => { const a = o.facts.arrows.find(a => a.phys === 'heat0'); a.kind = 'heat-out'; }],
  ['サイクル：断熱の過程に熱の矢印を描く', { sim: { id: 'thermo.cycle', preset: { shape: 1 } }, figure: { type: 'cycle' } }, (o) => { o.facts.arrows.push({ phys: 'heat1', kind: 'heat-in', from: [1, 1], vec: [0.1, 0], value: 1 }); }],
  ['サイクル：囲む面積を負の塗りにする', { sim: { id: 'thermo.cycle' }, figure: { type: 'cycle' } }, (o) => { o.svg = o.svg.replace('fg-work fg-work-pos', 'fg-work fg-work-neg'); }],
  ['サイクル：囲む面積の値を仕事とずらす', { sim: { id: 'thermo.cycle' }, figure: { type: 'cycle' } }, (o) => { o.svg = o.svg.replace(/(data-phys="net-work" data-value=")([^"]+)"/, (m, a, v) => `${a}${+v * 1.05}"`); }],
  ['サイクル：状態 C の点を描きずらす', { sim: { id: 'thermo.cycle' }, figure: { type: 'cycle' } }, (o) => { o.svg = o.svg.replace(/(data-phys="stateC" data-V=")([^"]+)"/, (m, a, v) => `${a}${+v * 1.1}"`); }],
  ['サイクル：描いた過程の種類を取り違える', { sim: { id: 'thermo.cycle' }, figure: { type: 'cycle' } }, (o) => { o.svg = o.svg.replace('data-phys="proc1" data-from="B" data-to="C" data-kind="isobaric"', 'data-phys="proc1" data-from="B" data-to="C" data-kind="isothermal"'); }],
  ['サイクル：逆回りなのに順回りの過程を描く', { sim: { id: 'thermo.cycle', preset: { dir: -1 } }, figure: { type: 'cycle' } }, (o) => { o.facts.processes = o.facts.processes.slice().reverse(); }],
  ['P-V：等温なのに経路の1点の温度を変える', { sim: { id: 'thermo.pv' }, figure: { type: 'pv' } }, (o) => { o.facts.path[20] = { ...o.facts.path[20], T: o.facts.path[20].T * 1.1, P: o.facts.path[20].P * 1.1 }; }],
];
for (const [name, spec, mut] of cases) {
  const errs = await mutated(spec, mut);
  ok(errs.length > 0, `矛盾を見つけられない：${name}`);
  if (errs.length) passed += 0;
}

// 3. 図・グラフ・シミュレーションの値が同じ場面から
const spec = { id: 'mech.spring', preset: { m: 2, k: 50, A: 0.3 }, t: 0.42 };
const fig = await renderSceneFigure(sims, { sim: spec, figure: { type: 'spring' } });
const sc = await resolveScene(sims, spec);
const pd = plotData(sc, { x: 't', y: ['v'], annotate: [{ kind: 'point', at: [0.42] }] });
const vArrow = fig.out.facts.all.find(a => a.phys === 'v').value;
ok(Math.abs(vArrow - pd.annotations[0].value) < 1e-3 * Math.abs(vArrow), `図の速度 ${vArrow} とグラフの v(0.42) ${pd.annotations[0].value} が同じ場面の値`);
ok(Math.abs(vArrow - sc.model.at(sc.p, 0.42).v) < 1e-12, '図の速度＝シミュレーションのモデルの値');

// 軌道の図の速度と、同じ場面のグラフ（vx・vy の時間変化）・到達距離が一致する
{
  const sp = { id: 'mech.projectile', preset: { v0: 20, theta: 30, g: 10 }, t: 0.7 };
  const r = await renderSceneFigure(sims, { sim: sp, figure: { type: 'trajectory' } });
  const s2 = await resolveScene(sims, sp);
  const pd2 = plotData(s2, { x: 't', y: ['vx', 'vy'], annotate: [{ kind: 'point', at: [0.7], y: 'vx' }, { kind: 'point', at: [0.7], y: 'vy' }] });
  const by = Object.fromEntries(r.out.facts.all.map(a => [a.phys, a]));
  const ann = (y) => pd2.annotations[y === 'vx' ? 0 : 1].value;
  ok(Math.abs(by.vx.value - ann('vx')) < 1e-3 && Math.abs(by.vy.value - ann('vy')) < 1e-3, `軌道の図の vx・vy（${by.vx.value}, ${by.vy.value}）がグラフの値と同じ`);
  ok(Math.abs(r.out.facts.landing.x - 20 * Math.sqrt(3)) < 1e-9 && Math.abs(r.out.facts.T - 2) < 1e-12, '#7 の条件で落下時刻 2.0 s・到達距離 20√3 m');
}
console.log(`figs.test：${passed} 件 OK、${failed} 件 NG（描いた図 ${nfig} 枚・わざと矛盾させた図 ${cases.length} 枚）`);
process.exit(failed ? 1 : 0);
