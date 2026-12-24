# Contributing

- Read [AGENTS.md](AGENTS.md) first: single-file, stdlib-only Python in
  `bin/agent-skills-sync`; safety invariants are non-negotiable (never overwrite
  or delete a real path, `unlink` only removes our symlinks, duplicate
  skill names are errors).
- Every behaviour change needs a test in `tests/test_agent_skills_sync.py`:

  ```sh
  python3 -m unittest discover -s tests -v
  ```

- New agent support = one `AGENT_REGISTRY` entry (default skills dir,
  home marker, binary name) plus a table row in each of the three READMEs. Verify the path
  against that agent's own documentation and cite it in the PR.
- Keep templates embedded in `cmd_init` in sync with the three
  READMEs (en / 简体中文 / 한국어); new help strings go in the `HELP`
  dict in all three languages.
- No telemetry, no network calls, no dependencies. Ever.
