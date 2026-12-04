"""Bounded sequential IIIF scan acquisition and local, lossless review contact sheets."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .gallica import GallicaClient, GallicaError, ark_id
from .storage import atomic_write


def scan_path(ark: str, page: int) -> str:
    if page < 1:
        raise GallicaError("Physical page must be positive")
    return f"/iiif/ark:/12148/{ark_id(ark)}/f{page}/full/256,/0/native.jpg"


def fetch_scans(
    client: GallicaClient, ark: str, numbers: list[int], output: Path
) -> dict[str, Any]:
    data: dict[str, Any] = (
        json.loads(output.read_text())
        if output.exists()
        else {"schema_version": 1, "ark": ark_id(ark), "pages": {}, "failures": {}}
    )
    if data["ark"] != ark_id(ark):
        raise GallicaError("Scan provenance file belongs to another document")
    for number in sorted(set(numbers)):
        try:
            path = scan_path(ark, number)
            client.get(path)
            info = client.provenance(path)
            if not str(info.get("content_type", "")).startswith("image/"):
                raise GallicaError("IIIF response is not an image")
            key = hashlib.sha256(info["url"].encode()).hexdigest()
            data["pages"][str(number)] = {**info, "cache_body": str(client.cache / f"{key}.body")}
            data["failures"].pop(str(number), None)
            print(f"{ark} f{number}: scan cached", flush=True)
        except GallicaError as exc:
            data["failures"][str(number)] = str(exc)
            print(f"{ark} f{number}: scan failed: {exc}", flush=True)
        atomic_write(output, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
    return data


def contact_sheets(metadata: Path, output: Path, *, batch_size: int = 12) -> list[Path]:
    from io import BytesIO

    from PIL import Image, ImageDraw

    data = json.loads(metadata.read_text())
    items = sorted(data["pages"].items(), key=lambda item: int(item[0]))
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for start in range(0, len(items), batch_size):
        batch = items[start : start + batch_size]
        images = []
        for number, info in batch:
            body = Path(info["cache_body"]).read_bytes()
            if hashlib.sha256(body).hexdigest() != info["sha256"]:
                raise GallicaError("Scan cache changed; review is not valid")
            with Image.open(BytesIO(body)) as original:
                images.append((number, original.convert("RGB")))
        width = max(image.width for _, image in images) + 12
        height = max(image.height for _, image in images) + 32
        columns = min(6 if batch_size > 12 else 4, len(images))
        sheet = Image.new(
            "RGB", (columns * width, ((len(images) + columns - 1) // columns) * height), "white"
        )
        draw = ImageDraw.Draw(sheet)
        for index, (number, im) in enumerate(images):
            x = (index % columns) * width
            y = (index // columns) * height
            draw.text((x + 4, y + 3), f"{data['ark']} physical {number}", fill="black")
            sheet.paste(im, (x + 4, y + 24))
        path = output / f"contact_{batch[0][0]}_{batch[-1][0]}.png"
        buffer = BytesIO()
        sheet.save(buffer, format="PNG")
        atomic_write(path, buffer.getvalue())
        results.append(path)
    return results
