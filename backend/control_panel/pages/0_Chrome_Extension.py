import json

import streamlit as st

from lib import api_client, auth
from lib.extension_packager import (
    build_extension_zip,
    extension_file_manifest,
    get_extension_folder_path,
    local_extension_available,
    read_manifest_version,
)

st.set_page_config(page_title="Chrome Extension", page_icon="🧩", layout="wide")

auth.require_login()
auth.render_logout_sidebar()

st.title("Chrome Extension")
st.caption("Install the BD Assistant on LinkedIn and Upwork. Generation still runs on your local API.")

st.info(
    "Browsers **cannot** install extensions in one click from a website (Chrome security policy). "
    "Use **Load unpacked** below, or download the zip and load the extracted folder."
)

version = read_manifest_version()
api_url = api_client.API_BASE_URL
has_local_extension = local_extension_available()
ext_path = get_extension_folder_path() if has_local_extension else None

if not has_local_extension:
    st.info(
        "Extension files are packaged on the **API service** (repo root). "
        "Use **Download zip** below or open "
        f"[{api_url}/extension/download]({api_url}/extension/download)."
    )

tab_download, tab_local, tab_help = st.tabs(
    ["Download zip", "Load from this computer", "Help"]
)

with tab_download:
    st.subheader("Download extension package")
    st.markdown(
        f"**Version:** `{version}` · **API default:** `{api_url}`"
    )

    try:
        zip_bytes, filename = build_extension_zip()
        st.download_button(
            label=f"Download {filename}",
            data=zip_bytes,
            file_name=filename,
            mime="application/zip",
            type="primary",
            use_container_width=True,
            help="Unzip, then Load unpacked in chrome://extensions",
        )
        with st.expander("Files included in zip"):
            for name in extension_file_manifest():
                st.text(name)
    except (FileNotFoundError, api_client.APIError) as exc:
        st.error(str(exc))

    st.markdown("#### After download")
    st.markdown(
        """
1. Unzip the archive.
2. Open [chrome://extensions](chrome://extensions) (or use the button on the next tab).
3. Enable **Developer mode** → **Load unpacked** → choose the unzipped folder.
4. The extension uses the production API URL baked into the download (no settings page).
"""
    )

with tab_local:
    st.subheader("Load unpacked (fastest for developers)")
    if not has_local_extension:
        st.warning(
            "This Streamlit instance does not have the extension folder on disk "
            "(typical on Railway). Download the zip on the previous tab, unzip it, "
            "then use **Load unpacked** on that folder."
        )
        st.link_button(
            "Download from API",
            f"{api_url}/extension/download",
            use_container_width=True,
        )
    else:
        st.markdown(
            "If you already have this repository cloned, point Chrome at the extension root — "
            "no download needed."
        )
        st.code(str(ext_path.resolve()), language="text")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.link_button(
            "Open Chrome Extensions",
            "chrome://extensions/",
            use_container_width=True,
            help="Opens in Chrome if this browser supports chrome:// links",
        )
    with col2:
        st.link_button(
            "Open Edge Extensions",
            "edge://extensions/",
            use_container_width=True,
        )
    with col3:
        if has_local_extension and st.button("Copy folder path", use_container_width=True):
            st.session_state["copied_path"] = str(ext_path.resolve())
            st.toast("Path ready — paste in Load unpacked dialog")

    if has_local_extension and st.session_state.get("copied_path"):
        st.caption(f"Copied: `{st.session_state['copied_path']}`")

    if has_local_extension:
        st.markdown("#### Steps")
        st.markdown(
            f"""
1. Click **Open Chrome Extensions** (or paste `chrome://extensions` in the address bar).
2. Turn on **Developer mode** (top-right).
3. Click **Load unpacked**.
4. Select this folder:

   `{ext_path.resolve()}`

5. Pin the extension → open a **job detail page** on LinkedIn or Upwork.
6. API URL is preset to **{api_url}** in the packaged extension.
"""
        )

        manifest_path = ext_path / "manifest.json"
        if manifest_path.exists():
            with st.expander("manifest.json preview"):
                st.json(json.loads(manifest_path.read_text(encoding="utf-8")))
    else:
        try:
            info = api_client.extension_info()
            with st.expander("Extension package (from API)"):
                st.json(info)
        except api_client.APIError as exc:
            st.error(str(exc))

with tab_help:
    st.subheader("Why is there no “Install” button?")
    st.markdown(
        """
Chrome and Edge only allow extension installs from:

- The **Chrome Web Store** / Edge Add-ons (published, reviewed builds), or  
- **Developer mode → Load unpacked** (local folder you trust), or  
- Enterprise policy (IT-managed).

A Streamlit or FastAPI page **cannot** call `chrome.installExtension()` or add the extension
to your browser automatically.

**What we provide instead**

| Method | Best for |
|--------|----------|
| **Load from this computer** | You are running the repo locally |
| **Download zip** | Sharing with a teammate or another machine |
| **Chrome Web Store** | Production (requires publishing; not set up in this MVP) |
"""
    )

    st.subheader("Troubleshooting")
    st.markdown(
        f"""
- **“Could not load manifest”** — Select the folder that contains `manifest.json`, not `backend/`.
- **API errors** — Start the backend: `uvicorn app.main:app --port 8000` from `backend/`.
- **API connection** — Re-download the zip after changing `EXTENSION_API_BASE_URL` on the API service.
- **Reload after code changes** — On `chrome://extensions`, click the refresh icon on the extension card.
"""
    )

with st.sidebar:
    st.markdown("### Extension")
    st.caption(f"v{version}")
    try:
        zip_bytes, filename = build_extension_zip()
        st.download_button(
            "Download zip",
            data=zip_bytes,
            file_name=filename,
            mime="application/zip",
            use_container_width=True,
        )
    except (FileNotFoundError, api_client.APIError):
        pass
    st.link_button("chrome://extensions", "chrome://extensions/", use_container_width=True)
