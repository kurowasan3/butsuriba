// 物理の単位：文字列 → 次元（SI の基本単位の指数）と倍率（v0.7.1）
//   次元の並び：[m, kg, s, A, K, mol, 角度]。角度（rad・°）は無次元だが、rad/s と Hz（1/s）を区別するため別の軸にする。
//   「倍・回・個・本・枚・通り」は無次元の数。℃ は K と目盛りの原点が違うので、℃ どうしだけを比べる（換算しない）。
//   画面・保存を知らない純粋な関数だけ（採点 js/grading.js とテストから使う）
export const FILE_VERSION = '0.10.0';

const D = (m = 0, kg = 0, s = 0, A = 0, K = 0, mol = 0, ang = 0) => [m, kg, s, A, K, mol, ang];
const ONE = D();
// 基本の単位（接頭語なし）：[次元, 倍率]
const BASE = {
  m: [D(1), 1], g: [D(0, 1), 1e-3], s: [D(0, 0, 1), 1], A: [D(0, 0, 0, 1), 1], K: [D(0, 0, 0, 0, 1), 1], mol: [D(0, 0, 0, 0, 0, 1), 1],
  N: [D(1, 1, -2), 1], J: [D(2, 1, -2), 1], W: [D(2, 1, -3), 1], Pa: [D(-1, 1, -2), 1], Hz: [D(0, 0, -1), 1],
  C: [D(0, 0, 1, 1), 1], V: [D(2, 1, -3, -1), 1], 'Ω': [D(2, 1, -3, -2), 1], F: [D(-2, -1, 4, 2), 1], T: [D(0, 1, -2, -1), 1],
  Wb: [D(2, 1, -2, -1), 1], H: [D(2, 1, -2, -2), 1], S: [D(-2, -1, 3, 2), 1],
  eV: [D(2, 1, -2), 1.602176634e-19], L: [D(3), 1e-3], rad: [D(0, 0, 0, 0, 0, 0, 1), 1], Wh: [D(2, 1, -2), 3600],
};
// 接頭語を付けない単位（接頭語と読み違えやすいもの・慣用）
const FIXED = {
  min: [D(0, 0, 1), 60], h: [D(0, 0, 1), 3600], '°': [D(0, 0, 0, 0, 0, 0, 1), Math.PI / 180], deg: [D(0, 0, 0, 0, 0, 0, 1), Math.PI / 180],
  atm: [D(-1, 1, -2), 101325], u: [D(0, 1), 1.66053906660e-27],
  '倍': [ONE, 1], '回': [ONE, 1], '個': [ONE, 1], '本': [ONE, 1], '枚': [ONE, 1], '通り': [ONE, 1], '%': [ONE, 0.01],
};
const PREFIX = { G: 1e9, M: 1e6, k: 1e3, h: 1e2, c: 1e-2, m: 1e-3, 'μ': 1e-6, u: 1e-6, n: 1e-9, p: 1e-12 };
const CELSIUS = /^(℃|°C)$/;

function symbol(sym) {
  if (FIXED[sym]) return FIXED[sym];
  if (BASE[sym]) return BASE[sym];
  // 接頭語＋基本の単位（km・mA・μF・kΩ・MeV・nm）。1文字目が接頭語、残りが基本の単位
  for (const [p, f] of Object.entries(PREFIX)) {
    if (sym.startsWith(p) && sym.length > p.length) {
      const b = BASE[sym.slice(p.length)];
      if (b) return [b[0], b[1] * f];
    }
  }
  return null;
}

// 上付きの数字をまとめて指数に直す：10³ → 10^3、10⁻⁶ → 10^-6。NFKC にかけると 10³ が 103 になるので、必ずその前に使う
const SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹';
export const superToCaret = (s) => String(s).replace(/([⁺⁻]?)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)/g,
  (_, sign, ds) => '^' + (sign === '⁻' ? '-' : '') + [...ds].map(d => SUP.indexOf(d)).join(''));

