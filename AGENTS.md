# Agent instructions

Read README.md first. This repo is the Agent Skills Sync CLI itself (not a
user's skills repo).

- Single-file, stdlib-only Python: `bin/agent-skills-sync` (plus the legacy
  `bin/skill-sync` alias wrapper). Keep it that way.
  No dependencies, no telemetry, no network calls.
- Safety invariants are non-negotiable: never overwrite/delete a real
  path (`--force` backs up to `.bak-<ts>`), `unlink` only removes
  symlinks into the repo, `adopt` moves + symlinks back and skips
  conflicts, duplicate skill names are errors.
- Any behavior change needs a test in `tests/test_agent_skills_sync.py`.
  Run: `python3 -m unittest discover -s tests -v`
- New agent = one `AGENT_REGISTRY` entry + a table row in each of the three READMEs; verify the
  skills path against that agent's own docs. Shared-hub agents (same
  dir as another) must not false-positive detection from the hub alone.
- The templates embedded in `cmd_init` (repo README/AGENTS/link.sh) are
  user-facing; keep them in sync with README.md / README.zh-CN.md / README.ko.md.
- Help text lives in the `HELP` dict (en/zh/ko): add every new string
  in all three languages.
- Before claiming done: run tests, an end-to-end smoke in a temp HOME
  (init → adopt --dry-run → adopt --link → status → doctor), and
  re-review your own diff for new problems.
