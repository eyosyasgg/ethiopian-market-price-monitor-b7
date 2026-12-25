# Eyosyas · Four analyst reports and the B7 rule

[Team overview](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7) · [Shared interfaces](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/main/team/interfaces.md) · [Your branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/eyosyas)

**Your handoff.** Agree on parameters and report output with Sarda. Share the coverage query with Elias for indexing and a real observation identifier with Natnael for the case demonstration.

## Start once

If you have write access, clone your assigned branch into a new folder.

```sh
git clone --branch work/eyosyas https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git b7-eyosyas
cd b7-eyosyas
```

Without write access, use GitHub’s **Fork** button first. Then use these commands instead, replacing `YOUR_LOGIN` with your GitHub username. They work even if your fork contains only the default branch.

```sh
git clone https://github.com/YOUR_LOGIN/ethiopian-market-price-monitor-b7.git b7-eyosyas
cd b7-eyosyas
git remote add upstream https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git
git fetch upstream
git switch -c work/eyosyas --no-track upstream/work/eyosyas
```

Check your Git identity and public email preference locally. Use your own account. Work through the four steps below in order. The files in the repository start empty. Write your work in the listed files, run the checks and inspect your diff before committing. Only use a suggested message if it accurately describes the change. If another component is pending, coordinate the integration check before marking a step complete.

## 01 · Build a calendar and monthly price history

**Files you own in this step**

- [`sql/reports/calendar.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/sql/reports/calendar.sql)
- [`sql/reports/history.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/sql/reports/history.sql)
- [`tests/eyosyas/test_history.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/tests/eyosyas/test_history.py)

**What you need.** Elias’s monthly view contract. You can specify the expected examples on paper first.

**Your task.** Define a shared series selection and a recursive calendar. Return every requested month for one market with traceable source IDs and exact flags. Agree on how to handle multiple records in a month.

**Check your work.** Check a one-month range and a range with an internal gap. Confirm that missing prices remain missing, including when a different flag exists. Check the requested range boundaries.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/reports/calendar.sql sql/reports/history.sql tests/eyosyas/test_history.py
```

Once the work is ready and the branch is `work/eyosyas`, stage and commit only these paths.

```sh
git add -- sql/reports/calendar.sql sql/reports/history.sql tests/eyosyas/test_history.py &&
git diff --cached --check -- sql/reports/calendar.sql sql/reports/history.sql tests/eyosyas/test_history.py &&
git commit --only -m "reports: build a calendar and monthly price history" -- sql/reports/calendar.sql sql/reports/history.sql tests/eyosyas/test_history.py
```

## 02 · Compare two markets and account for excluded months

**Files you own in this step**

- [`sql/reports/compare.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/sql/reports/compare.sql)
- [`design/comparison-algebra.md`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/design/comparison-algebra.md)
- [`tests/eyosyas/test_compare.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/tests/eyosyas/test_compare.py)

**What you need.** Step 1 and a two-market fixture.

**Your task.** Compare the selected markets in the requested order. Report the signed difference, matched count and excluded calendar months. Describe your selection, projection and join steps in relational algebra.

**Check your work.** Reverse the input markets and check the sign. Reconcile matched and excluded months with the calendar. Include an example with no overlap.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/reports/compare.sql design/comparison-algebra.md tests/eyosyas/test_compare.py
```

Once the work is ready and the branch is `work/eyosyas`, stage and commit only these paths.

```sh
git add -- sql/reports/compare.sql design/comparison-algebra.md tests/eyosyas/test_compare.py &&
git diff --cached --check -- sql/reports/compare.sql design/comparison-algebra.md tests/eyosyas/test_compare.py &&
git commit --only -m "reports: compare two markets and account for excluded months" -- sql/reports/compare.sql design/comparison-algebra.md tests/eyosyas/test_compare.py
```

## 03 · Report consecutive changes and area coverage

**Files you own in this step**

- [`sql/reports/changes.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/sql/reports/changes.sql)
- [`sql/reports/coverage.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/sql/reports/coverage.sql)
- [`tests/eyosyas/test_changes.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/tests/eyosyas/test_changes.py)
- [`tests/eyosyas/test_coverage.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/tests/eyosyas/test_coverage.py)

**What you need.** Step 1 and Elias’s market directory. Use a small fixture before the full snapshot.

**Your task.** Support an absolute change threshold and distinct-month coverage by area and exact flag. Make both reports usable from the CLI.

**Check your work.** Check a threshold boundary, a gap between observations, a market with zero matching months and a multi-flag selection. Hand the fixed Afar inputs to Elias.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/reports/changes.sql sql/reports/coverage.sql tests/eyosyas/test_changes.py tests/eyosyas/test_coverage.py
```

Once the work is ready and the branch is `work/eyosyas`, stage and commit only these paths.

```sh
git add -- sql/reports/changes.sql sql/reports/coverage.sql tests/eyosyas/test_changes.py tests/eyosyas/test_coverage.py &&
git diff --cached --check -- sql/reports/changes.sql sql/reports/coverage.sql tests/eyosyas/test_changes.py tests/eyosyas/test_coverage.py &&
git commit --only -m "reports: report consecutive changes and area coverage" -- sql/reports/changes.sql sql/reports/coverage.sql tests/eyosyas/test_changes.py tests/eyosyas/test_coverage.py
```

## 04 · Trace B7 results to four months of observations

**Files you own in this step**

- [`sql/reports/b7.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/sql/reports/b7.sql)
- [`tests/eyosyas/test_b7.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/tests/eyosyas/test_b7.py)
- [`evidence/eyosyas/b7.md`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eyosyas/evidence/eyosyas/b7.md)

**What you need.** Steps 1–2 for the logic, then Eman’s full import for the snapshot check.

**Your task.** Extend the comparison for the B7 assignment. Show the two markets, current and prior prices, months and source observation identifiers behind each qualifying result.

**Check your work.** Compare your output against a manual check of the supplied CSV. Test a tie, both markets exceeding their highs, a missing month and the start of the selected period. Save a source observation ID for the review demo.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/reports/b7.sql tests/eyosyas/test_b7.py evidence/eyosyas/b7.md
```

Once the work is ready and the branch is `work/eyosyas`, stage and commit only these paths.

```sh
git add -- sql/reports/b7.sql tests/eyosyas/test_b7.py evidence/eyosyas/b7.md &&
git diff --cached --check -- sql/reports/b7.sql tests/eyosyas/test_b7.py evidence/eyosyas/b7.md &&
git commit --only -m "reports: trace B7 results to four months of observations" -- sql/reports/b7.sql tests/eyosyas/test_b7.py evidence/eyosyas/b7.md
```

## Open your pull request

Push your work to your own branch or fork.

```sh
git push -u origin work/eyosyas
git log --oneline origin/main..HEAD
```

Open a pull request from `work/eyosyas` to [the team’s main branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/pulls). Include your test commands, actual outcomes, relevant evidence and one design choice you can explain. Check that the changed files belong to you. Keep private student details out of the description.
