# 🔗 Agent Skills Sync: 모든 AI 에이전트를 위한 스킬 저장소 하나

> **다듬어 온 스킬은 단 한 곳에만** — Claude Code, Codex 등 모든
> 에이전트에 심볼릭 링크하고, Git으로 컴퓨터 간 동기화합니다.
> 한 번 고치면 모든 곳에 반영됩니다.

[English](README.md) · [简体中文](README.zh-CN.md) · [한국어](README.ko.md)

[공식 웹사이트](https://sws168.github.io/agent-skills-sync/ko/)

[![Stars](https://img.shields.io/github/stars/sws168/agent-skills-sync?style=flat)](https://github.com/sws168/agent-skills-sync/stargazers)
[![CI](https://github.com/sws168/agent-skills-sync/actions/workflows/ci.yml/badge.svg)](https://github.com/sws168/agent-skills-sync/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](#설치)

---

## 🚀 이게 뭔가요?

Agent Skills Sync는 스킬을 직접 소유한 Git 저장소 하나에 둡니다 —
`mine/`(직접 쓴 것)과 `vendor/`(수집한 것)으로 나눠서 — 컴퓨터마다
에이전트 폴더마다 흩어져 서로 달라지는 복사본 대신에요. 저장소의
모든 스킬은:

- 🎯 **원본이 하나**: 한 부가 진실이고, 에이전트 폴더에는 심볼릭 링크만
- 🧠 **내 소유**: `adopt`가 디스크에 이미 있는 스킬을 수집해
  `mine/` / `vendor/`로 분류하고 이유를 출력합니다
- 📋 **검사 가능**: `doctor`가 링크, frontmatter, 저장소 상태를 확인;
  충돌이 있으면 아무것도 건드리기 전에 중단합니다
- ✅ **이식 가능**: 순수 Git으로 컴퓨터 간 동기화; CLI가 없어도
  `link.sh`로 다시 링크할 수 있습니다

**이렇게 생각하세요:** 모든 에이전트가 함께 쓰는 공구함 하나 —
Claude Code, Codex, DeepSeek, Cursor, Copilot, Gemini, Hermes, Grok,
OpenCode가 모두 같은 파일을 읽고, 한 번의 수정이 전부 반영됩니다.

![Agent Skills Sync 터미널 데모](assets/demo.svg)

## 다른 도구는 왜 안 되나요

| 도구 | 잘하는 것 | Agent Skills Sync의 차이 |
|---|---|---|
| [`npx skills`](https://github.com/vercel-labs/skills) | GitHub에 공개된 스킬을 70+개 에이전트에 설치, lockfile | Agent Skills Sync는 **자신의** 다듬은 컬렉션을 관리합니다: 디스크에 이미 있는 스킬 수집, mine/vendor 분류, 직접 버전 관리하는 저장소 하나. 함께 쓸 수 있습니다: `npx skills`로 설치한 뒤 `agent-skills-sync adopt`. |
| [chezmoi](https://www.chezmoi.io/) | dotfiles 전체, 템플릿, 기기별 렌더링 | Agent Skills Sync는 스킬 전용입니다: 템플릿도, 파일을 다시 쓰는 apply 단계도 없습니다. 심볼릭 링크라 편집이 곧 저장소에 반영됩니다. |
| GNU Stow | 패키지를 `$HOME`에 심볼릭 링크 | Stow는 에이전트를 모릅니다: 탐지도, 수집/분류도, doctor도, SKILL.md 검사도 없습니다. |
| 폴더 수동 복사 | 설치할 게 없음 | 복사본은 어긋납니다. 한 에이전트에서 고치고 다른 곳에서 안 고치는 순간 집니다. |

## 설치

Python 3.9+가 필요합니다. 의존성 없음, sudo 없음, 네트워크 불필요.

```sh
git clone https://github.com/sws168/agent-skills-sync.git
cd agent-skills-sync
./install.sh            # CLI를 ~/.local/bin에 심볼릭 링크
agent-skills-sync --version
```

`./install.sh --prefix DIR`로 다른 곳에 설치하고,
`./install.sh --uninstall`로 제거합니다. 설치 없이
`python3 bin/agent-skills-sync …`도 동작하며, `init`이 만드는 모든 스킬
저장소에는 독립 `link.sh` 대체 수단(순수 `ln -s`)이 들어 있습니다.

## 빠른 시작

스킬이 이미 에이전트 폴더에 흩어져 있습니까? 수집하십시오:

```sh
agent-skills-sync init --git            # ~/.agents/skills-repo/{mine,vendor}
agent-skills-sync adopt --dry-run       # 미리보기: 무엇을 어디로, 왜
agent-skills-sync adopt --link          # 저장소로 이동, 원래 자리에 링크, 전체 링크
agent-skills-sync doctor                # 전체 상태 검증
```

처음부터 시작한다면:

```sh
agent-skills-sync init --git
mkdir -p ~/.agents/skills-repo/mine/research
$EDITOR ~/.agents/skills-repo/mine/research/SKILL.md
agent-skills-sync link                  # 탐지된 모든 에이전트에 링크
agent-skills-sync push -m "add research skill"
```

다른 컴퓨터에서는:

```sh
git clone <your-skills-repo-url> ~/.agents/skills-repo
agent-skills-sync link
# 나중에 다른 곳에서 편집한 뒤:
agent-skills-sync pull                  # git pull --ff-only 후 다시 링크
```

## 동작 방식

```
~/.agents/skills-repo/           <- 원본 저장소 (단일 진실 공급원)
  mine/research/SKILL.md         <- 직접 쓴 스킬
  vendor/web-design/SKILL.md     <- 수집한 스킬 (라이선스 유지)
  README.md  AGENTS.md  link.sh

~/.claude/skills/research   ->  ~/.agents/skills-repo/mine/research
~/.agents/skills/research   ->  ~/.agents/skills-repo/mine/research   (Codex + DeepSeek 공유 허브)
~/.hermes/skills/research   ->  ~/.agents/skills-repo/mine/research
~/.grok/skills/research     ->  ~/.agents/skills-repo/mine/research
```

- **같은 컴퓨터, 여러 에이전트:** 심볼릭 링크. 한 번 고치면 모두 봅니다.
- **여러 컴퓨터:** Git. 여기서 커밋+푸시, 저기서 풀+다시 링크.
- **버전 기록:** 모든 수정이 비교·되돌리기 가능한 커밋입니다.
- **AI 에이전트용:** 생성된 저장소에는 원본만 편집하고 변경 후 다시 링크하라고
  알려주는 `AGENTS.md`가 들어 있습니다. 저장소 경로를 알려주면 에이전트가
  설정을 스스로 유지할 수 있습니다.

## 지원 에이전트

스킬 디렉터리, 홈 마커, `PATH`의 바이너리로 자동 탐지합니다
(`agent-skills-sync agents`로 상태 확인). 같은 대상 디렉터리는 중복
제거됩니다 — Codex와 DeepSeek Harness는 `~/.agents/skills` 허브를 공유해
`codex+deepseek` 하나로 표시됩니다.

| 에이전트 | 기본 스킬 디렉터리 | 지정 |
|---|---|---|
| Claude Code | `~/.claude/skills` | `AGENT_SKILLS_SYNC_CLAUDE_DIR` |
| Codex | `~/.agents/skills` | `AGENT_SKILLS_SYNC_CODEX_DIR` |
| DeepSeek Harness | `~/.agents/skills` (공유 허브) | `AGENT_SKILLS_SYNC_DEEPSEEK_DIR`, `DSH_HOME` |
| Cursor | `~/.cursor/skills` | `AGENT_SKILLS_SYNC_CURSOR_DIR` |
| GitHub Copilot | `~/.copilot/skills` | `AGENT_SKILLS_SYNC_COPILOT_DIR` |
| Gemini CLI | `~/.gemini/skills` | `AGENT_SKILLS_SYNC_GEMINI_DIR` |
| Hermes | `~/.hermes/skills` | `AGENT_SKILLS_SYNC_HERMES_DIR`, `HERMES_HOME` |
| Grok | `~/.grok/skills` | `AGENT_SKILLS_SYNC_GROK_DIR` |
| OpenCode | `~/.config/opencode/skills` | `AGENT_SKILLS_SYNC_OPENCODE_DIR` |
| 그 외 에이전트 | — | 설정 파일 또는 `--agent-dir name=path` |

> 참고: 로컬 스킬 디렉터리가 없는 호스팅 제품(예: Grok Bot의 공유
> 라이브러리)에는 심볼릭 링크를 걸 수 없습니다. 자체 가져오기를 쓰거나,
> `--agent-dir`로 사용 중인 빌드가 스킬을 읽는 위치를 지정하십시오.

### 설정

`~/.config/agent-skills-sync/config.json` (또는 `--config PATH`,
`AGENT_SKILLS_SYNC_CONFIG`):

```json
{
  "agents": {
    "hermes": "~/.hermes/skills",
    "mybot": "~/mybot/skills"
  },
  "disabled": ["copilot", "opencode"]
}
```

[`examples/config.example.json`](examples/config.example.json) 참고.
우선순위: `--agent-dir` > `AGENT_SKILLS_SYNC_<NAME>_DIR` > 설정 > 기본값.

## 명령어

| 명령어 | 하는 일 |
|---|---|
| `init [path] [--git]` | 저장소 골격 생성 (`mine/`, `vendor/`, README, AGENTS, link.sh) |
| `agents [--json]` | 알려진 에이전트, 디렉터리, 탐지 상태 나열 |
| `adopt [--dry-run] [--link]` | 에이전트 폴더의 미관리 스킬 수집, mine/vendor 분류, 이동 후 원래 자리에 링크 |
| `link [--agent a,b] [--only/--exclude NAME] [--dry-run] [--force]` | 탐지된(또는 지정한) 에이전트에 스킬 심볼릭 링크; 충돌 시 사전 검사로 전체 중단, `--partial` 제외 |
| `prune [--dry-run]` / `sync` | 유효하지 않은 링크 제거 (스킬 삭제/이름 변경); `sync` = prune + link |
| `unlink [--dry-run]` | 저장소를 가리키는 심볼릭 링크만 제거 |
| `status [--json]` | 스킬·에이전트별 링크 상태 + 유효하지 않은 링크 |
| `doctor [--json] [--strict]` | 저장소/Git/frontmatter/링크/미관리 스킬 진단 (`--strict`: 경고도 실패, CI용) |
| `new NAME [--vendor] [--description …]` | frontmatter 있는 스킬 골격 생성 |
| `remove NAME [--dry-run]` | 스킬을 `repo/.trash/`로 이동(복구 가능)하고 링크 해제 |
| `list [--json]` | 저장소의 스킬 나열 |
| `pull` / `push [-m msg]` | Git 컴퓨터 간 동기화 (pull 후 다시 링크) |

종료 코드: `0` 정상 · `1` 충돌/없음/doctor 오류 · `2` 스킬 이름 중복 또는
잘못된 사용법. `--dry-run`은 `pull` 포함 무엇도 변경하지 않습니다.

전역 옵션(명령어 앞): `--lang en|zh|ko`, `--repo PATH`
(환경 변수 `AGENT_SKILLS_SYNC_REPO`), `--config PATH`,
`--color auto|always|never` (`NO_COLOR` 준수).

### adopt 분류 규칙

업스트림 표시가 있는 스킬은 `vendor/`로 갑니다 — `LICENSE`/`NOTICE` 파일,
자체 `.git`, 또는 frontmatter의 `source:`/`url:`/`homepage:`/`repository:` — 그 외는
`mine/`입니다. 스킬마다 이유가 출력되며, `--mine NAME` / `--vendor NAME`으로
강제로 지정하고 `--only NAME`으로 범위를 좁힐 수 있습니다. 한 단계 카테고리
중첩(Hermes식 `category/skill/`)을 이해합니다. 관리용 디렉터리
(`.hub`, `synced`)는 건너뜁니다.

## 안전

- 에이전트 스킬 디렉터리의 실제 파일/디렉터리는 **절대 덮어쓰거나 삭제하지
  않습니다**. `link`는 충돌을 보고하고, `--force`는 먼저
  `<name>.bak-<timestamp>`으로 백업합니다.
- `adopt`는 스킬을 저장소로 **이동**하고 원래 경로에 심볼릭 링크를 남겨
  에이전트가 스킬을 잃지 않습니다. 저장소에 다른 복사본이 이미 있으면
  건너뛰고 충돌을 보고합니다. `--dry-run`으로 전체 계획을 먼저 보십시오.
- `unlink`는 저장소를 가리키는 심볼릭 링크만 제거합니다.
- `mine/`과 `vendor/`에 같은 이름이 있으면 오류이며, 조용히 고르지 않습니다.
- `push`는 저장소에서 `git add -A` + 커밋 + 푸시입니다 — 스킬에 비공개
  내용이 있으면 `git status`를 먼저 확인하십시오. 공개 의도가 없다면 스킬
  저장소는 비공개로 유지하십시오.

## 실행 예시

```console
$ agent-skills-sync agents
Agents  (override: AGENT_SKILLS_SYNC_<NAME>_DIR, config agents{}, --agent-dir name=path)
  claude     ✓ detected    /home/you/.claude/skills
  codex      ✓ detected    /home/you/.agents/skills
  deepseek   ✓ detected    /home/you/.agents/skills
  hermes     ✓ detected    /home/you/.hermes/skills
  grok       · not found   /home/you/.grok/skills

$ agent-skills-sync adopt --dry-run
[dry-run] claude: research -> mine/ (no upstream markers): would move + symlink back
[dry-run] hermes: web-design -> vendor/ (license file present): would move + symlink back

$ agent-skills-sync status
repo: /home/you/.agents/skills-repo (exists)
agents: claude=…, codex+deepseek=…, hermes=…
  research   [mine]   claude=linked codex+deepseek=linked hermes=linked
  web-design [vendor] claude=linked codex+deepseek=linked hermes=linked
```

## 자주 묻는 질문

**Windows에서는요?** 심볼릭 링크 생성에는 개발자 모드나 관리자 권한으로 실행한 셸이 필요합니다.
CLI 자체는 순수 Python이며, `link.sh`/`install.sh`에는 POSIX 셸
(Git Bash / WSL)이 필요합니다. Junction 지원은 로드맵에 있습니다.

**스킬이 `blocked`로 표시됩니다.** 심볼릭 링크가 있어야 할 자리에 실제
디렉터리가 있습니다. `agent-skills-sync adopt`로 수집하거나,
`link --force`로 백업 후 링크하십시오.

**두 컴퓨터에서 같은 스킬을 편집했습니다.** 스킬 저장소의 일반적인 Git
충돌입니다. 저장소에서 해결한 뒤 `agent-skills-sync pull` 하세요.

**에이전트가 직접 스킬을 편집할 수 있습니까?** 네 — 심볼릭 링크를 통해
원본을 편집합니다. 생성된 `AGENTS.md`에 규칙이 적혀 있습니다.

## 로드맵

- 출처 매니페스트와 함께 `vendor/`에 `add <git-url>` + 로컬 수정된
  vendor 스킬 덮어쓰기를 거부하는 `update`
- 프로젝트 범위 (`--project PATH` → `.claude/skills`, `.agents/skills`)
- 쓰기 명령어 `--json`; Windows junction 대체

## 개발

```sh
python3 -m unittest discover -s tests -v
```

단일 파일, 표준 라이브러리만 쓰는 Python (`bin/agent-skills-sync`)입니다.
불변 조건은 [AGENTS.md](AGENTS.md)를, 변경 제출 전에는
[CONTRIBUTING.md](CONTRIBUTING.md)를 읽으세요.
[CHANGELOG.md](CHANGELOG.md)가 릴리스를 기록합니다.

## 라이선스

MIT — [LICENSE](LICENSE) 참고.

---

## Languages / 语言 / 언어

문서: [English](README.md) · [简体中文](README.zh-CN.md) ·
[한국어](README.ko.md). CLI 도움말도 전환됩니다:
`agent-skills-sync --lang ko --help`, `--lang zh`, 또는
`AGENT_SKILLS_SYNC_LANG=ko|zh|en` 설정 (없으면 로케일 사용). 명령어 이름과
플래그는 모든 언어에서 영어입니다. 도움말은 전환되고
실행 출력은 영어로 유지됩니다.

> **skill-sync**에서 이름이 바뀌었습니다: 기존 `skill-sync` 명령어,
> `SKILL_SYNC_*` 환경 변수, `~/.config/skill-sync/config.json`은 레거시
> 별칭으로 계속 인식되며, 새 이름이 우선합니다.
