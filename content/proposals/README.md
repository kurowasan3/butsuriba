# AI の下書き（未確認の補足）

人が確かめていない解説の補足を置く場所です（v0.7.2・Phase 2-1）。1問1ファイルで、ファイル名は `<問題ID>.json` です。

- 形式は `tools/schema/proposal.schema.json` に従います。ブロックは解説の拡張ブロックと同じ形です（`docs/explanation_schema_design.md`）。
- `problem.json` は変えません。そのため、人の確認の台帳（`content/reviews.json`）と `problem_hash` には影響しません。
- 画面に出るのは、次の 3 つをすべて満たすときだけです。出すときは「AI が補った説明（未確認）」の印と点線の枠が付きます。
  - `status: "shown"` である
  - 問題が確認中（`in_review`）でも人間確認済み（`human_ok`）でもない
  - `basis` が今の `problem_hash` と同じ（下書きを作った後に問題が変わっていない）
- 人が確かめて採用するときは、ブロックを `problem.json` の解説に移し、このファイルからは消します（`origin` は書きません）。
  - 移すと `problem_hash` が変わるので、確認済みの問題は再確認待ちになります。
- 採用しないときは `status: "rejected"` にします。理由は `note` に書きます。
