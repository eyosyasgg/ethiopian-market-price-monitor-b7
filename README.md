# Ethiopian Market Price Monitor

**CS2030 · Section B · Group 7 · Reference implementation**

This repository organizes an existing worked example generated with OpenAI Codex. The five branch names identify who will review each area. The import commits preserve the example’s provenance. They do not represent work authored by those reviewers.

Use [the combined project on main](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/main) for setup and verification. Each work branch contains one part of that project. Its four commits build on the shared `reference-base` tag. Read the [commit guide](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/main/docs/code-map.md) for the sequence and exact source files.

| Reviewer | Area | Code |
|---|---|---|
| Elias | Model, summary views and index | [work/elias](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/elias) |
| Eman | CSV import and provenance | [work/eman](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/eman) |
| Eyosyas | Reports and the B7 comparison | [work/eyosyas](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/eyosyas) |
| Natnael | Cases and audited decisions | [work/natnael](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/natnael) |
| Sarda | Roles, CLI and recovery | [work/sarda](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/sarda) |

## Working with the reference

Start new changes from the combined `main` branch. Use your own Git identity and link the tests you actually ran in your pull request. Keep student IDs, credentials and database dumps private.

The unmodified market directory and price snapshot come from the World Food Programme, WFP Price Database, [Ethiopia via HDX](https://data.humdata.org/dataset/wfp-food-prices-for-ethiopia) under [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/legalcode). The [source notes](Data_Source.txt) give file checksums and retrieval details.
