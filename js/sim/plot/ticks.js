// 目盛り：1・2・5 × 10ⁿ の間隔（timeplot.js と svgplot.js で共通。DOM を使わない）
export const FILE_VERSION = '0.7.2';
export function ticks(lo, hi, n = 4) {
  const span = hi - lo; if (!(span > 0)) return [lo];
  const raw = span / n, e = Math.floor(Math.log10(raw)), b = raw / 10 ** e;
  const step = (b < 1.5 ? 1 : b < 3.5 ? 2 : b < 7.5 ? 5 : 10) * 10 ** e;
  const out = [];
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9 * step; v += step) out.push(+v.toPrecision(12));
  return out;
}
