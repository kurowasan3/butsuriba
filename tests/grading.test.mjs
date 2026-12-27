// 採点エンジン（js/grading.js）・単位（js/units.js）・入力の正規化（js/parser.js）のテスト（v0.7.1）
// 期待値は手計算・定義から書いたもので、採点の関数から作っていない（例：72 km/h = 72000 m / 3600 s = 20 m/s）
import { gradeField, sigDigits, roundSig, splitUserUnit, sigHintOf, matchWrong } from '../js/grading.js';
import { parseUnit, convert, dimName } from '../js/units.js';
import { parseSpec } from '../js/answer.js';
import { parse, compile, normalizeInput } from '../js/parser.js';
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };
const F = (g) => parseSpec('(1) ' + g).parts[0].fields[0];
const G = (g, text, ctx) => gradeField(F(g), { mode: 'plain', text }, ctx);
const V = (g, text, ctx) => G(g, text, ctx).verdict;
const near = (a, b, r = 1e-12) => Math.abs(a - b) <= r * Math.max(Math.abs(a), Math.abs(b));

// ---- 単位：次元と換算（期待値は定義から）
ok(near(convert(72, parseUnit('km/h'), parseUnit('m/s')), 20), '72 km/h = 20 m/s');
ok(near(convert(1, parseUnit('MeV'), parseUnit('J')), 1.602176634e-13), '1 MeV = 1.602176634×10^-13 J（e の定義値）');
ok(near(convert(1, parseUnit('kWh'), parseUnit('J')), 3.6e6), '1 kWh = 3.6×10^6 J');
ok(near(convert(250, parseUnit('mA'), parseUnit('A')), 0.25), '250 mA = 0.25 A');
ok(near(convert(4.7, parseUnit('μF'), parseUnit('F')), 4.7e-6), '4.7 μF = 4.7×10^-6 F');
ok(near(convert(1, parseUnit('N/C'), parseUnit('V/m')), 1), 'N/C と V/m は同じ');
ok(near(convert(1, parseUnit('kg·m/s'), parseUnit('N·s')), 1), 'kg·m/s と N·s は同じ（運動量）');
ok(near(convert(1, parseUnit('J/(kg·K)'), parseUnit('m^2/(s^2·K)')), 1), '比熱の単位 J/(kg·K) = m²/(s²·K)');
ok(near(convert(180, parseUnit('°'), parseUnit('rad')), Math.PI), '180° = π rad');
ok(near(convert(500, parseUnit('nm'), parseUnit('m')), 5e-7), '500 nm = 5×10^-7 m');
ok(near(convert(1, parseUnit('m s^-1'), parseUnit('m/s')), 1) && near(convert(2, parseUnit('m²'), parseUnit('cm^2')), 2e4), 'm s^-1・m²（上付き）を読む');
ok(convert(1, parseUnit('J'), parseUnit('W')) === null, 'J と W は次元が違う（換算しない）');
ok(convert(1, parseUnit('Hz'), parseUnit('rad/s')) === null, 'Hz と rad/s は区別する（2π の違い）');
ok(convert(5, parseUnit('℃'), parseUnit('K')) === null, '℃ と K は換算しない（原点が違う）');
ok(parseUnit('xyz') === null && parseUnit('m/') === null, '読めない単位は null');
ok(dimName(parseUnit('kg·m/s^2')) === '力' && dimName(parseUnit('V/m')) === '電場', '次元の名前');

// ---- 有効数字の桁数（書き方から）
ok(sigDigits('2.4') === 2 && sigDigits('0.050') === 2 && sigDigits('6.24*10^(-11)') === 3 && sigDigits('1.2e3') === 2, '有効数字の桁数');
ok(sigDigits('120') === null && sigDigits('120', { integers: true }) === 2 && sigDigits('3') === null, '整数は「有効数字」の指定があるときだけ');
ok(roundSig(2.4495, 2) === 2.4 && roundSig(0.012345, 3) === 0.0123 && roundSig(-9.87, 2) === -9.9, '丸め');

