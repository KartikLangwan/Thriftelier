"""Unit tests for Thriftelier's scripts. Run: python -m unittest discover -s tests -v"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(HERE), "skills", "thriftelier")
SCRIPTS = os.path.join(SKILL, "scripts")
FIX = os.path.join(HERE, "fixtures")
sys.path.insert(0, SCRIPTS)

import contrast  # noqa: E402
import slop_check  # noqa: E402

SINGLE_RULE_DIRS = [d for d in sorted(os.listdir(FIX)) if d not in ("tailwind", "contrast")]


def rules_in(path, brief=None):
    return {f["rule"] for f in slop_check.scan([path], brief=brief)}


class SlopCheck(unittest.TestCase):
    def test_each_rule_fires_on_bad_and_stays_quiet_on_clean(self):
        for rule in SINGLE_RULE_DIRS:
            d = os.path.join(FIX, rule)
            brief = os.path.join(d, "BRIEF.md") if os.path.exists(os.path.join(d, "BRIEF.md")) else None
            bad = glob.glob(os.path.join(d, "bad.*"))[0]
            clean = glob.glob(os.path.join(d, "clean.*"))[0]
            with self.subTest(rule=rule):
                self.assertIn(rule, rules_in(bad, brief), f"{rule} did not fire on {bad}")
                self.assertEqual(set(), rules_in(clean, brief), f"clean fixture for {rule} not clean")

    def test_tailwind_patterns(self):
        got = rules_in(os.path.join(FIX, "tailwind", "bad.tsx"))
        for r in ("ai-gradient", "gradient-text", "raw-color", "transition-all", "outline-removed", "focus-missing"):
            self.assertIn(r, got)
        self.assertEqual(set(), rules_in(os.path.join(FIX, "tailwind", "clean.tsx")))

    def test_exit_code(self):
        bad = os.path.join(FIX, "img-alt", "bad.html")
        clean = os.path.join(FIX, "img-alt", "clean.html")
        self.assertEqual(1, slop_check.main([bad, "--json"]))
        self.assertEqual(0, slop_check.main([clean]))

    def test_token_file_may_hold_raw_values(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "tokens.css")
            with open(p, "w") as f:
                f.write(":root{--color-bg:#ffffff;}")
            self.assertNotIn("raw-color", rules_in(p))

    def test_global_focus_rule_covers_hover_styles(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.css")
            with open(p, "w") as f:
                f.write("a:focus-visible, button:focus-visible{outline:2px solid var(--f)}\n.btn:hover{color:var(--x)}")
            self.assertNotIn("focus-missing", rules_in(p))

    def test_css_words_in_page_text_are_not_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.html")
            with open(p, "w") as f:
                f.write("<ul><li>transition: all</li></ul><div style=\"transition: all 1s\"></div>")
            hits = [f for f in slop_check.scan([p]) if f["rule"] == "transition-all"]
            self.assertEqual(1, len(hits))

    def test_comments_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.css")
            with open(p, "w") as f:
                f.write("/* old: color: #ff0000; transition: all 1s */\n.a{color:var(--x)}")
            self.assertEqual(set(), rules_in(p))


class Contrast(unittest.TestCase):
    def run_file(self, name):
        sc = contrast.parse_scopes(open(os.path.join(FIX, "contrast", name)).read())
        return contrast.check(sc)

    def test_good_palette_passes_light_and_dark(self):
        res = self.run_file("good.css")
        self.assertTrue(res)
        self.assertEqual({"base", "dark"}, {r["scope"] for r in res})
        self.assertTrue(all(r["pass"] for r in res), [r for r in res if not r["pass"]])

    def test_bad_palette_fails_and_resolves_var(self):
        res = self.run_file("bad.css")
        fails = {(r["fg"], r["bg"]) for r in res if not r["pass"]}
        self.assertIn(("--color-text", "--color-bg"), fails)
        self.assertIn(("--color-accent-contrast", "--color-accent"), fails)

    def test_on_x_pairs_with_x_backgrounds_only(self):
        sc = contrast.parse_scopes(":root{--color-bg:#F2EADF;--color-ink-bg:#1C1915;--color-on-ink:#F2EADF;--color-on-ink-muted:#B9AE9F}")
        pairs = {(r["fg"], r["bg"]) for r in contrast.check(sc)}
        self.assertIn(("--color-on-ink", "--color-ink-bg"), pairs)
        self.assertNotIn(("--color-on-ink", "--color-bg"), pairs)
        self.assertTrue(all(r["pass"] for r in contrast.check(sc)))

    def test_ratio_known_value(self):
        self.assertAlmostEqual(21.0, contrast.ratio((0, 0, 0), (1, 1, 1)), places=2)

    def test_color_formats(self):
        for v in ("#fff", "#ffffff", "rgb(255 255 255)", "rgb(255,255,255)", "hsl(0, 0%, 100%)", "oklch(1 0 0)", "white"):
            c = contrast.parse_color(v)
            self.assertIsNotNone(c, v)
            self.assertAlmostEqual(1.0, contrast.luminance(c), places=2, msg=v)
        self.assertIsNone(contrast.parse_color("rgb(0 0 0 / 50%)"))


@unittest.skipUnless(shutil.which("git"), "git not installed")
class Guard(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.cwd = os.getcwd()
        os.chdir(self.d)
        subprocess.run(["git", "init", "-q"], check=True)
        subprocess.run(["git", "config", "user.email", "t@t"], check=True)
        subprocess.run(["git", "config", "user.name", "t"], check=True)
        self.write("a.css", "committed\n")
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "commit", "-qm", "init"], check=True)
        self.write("a.css", "user's uncommitted work\n")  # must survive an undo
        self.write("notes.txt", "untracked user file\n")
        self.write(".gitignore", ".thriftelier/\n")

    def tearDown(self):
        os.chdir(self.cwd)
        shutil.rmtree(self.d, ignore_errors=True)

    def write(self, p, s):
        os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
        with open(p, "w") as f:
            f.write(s)

    def guard(self, *a, stdin=None):
        return subprocess.run([sys.executable, os.path.join(SCRIPTS, "guard.py"), *a],
                              capture_output=True, text=True, input=stdin)

    def test_restore_all_keeps_uncommitted_work_and_removes_new_files(self):
        self.assertEqual(0, self.guard("snapshot").returncode)
        index_before = subprocess.run(["git", "diff", "--cached", "--name-only"], capture_output=True, text=True).stdout
        self.write("a.css", "worker broke it\n")
        self.write("notes.txt", "worker edited\n")
        self.write("src/new.tsx", "new\n")
        st = json.loads(self.guard("status", "--json").stdout)
        self.assertEqual(["a.css", "notes.txt"], st["changed"])
        self.assertEqual(["src/new.tsx"], st["created"])
        self.guard("restore", "--all")
        self.assertEqual("user's uncommitted work\n", open("a.css").read())
        self.assertEqual("untracked user file\n", open("notes.txt").read())
        self.assertFalse(os.path.exists("src/new.tsx"))
        # the user's git index and stash are untouched
        self.assertEqual(index_before, subprocess.run(["git", "diff", "--cached", "--name-only"], capture_output=True, text=True).stdout)
        self.assertEqual("", subprocess.run(["git", "stash", "list"], capture_output=True, text=True).stdout)

    def test_ownership_check_and_hook(self):
        self.guard("snapshot")
        self.assertEqual(0, self.guard("own", "T1", "src/hero.tsx").returncode)
        self.assertEqual(1, self.guard("own", "T2", "src/hero.tsx").returncode)  # no shared ownership
        self.write("src/hero.tsx", "ok\n")
        self.write("a.css", "stray edit\n")
        r = self.guard("check", "--json")
        self.assertEqual(1, r.returncode)
        self.assertEqual(["a.css"], json.loads(r.stdout)["stray"])
        blocked = self.guard("hook", stdin=json.dumps({"tool_input": {"file_path": os.path.join(self.d, "a.css")}}))
        self.assertEqual(2, blocked.returncode)
        allowed = self.guard("hook", stdin=json.dumps({"tool_input": {"file_path": os.path.join(self.d, "src/hero.tsx")}}))
        self.assertEqual(0, allowed.returncode)
        self.guard("own", "--clear")
        self.assertEqual(0, self.guard("hook", stdin=json.dumps({"tool_input": {"file_path": "a.css"}})).returncode)


class Ledger(unittest.TestCase):
    def test_resume_info(self):
        d = tempfile.mkdtemp()
        cwd = os.getcwd()
        os.chdir(d)
        try:
            L = [sys.executable, os.path.join(SCRIPTS, "ledger.py")]
            subprocess.run(L + ["new", "--budget", "6"], check=True)
            for args in (["--phase", "gate", "--tier", "lead", "--status", "ok"],
                         ["--phase", "brief", "--tier", "lead", "--status", "ok"],
                         ["--phase", "split", "--tier", "lead", "--status", "ok"],
                         ["--phase", "build", "--tier", "worker", "--status", "done", "--task", "T0"],
                         ["--phase", "build", "--tier", "worker", "--status", "blocked", "--task", "T1"]):
                subprocess.run(L + ["add", *args], check=True)
            s = json.loads(subprocess.run(L + ["last", "--json"], capture_output=True, text=True).stdout)
            self.assertEqual("build", s["next_phase"])
            self.assertEqual({"T0": "done", "T1": "blocked"}, s["tasks"])
            self.assertEqual(2, s["worker_calls"])
            self.assertEqual(6, s["budget"])
        finally:
            os.chdir(cwd)
            shutil.rmtree(d, ignore_errors=True)


class Doctor(unittest.TestCase):
    def test_doctor_passes_on_repo_and_catches_nested_skill(self):
        tmp = tempfile.mkdtemp()
        try:
            copy = os.path.join(tmp, "thriftelier")
            shutil.copytree(SKILL, copy)
            ok = subprocess.run([sys.executable, os.path.join(copy, "scripts", "doctor.py")], capture_output=True, text=True, cwd=tmp)
            self.assertEqual(0, ok.returncode, ok.stdout)
            os.makedirs(os.path.join(copy, "references", "x"))
            open(os.path.join(copy, "references", "x", "SKILL.md"), "w").close()
            os.remove(os.path.join(copy, "NOTICE"))
            bad = subprocess.run([sys.executable, os.path.join(copy, "scripts", "doctor.py")], capture_output=True, text=True, cwd=tmp)
            self.assertEqual(1, bad.returncode)
            self.assertIn("nested SKILL.md", bad.stdout)
            self.assertIn("NOTICE", bad.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Packaging(unittest.TestCase):
    def test_plugin_agents_match_skill_templates(self):
        root = os.path.dirname(HERE)
        for name in ("thriftelier-builder.md", "thriftelier-fixer.md", "thriftelier-auditor.md"):
            plugin = open(os.path.join(root, "agents", name)).read()
            tmpl = open(os.path.join(SKILL, "agents", "claude", name)).read()
            tmpl = tmpl.replace("{{BUILDER_MODEL}}", "haiku").replace("{{FIXER_MODEL}}", "haiku")
            self.assertEqual(tmpl, plugin, name)

    def test_versions_agree(self):
        root = os.path.dirname(HERE)
        versions = {
            json.load(open(os.path.join(root, "package.json")))["version"],
            json.load(open(os.path.join(root, ".claude-plugin", "plugin.json")))["version"],
            json.load(open(os.path.join(root, ".claude-plugin", "marketplace.json")))["plugins"][0]["version"],
        }
        import re as _re
        versions.add(_re.search(r"version: ([\d.]+)", open(os.path.join(SKILL, "SKILL.md")).read()).group(1))
        self.assertEqual(1, len(versions), versions)


class Inventory(unittest.TestCase):
    def test_detects_next_tailwind(self):
        d = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(d, "app", "pricing"))
            os.makedirs(os.path.join(d, "components", "ui"))
            json.dump({"dependencies": {"next": "15", "react": "19"}, "devDependencies": {"tailwindcss": "4"},
                       "scripts": {"dev": "next dev"}}, open(os.path.join(d, "package.json"), "w"))
            open(os.path.join(d, "app", "pricing", "page.tsx"), "w").write("export default function P(){}")
            open(os.path.join(d, "components", "ui", "Button.tsx"), "w").write("export const Button=()=>null")
            open(os.path.join(d, "app", "globals.css"), "w").write('@import "tailwindcss";\n@theme { --color-bg: #fff; }')
            out = json.loads(subprocess.run([sys.executable, os.path.join(SCRIPTS, "inventory.py"), d, "--json"],
                                            capture_output=True, text=True).stdout)
            self.assertEqual("next", out["framework"])
            self.assertTrue(out["stack"][0].startswith("tailwind"))
            self.assertIn("app/pricing/page.tsx", out["routes"])
            self.assertIn("components/ui/Button.tsx", out["components"])
        finally:
            shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()


class UpdateCheck(unittest.TestCase):
    def test_version_parse_and_compare(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("uc", os.path.join(SCRIPTS, "update_check.py"))
        uc = importlib.util.module_from_spec(spec); spec.loader.exec_module(uc)
        self.assertEqual(uc.version_of("metadata:\n  version: 1.2.3\n"), "1.2.3")
        self.assertTrue(uc.parse("0.10.0") > uc.parse("0.9.9"))
        self.assertTrue(uc.local_version())

    def test_opt_out_is_silent(self):
        env = dict(os.environ, THRIFTELIER_NO_UPDATE_CHECK="1")
        r = subprocess.run([sys.executable, str(os.path.join(SCRIPTS, "update_check.py"))], capture_output=True, text=True, env=env)
        self.assertEqual((r.returncode, r.stdout), (0, ""))
