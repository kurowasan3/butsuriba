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
ok(V('30 [°]', '0.52 rad') === 'unknown' && V('30 [°]', '0.70 rad') === 'wrong', '換算した値は、書いた桁の精度の中なら判定不能');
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
