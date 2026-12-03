#!/usr/bin/env python3
"""slop_check.py - model-free linter for machine-made UI patterns and basic a11y slips.

Usage:
  python slop_check.py <files or dirs> [--tokens FILE ...] [--brief BRIEF.md] [--json]

Scans HTML, CSS/SCSS, JS/TS(X), Vue, Svelte and Astro files. Exits 1 if any
high-severity finding exists, else 0. Standard library only (Python 3.9+).
"""
import argparse
import colorsys
import json
import os
import re
import sys

EXTS = {".html", ".htm", ".css", ".scss", ".sass", ".less", ".js", ".jsx", ".ts", ".tsx",
        ".vue", ".svelte", ".astro", ".mdx"}
STYLE_EXTS = {".css", ".scss", ".sass", ".less"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", "out",
             ".thriftelier", "coverage", ".turbo", ".vercel", "vendor"}
TOKEN_NAME_HINT = re.compile(r"(tokens?|theme|variables|palette)\.(css|scss|js|ts|json)$", re.I)
CONFIG_NAME = re.compile(r"tailwind\.config\.|postcss\.config\.", re.I)

SEV_ORDER = {"high": 0, "med": 1, "low": 2}

# ---------- helpers ---------------------------------------------------------

HEX = r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b"
RGB = r"\brgba?\(\s*\d"
HSL = r"\bhsla?\(\s*\d"
RAW_COLOR = re.compile(rf"({HEX}|\brgba?\([^)]*\)|\bhsla?\([^)]*\))")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF⭐⭕✅❌]")


def strip_comments(text, ext):
    """Blank out comments but keep line numbers stable."""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"/\*.*?\*/", blank, text, flags=re.S)
    if ext in {".html", ".htm", ".vue", ".svelte", ".astro", ".mdx"}:
        text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    if ext in {".js", ".jsx", ".ts", ".tsx", ".scss", ".less", ".vue", ".svelte", ".astro"}:
        text = re.sub(r"(?<![:\"'\w])//[^\n]*", blank, text)
    return text


def line_of(text, idx):
    return text.count("\n", 0, idx) + 1


def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def is_purple(color_str):
    """True for saturated hues in the violet/indigo/purple band."""
    m = re.match(HEX, color_str)
    if not m:
        return False
    r, g, b = hex_to_rgb(m.group(0))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hue = h * 360
    return 235 <= hue <= 300 and s > 0.35 and 0.2 < l < 0.85


def css_blocks(text):
    """Yield (selector, body, start_index) for simple CSS rule blocks."""
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", text):
        yield m.group(1).strip(), m.group(2), m.start(2)


def class_strings(text):
    """Yield (value, index) for class / className attribute strings."""
    for m in re.finditer(r"\bclass(?:Name)?\s*=\s*(?:\{\s*)?([\"'`])(.*?)\1", text, flags=re.S):
        yield m.group(2), m.start(2)


def tags(text, names):
    pat = re.compile(r"<(%s)\b([^>]*)>" % "|".join(names), re.I | re.S)
    for m in pat.finditer(text):
        yield m.group(1).lower(), m.group(2), m.start()


# ---------- rules -------------------------------------------------------------

def rule_raw_color(path, text, ext, ctx, out):
    if ctx["is_token_file"]:
        return
    if ext in {".js", ".ts", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".html", ".htm", ".mdx"}:
        # in markup/script only flag colours in style contexts or Tailwind arbitrary values
        for m in re.finditer(r"\b[a-z-]+-\[(%s|rgba?\([^\]]*\)|hsla?\([^\]]*\))\]" % HEX, text):
            out.add("raw-color", "med", path, line_of(text, m.start()),
                    f"Tailwind arbitrary colour {m.group(0)}; use a theme token")
        for m in re.finditer(r"style\s*=\s*[\"'{][^\n]*?(%s|%s|%s)" % (HEX, RGB, HSL), text):
            out.add("raw-color", "med", path, line_of(text, m.start()),
                    "Raw colour in inline style; use a token variable")
        for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, flags=re.S | re.I):
            _raw_in_css(path, text, m.group(1), m.start(1), out)
        return
    _raw_in_css(path, text, text, 0, out)


