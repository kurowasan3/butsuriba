// CELESTIA の検査をまとめて実行する（GitHub Actions でも同じものを実行）
//   node tests/run.mjs          データと単体テスト
//   node tests/run.mjs --e2e    ブラウザでの通し操作も（Playwright が必要）
// 必要なもの：npm install --no-save --no-package-lock @electric-sql/pglite playwright（server_guard と e2e）
// どれか1つでも失敗したら終了コード 1。
import { spawnSync } from 'child_process';
import fs from 'fs';
import os from 'os';
import path from 'path';
import { fileURLToPath } from 'url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const py = process.env.PYTHON || 'python3';
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'celestia-'));

const steps = [
  ['正規データの Schema（問題・作図仕様・概念・法則・誤概念・シミュレーション）', py, ['tools/check_schema.py']],
  ['問題の内容の版の台帳（content/revisions.json）と今の問題が一致する（改題したら minor か major を記録する。v0.9.1）', py, ['tools/check_revisions.py']],
  ['正規データの整合（ID の台帳・図の参照と漏れ・SVG の安全性・図と物理条件の照合・参照・単位）', py, ['tools/validate_content.py']],
  ['SVG が作図仕様（*.fig.json）から作り直したものと同じ', py, ['tools/figgen.py', '--check']],
  ['content/ から data/ を作り直すと同じになる', py, ['-c', `
import filecmp, sys
from pathlib import Path
sys.path.insert(0, 'tools')
import build_data as BD
t = Path(${JSON.stringify(path.join(tmp, 'data'))})
BD.build('content', t)
def files(d):
    return sorted(str(p.relative_to(d)) for p in Path(d).rglob('*') if p.is_file())
a, b = files('data'), files(t)
ok = a == b
if not ok:
    print('ファイルの違い：', sorted(set(a) ^ set(b))[:10])
for f in a:
    if f in b and not filecmp.cmp(Path('data') / f, t / f, shallow=False):
        print('中身が違う：', f); ok = False
if not ok:
    print('→ python3 tools/build_data.py を実行して data/ を作り直してください')
sys.exit(0 if ok else 1)`]],
  ['入力用の答え（読める・正解を入れると正解になる）', 'node', ['tools/check_answers.mjs', 'data']],
  ['すべての数式を KaTeX で描画できる', 'node', ['tools/check_katex.cjs']],
  ['自動採点の回帰テスト', 'node', ['tests/answer.test.mjs']],
  // v0.7.1：採点エンジン（単位・有効数字・符号・判定不能）・人の確認の台帳
  ['採点エンジンの単体テスト（期待値は手計算：単位の換算・次元・有効数字・指数表記・LaTeX・プライム・判定不能・誤概念の候補）', 'node', ['tests/grading.test.mjs']],
  ['採点エンジンを全問で確かめる（自分の答えは正解・選択肢の誤答は正解にも判定不能にもならない）', 'node', ['tools/check_grading.mjs']],
  ['人の確認の台帳と手元の確認サーバー（12項目・人間確認済みの条件・CSV・書き込みの制限）', 'node', ['tests/review.test.mjs']],
  ['選択式の選択肢（content/choices.json）が入力用の答えから作り直したものと同じ', 'node', ['tools/make_choices.mjs', 'content', '--check']],
  ['選択式の選択肢を採点で確かめる（誤答はすべて不正解・正解は正解・重なりなし・KaTeX）', 'node', ['tools/check_choices.mjs']],
  ['頻出度（content/values.json）が全問・今の問題文に対してそろっている', py, ['tools/values.py']],
  // v0.7.2（Phase 2-0）：設問が小問として取り込まれていない不具合の再発防止と、直した4問が人の確認まで自己採点のままであること
  ['設問の取り込み（本文に設問の断片が残っていない・直した4問の番号がそろう・人の確認まで自己採点）', py, ['tests/statement_parts.test.py']],
  ['配信用の dist/（必要なファイルだけ・CSP・配信してはいけないものが無い）', py, ['tools/build_dist.py', path.join(tmp, 'dist')]],
  // v0.7.2（Phase 2-1）：解説の描画（小問ごとの枠。太字の見出し \textbf{(n) …} を含む）
  ['解説を小問ごとの枠に分ける処理の境界条件（番号のない文章・数式の中の (n)・見出しの直後の数式や図・連続と末尾の見出し）', 'node', ['tests/solution_sections.test.mjs']],
  ['解説の描画が全問で固定した結果（tests/golden/solution_render.json）と同じ', 'node', ['tests/solution_render.test.mjs']],
  ['解説の描画結果（縦書き式の別行立ての式・答の枠の答え）の数式をすべて KaTeX で描ける（v0.7.4）', 'node', ['tests/solution_katex.test.mjs']],
  // v0.7.2（Phase 2-2・2-3）：図・グラフ・シミュレーションを同じ場面（物理条件）から作るエンジン
  ['グラフのエンジン（傾き・面積の意味がモデルで成り立つ・注記は場面から計算・軸の単位・解析式とモデルの一致・表示範囲の分離・比較）', 'node', ['tests/plot.test.mjs']],
  ['物理図のエンジン（12の型を多くの条件で描いて検査を通る・わざと矛盾させた図 65 枚を見つける・図とグラフとシミュレーションの値が一致）', 'node', ['tests/figs.test.mjs']],
  ['理想 LC 回路（elm.lc）：i = −dQ/dt・位相差・エネルギー一定・初期条件・切りかえ・RLC と混同しない・符号を反転させたデータを見つける・#6 の答え', 'node', ['tests/lc.test.mjs']],
  ['熱力学サイクル（thermo.cycle）の物理モデル：状態方程式・連続・第一法則・ΣΔU = 0・ΣW = ∮P dV・ΣQ = ΣW、過程ごとの式、多角形の面積、逆回りで符号反転、#9・カルノー・オットーの効率、わざと誤らせたデータを見つける（図の整合は figs.test）', 'node', ['tests/cycle.test.mjs']],
  ['2次元のドップラー効果（wave.doppler2d）：届く条件・波面の間隔からの振動数・視線方向の成分だけ・1次元への還元・入れかえ・近づく/遠ざかる・適用の範囲・#4', 'node', ['tests/doppler2d.test.mjs']],
  ['気体分子の速さの分布（thermo.maxwell）：非負・面積 1（刻みによらない）・代表値と大小・温度と分子量・確率密度と確率の区別・速度の成分の分布との区別・わざと誤らせた分布を見つける・補集合の関係と極めて小さい割合（桁落ち・アンダーフロー）・#10', 'node', ['tests/maxwell.test.mjs']],
  ['C₂ をつなぐ瞬間の物理（独立テスト。モデルの通常の動作とは別）：電荷保存・同電圧・電流の連続・ΔU = C₁C₂(v₁−v₂)²/2(C₁+C₂)、抵抗を入れた回路の収支と R → 0 の極限、モデルの範囲での一致', 'node', ['tests/lc_connection.test.mjs']],
  ['エネルギー準位（atom.hydrogen・levels）：準位・遷移・光子・振動数・波長が同じデータから。吸収と放出・準位差と波長・入れかえ・E₁ の連動・存在しない準位と合わない光子・イオン化の区別・単位の誤りを見つける', 'node', ['tests/levels.test.mjs']],
  ['ホール効果のモデル：定常（符号の表の5行・つり合い・過渡の条件に左右されない）と過渡（発展。極限・単調性・過減衰近似・慣性を残した解と数値解・誤差の上界・τ_H の意味・近似を使えない条件で出さない）を別々に', 'node', ['tests/hall.test.mjs']],
  ['問題文の数値と場面の対応（matches の source：statement・answer・derived・example・constant・figure）。わざと誤らせた対応 32 件を見つける', 'node', ['tests/matches.test.mjs']],
  ['問題の図のうち場面から描く図・グラフ（sim-plot・sim-figure）を、アプリと同じエンジンで作って物理の矛盾を検査', 'node', ['tools/check_scenes.mjs']],
  ['解説の拡張ブロックと AI の下書き（後方互換・10種の HTML・検査・確認中と確認済みには出さない・台帳を変えない）', py, ['tests/xblocks.test.py']],
  ['catalog.js の単体テスト（共通ビュー・図・概念・検索・問題セット）', 'node', ['tests/catalog.test.mjs']],
  ['同期の単体テスト（記録の合わせ方・にせ Supabase との通信）', 'node', ['tests/sync.test.mjs']],
  ['すべての JS モジュールを読み込める（構文エラーがない）', 'node', ['tests/syntax.test.mjs']],
  ['シミュレーションの物理モデル（解析解・保存則・登録簿・依存の向き）', 'node', ['tests/sim.test.mjs']],
  ['問題からシミュレーションへの連携（問題の答えとモデルの値の一致）', 'node', ['tests/sim_links.test.mjs']],
  // v0.6：Lemma v0.28 の学習記録の保全・推薦を引き継いだもの
  ['今日の演習の推薦（架空の学習者・境界条件）', 'node', ['tests/recommend.test.mjs']],
  ['予測 → 実験：登録した実験と問題の予測を物理モデルで走らせ、正解と計算結果が一致する（v0.7）', 'node', ['tests/experiments.test.mjs']],
  ['予測・誤概念の記録の規則（確かめ直し・前提・端末どうしの合わせ方・サーバーの書き込み制限）', 'node', ['tests/predict.test.mjs']],
  ['学習記録の保存・点検・バックアップ・移行（store.js。v0.5 の記録の移行を含む）', 'node', ['tests/store.test.mjs']],
  ['学習記録の保全の境界条件（新しい schema・バックアップ形式・保存先の障害・複数タブ・移行の再試行）', 'node', ['tests/store_edge.test.mjs']],
  ['学習記録の点検ツール（v0.5 の実際の形の記録にエラーが無い）', 'node', ['tools/audit_state.mjs', 'tests/fixtures/state-v0.5.json']],
  ['サーバー側の書き込み制限（supabase/guard.sql を PostgreSQL＝PGlite で。Lemma と共通のプロジェクトでも Lemma 側を変えない）', 'node', ['tests/server_guard.test.mjs']],
  // v0.9.1：Lemma から取り入れた部分（ホーム画面アプリのはね返り止め・改題前の記録の読み分け）
  ['問題の内容の版と学習記録（改題前の記録を復習・定着度に使わない・消さない・同期での合わせ方・台帳）', 'node', ['tests/revisions.test.mjs']],
  ['ホーム画面アプリのはね返り止め（端でさらに引っぱる指の動きだけを止める）', 'node', ['tests/page_bounce.test.mjs']],
  // v0.8.0：シミュレーションを増やした（新しい13種類と、解説の図だけだった6種類を遊べるように）
  ['シミュレーション：平面上の2球の衝突（運動量のベクトル保存・直角に分かれる）', 'node', ['tests/sim_collision2d.test.mjs']],
  ['シミュレーション：連成振動（基準振動・うなり・エネルギーの行き来）', 'node', ['tests/sim_coupled.test.mjs']],
  ['シミュレーション：棒のつり合い（はしご・てこ。すべり出す・倒れる位置）', 'node', ['tests/sim_rigid.test.mjs']],
  ['シミュレーション：空気の抵抗を受ける落下（終端速度・時定数）', 'node', ['tests/sim_drag.test.mjs']],
  ['シミュレーション：固定端・自由端での反射と定常波', 'node', ['tests/sim_reflection.test.mjs']],
  ['シミュレーション：回折格子と単スリットの回折', 'node', ['tests/sim_grating.test.mjs']],
  ['シミュレーション：薄膜・くさび形空気層の干渉', 'node', ['tests/sim_thinfilm.test.mjs']],
  ['シミュレーション：2次元のドップラー効果をプレーヤーで遊べる（params を変えていない）', 'node', ['tests/sim_doppler2d_ready.test.mjs']],
  ['シミュレーション：交流発電機', 'node', ['tests/sim_generator.test.mjs']],
  ['シミュレーション：理想変圧器', 'node', ['tests/sim_transformer.test.mjs']],
  ['シミュレーション：平行板コンデンサー（間隔・誘電体、電池につないだまま／切りはなす）', 'node', ['tests/sim_capacitor.test.mjs']],
  ['シミュレーション：ホイートストンブリッジ', 'node', ['tests/sim_wheatstone.test.mjs']],
  ['シミュレーション：断熱変化と等温変化', 'node', ['tests/sim_adiabatic.test.mjs']],
  ['シミュレーション：X線管の連続X線と特性X線', 'node', ['tests/sim_xray.test.mjs']],
  ['シミュレーション：解説の図だけだったモデル（ホール効果・水素原子・LC・分布・サイクル）をプレーヤーで遊べる（params を変えていない）', 'node', ['tests/sim_s2_ready.test.mjs']],
];
if (process.argv.includes('--e2e')) steps.push(['ブラウザでの通し操作', 'node', ['tests/e2e.mjs']], ['解答の形式（記述式・選択式・自己採点）', 'node', ['tests/e2e_modes.mjs']], ['配信用の dist/ を CSP つきで動かす', 'node', ['tests/e2e_dist.mjs']], ['予測 → 実験 → 比較 → 考え方のくせ → 確かめ直し（スマートフォンの幅で通し操作）', 'node', ['tests/e2e_predict.mjs']], ['数式入力・採点の分類（PC・スマートフォンの幅 × ライト・ダーク）', 'node', ['tests/e2e_grading.mjs']], ['設問の取り込みを直した4問（小問の番号・自己採点の表示と記録。スマートフォン・PC の幅）', 'node', ['tests/e2e_selfparts.mjs']], ['増やしたシミュレーション（電磁気・熱・原子）をプレーヤーで開く（スマートフォン・PC の幅 × ライト・ダーク）', 'node', ['tests/e2e_sim_s2.mjs']]);

let failed = 0;
for (const [name, cmd, args] of steps) {
  const t0 = Date.now();
  const r = spawnSync(cmd, args, { cwd: root, encoding: 'utf8' });
  const ok = r.status === 0;
  const out = ((r.stdout || '') + (r.stderr || '')).split('\n')
    .filter(l => l.trim() && !/No character metrics|UserWarning|warn\(msg\)/.test(l));
  console.log(`${ok ? '✓' : '✗'} ${name}（${((Date.now() - t0) / 1000).toFixed(1)}秒）`);
  if (!ok) {
    failed++;
    console.log(out.slice(-25).map(l => '    ' + l).join('\n') || `    ${r.error || '終了コード ' + r.status}`);
  }
}
fs.rmSync(tmp, { recursive: true, force: true });
console.log(failed ? `\n${failed} 件失敗しました` : '\nすべて通りました');
process.exitCode = failed ? 1 : 0;
