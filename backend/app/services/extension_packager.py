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
    "config.js",
    "background.js",
    "popup.html",
    "popup.js",
    "content/*.js",
    "sidebar/*.css",
    "icons/*.png",
]

_DEFAULT_API_BASE = "https://bd-api-production.up.railway.app"
_DEFAULT_STREAMLIT_URL = "https://bd-control-panel-production.up.railway.app"


def extension_api_base_url() -> str:
    for key in ("EXTENSION_API_BASE_URL", "API_BASE_URL", "PUBLIC_API_BASE_URL"):
        raw = os.getenv(key, "").strip().rstrip("/")
        if raw:
            return raw
    return _DEFAULT_API_BASE


def extension_streamlit_url() -> str:
    raw = os.getenv("STREAMLIT_URL", "").strip().rstrip("/")
    return raw or _DEFAULT_STREAMLIT_URL


def render_config_js() -> str:
    api = extension_api_base_url().replace("'", "\\'")
    panel = extension_streamlit_url().replace("'", "\\'")
    return (
        "// Generated at package time from EXTENSION_API_BASE_URL / STREAMLIT_URL\n"
        f"const BD_API_BASE = '{api}';\n"
        f"const BD_STREAMLIT_URL = '{panel}';\n"
    )


def patch_manifest(data: dict) -> dict:
    patched = dict(data)
    patched.pop("options_page", None)
    perms = list(patched.get("host_permissions", []))
    api_perm = f"{extension_api_base_url()}/*"
    if api_perm not in perms:
        perms.append(api_perm)
    patched["host_permissions"] = perms
    return patched


def _install_txt() -> str:
    api = extension_api_base_url()
    return f"""CF BD Assistant — Chrome Extension Install
============================================

1. Unzip so manifest.json is in the folder you select.
2. Chrome → chrome://extensions → Developer mode ON → Load unpacked.
3. Select this folder.
4. Backend API is preset to: {api}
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
        zf.writestr("INSTALL.txt", _install_txt())
        zf.writestr("config.js", render_config_js())
        for path in files:
            arcname = path.relative_to(repo_root).as_posix()
            if arcname == "manifest.json":
                manifest = json.loads(path.read_text(encoding="utf-8"))
                zf.writestr(arcname, json.dumps(patch_manifest(manifest), indent=2))
                continue
            if arcname == "config.js":
                continue
            zf.write(path, arcname)

    buffer.seek(0)
    return buffer.getvalue(), f"cf-bd-assistant-extension-v{version}.zip"


def extension_file_manifest() -> list[str]:
    repo_root = get_repo_root()
    return [str(p.relative_to(repo_root)) for p in _collect_extension_files()]


def local_extension_available() -> bool:
    return _resolve_repo_root() is not None