def _raw_in_css(path, full, css, offset, out):
    for m in RAW_COLOR.finditer(css):
        # ignore url(#id) fragments and selectors like #main
        before = css[max(0, m.start() - 5):m.start()]
        if "url(" in before:
            continue
        line_start = css.rfind("\n", 0, m.start()) + 1
        line = css[line_start:css.find("\n", m.start()) if css.find("\n", m.start()) != -1 else len(css)]
        if ":" not in line or line.strip().endswith("{"):
            continue  # selector, not a declaration
        out.add("raw-color", "med", path, line_of(full, offset + m.start()),
                f"Raw colour {m.group(0)}; use a token variable")


def rule_gradient_text(path, text, ext, ctx, out):
    for sel, body, idx in css_blocks(text):
        if re.search(r"background-clip\s*:\s*text", body) and re.search(r"gradient\(", body):
            out.add("gradient-text", "high", path, line_of(text, idx), f"Gradient text on '{sel[:40]}'")
    for val, idx in class_strings(text):
        if "bg-clip-text" in val and re.search(r"\bbg-(gradient|linear|radial|conic)-", val):
            out.add("gradient-text", "high", path, line_of(text, idx), "Gradient text via Tailwind classes")


def rule_ai_gradient(path, text, ext, ctx, out):
    for m in re.finditer(r"(linear|radial|conic)-gradient\(([^;{}]*)\)", text):
        colors = re.findall(HEX, m.group(2))
        named = re.search(r"\b(purple|violet|indigo|blueviolet|mediumpurple|rebeccapurple)\b", m.group(2), re.I)
        if named or sum(is_purple(c) for c in colors) >= 1:
            out.add("ai-gradient", "high", path, line_of(text, m.start()),
                    "Purple/violet/indigo gradient: the default machine-made look")
    for val, idx in class_strings(text):
        if re.search(r"\b(from|via|to)-(purple|violet|indigo|fuchsia)-\d", val) and re.search(r"\bbg-(gradient|linear|radial)", val):
            out.add("ai-gradient", "high", path, line_of(text, idx),
                    "Purple/violet/indigo Tailwind gradient")


def rule_emoji_ui(path, text, ext, ctx, out):
    if ext in STYLE_EXTS:
        return
    for m in re.finditer(r"<(button|h[1-6]|nav|a|label|summary)\b[^>]*>(.*?)</\1>", text, flags=re.S | re.I):
        if EMOJI.search(m.group(2)):
            out.add("emoji-ui", "high", path, line_of(text, m.start()),
                    f"Emoji inside <{m.group(1).lower()}>; use an icon or plain text")


def style_regions(text, ext):
    """(start, end) spans that hold CSS: the whole file for stylesheets, else <style> blocks,
    style attributes and JS style objects."""
    if ext in STYLE_EXTS:
        return [(0, len(text))]
    spans = [(m.start(1), m.end(1)) for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, flags=re.S | re.I)]
    spans += [(m.start(1), m.end(1)) for m in re.finditer(r"style\s*=\s*(\"[^\"]*\"|'[^']*'|\{\{.*?\}\})", text, flags=re.S)]
    if ext in {".js", ".jsx", ".ts", ".tsx"}:
        spans += [(m.start(), m.end()) for m in re.finditer(r"(css|styled\.\w+|keyframes)`[^`]*`", text, flags=re.S)]
    return spans


def rule_transition_all(path, text, ext, ctx, out):
    for a, b in style_regions(text, ext):
        for m in re.finditer(r"transition(-property)?\s*:\s*all\b", text[a:b]):
            out.add("transition-all", "med", path, line_of(text, a + m.start()), "transition: all; list the properties")
    for val, idx in class_strings(text):
        if re.search(r"(^|\s)transition-all(\s|$)", val):
            out.add("transition-all", "med", path, line_of(text, idx), "Tailwind transition-all; use transition-colors/opacity/transform")


