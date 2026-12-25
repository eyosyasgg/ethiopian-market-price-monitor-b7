# Elias · Data model, monthly views and indexing

[Team overview](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7) · [Shared interfaces](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/main/team/interfaces.md) · [Your branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/elias)

**Your handoff.** Share the catalog and observation fields with Eman, Eyosyas and Natnael after steps 1–2. Schedule the plan comparison with Eyosyas after the first full import.

## Start once

If you have write access, clone your assigned branch into a new folder.

```sh
git clone --branch work/elias https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git b7-elias
cd b7-elias
```

Without write access, use GitHub’s **Fork** button first. Then use these commands instead, replacing `YOUR_LOGIN` with your GitHub username. They work even if your fork contains only the default branch.

```sh
git clone https://github.com/YOUR_LOGIN/ethiopian-market-price-monitor-b7.git b7-elias
cd b7-elias
git remote add upstream https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git
git fetch upstream
git switch -c work/elias --no-track upstream/work/elias
```

Check your Git identity and public email preference locally. Use your own account. Work through the four steps below in order. The files in the repository start empty. Write your work in the listed files, run the checks and inspect your diff before committing. Only use a suggested message if it accurately describes the change. If another component is pending, coordinate the integration check before marking a step complete.

## 01 · Define market and commodity records

**Files you own in this step**

- [`sql/10_catalog.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/sql/10_catalog.sql)
- [`tests/elias/test_catalog.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/tests/elias/test_catalog.py)

**What you need.** The two source headers and the team’s naming agreement.

**Your task.** Decide what a market row and a commodity row mean. Preserve WFP identifiers, location details, commodity name and category. Agree on optional fields with Eman.

**Check your work.** Use an empty test database. Exercise duplicate IDs, optional location fields and an invalid coordinate. Record which rows the database accepts.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/10_catalog.sql tests/elias/test_catalog.py
```

Once the work is ready and the branch is `work/elias`, stage and commit only these paths.

```sh
git add -- sql/10_catalog.sql tests/elias/test_catalog.py &&
git diff --cached --check -- sql/10_catalog.sql tests/elias/test_catalog.py &&
git commit --only -m "model: define market and commodity records" -- sql/10_catalog.sql tests/elias/test_catalog.py
```

## 02 · Model observation identity and dependencies

**Files you own in this step**

- [`sql/11_observations.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/sql/11_observations.sql)
- [`design/model.dot`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/design/model.dot)
- [`design/keys.md`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/design/keys.md)
- [`tests/elias/test_observations.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/tests/elias/test_observations.py)

**What you need.** Step 1 and a short design discussion with Eman and Natnael.

**Your task.** Design the observation relation. Draw the entities, cardinalities and participation constraints, including the import and review relationships agreed with their owners. Use your own dependencies and closures to justify the keys and normal form.

**Check your work.** Try a duplicate source key, an orphan and two genuinely different series on one date. Document the outcome. Explain any decomposition, including losslessness and dependency preservation.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/11_observations.sql design/model.dot design/keys.md tests/elias/test_observations.py
```

Once the work is ready and the branch is `work/elias`, stage and commit only these paths.

```sh
git add -- sql/11_observations.sql design/model.dot design/keys.md tests/elias/test_observations.py &&
git diff --cached --check -- sql/11_observations.sql design/model.dot design/keys.md tests/elias/test_observations.py &&
git commit --only -m "model: model observation identity and dependencies" -- sql/11_observations.sql design/model.dot design/keys.md tests/elias/test_observations.py
```

## 03 · Provide monthly prices and refreshable summaries

**Files you own in this step**

- [`sql/12_monthly.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/sql/12_monthly.sql)
- [`tests/elias/test_monthly.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/tests/elias/test_monthly.py)

**What you need.** Step 2. Use a disposable fixture while the importer is in progress.

**Your task.** Expose observations by calendar month for the reports. Provide the monthly summary and agree with Eman on the refresh entry point. Keep source flags and observation IDs accessible.

**Check your work.** Compare the summary with a small hand-counted fixture before and after a refresh. Use more than one flag and verify the stored counts and price statistics.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/12_monthly.sql tests/elias/test_monthly.py
```

Once the work is ready and the branch is `work/elias`, stage and commit only these paths.

```sh
git add -- sql/12_monthly.sql tests/elias/test_monthly.py &&
git diff --cached --check -- sql/12_monthly.sql tests/elias/test_monthly.py &&
git commit --only -m "model: provide monthly prices and refreshable summaries" -- sql/12_monthly.sql tests/elias/test_monthly.py
```

## 04 · Measure the coverage index on fixed inputs

**Files you own in this step**

- [`sql/report_index.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/sql/report_index.sql)
- [`tests/elias/test_plan.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/tests/elias/test_plan.py)
- [`evidence/elias/coverage.md`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/elias/evidence/elias/coverage.md)

**What you need.** Eman’s imported snapshot and Eyosyas’s coverage report. Use a fresh test database without the proposed index.

**Your task.** Take a baseline for Eyosyas’s Afar coverage report, then evaluate your proposed index with the same inputs. Keep the index outside normal setup until the baseline is recorded.

**Check your work.** Save both real plans, database version, timings and a result comparison. Identify scan and join types. Explain any remaining sequential scan and avoid generalizing from one timing.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/report_index.sql tests/elias/test_plan.py evidence/elias/coverage.md
```

Once the work is ready and the branch is `work/elias`, stage and commit only these paths.

```sh
git add -- sql/report_index.sql tests/elias/test_plan.py evidence/elias/coverage.md &&
git diff --cached --check -- sql/report_index.sql tests/elias/test_plan.py evidence/elias/coverage.md &&
git commit --only -m "model: measure the coverage index on fixed inputs" -- sql/report_index.sql tests/elias/test_plan.py evidence/elias/coverage.md
```

## Open your pull request

Push your work to your own branch or fork.

```sh
git push -u origin work/elias
git log --oneline origin/main..HEAD
```

Open a pull request from `work/elias` to [the team’s main branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/pulls). Include your test commands, actual outcomes, relevant evidence and one design choice you can explain. Check that the changed files belong to you. Keep private student details out of the description.
