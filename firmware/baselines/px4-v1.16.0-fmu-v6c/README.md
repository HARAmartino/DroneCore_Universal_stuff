# PX4 v1.16.0 / FMUv6C 固定版基準ビルド

記録更新: 2026-12-20 / Kimi / CP-11 r02

**REVIEW ONLY。製造・通電・飛行禁止。** これは未改変の上流 PX4 を既存ボード `px4_fmu-v6c_default` 向けに非実機ビルドした基準記録です。DCU 向けボード定義・ドライバー・資源割当・移植は未実装であり、G1／G3 合格、実機動作、SITL 合格を意味しません。ファームウェアの書き込み、通電、飛行は実施していません。

## 1. 固定対象

| 項目 | 固定値 |
|---|---|
| PX4 | `v1.16.0` |
| PX4 commit | `6ea3539157ca358c70a515878b77077af7d4611d` |
| NuttX commit | `886acbbdb4f061e5c0ce1a76afbcfa7cb7df9849` |
| ビルド対象 | `px4_fmu-v6c_default` |
| 上流ソース差分 | なし（`evidence/11b_source_status.log`） |
| 全サブモジュール commit | `evidence/submodule_status.txt` |

`v1.16.0` は今回固定した基準版であり、最新版という主張ではありません。NuttX 以外のサブモジュールも `submodule_status.txt` の gitlink commit で照合します。

## 2. 保存内容

- `Dockerfile`: 実ビルドに使った Ubuntu 24.04 工具イメージ定義。
- `build-info.json`: 固定 commit、工具版、イメージ ID、成果物のサイズ・SHA-256、検証範囲。
- `artifacts/`: ELF、MAP、PX4 パッケージ、FC 用 BIN、補助 PX4 I/O 用 BIN の 5 成果物。
- `SHA256SUMS`: 5 成果物のハッシュ。
- `verify_artifacts.py`: Python 標準ライブラリのみの保存物照合。
- `evidence/`: 環境構築、初回失敗、成功ビルド、工具版、ソース状態、パッケージ metadata、最終検証の原本ログ一式。

## 3. 実測したビルド環境

| 項目 | 観測値 |
|---|---|
| 実行基盤 | Colima `dcu-px4`、QEMU、`linux/amd64` |
| コンテナ OS | Ubuntu 24.04.5 LTS |
| Docker イメージ | `dcu-px4:v1.16.0-ubuntu24.04-amd64` |
| Image ID | `sha256:c4cceb8fd5f221b8c8d5b4efb6954a7a97ca727e202370fc12bb664d7f6036d0` |
| 観測した Ubuntu base digest | `sha256:b70dd3c4c01054b2d52f59986b17a9b070612a0a8eee1bc8a8dde885bd120e18` |
| ARM GCC / G++ | 13.2.1 20231009 |
| GNU binutils | 2.42 |
| Python | 3.12.3 |
| CMake / Ninja | 3.28.3 / 1.11.1 |

根拠は `evidence/05_toolchain_versions.log` と `evidence/05_toolchain_setup_amd64.log` です。Image ID は当時のローカル環境を識別する記録で、他環境で同名タグを再構築した際の同一性を保証しません。

## 4. 再現手順

Git、Docker、十分なディスク容量が必要です。今回は Apple Silicon ホストで Colima の x86_64 VM を使いました。既存の Docker 環境を使う場合は、以降の `docker --context colima-dcu-px4` をその環境のコマンドへ置き換えます。

### 4.1 専用 VM の起動（今回と同じ方式）

```bash
colima start --profile dcu-px4 --arch x86_64 --cpu 4 --memory 6 --disk 30 --vm-type qemu
```

既存の同名 profile がある場合は設定変更の影響を確認してから起動します。他の Docker context や Docker Desktop の設定を変更する必要はありません。

### 4.2 固定ソースと依存の取得

空の専用作業ディレクトリで実行します。

```bash
git clone --filter=blob:none https://github.com/PX4/PX4-Autopilot.git
git -C PX4-Autopilot checkout 6ea3539157ca358c70a515878b77077af7d4611d
git -C PX4-Autopilot submodule update --init --recursive --depth 1 --recommend-shallow
git -C PX4-Autopilot/platforms/nuttx/NuttX/nuttx fetch --tags --filter=blob:none origin
```

最後の tag 取得は省略しません。浅い NuttX 履歴だけでは `nuttx-*` 版タグを解決できず、PX4 の版ヘッダー生成が失敗する場合があります。

次の commit を確認します。

```bash
git -C PX4-Autopilot rev-parse HEAD
git -C PX4-Autopilot/platforms/nuttx/NuttX/nuttx rev-parse HEAD
git -C PX4-Autopilot submodule status --recursive
```

### 4.3 工具イメージの構築

`Dockerfile` の build context はリポジトリ直下ではなく、固定 PX4 ソース内の `Tools/setup` です。これにより `ubuntu.sh` と `requirements.txt` を同じ固定ソースから読みます。

```bash
DCU_BASELINE=/path/to/DroneCore_Universal_stuff/firmware/baselines/px4-v1.16.0-fmu-v6c

docker --context colima-dcu-px4 build --platform linux/amd64 \
  -t dcu-px4:v1.16.0-ubuntu24.04-amd64 \
  -f "$DCU_BASELINE/Dockerfile" PX4-Autopilot/Tools/setup
```

