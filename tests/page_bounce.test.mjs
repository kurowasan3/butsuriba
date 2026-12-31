// ホーム画面アプリのはね返り止め（v0.70.10）
//   node tests/page_bounce.test.mjs
// ページの端でさらに端の方向へ引っぱる指の動きだけを止め、それ以外（途中のスクロール・中の枠・横の動き・
// キーボード表示中・ブラウザで開いたとき）は止めないことを、偽の window で確かめる。
const { edgePull, stopPageBounce } = await import('../js/ui.js');

let fail = 0, pass = 0;
const ok = (cond, msg) => { if (cond) pass++; else { fail++; console.log('FAIL', msg); } };

// 純粋な判定
const page = (top, height = 2000, client = 800) => ({ top, client, height });
ok(edgePull(5, page(0), null) === true, '上の端で下へ引っぱる → 止める');
ok(edgePull(5, page(300), null) === false, '途中で下へ → 止めない');
ok(edgePull(-5, page(0), null) === false, '上の端で上へ（普通のスクロール） → 止めない');
ok(edgePull(-5, page(1200), null) === true, '下の端で上へ引っぱる → 止める');
ok(edgePull(5, page(1200), null) === false, '下の端で下へ → 止めない');
ok(edgePull(5, page(0, 800), null) === true, 'スクロールしないページで下へ → 止める');
ok(edgePull(-5, page(0, 800), null) === true, 'スクロールしないページで上へ → 止める');
ok(edgePull(5, page(0), { top: 100, client: 300, height: 900 }) === false, '中の枠がまだ上へ動ける → 止めない');
ok(edgePull(5, page(0), { top: 0, client: 300, height: 900 }) === true, '中の枠もページも上の端 → 止める');
ok(edgePull(-5, page(1200), { top: 100, client: 300, height: 900 }) === false, '中の枠がまだ下へ動ける → 止めない');
ok(edgePull(0, page(0), null) === false, '動いていない → 止めない');

// 偽の window で、指の動きの扱いを確かめる
function fakeWin({ standalone = true, scrollTop = 0, scrollHeight = 2000, innerHeight = 800, vvHeight = 800 } = {}) {
  const L = {};
  const root = { scrollTop, scrollHeight, nodeType: 1 };
  const body = { nodeType: 1, parentElement: root };
  const doc = { scrollingElement: root, documentElement: root, body };
  return {
    L, root, body,
    navigator: { standalone },
    matchMedia: () => ({ matches: false }),
    innerHeight, visualViewport: { height: vvHeight },
    document: doc,
    getComputedStyle: (el) => ({ overflowY: el.overflowY || 'visible' }),
    addEventListener: (t, f, o) => { L[t] = { f, o }; },
  };
}
const touch = (x, y, target, n = 1) => ({ touches: Array.from({ length: n }, () => ({ clientX: x, clientY: y })), target, cancelable: true, prevented: false, preventDefault() { this.prevented = true; } });
function drag(w, target, [x0, y0], [x1, y1], n = 1) {
  w.L.touchstart.f(touch(x0, y0, target, n));
  const e = touch(x1, y1, target, n); w.L.touchmove.f(e); return e.prevented;
}

{ const w = fakeWin({ standalone: false }); ok(stopPageBounce(w) === false && !w.L.touchmove, 'ブラウザで開いたときは何もしない'); }
{ const w = fakeWin(); ok(stopPageBounce(w) === true, 'ホーム画面アプリでは付ける'); ok(w.L.touchmove.o.passive === false, 'touchmove は passive:false'); ok(stopPageBounce(w) === false, '2回目は付けない'); }
{ const w = fakeWin(); stopPageBounce(w); const t = { nodeType: 1, parentElement: w.body };
  ok(drag(w, t, [100, 100], [100, 140]) === true, '上の端で下へ引っぱると止める');
  ok(drag(w, t, [100, 140], [100, 100]) === false, '上の端から上へのスクロールは止めない');
  ok(drag(w, t, [100, 100], [160, 110]) === false, '横の動きは止めない');
  ok(drag(w, t, [100, 100], [100, 140], 2) === false, '2本指は止めない');
  w.root.scrollTop = 500; ok(drag(w, t, [100, 100], [100, 140]) === false, '途中まで下がっていれば止めない');
  w.root.scrollTop = 1200; ok(drag(w, t, [100, 140], [100, 100]) === true, '下の端で上へ引っぱると止める'); }
{ const w = fakeWin({ vvHeight: 450 }); stopPageBounce(w); const t = { nodeType: 1, parentElement: w.body };
  ok(drag(w, t, [100, 100], [100, 140]) === false, 'キーボードが出ているときは止めない'); }
{ const w = fakeWin(); stopPageBounce(w);
  const box = { nodeType: 1, parentElement: w.body, overflowY: 'auto', scrollTop: 50, clientHeight: 300, scrollHeight: 900 };
  const t = { nodeType: 1, parentElement: box };
  ok(drag(w, t, [100, 100], [100, 140]) === false, '中の枠（シートなど）がまだ動けるなら止めない');
  box.scrollTop = 0; ok(drag(w, t, [100, 100], [100, 140]) === true, '中の枠も上の端なら止める'); }

console.log(`ホーム画面アプリのはね返り止め: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exit(fail ? 1 : 0);
