"""The docs sync reports changes. It must not bring Plexim text into the repository (ADR-0005)."""
import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "maintainer"))

import sync_tables  # noqa: E402

SENTENCE = "A sentence that belongs to the vendor."
SOURCE = f"| Name | Description |\n| --- | --- |\n| Gain | {SENTENCE} |\n| Limit | {SENTENCE} |"
REFERENCE = """# demo

<!-- BEGIN TABLE: demo-parameters -->

| Name | Description |
| --- | --- |
| Gain | Our words. |
| Offset | Our words. |

_Source: https://example.test/demo/_

<!-- END TABLE: demo-parameters -->
"""


@pytest.fixture
def repo(tmp_path, monkeypatch):
    (tmp_path / "demo.md").write_text(REFERENCE, encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"files": {"demo.md": {
        "source_urls": ["https://example.test/demo/"],
        "table_section_hashes": {"demo-parameters": "old", "demo-gone": "old"},
    }}}), encoding="utf-8")
    monkeypatch.setattr(sync_tables, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(sync_tables, "MANIFEST_PATH", manifest)
    monkeypatch.setattr(sync_tables, "fetch", lambda url: "")
    monkeypatch.setattr(sync_tables, "extract_tables", lambda html, url: {"demo-parameters": SOURCE})
    return tmp_path


def test_reports_changed_rows_without_vendor_text(repo, capsys):
    before = {p.name: p.read_bytes() for p in repo.iterdir()}
    assert sync_tables.main([]) == 1
    out = capsys.readouterr().out
    assert "CHANGED `demo.md` table `demo-parameters`" in out
    assert "row added: `Limit`" in out and "row removed: `Offset`" in out
    assert "row added: `Gain`" not in out
    assert "GONE `demo.md` table `demo-gone`" in out
    assert SENTENCE not in out
    assert {p.name: p.read_bytes() for p in repo.iterdir()} == before


def test_accept_stores_only_the_hash(repo, capsys):
    assert sync_tables.main(["--accept", "demo-parameters", "demo-gone"]) == 0
    manifest = (repo / "manifest.json").read_text(encoding="utf-8")
    hashes = json.loads(manifest)["files"]["demo.md"]["table_section_hashes"]
    assert hashes == {"demo-parameters": hashlib.sha256(SOURCE.encode()).hexdigest()}
    assert SENTENCE not in manifest
    assert (repo / "demo.md").read_text(encoding="utf-8") == REFERENCE


def test_accepted_table_that_we_left_out_is_reported_without_rows(repo, monkeypatch, capsys):
    sync_tables.main(["--accept", "demo-parameters", "demo-gone"])
    (repo / "demo.md").write_text("# demo\n", encoding="utf-8")
    capsys.readouterr()
    assert sync_tables.main([]) == 0
    changed = {"demo-parameters": SOURCE + "\n| More | x |"}
    monkeypatch.setattr(sync_tables, "extract_tables", lambda html, url: changed)
    assert sync_tables.main([]) == 1
    out = capsys.readouterr().out
    assert "CHANGED `demo.md` table `demo-parameters`" in out and "row added" not in out


def test_failed_fetch_reports_no_table_as_gone(repo, monkeypatch, capsys):
    def fail(url):
        raise OSError("offline")

    monkeypatch.setattr(sync_tables, "fetch", fail)
    assert sync_tables.main([]) == 1
    out = capsys.readouterr().out
    assert "FETCH FAILED" in out and "GONE" not in out


def test_tables_from_the_docs_have_matching_markers_and_rows():
    manifest = json.loads((ROOT / "maintainer" / "manifest.json").read_text(encoding="utf-8"))
    for rel_file, entry in manifest["files"].items():
        if not entry["source_urls"]:
            continue
        text = (ROOT / rel_file).read_text(encoding="utf-8")
        begins = re.findall(r"<!-- BEGIN TABLE: (\S+) -->", text)
        assert begins == re.findall(r"<!-- END TABLE: (\S+) -->", text), rel_file
        assert "VERBATIM" not in text, rel_file
        for slug in begins:
            assert sync_tables.row_names(sync_tables.local_table(text, slug)), slug
