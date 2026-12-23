#!/usr/bin/env python3
"""CP-10: coordinator intake and open-work audit; not engineering approval."""
import argparse
import json
import re
import sys
from pathlib import Path

from validate_repository import ROOT, git, read_csv, read_json, repo_path, require, unique

SHA = re.compile(r"[0-9a-f]{40}")
ROLES = {"independent", "specialist", "reviewer", "followup"}
INDEPENDENCE = {"independent", "disclosed_exposure", "not_applicable"}
REPORT_STATUS = {"complete", "partial", "blocked"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def sha(value):
    return isinstance(value, str) and SHA.fullmatch(value) is not None


def tracked_blob(path, expected, manifest):
    repo_path(path)
    require(sha(expected) and manifest.get(path) == expected, f"manifest identity mismatch: {path}")
    require(git("rev-parse", ":" + path) == expected, f"index identity mismatch: {path}")
    require(not git("diff", "--name-only", "--", path), f"unstaged research change: {path}")


def metadata(path):
    text = repo_path(path).read_text(encoding="utf-8-sig")
    prefix = re.split(r"^##\s", text, maxsplit=1, flags=re.M)[0]
    pairs = []
    for line in prefix.splitlines():
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line[1:-1].split("|")]
            if len(cells) == 2:
                pairs.append(tuple(cells))
    unique((key for key, _ in pairs), f"metadata keys: {path}")
    return dict(pairs)


def unquote_code(value):
    return re.sub(r"`([^`]+)`", r"\1", value)


def field(meta, prefix):
    matches = [v for k, v in meta.items() if k.startswith(prefix)]
    require(len(matches) == 1 and nonempty(matches[0]), f"missing/ambiguous metadata: {prefix}")
    return unquote_code(matches[0])


def token_start(value, token):
    return re.match(re.escape(token) + r"(?=$|[\s（(。/—])", value) is not None


