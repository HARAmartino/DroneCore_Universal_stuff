# Changelog

## Unreleased — 2026-12-28
- **全フォルダ横断の陳腐化監査・同期**: `README.md`, `PROGRESS.md`冒頭, `AGENTS.md`, `ARCHITECTURE.md`, `CHANGELOG.md`, `docs/`主要文書・索引・ExecPlans, `project/*.json`, `firmware/`, `hardware/`, `scripts/README.md`, `skills/stm32-resource-review/SKILL.md` を ADR-014・要件v0.2・REV-A-04・GitHub Public化済み状態へ同期（G1〜G8未合格・HOLD維持）。

## 2026-12-27 — ADR-014 / 要件v0.2承認 / 試作Rev A設計・シミュレーション・O-09準備
- **ADR-014（O-28/O-29）**: 初期主力基準構成を `STM32H743VIT6`（LQFP100）＋ `STM32G071`×4（AM32 GPL-3.0）＋ `TI DRV8329`×4 ＋ 4-bit microSD（`SDMMC1`）単独、目標価格帯 130〜150 USD へ確定。
- **O-30 & REV-A-01**: 試作 Rev A（PCBA最小ロット・0Ω分離・段階通電）計画を追加し、[設計要件定義書 v0.2](docs/DroneCore_Universal_設計要件定義書_v0.2.md) を統合・オーナー承認。
- **REV-A-02**: `hardware/rev_a_candidate_d_spec/` に PCBA適合BOM（22ブロック）・0Ω分離マップ（13系統）・TP/5-MCU SWD台帳（23箇所）・95×65mm 6層2oz仕様を作成。
- **REV-A-03**: `hardware/kicad_rev_a_candidate_d/` に候補D KiCad 8参考回路図（5階層・150部品）・6層2oz参考PCBを作成し、`kicad-cli 8.0.9` で ERC 0 / DRC 0違反を確認（未配線参考配置、製造出力禁止）。
- **REV-A-03.5**: `hardware/simulation/dcu_sim_harness/` に G1〜G8 事前シミュレーション基盤（`ngspice-42` 9回路36ラン・2D熱PDE・SI/IPC-2152・ARM+QEMU+RTA・G7通信模擬、`VIOLATED` 0件）を構築。
- **REV-A-04 & O-09**: 人間による製造前レビュー/対話配線チェックリストとハードウェアOSSライセンス・公開準備パッケージを追加。

## 2026-12-26 — ADR-013 / CP-13 候補D統合設計
- **ADR-013（O-22〜O-27）**: 候補D第一比較基準、X500 v2 4S実用基準、価格段階分離、AM32 GPL-3.0前提、多発機・2台DCU余地、3層モジュラー派生配慮を確定。
- **CP13-01〜05**: 100p/144p H743資源割当、DRV8329独立安全遮断・FMEA 12モード、X500 v2電力/熱定格、3FW+AM32固定版マトリクス、候補D BOM v0.3・採算性分析を完了。

## 2026-12-15〜2026-12-23 — ビジョン対話完了・マルチエージェントR-001比較・CP-01〜12
- O-07〜O-21（複数FW、20A級、完全公開、プラットフォーム化、価格目標、無線拡張、初心者体験、長期目的）と要件v0.2草案・22件の制作障壁分析を整備。
- CP-01〜CP-11（BOM比較CLI、共通部品/MCU/FW/電源/製造費調査、PX4 v1.16.0 FMUv6C基準ビルド、旧176p H743資源所有権監査）と CP-12（R-001 5サービス7報告統合比較）を完了。

## 2026-12-14 — ハーネス導入・初期方針
- AI開発ハーネス、設計索引、実行計画、要件追跡、検証ゲート、成果物管理を導入。静的検証スクリプト、テスト、共通Skillsも追加。電気設計の変更なし。
- 所有者回答O-01〜06を記録し、共用一体基板・柔軟な外形・部品数/原価削減と既存技術活用・将来製品化・人間によるゼロベース再設計を開発方針へ反映。旧設計原本・回路・検証ゲートは変更なし。
## v0.3-PL0
- 70×70mm/8層候補の仮配置。64外形、パッド・配線なし。
## v0.3-reconstructed
- 原ZIP未回収のため再構成した文書シート。
## v0.1
- 要件、基本設計、初期BOM、176ピン候補。