def rule_important_spam(path, text, ext, ctx, out):
    hits = [m.start() for m in re.finditer(r"!important", text)]
    if len(hits) > 3:
        out.add("important-spam", "med", path, line_of(text, hits[0]), f"{len(hits)} !important in one file")


def rule_z_chaos(path, text, ext, ctx, out):
    for m in re.finditer(r"z-index\s*:\s*(\d+)", text):
        if int(m.group(1)) > 1000:
            out.add("z-chaos", "low", path, line_of(text, m.start()), f"z-index {m.group(1)}; use a z-index scale token")
    for m in re.finditer(r"\bz-\[(\d+)\]", text):
        if int(m.group(1)) > 1000:
            out.add("z-chaos", "low", path, line_of(text, m.start()), f"z-[{m.group(1)}]")


def rule_img_alt(path, text, ext, ctx, out):
    if ext in STYLE_EXTS:
        return
    for name, attrs, idx in tags(text, ["img"]):
        if not re.search(r"\balt\s*=|\balt\b(?=[\s/>])|:alt\s*=|\{\.\.\.", attrs):
            out.add("img-alt", "high", path, line_of(text, idx), "<img> without alt")


def rule_focus_missing(path, text, ext, ctx, out):
    # CSS: a selector with :hover but no :focus / :focus-visible counterpart anywhere in file
    hover_bases = {}
    focus_bases = set()
    for sel, body, idx in css_blocks(text):
        for part in sel.split(","):
            part = part.strip()
            if ":hover" in part:
                hover_bases.setdefault(part.split(":hover")[0].strip(), idx)
            if ":focus" in part:
                focus_bases.add(re.split(r":focus(-visible|-within)?", part)[0].strip())
    global_focus = any(b in ("", "*", "a", "button", "input", "select", "textarea", "summary", "[tabindex]")
                       for b in focus_bases)
    for base, idx in hover_bases.items():
        if global_focus:
            break
        if base and base not in focus_bases and not re.search(r"(card|row|item|image|img|thumb)\b", base, re.I):
            out.add("focus-missing", "high", path, line_of(text, idx),
                    f"'{base[:40]}' has :hover but no :focus-visible style")
    # Tailwind: interactive element with hover: and no focus classes
    if ext not in STYLE_EXTS:
        for name, attrs, idx in tags(text, ["button", "a", "input", "select", "textarea", "summary"]):
            cls = re.search(r"class(?:Name)?\s*=\s*(?:\{\s*)?([\"'`])(.*?)\1", attrs, flags=re.S)
            if cls and "hover:" in cls.group(2) and "focus" not in cls.group(2):
                out.add("focus-missing", "high", path, line_of(text, idx),
                        f"<{name}> has hover: classes but no focus-visible: style")
    # outline removed with no replacement
    if re.search(r"outline\s*:\s*(none|0)\b", text) and ":focus-visible" not in text and "focus-visible:" not in text:
        m = re.search(r"outline\s*:\s*(none|0)\b", text)
        out.add("outline-removed", "high", path, line_of(text, m.start()),
                "Focus outline removed with no :focus-visible replacement")
    for val, idx in class_strings(text):
        if re.search(r"(^|\s)outline-none(\s|$)", val) and "focus-visible:" not in val and "focus:" not in val:
            out.add("outline-removed", "high", path, line_of(text, idx), "outline-none without a focus-visible: style")


def rule_tiny_text(path, text, ext, ctx, out):
    for m in re.finditer(r"font-size\s*:\s*([\d.]+)(px|rem|em)\b", text):
        v, unit = float(m.group(1)), m.group(2)
        px = v if unit == "px" else v * 16
        if px < 12:
            out.add("tiny-text", "med", path, line_of(text, m.start()), f"font-size {m.group(1)}{unit} (< 12px)")
    for m in re.finditer(r"\btext-\[([\d.]+)(px|rem)\]", text):
        v = float(m.group(1)) * (16 if m.group(2) == "rem" else 1)
        if v < 12:
            out.add("tiny-text", "med", path, line_of(text, m.start()), f"{m.group(0)} (< 12px)")


