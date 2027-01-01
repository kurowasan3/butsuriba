// 採点エンジン（v0.7.1）：入力用の答えの1欄と、生徒の入力を比べて、結果を分類する。画面・保存を知らない純粋な関数。
//
//   gradeField(field, input, ctx) → { verdict, ok, message?, unit?, sig? }
//     verdict  ok      意味
//     correct  true    正解（単位の換算・有効数字の丸めを含む）
//     wrong    false   不正解
//     unit     false   単位の次元が答えと違う（例：答えは W なのに J と書いた）
//     sign     false   大きさは合っていて符号だけが逆
//     sigfig   false   値は合っているが有効数字が足りない（問題が有効数字を求めているときだけ）
//     format   false   書き方を読めない（試行に数えない：syntax: true）
//     unknown  null    自動では判定できない（丸めの境目・同値性を確かめられない・読めない単位）→ 自己採点に回す。誤りとは数えない
//     self     null    自己採点の欄（証明・記述・図示）
//
//   方針：
//   - 不確実なときは誤りと断定しない（unknown）。誤答の原因を特定できないときは wrong のまま、理由は推測で書かない
//   - 単位を書かなければ、答えの単位で書いたとみなす（v0.7 までと同じ）。書いたら換算して比べる
//   - 有効数字：答えが数値で、答えの書き方（小数点・×10^n）か問題の「有効数字」の指定から桁数がわかるときだけ使う
//   - 符号・単位・有効数字の誤りは、物理の誤概念とは結びつけない（js/views と app.js の誤答分析で使わない）
import { checkField, parseSpec } from './answer.js';
import { parse, compile, freeVars, normalizeInput } from './parser.js';
import { parseUnit, convert, sameDim, dimName, isDimensionless, superToCaret } from './units.js';
export const FILE_VERSION = '0.10.0';   // v0.7.1 の範囲の修正（E1〜E4、2026-12-12）は版を上げない

export const VERDICTS = {
  correct: '正解', wrong: '不正解', unit: '単位の誤り', sign: '符号の誤り', sigfig: '有効数字の誤り',
  format: '書き方を読めない', unknown: '自動では判定できない', self: '自己採点',
};

const close = (a, b) => a === b || Math.abs(a - b) <= 1e-7 * Math.max(Math.abs(a), Math.abs(b));

// ---------------------------------------------------------------- 有効数字
// 数の書き方から有効数字の桁数を数える："2.4"→2、"0.050"→2、"6.24*10^(-11)"→3、"1.2e3"→2、"120"→null（整数は桁数があいまい）
export function sigDigits(src, { integers = false } = {}) {
  let s = String(src || '').trim().replace(/\s/g, '').replace(/[×·]/g, '*');
  const m = s.match(/^[-+]?(\d*\.?\d*)(?:(?:\*10\^\(?[-+]?\d+\)?)|(?:[eE][-+]?\d+))?$/);
  if (!m || !m[1] || m[1] === '.') return null;
  const mant = m[1];
  const sci = mant !== s.replace(/^[-+]/, '');
  if (!mant.includes('.') && !sci && !integers) return null;
  const digits = mant.replace('.', '').replace(/^0+/, '');
  if (!digits) return null;
  // 整数（小数点なし・×10^n なし）の末尾の 0 は、有効数字に数えない（120 → 2桁）
  return mant.includes('.') ? digits.length : digits.replace(/0+$/, '').length || 1;
}
export function roundSig(x, k) {
  if (!Number.isFinite(x) || x === 0) return x;
  const e = Math.floor(Math.log10(Math.abs(x)));
  const f = 10 ** (k - 1 - e);
  return Math.round(x * f) / f;
}
const ulp = (x, k) => 10 ** (Math.floor(Math.log10(Math.abs(x))) - k + 1);   // 最後の桁の1

