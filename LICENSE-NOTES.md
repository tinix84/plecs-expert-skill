# License Notes

`docs.plexim.com` content is Plexim's proprietary documentation. The skills keep only **facts** from it: names, defaults, units, ranges, signatures and formulas. All descriptions, in tables and in prose, are in our own words. Each table names its source page.

Until December 2026 the tables also held description sentences from Plexim. They were rewritten for [ADR-0005](docs/adr/ADR-0005-plexim-text-and-manual-extractor.md). The old text stays in the git history. `maintainer/sync_tables.py` reports a changed table and does not copy its text.

| File | Source URL | Facts from the source | Our own words |
|------|-----------|-------------------|---------------------|
| `skills/plecs-components/references/electrical-passive.md` | https://docs.plexim.com/plecs/latest/components-by-category/resistor/ + inductor + capacitor + transformer | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-components/references/electrical-sources.md` | https://docs.plexim.com/plecs/latest/components-by-category/acvoltagesource/ + dcvoltagesource + controlledvoltagesource + controlledcurrentsource | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-components/references/electrical-switches.md` | https://docs.plexim.com/plecs/latest/components-by-category/mosfet/ + igbt + diode + switch | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-components/references/electrical-meters.md` | https://docs.plexim.com/plecs/latest/components-by-category/voltmeter/ + ammeter + scope | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-components/references/magnetic.md` | https://docs.plexim.com/plecs/latest/components-by-category/magneticpermeance/ + constantmmf + fluxratemeter | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-components/references/thermal.md` | https://docs.plexim.com/plecs/latest/components-by-category/heatsink/ + thermalcapacitor + ambienttemperature | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-components/references/control.md` | https://docs.plexim.com/plecs/latest/components-by-category/continuouspidcontroller/ + transferfcn + statemachines | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-components/references/system.md` | https://docs.plexim.com/plecs/latest/components-by-category/subsystem/ + conf_subsystem + masking-subsystems | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-expert/references/rpc-api.md` | https://docs.plexim.com/plecs/latest/scripting/ | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-expert/references/solver.md` | https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/ | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-expert/references/codegen.md` | https://docs.plexim.com/plecs/latest/codegeneration/ | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-expert/references/cscript.md` | https://docs.plexim.com/plecs/latest/c-scripts/ | names, defaults, units, signatures in tables | table descriptions, prose |
| `skills/plecs-grammar/references/plecs-xml-grammar.md` | n/a (no public docs page) | n/a | hand-authored from `data/*.plecs` samples in Task 15 |
| `skills/plecs-expert/references/url-index.md` | n/a (URL list only) | n/a | URL pointers (no Plexim prose mirrored) |
