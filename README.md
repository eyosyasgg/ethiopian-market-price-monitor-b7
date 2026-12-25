# Ethiopian Market Price Monitor

**CS2030 · Section B · Group 7**

A team workspace for a PostgreSQL database and Python CLI that track Ethiopian market prices and the review of source observations.

**Starting state.** This repository contains the WFP snapshot, a work plan and empty implementation and test files. The plans describe future work. Each member writes and verifies their own contribution. No tests or results are claimed at setup.

## Choose your work plan

Each plan has four steps. Every step has its own paths, dependencies, acceptance checks and Git commands. The five work branches start from the same commit.

| Member and plan | Responsibility | Branch | Tests |
|---|---|---|---|
| [Elias](team/elias.md) | Data model, monthly views and indexing | [`work/elias`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/elias) | [Elias’s tests](tests/elias/) |
| [Eman](team/eman.md) | CSV validation, import and repeatability | [`work/eman`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/eman) | [Eman’s tests](tests/eman/) |
| [Eyosyas](team/eyosyas.md) | Four analyst reports and the B7 rule | [`work/eyosyas`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/eyosyas) | [Eyosyas’s tests](tests/eyosyas/) |
| [Natnael](team/natnael.md) | Review cases, queue, audit and concurrency | [`work/natnael`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/natnael) | [Natnael’s tests](tests/natnael/) |
| [Sarda](team/sarda.md) | Database roles, CLI, access checks and recovery | [`work/sarda`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/sarda) | [Sarda’s tests](tests/sarda/) |

1. Read [the shared interfaces and integration order](team/interfaces.md). Open your own plan and start on your branch.
2. Keep the source CSVs and team plans unchanged. Each plan lists the exact files for each commit. Confirm any change to another person’s interface with them first.
3. Record the actual checks you ran and any outstanding dependencies. A blank test file or a run with zero tests provides no evidence.
4. Open a pull request to `main` with your four commits. Link the tests and results, describe one design decision and identify the other branches you tested with. Use a merge method that preserves individual commits.

Public repositories allow anyone to read the files. Contributors with write access can push their own branch. Others can follow the fork instructions in their plan. Keep student numbers, passwords, personal configuration and database dumps out of commits.

## B7 comparison

Compare Chifra (3672) and Abaala (511) from January through December 2025. Use retail wheat flour (58), ETB per 100 KG and only the exact flag `actual`. A month qualifies when both markets have prices throughout the four-month window and exactly one exceeds its own high from the previous three calendar months. A tie does not exceed the high. Missing prices stay missing.

The demonstration should follow a qualifying result to a source observation, a review case and a recorded decision. Preserve the source price throughout.

## Inputs and attribution

The unmodified [price observations](wfp_food_prices_eth.csv) and [market directory](wfp_markets_eth.csv) come from the World Food Programme, WFP Price Database, [Ethiopia via HDX](https://data.humdata.org/dataset/wfp-food-prices-for-ethiopia), under [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/legalcode). See [snapshot notes and checksums](Data_Source.txt). Keep the local snapshot for reproducible results.

The planned stack is PostgreSQL, Python 3 and [Psycopg 3](https://www.psycopg.org/psycopg3/) from [requirements.txt](requirements.txt). The [runbook](docs/runbook.md) is assigned to Sarda and starts empty.

## Authorship

OpenAI Codex assisted with organizing this workspace and its planning materials. Follow the course policy for submitted work. Each member is responsible for their own code, tests and explanation. The group should complete the contribution record with actual commit and test links after review.