def rule_motion_unsafe(path, text, ext, ctx, out):
    if "prefers-reduced-motion" in text or "motion-reduce:" in text or "motion-safe:" in text \
            or "useReducedMotion" in text or "reducedMotion" in text:
        return
    m = re.search(r"@keyframes|animation\s*:\s*(?!none)[\w-]", text)
    if m:
        out.add("motion-unsafe", "med", path, line_of(text, m.start()),
                "Animation with no prefers-reduced-motion guard in this file")
        return
    for val, idx in class_strings(text):
        if re.search(r"(^|\s)animate-(?!none)[\w-]+", val):
            out.add("motion-unsafe", "med", path, line_of(text, idx), "animate-* without motion-reduce:/motion-safe:")
            return


def rule_div_button(path, text, ext, ctx, out):
    if ext in STYLE_EXTS:
        return
    for name, attrs, idx in tags(text, ["div", "span", "li", "img", "section", "p"]):
        if re.search(r"\b(onClick|on:click|@click|v-on:click|onclick)\s*=", attrs):
            if re.search(r"role\s*=\s*[\"']button[\"']", attrs) and re.search(r"tabIndex|tabindex", attrs) \
                    and re.search(r"onKey|on:key|@key", attrs):
                continue
            out.add("div-button", "high", path, line_of(text, idx),
                    f"Click handler on <{name}>; use <button> or <a href>")


def rule_tabindex(path, text, ext, ctx, out):
    for m in re.finditer(r"tab[iI]ndex\s*=\s*[\"'{]?\s*([1-9]\d*)", text):
        out.add("tabindex-positive", "med", path, line_of(text, m.start()), f"tabindex={m.group(1)} breaks tab order")


def rule_placeholder_copy(path, text, ext, ctx, out):
    if ext in STYLE_EXTS:
        return
    for m in re.finditer(r"lorem ipsum|dolor sit amet|John Doe|Jane Doe|example@example\.com|\bTODO: copy\b", text, re.I):
        out.add("placeholder-copy", "med", path, line_of(text, m.start()), f"Placeholder content '{m.group(0)}'")


FILLER = re.compile(r"\b(seamless(ly)?|revolutioni[sz]e|unlock (the|your) (power|potential)|supercharge|elevate your|"
                    r"next[- ]generation|cutting[- ]edge|game[- ]chang(er|ing)|unleash|effortless(ly)?|"
                    r"take (it|your \w+) to the next level|in today's fast-paced)\b", re.I)


def rule_filler_copy(path, text, ext, ctx, out):
    if ext in STYLE_EXTS:
        return
    for m in FILLER.finditer(text):
        out.add("filler-copy", "low", path, line_of(text, m.start()), f"Generic marketing phrase '{m.group(0)}'")


def rule_side_stripe(path, text, ext, ctx, out):
    for m in re.finditer(r"border-left\s*:\s*([3-9]|1\d)px\s+solid", text):
        out.add("side-stripe", "low", path, line_of(text, m.start()), "Thick coloured left border: a common machine-made tell")
    for val, idx in class_strings(text):
        if re.search(r"(^|\s)border-l-(4|8)(\s|$)", val):
            out.add("side-stripe", "low", path, line_of(text, idx), "border-l-4 stripe: a common machine-made tell")


def rule_banned_custom(path, text, ext, ctx, out):
    for label, pattern in ctx["banned"]:
        for m in pattern.finditer(text):
            out.add("banned-custom", "high", path, line_of(text, m.start()), f"Banned by brief: {label}")


RULES = [rule_raw_color, rule_gradient_text, rule_ai_gradient, rule_emoji_ui, rule_transition_all,
         rule_important_spam, rule_z_chaos, rule_img_alt, rule_focus_missing, rule_tiny_text,
         rule_motion_unsafe, rule_div_button, rule_tabindex, rule_placeholder_copy, rule_filler_copy,
         rule_side_stripe, rule_banned_custom]

# ---------- driver ------------------------------------------------------------


