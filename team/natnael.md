# Natnael · Review cases, queue, audit and concurrency

[Team overview](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7) · [Shared interfaces](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/main/team/interfaces.md) · [Your branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/tree/work/natnael)

**Your handoff.** Confirm the observation link with Elias and send Sarda the workflow interfaces. Coordinate with Eman on a case to preserve during reimport and Eyosyas on the B7 demonstration.

## Start once

If you have write access, clone your assigned branch into a new folder.

```sh
git clone --branch work/natnael https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git b7-natnael
cd b7-natnael
```

Without write access, use GitHub’s **Fork** button first. Then use these commands instead, replacing `YOUR_LOGIN` with your GitHub username. They work even if your fork contains only the default branch.

```sh
git clone https://github.com/YOUR_LOGIN/ethiopian-market-price-monitor-b7.git b7-natnael
cd b7-natnael
git remote add upstream https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7.git
git fetch upstream
git switch -c work/natnael --no-track upstream/work/natnael
```

Check your Git identity and public email preference locally. Use your own account. Work through the four steps below in order. The files in the repository start empty. Write your work in the listed files, run the checks and inspect your diff before committing. Only use a suggested message if it accurately describes the change. If another component is pending, coordinate the integration check before marking a step complete.

## 01 · Define review cases and decision history

**Files you own in this step**

- [`sql/30_cases.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/natnael/sql/30_cases.sql)
- [`tests/natnael/test_cases.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/natnael/tests/natnael/test_cases.py)

**What you need.** Elias’s observation identity and an isolated test observation.

**Your task.** Design the review records and resolution audit. Link a case to a source observation. Agree on priorities, reasons, decision values and the rule for open cases.

**Check your work.** Test an unknown observation, invalid priority, blank reason and a second open case. Explain what should happen when a reviewer checks an observation again after resolution.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/30_cases.sql tests/natnael/test_cases.py
```

Once the work is ready and the branch is `work/natnael`, stage and commit only these paths.

```sh
git add -- sql/30_cases.sql tests/natnael/test_cases.py &&
git diff --cached --check -- sql/30_cases.sql tests/natnael/test_cases.py &&
git commit --only -m "review: define review cases and decision history" -- sql/30_cases.sql tests/natnael/test_cases.py
```

## 02 · Support duplicate filing and priority ordering

**Files you own in this step**

- [`sql/31_filing.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/natnael/sql/31_filing.sql)
- [`tests/natnael/test_queue.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/natnael/tests/natnael/test_queue.py)

**What you need.** Step 1 and at least three test observations.

**Your task.** Provide the filing operation and open queue. Return the existing case identifier when a reviewer files the same open observation again. Show the observation context in the queue.

**Check your work.** File a normal case and two high-priority cases. Confirm priority and age ordering, repeat a filing and check that the original case and reason are preserved.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/31_filing.sql tests/natnael/test_queue.py
```

Once the work is ready and the branch is `work/natnael`, stage and commit only these paths.

```sh
git add -- sql/31_filing.sql tests/natnael/test_queue.py &&
git diff --cached --check -- sql/31_filing.sql tests/natnael/test_queue.py &&
git commit --only -m "review: support duplicate filing and priority ordering" -- sql/31_filing.sql tests/natnael/test_queue.py
```

## 03 · Record a resolution and audit it atomically

**Files you own in this step**

- [`sql/32_resolution.sql`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/natnael/sql/32_resolution.sql)
- [`tests/natnael/test_audit.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/natnael/tests/natnael/test_audit.py)

**What you need.** Steps 1–2 and Sarda’s role names. Use a disposable database for direct SQL tests.

**Your task.** Provide the resolution operation and analyst history. Capture the actual database login and time in the audit, including for authorized direct SQL resolutions.

**Check your work.** Test all three decisions on separate cases. Check one direct SQL resolution, one invalid reason and an attempted second decision. Compare the source prices before and after review.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- sql/32_resolution.sql tests/natnael/test_audit.py
```

Once the work is ready and the branch is `work/natnael`, stage and commit only these paths.

```sh
git add -- sql/32_resolution.sql tests/natnael/test_audit.py &&
git diff --cached --check -- sql/32_resolution.sql tests/natnael/test_audit.py &&
git commit --only -m "review: record a resolution and audit it atomically" -- sql/32_resolution.sql tests/natnael/test_audit.py
```

## 04 · Exercise concurrent resolution and rollback

**Files you own in this step**

- [`tests/natnael/test_concurrency.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/natnael/tests/natnael/test_concurrency.py)
- [`tests/natnael/test_rollback.py`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/natnael/tests/natnael/test_rollback.py)
- [`evidence/natnael/review.md`](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/blob/work/natnael/evidence/natnael/review.md)

**What you need.** Step 3, Sarda’s role grants and two test logins. Use Eyosyas’s B7 evidence for the demonstration.

**Your task.** Use independent sessions for competing reviewers. In a separate test force a failure after a successful write. Demonstrate a review using one observation from a real B7 result.

**Check your work.** Record the isolation or locking behavior, both outcomes, the final decision and audit count. Verify the rollback leaves the case open with no audit. Distinguish the test cases from source data.

Review these files in your project clone. Leave other paths untouched.

```sh
git branch --show-current
git diff -- tests/natnael/test_concurrency.py tests/natnael/test_rollback.py evidence/natnael/review.md
```

Once the work is ready and the branch is `work/natnael`, stage and commit only these paths.

```sh
git add -- tests/natnael/test_concurrency.py tests/natnael/test_rollback.py evidence/natnael/review.md &&
git diff --cached --check -- tests/natnael/test_concurrency.py tests/natnael/test_rollback.py evidence/natnael/review.md &&
git commit --only -m "review: exercise concurrent resolution and rollback" -- tests/natnael/test_concurrency.py tests/natnael/test_rollback.py evidence/natnael/review.md
```

## Open your pull request

Push your work to your own branch or fork.

```sh
git push -u origin work/natnael
git log --oneline origin/main..HEAD
```

Open a pull request from `work/natnael` to [the team’s main branch](https://github.com/eyosyasgg/ethiopian-market-price-monitor-b7/pulls). Include your test commands, actual outcomes, relevant evidence and one design choice you can explain. Check that the changed files belong to you. Keep private student details out of the description.
