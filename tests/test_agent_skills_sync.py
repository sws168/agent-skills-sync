import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "bin" / "agent-skills-sync"
LEGACY_CLI = ROOT / "bin" / "skill-sync"


def run(repo, *argv):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("AGENT_SKILLS_SYNC", "SKILL_SYNC"))}
    env["XDG_CONFIG_HOME"] = str(Path(tempfile.gettempdir()) / "ass-no-config")
    return subprocess.run(
        [sys.executable, str(CLI), "--repo", str(repo), *argv],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
    )


class AgentSkillsSyncTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "skills-repo"
        self.claude = root / "claude-skills"
        self.codex = root / "codex-skills"
        run(self.repo, "init")
        for source, name in (("mine", "alpha"), ("vendor", "beta")):
            d = self.repo / source / name
            d.mkdir(parents=True)
            (d / "SKILL.md").write_text(f"# {name}\n")

    def tearDown(self):
        self.tmp.cleanup()

    def link(self, *extra):
        return run(self.repo, "link", "--claude-dir", str(self.claude),
                   "--codex-dir", str(self.codex), *extra)

    def test_init_skeleton(self):
        for name in ("mine", "vendor", "README.md", "AGENTS.md", "link.sh"):
            self.assertTrue((self.repo / name).exists(), name)
        if sys.platform != 'win32':
            self.assertTrue(os.access(self.repo / "link.sh", os.X_OK))

    def test_link_both_agents_idempotent(self):
        self.assertEqual(self.link().returncode, 0)
        for target in (self.claude, self.codex):
            self.assertEqual((target / "alpha").resolve(),
                             (self.repo / "mine" / "alpha").resolve())
            self.assertEqual((target / "beta").resolve(),
                             (self.repo / "vendor" / "beta").resolve())
        again = self.link()
        self.assertEqual(again.returncode, 0)
        self.assertIn("already linked", again.stdout)

    def test_dry_run_creates_nothing(self):
        out = self.link("--dry-run")
        self.assertEqual(out.returncode, 0)
        self.assertFalse(self.claude.exists())

    def test_real_dir_conflict_and_force_backup(self):
        blocker = self.claude / "alpha"
        blocker.mkdir(parents=True)
        (blocker / "keep.txt").write_text("mine")
        out = self.link()
        self.assertEqual(out.returncode, 1)
        self.assertIn("CONFLICT", out.stdout)
        self.assertTrue((blocker / "keep.txt").exists())  # untouched
        out = self.link("--force")
        self.assertEqual(out.returncode, 0)
        backups = list(self.claude.glob("alpha.bak-*"))
        self.assertEqual(len(backups), 1)
        self.assertTrue((backups[0] / "keep.txt").exists())  # nothing deleted
        self.assertTrue((self.claude / "alpha").is_symlink())

    def test_unlink_only_ours(self):
        self.link()
        foreign = self.claude / "foreign"
        foreign.symlink_to(self.repo.parent, target_is_directory=True)
        real = self.claude / "real"
        real.mkdir()
        out = run(self.repo, "unlink", "--claude-dir", str(self.claude),
                  "--codex-dir", str(self.codex))
        self.assertEqual(out.returncode, 0)
        self.assertFalse((self.claude / "alpha").exists())
        self.assertTrue(foreign.is_symlink())
        self.assertTrue(real.is_dir())

    def test_duplicate_name_is_error(self):
        dup = self.repo / "vendor" / "alpha"
        dup.mkdir()
        (dup / "SKILL.md").write_text("# dup\n")
        out = self.link()
        self.assertEqual(out.returncode, 2)
        self.assertIn("duplicate", out.stderr)

    def test_status_and_list(self):
        self.link()
        out = run(self.repo, "status", "--claude-dir", str(self.claude),
                  "--codex-dir", str(self.codex))
        self.assertEqual(out.returncode, 0)
        self.assertIn("alpha [mine] claude=linked codex=linked", out.stdout)
        out = run(self.repo, "list")
        self.assertIn("beta\tvendor", out.stdout)

    @unittest.skipIf(sys.platform == 'win32', 'POSIX shell fallback')
    def test_link_sh_fallback(self):
        # link.sh without agent-skills-sync on PATH uses plain ln -s
        env = dict(os.environ, HOME=str(Path(self.tmp.name) / "home"),
                   PATH="/usr/bin:/bin")
        out = subprocess.run(["sh", str(self.repo / "link.sh")],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        self.assertEqual(out.returncode, 0, out.stderr)
        home = Path(env["HOME"])
        self.assertTrue((home / ".claude" / "skills" / "alpha").is_symlink())
        self.assertTrue((home / ".agents" / "skills" / "beta").is_symlink())




class UpgradeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.root = root
        self.repo = root / "skills-repo"
        self.claude = root / "claude-skills"
        self.hermes = root / "hermes-skills"
        run(self.repo, "init")

    def tearDown(self):
        self.tmp.cleanup()

    def make_skill(self, base, name, extra=None, frontmatter=None):
        d = base / name
        d.mkdir(parents=True)
        fm = frontmatter or f"---\nname: {name}\ndescription: does {name}\n---\n"
        (d / "SKILL.md").write_text(fm + f"# {name}\n")
        for fname, text in (extra or {}).items():
            (d / fname).write_text(text)
        return d

    def test_agents_command_and_config_agent(self):
        config = self.root / "config.json"
        import json as _json
        config.write_text(_json.dumps(
            {"agents": {"mybot": str(self.root / "mybot-skills")},
             "disabled": ["grok"]}))
        out = subprocess.run(
            [sys.executable, str(CLI), "--repo", str(self.repo),
             "--config", str(config), "agents", "--json"],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(out.returncode, 0, out.stderr)
        import json
        rows = {r["agent"]: r for r in json.loads(out.stdout)}
        self.assertIn("mybot", rows)
        self.assertTrue(rows["mybot"]["detected"])
        self.assertNotIn("grok", rows)
        for name in ("claude", "codex", "deepseek", "hermes", "cursor"):
            self.assertIn(name, rows)

    def test_link_named_agents_and_hub_dedupe(self):
        self.make_skill(self.repo / "mine", "alpha")
        hub = self.root / "hub-skills"
        out = run(self.repo, "link", "--agent", "codex,deepseek",
                  "--agent-dir", f"codex={hub}", "--agent-dir", f"deepseek={hub}")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("codex+deepseek: alpha", out.stdout)
        self.assertTrue((hub / "alpha").is_symlink())

    def test_adopt_classifies_moves_and_links_back(self):
        mine = self.make_skill(self.claude, "my-own")
        vend = self.make_skill(self.claude, "theirs", {"LICENSE": "MIT\n"})
        nested = self.make_skill(self.hermes / "cat", "nested-one")
        dry = run(self.repo, "adopt", "--dry-run",
                  "--agent-dir", f"claude={self.claude}",
                  "--agent-dir", f"hermes={self.hermes}")
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertIn("my-own -> mine/", dry.stdout)
        self.assertIn("theirs -> vendor/", dry.stdout)
        self.assertTrue(mine.is_dir() and not mine.is_symlink())  # untouched
        out = run(self.repo, "adopt",
                  "--agent-dir", f"claude={self.claude}",
                  "--agent-dir", f"hermes={self.hermes}")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertTrue((self.repo / "mine" / "my-own" / "SKILL.md").is_file())
        self.assertTrue((self.repo / "vendor" / "theirs" / "LICENSE").is_file())
        self.assertTrue((self.repo / "mine" / "nested-one").is_dir())
        self.assertTrue(mine.is_symlink() and vend.is_symlink())
        self.assertEqual(mine.resolve(), (self.repo / "mine" / "my-own").resolve())

    def test_adopt_conflict_and_forced_classification(self):
        self.make_skill(self.repo / "mine", "clash")
        self.make_skill(self.claude, "clash",
                        frontmatter="---\nname: clash\ndescription: other\n---\n")
        self.make_skill(self.claude, "plain")
        out = run(self.repo, "adopt", "--vendor", "plain",
                  "--agent-dir", f"claude={self.claude}")
        self.assertEqual(out.returncode, 1)
        self.assertIn("CONFLICT", out.stdout)
        self.assertTrue((self.claude / "clash").is_dir())
        self.assertFalse((self.claude / "clash").is_symlink())
        self.assertTrue((self.repo / "vendor" / "plain").is_dir())

    def test_doctor_reports_and_json(self):
        self.make_skill(self.repo / "mine", "alpha")
        run(self.repo, "link", "--claude-dir", str(self.claude),
            "--codex-dir", str(self.root / "codex-skills"))
        out = run(self.repo, "doctor", "--claude-dir", str(self.claude),
                  "--codex-dir", str(self.root / "codex-skills"))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("skill(s) in repo", out.stdout)
        out = run(self.repo, "doctor", "--json",
                  "--claude-dir", str(self.claude),
                  "--codex-dir", str(self.root / "codex-skills"))
        import json
        data = json.loads(out.stdout)
        self.assertEqual(data["errors"], 0)

    def test_doctor_flags_missing_frontmatter_and_unmanaged(self):
        d = self.repo / "mine" / "bare"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("# bare\n")
        self.make_skill(self.claude, "unmanaged")
        out = run(self.repo, "doctor", "--agent-dir", f"claude={self.claude}")
        self.assertIn("no frontmatter", out.stdout)
        self.assertIn("unmanaged", out.stdout)

    def test_color_always_and_never(self):
        self.make_skill(self.repo / "mine", "alpha")
        out = subprocess.run(
            [sys.executable, str(CLI), "--repo", str(self.repo),
             "--color", "always", "status",
             "--claude-dir", str(self.claude)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertIn("\033[", out.stdout)
        out = subprocess.run(
            [sys.executable, str(CLI), "--repo", str(self.repo),
             "--color", "never", "status",
             "--claude-dir", str(self.claude)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertNotIn("\033[", out.stdout)

    def test_status_json_and_version(self):
        self.make_skill(self.repo / "vendor", "beta")
        out = run(self.repo, "status", "--json",
                  "--claude-dir", str(self.claude))
        import json
        data = json.loads(out.stdout)
        self.assertEqual(data["skills"][0]["source"], "vendor")
        out = subprocess.run([sys.executable, str(CLI), "--version"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertIn("Agent Skills Sync 0.", out.stdout)



class NewRemoveTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "skills-repo"
        self.claude = root / "claude-skills"
        run(self.repo, "init")

    def tearDown(self):
        self.tmp.cleanup()

    def test_new_scaffold_and_duplicate(self):
        out = run(self.repo, "new", "fresh", "--description", "does fresh things")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        text = (self.repo / "mine" / "fresh" / "SKILL.md").read_text()
        self.assertIn("name: fresh", text)
        self.assertIn("does fresh things", text)
        self.assertEqual(run(self.repo, "new", "fresh").returncode, 1)
        self.assertEqual(run(self.repo, "new", "../evil").returncode, 2)

    def test_remove_moves_to_trash_and_unlinks(self):
        run(self.repo, "new", "gone")
        run(self.repo, "new", "keep")
        run(self.repo, "link", "--claude-dir", str(self.claude))
        self.assertTrue((self.claude / "gone").is_symlink())
        dry = run(self.repo, "remove", "gone", "--dry-run",
                  "--claude-dir", str(self.claude))
        self.assertEqual(dry.returncode, 0)
        self.assertTrue((self.repo / "mine" / "gone").is_dir())
        out = run(self.repo, "remove", "gone", "--claude-dir", str(self.claude))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertFalse((self.repo / "mine" / "gone").exists())
        self.assertFalse((self.claude / "gone").exists())
        self.assertFalse((self.claude / "gone").is_symlink())
        self.assertTrue((self.claude / "keep").is_symlink())
        self.assertTrue((self.claude / "keep" / "SKILL.md").is_file())
        trashed = list((self.repo / ".trash").glob("*-gone"))
        self.assertEqual(len(trashed), 1)
        self.assertTrue((trashed[0] / "SKILL.md").is_file())  # recoverable
        self.assertEqual(run(self.repo, "remove", "gone").returncode, 1)



class AuditRegressionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.root, self.repo = root, root / "skills-repo"
        self.claude = root / "claude-skills"
        run(self.repo, "init")
        d = self.repo / "mine" / "alpha"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("---\nname: alpha\ndescription: a\n---\n# a\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_adopt_dry_run_creates_nothing(self):
        fresh = self.root / "fresh-repo"
        out = run(fresh, "adopt", "--dry-run",
                  "--agent-dir", f"claude={self.claude}")
        self.assertEqual(out.returncode, 0)
        self.assertFalse(fresh.exists())

    def test_pull_dry_run_does_not_pull(self):
        # repo is not a git checkout: a real pull would fail, dry-run must not
        out = run(self.repo, "pull", "--dry-run",
                  "--claude-dir", str(self.claude))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("[dry-run] would git pull", out.stdout)

    def test_backup_not_readopted_and_prune(self):
        blocker = self.claude / "alpha"
        blocker.mkdir(parents=True)
        (blocker / "SKILL.md").write_text("# old\n")
        run(self.repo, "link", "--force", "--claude-dir", str(self.claude))
        out = run(self.repo, "adopt", "--dry-run",
                  "--agent-dir", f"claude={self.claude}")
        self.assertIn("nothing to adopt", out.stdout)
        # stale link prune: rename skill away, link becomes stale
        (self.repo / "mine" / "alpha").rename(self.repo / "mine" / "alpha2")
        out = run(self.repo, "prune", "--claude-dir", str(self.claude))
        self.assertEqual(out.returncode, 0)
        self.assertFalse((self.claude / "alpha").exists())
        self.assertTrue(list(self.claude.glob("alpha.bak-*")))  # backup kept

    def test_link_preflight_aborts_all_on_conflict(self):
        beta = self.repo / "mine" / "beta"
        beta.mkdir()
        (beta / "SKILL.md").write_text("---\nname: beta\ndescription: b\n---\n")
        blocker = self.claude / "alpha"
        blocker.mkdir(parents=True)
        out = run(self.repo, "link", "--claude-dir", str(self.claude))
        self.assertEqual(out.returncode, 1)
        self.assertIn("nothing changed", out.stdout)
        self.assertFalse((self.claude / "beta").exists())  # not half-applied
        out = run(self.repo, "link", "--partial", "--claude-dir", str(self.claude))
        self.assertEqual(out.returncode, 1)
        self.assertTrue((self.claude / "beta").is_symlink())

    def test_link_only_exclude(self):
        beta = self.repo / "mine" / "beta"
        beta.mkdir()
        (beta / "SKILL.md").write_text("---\nname: beta\ndescription: b\n---\n")
        out = run(self.repo, "link", "--only", "alpha",
                  "--claude-dir", str(self.claude))
        self.assertEqual(out.returncode, 0)
        self.assertTrue((self.claude / "alpha").is_symlink())
        self.assertFalse((self.claude / "beta").exists())
        self.assertEqual(run(self.repo, "link", "--only", "nope").returncode, 1)

    def test_bad_config_is_hard_error(self):
        config = self.root / "bad.json"
        config.write_text("{not json")
        out = subprocess.run(
            [sys.executable, str(CLI), "--repo", str(self.repo),
             "--config", str(config), "agents"],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("bad config", out.stderr)

    def test_doctor_strict(self):
        out = run(self.repo, "doctor", "--strict",
                  "--claude-dir", str(self.claude))
        self.assertEqual(out.returncode, 1)  # warnings exist (no git remote etc.)



class SecurityRegressionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.root, self.repo = root, root / "skills-repo"
        self.claude = root / "claude-skills"
        run(self.repo, "init")

    def tearDown(self):
        self.tmp.cleanup()

    def test_symlink_skill_escaping_repo_is_error(self):
        outside = self.root / "important"
        outside.mkdir()
        (outside / "SKILL.md").write_text("---\nname: evil\ndescription: x\n---\n")
        (self.repo / "mine" / "evil").symlink_to(outside, target_is_directory=True)
        out = run(self.repo, "remove", "evil", "--claude-dir", str(self.claude))
        self.assertNotEqual(out.returncode, 0)
        self.assertTrue((outside / "SKILL.md").exists())  # not moved away

    def test_target_overlapping_repo_rejected(self):
        d = self.repo / "mine" / "alpha"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("---\nname: alpha\ndescription: a\n---\n")
        out = run(self.repo, "link", "--force",
                  "--agent-dir", f"x={self.repo / 'mine'}")
        self.assertEqual(out.returncode, 2)
        self.assertTrue(d.is_dir() and not d.is_symlink())

    def test_adopt_never_creates_duplicate(self):
        d = self.repo / "mine" / "dup"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("---\nname: dup\ndescription: mine\n---\n")
        c = self.claude / "dup"
        c.mkdir(parents=True)
        (c / "SKILL.md").write_text("---\nname: dup\ndescription: theirs\n---\n")
        (c / "LICENSE").write_text("MIT\n")  # classifies vendor
        out = run(self.repo, "adopt", "--agent-dir", f"claude={self.claude}")
        self.assertEqual(out.returncode, 1)
        self.assertFalse((self.repo / "vendor" / "dup").exists())

    def test_push_refuses_parent_repo(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(["git", "-C", str(self.root), "config", "user.email", "t@t"],
                       check=True)
        subprocess.run(["git", "-C", str(self.root), "config", "user.name", "t"],
                       check=True)
        out = run(self.repo, "push", "-m", "x")
        self.assertEqual(out.returncode, 1)
        self.assertIn("refusing to push the parent", out.stderr)

    def test_init_gitignore_and_broken_symlink_not_followed(self):
        self.assertIn(".trash/", (self.repo / ".gitignore").read_text())
        victim = self.root / "victim.txt"
        fresh = self.root / "fresh"
        fresh.mkdir()
        (fresh / "README.md").symlink_to(victim)
        out = run(fresh, "init")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertFalse(victim.exists())  # not written through


class RenameI18nTest(unittest.TestCase):
    def cli(self, *argv, env=None):
        e = dict(os.environ)
        for k in list(e):
            if k.startswith(("AGENT_SKILLS_SYNC", "SKILL_SYNC")) or k in (
                    "LANGUAGE", "LC_ALL", "LANG"):
                del e[k]
        e.update(env or {})
        return subprocess.run([sys.executable, str(CLI), *argv],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", env=e)

    def test_help_three_languages(self):
        zh = self.cli("--lang", "zh", "--help")
        self.assertEqual(zh.returncode, 0, zh.stderr)
        self.assertIn("创建技能仓库骨架", zh.stdout)
        self.assertIn("agent-skills-sync", zh.stdout)
        ko = self.cli("--lang=ko-KR", "link", "--help")
        self.assertEqual(ko.returncode, 0, ko.stderr)
        self.assertIn("미리보기만", ko.stdout)
        en = self.cli("--lang", "en", "--help")
        self.assertIn("create a skills repo skeleton", en.stdout)
        # --lang after the subcommand also switches help
        after = self.cli("link", "--lang", "zh", "--help")
        self.assertIn("只预览", after.stdout)
        bad = self.cli("--lang", "fr", "--help")
        self.assertNotEqual(bad.returncode, 0)

    def test_lang_env_and_locale(self):
        out = self.cli("--help", env={"AGENT_SKILLS_SYNC_LANG": "ko"})
        self.assertIn("스킬 저장소 골격 생성", out.stdout)
        out = self.cli("--help", env={"LANG": "zh_CN.UTF-8"})
        self.assertIn("创建技能仓库骨架", out.stdout)
        # explicit --lang beats env
        out = self.cli("--lang", "en", "--help",
                       env={"AGENT_SKILLS_SYNC_LANG": "ko"})
        self.assertIn("create a skills repo skeleton", out.stdout)

    def test_legacy_alias_and_env(self):
        out = subprocess.run([sys.executable, str(LEGACY_CLI), "--version"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Agent Skills Sync", out.stdout)
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            out = self.cli("init", env={"SKILL_SYNC_REPO": str(repo)})
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            self.assertTrue((repo / "mine").is_dir())
            # new env name wins over legacy
            repo2 = Path(td) / "repo2"
            out = self.cli("init", env={"SKILL_SYNC_REPO": str(repo),
                                        "AGENT_SKILLS_SYNC_REPO": str(repo2)})
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            self.assertTrue((repo2 / "mine").is_dir())

    def test_readmes_cross_linked(self):
        names = ("README.md", "README.zh-CN.md", "README.ko.md")
        for name in names:
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("Agent Skills Sync", text.splitlines()[0], name)
            for other in names:
                self.assertIn(f"]({other})", text, f"{name} -> {other}")
            self.assertIn("sws168/agent-skills-sync", text, name)
            self.assertNotIn("sws168/skill-sync", text, name)


class InstallScriptTest(unittest.TestCase):
    def setUp(self):
        if sys.platform == "win32":
            self.skipTest("install.sh needs a POSIX shell")
        self.tmp = tempfile.TemporaryDirectory()
        self.prefix = Path(self.tmp.name) / "prefix"
        self.bin = self.prefix / "bin"

    def tearDown(self):
        self.tmp.cleanup()

    def install(self, *argv, env=None):
        e = dict(os.environ, HOME=self.tmp.name)
        e.update(env or {})
        return subprocess.run(
            ["sh", str(ROOT / "install.sh"), "--prefix", str(self.prefix),
             *argv], capture_output=True, text=True, encoding="utf-8", errors="replace", env=e)

    def test_install_and_uninstall_both_names(self):
        out = self.install()
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        for name in ("agent-skills-sync", "skill-sync"):
            ver = subprocess.run([str(self.bin / name), "--version"],
                                 capture_output=True, text=True, encoding="utf-8", errors="replace")
            self.assertIn("Agent Skills Sync", ver.stdout)
        out = self.install("--uninstall")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertFalse((self.bin / "agent-skills-sync").exists())
        self.assertFalse((self.bin / "skill-sync").exists())

    def test_foreign_file_never_touched_and_no_half_install(self):
        self.bin.mkdir(parents=True)
        foreign = self.bin / "skill-sync"
        foreign.write_text("notes about skill-sync migration\n")
        out = self.install()
        self.assertNotEqual(out.returncode, 0)
        self.assertEqual(foreign.read_text(),
                         "notes about skill-sync migration\n")
        # preflight: the other name was not half-installed
        self.assertFalse((self.bin / "agent-skills-sync").exists())
        out = self.install("--uninstall")
        self.assertNotEqual(out.returncode, 0)
        self.assertTrue(foreign.exists())

    def test_empty_prefix_rejected(self):
        out = subprocess.run(
            ["sh", str(ROOT / "install.sh"), "--prefix=", "--uninstall"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env=dict(os.environ, HOME=self.tmp.name))
        # empty --prefix falls back to $HOME/.local, never /bin
        self.assertNotIn("at /bin/", out.stdout)
        self.assertIn(".local", out.stdout)


class LangEdgeTest(unittest.TestCase):
    def cli(self, *argv, env=None):
        e = {k: v for k, v in os.environ.items()
             if not k.startswith(("AGENT_SKILLS_SYNC", "SKILL_SYNC"))
             and k not in ("LANGUAGE", "LC_ALL", "LANG", "XDG_CONFIG_HOME")}
        e.update(env or {})
        return subprocess.run([sys.executable, str(CLI), *argv],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", env=e)

    def test_last_lang_wins_and_no_abbreviation(self):
        out = self.cli("--lang", "zh", "--lang", "ko", "--help")
        self.assertIn("스킬 저장소 골격 생성", out.stdout)
        out = self.cli("--lan", "zh", "--help")
        self.assertNotEqual(out.returncode, 0)

    def test_bad_env_lang_falls_back(self):
        out = self.cli("--help", env={"AGENT_SKILLS_SYNC_LANG": "fr",
                                      "LANG": "zh_CN.UTF-8"})
        self.assertIn("创建技能仓库骨架", out.stdout)
        out = self.cli("--help", env={"LANGUAGE": "fr:ko"})
        self.assertIn("스킬 저장소 골격 생성", out.stdout)
        out = self.cli("--help", env={"LC_ALL": "C", "LANG": "zh_CN.UTF-8"})
        self.assertIn("create a skills repo skeleton", out.stdout)

    def test_help_keys_aligned(self):
        import importlib.machinery
        mod = importlib.machinery.SourceFileLoader(
            "ass_cli", str(CLI)).load_module()
        keys = {lang: set(mod.HELP[lang]) for lang in mod.HELP}
        self.assertEqual(keys["en"], keys["zh"])
        self.assertEqual(keys["en"], keys["ko"])

    def test_explicit_config_missing_is_error(self):
        out = self.cli("--config", "/nonexistent-ass.json", "agents")
        self.assertEqual(out.returncode, 2)
        self.assertIn("does not exist", out.stderr)

    def test_relative_xdg_ignored(self):
        with tempfile.TemporaryDirectory() as td:
            cfg = Path(td) / "rel" / "agent-skills-sync"
            cfg.mkdir(parents=True)
            (cfg / "config.json").write_text('{"disabled": ["claude"]}')
            out = subprocess.run(
                [sys.executable, str(CLI), "agents"],
                capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=td,
                env=dict(os.environ, HOME=td, XDG_CONFIG_HOME="rel"))
            self.assertIn("claude", out.stdout)


class WriteEscapeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        self.outside = root / "outside"
        self.outside.mkdir()
        self.repo.mkdir()
        (self.repo / "mine").symlink_to(self.outside, target_is_directory=True)

    def tearDown(self):
        self.tmp.cleanup()

    def test_init_refuses_symlinked_mine(self):
        out = run(self.repo, "init")
        self.assertEqual(out.returncode, 1)
        self.assertFalse((self.outside / ".gitkeep").exists())

    def test_new_refuses_symlinked_mine(self):
        out = run(self.repo, "new", "evil")
        self.assertEqual(out.returncode, 1)
        self.assertFalse((self.outside / "evil").exists())

    def test_adopt_identical_backs_up_and_links(self):
        repo = Path(self.tmp.name) / "repo2"
        run(repo, "init")
        for base in (repo / "mine" / "same", Path(self.tmp.name) / "agent" / "same"):
            base.mkdir(parents=True)
            (base / "SKILL.md").write_text("# same\n")
        agent = Path(self.tmp.name) / "agent"
        out = run(repo, "adopt", "--claude-dir", str(agent))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("backed up to same.bak-", out.stdout)
        self.assertTrue((agent / "same").is_symlink())
        self.assertEqual(len(list(agent.glob("same.bak-*"))), 1)


if __name__ == "__main__":
    unittest.main()