class Findings:
    def __init__(self):
        self.items = []
        self._seen = set()

    def add(self, rule, sev, path, line, msg):
        key = (rule, path, line, msg)
        if key in self._seen:
            return
        self._seen.add(key)
        self.items.append({"rule": rule, "severity": sev, "file": path, "line": line, "message": msg})


def load_banned(brief_path):
    """Read the Banned block of BRIEF.md. Only entries with a `literal` in backticks
    or 'regex: <pattern>' are checkable by script; the rest are left to the auditor."""
    out = []
    if not brief_path or not os.path.exists(brief_path):
        return out
    with open(brief_path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    m = re.search(r"^##\s*Banned\s*$(.*?)(?=^##\s|\Z)", text, flags=re.M | re.S)
    if not m:
        return out
    for line in m.group(1).splitlines():
        line = line.strip().lstrip("-* ").strip()
        if not line:
            continue
        rx = re.search(r"regex:\s*(.+)$", line)
        if rx:
            try:
                out.append((line[:60], re.compile(rx.group(1).strip())))
            except re.error:
                pass
            continue
        for lit in re.findall(r"`([^`]+)`", line):
            out.append((line[:60], re.compile(re.escape(lit))))
    return out


def iter_files(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
                for f in files:
                    if os.path.splitext(f)[1].lower() in EXTS:
                        yield os.path.join(root, f)
        elif os.path.isfile(p) and os.path.splitext(p)[1].lower() in EXTS:
            yield p


def scan(paths, tokens=(), brief=None):
    token_abs = {os.path.abspath(t) for t in tokens}
    ctx_base = {"banned": load_banned(brief)}
    out = Findings()
    for path in iter_files(paths):
        ext = os.path.splitext(path)[1].lower()
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                raw = fh.read()
        except OSError:
            continue
        if len(raw) > 2_000_000 or path.endswith(".min.css") or path.endswith(".min.js"):
            continue
        text = strip_comments(raw, ext)
        ctx = dict(ctx_base)
        ctx["is_token_file"] = (os.path.abspath(path) in token_abs
                                or bool(TOKEN_NAME_HINT.search(os.path.basename(path)))
                                or bool(CONFIG_NAME.search(os.path.basename(path))))
        for rule in RULES:
            rule(path, text, ext, ctx, out)
    items = group_repeats(out.items)
    items.sort(key=lambda f: (SEV_ORDER[f["severity"]], f["file"], f["line"]))
    return items


def group_repeats(items, rules=("raw-color", "filler-copy"), keep=3):
    """Collapse many hits of a noisy rule in one file into a single finding, to keep
    the report short for the model that reads it."""
    out, groups = [], {}
    for i in items:
        if i["rule"] in rules:
            groups.setdefault((i["rule"], i["file"]), []).append(i)
        else:
            out.append(i)
    for (rule, path), hits in groups.items():
        if len(hits) <= keep:
            out.extend(hits)
            continue
        lines = ", ".join(str(h["line"]) for h in hits[:12]) + (" ..." if len(hits) > 12 else "")
        sample = "; ".join(h["message"] for h in hits[:3])
        out.append({"rule": rule, "severity": hits[0]["severity"], "file": path, "line": hits[0]["line"],
                    "message": f"{len(hits)} occurrences (lines {lines}). e.g. {sample}"})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--tokens", nargs="*", default=[], help="token/theme files allowed to hold raw values")
    ap.add_argument("--brief", help="BRIEF.md with a ## Banned block")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    items = scan(a.paths, a.tokens, a.brief)
    counts = {s: sum(1 for i in items if i["severity"] == s) for s in ("high", "med", "low")}
    if a.json:
        print(json.dumps({"counts": counts, "findings": items}, indent=1))
    else:
        for i in items:
            print(f"{i['severity']:4} {i['rule']:17} {i['file']}:{i['line']}  {i['message']}")
        print(f"\n{counts['high']} high, {counts['med']} med, {counts['low']} low")
    return 1 if counts["high"] else 0


if __name__ == "__main__":
    sys.exit(main())