// "kg·m/s^2"・"J/(kg·K)"・"m³"・"N m"・"m s^-1" を読む。読めなければ null
export function parseUnit(src) {
  if (src == null) return null;
  let s = superToCaret(src).trim().normalize('NFKC');
  if (!s) return null;
  if (s.startsWith('/')) s = '1' + s;               // "/s"・"/(m·s)"：分子の 1 を省いた書き方（v0.7.1 では読めなかった：E4）
  if (CELSIUS.test(s.replace(/\s/g, ''))) return { dim: D(0, 0, 0, 0, 1), k: 1, celsius: true, src: s };
  s = s.replace(/[·•⋅∙*]/g, '·').replace(/\s+/g, '·').replace(/·+/g, '·')
    .replace(/μ/g, 'μ').replace(/Ω/g, 'Ω');
  // 字句：単位記号・数（指数）・記号
  const toks = [];
  for (let i = 0; i < s.length;) {
    const c = s[i];
    if ('·/()^'.includes(c)) { toks.push(c); i++; continue; }
    if (c === '-' && !/\d/.test(s[i + 1] || '')) return null;         // "m-"：数のない負号は読めない
    if (c === '-' || /\d/.test(c)) { let j = i + 1; while (j < s.length && /\d/.test(s[j])) j++; toks.push(Number(s.slice(i, j))); i = j; continue; }
    let j = i;
    while (j < s.length && !'·/()^-0123456789'.includes(s[j])) j++;
    if (j === i) return null;
    toks.push({ sym: s.slice(i, j) }); i = j;
  }
  let p = 0;
  const peek = () => toks[p];
  function atom() {
    const t = toks[p++];
    if (t === '(') { const r = expr(); if (toks[p++] !== ')') throw 0; return r; }
    if (t && typeof t === 'object') { const u = symbol(t.sym); if (!u) throw 0; return { dim: u[0].slice(), k: u[1] }; }
    if (t === 1) return { dim: ONE.slice(), k: 1 };            // 1/s の 1
    throw 0;
  }
  function power() {
    const a = atom();
    if (peek() === '^') { p++; const n = toks[p++]; if (typeof n !== 'number' || !Number.isInteger(n)) throw 0; return { dim: a.dim.map(x => x * n), k: a.k ** n }; }
    if (typeof peek() === 'number' && peek() !== 1) { const n = toks[p++]; return { dim: a.dim.map(x => x * n), k: a.k ** n }; }   // m2 = m²
    return a;
  }
  function expr() {
    let r = power();
    while (p < toks.length && (peek() === '·' || peek() === '/')) {
      const op = toks[p++], b = power();
      r = op === '·' ? { dim: r.dim.map((x, i) => x + b.dim[i]), k: r.k * b.k } : { dim: r.dim.map((x, i) => x - b.dim[i]), k: r.k / b.k };
    }
    return r;
  }
  try {
    const r = expr();
    if (p !== toks.length || !r.dim.every(Number.isFinite) || !Number.isFinite(r.k) || r.k === 0) return null;
    return { ...r, src: String(src).trim() };
  } catch { return null; }
}

export const sameDim = (a, b) => !!a && !!b && a.dim.every((x, i) => x === b.dim[i]);
export const isDimensionless = (u) => !!u && u.dim.slice(0, 6).every(x => x === 0);

// value（from の単位）を to の単位の値に直す。次元が違えば null。℃ は ℃ どうしだけ
export function convert(value, from, to) {
  if (!from || !to || !sameDim(from, to)) return null;
  if (!!from.celsius !== !!to.celsius) return null;
  return value * from.k / to.k;
}

// 次元の説明（「速さ」など、よく使うものだけ。表示用）
const NAMES = [
  [D(1), '長さ'], [D(0, 1), '質量'], [D(0, 0, 1), '時間'], [D(1, 0, -1), '速さ'], [D(1, 0, -2), '加速度'], [D(1, 1, -2), '力'],
  [D(2, 1, -2), 'エネルギー'], [D(2, 1, -3), '仕事率'], [D(-1, 1, -2), '圧力'], [D(0, 0, -1), '振動数'], [D(0, 0, 1, 1), '電気量'],
  [D(2, 1, -3, -1), '電圧'], [D(0, 0, 0, 1), '電流'], [D(2, 1, -3, -2), '抵抗'], [D(-2, -1, 4, 2), '電気容量'], [D(0, 1, -2, -1), '磁束密度'],
  [D(1, 1, -1), '運動量'], [D(0, 0, -1, 0, 0, 0, 1), '角速度'], [D(1, 1, -3, -1), '電場'], [D(0, 0, 0, 0, 1), '温度'], [D(0, 0, 0, 0, 0, 0, 1), '角度'],
];
export function dimName(u) {
  if (!u) return '';
  if (isDimensionless(u) && !u.dim[6]) return '無次元';
  const hit = NAMES.find(([d]) => d.every((x, i) => x === u.dim[i]));
  return hit ? hit[1] : '';
}
