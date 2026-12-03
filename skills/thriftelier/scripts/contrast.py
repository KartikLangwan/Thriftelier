#!/usr/bin/env python3
"""contrast.py - WCAG contrast check for colour tokens.

Usage:
  python contrast.py <tokens file> [more files] [--json]

Reads CSS custom properties (also inside @theme, :root, [data-theme=...] and
prefers-color-scheme blocks) or simple JS/JSON `name: '#hex'` pairs, resolves
var() references, and checks text-like tokens against background-like tokens.
Exits 1 if any required pair fails. Standard library only.
"""
import argparse
import colorsys
import json
import re
import sys

TEXT_HINT = re.compile(r"(^|[-_])(text|fg|foreground|ink|heading|body|label|on|contrast|link)([-_]|$)", re.I)
BG_HINT = re.compile(r"(^|[-_])(bg|background|surface|canvas|paper|page|base|card|panel)([-_]|$)", re.I)
MUTED_HINT = re.compile(r"(muted|subtle|secondary|tertiary|faint|dim|placeholder|disabled)", re.I)
FOCUS_HINT = re.compile(r"(^|[-_])(focus|ring|outline)([-_]|$)", re.I)

NAMED = {"white": "#ffffff", "black": "#000000", "transparent": None}


def parse_color(v):
    v = v.strip().lower()
    if v in NAMED:
        return hex_rgb(NAMED[v]) if NAMED[v] else None
    m = re.fullmatch(r"#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", v)
    if m:
        return hex_rgb(v)
    m = re.fullmatch(r"rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)", v)
    if m:
        if m.group(4) and _alpha(m.group(4)) < 1:
            return None  # translucent: depends on what is under it
        return tuple(float(m.group(i)) / 255 for i in (1, 2, 3))
    m = re.fullmatch(r"hsla?\(\s*([\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%(?:\s*[,/]\s*([\d.]+%?))?\s*\)", v)
    if m:
        if m.group(4) and _alpha(m.group(4)) < 1:
            return None
        h, s, l = float(m.group(1)) / 360, float(m.group(2)) / 100, float(m.group(3)) / 100
        return colorsys.hls_to_rgb(h, l, s)
    m = re.fullmatch(r"oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+)(?:deg)?(?:\s*/\s*([\d.]+%?))?\s*\)", v)
    if m:
        if m.group(5) and _alpha(m.group(5)) < 1:
            return None
        L = float(m.group(1)) / (100 if m.group(2) else 1)
        return oklch_to_srgb(L, float(m.group(3)), float(m.group(4)))
    return None


def _alpha(a):
    return float(a[:-1]) / 100 if a.endswith("%") else float(a)


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def oklch_to_srgb(L, C, H):
    import math
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    lin = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
           -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)

    def enc(x):
        x = min(max(x, 0.0), 1.0)
        return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    return tuple(enc(x) for x in lin)


def luminance(rgb):
    def ch(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def scope_name(selector):
    s = selector.lower()
    if "dark" in s:
        return "dark"
    if "light" in s or ":root" in s or "@theme" in s or s.strip() in ("html", "body", ""):
        return "base"
    return None  # component-level scope: ignore


def parse_scopes(text):
    """Return {'base': {name: value}, 'dark': {...}} from CSS custom properties."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    scopes = {"base": {}, "dark": {}}
    # flatten media blocks: remember a media prefix for nested rules
    stack = []
    for m in re.finditer(r"([^{};]*)\{|\}|(--[\w-]+)\s*:\s*([^;{}]+);?", text):
        if m.group(0) == "}":
            if stack:
                stack.pop()
            continue
        if m.group(0).endswith("{"):
            stack.append(m.group(1).strip())
            continue
        name, value = m.group(2), m.group(3).strip()
        ctx = " ".join(stack) if stack else ":root"
        sc = scope_name(ctx)
        if sc:
            scopes[sc][name] = value
    # JS/JSON style tokens: key: '#hex'
    if not scopes["base"]:
        for m in re.finditer(r"[\"']?([\w-]+)[\"']?\s*:\s*[\"']((?:#|rgb|hsl|oklch)[^\"']+)[\"']", text):
            scopes["base"]["--" + m.group(1)] = m.group(2)
    return scopes


def resolve(vars_, name, depth=0):
    v = vars_.get(name)
    if v is None or depth > 10:
        return None
    m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,\s*(.+))?\)", v.strip())
    if m:
        r = resolve(vars_, m.group(1), depth + 1)
        return r if r is not None else (parse_color(m.group(2)) if m.group(2) else None)
    return parse_color(v)


def check(scopes):
    results = []
    for scope in ("base", "dark"):
        vars_ = dict(scopes["base"])
        if scope == "dark":
            if not scopes["dark"]:
                continue
            vars_.update(scopes["dark"])
        colors = {n: resolve(vars_, n) for n in vars_}
        colors = {n: c for n, c in colors.items() if c is not None}
        texts = [n for n in colors if TEXT_HINT.search(n.lstrip("-")) and not BG_HINT.search(n.lstrip("-").replace("on-", ""))]
        bgs = [n for n in colors if BG_HINT.search(n.lstrip("-")) and not TEXT_HINT.search(n.lstrip("-"))]
        pairs = []
        for t in texts:
            base = t.lstrip("-")
            # on-X / X-contrast pairs with X
            target = None
            if re.search(r"[-_]contrast$", base):
                target = "--" + re.sub(r"[-_]contrast$", "", base)
            elif re.search(r"(^|[-_])on[-_]", base):
                target = "--" + re.sub(r"(^|[-_])on[-_]", r"\1", base)
                target = re.sub(r"[-_](muted|subtle|secondary|faint|dim)$", "", target)
            if target:
                word = target.lstrip("-").split("-")[-1]
                matches = [c for c in (target, target + "-bg", target + "-background", target + "-surface") if c in colors]
                matches += [b for b in bgs if re.search(rf"(^|[-_]){re.escape(word)}([-_]|$)", b.lstrip("-")) and b not in matches]
                if matches:
                    pairs.extend((t, m) for m in matches)
                    continue
            for b in bgs:
                pairs.append((t, b))
        for f in [n for n in colors if FOCUS_HINT.search(n.lstrip("-"))]:
            for b in bgs:
                pairs.append((f, b))
        for fg, bg in pairs:
            r = ratio(colors[fg], colors[bg])
            is_focus = bool(FOCUS_HINT.search(fg.lstrip("-")))
            need = 3.0 if is_focus else 4.5
            results.append({"scope": scope, "fg": fg, "bg": bg, "ratio": round(r, 2), "need": need,
                            "pass": r >= need, "kind": "focus/ui" if is_focus else "text"})
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    merged = {"base": {}, "dark": {}}
    for f in a.files:
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                sc = parse_scopes(fh.read())
        except OSError as e:
            print(f"cannot read {f}: {e}", file=sys.stderr)
            return 2
        merged["base"].update(sc["base"])
        merged["dark"].update(sc["dark"])
    res = check(merged)
    fails = [r for r in res if not r["pass"]]
    if a.json:
        print(json.dumps({"checked": len(res), "failed": len(fails), "pairs": res}, indent=1))
    else:
        for r in sorted(res, key=lambda r: (r["pass"], r["ratio"])):
            mark = "ok  " if r["pass"] else "FAIL"
            print(f"{mark} {r['scope']:4} {r['fg']} on {r['bg']}: {r['ratio']}:1 (need {r['need']})")
        print(f"\n{len(res)} pairs checked, {len(fails)} failing")
        if not res:
            print("No text/background token pairs found. Name tokens by role (e.g. --color-text, --color-bg).")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
