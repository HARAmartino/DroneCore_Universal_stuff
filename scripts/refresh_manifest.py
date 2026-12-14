#!/usr/bin/env python3
"""Explicitly regenerate staged artifact hashes after intentional design changes."""
import json
from validate_repository import ROOT, git, repo_path

p = ROOT / "project/artifact_manifest.json"
data = json.loads(p.read_text(encoding="utf-8"))
for row in data["artifacts"]:
    path = row["path"]
    repo_path(path)
    if git("diff", "--name-only", "--", path):
        raise SystemExit(f"Stage design changes before refresh: {path}")
    row["git_blob_sha1"] = git("rev-parse", ":" + path)
p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Updated tracked artifacts. Add new design entries explicitly and review the diff.")
