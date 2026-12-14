# 初期Arduinoの公開方針調査
2026-12-14 / 公開Web一次資料を参照。DCUへの適用は提案であり法的判断ではない。

| 資料 | 確認事項 | DCUへの示唆（AI提案） |
|---|---|---|
| Arduino Blog, David Mellis, 2007-10-22 | DiecimilaとBTの編集可能なEagle回路図・PCBをCC Attribution Share-Alikeで公開。派生基板の作成を歓迎し、ガイドも公開 | KiCad原本と改変可能な資料を公開、第三者による派生開発を歓迎 |
| Arduino旧ハードウェア資料 | 旧参照設計にCC BY-SA 2.5の記載 | 当時の共有継承の思想を参考にする。古いライセンスを機械的に採用しない |
| Arduino現行ライセンス説明・商標方針 | Arduino設計を基にした派生製品の商用配布を許容し、該当ライセンスに従ったCAD/BOM公開を求める。名称・ロゴを別に扱う | 設計の自由と公式製品の識別を両立 |
| OSHWA定義 | 改変可能な設計原本、製造・改変・販売の自由を含む | PDFだけでなく原本を公開。非商用限定を付けない方向 |
| CERN OHL v2 | ハードウェア用にP/W/Sの3種を提供 | 初期Arduinoの共有継承の思想に近いSを第一候補。W/Pも比較し最終選定は別 |

## 出典
- https://blog.arduino.cc/2007/10/22/arduino-diecimila-reference-design-now-available/
- https://docs.arduino.cc/retired/other/hardware-pictures
- https://support.arduino.cc/hc/en-us/articles/4415094490770-Licensing-for-products-based-on-Arduino
- https://www.arduino.cc/en/trademark
- https://oshwa.org/resources/open-source-hardware-definition/
- https://oshwa.org/resources/sharing-best-practices/
- https://ohwr.org/cernohl/
- https://ohwr.org/licences/
- https://docs.px4.io/main/en/contribute/licenses
- https://github.com/ArduPilot/ardupilot/blob/master/README.md
- https://github.com/betaflight/betaflight

調査範囲は公開・ライセンス方針。各FWの対象版、依存関係、条文の個別適用は未精査。Arduinoの成功要因を公開だけに帰属させない。Arduino互換性・商標利用・OSI/OSHWA認証を主張しない。
