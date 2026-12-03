#!/usr/bin/env node
// shoot.mjs - screenshots at 375/768/1440 px plus console errors and a quick a11y/overflow scan.
//
//   node shoot.mjs [--url URL] [--out .thriftelier/shots] [--prefix before-] [--widths 375,768,1440]
//                  [--max-height 4000] [--probe]
//
// Without --url it opens a built HTML file (dist/, build/, out/, or ./index.html), else starts the
// project's `dev` script and waits for a localhost URL. Without Playwright it prints "SKIP ..." and
// exits 0 so the pipeline continues with a script-only audit. Node 18+.
import { spawn, spawnSync } from "node:child_process";
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const args = process.argv.slice(2);
const opt = (name, def) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 && args[i + 1] && !args[i + 1].startsWith("--") ? args[i + 1] : def;
};
const flag = (name) => args.includes(`--${name}`);

function loadPlaywright() {
  const tries = [process.cwd() + "/", import.meta.url];
  for (const base of tries) {
    try { return createRequire(base)("playwright"); } catch {}
  }
  try {
    const globalRoot = spawnSyncOut("npm", ["root", "-g"]);
    if (globalRoot) return createRequire(path.join(globalRoot, "x.js"))("playwright");
  } catch {}
  return null;
}

function spawnSyncOut(cmd, a) {
  const r = spawnSync(cmd, a, { encoding: "utf8", shell: process.platform === "win32" });
  return r.status === 0 ? r.stdout.trim() : "";
}

function tryRequire(name) {
  for (const base of [process.cwd() + "/", import.meta.url]) {
    try { return createRequire(base)(name); } catch {}
  }
  return null;
}

const pw = loadPlaywright();
if (flag("probe")) { console.log(pw ? "OK" : "MISSING"); process.exit(0); }
if (!pw) { console.log("SKIP: playwright not found; audit continues script-only"); process.exit(0); }

const out = opt("out", path.join(".thriftelier", "shots"));
const prefix = opt("prefix", "");
const widths = opt("widths", "375,768,1440").split(",").map(Number);
const maxHeight = Number(opt("max-height", "4000"));
fs.mkdirSync(out, { recursive: true });

