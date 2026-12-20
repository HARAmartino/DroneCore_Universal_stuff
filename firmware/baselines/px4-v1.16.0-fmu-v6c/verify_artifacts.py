#!/usr/bin/env python3
"""保存したPX4基準成果物を標準ライブラリだけで照合する。実機承認ではない。"""

import base64
import hashlib
import json
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PX4_COMMIT = "6ea3539157ca358c70a515878b77077af7d4611d"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_json(relative_path):
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    info = load_json("build-info.json")
    expected = info["artifacts"]
    require(info["source"]["commit"] == PX4_COMMIT, "build-info PX4 commit mismatch")
    require(info["source"]["nuttx"]["commit"] ==
            "886acbbdb4f061e5c0ce1a76afbcfa7cb7df9849", "build-info NuttX commit mismatch")

    sums = {}
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, relative_path = line.split("  ", 1)
        require(relative_path not in sums, f"duplicate SHA256SUMS entry: {relative_path}")
        sums[relative_path] = digest
    require(set(sums) == set(expected), "SHA256SUMS artifact set mismatch")

    for relative_path, record in expected.items():
        path = ROOT / relative_path
        require(path.is_file(), f"missing artifact: {relative_path}")
        require(path.stat().st_size == record["bytes"], f"size mismatch: {relative_path}")
        actual = sha256(path)
        require(actual == record["sha256"], f"build-info hash mismatch: {relative_path}")
        require(actual == sums[relative_path], f"SHA256SUMS mismatch: {relative_path}")
        print(f"ARTIFACT_OK {relative_path} {record['bytes']} bytes {actual}")

    elf = load_json("evidence/09_elf_evidence.json")
    elf_record = expected["artifacts/px4_fmu-v6c_default.elf"]
    require(elf["sha256"] == elf_record["sha256"], "ELF evidence hash mismatch")
    require(elf["elf_file_bytes"] == elf_record["bytes"], "ELF evidence size mismatch")
    require(elf["header"]["class"] == "ELF32" and elf["header"]["machine"] == "ARM",
            "ELF evidence architecture mismatch")
    require(elf["flash_used_bytes"] is None and elf["ram_used_bytes"] is None and
            elf["runtime_headroom_bytes"] is None, "ELF evidence must not infer memory use")

    metadata = load_json("evidence/10b_px4_package_metadata.json")
    package = load_json("artifacts/px4_fmu-v6c_default.px4")
    for key in ("board_id", "magic", "git_identity", "image_size", "image_maxsize", "git_hash"):
        require(key in package, f"PX4 package key missing: {key}")
        require(package[key] == metadata[key], f"package metadata mismatch: {key}")
    require(package["board_id"] == 56, "unexpected FMUv6C board_id")
    require(package["magic"] == "PX4FWv1", "unexpected PX4 package magic")
    require(package["git_identity"] == "v1.16.0", "unexpected PX4 git identity")
    require(package["git_hash"] == PX4_COMMIT, "PX4 package source commit mismatch")

    binary = (ROOT / "artifacts/px4_fmu-v6c_default.bin").read_bytes()
    require(package["image_size"] == len(binary), "PX4 package image_size/BIN mismatch")
    compressed_image = base64.b64decode(package["image"], validate=True)
    image = zlib.decompress(compressed_image)
    require(image == binary, "decoded/decompressed PX4 package image/BIN byte mismatch")

    print("ELF_EVIDENCE_MATCH=PASS")
    print(f"PACKAGE_METADATA_MATCH=PASS board_id={package['board_id']} git_hash={package['git_hash']}")
    print(f"PACKAGE_BIN_MATCH=PASS {len(binary)} bytes (base64+zlib payload {len(compressed_image)} bytes)")
    print("STORED ARTIFACT CHECKS PASSED — REVIEW ONLY; not a DCU, hardware, or flight approval")


if __name__ == "__main__":
    main()
