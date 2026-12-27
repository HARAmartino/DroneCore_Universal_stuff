#!/usr/bin/env python3
"""DroneCore Universal Reusable Hardware Simulation Unit-Test Harness (PCBUnit-inspired).

Executes real ngspice batch simulations across nominal, finer-timestep, and worst-case
tolerance corners, computes deterministic Error Bands, and grades each test as:
  - SATISFIED      : entire error band lies within the frozen Oracle limit
  - VIOLATED       : entire error band lies outside the frozen Oracle limit
  - NOT_YET_KNOWN  : error band straddles the limit -> handed off to Bench Plan (Stage 1-4)

REVIEW ONLY: Simulation pass is NOT a hardware gate (G1-G8) or manufacturing approval.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HARNESS_DIR = Path(__file__).resolve().parent
METRIC_RE = re.compile(r"^METRIC\s+([A-Za-z0-9_]+)=([^\s]+)\s*$", re.M)


def run_ngspice(netlist_text: str) -> dict[str, float]:
    """Run ngspice in batch mode and extract METRIC key=value floats."""
    if not shutil.which("ngspice"):
        raise RuntimeError("ngspice CLI not found in PATH")
    with tempfile.TemporaryDirectory(prefix="dcu_ngspice_") as td:
        cir = Path(td) / "test.cir"
        cir.write_text(netlist_text, encoding="utf-8")
        proc = subprocess.run(
            ["ngspice", "-b", str(cir)],
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        combined = proc.stdout + "\n" + proc.stderr
        metrics: dict[str, float] = {}
        for m in METRIC_RE.finditer(combined):
            metrics[m.group(1)] = float(m.group(2))
        if proc.returncode != 0 or not metrics:
            raise RuntimeError(
                f"ngspice failed (rc={proc.returncode}) or no METRIC parsed.\nOutput tail:\n{combined[-1200:]}"
            )
        return metrics


def grade_error_band(band_low: float, band_high: float, direction: str, limit: float) -> str:
    if direction == "<=":
        if band_high <= limit:
            return "SATISFIED"
        if band_low > limit:
            return "VIOLATED"
        return "NOT_YET_KNOWN"
    if direction == ">=":
        if band_low >= limit:
            return "SATISFIED"
        if band_high < limit:
            return "VIOLATED"
        return "NOT_YET_KNOWN"
    raise ValueError(f"Unsupported oracle direction: {direction}")


def run_suite(spec_path: Path, out_dir: Path) -> dict:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    ngspice_ver = subprocess.check_output(["ngspice", "--version"], text=True).splitlines()[1].strip()
    out_dir.mkdir(parents=True, exist_ok=True)

    results = []
    flat_runs = []

    for test in spec["tests"]:
        tid = test["test_id"]
        tpl_path = HARNESS_DIR / test["netlist_template"]
        tpl_text = tpl_path.read_text(encoding="utf-8")
        metric_key = test["oracle"]["metric"]
        limit = float(test["oracle"]["limit"])
        direction = test["oracle"]["direction"]
        real_margin = float(test["real_world_margin"])

        # 1. Nominal run
        nom_params = dict(test["nominal_params"])
        nom_metrics = run_ngspice(tpl_text.format(**nom_params))
        nom_val = nom_metrics[metric_key]
        flat_runs.append({
            "test_id": tid, "run_type": "nominal", "run_name": "nominal",
            "metric": metric_key, "value": f"{nom_val:.6f}", "unit": test["oracle"]["unit"],
            "all_metrics_json": json.dumps(nom_metrics, sort_keys=True),
        })

        # 2. Finer timestep run (numerical error estimate)
        finer_params = {**nom_params, **test["finer_params"]}
        finer_metrics = run_ngspice(tpl_text.format(**finer_params))
        finer_val = finer_metrics[metric_key]
        num_err = abs(finer_val - nom_val)
        flat_runs.append({
            "test_id": tid, "run_type": "finer", "run_name": "finer_timestep",
            "metric": metric_key, "value": f"{finer_val:.6f}", "unit": test["oracle"]["unit"],
            "all_metrics_json": json.dumps(finer_metrics, sort_keys=True),
        })

        # 3. Tolerance corner runs
        corner_vals = [nom_val]
        corner_records = []
        for c in test["corners"]:
            cname = c["name"]
            c_params = {**nom_params, **{k: v for k, v in c.items() if k != "name"}}
            c_metrics = run_ngspice(tpl_text.format(**c_params))
            c_val = c_metrics[metric_key]
            corner_vals.append(c_val)
            corner_records.append({"name": cname, "value": c_val, "all_metrics": c_metrics})
            flat_runs.append({
                "test_id": tid, "run_type": "corner", "run_name": cname,
                "metric": metric_key, "value": f"{c_val:.6f}", "unit": test["oracle"]["unit"],
                "all_metrics_json": json.dumps(c_metrics, sort_keys=True),
            })

        # 4. Deterministic PCBUnit Error Band & 3-state verdict
        raw_low = min(corner_vals)
        raw_high = max(corner_vals)
        band_low = raw_low - num_err - real_margin
        band_high = raw_high + num_err + real_margin
        verdict = grade_error_band(band_low, band_high, direction, limit)

        # Check if error band would straddle even without real_world_margin
        verdict_no_margin = grade_error_band(raw_low - num_err, raw_high + num_err, direction, limit)

        results.append({
            "test_id": tid,
            "name": test["name"],
            "category": test["category"],
            "simulator": "ngspice",
            "requirements": test["requirements"],
            "severity": test["severity"],
            "oracle": test["oracle"],
            "nominal_value": round(nom_val, 6),
            "finer_value": round(finer_val, 6),
            "numerical_error": round(num_err, 6),
            "real_world_margin": real_margin,
            "raw_corner_range": [round(raw_low, 6), round(raw_high, 6)],
            "error_band": [round(band_low, 6), round(band_high, 6)],
            "verdict": verdict,
            "verdict_without_real_margin": verdict_no_margin,
            "bench_handoff_required": verdict != "SATISFIED",
            "bench_stage": test["bench_stage"],
            "bench_tp": test["bench_tp"],
            "corners": corner_records,
            "nominal_all_metrics": nom_metrics,
        })

    summary = {
        "schema_version": 1,
        "board_revision": spec["board_revision"],
        "review_only": True,
        "approved_for_manufacturing": False,
        "release_status": spec["release_status"],
        "simulator_version": ngspice_ver,
        "spec_file": str(spec_path.relative_to(HARNESS_DIR)),
        "counts": {
            "total": len(results),
            "SATISFIED": sum(1 for r in results if r["verdict"] == "SATISFIED"),
            "VIOLATED": sum(1 for r in results if r["verdict"] == "VIOLATED"),
            "NOT_YET_KNOWN": sum(1 for r in results if r["verdict"] == "NOT_YET_KNOWN"),
        },
        "results": results,
    }

    (out_dir / "sim_results_rev_a.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    with (out_dir / "sim_runs_rev_a.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["test_id", "run_type", "run_name", "metric", "value", "unit", "all_metrics_json"])
        w.writeheader()
        w.writerows(flat_runs)

    # Render Japanese Markdown report
    md_lines = [
        f"# DroneCore Universal {spec['board_revision']} 回路シミュレーション検証レポート",
        "",
        f"- 実行シミュレータ: `{ngspice_ver}`（実バッチ実行・公差コーナー＋刻み細分化による誤差帯3値判定）",
        "- 判定基準: [specs/sim_limits_rev_a.json](../specs/sim_limits_rev_a.json)（PCBUnit型凍結Oracle）",
        "- 状態: **REVIEW ONLY — 製造・通電・飛行 `HOLD`。本結果は G1〜G8 実機合格の代替ではない。**",
        "",
        "## 1. サマリー（3値機械判定結果）",
        "",
        "| ID | 対象回路 | 指標 | 公称値 | 公差コーナー範囲 | 誤差帯（数値誤差＋実機マージン込） | 限界値（Oracle） | 判定 | ベンチ引継ぎ |",
        "|---|---|---|---:|---|---|---|---|---|",
    ]
    for r in results:
        u = r["oracle"]["unit"]
        lim_str = f"{r['oracle']['direction']} {r['oracle']['limit']} {u}"
        c_rng = f"{r['raw_corner_range'][0]:.3f} .. {r['raw_corner_range'][1]:.3f} {u}"
        eb = f"{r['error_band'][0]:.3f} .. {r['error_band'][1]:.3f} {u}"
        bh = f"**要実測 ({r['bench_stage']} / {r['bench_tp']})**" if r["bench_handoff_required"] else f"実機確認推奨 ({r['bench_stage']})"
        md_lines.append(
            f"| `{r['test_id']}` | {r['name']} | `{r['oracle']['metric']}` | {r['nominal_value']:.3f} {u} | {c_rng} | {eb} | {lim_str} | **`{r['verdict']}`** | {bh} |"
        )

    md_lines += [
        "",
        "## 2. 判定サマリーと次のアクション",
        f"- `SATISFIED`（誤差帯全体が限界内）: **{summary['counts']['SATISFIED']} 件**",
        f"- `VIOLATED`（誤差帯全体が限界超過 — 設計修正必須）: **{summary['counts']['VIOLATED']} 件**",
        f"- `NOT_YET_KNOWN`（誤差帯が限界を跨ぐ — 実機ベンチ計測へ引継ぎ）: **{summary['counts']['NOT_YET_KNOWN']} 件**",
        "",
        "### 再実行方法（今後の改版・派生機での再利用）",
        "```bash",
        "python3 hardware/simulation/dcu_sim_harness/run_sim_suite.py --spec hardware/simulation/dcu_sim_harness/specs/sim_limits_rev_a.json",
        "```",
    ]
    (out_dir / "SIM_REPORT_REV_A.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, default=HARNESS_DIR / "specs/sim_limits_rev_a.json")
    parser.add_argument("--out", type=Path, default=HARNESS_DIR / "verification")
    args = parser.parse_args()
    summary = run_suite(args.spec, args.out)
    print(json.dumps(summary["counts"], indent=2))


if __name__ == "__main__":
    main()
