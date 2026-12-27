#!/usr/bin/env python3
"""Static repository checks only. Never a hardware release or ERC/DRC pass."""
import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V3 = ROOT / "hardware/kicad_v0.3_review"
CAD = ROOT / "hardware/kicad_reconstructed_v0.3"
DATA = ROOT / "design_data"
REQ = ROOT / "docs/DroneCore_Universal_設計要件定義書_v0.1.md"
BINARY_SUFFIXES = {".elf", ".map", ".px4", ".bin"}
PREFIX = r"(?:SYS|FC|ESC|PWR|CHG|SNS|NET|CAM|NFR|SAF)"
GATES = {f"G{i}" for i in range(1, 9)}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def read_csv(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        require(reader.fieldnames is not None and set(fields) <= set(reader.fieldnames),
                f"{path.name}: unexpected header")
        rows = list(reader)
    require(rows and all(None not in row and all(v is not None for v in row.values())
                         for row in rows), f"{path.name}: invalid row width or empty table")
    return rows

def unique(seq, label):
    seq = list(seq)
    require(len(seq) == len(set(seq)), f"{label}: duplicate entry")
    return set(seq)

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()

def repo_path(value):
    p = ROOT / value
    require(not Path(value).is_absolute() and p.resolve().is_relative_to(ROOT.resolve()),
            f"unsafe path: {value}")
    require(p.is_file(), f"missing file: {value}")
    return p

def check_repository():
    required = ["README.md", "AGENTS.md", "CLAUDE.md", "ARCHITECTURE.md",
                "PLANS.md", "PROGRESS.md", "CHANGELOG.md", "CONTRIBUTING.md",
                "docs/INDEX.md", "docs/SAFETY.md", "docs/QUALITY_SCORE.md",
                "docs/TECH_DEBT.md", "hardware/AGENTS.md", "firmware/AGENTS.md",
                "project/artifact_manifest.json", "project/validation_gates.json",
                "project/feature_list.json", "project/known_issues.json"]
    for path in required:
        repo_path(path)
    manifest = read_json(ROOT / "project/artifact_manifest.json")["artifacts"]
    unique((r["path"] for r in manifest), "manifest")
    listed = {r["path"] for r in manifest}
    expected = {p.relative_to(ROOT).as_posix() for folder in (DATA, V3, CAD)
                for p in folder.rglob("*") if p.is_file() and
                p.suffix in {".csv", ".md", ".kicad_pcb", ".kicad_sch", ".kicad_pro"}}
    expected |= {REQ.relative_to(ROOT).as_posix(),
                 "docs/DroneCore_Universal_電子基板ハードウェア基本設計書_v0.1.md"}
    require(expected <= listed, f"manifest missing: {sorted(expected - listed)}")
    for item in manifest:
        path = item["path"]
        p = repo_path(path)
        require(p.stat().st_size > 0, f"empty artifact: {path}")
        if p.suffix not in BINARY_SUFFIXES:
            require("No readable content was found in this file" not in p.read_text(encoding="utf-8-sig"),
                    f"unreadable placeholder: {path}")
        # Use staged git blob identity: .gitattributes may normalize checkout CRLF.
        actual = git("rev-parse", ":" + path)
        require(actual == item["git_blob_sha1"], f"manifest hash mismatch: {path}")
        require(not git("diff", "--name-only", "--", path),
                f"unstaged design change: {path}")
    print(f"manifest: {len(manifest)} tracked design artifacts")

def pin_table(path):
    rows = read_csv(path, ["PinNo", "MCU_Pin", "Net_or_role"])
    numbers = unique((int(r["PinNo"]) for r in rows), path.name + " physical pin")
    require(numbers == set(range(1, 177)), f"{path.name}: expected pins 1..176")
    unique((r["MCU_Pin"] for r in rows if re.fullmatch(r"P[A-K]\d+(?:_C)?", r["MCU_Pin"])),
           path.name + " GPIO")
    return {int(r["PinNo"]): r for r in rows}

def check_pinout():
    pin_table(DATA / "DroneCore_Universal_H743_176pin_assignment_v0.1.csv")
    pins = pin_table(V3 / "STM32H743_176pins_v0.3_review.csv")
    af = read_csv(V3 / "PIN_AF_checked_39.csv", ["MCU_Pin", "Physical_Pin", "Alternate_Function"])
    require(len(af) == 39, "AF count expected 39")
    unique((int(r["Physical_Pin"]) for r in af), "AF pin")
    for r in af:
        require(pins[int(r["Physical_Pin"])]["MCU_Pin"] == r["MCU_Pin"], f"AF pin mismatch {r}")
    adc = read_csv(V3 / "ADC_DMA_resource_candidates_v0.3.csv", ["physical_pin", "pad", "analog_net"])
    names = unique((r["analog_net"] for r in adc), "ADC signal")
    expected = {f"M{i}_BEMF_{ph}" for i in range(1, 5) for ph in "ABC"}
    expected |= {f"M{i}_ISENSE" for i in range(1, 5)} | {"VBAT_SENSE", "IBAT_SENSE"}
    require(names == expected, "ADC signal set mismatch")
    unique((r["physical_pin"] for r in adc), "ADC physical pin")
    for r in adc:
        p = pins[int(r["physical_pin"])]
        require((p["MCU_Pin"], p["Net_or_role"]) == (r["pad"], r["analog_net"]),
                f"ADC pin/net mismatch: {r['analog_net']}")
    bemf = read_csv(V3 / "BEMF_12ch_measurement_contract_v0.3.csv", ["motor", "phase", "adc_net"])
    require(unique((r["adc_net"] for r in bemf), "BEMF net") ==
            {f"M{i}_BEMF_{ph}" for i in range(1, 5) for ph in "ABC"}, "BEMF set mismatch")
    for r in bemf:
        require(r["adc_net"] == f"M{r['motor']}_BEMF_{r['phase']}", "BEMF motor/phase mismatch")
    safe = read_csv(V3 / "ESC_Failsafe_Mapping_v0.3.csv",
                    ["Motor", "Signal_type", "MCU_raw", "Driver_safe"])
    unique((r["MCU_raw"] for r in safe), "failsafe raw")
    unique((r["Driver_safe"] for r in safe), "failsafe driver")
    require(len(safe) == 28, "failsafe count expected 28")
    netset = {r["Net_or_role"] for r in pins.values()}
    for motor in range(1, 5):
        group = [r for r in safe if r["Motor"] == str(motor)]
        require(Counter(r["Signal_type"] for r in group) ==
                {"INHx_PWM": 3, "INLx_ENABLE": 3, "ENABLE": 1}, f"M{motor}: failsafe grouping")
        require(all(r["MCU_raw"] in netset for r in group), f"M{motor}: raw net missing")
    print("pin tables: 176 each; AF 39; ADC 18; BEMF 12; failsafe 28 (table consistency only)")

def check_bom():
    rows = read_csv(DATA / "DroneCore_Universal_概算BOM_v0.1.csv",
                    ["RefDes", "Candidate_Part", "Qty", "UnitPrice_Low_JPY", "UnitPrice_High_JPY"])
    unique((r["RefDes"] for r in rows), "BOM reference group")
    for r in rows:
        qty = Decimal(r["Qty"])
        low, high = Decimal(r["UnitPrice_Low_JPY"]), Decimal(r["UnitPrice_High_JPY"])
        require(qty > 0 and qty == qty.to_integral_value(), f"invalid quantity: {r['RefDes']}")
        require(0 <= low <= high and r["Candidate_Part"].strip(), f"invalid BOM: {r['RefDes']}")
    print(f"BOM: {len(rows)} candidate rows, numeric range checks only")

def balanced(text):
    depth = 0
    quoted = escaped = False
    for ch in text:
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
        elif ch == '"':
            quoted = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0 and not quoted

def check_kicad():
    sch = sorted(CAD.glob("*.kicad_sch"))
    boards = sorted(CAD.glob("*.kicad_pcb"))
    projects = sorted(CAD.glob("*.kicad_pro"))
    require(len(sch) == 5 and len(boards) == len(projects) == 1, "review package file count")
    for p in sch + boards:
        s = p.read_text(encoding="utf-8-sig")
        require(s.lstrip().startswith("(kicad_sch" if p.suffix == ".kicad_sch" else "(kicad_pcb"),
                f"bad KiCad root: {p.name}")
        require(balanced(s), f"unbalanced KiCad syntax: {p.name}")
    read_json(projects[0])
    board = boards[0].read_text(encoding="utf-8")
    refs = re.findall(r'\(property "Reference" "([^"]+)"', board)
    require(len(refs) == 64 and len(set(refs)) == 64, "placement footprint count")
    require(not re.search(r"\((?:pad|segment|via|zone)\s", board),
            "placement-only baseline unexpectedly contains electrical objects")
    rows = read_csv(CAD / "PCB_PLACEMENT_v0.3_PL0.csv",
                    ["Reference","Center_X_mm","Center_Y_mm","Envelope_W_mm","Envelope_H_mm"])
    require(unique((r["Reference"] for r in rows), "placement ref") == set(refs), "PCB/CSV refs mismatch")
    rect = []
    for r in rows:
        x,y,w,h = (Decimal(r[k]) for k in
                   ("Center_X_mm","Center_Y_mm","Envelope_W_mm","Envelope_H_mm"))
        a,b,c,d = x-w/2, y-h/2, x+w/2, y+h/2
        require(w > 0 and h > 0 and 0 <= a < c <= 70 and 0 <= b < d <= 70,
                f"out of bounds: {r['Reference']}")
        for ra,rb,rc,rd,rref in rect:
            require(min(c,rc) <= max(a,ra) or min(d,rd) <= max(b,rb),
                    f"envelope overlap: {rref} / {r['Reference']}")
        rect.append((a,b,c,d,r["Reference"]))
    print("KiCad: structural and CSV envelope checks only; CLI parse/ERC/DRC NOT RUN")

def check_requirements():
    ids = re.findall(r"^\|\s*(" + PREFIX + r"-\d+)\s*\|", REQ.read_text(encoding="utf-8"), re.M)
    expected = unique(ids, "source requirement ID")
    rows = read_csv(ROOT / "docs/REQUIREMENTS_TRACEABILITY.csv",
                    ["requirement_id", "source", "design_reference", "gate_ids", "status", "evidence"])
    require(unique((r["requirement_id"] for r in rows), "trace IDs") == expected, "trace/source mismatch")
    for r in rows:
        repo_path(r["source"])
        repo_path(r["design_reference"])
        require(set(r["gate_ids"].split(";")) <= GATES, f"unknown trace gate {r}")
        require(r["status"] == "not_verified", "baseline trace status changed; human review required")
    data = read_json(ROOT / "project/validation_gates.json")
    require(unique((g["id"] for g in data["gates"]), "gate IDs") == GATES, "gate set mismatch")
    require(data["release"] == {"manufacturing":"HOLD","energization":"HOLD","flight":"HOLD"},
            "release HOLD changed; manual safety review required")
    for g in data["gates"]:
        require(g["status"] == "not_passed" and g["approval"] is None,
                "baseline gate status changed; human review required")
    features = read_json(ROOT / "project/feature_list.json")["features"]
    unique((f["id"] for f in features), "feature ID")
    for f in features:
        require(f["passes"] is False and set(f["gates"]) <= GATES, "feature gate/pass mismatch")
        for path in f["design"]:
            repo_path(path)
    issues = read_json(ROOT / "project/known_issues.json")["issues"]
    unique((i["id"] for i in issues), "issue ID")
    require(all(set(i["gates"]) <= GATES for i in issues), "unknown issue gate")
    print(f"requirements: {len(expected)} IDs; G1-G8 all not passed; release HOLD")

def check_bom_comparison():
    subprocess.run([sys.executable, str(ROOT / "scripts/test_bom_compare.py")], check=True)
    print("BOM comparison: regression/synthetic arithmetic checks only")

def check_research_audit():
    subprocess.run([sys.executable, str(ROOT / "scripts/research_audit.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts/test_research_audit.py")], check=True)

def check_elf_evidence():
    subprocess.run([sys.executable, str(ROOT / "scripts/test_elf_evidence.py")], check=True)

def check_manufacturing_cost():
    subprocess.run([sys.executable, str(ROOT / "scripts/test_manufacturing_cost_evidence.py")], check=True)

def check_dcu_resource_audit():
    subprocess.run([sys.executable, str(ROOT / "firmware/dcu/h743-review/scripts/test_dcu_resource_audit.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "firmware/dcu/h743-candidate-d-review/scripts/test_candidate_d_resource_audit.py")], check=True)
    print("DCU resource audit: table consistency only; no hardware, build, or safety approval")

def check_cp13_02_safety():
    subprocess.run([sys.executable, str(ROOT / "hardware/safety/cp13_02_candidate_d_safety/scripts/test_cp13_02_safety_audit.py")], check=True)
    print("CP13-02 safety audit: structural review only; G8 not passed, release HOLD")

def check_cp13_03_power():
    subprocess.run([sys.executable, str(ROOT / "hardware/power/cp13_03_x500_power_thermal/scripts/test_cp13_03_power_thermal.py")], check=True)
    print("CP13-03 power/thermal audit: analytical model check only; G4/G5 not passed, release HOLD")

def check_cp13_04_multi_fw():
    subprocess.run([sys.executable, str(ROOT / "firmware/dcu/cp13_04_multi_fw_am32/scripts/test_cp13_04_multi_fw.py")], check=True)
    print("CP13-04 3FW/AM32 audit: pinned source & GPL-3.0 check only; DCU port unbuilt, G3 not passed")

def check_cp13_05_bom_cost():
    subprocess.run([sys.executable, str(ROOT / "scripts/test_cp13_05_bom_cost.py")], check=True)
    print("CP13-05 BOM cost audit: partial IC arithmetic check only; formal quote & G6 not passed")

def check_rev_a_02_spec():
    subprocess.run([sys.executable, str(ROOT / "hardware/rev_a_candidate_d_spec/scripts/test_rev_a_02_spec.py")], check=True)
    print("REV-A-02 prototype spec audit: structural review only; ERC/DRC & manufacturing HOLD")

def check_rev_a_03_kicad():
    subprocess.run([sys.executable, str(ROOT / "hardware/kicad_rev_a_candidate_d/scripts/test_rev_a_03_kicad.py")], check=True)
    print("REV-A-03 KiCad 8 reference audit: ERC/DRC 0 violations (unrouted reference placement); manufacturing HOLD")

def check_rev_a_sim_harness():
    subprocess.run([sys.executable, str(ROOT / "hardware/simulation/dcu_sim_harness/scripts/test_rev_a_sim_harness.py")], check=True)
    print("REV-A-03.5 simulation harness audit: ngspice error-band checks only; G1-G8 not passed, release HOLD")

CHECKS = {"repository":check_repository, "pinout":check_pinout,
          "bom":check_bom, "kicad":check_kicad, "requirements":check_requirements,
          "bom_comparison":check_bom_comparison, "research_audit":check_research_audit,
          "elf_evidence":check_elf_evidence, "manufacturing_cost":check_manufacturing_cost,
          "dcu_resource_audit":check_dcu_resource_audit, "cp13_02_safety":check_cp13_02_safety,
          "cp13_03_power":check_cp13_03_power, "cp13_04_multi_fw":check_cp13_04_multi_fw,
          "cp13_05_bom_cost":check_cp13_05_bom_cost, "rev_a_02_spec":check_rev_a_02_spec,
          "rev_a_03_kicad":check_rev_a_03_kicad, "rev_a_sim_harness":check_rev_a_sim_harness}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=CHECKS)
    args = parser.parse_args()
    errors = []
    for name, check in CHECKS.items():
        if args.only and name != args.only:
            continue
        try:
            check()
        except (ValueError, OSError, KeyError, TypeError, ArithmeticError,
                csv.Error, subprocess.CalledProcessError) as exc:
            errors.append((name, str(exc)))
            print(f"FAIL {name}: {exc}", file=sys.stderr)
    print("STATIC CHECKS " + ("FAILED" if errors else "PASSED") +
          " — not an electrical or safety approval.")
    return int(bool(errors))

if __name__ == "__main__":
    sys.exit(main())
