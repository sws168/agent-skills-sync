# 🔗 Agent Skills Sync：一个技能仓库，喂饱所有 AI Agent

> **你调教出来的技能，只住在一处**——软链接到 Claude Code、Codex 等
> 每个 Agent，Git 跨电脑同步。改一处，处处生效。

[English](README.md) · [简体中文](README.zh-CN.md) · [한국어](README.ko.md)

[项目官网](https://sws168.github.io/agent-skills-sync/zh-CN/)

[![Stars](https://img.shields.io/github/stars/sws168/agent-skills-sync?style=flat)](https://github.com/sws168/agent-skills-sync/stargazers)
[![CI](https://github.com/sws168/agent-skills-sync/actions/workflows/ci.yml/badge.svg)](https://github.com/sws168/agent-skills-sync/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](#安装)

---

## 🚀 这是什么？

Agent Skills Sync 把你的技能放在一个归你所有的 Git 仓库里——分
`mine/`（你自己写的）和 `vendor/`（你收集来的）——而不是在每台电脑、
每个 Agent 的目录里各存一份、越改越不一致。仓库里的每个技能都：

- 🎯 **只有一个本尊**：一份是真相，Agent 目录里只有指向它的软链接
- 🧠 **归你所有**：`adopt` 收编磁盘上已有的技能，自动分类
  `mine/` / `vendor/`，并打印分类理由
- 📋 **可检查**：`doctor` 核查链接、frontmatter 和仓库健康；
  有冲突先中止，什么都不动
- ✅ **可迁移**：纯 Git 跨电脑同步；没装 CLI 时 `link.sh` 也能重新链接

**你可以把它想象成：** 一个所有 Agent 共用的工具箱——Claude Code、
Codex、DeepSeek、Cursor、Copilot、Gemini、Hermes、Grok、OpenCode
读的都是同一份文件，修一次，全部生效。

![Agent Skills Sync 终端演示](assets/demo.svg)

## 为什么不用别的工具

| 工具 | 它擅长什么 | Agent Skills Sync 的不同 |
|---|---|---|
| [`npx skills`](https://github.com/vercel-labs/skills) | 从 GitHub 把已发布的技能装进 70+ 个 Agent，带 lockfile | Agent Skills Sync 管理**你自己的**调教收藏：收编磁盘上已有的技能、自动分类 mine/vendor、一个你自己做版本管理的仓库。两者可组合：先用 `npx skills` 装，再 `agent-skills-sync adopt` 收编。 |
| [chezmoi](https://www.chezmoi.io/) | 整个 dotfiles、模板、按机器渲染 | Agent Skills Sync 只管技能：无模板、无改写文件的 apply 步骤。软链接意味着编辑直接写回仓库。 |
| GNU Stow | 把包软链接到 `$HOME` | Stow 不懂 Agent：无检测、无收编/分类、无 doctor、无 SKILL.md 检查。 |
| 手工复制文件夹 | 什么都不用装 | 副本会漂移。在一个 Agent 里修了技能、另一个里没修，你就输了。 |

## 安装

需要 Python 3.9+。无依赖、无需 sudo、无需网络。

```sh
git clone https://github.com/sws168/agent-skills-sync.git
cd agent-skills-sync
./install.sh            # 把 CLI 软链接到 ~/.local/bin
agent-skills-sync --version
```

`./install.sh --prefix DIR` 装到别处；`./install.sh --uninstall` 卸载。
不想安装也行：`python3 bin/agent-skills-sync …` 直接能跑；`init` 生成的
每个技能仓库还自带独立的 `link.sh` 兜底（纯 `ln -s`）。

## 快速开始

技能已经散落在各 Agent 目录里？收编它们：

```sh
agent-skills-sync init --git            # ~/.agents/skills-repo/{mine,vendor}
agent-skills-sync adopt --dry-run       # 预览：将移动什么、到哪里、为什么
agent-skills-sync adopt --link          # 移入仓库、软链接回原位、链接到各处
agent-skills-sync doctor                # 检查整体状态
```

从零开始：

```sh
agent-skills-sync init --git
mkdir -p ~/.agents/skills-repo/mine/research
$EDITOR ~/.agents/skills-repo/mine/research/SKILL.md
agent-skills-sync link                  # 链接到每个检测到的 Agent
agent-skills-sync push -m "add research skill"
```

换一台电脑：

```sh
git clone <your-skills-repo-url> ~/.agents/skills-repo
agent-skills-sync link
# 之后在别处改过时：
agent-skills-sync pull                  # git pull --ff-only，然后重新链接
```

## 工作原理

```
~/.agents/skills-repo/           <- 本尊仓库（唯一事实来源）
  mine/research/SKILL.md         <- 你自己写的技能
  vendor/web-design/SKILL.md     <- 你收集的技能（保留其许可证）
  README.md  AGENTS.md  link.sh

~/.claude/skills/research   ->  ~/.agents/skills-repo/mine/research
~/.agents/skills/research   ->  ~/.agents/skills-repo/mine/research   (Codex + DeepSeek 共享)
~/.hermes/skills/research   ->  ~/.agents/skills-repo/mine/research
~/.grok/skills/research     ->  ~/.agents/skills-repo/mine/research
```

- **同机多 Agent：**软链接。改一处，处处生效。
- **多台电脑：**Git。这里提交推送，那里拉取重新链接。
- **版本历史：**每次微调都是一个可对比、可回退的提交。
- **面向 AI Agent：**生成的仓库自带 `AGENTS.md`，告诉 Agent 只改本尊、
  改完重新链接。把仓库路径给 Agent，它能自己维护整体状态。

## 支持的 Agent

按技能目录、主目录标记或 `PATH` 上的二进制自动检测
（`agent-skills-sync agents` 查看状态）。相同目标目录会去重——Codex 与
DeepSeek Harness 共用 `~/.agents/skills` hub，显示为一个 `codex+deepseek` 目标。

| Agent | 默认技能目录 | 指定方式 |
|---|---|---|
| Claude Code | `~/.claude/skills` | `AGENT_SKILLS_SYNC_CLAUDE_DIR` |
| Codex | `~/.agents/skills` | `AGENT_SKILLS_SYNC_CODEX_DIR` |
| DeepSeek Harness | `~/.agents/skills`（共享 hub） | `AGENT_SKILLS_SYNC_DEEPSEEK_DIR`、`DSH_HOME` |
| Cursor | `~/.cursor/skills` | `AGENT_SKILLS_SYNC_CURSOR_DIR` |
| GitHub Copilot | `~/.copilot/skills` | `AGENT_SKILLS_SYNC_COPILOT_DIR` |
| Gemini CLI | `~/.gemini/skills` | `AGENT_SKILLS_SYNC_GEMINI_DIR` |
| Hermes | `~/.hermes/skills` | `AGENT_SKILLS_SYNC_HERMES_DIR`、`HERMES_HOME` |
| Grok | `~/.grok/skills` | `AGENT_SKILLS_SYNC_GROK_DIR` |
| OpenCode | `~/.config/opencode/skills` | `AGENT_SKILLS_SYNC_OPENCODE_DIR` |
| 其他任何 Agent | — | 配置文件或 `--agent-dir name=path` |

> 注意：没有本地技能目录的托管产品（如 Grok Bot 的共享库）无法软链接进去；
> 请用它自己的导入功能，或用 `--agent-dir` 指向你的构建实际读取技能的位置。

### 配置

`~/.config/agent-skills-sync/config.json`（或 `--config PATH`、
`AGENT_SKILLS_SYNC_CONFIG`）：

```json
{
  "agents": {
    "hermes": "~/.hermes/skills",
    "mybot": "~/mybot/skills"
  },
  "disabled": ["copilot", "opencode"]
}
```

见 [`examples/config.example.json`](examples/config.example.json)。
优先级：`--agent-dir` > `AGENT_SKILLS_SYNC_<NAME>_DIR` > 配置 > 默认值。

## 命令

| 命令 | 作用 |
|---|---|
| `init [path] [--git]` | 创建仓库骨架（`mine/`、`vendor/`、README、AGENTS、link.sh） |
| `agents [--json]` | 列出已知 Agent、目录与检测状态 |
| `adopt [--dry-run] [--link]` | 收编 Agent 目录里未管理的技能，分类 mine/vendor，移入并软链接回原位 |
| `link [--agent a,b] [--only/--exclude NAME] [--dry-run] [--force]` | 把技能软链接到检测到的（或指定的）Agent；冲突时预检全中止，除非 `--partial` |
| `prune [--dry-run]` / `sync` | 删除失效链接（技能已删/改名）；`sync` = prune + link |
| `unlink [--dry-run]` | 只删除指向仓库的软链接 |
| `status [--json]` | 每个技能、每个 Agent 的链接状态 + 失效链接 |
| `doctor [--json] [--strict]` | 诊断仓库、Git、frontmatter、链接、未管理技能（`--strict`：警告也失败，供 CI） |
| `new NAME [--vendor] [--description …]` | 新建带 frontmatter 的技能骨架 |
| `remove NAME [--dry-run]` | 把技能移到 `repo/.trash/`（可恢复）并解除链接 |
| `list [--json]` | 列出仓库里的技能 |
| `pull` / `push [-m msg]` | Git 跨机同步（pull 后重新链接） |

退出码：`0` 成功 · `1` 冲突/未找到/doctor 错误 · `2` 技能重名或用法错误。
`--dry-run` 永不改动任何东西，包括 `pull`。

全局选项（命令之前）：`--lang en|zh|ko`、`--repo PATH`
（环境变量 `AGENT_SKILLS_SYNC_REPO`）、`--config PATH`、
`--color auto|always|never`（遵循 `NO_COLOR`）。

### adopt 分类规则

带上游标记的技能进 `vendor/`——有 `LICENSE`/`NOTICE` 文件、自带 `.git`，
或 frontmatter 有 `source:`/`url:`/`homepage:`/`repository:`；其余进 `mine/`。每个技能都会
打印分类理由；可用 `--mine NAME` / `--vendor NAME` 覆盖，`--only NAME`
限定范围。支持一层分类嵌套（Hermes 式 `category/skill/`）。
内部管理目录（`.hub`、`synced`）会跳过。

## 安全

- Agent 技能目录里的真实文件/目录**永不覆盖、永不删除**。`link` 报告冲突；
  `--force` 先改名为 `<name>.bak-<timestamp>` 备份。
- `adopt` 把技能**移动**进仓库，并在原路径留下软链接，Agent 不会丢技能。
  仓库里已有不同副本时，adopt 跳过并报告冲突。`--dry-run` 先看完整计划。
- `unlink` 只删除指向你仓库的软链接。
- `mine/` 与 `vendor/` 同名是错误，永不静默二选一。
- `push` 就是在你的仓库里 `git add -A` + 提交 + 推送——技能含私密内容时
  先看 `git status`。除非有意公开，技能仓库请保持私有。

## 示例会话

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

## 常见问题

**Windows？**创建软链接需要开发者模式或以管理员身份运行的 shell。CLI 本身是纯 Python；
`link.sh`/`install.sh` 需要 POSIX shell（Git Bash / WSL）。
Junction 支持在路线图上。

**技能显示 `blocked`。**软链接该在的位置坐着一个真实目录。
运行 `agent-skills-sync adopt` 收编它，或 `link --force` 备份后链接。

**两台电脑改了同一个技能。**这是技能仓库里普通的 Git 冲突；
在仓库里解决，然后 `agent-skills-sync pull`。

**Agent 能自己改技能吗？**能——通过软链接它们改的就是本尊。
生成的 `AGENTS.md` 写明了规则。

## 路线图

- `add <git-url>` 装进 `vendor/` 并带出处清单（manifest） + `update`
  （拒绝覆盖本地改过的 vendor 技能）
- 项目级范围（`--project PATH` → `.claude/skills`、`.agents/skills`）
- 写命令的 `--json`；Windows junction 兜底

## 开发

```sh
python3 -m unittest discover -s tests -v
```

单文件、纯标准库 Python（`bin/agent-skills-sync`）；不变量见
[AGENTS.md](AGENTS.md)，提交改动前读 [CONTRIBUTING.md](CONTRIBUTING.md)。
[CHANGELOG.md](CHANGELOG.md) 记录版本。

## 许可证

MIT——见 [LICENSE](LICENSE)。

---

## Languages / 语言 / 언어

文档：[English](README.md) · [简体中文](README.zh-CN.md) ·
[한국어](README.ko.md)。CLI 帮助也能切换：
`agent-skills-sync --lang zh --help`、`--lang ko`，或设置
`AGENT_SKILLS_SYNC_LANG=zh|ko|en`（否则按 locale 判断）。命令名与选项在所有
语言下保持英文；帮助文本可切换，运行输出保持英文。

> 由 **skill-sync** 改名而来：旧命令 `skill-sync`、`SKILL_SYNC_*` 环境变量与
> `~/.config/skill-sync/config.json` 仍可作旧别名使用；新名称优先。
