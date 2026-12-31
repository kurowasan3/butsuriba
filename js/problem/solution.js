// 解説の描画（文末の改行・大きな演算子・小問ごとの枠）。DOM を使わない純粋な関数なので、node のテストからも呼べる。
// v0.7.2（Phase 2-1）で js/app.js から移した（中身は同じ）。

// 解説を読みやすく：文の終わりで改行し、∫・Σ・lim を大きく表示する
export function bigOps(html) {
  return html.replace(/\$([^$]+)\$/g, (m, body) => /\\(int|iint|sum|prod|lim)\b/.test(body) && !/\\displaystyle/.test(body) ? `$\\displaystyle ${body}$` : m);
}
export function formatSolution(html) {
  if (!html) return '';
  const keep = [];
  // 数式とタグを退避してから、文末の「．」「。」の後で改行
  let t = html.replace(/\$[^$]*\$|\\\[[\s\S]*?\\\]|<[^>]+>/g, (m) => { keep.push(m); return `\u0000${keep.length - 1}\u0000`; });
  t = t.replace(/([．。])(?=\s*[^\s<\u0000)）」』．。,，、]|\s*\u0000\d+\u0000\s*[^<\s])/g, '$1<br>');
  t = t.replace(/\u0000(\d+)\u0000/g, (_, k) => keep[+k]);
  // 数式の直後の句読点だけが次の行に送られないようにする
  t = t.replace(/\$([^$]+)\$([．。，、])/g, (m, body, p) => `$${body}\\text{${p}}$`);
  t = t.replace(/(<br>\s*){2,}/g, '<br>').replace(/<br>\s*(<\/?(div|ol|ul|li|table|figure)\b)/g, '$1').replace(/<br>\s*$/, '');
  return bigOps(t);
}

