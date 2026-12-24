import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ReleaseManifestTests(unittest.TestCase):
    def run_helper(self, action, directory, **env):
        return subprocess.run([sys.executable, str(ROOT / "release_manifest.py"), action], cwd=directory,
                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **env}, text=True, capture_output=True)

    def test_version_and_manifest_match_release_sources(self):
        version = (ROOT / "VERSION").read_text().strip()
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_helper("version", directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), version)
            result = self.run_helper("create", directory, RELEASE_REVISION="a" * 40,
                                     BACKEND_DIGEST="sha256:" + "1" * 64, FRONTEND_DIGEST="sha256:" + "2" * 64)
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads((Path(directory) / "images.json").read_text())
            self.assertEqual(manifest["version"], version)
            self.assertTrue(manifest["images"]["backend"].endswith("@sha256:" + "1" * 64))

    def test_invalid_digest_does_not_write_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_helper("create", directory, RELEASE_REVISION="a" * 40,
                                     BACKEND_DIGEST="latest", FRONTEND_DIGEST="sha256:" + "2" * 64)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((Path(directory) / "images.json").exists())


if __name__ == "__main__":
    unittest.main()
