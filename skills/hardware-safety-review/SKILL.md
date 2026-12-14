---
name: hardware-safety-review
description: Review hardware safety, power, charging, fault handling and release holds; use before safety-related changes.
---
# hardware-safety-review
1. docs/SAFETY.md、要件 SAF/CHG/ESC/NFR、G4/G8、known_issuesを読む。
2. 故障・誤接続・電源状態・MCU停止・通信断の影響をレビューし、独立安全回路とFW責任を区別。
3. 保護の未実装箇所、一次資料、合格条件、承認済み試験計画と実測の有無を記録。
4. 危険な状態の実機試験を自動実行しない。製造・通電・飛行HOLDを勝手に解除しない。
5. 影響要件、残リスク、レビュー結果を台帳に残す。