// ---- 数値の採点
ok(V('20 [m/s]', '20') === 'correct', '単位を書かなければ答えの単位');
ok(V('20 [m/s]', '72 km/h') === 'correct', '72 km/h → 20 m/s で正解');
ok(V('20 [m/s]', '72 [km/h]') === 'correct', '括弧の単位でも換算');
ok(V('20 [m/s]', '20 m/s') === 'correct' && V('20 [m/s]', '20[m/s]') === 'correct', '同じ単位');
ok(V('0.25 [A]', '250 mA') === 'correct', '250 mA = 0.25 A');
ok(V('60 [W]', '60 J') === 'unit', 'W の答えに J：単位の誤り');
ok(V('2.0 [m]', '2.0 s') === 'unit', '長さに時間の単位：単位の誤り');
ok(G('20 [m/s]', '20 [abc]').verdict === 'format' && G('20 [m/s]', '20 [abc]').syntax === true, '括弧の中が読めない単位：書き方の誤り（試行に数えない）');
ok(V('3 [倍]', '3') === 'correct' && V('3 [倍]', '3 m') === 'unit', '無次元の答えに長さの単位');
// 有効数字（答え 2.4 は 2.4495 を2桁に丸めたもの、と想定）
ok(V('2.4 [m]', '2.4') === 'correct', '丸めた値どおり');
ok(V('2.4 [m]', '2.43') === 'correct', '2.43 を2桁に丸めると 2.4');
ok(V('2.4 [m]', '2.44') === 'correct', '2.44 → 2.4');
ok(V('2.4 [m]', '2.45') === 'unknown', '2.45 は丸めると 2.5 だが、正しい値 2.4495 の近く：判定不能（誤りと断定しない）');
ok(V('2.4 [m]', '2.8') === 'wrong', '最後の桁の1より離れている：不正解');
ok(V('2.4 [m]', '2') === 'sigfig', '2.4 を1桁で 2：有効数字が足りない');
ok(V('6.24*10^(-11) [J]', '6.24e-11') === 'correct', '指数表記 6.24e-11');
ok(V('6.24*10^(-11) [J]', '6.24×10^-11') === 'correct', '6.24×10^-11');
ok(V('6.24*10^(-11) [J]', '6.2e-11') === 'sigfig', '6.2×10^-11：桁が足りない');
ok(V('6.24*10^(-11) [J]', '3.12e-11') === 'wrong', '半分の値は不正解（v0.6 で直した許容誤差）');
ok(V('6.24*10^(-11) [J]', '0') === 'wrong', '0 は不正解');
ok(V('1.5 [V]', '-1.5') === 'sign', '符号だけ逆：符号の誤り');
ok(V('-3.0 [m/s]', '3.0') === 'sign', '負の答えに正の値：符号の誤り');
ok(V('0.30 [m]', '30') === 'wrong' && G('0.30 [m]', '30').hint === 'scale', 'm の答えに cm の値：不正解（桁のずれはヒントとして添えるだけ）');
ok(V('120 [N]', '124') === 'wrong', '整数の答えは「有効数字」の指定が無ければ丸めない');
ok(V('120 [N]', '124', { sigHint: 2 }) === 'correct', '「有効数字2桁」の指定があれば 124 → 120');
ok(V('120 [N]', '124', { sigHint: true }) === 'wrong', '桁数のわからない指定では整数を丸めない');
ok(V('10 [A]', '5', { sigHint: 2 }) === 'wrong', '10 A を2桁とみると 5 A は不正解');
ok(sigHintOf('有効数字2桁で答えよ') === 2 && sigHintOf('有効数字２桁') === 2 && sigHintOf('有効数字2桁…有効数字3桁') === true && sigHintOf('数値で') === false, '問題文の有効数字の指定');
ok(V('14', '14') === 'correct' && V('14', '14.2') === 'wrong', '個数などの整数');
ok(V('0.1 [A]', '0.05') === 'wrong' && V('0.1 [A]', '0.12') === 'wrong', '1桁の小数（ちょうどの値かもしれない）は、指定がなければ丸めない');
ok(V('0.1 [A]', '0.12', { sigHint: true }) === 'unknown', '1桁の答えは丸めて正解にしない（±15% を認めてしまう）。近ければ判定不能');
// 独立レビューで見つかったもの（v0.7.1）
ok(V('2*m*g [N]', '2mg [J]') === 'unit' && V('2*m*g [N]', '2mg [N]') === 'correct' && V('2*m*g [N]', '2000 m g [mN]') === 'unknown', '文字式でも単位の次元を比べる・倍率の違う単位は判定不能');
ok(V('3*10^8 [m/s]', '2.6e8') === 'unknown' && V('3*10^8 [m/s]', '3.4*10^8') === 'unknown' && V('3*10^8 [m/s]', '1.5e8') === 'wrong', '1桁の答え：近い値は判定不能、遠い値は不正解（正解にはしない）');
ok(V('3*10^4', '3.4*10^4', { sigHint: 2 }) === 'wrong' && V('3*10^4', '3.0*10^4', { sigHint: 2 }) === 'correct', '問題文の桁数の指定は、答えの書き方より優先');
ok(V('0.9', '0.86', { sigHint: 2 }) === 'wrong', '「有効数字2桁」なら 0.9 は 0.90 として比べる');
ok(V('2.0 [m/s]', '2.0m/s') === 'correct' && V('5.0 [N·m]', '5.0 N m') === 'correct' && V('20 [m/s]', '20 m s^-1') === 'correct' && V('2.0 [m]', '2\\,\\mathrm{m}') === 'correct', '空白のない単位・空白区切り・負の指数・LaTeX の単位');
ok(V('5.0 [N·m]', '5.0 Nm') === 'unknown' && V('1.6*10^(-19) [C]', '1.6e-19 C') === 'correct', '読めない単位は判定不能（誤りにしない）');
ok(V('0', 'λ') === 'wrong', '単位でも定数でもない文字は不正解');
ok(V('30 [°]', '0.52 rad') === 'correct' && V('30 [°]', '0.70 rad') === 'wrong', '換算した値：30°（ちょうどの値）を 0.52 rad と2桁で書けば正解（E2 の規則。v0.7.1 では判定不能）');
ok(V('50 [%]', '0.5') === 'unknown' && V('9.8 [m/s^2]', '2 g') === 'unknown' && G('2.0 [m]', '2.0 [m-]').verdict === 'format', '% を割合で書いた・g（グラムか重力加速度か）・壊れた単位');
// 記号の答え
ok(V('sqrt(2*g*h)', '√(2gh)') === 'correct', '同じ式');
ok(V('sqrt(2*g*h)', '-√(2gh)') === 'sign', '記号の答えの符号の誤り');
ok(V('m*v^2/r', '\\frac{mv^2}{r}') === 'correct', 'LaTeX の分数');
ok(V('m*v^2/r', '\\dfrac{m v^{2}}{r}') === 'correct', 'LaTeX の \\dfrac と ^{}');
ok(V('2*pi*sqrt(l/g)', '2\\pi\\sqrt{\\frac{l}{g}}') === 'correct', 'LaTeX の \\pi・\\sqrt・入れ子の \\frac');
ok(V('m*v^2/r', 'mv^2/R') === 'wrong', '答えで使わない文字は不正解');
ok(V('2 g', '2 g') === 'correct', '記号の答えの g は単位として外さない');
ok(G('m*v^2/r', '').verdict === 'format', '空は書き方の誤り');
ok(G('m*v^2/r', '(m v^2').verdict === 'format', '括弧が閉じていない：書き方の誤り');
// 判定できない（同値性を確かめられない：答えが実数にならない範囲）
ok(G('sqrt(-x^2-1)', 'sqrt(-x^2-1)').verdict === 'unknown', '値を確かめられない式は判定不能（自己採点に回す）');
ok(G('sqrt(-x^2-1)', 'sqrt(-x^2-1)').ok === null, '判定不能は ok: null（誤りに数えない）');
// プライム・全角・上付き
ok(compile(parse("μ'mg"))({ 'μ′': 0.5, m: 2, g: 10 }) === 10, "μ' を文字として読む");
ok(compile(parse('μ′mg'))({ 'μ′': 0.5, m: 2, g: 10 }) === 10, 'μ′（全角のプライム）');
ok(V("μ'*m*g", 'μ′mg') === 'correct', 'プライムつきの答え');
ok(compile(parse('３．０×１０^８'))({}) === 3e8, '全角の数字と ×');
ok(compile(parse('x²'))({ x: 3 }) === 9 && normalizeInput('x³') === 'x^3', '上付きの ² ³');
ok(compile(parse('2e^2'))({}) === 2 * Math.E ** 2, 'e^2 はネイピア数');
ok(compile(parse('6.6e-34'))({}) === 6.6e-34 && compile(parse('1.2E3'))({}) === 1200, '指数表記');
// 単位の切り分け
ok(V('6.6*10^(-34) [J·s]', '6.6e-34 J s') === 'correct' && V('20 [m/s]', '２０ ｍ／ｓ') === 'correct', '空白で区切った単位・全角の単位');
ok(JSON.stringify(splitUserUnit('3.0×10^8 m/s')) === JSON.stringify({ body: '3.0×10^8', unit: 'm/s', bracket: false }), '数と単位を分ける');
ok(splitUserUnit('mv^2/r').unit === null, '式だけなら単位なし');
// 選択式・場合分け・組は今までどおり
ok(V('{1, 2}', '2, 1') === 'correct' && V('(1, 2)', '(2, 1)') === 'wrong', '組（順不同・順序あり）');
ok(gradeField(F('証明'), { mode: 'plain', text: '' }).verdict === 'self', '自己採点の欄');

