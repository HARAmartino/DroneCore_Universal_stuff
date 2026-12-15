# ChatGPT（GPT-6.2）調査まとめ — CP-11 基準ビルド・非実機検証の可否 r01
2026-12-16 JST / design baseline e3580fdbfa9809b3447e768740f3bb50d1117128 / status: partial
同一モデルの先行調査。R-001独立報告に加えない。CP-06の固定版を維持。公開Web検索・GitHub固定ref取得、作業コンテナでの環境調査・一般的なホストELFのコンパイル、GitHub静的CI用テスト追加を実施。実際のFC/ESC FWビルド、SITL、DCU移植、実機、FW書込は未実施。FC-001/005、ESC-002、G1/G3、RISK-02に関連。製造・通電・飛行HOLD。

## 1. 実行環境
作業コンテナで command -v、python3 --version、git --version、gcc --version、readelf --version を実行。
| ツール | 観測結果 |
|---|---|
| Python | 3.13.5 |
| Git | 2.47.3 |
| GCC (host) | Debian 14.2.0-19、14.2.0 |
| GNU readelf (host) | 2.44 |
| CMake / Ninja / make | PATH上に存在、版未取得 |
| arm-none-eabi-gcc / arm-none-eabi-size | PATH上にない |
| Docker / Podman | PATH上にない |
| 上流Git直接取得 | 失敗 |
実コマンド: timeout 12 git ls-remote https://github.com/PX4/PX4-Autopilot.git refs/tags/v1.16.0
実出力: fatal: unable to access 'https://github.com/PX4/PX4-Autopilot.git/': Could not resolve host: github.com
これは当該コンテナの観測であり、ユーザーPCやGitHub Actionsのネットワーク全般が利用不能という意味ではない。接続済みGitHubツールの単一ファイル取得は成功。全ソースとサブモジュールの作業コピーは未構築。依存をインストールしたり、外部ビルドサービスを起動したりはしていない。

## 2. 基準版・ビルド入口の確認
| 対象 | 参照版/既存ボード | 根拠と未実行のビルド入口 | 未取得 |
|---|---|---|---|
| PX4 | v1.16.0 / FMUv6C | 公式v1.16ガイドの make px4_fmu-v6c_default。固定Tools/setup/ubuntu.shがARM GCCを指定 | 全commit/gitlink、依存、ELF/map、実行ログ |
| ArduPilot | Copter-4.6.3 / Pixhawk6C | 固定BUILD.mdはwaf configureとwaf copter。既存hwdefに基づく対象指定はPixhawk6C候補。固定セットアップはgcc-arm-none-eabi-10-2020-q4-majorを記載 | ChibiOS等の全gitlink、実環境、ELF/map、実行ログ |
| Betaflight | 4.5.2 / MATEKH743 | 固定mk/config.mkとMakefileからconfig repoの別取得、CONFIG_DIR、CONFIG、ELF/map出力定義を確認。既存config参照18e0321との組合せは未検証 | 本体/設定/依存の完全固定、ビルドオプション、ELF/map |
| AM32 | v2.22 / G071ファミリー | 固定MakefileにG071ビルドファミリー、ターゲット選択機構。特定ボードの選定は未決 | 対象回路に適合するターゲット、依存・ELF/map・ライセンス確認 |
全行not_run。参照版は最新版の主張ではない。Betaflightのmake configsは既存configをpullする記述があり、再現性のため無条件更新せず固定refと作業コピーの状態を照合する。PX4の公式v1.16 UbuntuガイドはUbuntu 22.04/24.04を記載。ArduPilotとのコンパイラ差があるため全FWで一つのコンパイラ版を仮定しない。インストールやビルド手順は各上流の固定版をレビューした独立環境で実施する。BluejayはCP-06の権利・対象未確認のまま。
SITL: 上流の非実機シミュレーションはホスト依存・固定版・モデル・再現ログが必要。既存FCのシミュレーションはDCUの実時間資源競合・電力段・安全を証明しない。今回はSITL起動なし。

