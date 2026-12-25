# Sarda · Database roles, CLI, access checks and recovery

[Team overview](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7) · [Shared interfaces](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/main/team/interfaces.md) · [Your branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/sarda)

**Your handoff.** Publish the role names and CLI expectations early. Confirm every module’s inputs with its owner. Collect the verified setup order and recovery steps in your runbook.

## Start once

If you have write access, clone your assigned branch into a new folder.

```sh
git clone --branch work/sarda https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git b7-sarda
cd b7-sarda
```

Without write access, use GitHub’s **Fork** button first. Then use these commands instead, replacing `YOUR_LOGIN` with your GitHub username. They work even if your fork contains only the default branch.

```sh
git clone https://github.com/YOUR_LOGIN/ethiopian-market-price-monitor-b7.git b7-sarda
cd b7-sarda
git remote add upstream https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git
git fetch upstream
git switch -c work/sarda --no-track upstream/work/sarda
```

Check your Git identity and public email preference locally. Use your own account. Work through the four steps below in order. The files in the repository start empty. Write your work in the listed files, run the checks and inspect your diff before committing. Only use a suggested message if it accurately describes the change. If another component is pending, coordinate the integration check before marking a step complete.

## 01 · Provision role groups and disposable test logins

**Files you own in this step**

- [`sql/00_roles.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/sql/00_roles.sql)
- [`tests/demo_roles.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/tests/demo_roles.sql)
- [`tests/sarda/test_roles.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/tests/sarda/test_roles.py)

**What you need.** A local PostgreSQL test cluster. Confirm the role names with all four teammates.

**Your task.** Plan separate importer, analyst and reviewer privileges. Support two distinct reviewer logins for the concurrency test. Keep learning accounts separate from normal deployment.

**Check your work.** Verify group membership and distinct database identities in an isolated cluster. Document how to select a login without embedding credentials in the repository.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/00_roles.sql tests/demo_roles.sql tests/sarda/test_roles.py
```

Once the work is ready and the branch is `work/sarda`, stage and commit only these paths.

```sh
git add -- sql/00_roles.sql tests/demo_roles.sql tests/sarda/test_roles.py &&
git diff --cached --check -- sql/00_roles.sql tests/demo_roles.sql tests/sarda/test_roles.py &&
git commit --only -m "app: provision role groups and disposable test logins" -- sql/00_roles.sql tests/demo_roles.sql tests/sarda/test_roles.py
```

## 02 · Connect the Python CLI to reports and reviews

**Files you own in this step**

- [`monitor.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/monitor.py)
- [`tests/sarda/test_cli.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/tests/sarda/test_cli.py)

**What you need.** Start with argument handling and interface agreements. Complete integration when the import, report and review modules are available.

**Your task.** Define import, history, compare, changes, coverage, b7, file, queue, resolve and cases commands. Agree on I/O with each owner. Keep connection settings external and bind user-supplied values.

**Check your work.** Exercise help, invalid dates, exact flags, threshold validation and a report-to-case path. Check that a failure is visible to callers and the review is visible in a later session.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- monitor.py tests/sarda/test_cli.py
```

Once the work is ready and the branch is `work/sarda`, stage and commit only these paths.

```sh
git add -- monitor.py tests/sarda/test_cli.py &&
git diff --cached --check -- monitor.py tests/sarda/test_cli.py &&
git commit --only -m "app: connect the Python CLI to reports and reviews" -- monitor.py tests/sarda/test_cli.py
```

## 03 · Apply and test database access rules

**Files you own in this step**

- [`sql/40_grants.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/sql/40_grants.sql)
- [`tests/sarda/test_permissions.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/tests/sarda/test_permissions.py)
- [`evidence/sarda/access.md`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/evidence/sarda/access.md)

**What you need.** Step 1, Elias’s views, Eman’s import log and Natnael’s workflow objects.

**Your task.** Apply the final grants after all objects exist. Verify the rights of each role with an actual login and record both successful and denied actions.

**Check your work.** Confirm analysts can read status but cannot file or edit cases, reviewers can process cases but cannot alter source or audit records, and importers can load without filing. Redact credentials.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/40_grants.sql tests/sarda/test_permissions.py evidence/sarda/access.md
```

Once the work is ready and the branch is `work/sarda`, stage and commit only these paths.

```sh
git add -- sql/40_grants.sql tests/sarda/test_permissions.py evidence/sarda/access.md &&
git diff --cached --check -- sql/40_grants.sql tests/sarda/test_permissions.py evidence/sarda/access.md &&
git commit --only -m "app: apply and test database access rules" -- sql/40_grants.sql tests/sarda/test_permissions.py evidence/sarda/access.md
```

## 04 · Verify backup and restore into a second database

**Files you own in this step**

- [`tests/sarda/test_restore.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/tests/sarda/test_restore.py)
- [`evidence/sarda/restore.md`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/evidence/sarda/restore.md)
- [`docs/runbook.md`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/sarda/docs/runbook.md)

**What you need.** All components, test cases and at least one committed resolution. Keep the original database intact.

**Your task.** Write a runbook from an empty database through import, reporting and review. Back up a populated disposable database and restore into a different empty database. Include the prerequisites for roles.

**Check your work.** Record source and restored row counts and ordered review histories. Explain the role of write-ahead logging after a crash. Have another member try the runbook. Keep dumps and credentials outside Git.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- tests/sarda/test_restore.py evidence/sarda/restore.md docs/runbook.md
```

Once the work is ready and the branch is `work/sarda`, stage and commit only these paths.

```sh
git add -- tests/sarda/test_restore.py evidence/sarda/restore.md docs/runbook.md &&
git diff --cached --check -- tests/sarda/test_restore.py evidence/sarda/restore.md docs/runbook.md &&
git commit --only -m "app: verify backup and restore into a second database" -- tests/sarda/test_restore.py evidence/sarda/restore.md docs/runbook.md
```

## Open your pull request

Push your work to your own branch or fork.

```sh
git push -u origin work/sarda
git log --oneline origin/main..HEAD
```

Open a pull request from `work/sarda` to [the team’s main branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/pulls). Include your test commands, actual outcomes, relevant evidence and one design choice you can explain. Check that the changed files belong to you. Keep private student details out of the description.
