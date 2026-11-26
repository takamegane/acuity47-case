# ACUITY47 ケース設計

ACUITY47（40%オーソリニア）用CNCアルミケースの設計リポジトリ。
要件定義と支給データを管理し、モデリングはClaude Code中心に進める。

## フォルダ構成
- `docs/` ― 基本要件、寸法読み取り結果、検討メモ、Claude Codeへの依頼プロンプト
- `data/step/` ― PCB・プレート・Fly・スイッチ・キーキャップ等のSTEP
- `data/kicad/` ― KiCadプロジェクト、Gerber、BOM/CPL
- `data/datasheet/` ― Pico-EZmateコネクタ図面
- `base/` ― 叩き台（top_mount_case）と試作ケース（17-7_v2、レジン実証済み）
- `output/` ― Claude Codeの成果物STEP置き場

## 進め方
1. `docs/Claudeへ投げる用プロンプト.md` をClaude Codeに渡して開始
2. 成果物は `output/` に入れ、変更はこまめにコミットする
3. 要件の変更は `docs/基本要件.md` を更新し、コミットメッセージに理由を書く

## 現在の決定事項（要点）
- トップマウントのみ、外形237.6×93.2、内径229.6×77.2、壁 左右4／前後8
- 底面はウェッジ構造、フロント床2mm以上、傾斜角7°
- Flyは背面中央、ポケット＋ケーブル溝で収納（向きは問わない）
- 詳細は `docs/基本要件.md` を参照
