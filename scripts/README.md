# Static checks

Python 3.10+ / Git、外部パッケージ不要。

```sh
sh scripts/bootstrap.sh
python3 scripts/validate_repository.py --only pinout
```

変更した設計ファイルを stage し、manifest の対象追加を明示した上で `python3 scripts/refresh_manifest.py` を実行して差分をレビュー。manifest はGit indexのblob SHAを記録する。改行属性による差を考慮し、未stageの設計変更を拒否する。
現行のG1～G8およびHOLDは基準状態として固定。合格への変更は人間による承認と証拠・検証規則の別途レビューが必要。
KiCad検査は括弧、ファイル、仮外形CSVの整合のみ。CLI読込・ERC/DRCは未実施。電気ネットが存在しない文書シートに対するERC/DRCを合格証拠として使わない。