// ---------------------------------------------------------------- 入力の単位
// "2.0 m/s"・"2.0[m/s]"・"2.0 [m/s]" → { body: "2.0", unit: "m/s" }。単位が読めない文字なら unit は null（式の一部とみなす）
export function splitUserUnit(text, { allowBare = true } = {}) {
  // 全角（ｍ／ｓ）・LaTeX の単位（2\\,\\mathrm{m}）も読む。読めない LaTeX はそのまま（式の読み取りで知らせる）
  let t = superToCaret(text || '').normalize('NFKC').replace(/／/g, '/').trim();
  try { t = normalizeInput(t).trim(); } catch (e) { /* 式として読むときに書き方の誤りにする */ }
  const br = t.match(/^(.*?)\s*\[([^\[\]]+)\]\s*$/);
  if (br && br[1].trim()) return { body: br[1].trim(), unit: br[2].trim(), bracket: true };
  if (allowBare) {
    // 最後の空白より後ろが単位として読めれば単位（"3.0×10^8 m/s"）。"2 g" のような1文字は、式の文字と紛らわしいので数のあとだけ
    // 空白で区切った単位（"6.6e-34 J s"）も読む：いちばん長く単位として読める後ろの部分を単位にする
    const tok = t.split(/\s+/);
    for (let i = 1; i < tok.length; i++) {
      const body = tok.slice(0, i).join(' '), unit = tok.slice(i).join('·');
      if (/[\d.)\]π]$/.test(body) && /^[^\d]/.test(tok[i]) && parseUnit(unit)) return { body, unit, bracket: false };
    }
    // 空白のない単位（"2.0m/s"・"5.0 Nm" の m/s）：数の直後から後ろを、いちばん長く単位として読めるところで分ける
    for (let i = 1; i < t.length; i++) {
      const body = t.slice(0, i).trim(), unit = t.slice(i).trim();
      if (!body || !unit || !/[\d.)\]π]$/.test(body) || /^[\d.^*/]/.test(unit)) continue;
      if (/^[-+]?[\d.]+(?:[eE][-+]?\d+)?$|[\d)\]π]$/.test(body) && parseUnit(unit)) return { body, unit, bracket: false };
    }
    const m2 = t.match(/^(.*?[\d)\]π])\s*(℃|°C|°|%|倍|回|個|本|枚)$/);
    if (m2) return { body: m2[1].trim(), unit: m2[2], bracket: false };
  }
  return { body: t, unit: null };
}

// ---------------------------------------------------------------- 採点
// ctx: { sigHint: 問題文が有効数字を指定する。true（桁数は不明）か、桁数（「有効数字2桁」→ 2） }
// 問題文から ctx.sigHint を作る
export function sigHintOf(statementText) {
  const t = String(statementText || '');
  if (!/有効数字/.test(t)) return false;
  const ks = new Set([...t.matchAll(/有効数字\s*([1-9１-９二三四])\s*桁/g)].map(m => ({ '二': 2, '三': 3, '四': 4 })[m[1]] || Number(m[1].normalize('NFKC'))));
  return ks.size === 1 ? [...ks][0] : true;
}
export function gradeField(field, input, ctx = {}) {
  if (!field || field.kind === 'self') return { verdict: 'self', ok: null };
  if (input && input.mode === 'cases') return fromLegacy(checkField(field, input));
  const raw = String((input && input.text) || '').trim();
  if (!raw) return { verdict: 'format', ok: false, syntax: true, message: '答えが空です' };
  if (field.kind !== 'expr') return fromLegacy(checkField(field, { mode: 'plain', text: raw }));
  return gradeExpr(field, raw, ctx);
}

function fromLegacy(r) {
  if (r.ok === null) return { verdict: 'self', ok: null };
  if (r.syntax) return { verdict: 'format', ok: false, syntax: true, message: r.error };
  if (r.ok === true) return { verdict: 'correct', ok: true };
  if (r.error === '値を確かめられませんでした') return { verdict: 'unknown', ok: null, message: '自動では同じ式か確かめられませんでした。答えと見比べて自己採点してください' };
  return { verdict: 'wrong', ok: false, ...(r.error ? { message: r.error } : {}) };
}

