# Hardware
ルートAGENTS.md、docs/SAFETY.md、docs/DESIGN.mdに従う。候補CSV、文書シート、仮外形を電気回路と区別。ピン・型番・ネット・正式フットプリントを一次資料で確認。変更時は関連データ・manifest・要件追跡を更新。製造出力禁止。

O-01〜03: 最終的に共用の1枚PCBを維持。長方形等を含む外形案、実装密度、電気/熱/機械制約を比較。既存の技術・参照回路を活用しつつ低部品数/総原価を目指す。人間が独立に再設計できるよう、部品候補・根拠・比較・仮定・検証・残件を docs/HUMAN_REDESIGN.md に沿って残す。正式製造設計ではない。

ADR-014 / REV-A-02〜03.5（2026-12-27）: 現行試作基準は `hardware/rev_a_candidate_d_spec/`・`hardware/kicad_rev_a_candidate_d/`（150部品・95×65mm 6層2oz・KiCad 8.0.9 CLI ERC/DRC 0違反・未配線参考配置）・`hardware/simulation/dcu_sim_harness/`。旧 `kicad_v0.3_review/` と `kicad_reconstructed_v0.3/` は比較履歴として保全。`REV-A-04` 人間レビュー・対話配線・試作製造承認まで製造出力（Gerber/Drill/CPL）禁止。
