"""Package the Chrome extension as a zip for download."""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent

_EXTENSION_GLOBS = [
    "manifest.json",
    "background.js",
    "popup.html",
    "popup.js",
    "options.html",
    "options.js",
    "content/*.js",
    "sidebar/*.css",
    "icons/*.png",
]

_INSTALL_TXT = """CF BD Assistant — Chrome Extension Install
============================================

1. Unzip so manifest.json is in the folder you select.
2. Chrome → chrome://extensions → Developer mode ON → Load unpacked.
3. Select this folder.
4. Extension options → API URL: http://localhost:8000
5. Open a LinkedIn/Upwork job → Open Assistant → generate content as needed.

Edge: edge://extensions → Load unpacked (same folder).
"""


def get_repo_root() -> Path:
    return _REPO_ROOT


def get_extension_folder_path() -> Path:
    return _REPO_ROOT


def _collect_extension_files() -> list[Path]:
    files: list[Path] = []
    for pattern in _EXTENSION_GLOBS:
        for path in sorted(_REPO_ROOT.glob(pattern)):
            if path.is_file():
                files.append(path)
    return files


def read_manifest_version() -> str:
    manifest_path = _REPO_ROOT / "manifest.json"
    if not manifest_path.exists():
        return "0.0.0"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    return str(data.get("version", "0.0.0"))


def build_extension_zip() -> tuple[bytes, str]:
    files = _collect_extension_files()
    if not files:
        raise FileNotFoundError(f"No extension files under {_REPO_ROOT}")

    version = read_manifest_version()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("INSTALL.txt", _INSTALL_TXT)
        for path in files:
            zf.write(path, path.relative_to(_REPO_ROOT).as_posix())

    buffer.seek(0)
    return buffer.getvalue(), f"cf-bd-assistant-extension-v{version}.zip"


def extension_file_manifest() -> list[str]:
    return [str(p.relative_to(_REPO_ROOT)) for p in _collect_extension_files()]
