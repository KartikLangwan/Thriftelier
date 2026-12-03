#!/usr/bin/env python3
"""inventory.py - a cheap map of the project's UI so the lead never browses the repo.

  python inventory.py [ROOT] [--json]

Reports framework, styling stack, token/theme files, fonts, component folders and
components, routes/pages, and the dev script. Standard library only.
"""
import json
import os
import re
import sys

SKIP = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", "out", ".thriftelier",
        "coverage", ".turbo", ".vercel", "public", "static", "assets", ".venv", "venv", "__pycache__"}
UI_EXT = {".tsx", ".jsx", ".vue", ".svelte", ".astro", ".html"}
STYLE_EXT = {".css", ".scss", ".sass", ".less"}
LIMIT = 60


def walk(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith("."))
        for f in sorted(files):
            yield os.path.relpath(os.path.join(base, f), root).replace(os.sep, "/")


def read(path, limit=200_000):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read(limit)
    except OSError:
        return ""


def main(argv):
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    root = args[0] if args else "."
    pkg = {}
    if os.path.exists(os.path.join(root, "package.json")):
        try:
            pkg = json.loads(read(os.path.join(root, "package.json")))
        except ValueError:
            pkg = {}
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}

    framework = next((name for key, name in [("next", "next"), ("nuxt", "nuxt"), ("@sveltejs/kit", "sveltekit"),
                                             ("astro", "astro"), ("@remix-run/react", "remix"), ("vue", "vue"),
                                             ("svelte", "svelte"), ("react", "react")] if key in deps), None)
    files = list(walk(root))
    if not framework:
        framework = "static-html" if any(f.endswith(".html") for f in files) else "unknown"

    styles = [f for f in files if os.path.splitext(f)[1] in STYLE_EXT]
    tw_config = [f for f in files if re.match(r"(.*/)?tailwind\.config\.", f)]
    tw_v4 = any("@import \"tailwindcss\"" in read(os.path.join(root, f), 5000) or "@theme" in read(os.path.join(root, f), 20000)
                for f in styles[:40])
    stack = []
    if "tailwindcss" in deps or tw_config or tw_v4:
        stack.append("tailwind" + (" v4" if tw_v4 else ""))
    if any(".module." in f for f in styles):
        stack.append("modules")
    if any(k in deps for k in ("styled-components", "@emotion/react", "@stitches/react", "@vanilla-extract/css")):
        stack.append("css-in-js")
    if not stack and styles:
        stack.append("css")

    token_files = []
    for f in styles + [f for f in files if re.search(r"(tokens?|theme)\.(js|ts|json)$", f)]:
        t = read(os.path.join(root, f), 50000)
        n_vars = len(re.findall(r"(?:^|[;{\s])--[\w-]+\s*:", t))
        if n_vars >= 8 or re.search(r"(tokens?|theme|variables)\.", os.path.basename(f)):
            token_files.append({"path": f, "custom_properties": n_vars})

    fonts = set()
    for f in styles[:40] + [f for f in files if f.endswith((".html", "layout.tsx", "layout.jsx", "_app.tsx", "_document.tsx", "nuxt.config.ts"))][:20]:
        t = read(os.path.join(root, f), 50000)
        fonts.update(re.findall(r"font-family\s*:\s*[\"']?([^,;\"'}]+)", t))
        fonts.update(re.findall(r"fonts\.googleapis\.com/css2?\?family=([\w+]+)", t))
        fonts.update(re.findall(r"import\s*\{\s*([\w_, ]+)\}\s*from\s*[\"']next/font", t))
    fonts = sorted({x.strip().replace("+", " ") for x in fonts if x.strip() and not x.strip().startswith("var(")})[:12]

    comp_dirs = sorted({os.path.dirname(f) for f in files
                        if re.search(r"(^|/)(components?|ui|widgets|elements|design-system)(/|$)", os.path.dirname(f))
                        and os.path.splitext(f)[1] in UI_EXT})
    components = [f for f in files if os.path.dirname(f) in comp_dirs and os.path.splitext(f)[1] in UI_EXT]

    routes = [f for f in files if re.search(r"(^|/)app/(.*/)?page\.(t|j)sx?$|(^|/)pages/.*\.(t|j)sx?$|(^|/)pages/.*\.(vue|astro)$"
                                              r"|(^|/)routes/(.*/)?\+page\.svelte$", f)]
    if not routes:
        routes = [f for f in files if f.endswith(".html")][:LIMIT]

    out = {
        "framework": framework,
        "stack": stack or ["none detected"],
        "dev_script": (pkg.get("scripts") or {}).get("dev"),
        "token_files": token_files[:10],
        "fonts": fonts,
        "component_dirs": comp_dirs[:20],
        "components": components[:LIMIT],
        "components_total": len(components),
        "routes": routes[:LIMIT],
        "style_files": len(styles),
        "ui_files": sum(1 for f in files if os.path.splitext(f)[1] in UI_EXT),
    }
    if as_json:
        print(json.dumps(out, indent=1))
    else:
        print(f"framework: {out['framework']}   stack: {', '.join(out['stack'])}   dev: {out['dev_script'] or '-'}")
        print("tokens:    " + (", ".join(f"{t['path']} ({t['custom_properties']} vars)" for t in out["token_files"]) or "none"))
        print("fonts:     " + (", ".join(out["fonts"]) or "none found"))
        print(f"components ({out['components_total']}): " + (", ".join(out["components"][:30]) or "none"))
        print(f"routes ({len(out['routes'])}): " + (", ".join(out["routes"][:30]) or "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
