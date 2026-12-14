# ハーネス初回CI結果

2026-12-14 / 対象コミット: 611f770cc4ac6a63e8bbce96e0d5492d11c24612
GitHub Actions: https://github.com/HARAmartino/DroneCore_Universal_stuff/actions/runs/49270573700

結果: success。Python 3.14.4、Git 2.56.1。ログで確認した結果:

- unittest: 5 tests, OK
- manifest: 20 tracked design artifacts
- pin tables: 176 each; AF 39; ADC 18; BEMF 12; failsafe 28
- BOM: 24 candidate rows
- KiCad: structural and CSV envelope checks only
- requirements: 50 IDs; G1–G8 all not passed; release HOLD
- kicad-cli: NOT INSTALLED

初回CIは checkout v4 の Node.js 20 廃止警告を出したため、次の変更で公式 v6.0.3 の固定SHAへ更新。更新後のCI結果は別の実行履歴を参照すること。
この記録は静的検証のみ。実機、正式回路、KiCad読込/ERC/DRC、CubeMX、PX4ビルド、製造・通電・飛行承認は未実施/未取得。