// 以下の答の枠の分け方は Lemma（js/solution.js v0.70）から移した（v0.7.4）。
// 「答」の枠に入れるのは答えだけにする。太字（\boldsymbol）の答えを含む1文を，途中の計算（枠の上にふつうの文として出す）と
// 答え（枠の中）に分ける。
//   ・太字の数式より前に数式があれば，そこまでは計算として枠の外へ。前が短い言葉だけ（「よって最大値は」など）なら枠に残す
//   ・太字と同じ数式の中に計算があるとき（$a+b=\frac12+\frac13=\boldsymbol{\frac56}$ など）は，その数式を（太字をはずして）枠の外に出し，
//     枠には「左辺＝答え」（左辺が短い名前のときだけ）か答えだけを入れる
const ANSWER_BOLD = /\\boldsymbol/;
const MATH_SEG = /\$[^$]*\$|\\\[[\s\S]*?\\\]/g;
function stripBold(tex) {
  let out = '', i = 0;
  while (i < tex.length) {
    const k = tex.indexOf('\\boldsymbol', i);
    if (k < 0) { out += tex.slice(i); break; }
    out += tex.slice(i, k); let j = k + 11;
    while (tex[j] === ' ') j++;
    if (tex[j] !== '{') { i = j; continue; }
    let d = 0, e = j;
    for (; e < tex.length; e++) { if (tex[e] === '{') d++; else if (tex[e] === '}' && --d === 0) break; }
    // 太字を外したあとに中身をつなぐとき、前が命令（\quad・\approx など）なら空白を入れる（\quadV のようにつながらないように。v0.7.4）
    out += (/\\[A-Za-z]+$/.test(out) ? ' ' : '') + tex.slice(j + 1, e); i = e + 1;
  }
  return out;
}
// 数式の中の，入れ子の外にある「=」で分ける
function topLevelEq(tex) {
  const parts = []; let d = 0, last = 0;
  for (let i = 0; i < tex.length; i++) {
    const c = tex[i];
    if (c === '{' || c === '(' || c === '[') d++;
    else if (c === '}' || c === ')' || c === ']') d--;
    else if (c === '=' && d === 0 && tex[i - 1] !== '\\') { parts.push(tex.slice(last, i)); last = i + 1; }
  }
  parts.push(tex.slice(last));
  return parts;
}
// 左辺が「名前」と言える短い式か（S，V(l)，P_n，f(0)+f(1)，\mathrm{MQ} など。分数・積分などの計算を含まない）
const simpleLHS = (t) => { const x = t.trim(); return !!x && x.length <= 24 && !/\\(d?frac|t?frac|int|sum|lim|cdot|times|log|sqrt|left|right|binom)\b/.test(x); };
// 入れ子の外の「\\」（別行立ての数式の改行）で行に分ける
function splitRows(tex) {
  const rows = []; let d = 0, last = 0;
  for (let i = 0; i < tex.length; i++) {
    const c = tex[i];
    if (c === '{') d++; else if (c === '}') d--;
    else if (c === '\\' && tex[i + 1] === '\\' && d === 0) {
      rows.push(tex.slice(last, i)); i++;
      const m = tex.slice(i + 1).match(/^\s*\[[^\]]*\]/); if (m) i += m[0].length;
      last = i + 1;
    }
  }
  rows.push(tex.slice(last));
  return rows.map(r => r.trim()).filter(Boolean);
}
const tidyEnd = (t) => t.replace(/(\\text\{[．。，、]\}|\\quad|\\qquad|[.,．，;\s])+$/, '');
// 1つの式（行）から枠に入れる答えを取り出す。太字がなければ null（計算の行）。calc は「この行に計算が含まれる」
function answerPiece(row) {
  let k = row.indexOf('\\boldsymbol');
  if (k < 0) return { piece: null, calc: true };
  let calc = false, piece = row;
  let before = row.slice(0, k);
  // 「U=…\quad\therefore\ u_1=…=\boldsymbol{…}」のように、区切り（\quad・\therefore・読点）の前の式は別の式なので、
  // 答えの左辺は最後の区切りの後ろから探す（Lemma のままでは左辺が U になっていた。v0.7.4）
  {
    let d = 0, cut = -1;
    for (let i = 0; i < before.length; i++) {
      const c = before[i];
      if (c === '{') d++; else if (c === '}') d--;
      else if (d === 0) {
        const m = before.slice(i).match(/^(\\q?quad\b|\\therefore\b|\\because\b|\\text\{[，、,][^}]*\}|，|、|,\\ |;)/);
        if (m) { cut = i + m[0].length; i += m[0].length - 1; }
      }
    }
    if (cut > 0) { row = before.slice(cut).replace(/^\\ /, '').trim() + row.slice(k); k = row.indexOf('\\boldsymbol'); before = row.slice(0, k); piece = row; calc = true; }
  }
  if (before.trim()) {
    const eq = topLevelEq(before);                         // 末尾が「=」なら最後は空
    const lhs = eq.length >= 2 && !eq[eq.length - 1].trim() ? eq[0] : null;
    if (!(lhs !== null && eq.length === 2 && simpleLHS(lhs))) {   // 同じ式の中に計算がある
      calc = true;
      piece = (lhs !== null && simpleLHS(lhs) ? lhs.trim() + '=' : '') + row.slice(k);
    }
  }
  piece = tidyEnd(piece);
  // 太字の中が「A=（計算）=答え」のときは，最初の左辺と最後の値だけを枠に（a=b=1 のような短い連なり・並べた答えはそのまま）
  piece = piece.replace(/\\boldsymbol\s*\{([\s\S]*)\}$/, (all, inner) => {
    const eqs = topLevelEq(inner);
    if (eqs.length < 3 || /\\q?quad|\\text|[,;]/.test(inner) || eqs.slice(1, -1).every(x => /^[A-Za-z0-9_'{}\\ ]{1,8}$/.test(x.trim()))) return all;
    calc = true;
    return `\\boldsymbol{${eqs[0].trim()}=${eqs[eqs.length - 1].trim()}}`;
  });
  return { piece: balanceLR(tidyEnd(piece)), calc };
}
// 途中で切った式の \left・\right の数をそろえる（相手のないものは外す）
function balanceLR(t) {
  const L = (t.match(/\\left\b/g) || []).length, R = (t.match(/\\right\b/g) || []).length;
  if (R > L) { let n = R - L; t = t.replace(/\\right\s*(\\[{}|]|\\[a-z]+|[)\]|.])/g, (m) => n-- > 0 ? '' : m); }
  if (L > R) { let n = L - R; t = t.replace(/\\left\s*(\\[{}|]|\\[a-z]+|[(\[|.])/g, (m) => n-- > 0 ? '' : m); }
  return t;
}
function splitAnswerLine(h) {
  if (/\\text\s*\{[^}]*\$/.test(h)) return { pre: '', ans: h };   // \text{$x$ …} のように数式が入れ子：分けずにこれまでどおり
  const segs = [...h.matchAll(MATH_SEG)];
  const pieces = []; let clean = true;
  for (const m of segs) {
    const display = m[0].startsWith('\\[');
    let body = display ? m[0].slice(2, -2) : m[0].slice(1, -1);
    if (!body.includes('\\boldsymbol')) { clean = false; continue; }   // 太字のない数式＝途中の計算
    if (display) {
      clean = false;                                       // 別行立ての数式は枠の外に残し，枠には答えだけを1行で
      body = body.replace(/\\(begin|end)\{(gathered|aligned|align\*?|gather\*?|split)\}/g, '');
      if (/\\begin\{/.test(body)) return { pre: '', ans: h };            // cases・array など：分けずにこれまでどおり
    }
    const rows = display ? splitRows(body) : [body];
    for (let row of rows) {
      row = row.replace(/&amp;|&(?!(?:lt|gt|amp|quot|#\d+);)/g, '').trim();
      const r = answerPiece(row);
      if (r.calc) clean = false;
      if (r.piece) pieces.push(r.piece);
    }
  }
  const text = h.replace(MATH_SEG, '').replace(/<[^>]+>/g, '').trim();
  if (text.length > 24) clean = false;                     // 長い説明の文も枠の外へ
  if (clean || !pieces.length) return { pre: '', ans: h };
  return { pre: h.replace(MATH_SEG, (m) => m.includes('\\boldsymbol') ? stripBold(m) : m), ans: pieces.map(x => `$${x}$`).join('，') };
}

// 縦書き式（v0.7.4）：文の中の長い式（関係式）を別行立てにして、言葉 → 式 → 言葉 と縦に読めるようにする。
//   「右辺を因数分解すると $a^2-4=(a-2)(a+2)$ なので」→「右辺を因数分解すると」／ 式（中央）／「なので」
//   別行立てにするのは、入れ子の外に関係（= < > ≦ ≧ ≒ など）があり、分数・根号・積分などを含むか長い式だけ。
//   括弧（（ ））の中の式・短い式（$v=0$ など）・記号だけの式は文の中に残す。問題文には使わない（解説だけ）。
const REL = /(?:^|[^\\])(?:=|<|>)|\\(?:leqq?|geqq?|le|ge|fallingdotseq|approx|neq|simeq|equiv|propto)\b/;
function topRelations(tex) {
  let d = 0, n = 0;
  for (let i = 0; i < tex.length; i++) {
    const c = tex[i];
    if (c === '{') d++; else if (c === '}') d--;
    else if (d === 0) {
      if ((c === '=' || c === '<' || c === '>') && tex[i - 1] !== '\\') n++;
      else if (c === '\\') { const m = tex.slice(i).match(/^\\(leqq?|geqq?|le|ge|fallingdotseq|approx|neq|simeq|equiv|propto)\b/); if (m) { n++; i += m[0].length - 1; } }
    }
  }
  return n;
}
export function isDisplayWorthy(body) {
  // HTML では < > は &lt; &gt; になっている
  const b = body.replace(/\\text\{[．。，、]\}\s*$/, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').trim();
  if (!REL.test(b) || topRelations(b) === 0) return false;
  if (/\\(begin|boldsymbol)\b/.test(b)) return false;
  const heavy = /\\(d?frac|tfrac|sqrt|int|sum|prod|lim|left|vec|overrightarrow|log|sin|cos|tan)\b/.test(b);
  const size = b.replace(/\\[a-zA-Z]+|[{}\s]/g, '').length;
  return (heavy && size >= 8) || size >= 16 || (topRelations(b) >= 2 && size >= 10);
}
export function verticalize(h) {
  if (!h || h.includes('\\[') || /<(div|figure|table|ul|ol)\b/.test(h)) return h;
  const segs = []; let last = 0, paren = 0, changed = false;
  for (const m of h.matchAll(/\$([^$]+)\$/g)) {
    const before = h.slice(last, m.index);
    paren += (before.match(/[（(]/g) || []).length - (before.match(/[）)]/g) || []).length;
    segs.push(before);
    if (paren <= 0 && isDisplayWorthy(m[1])) {
      const body = m[1].replace(/\\text\{[．。，、]\}\s*$/, '').trim();
      segs.push(`\\[${body}\\]`); changed = true;
    } else segs.push(m[0]);
    last = m.index + m[0].length;
  }
  segs.push(h.slice(last));
  if (!changed) return h;
  // 式のすぐ後の句読点だけの言葉は消す。式の前後の空白・読点を整える
  return segs.map((x, i) => {
    if (x.startsWith('\\[')) return x;
    let t = x;
    if (i > 0 && segs[i - 1].startsWith('\\[')) t = t.replace(/^\s*[．。，、,.]?\s*/, '');
    if (i < segs.length - 1 && segs[i + 1].startsWith('\\[')) t = t.replace(/[，、\s]+$/, '');
    return t;
  }).join('');
}

// 解説を小問ごとの枠に分ける（見出しバー・別解の枠・点線の区切り・答の枠）。Lemma v0.28 と同じ。
// 区切るのは入れ子の外の改行だけで、数式とタグ（図の枠 figure を含む）の中では区切らない。
export function solutionSections(html, { answers = null } = {}) {
  if (!html) return '';
  const lines = []; let cur = '', depth = 0, sep = null;
  const re = /\$[^$]*\$|\\\[[\s\S]*?\\\]|<br\b[^>]*>|<\/?([a-zA-Z]+)\b[^>]*>|[^$<\\]+|[\s\S]/g;
  for (const m of html.matchAll(re)) {
    const tok = m[0];
    if (/^<br\b/i.test(tok) && depth === 0) { lines.push({ sep, html: cur }); cur = ''; sep = /class="p"/.test(tok) ? 'p' : 'br'; continue; }
    // 数式の枠（div）・図（figure）・箇条書き（ul・ol）の直後に改行なしで続く (n)・<b>(n)…</b> は、見出しの候補として仮に行を分ける（v0.7.2）。
    // 見出しでなければ（番号が次の小問でなければ）、下で前の行につなぎ直すので、描画は変わらない
    if (depth === 0 && /<\/(div|figure|ul|ol)>\s*$/.test(cur) && /^(<b>\s*)?\(\d+\)/.test(html.slice(m.index)) && (tok === '<b>' || tok.startsWith('('))) { lines.push({ sep, html: cur }); cur = ''; sep = 'soft'; }
    const tag = m[1] && m[1].toLowerCase();
    if (tag && /^(div|ol|ul|li|table|tr|td|span|details|p|figure)$/.test(tag) && !tok.endsWith('/>')) depth += tok[1] === '/' ? -1 : 1;
    cur += tok;
  }
  lines.push({ sep, html: cur });
  const secs = []; let sec = null, next = 1;
  const pending = {};   // 小問の枠がまだ無いときの、part 付きのブロック（v0.7.2）
  for (const ln of lines) {
    const t = ln.html.replace(/^\s+/, '');
    // part 付きの解説ブロック（<div class="xb …" data-part="n">・<div class="psim" data-part="n">）は、その小問の枠に入れる（v0.7.2）
    const pm = t.match(/^<div class="(?:xb|psim)\b[^"]*"[^>]*\sdata-part="([^"]+)"/);
    if (pm && pm[1] !== 'main') {
      const target = secs.find(x => x.nums && x.nums.includes(+pm[1]));
      ln.sep = 'br';
      if (target) { target.lines.push(ln); continue; }
      (pending[pm[1]] = pending[pm[1]] || []).push(ln);
      continue;
    }
    // 小問の見出しは次の番号の (n) だけ（まとめの「(1)：…」などで区切らない）
    //   行頭の (n) と、行頭の太字の見出し <b>(n)</b>・<b>(n) 見出しの言葉</b>（\textbf{(1) 共振充電} から作られる。v0.7.2）
    //   太字の見出しの言葉は見出しバーに出す。行の途中の (n)・数式の中の (n)・番号の飛んだ (n) では区切らない
    //   「(1)(2)」のように続けて書いた見出しは、まとめて1つの枠にする（続く番号だけ。「(3) (2)と同様に」の (2) は本文）
    let num = null, nums = [], title = '';
    const run = (str) => {   // 先頭の (next)(next+1)… を読む → [番号の列, 読んだ長さ]
      const m0 = str.match(/^\((\d+)\)/);
      if (!m0 || +m0[1] !== next) return null;
      const ns = [+m0[1]]; let len = m0[0].length, mm;
      while ((mm = str.slice(len).match(/^\s*\((\d+)\)/)) && +mm[1] === ns[ns.length - 1] + 1) { ns.push(+mm[1]); len += mm[0].length; }
      return [ns, len];
    };
    const bm = t.match(/^<b>\s*((?:(?!<\/?b>)[\s\S])*?)\s*<\/b>\s*/);
    if (bm && /^\(\d+\)/.test(bm[1])) {
      const r = run(bm[1]);
      if (r) {
        nums = r[0]; title = bm[1].slice(r[1]).trim(); num = [bm[0]];
        // \textbf{(3) $x$ の見出し} は、数式のところで太字が切れて <b>(3) </b>$x$ の見出し　本文… になる。
        // 太字が番号と空白だけで終わっているときは、続く「数式まじりの短い言葉」（全角空白・行末まで。文の終わりを含まない）を見出しの言葉とする
        if (!title && /\s<\/b>\s*$/.test(bm[0])) {
          const tm = t.slice(bm[0].length).match(/^((?:\$[^$]*\$|[^$<．。\u3000])+?)\s*(\u3000|$)/);
          if (tm && tm[1].replace(/\$[^$]*\$/g, 'x').length <= 40) { title = tm[1].trim(); num = [bm[0] + tm[0]]; }
        }
      }
    } else {
      const r = run(t);
      if (r) { nums = r[0]; num = [t.slice(0, r[1]) + (t.slice(r[1]).match(/^\s*/)[0])]; }
    }
    if (ln.sep === 'soft' && !num) {   // 仮に分けた行が見出しでなかった：前の行に、間を空けずにつなぎ直す
      const prevLn = sec && sec.lines[sec.lines.length - 1];
      if (prevLn) { prevLn.html += ln.html; continue; }
      ln.sep = null;
    }
    const alt = t.match(/^<b>\s*(別解[^<]*)<\/b>\s*[：:．.]?\s*/) || t.match(/^（(別解\d*)[：:]\s*/);
    if (num || alt || !sec) {
      if (num) next = nums[nums.length - 1] + 1;
      sec = { head: num ? `${nums.map(v => `(${v})`).join('')}${title ? ' ' + title : ''}` : alt ? alt[1].trim() : '', kind: alt ? 'bekkai' : '', paren: !!(alt && t.startsWith('（')), lines: [], nums: num ? nums : null };
      secs.push(sec);
      if (num) for (const v of nums) if (pending[v]) { sec.lines.push(...pending[v]); delete pending[v]; }
      if (num || alt) { ln.html = t.slice((num || alt)[0].length); ln.sep = null; }
    }
    if (ln.html.trim()) sec.lines.push(ln);
    // 「（別解：…）」は閉じ括弧で枠を終え、続きは元の小問に戻す
    if (sec.paren && /）\s*$/.test(ln.html)) {
      ln.html = ln.html.replace(/）\s*$/, '');
      sec.paren = false;
      const prev = secs.slice(0, -1).reverse().find(x => x.kind !== 'bekkai');
      sec = { head: '', kind: 'cont', lines: [], ofHead: prev ? prev.head : '' };
      secs.push(sec);
    }
  }
  // 枠の見つからなかった part 付きのブロック（解説に (n) の見出しが無いなど）は、最後の枠の後ろに順に置く
  const rest = Object.values(pending).flat();
  if (rest.length) { if (!sec) { sec = { head: '', kind: '', lines: [] }; secs.push(sec); } sec.lines.push(...rest); }
  const lineHTML = function lineHTML(h) {
    if (/^\s*<div class="(?:xb|psim)\b/.test(h)) return h;   // 解説ブロック（v0.7.2）は答の行にしない
    // 場合分けの見出し：行頭の (i)・(ii)・(a)・（ア）など（太字でも）を、見本のように1行の見出しにする（v0.7.4）
    const cm = h.match(/^\s*(?:<b>)?\s*([（(](?:i{1,3}|iv|vi{0,3}|ix|x|[a-e]|[ア-オ])[)）])\s*(?:<\/b>)?\s*(?=\S)/);
    // 「(i) より」「(a) と同様に」のように前の場合を指す言葉は見出しにしない
    if (cm && !/^(より|から|と同様|と同じ|の結果|で求め|・)/.test(h.slice(cm[0].length))) {
      return `<div class="case">${cm[1].replace('（', '(').replace('）', ')')}</div>` + lineHTML(h.slice(cm[0].length));
    }
    // 「<b>答：…</b>」のように太字が答えまで続くときは，「答：」だけを外して太字は残す（タグの開閉をそろえる）
    const a = h.replace(/^\s*(<b>)?答[：:](<\/b>)?\s*/, (all, ob, cb) => ob && !cb ? '<b>' : '');
    // 答の枠の式は分数を小さくしない（見本のように \displaystyle で書く。v0.7.4）
    const box = (x) => `<div class="ansrow"><span class="al">答</span><span class="aa">${x.replace(/\$(?!\\displaystyle)([^$]+)\$/g, (m, b) => /\\(d?frac|sum|int|lim)/.test(b) ? `$\\displaystyle ${b}$` : m)}</span></div>`;
    if (a !== h) return box(a);
    // 太字はふつう答えの印。ただし \boldsymbol F・\boldsymbol{v} のような1文字はベクトルの記号なので，それだけの文は答えにしない
    if (!/\\boldsymbol/.test(h) || !ANSWER_BOLD.test(h.replace(/\\boldsymbol\s*(\{\s*[A-Za-z]\s*\}|[A-Za-z](?![A-Za-z]))/g, ''))) return verticalize(h);
    // 答の枠には答えだけ：途中の計算・長い説明は枠の上にふつうの文として出す（Lemma と同じ）
    const { pre, ans } = splitAnswerLine(h);
    return pre ? `${verticalize(pre)}${box(ans)}` : box(ans);
  };
  // 小問の枠に答の枠が1つも無いときは、その小問の答え（answers[n]。証明は除く）を終わりに答の枠として足す（見本の縦書き式。v0.7.4）
  const addAns = (x, body) => {
    if (!answers || !x.nums || x.kind || body.includes('class="ansrow"')) return body;
    const as = x.nums.map(n => answers[String(n)]).filter(a => a && a.trim() && a.trim() !== '証明');
    if (!as.length) return body;
    return body + `<div class="ansrow auto"><span class="al">答</span><span class="aa">${as.join('，').replace(/\$(?!\\displaystyle)([^$]+)\$/g, (m, b) => /\\(d?frac|sum|int|lim)/.test(b) ? `$\\displaystyle ${b}$` : m)}</span></div>`;
  };
  return secs.filter(x => x.lines.length || (x.head && x.kind !== 'cont')).map(x => {
    let body = '';
    x.lines.forEach((ln, i) => {
      const h = lineHTML(ln.html), box = h.startsWith('<div class="ansrow">') || /^\s*<(figure|div class="(?:xb|psim))\b/.test(h);
      // 別行立ての式（\[…\]）で終わる行・始まる行の間に改行は要らない（式の上下に空きができる）
      if (i) body += ln.sep === 'p' ? '<hr class="sdash">' : box || body.endsWith('</div>') || body.endsWith('</figure>') || body.endsWith('\\]') || /^\s*\\\[/.test(h) ? '' : '<br>';
      body += h;
    });
    body = addAns(x, body);
    return `<section class="solsec${x.kind ? ' ' + x.kind : ''}${x.head ? '' : ' nohead'}"${x.kind === 'bekkai' ? ' aria-label="別解"' : ''}>${x.head ? `<div class="sh">${x.head}</div>` : ''}<div class="sb">${body}</div></section>`;
  }).join('');
}
