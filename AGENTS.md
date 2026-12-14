# DroneCore Universal — agent entry point

**REVIEW ONLY: 製造・通電・飛行禁止。** リポジトリを知識の正本とする。日本語で記録する。

## Start
1. PROGRESS.md と docs/INDEX.md、Gitの状態を確認。
2. 対象の要件・一次資料・下位 AGENTS.md を読む。
3. 複雑な変更は PLANS.md に従い ExecPlan を作る。
4. `python scripts/validate_repository.py` を実行し結果を記録。

## Rules
- MUST/SHOULD/GOAL/OPEN を無断変更しない。設計判断はADRに残す。
- ST/TI/PX4等の一次資料・版・参照箇所を記録。候補と確定値、実測を区別する。
- H743第一候補、H747/ESC専用MCUは代替。PX4＋4ESC共存は未実証。
- ピン表・回路図・BOM・FW・試験を同期。KiCad文書シートや仮外形を電気回路と誤認しない。
- docs/SAFETY.md、hardware/AGENTS.md、firmware/AGENTS.md を守る。安全関連変更は人間レビュー。
- 静的合格はERC/DRCや実機合格ではない。製造・通電・飛行の承認をAIが行わない。
- 秘密情報をコミットしない。既存変更を破棄しない。

## Finish
差分、実行したコマンドと結果、未実施、残課題、次の作業を PROGRESS.md と必要な台帳/計画へ。成果物の実体を格納し、manifestを更新して再取得確認する。未合格ゲートを合格にしない。

## Reusable procedures
Use skills/README.md for KiCad, STM32 resource review, PX4 development, and hardware safety review. Codex and Claude entry points delegate to shared procedures.

## 所有者の思想と判断境界
[docs/CORE_PRINCIPLES.md](docs/CORE_PRINCIPLES.md) と [docs/OWNER_DECISIONS.md](docs/OWNER_DECISIONS.md) を作業開始時に読む。過去の要件書に基づく方針と、ユーザー本人に確認していない価値判断を区別する。製品の目的、必須要件の緩和、コスト/重量/汎用性の重要なトレードオフ、公開/ライセンス、製造・物理試験・飛行の承認は本人に質問し、未回答の間は現行要件を維持する。影響のない可逆な技術作業・調査・資料整備は進める。作業報告では根拠、未決事項、判断が必要な質問を明記する。
