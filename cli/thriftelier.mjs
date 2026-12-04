#!/usr/bin/env node
// Thriftelier installer · by Kartik Langwan · https://kartiklangwan.runs-on.dev
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SRC = path.join(ROOT, "skills", "thriftelier");
const VERSION = JSON.parse(fs.readFileSync(path.join(ROOT, "package.json"), "utf8")).version;
const HOME = os.homedir();

// agent → [project dir, global dir]
const AGENTS = {
  claude:    [".claude/skills", path.join(HOME, ".claude/skills")],
  codex:     [".agents/skills", path.join(HOME, ".agents/skills")],
  cursor:    [".agents/skills", path.join(HOME, ".cursor/skills")],
  gemini:    [".agents/skills", path.join(HOME, ".gemini/skills")],
  copilot:   [".agents/skills", path.join(HOME, ".copilot/skills")],
  opencode:  [".agents/skills", path.join(HOME, ".config/opencode/skills")],
  windsurf:  [".windsurf/skills", path.join(HOME, ".codeium/windsurf/skills")],
  universal: [".agents/skills", path.join(HOME, ".config/agents/skills")],
};
const DETECT = { claude: ".claude", cursor: ".cursor", windsurf: ".windsurf", gemini: ".gemini", codex: ".codex", universal: ".agents" };

const c = (n, s) => (process.stdout.isTTY ? `\x1b[${n}m${s}\x1b[0m` : s);
const bold = (s) => c(1, s), dim = (s) => c(2, s), accent = (s) => c("38;5;209", s), green = (s) => c(32, s);

const args = process.argv.slice(2);
const has = (f) => args.includes(f);
const val = (f) => { const i = args.indexOf(f); return i >= 0 ? args[i + 1] : undefined; };
const cmd = args.find((a) => !a.startsWith("-") && a !== val("--agent")) || "install";

function banner() {
  console.log(`\n  ${accent("✦")} ${bold("Thriftelier")} ${dim("v" + VERSION)}  ${dim("premium UI at thrift-store prices")}`);
  console.log(`  ${dim("by Kartik Langwan · kartiklangwan.runs-on.dev · github.com/kartiklangwan")}\n`);
}

function help() {
  banner();
  const N = "npx github:KartikLangwan/Thriftelier";
  console.log(`  ${bold("Usage")}  ${dim("(after the npm release, \"npx thriftelier\" works the same)")}
    ${N}                          install here (agents auto-detected)
    ${N} install --global         install for all your projects
    ${N} install --agent codex    claude | codex | cursor | gemini | copilot | opencode | windsurf | universal | all
    ${N} update                   latest version, keeps your model choices
    ${N} uninstall [--global]
    ${N} doctor                   check the installed skill
    ${N} prompt                   the "ask your agent to install it" prompt

  ${bold("Then, in your agent")}
    /thriftelier                  make this project's UI properly designed
    /thriftelier <what you want>  build or redesign anything
    /thriftelier polish | lean | check | undo | update
`);
}

function pickAgents() {
  const a = val("--agent");
  if (a === "all") return Object.keys(AGENTS);
  if (a) {
    const list = a.split(",");
    for (const x of list) if (!AGENTS[x]) { console.error(`  unknown agent "${x}". Use: ${Object.keys(AGENTS).join(", ")}, all`); process.exit(2); }
    return list;
  }
  const found = Object.entries(DETECT).filter(([, d]) => fs.existsSync(has("--global") ? path.join(HOME, d) : d)).map(([k]) => k);
  return found.length ? found : ["claude"];
}

function targets(agents) {
  const g = has("--global") ? 1 : 0;
  return [...new Set(agents.map((a) => path.resolve(AGENTS[a][g], "thriftelier")))];
}

function copyDir(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  for (const e of fs.readdirSync(src, { withFileTypes: true })) {
    if (e.name === "evals" || e.name === "__pycache__" || e.name === "tiers.md") continue;
    const s = path.join(src, e.name), d = path.join(dst, e.name);
    e.isDirectory() ? copyDir(s, d) : fs.copyFileSync(s, d);
  }
}

function install() {
  banner();
  const agents = pickAgents();
  for (const t of targets(agents)) {
    copyDir(SRC, t);
    console.log(`  ${green("✓")} installed to ${t}`);
  }
  console.log(`\n  ${bold("Next:")} open your agent in a project and type ${accent("/thriftelier")}`);
  console.log(`  ${dim("First run asks which models the squad should use. Lead = your session model.")}\n`);
}

function uninstall() {
  banner();
  for (const t of targets(pickAgents())) {
    if (fs.existsSync(path.join(t, "SKILL.md")) && fs.readFileSync(path.join(t, "SKILL.md"), "utf8").includes("name: thriftelier")) {
      fs.rmSync(t, { recursive: true, force: true });
      console.log(`  ${green("✓")} removed ${t}`);
    } else console.log(`  ${dim("· nothing at " + t)}`);
  }
  console.log("");
}

function doctor() {
  const t = targets(pickAgents()).find((x) => fs.existsSync(path.join(x, "scripts", "doctor.py"))) || SRC;
  for (const py of ["python3", "python", "py"]) {
    const r = spawnSync(py, [path.join(t, "scripts", "doctor.py")], { stdio: "inherit" });
    if (!r.error) process.exit(r.status ?? 0);
  }
  console.error("Python 3.9+ is needed for Thriftelier's checks. Install it and run again.");
  process.exit(1);
}

function prompt() {
  console.log(fs.readFileSync(path.join(ROOT, "INSTALL.md"), "utf8").split("<!-- prompt:start -->")[1]?.split("<!-- prompt:end -->")[0]?.trim()
    || "Install the Thriftelier skill from https://github.com/KartikLangwan/Thriftelier by following its INSTALL.md.");
}

if (has("-h") || has("--help") || cmd === "help") help();
else if (has("-v") || has("--version")) console.log(VERSION);
else if (cmd === "install" || cmd === "update" || cmd === "add") install();
else if (cmd === "uninstall" || cmd === "remove") uninstall();
else if (cmd === "doctor") doctor();
else if (cmd === "prompt") prompt();
else { help(); process.exit(2); }