## 3. 実行した一般的なホストELF確認（FWではない）
一時ディレクトリに static int storage[16]; int main(void) { return storage[0]; } のCソースを作成し、gcc -O0でホスト用ELFを生成。readelf -h、readelf -lW、sizeを実行し一時ファイルを削除した。
実結果: ELF64、DYN（PIE）、AMD x86-64。GNU sizeのtext=1217、data=528、bss=96 bytes。LOAD 4本、file/memory sizeの組は (0x5f0,0x5f0), (0x141,0x141), (0xfc,0xfc), (0x210,0x280)。これはホスト用の一般プログラムであり、ARMメモリ使用量に転用しない。
追加した [elf_evidence.py](../../scripts/elf_evidence.py) はGNU readelfを読み取り専用で呼び、ELFハッシュ/ファイルサイズ/ヘッダ/LOADのファイルオフセット・物理/仮想アドレス・ファイル/メモリ長・属性をJSON化する。実行済みホスト確認はGNUツール直接実行であり、この追加スクリプト自体の検証は既存CIで行う。[test_elf_evidence.py](../../scripts/test_elf_evidence.py) は合成LOAD行、不正入力、ホストELFを検査する6テスト（ホストツールなしなら1件skip）。
利用例: python3 scripts/elf_evidence.py /path/to/reference.elf
注意: ELFファイル長はFlash容量ではない。LOADのfile_bytesとmemory_bytesの単純合算をFlash/RAM使用量としない。LMA/VMA、領域重複、予約領域、初期化データ、ゼロ初期化、メモリバンク、リンカーマップ、実行時スタック/ヒープ、割り込み時・最悪条件を別途評価。ツールはflash_used_bytes、ram_used_bytes、runtime_headroom_bytesをnullのまま出力する。出力は参考用で、実行可能なFWの生成・書込・機体操作は行わない。

## 4. 次の基準ビルドで保存すべき証拠
- 上流の完全commit、サブモジュール、設定版、変更なしの状態、ビルド環境/コンパイラ・依存・オプション。
- コマンドと終了コード、全ログ、ELFとmapのハッシュ、各リンカー領域/予約と静的配置の照合。公開バイナリを使う場合は自作ビルドと区別する。
- 実行時の容量・CPU・タイミングは別の検証。未取得を0としない。
- DCU向け追加処理の容量と資源競合は未確定。既存基準ビルドの合格をDCU対応・G1/G3合格にしない。
基準版の実Flash/RAM使用量、残容量、実行時最大負荷は全対象unknown。CP-11部分実施。RISK-02はopen。

## 5. 出典（2026-12-16 JST）
公開公式ガイドの検索取得: https://docs.px4.io/v1.16/en/dev_setup/dev_env_linux_ubuntu ; https://docs.px4.io/v1.16/en/dev_setup/building_px4 ; https://ardupilot.org/dev/docs/building-setup-linux.html ; https://betaflight.com/docs/wiki/release/Betaflight-4-5-Release-Notes ; https://betaflight.com/docs/development/manufacturer/creating-configuration 。ローリング文書は固定版の完全証明としない。
GitHub固定refから今回取得したファイルとblob:
| repo/ref/path | blob |
|---|---|
| PX4/PX4-Autopilot / v1.16.0 / Tools/setup/ubuntu.sh | e641a82da3abb3ae6a88259ba0fc1578975ece01 |
| ArduPilot/ardupilot / Copter-4.6.3 / BUILD.md | 4a221bef832f1666effa939d12edcddc3c495a96 |
| ArduPilot/ardupilot / Copter-4.6.3 / Tools/environment_install/install-prereqs-ubuntu.sh | 26e184b62848b2ff10c3b32953483b6d47b2dd41 |
| betaflight/betaflight / 4.5.2 / mk/config.mk | b5171869be168e92f159ce0f763a94ac80b56a4a |
| betaflight/betaflight / 4.5.2 / Makefile | 18fbdc8245961ba889fb8cbf55c66497abfca335 |
| am32-firmware/AM32 / v2.22 / Makefile | 64de5882beb8cf117e432eb15748a33a0f762a4b |
CP-06の既存上流台帳と併読。GitHubのファイル内容・検索結果の確認は全依存の実行検証ではない。新規CIは既存静的検証へのテスト追加に限定。CP-12は他モデル報告待ち、CP-13は人間判断待ち。CP-01/04〜09の残件は引き続き独立に調査できる。安全ゲート、要求、既存報告、採用判断を変更しない。
