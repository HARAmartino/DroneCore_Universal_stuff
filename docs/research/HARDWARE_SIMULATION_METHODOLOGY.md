# ハードウェア事前シミュレーション手法調査 & DCU 再利用検証方針

作成: 2026-12-27 / 対象: DroneCore Universal Rev A（候補D）および今後の派生機・改版（O-19/O-20/O-27）
状態: **REVIEW ONLY — 製造・通電・飛行 HOLD。シミュレーション合格は G1〜G8 実機合格や製造承認の代替ではない。**

## 1. 背景・目的
`REV-A-03` にて KiCad 8.0.9 による ERC 0違反・DRC 0違反を達成したが、ERC/DRC は接続規則と幾何クリアランスの検証であり、**部品データシートの電気的定格違反（過電圧・遮断遅延・逆流・発熱等）は検出できない**。
`REV-A-04`（人間レビュー・試作発注判断）の前段階として、2026年時点の主要AIラボ（Google DeepMind / Anthropic / OpenAI）および最新PCB検証論文の手法を調査し、**今後の改版・派生基板でも継続利用できるユニットテスト型シミュレーション基盤**の設計方針をまとめる。

---

## 2. 主要AIラボ・最新研究の手法比較（2026年調査）

| 出典・組織 | 公開時期 | 核心手法 | DCU 検証基盤への取り込み方針 |
|---|---|---|---|
| **Google DeepMind / Google**<br>[BTTF: Rethinking EDA Infrastructure (arXiv:2610.06790v2)](https://arxiv.org/html/2610.06790v2)<br>[PCB PDN/Stackup RL](https://research.google/pubs/novel-graph-based-reinforcement-learning-approach-for-multi-power-domain-pcb-pdn-shape-and-stackup-synthesis/) | 2026年10月 | 巨大な生波形ダンプをそのままLLMに渡さず、**正規化SQLite DB**へ構造化変換し、解析・検証・監査の役割分離で95.33%精度を達成。 | シミュレーション出力を **構造化JSON＋Markdownレポート＋再現可能ネットリスト** に正規化して保存し、回帰テスト可能にする。 |
| **Anthropic × Diode Computers**<br>[Claude can design electronic prototypes](https://www.anthropic.com/research/claude-electronics-design)<br>[Model Hardware Standard (MHS)](https://www.anthropic.com/news/model-hardware-standard-research-preview) | 2026年8〜11月 | KiCad/DFM/在庫/3D干渉/数値計算を組み合わせて試作完動。一方、電気的検証・アンテナ・熱試験は未実施であり「シミュレーション検証＋実機計測からの学習」を次課題と明記。 | 静的チェック（ERC/DRC）と電気シミュレーション・実機ベンチ計測（Stage 1〜4）を明確に分離し、未検証を隠さない。 |
| **OpenAI**<br>[Accelerating engineering for the physical world](https://openai.com/index/accelerating-engineering-for-the-physical-world/)<br>[Advancing chip design (AMD協業)](https://openai.com/index/advancing-chip-design-with-our-models/) | 2026年11月 | CAD/FEA/CFDの設定自動化と多案探索、および変更のたびに商用検証ツール（Synopsys等）で等価性とPPAを機械判定する閉ループを採用。試作では製造公差の人間レビューが必須。 | `validate_repository.py` にシミュレーション回帰検証を組み込み、変更のたびに自動再確認できる閉ループにする。 |
| **Johns Hopkins Univ.**<br>[PCBUnit: Unit Tests for Circuit Boards (arXiv:2612.27211)](https://arxiv.org/html/2612.27211) | 2026年12月 | **① 4物理カテゴリ×無料OSSシミュレータ**（DC/過渡: `ngspice`, 電磁界: `openEMS`, 熱: `Elmer`）<br>**② データシート限界値の凍結（Oracle）**<br>**③ 誤差帯（公差コーナー＋刻み細分化）による3値機械判定**（`SATISFIED` / `VIOLATED` / `NOT_YET_KNOWN`）<br>**④ 未確定項目の安全な段階通電（Bench Plan）への引き継ぎ** | **DCU 標準検証ハーネス（`hardware/simulation/dcu_sim_harness/`）の直接の設計モデル**として採用。AIの自己採点を禁止し、ハーネスが誤差帯で機械判定する。 |
| **PX4 / ArduPilot 公式**<br>[PX4 Simulation (SITL / SIH / HITL)](https://docs.px4.io/main/en/simulation/) | 継続更新 | 基板到着前は SITL、基板到着後は実機FC上で機体物理を模擬する SIH / HITL でプロペラ回転前に制御系を検証。 | `REV-A-06`（Stage 1〜3）のファームウェア検証フェーズで適用予定。 |

---

## 3. DCU 再利用シミュレーション基盤の設計原則

1. **検証済みシミュレータの強制（No Hand-Formula Shortcuts）**:
   DC・過渡解析は必ず実体の `ngspice` バッチ実行結果から数値を採取する。
2. **限界値（Oracle）の分離・凍結**:
   各テストの合否基準は `sim_limits_rev_a.json` に要件ID・データシート根拠・公差コーナー・実機マージン（sim-to-real margin）とともに宣言する。
3. **誤差帯（Error Band）による3値判定**:
   - **公差コーナー**（抵抗±1%・ツェナー±5%・電源電圧変動・MOSFET 25°C/100°C `RDS(on)` 等）＋ **時間刻み細分化（`tstep/2`）** をハーネスが自動再実行。
   - `[min_val - num_err - real_margin, max_val + num_err + real_margin]` の誤差帯全体が限界内に収まれば `SATISFIED`、完全に外れれば `VIOLATED`、限界を跨ぐまたはモデル化不能な物理（3D対流・実機寄生L等）を含む場合は **`NOT_YET_KNOWN`** として `REV-A-06` の該当 Stage・テストポイント（`TP-01..TP-18`）へ自動引き継ぎする。
4. **将来の改版・派生基板での再利用**:
   ネットリストテンプレートと限界値JSONを差し替えるだけで、主力改版（O-19）や 1S/2S・低価格派生（O-27）でも同一ハーネス・同一CIゲートで回帰検証できる構造とする。
