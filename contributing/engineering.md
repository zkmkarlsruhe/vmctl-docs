---
title: "Engineering rules"
---

The rules every vmctl repo follows. Most code here is written and changed by coding agents under
review, so the rules target the failure modes of that workflow: duplicated code instead of reuse,
files too large to read in one pass, errors swallowed to make something "work", and tests that
pass no matter what the code does. Each repo's `AGENTS.md` points here and adds only its own
commands and exceptions. Change these rules in the same MR as the code that needs the change.

## 1. Size limits

| Unit | Target | Hard limit (CI) |
|------|--------|-----------------|
| Source file (`.py .ts .tsx .js .sh …`) | ≤ 400 lines | 800 lines |
| Python function / method | ≤ 60 lines | 100 lines |
| Python class | ≤ 300 lines | 500 lines |

- `scripts/check_sizes.py` enforces the hard limits in every repo's CI.
- Existing violations are frozen in `.size-limits.json`. They may shrink, never grow. Touching an
  over-limit file means extracting something first, then making the change.
- Generated and vendored code (`*.min.js`, `*.d.ts`, `vendor/`, `dist/`) is exempt.
- Run it with Python 3.14, the CI interpreter. 3.14 also parses Python 2 style
  `except A, B:` (PEP 758), so older interpreters measure fewer guest-side files.
- Why: agent read tools page at about 2000 lines, and edit accuracy drops on long inputs. A file
  that fits one read is understood whole; a 6000-line file is understood in fragments.
- Split by responsibility, not by line count. A file split into `part1.py` and `part2.py` meets the
  limit and fails the rule.

## 2. Structure

- **Group by feature.** Code that changes together lives together (route, logic, schema, test of
  one feature), instead of `models/`, `services/`, `utils/` across the whole repo.
- **Deep modules.** A small public interface over a substantial implementation. Few exported
  names; the rest is private (`_name`, unexported).
- **Ports for fast-moving dependencies.** LLM SDKs, agent frameworks, storage and queue libraries
  are imported in exactly one adapter module. A `banned-api` ruff rule enforces it (see
  artwork-autopsy and rvmc `pyproject.toml`).
- **Cross-cutting concerns exist once.** Auth, config, logging, retries, paths and the QEMU/VM
  wire protocol live in one place (`vmctl-core` where shared across repos). A feature never brings
  its own copy.
- **Search before you write.** Before adding a helper, grep for an existing one. Two ways to do
  the same thing is a bug.

## 3. Code style

- **Python:** ruff `^0.17.6` (lint + format), line length 100. Type hints on every public
  function. mypy on the packages listed in CI. Every repo uses the same ruff baseline:

  ```toml
  [tool.ruff.lint]
  select = ["E", "W", "F", "I", "UP", "B", "SIM", "RUF", "TID"]
  ignore = ["E501"]  # line length is the formatter's job

  [tool.ruff.lint.per-file-ignores]
  "tests/*" = ["B"]

  [tool.ruff.format]
  docstring-code-format = true
  ```

  Repos may add: `target-version` (their runtime), `banned-api` seams, `extend-exclude`, and
  per-file ignores with a one-line reason (e.g. code that runs on a guest's old interpreter is
  exempt from `UP`). They do not add or drop rule families. `N` (pep8-naming) is not in the
  baseline: deliberate module aliases and exception names would need about 140 exemptions.
- **TypeScript:** `strict: true`, `tsc` as the type gate, biome for lint + format where the repo
  has it configured.
- **Explicit over dynamic.** Imports, calls and registrations must be findable with grep. No
  `getattr` dispatch, string-keyed registries or star imports where a direct import works. Agents
  and humans navigate by text search.
- **Unique, specific names.** `promote_golden_bundle`, not `process`. A name that greps to 40
  unrelated hits is not a name.
- **Comments say why**, never what the next line does. A rule or invariant that the code cannot
  show gets one line.
- **Errors are loud.** No `except Exception: pass`, no bare `except`, no silent fallback values,
  no `|| true` in scripts without a comment. Catch the specific exception you can handle; let the
  rest propagate.
- **Validate at trust boundaries** (HTTP input, guest-agent messages, uploaded bundles), then
  trust typed values inside.
- **Dependencies:** a new dependency needs a reason in the MR. Never pin or downgrade to make an
  error go away; fix the cause on the current version.
- **Shortcuts are marked:** `# shortcut: <the limit>, <when to upgrade>`.

## 4. Tests

- **Test behaviour through the public interface**, not internal calls. A refactor that keeps
  behaviour must keep the tests green without editing them.
- **Mock only at process boundaries:** network, QEMU/VM, clock, filesystem outside `tmp_path`.
  Inside the process use real objects or hand-written fakes. A test that asserts a mock returned
  what it was told to return tests nothing.
- **Expected values are derived by hand** or taken from a reference output, never computed with
  the same logic as the code under test.
- **Every test must be able to fail.** Check: break the code on purpose, the test goes red.
- **Bug fix = regression test first.** Write the test, see it fail without the fix, then fix.
- **Never weaken a test to get green.** Editing an assertion, adding `skip`/`xfail` or deleting a
  test needs an explicit line in the MR description saying why.
- **Deterministic:** no `sleep`, no unseeded randomness, no real network, no wall clock, files only
  under `tmp_path`. A flaky test is a failing test.
- **Markers:** unmarked = unit (fast, no I/O beyond `tmp_path`); `integration` = real services;
  `vm` = needs a running emulator. The default `pytest` run is unit only and stays under 60 s.
- **Layout:** `tests/` mirrors the package (`vmctl_core/capture.py` -> `tests/test_capture.py`).
  Test files follow the same size limits.
- **Fixtures** are small, synthetic and committed. No artwork data, titles, artists or work disks
  in any repo.

## 5. Working on the code

- **One worktree and one branch per task.** Several agents work the same repos concurrently.
- **Small MRs.** One concern per MR. A refactor and a behaviour change are two MRs.
- **Plan first** for changes across more than about three files: write down which files change
  and why before editing.
- **Run the gate before pushing:** the same commands as the repo's CI `check` job (listed in its
  `AGENTS.md`). The pipeline is the authority; MRs merge on green, never by hand.
- **Leave it smaller.** When you touch a file, remove dead code and duplication in the lines you
  touch. Do not reformat unrelated code.
- **No attribution lines** for tools or models in commits, MRs or code.
