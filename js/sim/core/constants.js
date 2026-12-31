// 物理定数の一元管理（v0.7.3）。値は CODATA 2018（SI の定義値）
//   モデルの既定値（登録簿の default）は、ここの値を有効数字4けたに丸めたものにする（tests/levels.test.mjs が確かめる）
//   区別：
//     - この表の値 … アプリ共通の物理定数
//     - 問題が指定する定数 … 登録簿で constant: true のパラメータ。問題の preset でだけ上書きする（matches の source = constant）
//     - 例の値 … 問題文が文字式のときに図のために選んだ値（matches の source = example、図に「数値は例」）
//   既存の光電効果のモデル（atomic/photoelectric.js）は h = 6.63×10⁻³⁴・e = 1.60×10⁻¹⁹ をモデルの既定値として使う（変えていない）
export const FILE_VERSION = '0.7.3';
export const PHYS = Object.freeze({
  h: 6.62607015e-34,     // プランク定数 [J·s]（定義値）
  c: 2.99792458e8,       // 真空中の光の速さ [m/s]（定義値）
  e: 1.602176634e-19,    // 電気素量 [C]（定義値）
  me: 9.1093837015e-31,  // 電子の質量 [kg]
  R: 8.314462618,        // 気体定数 [J/(mol·K)]（N_A k の定義値）
});
