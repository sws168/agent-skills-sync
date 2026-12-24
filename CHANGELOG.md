# Changelog

## 0.3.0 — 2026-12-25

- Renamed **skill-sync → Agent Skills Sync** (repo `agent-skills-sync`,
  command `agent-skills-sync`). Legacy `skill-sync` command, `SKILL_SYNC_*`
  env vars and `~/.config/skill-sync/config.json` still work; new
  `AGENT_SKILLS_SYNC_*` names and
  `~/.config/agent-skills-sync/config.json` take precedence.
- Trilingual docs and CLI help: English, 简体中文, 한국어
  (`README.md` / `README.zh-CN.md` / `README.ko.md`, cross-linked;
  `--lang en|zh|ko`, `AGENT_SKILLS_SYNC_LANG`, or locale detection).
- Removing a skill now leaves other skills linked in agent directories.
- Fresh checkouts preserve executable CLI and installer permissions and LF
  script line endings. Generated repository files support Python 3.9.
- Cross-platform CI covers Linux (Python 3.9, 3.11, 3.13), Windows and
  macOS (Python 3.11, 3.13).

## 0.2.0 — unreleased (as skill-sync; renamed in 0.3.0, names below superseded)

- Agent registry with auto-detection: Claude Code, Codex, DeepSeek
  Harness (shared `~/.agents/skills` hub, de-duplicated), Cursor,
  Copilot, Gemini, Hermes, Grok, OpenCode; config file
  (`~/.config/skill-sync/config.json`), `SKILL_SYNC_<NAME>_DIR` env
  overrides, `--agent` / `--all-agents` / `--agent-dir name=path`.
- `adopt`: harvest unmanaged skills from agent folders (incl. one level
  of category nesting), classify mine/vendor with printed reasons,
  move into the repo and symlink back; `--dry-run`, `--only`,
  `--mine`/`--vendor`, `--link`.
- `doctor`: repo/git/frontmatter/license/link/unmanaged diagnostics,
  `--json`, non-zero exit on errors.
- `new` scaffold and `remove` (moves to `repo/.trash/`, never deletes).
- `agents` command; `--json` for status/list; `--version`.
- Colour output (TTY-aware, `NO_COLOR`, `--color`).
- `install.sh` (prefix install/uninstall, no sudo), cross-platform CI,
  full README with comparison
  table and demo.

## 0.1.0

- Canonical `mine/` + `vendor/` repo, symlink into Claude/Codex,
  Git pull/push sync, conflict-safe linking with timestamped backups,
  standalone `link.sh` fallback, 8 unit tests.