### 4.4 既存ボードの基準ビルド

```bash
docker --context colima-dcu-px4 run --rm --platform linux/amd64 \
  -v "$PWD/PX4-Autopilot:/src" -w /src \
  dcu-px4:v1.16.0-ubuntu24.04-amd64 make px4_fmu-v6c_default
```

今回の成功ログは `evidence/06b_fmu_v6c_build.log`、終了コードは 0 です。末尾に `[1235/1237] Linking ... elf`、`[1237/1237] Creating ... px4` があります。初回失敗を示す `evidence/06_fmu_v6c_build.log` と混同しないでください。

再ビルド後の出力は `PX4-Autopilot/build/px4_fmu-v6c_default/` にあります。ホスト上のバイナリを実機へ書き込む手順はここでは扱いません。

## 5. 保存成果物の照合

設計リポジトリのルートで次を実行します。

```bash
python3 firmware/baselines/px4-v1.16.0-fmu-v6c/verify_artifacts.py
```

この検査は次を確認します。

1. `SHA256SUMS`、`build-info.json`、実ファイルの 5 件のサイズ・SHA-256 が一致すること。
2. `evidence/09_elf_evidence.json` の ELF サイズ・SHA-256、ELF32／ARM ヘッダーが一致すること。
3. PX4 パッケージの `board_id=56`、`magic=PX4FWv1`、`git_identity=v1.16.0`、固定 `git_hash` が一致すること。
4. package metadata と PX4 パッケージの対応項目、`image_size` と BIN の実サイズが一致すること。
5. PX4 パッケージ内の base64 `image` を復号し、さらに zlib 展開したバイト列が BIN と完全一致すること。パッケージ内画像は生 BIN ではなく zlib 圧縮されています。

| 保存ファイル | bytes | SHA-256 |
|---|---:|---|
| `artifacts/px4_fmu-v6c_default.elf` | 44,611,160 | `fe6870bc74dab557184f957cd17795f8800f0ebb91e2a91558d2fe4c197b6641` |
| `artifacts/px4_fmu-v6c_default.map` | 7,944,276 | `d7f9dcba4b61211a98bd046db3373630d985c8aeb61d2c645bfc2db5529474f1` |
| `artifacts/px4_fmu-v6c_default.px4` | 1,801,252 | `56df031b72b316db99725c4bb99582507836e3034191f71644822c222da8411b` |
| `artifacts/px4_fmu-v6c_default.bin` | 1,916,364 | `b3dfd959f65a4f542e5471de0210f5b5bf8ac7d2bd209d417c69d4aaa68a8b06` |
| `artifacts/px4_io-v2_default.bin` | 40,160 | `dd92e04c2b5f1f591f7943df4aaf318dabe6fef027156c92adae6096a0beccb5` |

## 6. 初回失敗と対処

`evidence/06_fmu_v6c_build.log` では `px_update_git_header.py` が NuttX 版タグを見つけられず `IndexError: list index out of range` となり、Ninja が停止しました。コンパイラーや上流ソースの不合格ではありません。

次を実行して版タグを取得し、NuttX commit が `886acbbdb4f061e5c0ce1a76afbcfa7cb7df9849` のままであることを確認して再ビルドしました。

```bash
git -C PX4-Autopilot/platforms/nuttx/NuttX/nuttx fetch --tags --filter=blob:none origin
```

取得記録は `evidence/06a_nuttx_fetch_tags.log`、成功記録は `06b` です。同様に `10b_px4_package_metadata.json` は `10` の補正版、`11b_source_status.log` は `11` の補正版です。原本保全のため旧ファイルも残しています。

## 7. 容量証拠の読み方

成功ログのリンカー集計は FLASH `1,916,364 B / 1920 KiB`（97.47%）、AXI_SRAM `61,964 B / 512 KiB`（11.82%）を表示しています。これはこの既存ボード・このビルドの静的配置情報であり、DCU 追加分の余裕や実行時最大使用量ではありません。

ELF ファイル長や LOAD セグメントの単純合算を Flash／RAM 実使用量とみなさないでください。LMA／VMA、領域重複、初期化データ、ゼロ初期化、予約領域、スタック・ヒープ、割り込み・最悪実行条件を別途評価します。`09_elf_evidence.json` の `flash_used_bytes`、`ram_used_bytes`、`runtime_headroom_bytes` が `null` なのはこの区別を保つためです。

## 8. 再現性の限界と未実施事項

`Dockerfile` は `ubuntu:24.04` を参照し、APT パッケージを全て版固定していません。そのため将来の再構築は依存版やビルド時刻が変わる可能性があり、5 成果物の byte-for-byte 一致は保証しません。再現結果はまず固定 commit・工具版・ログを比較し、差異があれば `build-info.json` と `evidence/` に記録します。今回の Image ID と base digest は監査用手がかりですが、配布可能な不変イメージの代替ではありません。

未実施: DCU 移植、ADC／TIM／DMA／IRQ／GPIO 所有権の確定、SITL、実機書き込み、通電、飛行、実時間負荷・安全・適合試験。既存 FMUv6C のビルド成功と DCU 対応完了を区別します。G1〜G8 と製造・通電・飛行 HOLD は変更していません。

次の再開位置は、この固定版を基準に DCU のボード定義と資源所有権を別途設計・検証することです。本 baseline の成果物を無検証で実機へ使用しないでください。