// ---- AI事前点検（2026-12-12）で見つかった採点の誤りの回帰テスト（期待値は手計算）
// E1：単位を換算した正しい値が「判定不能」になった（換算の判定が有効数字の丸めより先だった）
ok(V('4.0*10^(-19) [J]', '2.50 eV') === 'correct', 'E1：4.0×10^-19 J の答えに 2.50 eV（=4.005×10^-19 J）は正解');
ok(V('2.5 [eV]', '4.0e-19 J') === 'correct', 'E1：2.5 eV の答えに 4.0×10^-19 J（=2.497 eV）は正解');
ok(V('1.55*10^3 [eV]', '2.48e-16 J') === 'correct', 'E1：1.55×10^3 eV の答えに 2.48×10^-16 J（=1.548×10^3 eV）は正解');
ok(V('4.0*10^(-19) [J]', '4.0e-19 W') === 'unit', 'E1：次元の違う単位は正解にしない');
ok(V('4.0*10^(-19) [J]', '3.0 eV') === 'wrong', 'E1：換算しても違う値は不正解');
ok(V('30 [°]', '0.52 rad') === 'correct' && V('30 [°]', '0.5 rad') === 'unknown' && V('2.0 [h]', '7.2e3 s') === 'correct', 'E1：30° に 0.52 rad は正解・1桁の 0.5 rad は判定不能（誤りと断定しない）、2.0 h に 7.2×10^3 s は正解');
// E2：ちょうどの値（√5・100√10・1000/π・π/10・2/3・1/√3）に、2桁以上の近似値は正解
ok(V('sqrt(5) [A]', '2.2') === 'correct' && V('sqrt(5) [A]', '2.24') === 'correct' && V('sqrt(5) [A]', '2.2 A') === 'correct', 'E2：√5 A に 2.2・2.24・2.2 A');
ok(V('100sqrt(10) [rad/s]', '3.2×10^2') === 'correct' && V('500sqrt(2) [rad/s]', '7.07e2') === 'correct', 'E2：100√10・500√2 rad/s に 3.2×10^2・7.07×10^2');
ok(V('1000/π [Ω]', '3.2e2') === 'correct' && V('π/10 [A]', '0.31') === 'correct' && V('π/10 [A]', '314 mA') === 'unknown', 'E2：1000/π Ω に 3.2×10^2、π/10 A に 0.31（314 mA は整数で桁があいまいなので判定不能）');
ok(V('π/10 [A]', '314.2 mA') === 'correct', 'E2：π/10 A に 314.2 mA（生徒の単位のまま丸めて比べる）');
ok(V('(2/3)倍', '0.67') === 'correct' && V('1/sqrt(3)', '0.577') === 'correct', 'E2：2/3 に 0.67、1/√3 に 0.577');
ok(V('sqrt(5) [A]', '2') === 'wrong' && V('sqrt(5) [A]', '2.3') === 'wrong' && V('sqrt(5) [A]', '2.25') === 'wrong', 'E2：1桁の近似（2）・丸めの合わない値（2.3・2.25）は不正解（一律の許容誤差は設けない）');
ok(V('1/sqrt(3)', '0.58', { sigHint: 3 }) === 'sigfig' && V('1/sqrt(3)', '0.577', { sigHint: 3 }) === 'correct', 'E2：問題文が3桁を求めれば、2桁の近似は有効数字の誤り');
ok(V('-sqrt(5) [A]', '2.2') === 'sign', 'E2：近似値でも符号だけ違えば符号の誤り');
ok(V('125 [Hz]', '1.3×10^2') === 'correct' && V('125 [Hz]', '1.25e2') === 'correct' && V('125 [Hz]', '125') === 'correct', 'E2：整数の答え 125 Hz に 1.3×10^2・1.25×10^2・125');
ok(V('125 [Hz]', '130') === 'wrong' && V('125 [Hz]', '1.2×10^2') === 'wrong', 'E2：桁のあいまいな整数（130）・丸めの合わない値は不正解');
ok(V('196 [W]', '2.0×10^2') === 'correct' && V('245 [W]', '2.5e2') === 'correct' && V('196 [W]', '2e2') === 'wrong', 'E2：196 W に 2.0×10^2、245 W に 2.5×10^2（1桁の 2×10^2 は不正解）');
ok(V('4倍', '4.0') === 'correct' && V('4倍', '4.4') === 'wrong', 'E2：整数の倍率');
// E3：LaTeX の命令が続く（\omega\sin）と書き方の誤りになった
ok(V('N*B*S*ω*sin(ω*t)', 'NBS\\omega\\sin\\left(\\omega t\\right)') === 'correct', 'E3：NBS\\omega\\sin\\left(\\omega t\\right)');
ok(V('N^2*B^2*S^2*ω*sin(ω*t)^2/R', '\\frac{{N}^{2}{B}^{2}{S}^{2}\\omega\\sin^{2}\\left(\\omega t\\right)}{R}') === 'correct', 'E3：\\sin^{2} と波かっこの指数');
ok(V('α*β', '\\alpha\\beta') === 'correct' && V('μ*m*g', '\\mu mg') === 'correct' && V('2*π*r', '2\\pi r') === 'correct', 'E3：ギリシャ文字の命令が続く・空白で区切る');
ok(G('m*g', '\\foo mg').verdict === 'format', 'E3：知らない命令は書き方の誤り（不正解にしない）');
// E4：単位「/s」を読めなかった
ok(V('3.6*10^10 [/s]', '3.6e10 /s') === 'correct' && V('3.6*10^10 [/s]', '3.6×10^10') === 'correct' && V('3.6*10^10 [/s]', '3.6e10 Hz') === 'correct', 'E4：/s の答えに /s・単位なし・Hz（同じ次元）');
ok(V('3.6*10^10 [/s]', '3.6e10 s') === 'unit' && V('3.6*10^10 [/s]', '3.6e10 /min') === 'wrong', 'E4：s（逆の次元）は単位の誤り、/min は換算して不正解');
ok(V('2.0 [m/s^2]', '2.0 m/s^2') === 'correct' && V('6.0 [/(m·s)]', '6.0 /(m·s)') === 'correct', 'E4：組立単位・括弧つきの分母');

