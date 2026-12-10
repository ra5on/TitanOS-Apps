"""Checks nod/nod.json, the description of Nod that TitanOS (2.01+) reads
from this repository for Nod's updates (docs/NOD.md in ra5on/TitanOS).

titand checks the same rules again and refuses anything else; this test
stops a wrong description before it reaches main.
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = re.compile(r"^ghcr\.io/ra5on/titanos-nod-(server|browser|workspace)@sha256:[0-9a-f]{64}$")
POSTGRES = "postgres:17-alpine@sha256:eee6c6e1b0894fa4fe0075eb054af9fd1cf39a35321c2d4110626cfe506411fb"
VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


class NodDescription(unittest.TestCase):
    def setUp(self):
        self.d = json.loads((ROOT / "nod" / "nod.json").read_text())

    def test_fields(self):
        d = self.d
        self.assertEqual(d["schema"], 1)
        self.assertEqual(d["kind"], "titanos-nod")
        self.assertRegex(d["version"], VERSION)
        self.assertEqual(d["tag"], "nod-v" + d["version"])
        self.assertRegex(d["commit"], r"^[0-9a-f]{40}$")
        self.assertRegex(d["minTitanOS"], VERSION)
        self.assertTrue(d["icon"].startswith("https://"))

    def test_images_pinned_by_digest(self):
        images = self.d["images"]
        self.assertEqual(sorted(images), ["browser", "server", "workspace"])
        for part, ref in images.items():
            m = REF.match(ref)
            self.assertIsNotNone(m, ref)
            self.assertEqual(m.group(1), part, ref)
        # The database TitanOS pins itself; the description must not differ.
        self.assertIn(self.d.get("postgres", POSTGRES), ("", POSTGRES))

    def test_inventory(self):
        inv = self.d["inventory"]
        packages = ROOT / inv["packages"]
        self.assertTrue((packages / "nod.json").is_file())
        listed = json.loads((packages / "nod.json").read_text())
        self.assertEqual(listed["tag"], self.d["tag"])
        self.assertEqual(listed["commit"], self.d["commit"])
        json.loads((ROOT / inv["licenses"]).read_text())

    def test_no_compose(self):
        # Nod is no catalog app: TitanOS starts it per account itself.
        self.assertFalse((ROOT / "nod" / "compose.yaml").exists())


if __name__ == "__main__":
    unittest.main()
