#!/usr/bin/env python3
"""Report PLECS docs tables that changed since the last review.

Reads URLs from manifest.json. For each URL:
  1. Fetches HTML (httpx).
  2. Extracts <table> and <dl> elements (BeautifulSoup) and renders them as Markdown.
  3. Compares the hash of each table with the hash in manifest.json.

The script never writes or prints a description from docs.plexim.com, because
that text belongs to Plexim (docs/adr/ADR-0005). It names the table and the rows
that are new or gone. A person or an agent then writes the cells in own words.

Tables in references/*.md sit between HTML comments:
  <!-- BEGIN TABLE: <slug> -->
  ...table markdown...
  <!-- END TABLE: <slug> -->

After the cells of a table are updated, `--accept <slug>` stores its new hash.
Exit code: 0 if no table changed, 1 otherwise.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bs4 import Tag

MAINTAINER_DIR = Path(__file__).resolve().parent
REPO_ROOT = MAINTAINER_DIR.parent
MANIFEST_PATH = MAINTAINER_DIR / "manifest.json"

CELL_RE = re.compile(r"(?<!\\)\|")


def slugify(url: str) -> str:
    return Path(url.rstrip("/")).name.replace(".html", "").lower()


def _clean_cell(text: str) -> str:
    """Escape pipes and collapse whitespace so the cell is markdown-safe."""
    return text.replace("|", "\\|").replace("\n", " ").strip()


def html_table_to_markdown(table: Tag) -> str:
    rows: list[list[str]] = []
    for tr in table.find_all("tr"):
        cells = [_clean_cell(td.get_text(" ", strip=True)) for td in tr.find_all(["td", "th"])]
        if cells:
            rows.append(cells)
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    out = ["| " + " | ".join(rows[0]) + " |"]
    out.append("| " + " | ".join(["---"] * width) + " |")
    for r in rows[1:]:
        out.append("| " + " | ".join(r) + " |")
    return "\n".join(out)


def dl_to_markdown(dl: Tag, header: tuple[str, str] = ("Name", "Description")) -> str:
    """Render a <dl>...</dl> as a 2-column Markdown table.

    PLECS docs encode component parameters and probe signals as definition
    lists rather than HTML tables. The dt is the parameter/probe name and
    the dd is its description (factual: units, defaults, ranges).
    """
    rows: list[tuple[str, str]] = []
    dts = dl.find_all("dt", recursive=False)
    dds = dl.find_all("dd", recursive=False)
    for dt, dd in zip(dts, dds):
        name = _clean_cell(dt.get_text(" ", strip=True))
        desc = _clean_cell(dd.get_text(" ", strip=True))
        if name or desc:
            rows.append((name, desc))
    if not rows:
        return ""
    out = [f"| {header[0]} | {header[1]} |", "| --- | --- |"]
    for name, desc in rows:
        out.append(f"| {name} | {desc} |")
    return "\n".join(out)


def fetch(url: str) -> str:
    import httpx

    resp = httpx.get(url, timeout=30, follow_redirects=True)
    resp.raise_for_status()
    return resp.text


PROBE_SECTIONS = {"probes", "probe-signals", "probe_signals"}


def _enclosing_section_id(node: Tag) -> str:
    for anc in node.parents:
        if getattr(anc, "name", None) == "section" and anc.get("id"):
            return anc.get("id")  # type: ignore[return-value]
    return "section"


def extract_tables(html: str, url: str) -> dict[str, str]:
    """Extract factual tables from a PLECS doc page.

    PLECS docs encode facts in two markups:
      * <table>...</table> (used on RPC / codegen / scripting pages).
      * <dl><dt>name</dt><dd>desc</dd>...</dl> for parameter and probe
        listings (used on every component page and on solver pages).
    Both are rendered to Markdown tables.
    """
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")
    base_slug = slugify(url)
    out: dict[str, str] = {}
    used_slugs: set[str] = set()

    def _add(slug: str, body: str) -> None:
        candidate = slug
        idx = 1
        while candidate in used_slugs:
            idx += 1
            candidate = f"{slug}-{idx}"
        used_slugs.add(candidate)
        out[candidate] = body

    # 1) Native HTML tables.
    for i, t in enumerate(soup.find_all("table")):
        md = html_table_to_markdown(t)
        if md:
            _add(f"{base_slug}-table-{i}", md)

    # 2) Top-level <dl> elements (skipping nested dls). Slug by enclosing
    #    section id so multiple parameter blocks on the same page stay
    #    distinct (e.g. solver page has 21 dls across 14 sections).
    for dl in soup.find_all("dl"):
        if dl.find_parent("dl") is not None:
            continue
        sec_id = _enclosing_section_id(dl)
        header = (
            ("Probe signal", "Description")
            if sec_id in PROBE_SECTIONS
            else ("Name", "Description")
        )
        md = dl_to_markdown(dl, header=header)
        if md:
            _add(f"{base_slug}-{sec_id}", md)
    return out


def row_names(table_md: str) -> list[str]:
    """Return the first cell of each body row of a Markdown table."""
    rows = [line for line in table_md.splitlines() if line.startswith("|")]
    return [CELL_RE.split(row)[1].strip() for row in rows[2:]]


def local_table(text: str, slug: str) -> str:
    begin, end = f"<!-- BEGIN TABLE: {slug} -->", f"<!-- END TABLE: {slug} -->"
    return text.partition(begin)[2].partition(end)[0]


def docs_drift(manifest: dict, accept: frozenset[str] = frozenset()) -> list[str]:
    """Return one Markdown line per changed table. Store the hashes of `accept` slugs."""
    issues: list[str] = []
    for rel_file, entry in manifest["files"].items():
        stored = entry.setdefault("table_section_hashes", {})
        text = (REPO_ROOT / rel_file).read_text(encoding="utf-8")
        seen: set[str] = set()
        complete = True
        for url in entry["source_urls"]:
            try:
                tables = extract_tables(fetch(url), url)
            except Exception as exc:
                issues.append(f"- FETCH FAILED `{rel_file}` ← {url}: {exc}")
                complete = False
                continue
            for slug, body in tables.items():
                seen.add(slug)
                digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
                if slug in accept:
                    stored[slug] = digest
                if stored.get(slug) == digest:
                    continue
                kind = "CHANGED" if slug in stored else "NEW"
                issues.append(f"- {kind} `{rel_file}` table `{slug}` (source: {url})")
                block = local_table(text, slug)
                if kind == "CHANGED" and block:
                    old, new = row_names(block), row_names(body)
                    issues += [f"  - row added: `{n}`" for n in new if n not in old]
                    issues += [f"  - row removed: `{n}`" for n in old if n not in new]
        if complete:
            for slug in sorted(set(stored) - seen):
                if slug in accept:
                    del stored[slug]
                else:
                    issues.append(f"- GONE `{rel_file}` table `{slug}`")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Report PLECS docs tables that changed.")
    parser.add_argument(
        "--accept", nargs="+", default=[], metavar="SLUG",
        help="store the present source hash of these tables, after their cells are updated",
    )
    args = parser.parse_args(argv)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    issues = docs_drift(manifest, frozenset(args.accept))
    if args.accept:
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(issues) if issues else "no docs drift")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