// ---- 空白を詰めた書き方（添字・関数の名前との読み違い）。期待値は式の意味から手で決めた
{
  const v = (g, t) => G(g, t).verdict;
  ok(v('(3/2)k_B T', '(3/2)k_BT') === 'correct', 'k_BT は k_B・T と読める');
  ok(v('(3/2)k_B T', '(3/2)k_B') === 'wrong', 'T の書き落としは不正解のまま');
  ok(v('(3/2)k_B T', '(1/2)k_BT') === 'wrong', '係数の誤りは不正解のまま');
  ok(v('C_A V_on/C_B', 'C_AV_on/C_B') === 'correct', '添字つきの文字が続く');
  ok(v('sqrt(T_A T_C)', 'sqrt(T_AT_C)') === 'correct', '根号の中');
  ok(v('sqrt(T_A T_C)', 'sqrt(T_AT_B)') === 'wrong', '別の添字は不正解のまま');
  ok(v('a cos(ω t)', 'acos(ωt)') === 'correct', 'acos は a・cos と読める');
  ok(v('a cos(ω t)', 'asin(ωt)') === 'wrong', 'sin と cos の取り違えは不正解のまま');
  ok(v('arccos(a/b)', 'acos(a/b)') === 'correct', '答えが逆三角関数なら arccos のまま');
  ok(v('q(ΔB)^2/(2m)', 'qΔB^2/(2m)') === 'correct', 'ΔB^2 は (ΔB)^2');
  ok(v('q(ΔB)^2/(2m)', 'qΔB/(2m)') === 'wrong', '2乗の付け忘れは不正解のまま');
  ok(v('v_max', 'v_m') === 'wrong', '違う添字は不正解のまま');
}