function gradeExpr(field, raw, ctx) {
  const exp = field.value;
  const expVars = freeVars(exp.ast);
  const numeric = expVars.size === 0;
  const expUnit = exp.unit ? parseUnit(exp.unit) : null;
  // 記号の答え（文字を含む）には、括弧の無い単位を付けない（"2 g" の g は重力加速度かもしれない）
  const sp = splitUserUnit(raw, { allowBare: numeric });
  let userUnit = null;
  if (sp.unit) {
    userUnit = parseUnit(sp.unit);
    if (!userUnit) {
      // 括弧で書いたのに読めない単位：書き方の誤り。括弧なしなら、式の一部として読み直す
      if (sp.bracket) return { verdict: 'format', ok: false, syntax: true, message: `単位「${sp.unit}」を読めません（例：m/s、J、kg·m/s²）` };
    }
  }
  if (!numeric) {
    // 記号の答え：単位を書いたら、まず次元を比べる（次元が違えば正解にしない）
    if (userUnit) {
      if (expUnit && !sameDim(userUnit, expUnit)) return ambiguousUnit(sp.unit) || { verdict: 'unit', ok: false, message: `単位の次元が違います（答えは${dimName(expUnit) ? dimName(expUnit) + '：' : ''}${exp.unit}）`, unit: sp.unit };
      if (!expUnit && !isDimensionless(userUnit)) return { verdict: 'unit', ok: false, message: 'この答えには単位が付きません', unit: sp.unit };
      // 同じ次元でも倍率が違う単位（mm と m など）で書いた文字式は、自動では比べない
      const f = convert(1, userUnit, expUnit || parseUnit('倍'));
      if (f === null || Math.abs(f - 1) > 1e-12) return { verdict: 'unknown', ok: null, message: `文字式を答えと違う単位（${sp.unit}）で書いたので、自動では比べられません。答えと見比べて自己採点してください` };
    }
    // 今までの同値判定（乱数の代入）。だめなら符号だけ違うかを見る
    const body = userUnit ? sp.body : raw;
    const r = fromLegacy(checkField(field, { mode: 'plain', text: body }));
    if (r.verdict !== 'wrong') return r;
    // 空白を詰めた書き方（k_BT・acos(θ)）は、添字や関数の名前と読み違えることがある。答えに出てくる文字で区切り直して、
    // それで値が一致するときだけ正解にする（一致しなければ、もとの読み方のまま）
    const again = respace(body, expVars, exp.src);
    if (again !== null) {
      const r2 = checkField(field, { mode: 'plain', text: again });
      if (r2.ok === true) return { verdict: 'correct', ok: true };
    }
    const neg = checkField(field, { mode: 'plain', text: `-(${stripLabel(body)})` });
    if (neg.ok === true) return { verdict: 'sign', ok: false, message: '符号（向き）が逆です' };
    return r;
  }
  // 数値の答え
  const body = userUnit ? sp.body : raw;
  let u;
  try {
    const ast = parse(stripLabel(body).replace(/°/g, ''));
    const extra = [...freeVars(ast)];
    // 数の答えに文字が残った：読めない単位（Nm・kgm/s）や定数（e・h・c）かもしれないので、誤りと断定しない
    const unitLike = (n) => /^(e|h|c|k|G|R|g)$/.test(n) || !!parseUnit(n.replace(/_/g, ''));
    if (extra.length && !extra.every(unitLike)) return { verdict: 'wrong', ok: false, message: `この答えでは使わない文字「${extra.join('，')}」が入っています` };
    if (extra.length) return { verdict: 'unknown', ok: null, message: `「${extra.join('，')}」を単位か文字か決められませんでした（単位は 2.0 m/s・5.0 N·m のように書けます）。答えと見比べて自己採点してください` };
    u = compile(ast)({});
  } catch (e) { return { verdict: 'format', ok: false, syntax: true, message: e.message }; }
  if (!Number.isFinite(u)) return { verdict: 'format', ok: false, syntax: true, message: '数として計算できません' };
  const e = exp.fn({});
  if (!Number.isFinite(e)) return { verdict: 'unknown', ok: null, message: '答えの値を計算できませんでした（問題データ）' };

  // 単位：書いてあれば、答えの単位に直す。次元が違えば単位の誤り
  let v = u;
  if (userUnit) {
    const target = expUnit || parseUnit('倍');
    if (expUnit && !sameDim(userUnit, expUnit)) {
      const amb = ambiguousUnit(sp.unit); if (amb) return amb;
      return { verdict: 'unit', ok: false, message: `単位の次元が違います（答えは${dimName(expUnit) ? dimName(expUnit) + '：' : ''}${exp.unit}）`, unit: sp.unit };
    }
    if (!expUnit && !isDimensionless(userUnit)) return { verdict: 'unit', ok: false, message: 'この答えには単位が付きません', unit: sp.unit };
    const c = convert(u, userUnit, target);
    if (c === null) return { verdict: 'unknown', ok: null, message: `単位「${sp.unit}」を答えの単位（${exp.unit || '無次元'}）に直せませんでした。答えと見比べて自己採点してください` };
    v = c;
  } else if (exp.unit && !expUnit) {
    // 答えの単位を読めない（問題データの単位）：単位なしの入力は答えの単位とみなす（今までと同じ）
  }
  if (close(v, e)) return { verdict: 'correct', ok: true };
  const scale = u !== 0 ? v / u : 1;                // 生徒の単位 → 答えの単位の倍率（単位を書かなければ 1）

  // 有効数字：答えの書き方から桁数がわかるときだけ
  // 1桁の小数（0.1・0.5 など）は、ちょうどの値のことが多いので、問題が有効数字を求めるか指数表記のときだけ丸めて比べる
  // 整数の答え（120 など）は、問題文が「有効数字n桁」と1通りに決めているときだけ、その桁数で丸める
  const sciAns = /\*10\^|[eE][-+]?\d/.test(exp.src);
  const isInt = sigDigits(exp.src) === null && !sciAns;
  // 問題文が桁数を決めていれば、答えの書き方より多いときはそちらを使う（3×10^4 でも「有効数字2桁」なら 2桁）
  const hintK = typeof ctx.sigHint === 'number' ? ctx.sigHint : null;
  const k0 = isInt ? hintK : Math.max(sigDigits(exp.src) || 0, hintK || 0) || null;
  // 1桁の答え（3×10^8・0.9）は、丸めて正解にすると ±15% ほども認めてしまう。ちょうど一致以外は判定不能にする
  const k = k0 && k0 >= 2 ? k0 : null;
  if (k0 === 1 && (ctx.sigHint || sciAns) && e !== 0 && Math.abs(v - e) <= ulp(e, 1) * 0.55 && sigDigits(exp.src) !== null) {
    if (close(-v, e)) return { verdict: 'sign', ok: false, message: '大きさは合っていますが、符号（向き）が逆です' };
    return { verdict: 'unknown', ok: null, sig: 1, message: '答えが1桁の値なので、近い値が丸め方の違いか判断できません。答えと見比べて自己採点してください' };
  }
  // ちょうどの値の答え（√5・1000/π・2/3・整数の 125 など。答えに小数・指数表記の数が無い）：
  // 生徒が小数・指数表記で2桁以上（問題文の指定があればその桁数以上）書き、答えをその桁数に丸めた値と一致すれば正解。
  // 許容の幅は生徒が書いた最後の桁の丸めだけで、一律の誤差は認めない。生徒の単位のまま比べる（換算の誤差を持ち込まない）
  if (isInt && e !== 0) {
    const kx = sigDigits(body);                       // 小数点・指数表記で書いたときだけ桁数が決まる（130 のような整数は null）
    const kmin = hintK || 2;
    const eU = e / scale;                             // 答えを生徒の単位で表した値
    if (kx && close(roundSig(eU, kx), u)) {
      if (kx >= kmin) return { verdict: 'correct', ok: true, sig: kx, approx: true };
      if (hintK) return { verdict: 'sigfig', ok: false, sig: hintK, message: `値は合っていますが、有効数字${hintK}桁で答えます` };
    }
    if (kx && kx >= kmin && close(roundSig(-eU, kx), u)) return { verdict: 'sign', ok: false, message: '大きさは合っていますが、符号（向き）が逆です' };
  }
  if (k) {
    if (close(roundSig(v, k), e)) return { verdict: 'correct', ok: true, sig: k };
    // 単位を換算した入力：生徒の単位で書いた桁のまま答えと比べる（2.50 eV を J に直すと 4.005×10^-19 で、4.0×10^-19 の2桁に丸めて一致）
    if (userUnit && close(roundSig(e / scale, Math.max(k, sigDigits(body, { integers: true }) || 0)), roundSig(u, Math.max(k, sigDigits(body, { integers: true }) || 0)))) return { verdict: 'correct', ok: true, sig: k };
    // 桁が足りない：生徒の書いた桁数で答えを丸めると一致する
    const ku = sigDigits(body, { integers: true });
    if (ku && ku < k && close(roundSig(e, ku), roundSig(v, ku)) && close(v, roundSig(v, ku))) {
      return { verdict: 'sigfig', ok: false, sig: k, message: `値は合っていますが、有効数字${k}桁で答えます` };
    }
    // 丸めの境目：正しく丸めた値は、正しい値から最後の桁の半分以内。答えも丸めた値なので、生徒の値が答えから
    // 最後の桁の半分（＋生徒自身の丸めのぶん少し）以内なら、どちらが正しいか決められない。1桁以上ずれていれば不正解
    if (Math.abs(v - e) <= ulp(e, k) * 0.55) {
      return { verdict: 'unknown', ok: null, sig: k, message: `答え（${k}桁に丸めた値）にとても近いので、丸め方の違いか判断できません。答えと見比べて自己採点してください` };
    }
  }
  // 単位を換算した値は、生徒が書いた桁の精度でしか比べられない（30° の答えに 0.52 rad など）。
  // 正解の判定（有効数字の丸め）のあとで調べる（v0.7.1 では先に調べていて、正しく換算した値まで判定不能にしていた：E1）
  if (userUnit && Math.abs(scale - 1) > 1e-9) {
    const ku = sigDigits(body, { integers: true });
    if (ku && Math.abs(v - e) <= 0.55 * ulp(u, ku) * Math.abs(scale)) return { verdict: 'unknown', ok: null, message: `${sp.unit} から換算すると、書いた桁の範囲で答えと合います。丸め方の違いか判断できないので、答えと見比べて自己採点してください` };
  }
  // 符号だけ違う
  if (close(-v, e) || (k && close(roundSig(-v, k), e))) return { verdict: 'sign', ok: false, message: '大きさは合っていますが、符号（向き）が逆です' };
  // 単位を書かずに、桁（k・m・μ など）がずれている：理由は断定しない（ヒントとして添える）
  if (!userUnit && exp.unit === '%' && e !== 0 && close(v * 100, e)) return { verdict: 'unknown', ok: null, message: '割合（0.5）で書いたように見えます。% で答えるときは 50 のように書きます。答えと見比べて自己採点してください' };
  if (!userUnit && expUnit && e !== 0) {
    const r = v / e;
    if ([1e3, 1e-3, 1e6, 1e-6, 1e2, 1e-2, 1e9, 1e-9].some(f => Math.abs(r / f - 1) < 1e-6 || (k && close(roundSig(v / f, k), e)))) {
      return { verdict: 'wrong', ok: false, hint: 'scale', message: `${exp.unit} で答えます（値が10の累乗倍ずれています。単位の換算を確かめよう）` };
    }
  }
  return { verdict: 'wrong', ok: false };
}

