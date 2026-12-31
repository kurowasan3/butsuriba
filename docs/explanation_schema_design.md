# 解説ブロックの拡張設計（Phase 1-C）

状態：**2026-12-19 に Phase 2-1 で土台を実装（commit 前）。** 実装で設計から変えたところは §7 にまとめた。
問題データ（content/problems/）には、まだ1つも新しいブロックを書いていない。代表問題への適用は 2-4 で行う。

## 1. 今の形（調査結果）

正規ソースは `content/problems/<単元>/<ID>/problem.json` です。

```jsonc
"solutions": [{ "id": "main|altN|noteN", "kind": "main|alt|note", "blocks": [ … ] }]
```

| ブロック | 中身 | 解説での使用数 | 問題文での使用数 |
|---|---|---|---|
| `text` | `{tex}`：LaTeX まじりの文章 | 996 | 991 |
| `figure` | `{ref, placement: block\|float-right\|side-by-side}` | 412 | 823 |
| `parts` | `{items[{id, tex, figures[]}]}` | 0 | 966 |
| `simulation` | `{caption}` | 0 | — |

- 解説は 946 問が 1 本、1 問が 2 本（別解）です。
- ほとんどの解説は **1 つの `text` ブロックの中に「(1)…(2)…」の段落**を書いた形です。

描画の流れ：

1. `tools/build_data.py` の `blocks_html()` が、ブロックを HTML の文字列 1 本（`data/f-*.json` の `s`）にします。
2. アプリの `formatSolution()` と `solutionSections()`（js/app.js:635–697）が、その文字列を「(n)」の見出し・別解の枠・答の行（`\boldsymbol` を含む行）に分けます。
3. 数式は KaTeX の auto-render で描きます。

そのほかの情報：

- 解説の外に `idea`（考え方：946 問）、`concepts`（全問）、`laws`（371 問）、`misconceptions`（118 問）、`simulation`（84 問）、`predict`（8 問）があります。
- 人の確認の台帳の `problem_hash()`（tools/review_lib.py）は、`solutions` と `figures` を含めて計算します。
  **解説を 1 文字でも変えると、人間確認済みは数えられなくなり、再確認が必要になります**（意図された仕様）。

## 2. 方針

1. **後方互換。** 今の 4 種のブロックと、`text` 1 つに (n) を並べる書き方は、そのまま有効にします。
   新しいブロックは任意で、全問に強制しません。
2. **問題ごとに選ぶ。** 必要なブロックだけを足します。点数を上げるためにブロックを埋めることはしません。
3. **既存の解説は機械的に書き換えない。** 新しいブロックは、既存の `text` の前後に「足す」のが基本です。
   既存の文の分割や書き換えは、人の確認を前提に 1 問ずつ行います。
4. **data/ の形は保つ。** `s` は HTML の文字列のままにします。
   - 新しいブロックは `<div class="sb sb-<種類>" data-part="…">` として、同じ文字列に入れます。
   - 古いキャッシュの画面でも、普通の段落として読めます。
   - 構造が必要な機能（図の固定・式の参照）のために、`sx`（ブロックの要約）を任意で足します。
5. **AI の評価と人の確認を分ける。** 新しいブロックに `origin`（`human|ai`）を持たせ、AI が足したものは画面で区別できるようにします（§5）。

## 3. 新しいブロック

すべてのブロックに次の共通の項目を持たせます（任意）。

| 項目 | 意味 |
|---|---|
| `part` | どの小問の解説か（`"2"`、`"main"`）。省略すると、直前の (n) に続く |
| `id` | ブロックの ID（`eq-energy` など）。参照・図の固定・テストに使う |
| `origin` | `human`（既存・人が書いた）か `ai`（AI が下書きし未確認）。省略時は `human` |

### 一覧

