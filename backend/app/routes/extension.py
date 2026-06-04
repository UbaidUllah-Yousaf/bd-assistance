from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.services import extension_packager

router = APIRouter(tags=["extension"])


@router.get("/extension/download")
def download_extension_zip() -> Response:
    try:
        data, filename = extension_packager.build_extension_zip()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return Response(
        content=data,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/extension/info")
def extension_info() -> dict:
    return {
        "version": extension_packager.read_manifest_version(),
        "folder_path": str(extension_packager.get_extension_folder_path().resolve()),
        "files": extension_packager.extension_file_manifest(),
        "download_url": "/extension/download",
        "install_note": "Use chrome://extensions → Developer mode → Load unpacked. "
        "Automatic install from a website is not allowed by Chrome.",
    }
