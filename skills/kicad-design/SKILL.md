---
name: kicad-design
description: KiCad schematic, PCB placement, routing and design-review tasks. Use when changing KiCad files.
---
# kicad-design
1. AGENTS.md、hardware/AGENTS.md、docs/DESIGN.md、docs/SAFETY.mdを読む。
2. 現在のファイルが文書シート/仮配置か正式電気設計か区別する。前者を製造可能とみなさない。
3. 変更対象の正本、部品型番、端子番号、フットプリントと一次資料版を確認。
4. 関連ピン表・BOM・要件追跡・manifestを同期。静的検査を実行し、KiCad CLIが利用できる場合は正式電気設計の検証計画に従って読込/ERC/DRCのログを保存する。ツール不在は未実行。
5. 差分、残HOLD、次工程をPROGRESS.mdへ。製造出力を生成しない。
