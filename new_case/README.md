# new_case：ACUITY47 2つ目のケース案（Mode Designs Envoy 風）

作成開始：2026-11-30。1つ目のケース（`output/`、提出版 step13）とは別に、このフォルダで作る。1つ目のデータは変更しない。

## 前提（本人の指示 2026-11-30）

- 現在のケース案（step13）をベースに、**Mode Designs Envoy 風**のケースを作る
- **【本人決定 2026-11-30】Envoy 風にするのは外観だけ**。マウントは基本要件どおり**トップマウント**（Envoy の Lattice マウントは使わない）
- **【本人決定 2026-11-30】ウェイト**：1つ目のケースの形（底面の窓＋SUS304／真鍮H59、step13）をそのまま使えるなら使ってよい
- **基本要件はそのまま**：`docs/基本要件_v1.5.md`（1つ目のケースで決まった内容を含む）。Envoy 風にするために基本要件と食い違う所が出たら、勝手に決めずに本人に質問する
- 成果物はこのフォルダ（`new_case/`）に置く。段階ごとに新しいファイル（step）を作り、前の段階は残す

## 守ること（1つ目のケースと同じ）

- 根拠は、本人がチャットで示した内容と、添付・支給されたデータだけ。過去のチャットやメモリの内容は使わない
- データの数値が食い違うときは、穴位置と外形は KiCad／Gerber を正、高さ方向は STEP を正とする
- 推測で未定事項を確定しない。不明点は質問として返す。推測で置いた値は「推測」と書き、出典を示す
- 形を変えたら、全部品の干渉チェックを必ず行い、「確認済み・干渉なし」と書く
- コミットは本人に言われたときだけ
- 回答は日本語で簡潔に。画像は送ったうえで、ローカルでも開く

## ベースにするデータ

- ケース：`output/ACUITY47_step13_top.step`・`_bottom.step`・`_weight.step`（作成：`output/ACUITY47_step13.py`。その元は step11 → step7 …）
- 組立（スイッチ・キーキャップ・PCB・プレート・Fly・ネジ）：`output/ACUITY47_assembly.py`（`python output/ACUITY47_assembly.py . step13` の形で、段階名から STEP を読む）
- 干渉チェック：`output/⑥干渉チェック.py`、ウェイトの入れ方：`output/⑪ウェイト挿入チェック.py`、入隅：`output/⑪入隅一覧.py`
- 経緯と決定事項：`docs/基本要件_v1.5.md`、`docs/Claude報告_02_最終報告.md`、`docs/Claudeへ投げる用プロンプト.md`
- Python 環境：build123d・pyvista・matplotlib（1つ目のケースでは作業用の venv を使った。新しいセッションでは用意し直す）

## Envoy について調べたこと（2026-11-30。出典ごとに食い違いあり＝確定ではない）

- 外観：一体に見えるケースで、縁が柔らかい（丸い）と書くレビューがある（igorslab）
- 材質：アルミとするレビューと、ナイロンとするレビューがあり、食い違っている
- マウント：Mode の資料では「Lattice Mounting system」（格子状のブロックで基板の組を浮かせる）。→ **使わない**（本人決定。トップマウントのまま）
- 脚（フット）は別売りの部品（Mode の商品ページ）
- 出典：
  - https://modedesigns.com/pages/envoy-guide
  - https://compendium.modedesigns.com/keyboards/envoy/
  - https://modedesigns.com/products/envoy-feet
  - https://www.igorslab.de/en/mode-envoy-compact-65-percent-custom-keyboard-with-new-gmk-keycap-set/
  - https://green-keys.info/en/mode-designs-keyboard-envoy-review-a-mechanical-keyboard-with-a-unique-keystroke-feel/

## 最初に本人に確認すること（未定）

1. Envoy の外観の**どこを取り入れるか**（外形の丸み・側面の形・上面の縁・脚の形・底面の見せ方 など）。本人が参考にしている画像や部分があれば示してもらう
- 決まっていること（基本要件・1つ目のケースのまま）：トップマウント、材質（ケース 6061-T6、ウェイト SUS304／H59）、JLCCNC の CNC、外形の大きさ・傾き7°・分割の高さなど。外観を Envoy 風にするためにこれらと食い違う所が出たら、勝手に決めずに質問する
