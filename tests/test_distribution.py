"""Distribution checks require no evaluation corpus."""
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from scripts import build


class DistributionTests(unittest.TestCase):
    def test_editorial_guide_in_both_packages(self):
        with tempfile.TemporaryDirectory() as tmp:
            for skill in ("pm-humanizer", "product-pr-writer"):
                target = build.build(tmp, True, skill)
                build.check(tmp, True, skill)
                guide = "references/writing/product-pr/editorial.md"
                self.assertIn(guide, (target / "SKILL.md").read_text())
                self.assertTrue((target / guide).is_file())
                again = build.build(Path(tmp) / "repeat", True, skill)
                self.assertEqual(target.with_suffix(".zip").read_bytes(),
                                 again.with_suffix(".zip").read_bytes())

    def test_unlisted_files_excluded_without_source_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for skill in ("pm-humanizer", "product-pr-writer"):
                for src in build.resources(skill).values():
                    dest = root / src.relative_to(build.ROOT)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, dest)
            source = root / "skills/pm-humanizer"
            (root / "docs/writing/product-pr/unlisted.md").touch()
            (source / "assets/templates/unlisted.md").touch()
            with patch.object(build, "ROOT", root), patch.object(build, "SOURCE", source):
                for skill in ("pm-humanizer", "product-pr-writer"):
                    files = build.contents(build.build(root / "out", skill=skill))
                    self.assertFalse(any("unlisted" in path for path in files))