def audit(intake, work, manifest_rows, req_ids, gate_ids, issue_ids, cp_ids):
    require(intake["schema_version"] == work["schema_version"] == 1, "unsupported schema")
    require(work["scope"] == "research_only_not_gate_evidence" and sha(work["baseline"]),
            "invalid open-work scope/baseline")
    unique((r["path"] for r in manifest_rows), "manifest paths")
    manifest = {r["path"]: r["git_blob_sha1"] for r in manifest_rows}
    task, version, baseline = (intake[k] for k in ("task_id", "task_version", "design_baseline"))
    require(re.fullmatch(r"R-\d{3}", task) and re.fullmatch(r"v\d+\.\d+", version)
            and sha(baseline), "invalid task identity")
    folder = f"docs/research/agent_studies/{task}/"
    require(intake["task_path"] == folder + "TASK.md" and
            intake["comparison_path"] == folder + "COMPARISON.md", "wrong task/comparison path")
    tracked_blob(intake["task_path"], intake["task_blob"], manifest)
    task_text = repo_path(intake["task_path"]).read_text(encoding="utf-8")
    require(f"課題版 {version}" in task_text and f"設計基準コミット: {baseline}" in task_text,
            "task version/baseline mismatch")
    comparison = repo_path(intake["comparison_path"]).read_text(encoding="utf-8")
    status = intake["comparison_status"]
    require(status in {"pending", "single_report", "comparing", "review_ready", "blocked"},
            "comparison status requires separate human decision review")
    require(f"状態: {status}" in comparison, "comparison status mismatch")
    reports = intake["reports"]
    ids = unique((r["id"] for r in reports), "report IDs")
    unique((r["path"] for r in reports), "report paths")
    unique((r["blob"] for r in reports), "report blobs")
    unique(((r["provider"], r["model"], r["run_id"]) for r in reports), "report run identity")
    by_id = {r["id"]: r for r in reports}
    models = set()
    for r in reports:
        for k in ("id", "provider", "service", "model", "run_id"):
            require(nonempty(r[k]), f"empty {k}")
        require((r["task_id"], r["task_version"], r["design_baseline"]) ==
                (task, version, baseline), f"wrong report baseline: {r['id']}")
        require(sha(r["submission_commit"]) and sha(r["task_document_commit"]), "invalid commit syntax")
        path = r["path"]
        require(path.startswith(folder + "reports/") and
                Path(path).parent.as_posix() == folder.rstrip("/") + "/reports" and
                Path(path).suffix == ".md" and r["run_id"] in Path(path).stem,
                f"wrong report location/name: {path}")
        tracked_blob(path, r["blob"], manifest)
        require(r["role"] in ROLES and r["independence"] in INDEPENDENCE and
                r["status"] in REPORT_STATUS and
                r["review"] == "metadata_only_not_technical_acceptance", "invalid report classification")
        if r["role"] == "independent":
            require(r["parent_id"] is None and r["independence"] != "not_applicable",
                    "invalid independent classification")
            if (r["independence"] == "independent" and r["status"] != "blocked" and
                    all(r[k].lower() != "unknown" for k in ("provider", "model"))):
                models.add((r["provider"].casefold(), r["model"].casefold()))
        elif r["role"] == "followup":
            require(r["parent_id"] in ids and r["parent_id"] != r["id"] and
                    r["independence"] == "not_applicable", "followup needs parent and no independent credit")
            parent = by_id[r["parent_id"]]
            require(parent["role"] == "independent" and
                    (parent["provider"], parent["model"]) == (r["provider"], r["model"]),
                    "followup parent must be same-model initial report")
        else:
            require(r["independence"] != "independent", "non-independent role cannot claim credit")
            require(r["parent_id"] is None or
                    (r["parent_id"] in ids and r["parent_id"] != r["id"]), "invalid parent")
        meta = metadata(path)
        require(token_start(field(meta, "task_id / task_version"), f"{task} / {version}"),
                f"report task metadata mismatch: {path}")
        require(field(meta, "design_baseline_commit / task_document_commit") ==
                f"{baseline} / {r['task_document_commit']}", f"report commit metadata mismatch: {path}")
        require(token_start(field(meta, "service / provider / model"),
                            f"{r['service']} / {r['provider']} / {r['model']}"),
                f"report model metadata mismatch: {path}")
        require(r["run_id"] in field(meta, "interface / run_id" if
                "interface / run_id / date" in meta else "run_id / date"), "run metadata mismatch")
        require(token_start(field(meta, "role"), r["role"]) and
                token_start(field(meta, "status"), r["status"]), "report role/status mismatch")
        independent_text = field(meta, "role") if "role / independence" in meta else field(meta, "independence")
        require(re.search(r"(?<![A-Za-z_])" + re.escape(r["independence"]) +
                          r"(?![A-Za-z_])", independent_text) is not None,
                "report independence metadata mismatch")
        field(meta, "tools /")
        field(meta, "interface")
        matching = [line for line in comparison.splitlines()
                    if line.startswith(f"| {r['id']} |")]
        require(len(matching) == 1 and f"(reports/{Path(path).name})" in matching[0]
                and r["submission_commit"] in matching[0], "comparison receipt mismatch")
    comparison_ids = re.findall(r"^\|\s*(R-\d{3}-[^|\s]+)\s*\|", comparison, re.M)
    require(unique(comparison_ids, "comparison report IDs") == ids, "unregistered comparison receipt")
    count = len(models)
    require(type(intake["declared_independent_model_count"]) is int and
            intake["declared_independent_model_count"] == count, "independent model count mismatch")
    require(status != "pending" or not reports, "pending with received reports")
    require(status != "single_report" or count == 1, "single_report requires one counted model")
    require(status not in {"comparing", "review_ready"} or count >= 2,
            "comparison needs at least two counted models")

    items = work["items"]
    unique((i["id"] for i in items), "open item IDs")
    covered_issues = set()
    for i in items:
        require(re.fullmatch(r"RISK-\d{2,}", i["id"]) and nonempty(i["title"]) and
                nonempty(i["next_evidence"]), "invalid open item")
        require(i["status"] in {"open", "blocked"}, "closure requires separate review")
        for key, allowed in (("requirements", req_ids), ("gates", gate_ids),
                             ("known_issues", issue_ids), ("work_packages", cp_ids)):
            values = i[key]
            require(isinstance(values, list), f"{i['id']}: expected list {key}")
            require((key == "known_issues" or bool(values)) and
                    unique(values, f"{i['id']} {key}") <= allowed,
                    f"{i['id']}: invalid {key}")
        covered_issues.update(i["known_issues"])
        repo_path(i["source"])
    require(covered_issues == issue_ids, "known open issue coverage mismatch")
    return {"review_only": True, "task": task, "comparison_status": status,
            "received_reports": len(reports), "declared_independent_models": count,
            "open_items": len(items), "known_open_issues_linked": len(covered_issues),
            "items": [{"id": i["id"], "title": i["title"], "status": i["status"],
                       "work_packages": i["work_packages"], "next_evidence": i["next_evidence"]}
                      for i in items],
            "warning": "Structural audit only. No source truth, independence, design, build or safety approval."}


def load_inputs():
    return (
        read_json(ROOT / "project/research_intake.json"),
        read_json(ROOT / "project/research_open_items.json"),
        read_json(ROOT / "project/artifact_manifest.json")["artifacts"],
        {r["requirement_id"] for r in read_csv(ROOT / "docs/REQUIREMENTS_TRACEABILITY.csv", ["requirement_id"])},
        {g["id"] for g in read_json(ROOT / "project/validation_gates.json")["gates"]},
        {i["id"] for i in read_json(ROOT / "project/known_issues.json")["issues"] if i["status"] == "open"},
        set(re.findall(r"^\|\s*(CP-\d{2})\s*\|",
                       (ROOT / "docs/exec-plans/active/CHATGPT_PARALLEL_WORK.md").read_text(encoding="utf-8"), re.M)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = audit(*load_inputs())
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"Research audit: {result['received_reports']} receipts, "
                  f"{result['declared_independent_models']} declared independent model(s), "
                  f"{result['open_items']} open-work items, "
                  f"{result['known_open_issues_linked']} known open issues linked.")
            print(result["warning"])
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f"Research audit failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
