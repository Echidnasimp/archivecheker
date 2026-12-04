import json
from io import BytesIO

import httpx
from PIL import Image

from tunisian_archives.gallica import GallicaClient
from tunisian_archives.scan_review import contact_sheets, fetch_scans


def test_scan_cache_and_offline_contact_sheet_preserve_raw_bytes(tmp_path):
    buffer = BytesIO()
    Image.new("RGB", (16, 24), "white").save(buffer, format="JPEG")
    original = buffer.getvalue()

    def handler(request):
        if "/f2/" in request.url.path:
            return httpx.Response(403)
        return httpx.Response(200, content=original, headers={"content-type": "image/jpeg"})

    output = tmp_path / "scans.json"
    with GallicaClient(
        tmp_path / "cache", transport=httpx.MockTransport(handler), interval=0
    ) as client:
        data = fetch_scans(client, "test123", [1, 2], output)
    assert set(data["pages"]) == {"1"}
    assert "2" in data["failures"]
    raw = data["pages"]["1"]["cache_body"]
    sheets = contact_sheets(output, tmp_path / "sheets")
    assert len(sheets) == 1
    assert json.loads(output.read_text()) == data
    from pathlib import Path

    assert Path(raw).read_bytes() == original
