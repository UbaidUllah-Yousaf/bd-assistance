"""Re-export extension packager from backend app (shared with API)."""

import sys
from pathlib import Path

_BACKEND = Path(__file__).resolve().parent.parent.parent
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

from app.services.extension_packager import (  # noqa: E402
    build_extension_zip,
    extension_file_manifest,
    get_extension_folder_path,
    get_repo_root,
    read_manifest_version,
)

__all__ = [
    "build_extension_zip",
    "extension_file_manifest",
    "get_extension_folder_path",
    "get_repo_root",
    "read_manifest_version",
]