| type | 目的 | 主な項目 | 描画 |
|---|---|---|---|
| `concept` | 使う概念・法則の確認（前提知識） | `concept`（concepts.json の ID）、`law`（laws.json の ID）、`tex`（1〜3 文） | 小さな枠「使うこと」。概念ページへのリンク |
| `equation` | 名前のついた式（「式Ａ」） | `label`（Ａ・Ｂ…）、`tex`（式）、`note`（何の式か） | 番号つきの式。本文から `\eqref{A}` で参照 |
| `derivation` | 式変形の手順 | `steps[{tex, why}]`：1 段ずつ、変形した理由を付ける | 段ごとの式と右側の理由。「途中を開く」で折りたたみ |
| `diagram` | 解説用の図 | `ref`（figures の ID）、`highlight`（強調する部品の `phys` 名） | figure と同じ。強調は CSS の class |
| `plot` | 解説用のグラフ | `ref`（sim-plot・plot-json の図）、`annotate[{kind: slope\|area\|point\|asymptote, at, tex}]` | グラフと、傾き・面積・特徴点の注記 |
| `comparison` | 条件を変えた比較（別の場合・別の解法・誤答との比較） | `rows[{label, tex}]` か `plots[ref]` | 2〜3 列の表かグラフ |
| `reasoning` | 解法を選んだ理由 | `tex` | 「なぜこの方法か」の枠 |
| `warning` | 典型的な誤解・注意 | `tex`、`misconception`（misconceptions.json の ID） | 「注意」の枠。誤概念ページへのリンク |
| `simulation` | シミュレーションへの誘導（既存を拡張） | `caption`、`preset`、`try`（試すこと）、`sync`（同期するグラフの ref） | 問題の `simulation` を、指定の preset で開くボタン |
| `summary` | まとめ | `tex`、`points[]` | 「まとめ」の枠 |

### スキーマ（Phase 2 で problem.schema.json の `$defs/block` に足す形）

```jsonc
{ "type": "concept",    "part": "1", "concept": "energy-conservation", "law": "mech-energy-cons",
  "tex": "重力だけが仕事をするとき，力学的エネルギーが保存する．" }
{ "type": "equation",   "part": "1", "label": "A", "tex": "\\frac12mv_0^2+mgh=\\frac12mv^2", "note": "力学的エネルギー保存" }
{ "type": "derivation", "part": "2", "steps": [
    { "tex": "v^2=v_0^2+2gh", "why": "式Ａの両辺を $\\frac12m$ で割る" },
    { "tex": "v=\\sqrt{v_0^2+2gh}", "why": "$v>0$ を選ぶ" } ] }
{ "type": "plot", "part": "3", "ref": "a-vt", "annotate": [
    { "kind": "slope", "at": [0, 1], "tex": "傾き $=-g$" },
    { "kind": "area",  "at": [0, 1], "tex": "面積 = 上昇した高さ" } ] }
{ "type": "warning", "part": "4", "misconception": "speed-depends-on-direction",
  "tex": "運動エネルギーはスカラーなので，投げる向きの情報は持たない．" }
```

既存の 4 種（`text` `figure` `parts` `simulation`）はそのまま残します。`simulation` には任意の項目を足すだけです。

## 4. 描画（Phase 2 で変えるところ）

| 場所 | 変更 |
|---|---|
| `tools/build_data.py` `blocks_html()` | 新しい type を HTML にする。`part` は `data-part` に。`equation` の label を集めて `\eqref` を置き換える |
| `tools/latex_html.py` | `\eqref{A}` を「式Ａ」のリンクにする（KaTeX の外で処理） |
| `js/app.js` `solutionSections()` | `.sb[data-part]` を、その小問の節に入れる（今は (n) の文字で分けているので、ブロックの節の判定を先に行う） |
| `js/problem/figures.js` | `diagram.highlight`・`plot.annotate` を描く。図の固定（ozl.jp の「図の固定」相当）：スマホでは図を上に固定、PC では右の列に固定 |
| `css/app.css` | `.sb-*` の枠（ダークモードの変数を使う）。760px 以下では 1 列 |
| `tools/schema/problem.schema.json` | `$defs/block` に type を足す。各 type の `additionalProperties: false` |
| `tools/validate_content.py` | `ref` の存在、`concept`・`law`・`misconception` の ID の存在、`part` が小問にあるか、`equation.label` の重複、`\eqref` の参照先 |
| `tools/audit_explanations.py` | 新しいブロックを検出の根拠に使う（例：`reasoning` があれば no-reason にしない） |

## 5. AI の下書きと人の確認の区別

ブリーフの制約「人間確認済みの状態を AI の判断で変更しない」「AI の評価と人の確認を区別する」を、次の規則で守ります。

