"""Extension zip/manifest: local repo when present, else API (Railway control panel)."""

from __future__ import annotations

import sys
from pathlib import Path

from lib import api_client

_BACKEND = Path(__file__).resolve().parent.parent.parent
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

from app.services import extension_packager as _local  # noqa: E402


def local_extension_available() -> bool:
    return _local.local_extension_available()


def get_repo_root() -> Path:
    if local_extension_available():
        return _local.get_repo_root()
    info = api_client.extension_info()
    return Path(info.get("folder_path", ""))


def get_extension_folder_path() -> Path:
    return get_repo_root()


def _extension_info_from_api() -> dict:
    return api_client.extension_info()


def read_manifest_version() -> str:
    if local_extension_available():
        try:
            version = _local.read_manifest_version()
            if version != "0.0.0":
                return version
        except FileNotFoundError:
            pass
    return str(_extension_info_from_api().get("version", "0.0.0"))


def extension_file_manifest() -> list[str]:
    if local_extension_available():
        try:
            return _local.extension_file_manifest()
        except FileNotFoundError:
            pass
    files = _extension_info_from_api().get("files", [])
    return [str(name) for name in files]


def build_extension_zip() -> tuple[bytes, str]:
    if local_extension_available():
        try:
            return _local.build_extension_zip()
        except FileNotFoundError:
            pass
    return api_client.download_extension_zip()


__all__ = [
    "build_extension_zip",
    "extension_file_manifest",
    "get_extension_folder_path",
    "get_repo_root",
    "local_extension_available",
    "read_manifest_version",
]
