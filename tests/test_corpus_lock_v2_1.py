import copy

import pytest
import yaml

from tunisian_archives import corpus_lock_v2_1 as locking
from tunisian_archives.gallica import GallicaError


def draft(tmp_path):
    return {"status": "locked", "bundle": str(tmp_path / "exports")}, {
        "doc/retrieval.jsonl": b'{"synthetic":true}\n'
    }


def test_exports_precede_atomic_manifest_and_existing_lock_never_replaced(tmp_path):
    manifest, payloads = draft(tmp_path)
    path = tmp_path / "manifest.yaml"
    locking.publish_lock(path, manifest, payloads)
    original = path.read_bytes()
    assert yaml.safe_load(original) == manifest
    assert (tmp_path / "exports/doc/retrieval.jsonl").read_bytes() == payloads[
        "doc/retrieval.jsonl"
    ]
    with pytest.raises(GallicaError, match="already exists"):
        locking.publish_lock(path, manifest, payloads)
    assert path.read_bytes() == original


def test_interruption_before_publication_leaves_no_official_outputs(tmp_path, monkeypatch):
    manifest, payloads = draft(tmp_path)
    path = tmp_path / "manifest.yaml"

    def interrupt(*args):
        raise KeyboardInterrupt

    monkeypatch.setattr(locking, "atomic_write", interrupt)
    with pytest.raises(KeyboardInterrupt):
        locking.publish_lock(path, manifest, payloads)
    assert not path.exists()
    assert not (tmp_path / "exports").exists()
    assert not list(tmp_path.glob(".lock-v2_1-*"))


def test_manifest_link_failure_rolls_back_published_bundle(tmp_path, monkeypatch):
    manifest, payloads = draft(tmp_path)

    def fail_link(*args):
        raise OSError("synthetic publication failure")

    monkeypatch.setattr(locking.os, "link", fail_link)
    with pytest.raises(OSError, match="publication failure"):
        locking.publish_lock(tmp_path / "manifest.yaml", manifest, payloads)
    assert not (tmp_path / "exports").exists()
    assert not (tmp_path / "manifest.yaml").exists()


def test_failed_preflight_cannot_publish_partial_lock(tmp_path, monkeypatch):
    def fail(*args):
        raise GallicaError("quality gate failed")

    monkeypatch.setattr(locking, "prepare_lock", fail)
    with pytest.raises(GallicaError, match="quality gate failed"):
        locking.lock_corpus_v2_1(tmp_path / "plan.yaml", tmp_path / "manifest.yaml")
    assert list(tmp_path.iterdir()) == []


def test_read_only_verify_replays_all_exports_and_detects_tampering(tmp_path, monkeypatch):
    manifest, payloads = draft(tmp_path)
    manifest.update(
        total_physical_pages=1,
        total_indexable_prose_pages=1,
        archival_corpus_sha256="a" * 64,
        retrieval_view_sha256="b" * 64,
    )
    expected = copy.deepcopy(manifest)
    manifest["locked_at"] = "synthetic-time"
    path = tmp_path / "manifest.yaml"
    locking.publish_lock(path, manifest, payloads)
    monkeypatch.setattr(locking, "prepare_lock", lambda *args: (expected, payloads))
    before = path.read_bytes()
    first = locking.verify_corpus_v2_1(tmp_path / "plan.yaml", path)
    assert first == locking.verify_corpus_v2_1(tmp_path / "plan.yaml", path)
    assert path.read_bytes() == before
    (tmp_path / "exports/doc/retrieval.jsonl").write_bytes(b"changed")
    with pytest.raises(GallicaError, match="export mismatch"):
        locking.verify_corpus_v2_1(tmp_path / "plan.yaml", path)