// ---- LaTeX の逆三角・絶対値、記号を省いた絶対値、プライムと添字の書き順
{
  const v = (g, t) => G(g, t).verdict;
  ok(v('arctan(a/b)', '\\arctan\\left(\\frac{a}{b}\\right)') === 'correct', '\\arctan');
  ok(v('arctan(a/b)', '\\arctan\\frac{b}{a}') === 'wrong', '\\arctan：分子と分母が逆なら不正解');
  ok(v('arccos(a/b)', '\\arcsin\\frac{a}{b}') === 'wrong', '\\arcsin と \\arccos の取り違えは不正解');
  ok(v('b abs(a-c)/d', '\\frac{b\\left|a-c\\right|}{d}') === 'correct', '\\left| \\right|');
  ok(v('b abs(a-c)', 'b\\lvert a-c\\rvert') === 'correct', '\\lvert \\rvert');
  ok(v('abs(a-c) abs(b-d)', '\\left|a-c\\right|\\left|b-d\\right|') === 'correct', '絶対値どうしの積');
  ok(v('b abs(a-c)', 'b|a-c|') === 'correct', 'b|a-c|（掛け算の記号なし）');
  ok(v('abs(a-c) abs(b-d)', '|a-c||b-d|') === 'correct', '|a-c||b-d|');
  // 角度：鋭角の範囲で等しければ正解（90° を超えた代入で符号が変わるだけの違いは不正解にしない）
  ok(v('m g cos(α) sqrt(μ^2-tan(α)^2)', 'mg√(μ^2cos^2α-sin^2α)') === 'correct', '鋭角：cosα を根号の中に入れた形');
  ok(v('u tan(α)/sqrt(μ^2-tan(α)^2)', 'u/sqrt((μ/tanα)^2-1)') === 'correct', '鋭角：tanα で割った形');
  ok(v('m g cos(α) sqrt(μ^2-tan(α)^2)', 'mg sinα sqrt(μ^2-tan(α)^2)') === 'wrong', '鋭角：sin と cos の取り違えは不正解');
  ok(v('m g cos(θ)', '-m g cos(θ)') !== 'correct', '鋭角：符号の違いは正解にしない');
  ok(v('sin(ω t)', 'sqrt(1-cos(ω t)^2)') === 'wrong', '時間とともに変わる位相 ωt は鋭角に限らない');
  // 上付き文字の指数：単位があってもなくても同じに読む
  ok(v('2.0*10^3 [V/m]', '2.0×10³ V/m') === 'correct', '上付き：10³ と単位');
  ok(v('2.0*10^3 [V/m]', '2.0×10³') === 'correct', '上付き：10³ だけ');
  ok(v('2.0*10^(-6) [N]', '2.0×10⁻⁶ N') === 'correct', '上付き：10⁻⁶ と単位');
  ok(v('2.0*10^(-6) [N]', '2.0×10⁻⁶') === 'correct', '上付き：10⁻⁶ だけ');
  ok(v('18 [μC]', '1.8×10⁻⁵ C') === 'correct', '上付き：単位の換算');
  ok(v('2.0*10^12 [Hz]', '2.0×10¹² Hz') === 'correct', '上付き：2桁の指数');
  ok(v('2.0*10^(-6) [N]', '2.0×10⁶ N') === 'wrong', '上付き：指数の符号の誤りは不正解');
  ok(v('2.0*10^3 [V/m]', '2.0×10² V/m') === 'wrong', '上付き：指数の誤りは不正解');
  ok(v('9.8 [m/s^2]', '9.8 m·s⁻²') === 'correct', '上付き：単位の負の指数');
  ok(v('m v^2/2', '½mv²') !== 'wrong' && v('m v^2/2', 'mv²/2') === 'correct', '上付き：文字の2乗');
  ok(v('N I B a b sin(θ)', 'NIBabsinθ') === 'correct', 'absinθ は a・b・sinθ と読む');
  ok(v('b abs(a-c)', 'b(a-c)') === 'wrong', '絶対値の付け忘れは不正解');
  ok(v('b abs(a-c)', 'b|a-c') === 'format', '閉じ忘れは書き方の誤り');
  ok(v("(1+μ'_b/μ_a)l", "(1+\\frac{\\mu_b'}{\\mu_a})l") === 'correct', "μ_b' と μ'_b は同じ文字");
  ok(v("2f_0'", "2f'_0") === 'correct', "f_0' と f'_0 は同じ文字");
  ok(v("2f_0'", '2f_0') === 'wrong', 'プライムの付け忘れは不正解');
}

