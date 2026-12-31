// 解説を小問ごとの枠に分ける処理（js/problem/solution.js の solutionSections）の境界条件（v0.7.2・Phase 2-1）
//   node tests/solution_sections.test.mjs
import { formatSolution, solutionSections } from '../js/problem/solution.js';
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const R = (html) => solutionSections(html);
const heads = (h) => [...h.matchAll(/<div class="sh">([\s\S]*?)<\/div>/g)].map(m => m[1]);
const secs = (h) => (h.match(/<section class="solsec/g) || []).length;
const text = (h) => h.replace(/<span class="al">答<\/span>/g, '').replace(/<[^>]+>/g, '').replace(/\s+/g, '');
const order = (h, ...xs) => xs.every((x, i) => i === 0 || h.indexOf(xs[i - 1]) < h.indexOf(x)) && xs.every(x => h.includes(x));

// 1. 行頭の (n)（今までの形）はそのまま
let h = R('(1) 力のつり合い．<br>(2) 運動方程式．');
ok(JSON.stringify(heads(h)) === '["(1)","(2)"]', `行頭の (n)：${heads(h)}`);

// 2. 太字の見出し（\textbf{(n) 言葉} から作られる <b>(n) 言葉</b>）
h = R('<b>(1) 共振充電</b><br>本文1．<br class="p"><b>(2) エネルギー</b><br>本文2．');
ok(JSON.stringify(heads(h)) === '["(1) 共振充電","(2) エネルギー"]', `太字の見出しと言葉：${heads(h)}`);
ok(!/<b>\(1\)/.test(h), '太字の見出しは本文に二重に出ない');
h = R('<b>(1)</b>　$x=1$．<br><b>(2)</b> $y=2$．');
ok(JSON.stringify(heads(h)) === '["(1)","(2)"]' && order(h, '$x=1$', '$y=2$'), `言葉のない太字の見出し：${heads(h)}`);

// 3. 小問番号のない普通の文章は分けない
h = R('力がつり合っている．<br>よって加速度は 0．<br><b>考え方</b><br>運動方程式を立てる．');
ok(secs(h) === 1 && heads(h).length === 0, `番号のない文章は1つの枠：枠 ${secs(h)}`);

// 4. 数式の中・行の途中の (n) は見出しにしない
h = R('$(1)$ 式より $a=g$．<br>式 (1) と (2) から求める．<br>\\[(1)+(2)\\]');
ok(heads(h).length === 0 && secs(h) === 1, `数式と行の途中の (n)：見出し ${heads(h)}`);
h = R('<b>(1)</b> $f(1)=2$．<br>$(2)$ に代入する．');
ok(JSON.stringify(heads(h)) === '["(1)"]', `数式で始まる行の (2) は見出しにしない：${heads(h)}`);

// 5. 番号が飛ぶ・戻る (n) は見出しにしない（まとめの「(1)：…」など）
h = R('(1) 本文．<br>(3) 飛んだ番号．<br>(2) 次の小問．<br>(1)：まとめ');
ok(JSON.stringify(heads(h)) === '["(1)","(2)"]', `番号の飛び・戻り：${heads(h)}`);

// 6. 続けて書いた見出し「(1)(2)」は1つの枠。続かない番号は本文
h = R('<b>(1)(2)</b> 共通の考え方．<br>(3) (2)と同様に．');
ok(JSON.stringify(heads(h)) === '["(1)(2)","(3)"]' && h.includes('(2)と同様に'), `続けて書いた見出し：${heads(h)}`);

// 7. 見出しの直後に数式・図があっても順序を保つ
h = R('<b>(1) 力</b><div class="dm">\\[F=ma\\]</div>だから<br><b>(2)</b><figure class="pfig">図</figure>図より');
ok(JSON.stringify(heads(h)) === '["(1) 力","(2)"]' && order(h, '(1) 力', 'F=ma', 'だから', '(2)', '図</figure>', '図より'), `見出しの直後の数式・図の順序：${heads(h)}`);

// 8. 数式・図・箇条書きの直後に改行なしで続く見出し
h = R('準備<div class="dm">\\[a=b\\]</div><b>(1)</b> 本文1<div class="dm">\\[c\\]</div>(2) 本文2<ul><li>x</li></ul><b>(3)</b> 本文3');
ok(JSON.stringify(heads(h)) === '["(1)","(2)","(3)"]' && order(h, 'a=b', '本文1', '\\[c\\]', '本文2', '<li>x</li>', '本文3'), `ブロックの直後の見出し：${heads(h)}`);
// 見出しでない (n) がブロックの直後にあっても、前とまったく同じ描画（つなぎ直す）
const s9 = '(1) 本文<div class="dm">\\[a\\]</div>(3) は飛んだ番号なので本文';
h = R(s9);
ok(JSON.stringify(heads(h)) === '["(1)"]' && h.includes('</div>(3) は飛んだ番号'), 'ブロックの直後の見出しでない (n) は、前の行につながったまま');

// 9. 見出しが連続する・解説の末尾にある
h = R('<b>(1)</b><br><b>(2)</b><br>本文2<br><b>(3)</b>');
ok(JSON.stringify(heads(h)) === '["(1)","(2)","(3)"]' && secs(h) === 3, `連続・末尾の見出し：${heads(h)}（枠 ${secs(h)}）`);

// 10. 別解・答の行は今までどおり
h = R('(1) 本文 $\\boldsymbol{x=1}$<br><b>別解</b>：別の方法');
ok(h.includes('class="ansrow"') && h.includes('solsec bekkai'), '答の行と別解の枠');

// 11. formatSolution を通しても文字は失われない（見出しは見出しバーへ移るだけ）
const src = '<b>(1) 運動量</b><br>保存する．$p=mv$ なので<div class="dm">\\[p_1=p_2\\]</div><b>(2)</b> 同様．';
ok(text(R(formatSolution(src))).replace(/[()]/g, '').length === text(formatSolution(src)).replace(/[()]/g, '').length, '文字が失われない');

// 12. part 付きの解説ブロック（v0.7.2）は、その小問の枠に入る（前にあっても後ろにあっても）。答の行にはしない
h = R('<div class="xb xb-concept" data-part="2"><div class="xh">使うこと</div><div class="xbody">保存則</div></div><br class="p">'
  + '(1) 本文1．<br>(2) 本文2 $\\boldsymbol{x}$<br class="p">'
  + '<div class="xb xb-reasoning" data-part="1"><div class="xbody">理由 $\\boldsymbol{y}$</div></div><br class="p">'
  + '<div class="xb xb-summary"><div class="xbody">まとめ</div></div>');
const sec = (n) => (h.split('<section').find(x => x.includes(`<div class="sh">(${n})`)) || '');
ok(sec(1).includes('理由') && sec(2).includes('保存則'), 'part 付きのブロックはその小問の枠に入る');
ok(sec(2).indexOf('保存則') < sec(2).indexOf('本文2'), '小問の枠より前にあったブロックは、その枠の最初に入る');
ok(!/class="ansrow"><span class="al">答<\/span><span class="aa"><div class="xb/.test(h), '解説ブロックは答の行にしない');
ok(sec(2).includes('まとめ') || h.lastIndexOf('まとめ') > h.lastIndexOf('本文2'), 'part の無いブロックは流れのまま');
h = R('本文だけ<br class="p"><div class="xb xb-warning" data-part="3"><div class="xbody">注意</div></div>');
ok(h.includes('注意'), '枠の見つからない part のブロックも消えない');

// 13. 縦書き式（v0.7.4）：長い関係式は別行立て、短い式・括弧の中の式は文の中に残す
h = R('右辺を因数分解すると $a^2-4=(a-2)(a+2)$ なので，① は書ける．');
ok(h.includes('すると\\[a^2-4=(a-2)(a+2)\\]なので'), '長い関係式は言葉の間で別行立てになる');
h = R('このとき $v=0$ で，（$\\dfrac{a}{b}=\\dfrac{c}{d}+e$ より）止まる．');
ok(h.includes('$v=0$') && h.includes('（$\\dfrac{a}{b}'), '短い式と括弧の中の式は文の中に残す');
h = R('速さは $t_1&lt;\\dfrac{v_0}{g}$ のとき．');
ok(h.includes('\\[t_1&lt;\\dfrac{v_0}{g}\\]'), 'HTML の &lt; も関係として数える');
// 14. 答の枠には答えだけ（Lemma の分け方）。区切り（\quad・\therefore）の後ろの左辺を使う
h = R('(1) よって $y=\\dfrac{a}{b}-\\dfrac{a}{2b}=\\boldsymbol{\\dfrac{a}{2b}}$．');
ok(/<span class="aa">\$\\displaystyle y=\\boldsymbol\{\\dfrac\{a\}\{2b\}\}\$<\/span>/.test(h) && h.includes('\\[y='), '計算は枠の外（別行立て）、枠には左辺＝答え');
h = R('(1) $U=u_1B-ri\\quad\\therefore\\ u_1=\\dfrac{U+ri}{B}=\\boldsymbol{\\dfrac{g}{B}}$．');
ok(h.includes('<span class="aa">$\\displaystyle u_1=\\boldsymbol{\\dfrac{g}{B}}$'), '\\therefore の後ろの左辺 u_1 を答えの左辺にする');
h = R('(1) $x=1\\quad\\Longrightarrow\\quad\\boldsymbol{V=2}$．');
ok(!h.includes('\\quadV'), '太字を外しても命令と文字がつながらない');
// 15. 場合分けの見出しと、答の枠が無い小問への答え（answers）
h = R('(i) $a>2$ のとき成り立つ．<br>(ii) $a<2$ のとき．<br>(i) より明らか．');
ok((h.match(/class="case"/g) || []).length === 2, '行頭の (i)(ii) は見出し、「(i) より」は見出しにしない');
h = solutionSections('(1) 計算する．<br>(2) 示す．<br>(3) 求める $\\boldsymbol{3}$．', { answers: { 1: '$x=1$', 2: '証明', 3: '$3$' } });
ok(h.includes('class="ansrow auto"><span class="al">答</span><span class="aa">$x=1$') && (h.match(/ansrow/g) || []).length === 2, '答の枠の無い小問だけに答えを足す（証明・枠のある小問には足さない）');

console.log(`solution_sections.test：${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);
