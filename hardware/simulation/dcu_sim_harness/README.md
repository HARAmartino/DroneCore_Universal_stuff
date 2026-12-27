# DroneCore Universal 再利用ハードウェア・シミュレーション基盤（`dcu_sim_harness`）

**REVIEW ONLY — 製造・通電・飛行禁止（HOLD）。**
本ハーネスは [HARDWARE_SIMULATION_METHODOLOGY.md](../../../docs/research/HARDWARE_SIMULATION_METHODOLOGY.md)（Google DeepMind BTTF / PCBUnit `arXiv:2612.27211` 調査）に基づき、**今後の改版（O-19）や派生基板（O-20/O-27）でもそのまま再利用できるユニットテスト型 `ngspice` 検証基盤**です。

## 特徴（今後のテストへの再利用性）
1. **Oracle（合否基準）とネットリストの分離**:
   - 限界値・公差コーナー・実機マージン・ベンチ引き継ぎ先（`Stage` / `TP`）を [specs/sim_limits_rev_a.json](specs/sim_limits_rev_a.json) に宣言。
   - 新しい改版（例: `Rev B` や 1S/2S 派生）では `specs/sim_limits_<rev>.json` を追加するだけで同じハーネスで回帰実行できる。
2. **誤差帯（Error Band）による3値機械判定**:
   - すべてのテストを「公称（nominal）」「時間刻み細分化（finer）」「ワーストケース公差コーナー（corners）」で `ngspice -b` 実測し、数値誤差＋実機マージンを加えた誤差帯で `SATISFIED` / `VIOLATED` / `NOT_YET_KNOWN` を自動判定する。
3. **正規化ログ & CI回帰接続**:
   - 実行結果は [verification/sim_results_rev_a.json](verification/sim_results_rev_a.json)、[verification/sim_runs_rev_a.csv](verification/sim_runs_rev_a.csv)、[verification/SIM_REPORT_REV_A.md](verification/SIM_REPORT_REV_A.md) へ出力し、`scripts/validate_repository.py` から自動検証する。

## 実行コマンド
```bash
python3 hardware/simulation/dcu_sim_harness/run_sim_suite.py \
  --spec hardware/simulation/dcu_sim_harness/specs/sim_limits_rev_a.json \
  --out hardware/simulation/dcu_sim_harness/verification
```
