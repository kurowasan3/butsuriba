// 図の型 levels：エネルギー準位と遷移・光子（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-3）
//   場面 atom.hydrogen のエネルギー状態のデータ（levels(p)・transition(p)）だけから描く。図の数値を別に計算しない
//   描くもの：準位の横線（n = 1〜nmax と n = ∞）、遷移の矢印（吸収は上向き・放出は下向き）、光子の波線（放出は出ていく・吸収は入ってくる）、
//             光子のエネルギー・振動数・波長、イオン化のエネルギー（ionization: true）
//   縦軸はエネルギー（eV）に比例（準位の間隔が 1/n² で詰まる様子をそのまま描く）。横の位置は模式
//   検査：
//     - 準位の値が状態のデータと一致し、n とともに増えて n = ∞ で 0（水素：E_n = −E₁/n²、間隔は上ほど狭い）
//     - 遷移の始点・終点が描いた準位にある（存在しない準位への遷移を見つける）
//     - 矢印の始点＝はじめの準位、終点＝あとの準位、上向き ⇔ 吸収（ΔE > 0）、下向き ⇔ 放出（ΔE < 0）
//     - 光子の向き（放出は出ていく・吸収は入ってくる）、光子のエネルギー＝|ΔE|
//     - E = hν = hc/λ（ν と λ の積が c）
//     - イオン化のエネルギー＝0 − E_ni
import { Fig, frame, num } from './svg.js';
import { checkArrowsDrawn, close } from './check.js';
import { levels as levelsOf, transition as transitionOf, energy } from '../sim/models/atomic/hydrogen.js';
export const FILE_VERSION = '0.7.3';

const nm = (lam) => `${num(lam * 1e9)} nm`;
const nuText = (nu) => `${num(nu / 1e14)}×10¹⁴ Hz`;

