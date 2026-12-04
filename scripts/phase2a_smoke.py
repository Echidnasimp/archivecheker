"""Start the real local CLI server, smoke-test HTTP routes, then always stop it."""

import json
import os
import shutil
import signal
import socket
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def main():
    host, port = "127.0.0.1", 8000
    try:
        with socket.create_connection((host, port), timeout=0.2):
            raise RuntimeError("Port 8000 is already occupied; never stop someone else's server")
    except ConnectionRefusedError:
        pass
    uv = shutil.which("uv") or str(Path(".cache/tools/bin/uv").resolve())
    command = [uv, "run", "tunisian-archives", "serve", "--host", host, "--port", str(port)]
    base = f"http://{host}:{port}"
    log_path = Path(".cache/phase2a/web-smoke.log")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    results = []
    with log_path.open("w") as log:
        process = subprocess.Popen(
            command, stdout=log, stderr=subprocess.STDOUT, start_new_session=True
        )
        try:
            deadline = time.monotonic() + 25
            while True:
                if process.poll() is not None:
                    raise RuntimeError(f"Server exited; inspect {log_path}")
                try:
                    with urllib.request.urlopen(base + "/health", timeout=1) as response:
                        health = json.load(response)
                    break
                except (OSError, ValueError):
                    if time.monotonic() > deadline:
                        raise RuntimeError("Local server did not become ready") from None
                    time.sleep(0.1)
            assert health["page_count"] == 542 and health["chunk_count"] == 552
            for route, expected in [
                ("/", 200),
                ("/?" + urllib.parse.urlencode({"q": "impôts"}), 200),
                ("/api/search?" + urllib.parse.urlencode({"q": "impôts", "limit": 5}), 200),
                ("/api/search?q=test&limit=0", 422),
                ("/api/search?q=%20", 422),
                ("/static/style.css", 200),
            ]:
                try:
                    with urllib.request.urlopen(base + route, timeout=5) as response:
                        status, body = response.status, response.read()
                except urllib.error.HTTPError as error:
                    status, body = error.code, error.read()
                assert status == expected, (route, status)
                if route == "/":
                    assert b"Tunisian Archives Explorer" in body
                    assert b"not generated historical answers" in body
                if route.startswith("/?"):
                    assert b"Physical page" in body and b"Printed page" in body
                    assert b"Reviewed OCR/normalization uncertainty" in body
                if route.startswith("/api/search?") and status == 200:
                    hits = json.loads(body)["results"]
                    assert len(hits) == 5
                    assert all(
                        h["source_url"].startswith("https://gallica.bnf.fr/ark:/12148/")
                        for h in hits
                    )
                results.append({"route": route, "status": status})
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGINT)
                try:
                    process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGTERM)
                    process.wait(timeout=5)
    try:
        with socket.create_connection((host, port), timeout=0.2):
            raise RuntimeError("Server is still listening after smoke-test cleanup")
    except ConnectionRefusedError:
        pass
    receipt = {
        "server_command": command,
        "health": health,
        "requests": results,
        "server_stopped": True,
        "log": str(log_path),
    }
    output = Path("reports/local_web_smoke.json")
    output.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
