# ADR-0005: Rewrite the copied Plexim descriptions, and keep manual text local

Date: 2026-12-25. Decided by the repository owner. Ticket: #20. This is not legal advice.

## Context

- The [licence boundary](../research/2026-09-28-licence-boundary.md) permits facts: names, defaults, units, ranges and signatures. It does not permit the sentences of Plexim in a public repository.
- `LICENSE-NOTES.md` says that the verbatim tables hold only facts. This is not correct. The tables in 12 reference files also hold description sentences from docs.plexim.com.
- About 280 description cells have 12 words or more. Two scripts with different word rules counted 285 and 278, and we read some of the cells. Example: the description of "Resistance" in `electrical-passive.md`.
- `maintainer/sync_tables.py` copies these tables from the website, so a refresh copies the sentences again.

## Decision

1. Rewrite the description cells before v1.0. Each cell keeps the facts and a short text in our own words, with the source URL.
2. Change `sync_tables.py`. It reports that a table changed at the source, and it does not write Plexim sentences.
3. The manual extractor (#11) is a local tool for users who have PLECS installed. It writes only to a cache folder outside git. It is not part of v1.0.

## Reasons

- The repository must obey its own licence rule. A directory listing brings more readers, so the rewrite comes before the listing.
- Agents can open the documentation page when a fact is missing. Thus the extractor does not block v1.0.

## Alternatives not chosen

- Ask Plexim for permission first: v1.0 waits for an answer with no known date.
- Keep the sentences and correct `LICENSE-NOTES.md`: the risk of an objection stays.
- Close #11: offline search and a check against the installed version are then not possible.

## Limits

The old text stays in the git history. This decision does not remove it.

## Effect on the issues

| Issue | Effect |
|---|---|
| New issue | Rewrite the cells in the 12 files, change `sync_tables.py`, and correct `LICENSE-NOTES.md`. This issue blocks #14. |
| #9 | The C-Script macro table is in the rewrite. The skill can reuse text from `PLECS-C-Script-Skill` (MIT) if it keeps the copyright notice and the licence text. It does not wait for #11. |
| #10 | The RPC tables are in the rewrite. Take nothing from `PLECS-Testauto-Skill`, which has no licence. |
| #11 | Move it after v1.0, with the scope in decision 3. |
