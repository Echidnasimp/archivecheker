"""Replay the unchanged historical verifier against its preserved dependency lock."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml

from .corpus_lock_v2_1 import file_hash, verify_corpus_v2_1
from .gallica import GallicaError


def verify_historical_corpus(
    plan: Path, manifest: Path, *, cache: Path = Path(".cache/gallica")
) -> dict[str, Any]:
    expected = yaml.safe_load(manifest.read_text())["dependency_lock_sha256"]
    if file_hash(Path("uv.lock")) == expected:
        return verify_corpus_v2_1(plan, manifest, cache=cache)
    snapshot = Path("data/provenance/phase1_uv.lock").resolve()
    if not snapshot.is_file() or file_hash(snapshot) != expected:
        raise GallicaError("Historical dependency snapshot is missing or changed")
    # No chdir or replacement in the actual repository, even transiently. Old relative
    # evidence paths resolve through read-only aliases in a disposable verifier context.
    with tempfile.TemporaryDirectory(prefix="archives-phase1-verify-") as temporary:
        root = Path(temporary)
        for name in ["data", "reports", ".cache"]:
            (root / name).symlink_to(Path(name).resolve(), target_is_directory=True)
        (root / "uv.lock").symlink_to(snapshot)
        code = (
            "import json,sys; from pathlib import Path; "
            "from tunisian_archives.corpus_lock_v2_1 import verify_corpus_v2_1; "
            "print(json.dumps(verify_corpus_v2_1(Path(sys.argv[1]),Path(sys.argv[2]),"
            "cache=Path(sys.argv[3]))))"
        )
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                code,
                str(plan.resolve()),
                str(manifest.resolve()),
                str(cache.resolve()),
            ],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode:
            raise GallicaError("Historical corpus verification failed: " + result.stderr[-2000:])
        return dict(json.loads(result.stdout))
