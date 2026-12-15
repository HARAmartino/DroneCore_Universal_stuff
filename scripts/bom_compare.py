#!/usr/bin/env python3
"""CP-03: review-only BOM scenario aggregation. Python 3.10+, no dependencies."""
import argparse
import csv
import datetime
import json
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = """scenario_id configuration batch_boards basis cost_scope currency
operating_condition power_boundary line_id block_id coverage_ids item qty_per_board
qty_basis cost_category cost_allocation price_kind price_tier_qty price_date price_source
price_low price_high mass_g mass_source power_w power_accounting power_source""".split()
META = FIELDS[:8]
CATEGORIES = {"part", "pcb", "assembly", "programming", "test", "nre", "fixture",
              "other_manufacturing", "legacy_assembly_test"}
PRICE_KINDS = {"legacy_display", "legacy_budget", "estimate", "catalog", "quote",
               "unknown", "na"}
POWER = {"board_input_partition", "load_only", "unknown"}
BASES = {"legacy", "research", "synthetic"}
MISSING = {"unknown", "na"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def number(value):
    if value in MISSING:
        return value
    try:
        n = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"not a number: {value}") from exc
    require(n.is_finite() and n >= 0, f"invalid nonnegative number: {value}")
    return n


def integer(value):
    n = number(value)
    require(isinstance(n, Decimal) and n > 0 and n == n.to_integral_value(),
            f"expected positive integer: {value}")
    return int(n)


def source(value):
    return bool(value.strip()) and value not in MISSING


def read_rows(path, fields):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        require(reader.fieldnames is not None
                and len(reader.fieldnames) == len(set(reader.fieldnames))
                and set(fields) <= set(reader.fieldnames), "invalid CSV header")
        rows = list(reader)
    require(rows and all(None not in r and None not in r.values() for r in rows),
            "empty CSV or invalid row width")
    return rows


def write_rows(rows, stream):
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


def legacy_rows(path):
    fields = ["source_row", "refdes", "candidate_part", "qty_legacy", "block_id",
              "unit_low_jpy_legacy", "unit_high_jpy_legacy", "price_source_legacy",
              "quantity_basis"]
    result = []
    for r in read_rows(path, fields):
        ref = r["refdes"]
        require(r["price_source_legacy"] in {"販売表示", "予算"}, "unknown legacy price type")
        require(r["quantity_basis"] in {"個別", "一式", "複合"}, "unknown legacy qty basis")
        service = ref == "ASSY"
        result.append(dict(
            scenario_id="legacy-v01", configuration="legacy-v01",
            batch_boards="unknown", basis="legacy",
            cost_scope="legacy_parts_pcb_assembly_only", currency="JPY",
            operating_condition="unknown", power_boundary="unknown",
            line_id=ref, block_id=r["block_id"], coverage_ids="legacy:" + ref,
            item=r["candidate_part"], qty_per_board=r["qty_legacy"],
            qty_basis="service" if service else ("each" if r["quantity_basis"] == "個別" else "bundle"),
            cost_category="legacy_assembly_test" if service else ("pcb" if ref == "PCB" else "part"),
            cost_allocation="per_unit",
            price_kind="legacy_display" if r["price_source_legacy"] == "販売表示" else "legacy_budget",
            price_tier_qty="unknown", price_date="unknown",
            price_source=f"{Path(path).as_posix()}#source_row={r['source_row']}",
            price_low=r["unit_low_jpy_legacy"], price_high=r["unit_high_jpy_legacy"],
            mass_g="na" if service else "unknown",
            mass_source="service_not_board_mass" if service else "unknown",
            power_w="na" if service else "unknown",
            power_accounting="na" if service else "unknown",
            power_source="service_not_board_power" if service else "unknown"))
    return result


def metric_summary(entries, dimensions):
    """entries: (line_id, tuple[Decimal,...] or unknown/na)."""
    known = [v for _, v in entries if isinstance(v, tuple)]
    missing = [k for k, v in entries if v == "unknown"]
    excluded = [k for k, v in entries if v == "na"]
    subtotal = [str(sum((v[i] for v in known), Decimal(0))) for i in range(dimensions)] if known else None
    return {"known_rows": len(known), "unknown_lines": missing, "na_lines": excluded,
            "known_subtotal": subtotal, "total_for_listed_rows": subtotal if not missing else None,
            "complete_for_listed_rows": bool(known) and not missing}


