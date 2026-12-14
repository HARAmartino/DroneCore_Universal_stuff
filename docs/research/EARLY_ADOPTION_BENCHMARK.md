# 初期普及の比較調査
2026-12-14 / 公開資料からの調査とAI提案。販売・公開・実機承認ではない。

| 事例 | 確認できた経緯 | DCUへの示唆（提案） |
|---|---|---|
| Arduino | 2005年頃、教育現場の安価で簡単な電子工作環境として出発。Wiringの先行成果を活用。IEEE Spectrumの2011年取材では当初の目標価格は30 USD。2007年8月のDiecimilaは1万枚の節目、同年10月に編集可能な設計をCC BY-SAで公開。2010年のUNOまで利用者体験を改良。 | 既存OSS開発者と初期検証し、設定・復旧・資料の障壁を減らす。公開と利用者の成功体験を両立。 |
| Raspberry Pi | 2012年2月29日、35 USDのModel Bを愛好家・開発者・教育関係者向けに先行発売。RS/Premier Farnellとの製造・流通協業、初回一人一台、後の教育向け展開。 | 需要と生産能力に応じ段階化。現行価格目標の成立性や販売条件を別に評価。 |
| Crazyflie | 2009年頃の試作、2010年の動画公開、2011年会社設立、2013年初代販売。2.0は拡張端子を備える。 | 動作実証と公開開発資産、拡張機能が研究/開発者に価値。DCUでは既存機体を活用し、専用機体販売を前提にしない。 |
| ESP8266 | 2013年量産発表。2016年にはArduino、NodeMCU、MicroPython等のコミュニティ資産が紹介されている。 | 独自開発環境への囲い込みを避け、既存FW・ツールに移植しやすい基板にする。 |
| Pixhawk | 公開参照設計・標準仕様を複数メーカーが実装。公開会議による仕様開発。 | 既存規格を優先し、共通仕様と公式基板を区別。適合確認と上流への貢献。 |

## DCUへの適用案（未承認、対話5-5反映）
初期販売対象は学生・ライトな電子工作愛好家。専門ドローン開発者・研究者は後期市場。以下の技術検証の協力者は販売対象と別であり、初心者への展開を後回しにする提案ではない。
1. 既存PX4/ArduPilot/BetaflightやOSS機体の開発者と、設計資料・シミュレーション・移植条件をレビュー。実機は人間承認・安全ゲート通過後のみ。
2. 公式基板の成立性、対応機体の差分、初回設定・診断・復旧資料を整備。公開前レビュー後に編集可能な原本を提供する案。
3. 初期の少量生産・検証配布の条件を決め、実際の価格・歩留まり・サポート負担・需要を測定。初期対象の学生・ライト層に検証済み構成と説明を用意する。
4. 量産・流通、第三者の実装、上流対応を段階的に検討。現行100〜150 USD程度・可能なら30 USD程度の目標を評価。旧10〜15 USDは撤回。初期価格例外、配布費、数量、資金調達は未承認。

歴史的事例は現在のDCUの採算性や需要の証明ではない。初期Arduinoの30 USDは当時の目標であり、DCUにそのまま適用しない。

## 出典（2026-12-14参照）
- https://spectrum.ieee.org/the-making-of-arduino
- https://blog.arduino.cc/2021/12/09/one-board-to-rule-them-all-history-of-the-arduino-uno/
- https://blog.arduino.cc/2007/08/11/arduino-diecimila-new-improvements-to-commemorate-10000-boards/
- https://blog.arduino.cc/2007/10/22/arduino-diecimila-reference-design-now-available/
- https://www.raspberrypi.com/news/the-raspberry-pi-launch/
- https://www.raspberrypi.com/news/and-breathe/
- https://store.bitcraze.io/pages/about-us
- https://www.espressif.com/en/news/espressif-systems-announces-volume-production-integrated-80211bgn-wi-fi-soc
- https://www.espressif.com/en/node/719
- https://docs.px4.io/main/en/hardware/reference_design
- https://pixhawk.org/sig/

初期Arduinoの歴史はWiringの貢献を含む。各事例の成功要因を単一の要素に帰属させない。G1〜G8未合格・製造/通電/飛行HOLD維持。

## 対話6の補足
本人はYouTubeの自作動画を初期対象の興味のきっかけとして想定。動画から元OSS機体の資料とDCU差分ガイドへ誘導する方式を検討する（AI提案）。具体的な動画の調査、制作者との連携、宣伝効果の検証は未実施。

## 対話7の補足（O-17）
本人はYouTube/X等の既存オンラインコミュニティを中心とし、学内・授業・ワークショップ等の対面での教材利用も想定。作品持ち寄り型の同人展示会はアイデア。既存媒体での作例紹介、教育現場で再利用できる資料、展示での交流を検討する案。具体的な活動・イベント・教育機関の調査、提携、主催、予算、効果検証は未実施・未承認。
