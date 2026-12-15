"""Generic synthetic ELF and host-only evidence tests."""
import hashlib
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from elf_evidence import collect, parse_loads


class ElfEvidenceTests(unittest.TestCase):
    def test_segment_evidence(self):
        rows = parse_loads("  LOAD 0x000000 0x08000000 0x08000000 0x100 0x100 R E 0x1000\n"
                           "  LOAD 0x000100 0x20000000 0x08000100 0x20 0x40 RW 0x4")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["file_bytes"], 32)
        self.assertEqual(rows[1]["memory_bytes"], 64)
        self.assertEqual(rows[1]["virtual_address"], 0x20000000)
        self.assertEqual(rows[1]["physical_address"], 0x08000100)

    def test_no_load(self):
        with self.assertRaisesRegex(ValueError, "no LOAD"):
            parse_loads("header")

    def test_invalid_row(self):
        with self.assertRaisesRegex(ValueError, "unrecognized"):
            parse_loads("LOAD invalid")

    def test_invalid_size(self):
        with self.assertRaisesRegex(ValueError, "exceeds"):
            parse_loads("LOAD 0x0 0x0 0x0 0x20 0x10 R 0x4")

    def test_not_elf(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "invalid"
            p.write_bytes(b"not ELF")
            with self.assertRaisesRegex(ValueError, "not an ELF"):
                collect(p)

    @unittest.skipUnless(shutil.which("gcc") and shutil.which("readelf"), "host tools unavailable")
    def test_host_elf(self):
        with tempfile.TemporaryDirectory() as d:
            src, elf = Path(d) / "probe.c", Path(d) / "probe.elf"
            src.write_text("static int storage[16]; int main(void) { return storage[0]; }\n")
            subprocess.run(["gcc", "-O0", str(src), "-o", str(elf)], check=True)
            report = collect(elf)
            self.assertEqual(report["sha256"], hashlib.sha256(elf.read_bytes()).hexdigest())
            self.assertEqual(report["elf_file_bytes"], elf.stat().st_size)
            self.assertTrue(report["load_segments"])
            self.assertIsNone(report["flash_used_bytes"])
            self.assertIsNone(report["ram_used_bytes"])
            self.assertIsNone(report["runtime_headroom_bytes"])
            self.assertTrue(report["review_only"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