def summarize_scenario(rows):
    meta = {k: rows[0][k] for k in META}
    sid = meta["scenario_id"]
    require(all(meta.values()), f"{sid}: empty scenario metadata")
    require(meta["basis"] in BASES, f"{sid}: invalid basis")
    require(re.fullmatch("[A-Z]{3}", meta["currency"]), f"{sid}: invalid currency")
    require(meta["power_boundary"] in POWER, f"{sid}: invalid power boundary")
    batch = meta["batch_boards"]
    if batch == "unknown":
        require(meta["basis"] == "legacy", "unknown batch allowed only for legacy")
    else:
        batch = integer(batch)
    seen, covered = set(), set()
    groups = defaultdict(list)
    blocks = defaultdict(list)
    mass, power, cost = [], [], []
    evidence = Counter()
    for r in rows:
        require(all(r.get(k, "").strip() for k in FIELDS), f"{sid}: blank field; use unknown/na")
        require(all(r[k] == v for k, v in meta.items()), f"{sid}: inconsistent scenario conditions")
        key = r["line_id"]
        require(key not in seen, f"{sid}: duplicate line {key}")
        seen.add(key)
        atoms = r["coverage_ids"].split(";")
        require(all(re.fullmatch(r"[A-Za-z0-9_.:/-]+", a) and a not in MISSING for a in atoms) and
                len(atoms) == len(set(atoms)) and not covered.intersection(atoms),
                f"{sid}: duplicate/overlapping coverage {key}")
        covered.update(atoms)
        require(re.fullmatch(r"FB(?:0[1-9]|1[0-2])", r["block_id"]), f"{key}: invalid block")
        qty = integer(r["qty_per_board"])
        require(r["qty_basis"] in {"each", "bundle", "service"}, f"{key}: invalid quantity basis")
        category, alloc = r["cost_category"], r["cost_allocation"]
        require(category in CATEGORIES and alloc in {"per_unit", "per_batch"}, f"{key}: invalid cost category/allocation")
        require((category in {"nre", "fixture"}) == (alloc == "per_batch"),
                f"{key}: NRE/fixture must use batch allocation, other costs unit allocation")
        if alloc == "per_batch":
            require(isinstance(batch, int) and qty == 1 and r["qty_basis"] == "service",
                    f"{key}: batch fee requires batch size and one service")
        low, high = number(r["price_low"]), number(r["price_high"])
        kind = r["price_kind"]
        require(kind in PRICE_KINDS, f"{key}: invalid price kind")
        evidence[kind] += 1
        tier = r["price_tier_qty"]
        date = r["price_date"]
        if date != "unknown" and date != "na":
            datetime.date.fromisoformat(date)
        if isinstance(low, Decimal) and isinstance(high, Decimal):
            require(low <= high and kind not in MISSING and source(r["price_source"]),
                    f"{key}: invalid price range or provenance")
            require(meta["basis"] == "legacy" or not kind.startswith("legacy_"),
                    f"{key}: legacy price in nonlegacy scenario")
            require(meta["basis"] != "legacy" or kind.startswith("legacy_"),
                    f"{key}: nonlegacy price in legacy scenario")
            if kind in {"catalog", "quote"}:
                require(date not in MISSING, f"{key}: catalog/quote needs date")
                require(tier not in MISSING or alloc == "per_batch",
                        f"{key}: catalog/quote needs quantity tier")
            if tier not in MISSING:
                require(alloc == "per_unit" and isinstance(batch, int) and integer(tier) <= batch * qty,
                        f"{key}: price tier exceeds order or is inapplicable")
            require(alloc != "per_batch" or tier == "na", f"{key}: batch fee tier must be na")
            factor = Decimal(qty) if alloc == "per_unit" else Decimal(1) / Decimal(batch)
            c = (low * factor, high * factor)
        else:
            require(low == high and low in MISSING and kind == low and tier in MISSING
                    and date in MISSING, f"{key}: inconsistent unknown/na price")
            require(kind != "na" or source(r["price_source"]), f"{key}: justify na price")
            c = low
        cost.append((key, c))
        groups[category].append((key, c))
        blocks[r["block_id"]].append((key, c))
        for field, provenance, collection in (
                ("mass_g", "mass_source", mass), ("power_w", "power_source", power)):
            val = number(r[field])
            require(val == "unknown" or source(r[provenance]), f"{key}: missing {field} evidence")
            if r["qty_basis"] == "service":
                require(val == "na", f"{key}: services are not board mass/power")
            if field == "power_w":
                account = r["power_accounting"]
                if isinstance(val, Decimal):
                    require(meta["power_boundary"] != "unknown" and account == meta["power_boundary"]
                            and meta["operating_condition"] not in MISSING,
                            f"{key}: incompatible power accounting or condition")
                else:
                    require(account == val, f"{key}: inconsistent power accounting")
            collection.append((key, (val * qty,) if isinstance(val, Decimal) else val))
    return {**meta, "row_count": len(rows), "price_kind_counts": dict(evidence),
            "cost_currency_per_board": metric_summary(cost, 2),
            "cost_by_category": {k: metric_summary(v, 2) for k, v in sorted(groups.items())},
            "cost_by_block": {k: metric_summary(v, 2) for k, v in sorted(blocks.items())},
            "mass_g_per_board": metric_summary(mass, 1),
            "power_w_per_board_at_declared_boundary": metric_summary(power, 1)}


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["scenario_id"]].append(r)
    require(groups, "no scenario rows")
    scenarios = [summarize_scenario(v) for _, v in sorted(groups.items())]
    # Equal declared metadata enables review, not proof of equal functional coverage.
    matched = defaultdict(list)
    for s in scenarios:
        key = tuple(s[k] for k in META if k not in {"scenario_id", "configuration"})
        matched[key].append(s["scenario_id"])
    return {"schema_version": "0.1", "review_only": True,
            "warning": "Listed-row arithmetic only; not a quote, full BOM, power budget, or design approval.",
            "same_declared_basis_groups": list(matched.values()), "scenarios": scenarios}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("legacy", "summarize"):
        p = sub.add_parser(name)
        p.add_argument("csv_path", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "legacy":
            rows = legacy_rows(args.csv_path)
            summarize(rows)  # validate before emitting CSV
            write_rows(rows, sys.stdout)
        else:
            print(json.dumps(summarize(read_rows(args.csv_path, FIELDS)), ensure_ascii=False, indent=2))
    except (ValueError, ArithmeticError, OSError, csv.Error, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