1. **人間確認済み（`human_ok`）の問題には、AI の下書きを入れない。**
   - 入れると `problem_hash` が変わり、確認済みが自動で外れるためです。
   - AI の提案は別ファイル `content/proposals/<ID>.json`（新設、data/ には出さない）に置きます。
   - 人が採用したときだけ problem.json に移します。
2. 台帳に載っていて確認中の問題（`in_review` など）も同じ扱いにします。確認の途中で中身が変わらないようにするためです。
3. それ以外の問題に AI が足すブロックは `origin: "ai"` とし、画面に「AI が補った説明（未確認）」と小さく出します。
   - 人が確認したら `origin` を外します。この変更も `problem_hash` に入ります。
4. 監査の点数（`docs/explanation_quality_audit.json`）は台帳に書き込みません。台帳の 12 項目は人だけが付けます。

## 6. 既存の機能への影響

| 機能 | 影響 | 確かめ方 |
|---|---|---|
| 採点（`in`・`answer.parts`） | なし。解説のブロックは採点に入らない | `tools/check_grading.mjs`、`tests/answer.test.mjs` |
| 学習記録・同期・復習 | なし。記録は問題 ID と小問 ID で持つ（ID は変えない） | `tests/store*.test.mjs`、`tests/sync.test.mjs` |
| 人の確認の台帳 | 解説を変えた問題は hash が変わり、再確認待ちになる（仕様どおり）。§5 で確認済みの問題は触らない | `tests/review.test.mjs` |
| data/ の再生成の一致 | ブロックを足すと data/ が変わる。必ず `build_data.py` を通す | `tests/run.mjs` の 4 番目の検査 |
| KaTeX | 新しいブロックの数式も全部描けるか | `tools/check_katex.cjs` を新しいブロックにも広げる |
| 古いキャッシュの画面 | `s` は HTML のままなので、新しいブロックは普通の段落として出る | e2e |

## 7. 実装（2026-12-19・Phase 2-1）

| 部分 | ファイル |
|---|---|
| スキーマ（10種。simulation は preset・try・part を足せる） | `tools/schema/problem.schema.json`、`tools/schema/proposal.schema.json` |
| HTML・検査・下書きの読み込み | `tools/xblocks.py`（新規）、`tools/build_data.py`、`tools/validate_content.py`、`tools/check_schema.py`、`tools/content_lib.py`（図の参照） |
| 解説の描画（小問の枠に入れる・答の行にしない） | `js/problem/solution.js`（`js/app.js` から移した） |
| シミュレーションのボタン・式の参照へ移る | `js/app.js` の `mountExplainBlocks()` |
| 見た目（ライト・ダーク・スマートフォン） | `css/style.css` の `.xb*` |
| テスト | `tests/xblocks.test.py`、`tests/solution_sections.test.mjs`、`tests/solution_render.test.mjs`（＋`tests/golden/solution_render.json`） |

設計から変えたところ：
1. **HTML の class は `.xb`・`.xb-<種類>`**（§2 の `.sb` は、解説の枠の本文 `.solsec > .sb` と名前が重なるため変えた）。
2. **AI の下書きは problem.json に書かない。**
   - §5 の 3 では `origin: "ai"` のブロックを problem.json に置く案だった。実装では、`content/proposals/<ID>.json` だけに置くことにした。problem.json に `origin: "ai"` があると、検査で落ちる。
   - 下書きは `data/` を作るときに解説の後ろに足し、「AI が補った説明（未確認）」の印と点線の枠を付けて出す。ブロックに part があれば、その小問の枠に入る。
   - 出すのは、status が shown で、確認中・人間確認済みでなく、下書きを作ったときから問題が変わっていない（basis が今の problem_hash と同じ）ときだけ。
   - problem.json を変えないので、台帳と problem_hash には影響しない。
3. **`sx`（ブロックの要約）は作っていない。** 今の機能には要らなかったので、図の固定などで要るようになったときに足す。
4. 式の参照は本文に `\eqref{A}` と書く。画面では「式Ａ」になり、押すとその式へ移る。「式\eqref{A}」と書くと「式式Ａ」になるので注意。
5. 新しいブロックの無い問題は、data/ が1バイトも変わらない。v0.7.1 の build_data で作った data と比べて確かめた。`tests/xblocks.test.py` でも、全問のブロック列が前の作り方と同じ HTML になることを確かめている。
