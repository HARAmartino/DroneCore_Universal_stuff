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
作業前に [docs/CORE_PRINCIPLES.md](docs/CORE_PRINCIPLES.md)、[docs/OWNER_DECISIONS.md](docs/OWNER_DECISIONS.md)、[docs/HUMAN_REDESIGN.md](docs/HUMAN_REDESIGN.md) を読む。O-01〜06 は本人確認済み。同一共用基板・1枚統合を守り、長方形等の外形を検討できる。開発期間が延びても部品数/原価の削減を追求し、信頼性のため既存技術を最大限活用。第三者向け開発基盤・将来の量産を目指す。AIは調査、設計案・実装、検証、通常コミットを進める。思想・必須要件・主要構成・公開/ライセンスの変更は本人に確認。重要設計変更はPRと人間レビュー、物理試験・製造・飛行は人間承認。

## 人間による最終再設計
AI成果は参考案・仮説・検証資料。人間が要求と一次資料からゼロベースで独立に再設計し、旧AI案を自由に採否できるようにする。設計図面だけでなく、出典・前提・計算・代替案・却下理由・検証ログ・残リスク・再現手順を残す。AI設計を最終製造の正本と呼ばない。旧版と人間の新設計を区別し、新設計を独立に検証する。

## 所有者との対話（2026-12-14 本人希望）
製品思想や要件の検討は本人と対話しながら段階的に進める。原則として選択肢を先に並べず、目的・背景・具体的な利用場面・理由を本人自身の言葉で考えられる自由回答の質問を、一度に少数（通常は一問）提示する。誘導や既存回答の聞き直しを避け、回答に基づいて次の問いを深める。必要な技術的制約や事実は中立に説明し、選択肢は本人が希望する場合や比較が必要な場合に補助として出す。本人の発言とAIによる解釈・提案を区別し、重要な解釈は本人に確認してから確定記録へ反映する。未回答を承認とみなさず、既決方針に影響しない技術作業は進める。

## 既存OSS機体への適用境界
[docs/PRODUCT_VISION.md](docs/PRODUCT_VISION.md) 対話3-3を守る。DCUの技術統合とドローン機体の混成設計を区別し、既存OSS機体を元の設計に沿って使える基板を目指す。DCU専用の混成機体を新設することを前提にしない。必要な機体側変更を差分として記録し、適合を検証する。未確認の機体を対応済みとしない。
既存OSSコミュニティ自身がDCU版を作りやすく受け入れやすいことを優先する。元の設計や開発慣行の維持、移植負担、ライセンス、既存ソフトとの互換性を検討し、採用実績・公開方針を推測で確定しない。

## 複数FW・20A級対応（O-07/08）
[docs/REQUIREMENTS_CURRENT.md](docs/REQUIREMENTS_CURRENT.md) の承認済み差分を旧v0.1原本と併読する。PX4専用の基板設計で固定しない。ArduPilot/Betaflight、派生フォーク/独自FWの移植容易性、ESC制御の境界、各FWで独立安全を検証する。20A ESC級（X500 v2）を適合目標として電力/熱/コネクター/重量/原価を再評価。15A/60A旧候補のまま設計を確定しない。具体回路/MCU変更・実機・製造は未承認。

## 完全公開の設計方針（O-09）
[docs/OPEN_SOURCE_POLICY.md](docs/OPEN_SOURCE_POLICY.md) に従い、初期Arduinoを参考に編集可能な設計・ソフト原本、仕様、ビルド/検証資料を公開可能な形に整備する。上流ライセンスを尊重し、第三者の権利・個人情報・秘密情報を無断公開しない。ライセンス案を確定・適用することやPrivateリポジトリの公開操作は別途本人承認。公開と製造/飛行承認は別。
