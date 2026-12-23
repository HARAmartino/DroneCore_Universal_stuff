# Static checks

Python 3.10+ / Git、外部パッケージ不要。

```sh
sh scripts/bootstrap.sh
python3 scripts/validate_repository.py --only pinout
```

変更した設計ファイルを stage し、manifest の対象追加を明示した上で `python3 scripts/refresh_manifest.py` を実行して差分をレビュー。manifest はGit indexのblob SHAを記録する。改行属性による差を考慮し、未stageの設計変更を拒否する。
現行のG1～G8およびHOLDは基準状態として固定。合格への変更は人間による承認と証拠・検証規則の別途レビューが必要。
KiCad検査は括弧、ファイル、仮外形CSVの整合のみ。CLI読込・ERC/DRCは未実施。電気ネットが存在しない文書シートに対するERC/DRCを合格証拠として使わない。

## CP-03: 構成別BOM比較（参考専用）
`python3 scripts/bom_compare.py summarize docs/research/templates/BOM_COMPARISON_INPUT.csv` で合成例を実行。`python3 scripts/validate_repository.py --only bom_comparison` で旧BOM回帰・合成テストを実行（通常の静的検証にも追加）。入力・未知値・費用/電力の境界・旧BOM変換は [比較形式](../docs/research/BOM_COMPARISON_FORMAT.md) を参照。実機・設計・価格の保証ではない。

## CP-10: 調査受付と未決事項
`python3 scripts/research_audit.py --json` で受領・残件一覧、`python3 scripts/validate_repository.py --only research_audit` で追加検査。通常の静的検証にも接続。調整役の更新手順と検査の限界は [ガイド](../docs/research/RESEARCH_AUDIT_GUIDE.md)。

## CP-11: ELF根拠採取（読み取り専用）
`python3 scripts/elf_evidence.py /path/to/reference.elf` はGNU readelfでLOAD領域等をJSON化。Flash/RAM使用量と実行時余裕はnull。 `python3 scripts/validate_repository.py --only elf_evidence` で合成・ホストELFテスト。ARM FWビルドや実機合格とは別。 [環境調査](../docs/research/ChatGPT_GPT-6.2_CP-11_BUILD_FEASIBILITY_2026-12-16.md)。

## CP-11 r02: PX4固定版の保存物照合（非実機）
`python3 firmware/baselines/px4-v1.16.0-fmu-v6c/verify_artifacts.py` で5成果物のサイズ・SHA-256、ELF証拠、PX4 package metadata、package内base64+zlib画像とBINの一致を標準ライブラリのみで照合。既存FMUv6C向け基準ビルドの保存物検査であり、DCU対応・実機・飛行合格ではない。再現手順は [baseline README](../firmware/baselines/px4-v1.16.0-fmu-v6c/README.md)。

## CP-04/07/08 r04: 製造費の公開根拠（算術検査）
`python3 scripts/test_manufacturing_cost_evidence.py` で裸PCB6条件、Standard PCBA12条件、Programming/FCT8条件の費目和・按分を検査。`python3 scripts/validate_repository.py --only manufacturing_cost` でも実行でき、通常の静的検証に接続済み。公開表示値と仮定条件の再現性確認のみで、DCU正式見積・完成原価・実装/検査/飛行の合格ではない。条件と未確認費目は [Kimi引継ぎ調査](../docs/research/Kimi_K3.1_CP-04_07_08_MANUFACTURING_COST_2026-12-16.md) を参照。

## DCU H743資源所有権監査（レビュー専用）
`python3 firmware/dcu/h743-review/scripts/test_dcu_resource_audit.py` で103使用I/O、39 AF、12 PWM、18 ADC、安全28信号、TIM8-HRT競合、DMA/IRQ未割当を検査。`python3 scripts/validate_repository.py --only dcu_resource_audit` でも実行でき、通常の静的検証に接続済み。表の整合性のみで、DMA/IRQ割当、実時間成立、DCUビルド、実機・安全合格ではない。根拠と未決事項は [監査README](../firmware/dcu/h743-review/README.md) を参照。
