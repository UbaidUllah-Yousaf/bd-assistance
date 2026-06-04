"""Package the Chrome extension as a zip for download."""

from __future__ import annotations

import io
import json
import os
import zipfile
from pathlib import Path

_MANIFEST = "manifest.json"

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


def _resolve_repo_root() -> Path | None:
    for key in ("EXTENSION_REPO_ROOT", "REPO_ROOT"):
        raw = os.getenv(key, "").strip()
        if raw:
            root = Path(raw).expanduser().resolve()
            if (root / _MANIFEST).is_file():
                return root

    start = Path(__file__).resolve().parent
    for directory in (start, *start.parents):
        if (directory / _MANIFEST).is_file():
            return directory
    return None


def get_repo_root() -> Path:
    root = _resolve_repo_root()
    if root is None:
        raise FileNotFoundError(
            "Chrome extension root not found (no manifest.json). "
            "Set EXTENSION_REPO_ROOT to the repo folder that contains manifest.json."
        )
    return root


def get_extension_folder_path() -> Path:
    return get_repo_root()


def _collect_extension_files() -> list[Path]:
    repo_root = get_repo_root()
    files: list[Path] = []
    for pattern in _EXTENSION_GLOBS:
        for path in sorted(repo_root.glob(pattern)):
            if path.is_file():
                files.append(path)
    return files


def read_manifest_version() -> str:
    try:
        manifest_path = get_repo_root() / _MANIFEST
    except FileNotFoundError:
        return "0.0.0"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    return str(data.get("version", "0.0.0"))


def build_extension_zip() -> tuple[bytes, str]:
    repo_root = get_repo_root()
    files = _collect_extension_files()
    if not files:
        raise FileNotFoundError(f"No extension files under {repo_root}")

    version = read_manifest_version()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("INSTALL.txt", _INSTALL_TXT)
        for path in files:
            zf.write(path, path.relative_to(repo_root).as_posix())

    buffer.seek(0)
    return buffer.getvalue(), f"cf-bd-assistant-extension-v{version}.zip"


def extension_file_manifest() -> list[str]:
    repo_root = get_repo_root()
    return [str(p.relative_to(repo_root)) for p in _collect_extension_files()]


def local_extension_available() -> bool:
    return _resolve_repo_root() is not None