export default {
  type: 'levels',
  sims: ['atom.hydrogen'],
  render(scene, { nmax = 6, ionization = false, photon = true } = {}) {
    const p = scene.p;
    const t = transitionOf(p);
    nmax = Math.max(nmax, t.ni, t.nf);   // 遷移にかかわる準位は必ず描く
    const L = levelsOf(p, nmax);
    const E1 = p.E1;
    const fr = frame({ xmin: 0, xmax: 10, ymin: -E1 * 1.12, ymax: E1 * 0.4, stretch: true }, 480, 380, 26);
    const G = new Fig(fr, { label: `水素原子のエネルギー準位（ボーア模型）：n = ${t.ni} から n = ${t.nf || '∞'} への${t.kind === 'emission' ? '放出' : t.kind === 'absorption' ? '吸収' : '遷移なし'}。光子のエネルギー ${num(t.Eph)} eV、振動数 ${nuText(t.nu)}、波長 ${nm(t.lam)}` });
    G.text([0.05, E1 * 0.4], '水素原子（ボーア模型）：E_n = −E₁/n²', 'fg-label fg-small', { dy: 12 });
    G.text([0.05, E1 * 0.4], 'この式は水素原子のもの。', 'fg-label fg-small', { dy: 28 });
    G.text([0.05, E1 * 0.4], 'ほかの原子の準位には、そのまま使えない', 'fg-label fg-small', { dy: 44 });
    // 準位（名前が重なる準位は名前を省く。遷移にかかわる準位は必ず名前を出す）
    // E > 0 は連続状態（束縛されていない電子）。n = ∞ はその下端で、準位（束縛状態）ではない
    G.raw(`<rect class="fg-continuum" data-phys="continuum" x="${fr.X(1.6)}" y="${fr.Y(E1 * 0.13)}" width="${fr.X(7.4) - fr.X(1.6)}" height="${fr.Y(0) - fr.Y(E1 * 0.13)}"/>`);
    G.text([4.5, E1 * 0.065], '連続状態（電子は原子から離れている）', 'fg-label fg-small', { anchor: 'middle', dy: 4 });
    const named = new Set([0, t.ni, t.nf]);   // n = ∞ と遷移にかかわる準位は必ず名前を出す
    const ys = [];
    for (const l of L) G.line([1.6, l.E], [7.4, l.E], l.inf ? 'fg-ref fg-level' : 'fg-level', { 'data-phys': `level${l.n}`, 'data-E': l.E });
    for (const l of [...L.filter(l => named.has(l.n)), ...L.filter(l => !named.has(l.n))]) {
      const y = fr.Y(l.E);
      if (!named.has(l.n) && ys.some(v => Math.abs(v - y) < 13)) continue;
      G.text([1.5, l.E], l.inf ? 'n = ∞' : `n = ${l.n}`, 'fg-label fg-small', { anchor: 'end', dy: 4 });
      G.text([7.5, l.E], l.inf ? 'E = 0' : `${num(l.E)} eV`, 'fg-label fg-small', { dy: 4 });
      ys.push(y);
    }
    const arrows = [];
    const facts = { levels: L, t, E1, nmax, photon: null, ion: null };
    const X = 4.2;
    if (t.kind !== 'none') {
      const akind = t.type === 'ionization' ? 'ionization' : t.kind;   // イオン化はふつうの準位の間の吸収と区別する
      const a = { phys: 'transition', kind: akind, from: [X, t.Ei], vec: [0, t.Ef - t.Ei], value: t.dE };
      arrows.push(a);
      G.arrow(a.from, a.vec, `fg-arrow fg-${akind}`, { phys: a.phys, kind: a.kind, value: a.value });
      if (photon) {
        // 光子の波線：放出は矢印の中ほどから右へ出ていく、吸収は左から矢印へ入ってくる
        const ym = (t.Ei + t.Ef) / 2;
        const [x0, x1] = t.kind === 'emission' ? [X + 0.25, X + 2.7] : [X - 2.7, X - 0.25];
        const pts = [];
        const gap = Math.abs(fr.Y(t.Ei) - fr.Y(t.Ef));
        const amp = Math.max(2.5, Math.min(7, gap / 4)) / fr.ky;   // 準位の線と重ならない振幅
        for (let i = 0; i <= 60; i++) { const x = x0 + (x1 - 0.35 - x0) * i / 60; pts.push([x, ym + amp * Math.sin(i / 60 * 6 * Math.PI)]); }
        G.path(pts, 'fg-photon', { 'data-phys': 'photon', 'data-dir': t.kind === 'emission' ? 'out' : 'in', 'data-E': t.Eph });
        const pa = { phys: 'photonDir', kind: 'photon', from: [x1 - 0.45, ym], vec: [0.45, 0], value: t.Eph };
        arrows.push(pa);
        G.arrow(pa.from, pa.vec, 'fg-arrow fg-photon-dir', { phys: pa.phys, kind: pa.kind, value: pa.value });
        facts.photon = { dir: t.kind === 'emission' ? 'out' : 'in', x0, x1, y: ym, E: t.Eph, nu: t.nu, lam: t.lam };
        // 光子の値は n = 1 と n = 2 の間の空いたところに（準位の線・矢印と重ねない）
        const head = t.type === 'ionization' ? `イオン化に必要な最小の光子 ${num(t.Eph)} eV` : `光子 ${num(t.Eph)} eV（${t.kind === 'emission' ? '放出' : '吸収'}）`;
        G.text([X + 0.45, -E1 * 0.36], head, 'fg-label fg-small', { dy: 4 });
        G.text([X + 0.45, -E1 * 0.36], `振動数 ${nuText(t.nu)}`, 'fg-label fg-small', { dy: 20 });
        G.text([X + 0.45, -E1 * 0.36], `波長 ${nm(t.lam)}（モデルの値）`, 'fg-label fg-small', { dy: 36 });
        if (t.type === 'ionization') G.text([X + 0.45, -E1 * 0.36], '（離れた電子の運動エネルギーが 0 の場合）', 'fg-label fg-small', { dy: 52 });
      }
    }
    if (ionization) {
      const Ei = energy(p, t.ni);
      const a = { phys: 'ionization', kind: 'dim', from: [8.9, Ei], vec: [0, -Ei], value: -Ei };
      arrows.push(a);
      G.arrow(a.from, a.vec, 'fg-arrow fg-dim', { phys: a.phys, kind: a.kind, value: a.value });
      G.text([8.9, Ei + (0 - Ei) * 0.12], `イオン化 ${num(-Ei)} eV`, 'fg-label fg-small', { anchor: 'end', dx: -4 });   // 矢印の根もと近く（光子の値と重ねない）
      facts.ion = { from: Ei, value: -Ei };
    }
    G.text([0.05, -E1 * 1.12], '縦軸はエネルギーに比例（横の位置は模式）', 'fg-label fg-small', { dy: -2 });
    return { f: fr, svg: G.svg(), facts: { ...facts, arrows } };
  },
  check(scene, out) {
    const errs = [];
    const F = out.facts, p = scene.p, t = F.t;
    const tol = (x) => 1e-9 * Math.max(1, Math.abs(x));
    // 準位：状態のデータと一致、順序、n = ∞ で 0、水素の式、間隔
    const ref = levelsOf(p, F.nmax);
    if (F.levels.length !== ref.length || F.levels.some((l, i) => l.n !== ref[i].n || !close(l.E, ref[i].E, tol(l.E)))) errs.push('描いた準位の値が、エネルギー状態のデータと違います');
    const fin = F.levels.filter(l => !l.inf);
    for (let i = 1; i < fin.length; i++) if (!(fin[i].E > fin[i - 1].E)) { errs.push('準位が n とともに高くなっていません'); break; }
    for (let i = 2; i < fin.length; i++) if (!(fin[i].E - fin[i - 1].E < fin[i - 1].E - fin[i - 2].E)) { errs.push('準位の間隔が上ほど狭くなっていません'); break; }
    for (const l of fin) if (!close(l.E, -p.E1 / (l.n * l.n), tol(l.E))) { errs.push(`n = ${l.n} の準位 ${l.E} eV が −E₁/n² と違います`); break; }
    const inf = F.levels.find(l => l.inf);
    if (!inf || inf.E !== 0) errs.push('n = ∞ の準位（E = 0）がありません');
    if (!out.svg.includes('data-phys="continuum"')) errs.push('E > 0 の連続状態が描かれていません（n = ∞ は束縛状態の上端）');
    const drawnE = (n) => { const m = out.svg.match(new RegExp(`data-phys="level${n}" data-E="([^"]+)"`)); return m ? +m[1] : null; };
    for (const l of F.levels) { const d = drawnE(l.n); if (d == null || !close(d, l.E, tol(l.E))) { errs.push(`描いた n = ${l.n || '∞'} の線が準位の値と違います`); break; } }
    // 遷移：存在する準位どうし
    const has = (n) => F.levels.some(l => l.n === n);
    if (!has(t.ni) || !has(t.nf)) errs.push(`遷移 n = ${t.ni} → ${t.nf || '∞'} の準位が図にありません（存在しない準位への遷移）`);
    const Ei = has(t.ni) ? F.levels.find(l => l.n === t.ni).E : NaN, Ef = has(t.nf) ? F.levels.find(l => l.n === t.nf).E : NaN;
    if (!close(t.Ei, Ei, tol(Ei)) || !close(t.Ef, Ef, tol(Ef)) || !close(t.dE, Ef - Ei, tol(Ef - Ei))) errs.push('遷移のエネルギー差 ΔE が、準位の差 E_あと − E_はじめ と違います');
    const kind = t.dE > 0 ? 'absorption' : t.dE < 0 ? 'emission' : 'none';
    if (t.kind !== kind) errs.push(`ΔE = ${t.dE} eV なのに「${t.kind === 'emission' ? '放出' : t.kind === 'absorption' ? '吸収' : 'なし'}」になっています（ΔE > 0 は吸収・< 0 は放出）`);
    const a = F.arrows.find(x => x.phys === 'transition');
    if (kind === 'none') { if (a || F.photon) errs.push('遷移が無いのに矢印・光子が描かれています'); }
    else if (!a) errs.push('遷移の矢印がありません');
    else {
      if (!close(a.from[1], Ei, tol(Ei)) || !close(a.from[1] + a.vec[1], Ef, tol(Ef))) errs.push('遷移の矢印が、はじめの準位から始まり、あとの準位で終わっていません');
      if (Math.abs(a.vec[0]) > 1e-12) errs.push('遷移の矢印が縦（エネルギーの向き）になっていません');
      if (Math.sign(a.vec[1]) !== (kind === 'absorption' ? 1 : -1)) errs.push('遷移の矢印の向きが吸収（上向き）・放出（下向き）と合いません');
      if (a.kind !== (t.nf === 0 ? 'ionization' : kind)) errs.push('遷移の矢印の種類が吸収・放出・イオン化と合いません（n = ∞ への遷移はイオン化として区別する）');
      if ((t.type === 'ionization') !== (t.nf === 0)) errs.push('n = ∞ への遷移だけをイオン化とします');
    }
    // 光子
    if (F.photon) {
      const ph = F.photon;
      if (ph.dir !== (kind === 'emission' ? 'out' : 'in')) errs.push('光子の向きが、放出（出ていく）・吸収（入ってくる）と合いません');
      const pd = F.arrows.find(x => x.phys === 'photonDir');
      if (a && pd) {
        if (ph.dir === 'out' && !(pd.from[0] > a.from[0])) errs.push('放出の光子が遷移の矢印から出ていく向きになっていません');
        if (ph.dir === 'in' && !(pd.from[0] + pd.vec[0] < a.from[0])) errs.push('吸収の光子が遷移の矢印へ入ってくる向きになっていません');
      }
      const dPh = out.svg.match(/data-phys="photon" data-dir="(in|out)" data-E="([^"]+)"/);
      if (!dPh || dPh[1] !== ph.dir || !close(+dPh[2], ph.E, tol(ph.E))) errs.push('描いた光子（向き・エネルギー）が事実と違います');
      if (!close(ph.E, Math.abs(t.dE), tol(ph.E))) errs.push(`光子のエネルギー ${ph.E} eV が準位の差 |ΔE| = ${Math.abs(t.dE)} eV と違います`);
      const h = p.h * 1e-34, c = p.c * 1e8, e = p.e * 1e-19;
      if (!close(ph.nu, ph.E * e / h, 1e-9 * ph.nu)) errs.push('振動数が E = hν と合いません');
      if (!close(ph.lam, h * c / (ph.E * e), 1e-9 * ph.lam)) errs.push('波長が λ = hc/E と合いません');
      if (!close(ph.nu * ph.lam, c, 1e-9 * c)) errs.push('振動数 × 波長 が光の速さ c と違います');
    } else if (kind !== 'none' && out.svg.includes('data-phys="photon"')) errs.push('光子の事実が無いのに光子が描かれています');
    if (F.ion) {
      const E = energy(p, t.ni);
      if (!close(F.ion.from, E, tol(E)) || !close(F.ion.value, 0 - E, tol(E))) errs.push('イオン化のエネルギーが 0 − E_n と違います');
    }
    checkArrowsDrawn(out, errs);
    return errs;
  },
};