// 文字式の入力を、答えに出てくる文字（vars）で区切り直す。変わらなければ null
//   k_BT → k_B T（答えに k_B があり、k_BT という文字は無いとき）
//   acos(θ)・asin(θ)・atan(θ) → a cos(θ) など（答えに文字 a があり、逆三角関数を使わないとき）
//   ΔE^2 → (ΔE)^2（Δ と E の積ではなく、変化量 ΔE の2乗と読む）
export function respace(text, vars, expSrc = '') {
  let s;
  try { s = normalizeInput(text); } catch (e) { return null; }
  const from = s;
  const names = [...vars].map(v => v.replace(/′/g, '')).filter(v => v.includes('_')).sort((a, b) => b.length - a.length);
  s = s.replace(/([A-Za-zα-ωΑ-Ω])_([A-Za-z][A-Za-z0-9]*)/g, (all, base, run, at) => {
    if (names.includes(all)) return all;
    // V_AV_on のように、続きの最後の1文字が次の文字の頭になる場合も、ここで区切れば次の置き換えに任せられる
    const hit = names.find(n => n[0] === base && n[1] === '_' && run.startsWith(n.slice(2)));
    return hit ? `${hit} ${run.slice(hit.length - 2)}` : all;
  });
  // 1回の置き換えでは、区切った後ろ側（V_on）がまだ読み直されていないので、もう一度だけ通す
  s = s.replace(/ ([A-Za-z])_([A-Za-z][A-Za-z0-9]*)/g, (all, base, run) => {
    if (names.includes(`${base}_${run}`)) return all;
    const hit = names.find(n => n[0] === base && n[1] === '_' && run.startsWith(n.slice(2)));
    return hit ? ` ${hit} ${run.slice(hit.length - 2)}` : all;
  });
  if (vars.has('a') && !/a(rc)?(sin|cos|tan)/.test(expSrc)) s = s.replace(/a(sin|cos|tan)(?![a-z])/g, 'a $1');
  if (vars.has('Δ')) s = s.replace(/Δ\s*([A-Za-zα-ω](?:_[A-Za-z0-9]+)?)\s*\^/g, '(Δ$1)^');
  return s === from ? null : s;
}

