# Eman · CSV validation, import and repeatability

[Team overview](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7) · [Shared interfaces](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/main/team/interfaces.md) · [Your branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/eman)

**Your handoff.** Tell Elias which optional fields the parser preserves and agree on the refresh step. Give Sarda the import inputs, output fields and failure behavior before CLI work begins.

## Start once

If you have write access, clone your assigned branch into a new folder.

```sh
git clone --branch work/eman https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git b7-eman
cd b7-eman
```

Without write access, use GitHub’s **Fork** button first. Then use these commands instead, replacing `YOUR_LOGIN` with your GitHub username. They work even if your fork contains only the default branch.

```sh
git clone https://github.com/YOUR_LOGIN/ethiopian-market-price-monitor-b7.git b7-eman
cd b7-eman
git remote add upstream https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git
git fetch upstream
git switch -c work/eman --no-track upstream/work/eman
```

Check your Git identity and public email preference locally. Use your own account. Work through the four steps below in order. The files in the repository start empty. Write your work in the listed files, run the checks and inspect your diff before committing. Only use a suggested message if it accurately describes the change. If another component is pending, coordinate the integration check before marking a step complete.

## 01 · Validate WFP market and price records

**Files you own in this step**

- [`snapshot.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eman/snapshot.py)
- [`tests/eman/test_snapshot.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eman/tests/eman/test_snapshot.py)

**What you need.** Both WFP files. This step can run independently of PostgreSQL.

**Your task.** Read both supplied headers and decide which fields are mandatory. Validate IDs, dates, prices and locations. Preserve exact source names, units and flags, including comma-containing flags.

**Check your work.** Exercise a valid record, blank optional value, malformed record and negative price. Show the filename and source line for rejected input. Use synthetic records outside the source CSVs.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- snapshot.py tests/eman/test_snapshot.py
```

Once the work is ready and the branch is `work/eman`, stage and commit only these paths.

```sh
git add -- snapshot.py tests/eman/test_snapshot.py &&
git diff --cached --check -- snapshot.py tests/eman/test_snapshot.py &&
git commit --only -m "import: validate WFP market and price records" -- snapshot.py tests/eman/test_snapshot.py
```

## 02 · Track import runs and rejected lines

**Files you own in this step**

- [`sql/20_import_log.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eman/sql/20_import_log.sql)
- [`tests/eman/test_import_log.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eman/tests/eman/test_import_log.py)

**What you need.** An empty test database and the agreed schema name.

**Your task.** Design the import history and row rejection records. Record the supplied files’ checksums, run totals and enough detail to identify each rejected line.

**Check your work.** Show that two files can each have an error at the same line number in a run. Verify that each rejection refers to a real run and totals cannot be negative.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/20_import_log.sql tests/eman/test_import_log.py
```

Once the work is ready and the branch is `work/eman`, stage and commit only these paths.

```sh
git add -- sql/20_import_log.sql tests/eman/test_import_log.py &&
git diff --cached --check -- sql/20_import_log.sql tests/eman/test_import_log.py &&
git commit --only -m "import: track import runs and rejected lines" -- sql/20_import_log.sql tests/eman/test_import_log.py
```

## 03 · Load validated records and refresh monthly summaries

**Files you own in this step**

- [`importer.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eman/importer.py)
- [`tests/eman/test_load.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eman/tests/eman/test_load.py)

**What you need.** Steps 1–2 and Elias’s catalog, observations and summary objects.

**Your task.** Connect the parser, database writes, run history and summary refresh. Agree with Sarda on how the CLI calls the loader. Preserve the original price and maintain source identity.

**Check your work.** On a fresh database, compare the imported counts with both CSVs. Check optional blanks, source flags and summary totals. Exercise a failed load in an isolated transaction.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- importer.py tests/eman/test_load.py
```

Once the work is ready and the branch is `work/eman`, stage and commit only these paths.

```sh
git add -- importer.py tests/eman/test_load.py &&
git diff --cached --check -- importer.py tests/eman/test_load.py &&
git commit --only -m "import: load validated records and refresh monthly summaries" -- importer.py tests/eman/test_load.py
```

## 04 · Verify reimport and rejection behavior

**Files you own in this step**

- [`tests/eman/test_reimport.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eman/tests/eman/test_reimport.py)
- [`evidence/eman/import.md`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/eman/evidence/eman/import.md)

**What you need.** Step 3 and Natnael’s review workflow. Arrange one existing case before repeating the load.

**Your task.** Run the same snapshot again after a review case exists. Test a separate sample with a duplicate line and an invalid value. Keep the source files unchanged.

**Check your work.** Record run counts, the rejected lines and their reasons. Compare observation identities and review history before and after reimport. Explain how a changed record with an existing key is handled.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- tests/eman/test_reimport.py evidence/eman/import.md
```

Once the work is ready and the branch is `work/eman`, stage and commit only these paths.

```sh
git add -- tests/eman/test_reimport.py evidence/eman/import.md &&
git diff --cached --check -- tests/eman/test_reimport.py evidence/eman/import.md &&
git commit --only -m "import: verify reimport and rejection behavior" -- tests/eman/test_reimport.py evidence/eman/import.md
```

## Open your pull request

Push your work to your own branch or fork.

```sh
git push -u origin work/eman
git log --oneline origin/main..HEAD
```

Open a pull request from `work/eman` to [the team’s main branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/pulls). Include your test commands, actual outcomes, relevant evidence and one design choice you can explain. Check that the changed files belong to you. Keep private student details out of the description.