// ---- 誤答から誤概念の候補（採点の結果が wrong のときだけ）
{
  const W = [{ value: '2倍', misconception: 'MC-A' }, { value: 'λ', misconception: 'MC-B' }];
  const m = (g, t) => matchWrong(G(g, t), { mode: 'plain', text: t }, W);
  ok(JSON.stringify(m('1倍', '2')) === JSON.stringify([{ mc: 'MC-A', cf: 'match' }]), '典型的な誤答と一致：候補');
  ok(m('1倍', '3').length === 0, '典型的な誤答と違う：候補なし');
  ok(m('1倍', '1').length === 0, '正解：候補なし');
  ok(matchWrong({ verdict: 'sign', ok: false }, { mode: 'plain', text: '-1' }, [{ value: '-1', misconception: 'MC-S' }]).length === 0, '符号の誤りからは誤概念を推定しない');
  ok(matchWrong({ verdict: 'unknown', ok: null }, { mode: 'plain', text: '2' }, W).length === 0, '判定できないときは推定しない');
  ok(matchWrong({ verdict: 'unit', ok: false }, { mode: 'plain', text: '2 J' }, W).length === 0, '単位の誤りからは推定しない');
  ok(m('0', 'λ').length === 1 && m('0', 'λ')[0].mc === 'MC-B', '記号の誤答');
}

console.log(`grading.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