// g（グラム）は重力加速度 g と、h（時間）はプランク定数と紛らわしい。次元が合わないときは誤りと断定しない
function ambiguousUnit(unit) {
  if (/^(g|h|c|e)$/.test(String(unit).trim())) return { verdict: 'unknown', ok: null, message: `「${unit}」を単位と定数のどちらで書いたか決められません。答えと見比べて自己採点してください` };
  return null;
}

function stripLabel(t) {
  // 「v = 3」「a=…」の左辺を外す（answer.js の cleanUser と同じ）
  const m = String(t).match(/^([A-Za-zθα-ω][A-Za-z0-9_]*|\([^)]*\))\s*=(?!=)\s*/);
  return m && !/[<>]/.test(t) ? String(t).slice(m[0].length) : String(t);
}

// 1問の結果のまとめ（記録用の短い符号）：c 正解・w 不正解・u 単位・s 符号・f 有効数字・x 判定不能・- 自己採点
export const VERDICT_CODE = { correct: 'c', wrong: 'w', unit: 'u', sign: 's', sigfig: 'f', unknown: 'x', self: '-', format: 'p' };

// ---------------------------------------------------------------- 誤答から誤概念の「候補」
// 問題データが、ある誤概念から出る典型的な誤答（answer.parts[].wrong の value）を持っているときだけ使う。
//   matchWrong(result, input, wrongList, ctx) → [{ mc, cf }]
//   - 採点の結果が wrong のときだけ（正解・単位・符号・有効数字・書き方・判定不能では、誤概念を推定しない）
//   - 入力が、その誤答と同じ値（単位の換算・有効数字の丸めを含む）なら cf: 'match'（誤答と一致。候補であって断定ではない）
//   - それ以外は候補なし。符号だけの誤りなどから誤概念を推測しない
export function matchWrong(result, input, wrongList, ctx = {}) {
  if (!result || result.verdict !== 'wrong' || !Array.isArray(wrongList) || !wrongList.length) return [];
  const out = [];
  for (const w of wrongList) {
    if (!w || !w.misconception || !w.value) continue;
    let fd;
    try {
      const sp = parseSpec('(1) ' + w.value);
      const fs = sp.parts[0].fields.filter(f => f.kind !== 'self');
      if (fs.length !== 1) continue;
      fd = fs[0];
    } catch (e) { continue; }
    const r = gradeField(fd, input, ctx);
    if (r.verdict === 'correct' && !out.some(o => o.mc === w.misconception)) out.push({ mc: w.misconception, cf: 'match' });
  }
  return out;
}