let server = null;
async function findTarget() {
  const url = opt("url", null);
  if (url) return url;
  for (const f of ["dist/index.html", "build/index.html", "out/index.html", "index.html", "public/index.html"]) {
    if (fs.existsSync(f)) return pathToFileURL(path.resolve(f)).href;
  }
  const pkg = fs.existsSync("package.json") ? JSON.parse(fs.readFileSync("package.json", "utf8")) : {};
  if (!pkg.scripts?.dev) return null;
  const pm = fs.existsSync("pnpm-lock.yaml") ? "pnpm" : fs.existsSync("yarn.lock") ? "yarn" : fs.existsSync("bun.lockb") ? "bun" : "npm";
  server = spawn(pm, ["run", "dev"], { shell: process.platform === "win32", env: { ...process.env, BROWSER: "none", FORCE_COLOR: "0" } });
  return await new Promise((resolve) => {
    const timer = setTimeout(() => resolve(null), 90_000);
    const onData = (d) => {
      const m = String(d).replace(/\x1b\[[0-9;]*m/g, "").match(/https?:\/\/(localhost|127\.0\.0\.1|\[::1\]|0\.0\.0\.0):\d+[^\s]*/);
      if (m) { clearTimeout(timer); setTimeout(() => resolve(m[0].replace("0.0.0.0", "localhost")), 1500); }
    };
    server.stdout.on("data", onData);
    server.stderr.on("data", onData);
    server.on("exit", () => { clearTimeout(timer); resolve(null); });
  });
}

function stopServer() {
  if (!server) return;
  try { process.platform === "win32" ? spawn("taskkill", ["/pid", String(server.pid), "/T", "/F"]) : server.kill("SIGTERM"); } catch {}
}

// Small in-page checks used when axe-core is not installed.
const quickScan = () => {
  const issues = [];
  const name = (el) => (el.getAttribute("aria-label") || el.getAttribute("aria-labelledby") || el.textContent || el.getAttribute("title") || "").trim();
  document.querySelectorAll("img:not([alt])").forEach((el) => issues.push({ id: "image-alt", target: el.outerHTML.slice(0, 80) }));
  document.querySelectorAll("button, a[href], [role=button]").forEach((el) => {
    if (!name(el) && !el.querySelector("img[alt]:not([alt=''])")) issues.push({ id: "control-name", target: el.outerHTML.slice(0, 80) });
  });
  document.querySelectorAll("input:not([type=hidden]), select, textarea").forEach((el) => {
    const labelled = el.labels?.length || el.getAttribute("aria-label") || el.getAttribute("aria-labelledby");
    if (!labelled) issues.push({ id: "label", target: el.outerHTML.slice(0, 80) });
  });
  if (document.querySelectorAll("h1").length !== 1) issues.push({ id: "page-has-one-h1", target: `found ${document.querySelectorAll("h1").length}` });
  if (!document.documentElement.lang) issues.push({ id: "html-has-lang", target: "<html>" });
  return issues;
};

const target = await findTarget();
if (!target) { console.log("SKIP: no URL, built HTML or dev script found; pass --url"); stopServer(); process.exit(0); }

const report = { url: target, widths: {}, console: [], a11y: [], a11yEngine: "quick" };
const browser = await pw.chromium.launch();
try {
  const axe = tryRequire("axe-core");
  for (const w of widths) {
    const page = await browser.newPage({ viewport: { width: w, height: w < 600 ? 812 : 900 }, deviceScaleFactor: 1 });
    page.on("console", (m) => { if (m.type() === "error") report.console.push(`[${w}] ${m.text()}`.slice(0, 300)); });
    page.on("pageerror", (e) => report.console.push(`[${w}] ${String(e).slice(0, 300)}`));
    await page.goto(target, { waitUntil: "networkidle", timeout: 45_000 }).catch((e) => report.console.push(`[${w}] load: ${e.message.slice(0, 200)}`));
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.waitForTimeout(400);
    const dims = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth, height: document.documentElement.scrollHeight,
    }));
    const overflowing = dims.scrollWidth > w + 1
      ? await page.evaluate((vw) => [...document.querySelectorAll("body *")]
          .filter((el) => el.getBoundingClientRect().right > vw + 1)
          .slice(0, 8).map((el) => el.tagName.toLowerCase() + (el.className && typeof el.className === "string" ? "." + el.className.split(" ")[0] : "")), w)
      : [];
    const file = path.join(out, `${prefix}${w}.png`);
    await page.screenshot({ path: file, fullPage: dims.height <= maxHeight, clip: dims.height > maxHeight ? { x: 0, y: 0, width: w, height: maxHeight } : undefined });
    report.widths[w] = { file, horizontalOverflow: dims.scrollWidth > w + 1, overflowingElements: overflowing, pageHeight: dims.height, cropped: dims.height > maxHeight };
    if (w === Math.max(...widths)) {
      if (axe?.source) {
        await page.addScriptTag({ content: axe.source });
        const r = await page.evaluate(async () => (await window.axe.run(document, { resultTypes: ["violations"] })).violations
          .map((v) => ({ id: v.id, impact: v.impact, count: v.nodes.length, target: v.nodes[0]?.target?.join(" ") })));
        report.a11y = r; report.a11yEngine = "axe-core";
      } else {
        report.a11y = await page.evaluate(quickScan);
      }
    }
    await page.close();
  }
} finally {
  await browser.close();
  stopServer();
}
fs.writeFileSync(path.join(out, `${prefix}report.json`), JSON.stringify(report, null, 1));
const over = Object.entries(report.widths).filter(([, v]) => v.horizontalOverflow).map(([w]) => w);
console.log(`shots: ${Object.values(report.widths).map((v) => v.file).join(", ")}`);
console.log(`console errors: ${report.console.length} · a11y (${report.a11yEngine}): ${report.a11y.length} · overflow at: ${over.join(", ") || "none"}`);
process.exit(0);
