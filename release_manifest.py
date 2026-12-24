#!/usr/bin/env python3
"""Release helper used by CI: print the version or create images.json."""

import json
import os
from pathlib import Path
import re
import sys

import panel_manager


ROOT = Path(__file__).resolve().parent


def read_version():
    version = (ROOT / "VERSION").read_text().strip()
    site = (ROOT / "vite-frontend/src/config/site.ts").read_text()
    match = re.search(r'^const VERSION = "([^"]+)";', site, re.M)
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or not match or match[1] != version:
        raise SystemExit("VERSION and vite-frontend/src/config/site.ts must contain the same x.y.z version")
    return version


def main():
    if sys.argv[1:] == ["version"]:
        print(read_version())
    elif sys.argv[1:] == ["create"]:
        version = read_version()
        manifest = panel_manager.validate_manifest({
            "version": version,
            "revision": os.environ["RELEASE_REVISION"],
            "images": {service: repository + "@" + os.environ[service.upper() + "_DIGEST"]
                       for service, repository in panel_manager.IMAGES.items()},
        }, version)
        Path("images.json").write_text(json.dumps(manifest, indent=2) + "\n")
    else:
        raise SystemExit("Usage: release_manifest.py version|create")


if __name__ == "__main__":
    main()
