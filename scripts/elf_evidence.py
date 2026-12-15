#!/usr/bin/env python3
"""Read-only ELF evidence collector. No device I/O or memory-fit claims."""
import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

LOAD = re.compile(r"^\s*LOAD\s+(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)\s+"
                  r"(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)"
                  r"\s+([RWE ]*?)\s+(0x[0-9a-fA-F]+)\s*$")


def parse_loads(text):
    rows = []
    for line in text.splitlines():
        if not re.match(r"^\s*LOAD\s", line):
            continue
        m = LOAD.fullmatch(line)
        if not m:
            raise ValueError("unrecognized LOAD row")
        offset, vaddr, paddr, filesz, memsz = (int(v, 16) for v in m.groups()[:5])
        flags, align = m.groups()[5:]
        if filesz > memsz:
            raise ValueError("LOAD file size exceeds memory size")
        rows.append(dict(file_offset=offset, virtual_address=vaddr, physical_address=paddr,
                         file_bytes=filesz, memory_bytes=memsz,
                         flags=flags.replace(" ", ""), alignment=int(align, 16)))
    if not rows:
        raise ValueError("no LOAD segments")
    return rows


def collect(path):
    path = Path(path)
    if not path.is_file():
        raise ValueError("ELF input must be a regular file")
    data = path.read_bytes()
    if data[:4] != b"\x7fELF":
        raise ValueError("not an ELF file")
    env = dict(os.environ, LC_ALL="C")
    def readelf(*args):
        return subprocess.check_output(["readelf", *args], text=True, env=env)
    header = readelf("-h", "--", str(path))
    meta = {}
    for key in ("Class", "Type", "Machine"):
        m = re.search(r"^\s*" + key + r":\s*(.+)$", header, re.M)
        if not m:
            raise ValueError("missing ELF header " + key)
        meta[key.lower()] = m.group(1).strip()
    rows = parse_loads(readelf("-lW", "--", str(path)))
    if any(r["file_offset"] + r["file_bytes"] > len(data) for r in rows):
        raise ValueError("LOAD file range exceeds input size")
    return {"schema_version": 1, "sha256": hashlib.sha256(data).hexdigest(),
            "elf_file_bytes": len(data), "header": meta,
            "readelf_version": readelf("--version").splitlines()[0],
            "load_segments": rows, "flash_used_bytes": None, "ram_used_bytes": None,
            "runtime_headroom_bytes": None, "review_only": True,
            "warning": "Segments are raw evidence, not sums of flash/RAM use. Map linker "
                       "regions, LMA/VMA, overlaps, reserved space and runtime stacks separately."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elf", type=Path)
    args = parser.parse_args()
    print(json.dumps(collect(args.elf), indent=2))


if __name__ == "__main__":
    main()
