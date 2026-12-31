#!/usr/bin/env python3
"""Find the visual and verbal habits that make a UI look machine-generated.

  slopscan.py PATH [PATH ...]      list tells with file and line
  slopscan.py PATH --json          the same, for other tools
  slopscan.py PATH --fail-on 3     exit 1 at 3 or more different strong tells
  slopscan.py contrast FG BG       WCAG contrast ratio of two hex colours

To keep a hit on purpose, put "slop-ok: rule-id" in a comment on the same line
or the line above. Reads files only: changes nothing, sends nothing.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import os
import re
import sys
from bisect import bisect_right
from collections import defaultdict

MARKUP = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}
STYLES = {".css", ".scss", ".less"}
SCRIPTS = {".js", ".ts", ".mjs"}
SKIP_DIRS = {"node_modules", "dist", "build", "out", "vendor", "coverage", "venv",
             "__pycache__", "target", "Pods"}
MAX_BYTES = 1_000_000

# id: (strength, hits needed before it is reported, what to do)
RULES = {
    "invented-proof":  ("strong", 1, "Check this is real. If not, remove it; don't invent another."),
    "buzzwords":       ("strong", 2, "Say what the product does, in its users' words."),
    "not-just":        ("weak", 1, "Drop the contrast; state the second half concretely."),
    "generic-cta":     ("weak", 2, "Name the action the button performs."),
    "lorem":           ("strong", 1, "Use realistic content at realistic length."),
    "icon-tile":       ("strong", 2, "Drop the tinted icon squares; lead with the strongest point."),
    "three-up":        ("weak", 2, "Equal columns say everything matters equally. Does it?"),
    "hero-pill":       ("strong", 1, "Remove the badge above the headline unless it is linked news."),
    "all-centred":     ("weak", 6, "Align text left; centre only short, isolated moments."),
    "side-stripe":     ("strong", 1, "Remove the coloured stripe unless it encodes a status."),
    "purple-gradient": ("strong", 1, "Take colour from the product, unless this is the brand."),
    "indigo-default":  ("weak", 6, "Framework demo colour. Is it anyone's choice?"),
    "gradient-text":   ("strong", 1, "Use solid ink; emphasise with size or weight."),
    "glow-blob":       ("strong", 1, "Remove it, or show the product there."),
    "default-font":    ("weak", 1, "Choose the face for this content, or use the system font."),
    "micro-label":     ("strong", 3, "Delete the small caps labels; the headings do that job."),
    "accent-word":     ("strong", 1, "Write a headline that needs no styled word."),
    "tiny-text":       ("weak", 1, "Under 12px is hard to read on a phone."),
    "emoji-icon":      ("strong", 1, "Use one icon set, or no icon."),
    "sparkle":         ("strong", 1, "Say what the feature does instead of implying AI."),
    "glass":           ("weak", 2, "Blur only where content really passes underneath."),
    "fake-window":     ("strong", 1, "Show the real interface, cropped to what matters."),
    "big-radius":      ("weak", 8, "Tie radius to role and size."),
    "hover-lift":      ("strong", 2, "Only move things that do something when clicked."),
    "scroll-reveal":   ("strong", 3, "Let content be there without an entrance."),
    "pulse-dot":       ("weak", 1, "Keep only if something is live."),
    "transition-all":  ("weak", 3, "List the properties that should animate."),
    "cream-editorial": ("weak", 1, "Cream, serif and terracotta is a default too. Did the subject lead here?"),
    "dead-link":       ("strong", 1, "Link it or remove it."),
    "no-focus":        ("strong", 1, "Style :focus-visible; keyboard users need it."),
}

EMOJI = "[\U0001F300-\U0001FAFF\u2600-\u2604\u2607-\u26FF\u2705\u2728\u2764\u26A1]\ufe0f?"
HUED = "indigo|violet|purple|fuchsia"
I = re.I

# Searched in the whole file. (rule, pattern, file types)
UI = MARKUP | STYLES
TEXT_PATTERNS = [
    ("invented-proof", re.compile(
        r"\b\d[\d,.]*\s?[KM]?\+\s*(?:<[^>]*>\s*){0,3}(?:\w+\s){0,2}?(?:users|customers|teams|companies|developers|"
        r"creators|businesses|professionals|freelancers|founders|downloads)\b"
        r"|\b(?:trusted|loved) by\b|\b99\.9+\s?%|\b(?:Sarah Chen|John Doe|Jane (?:Doe|Smith)|Acme)\b", I), MARKUP),
    ("buzzwords", re.compile(
        r"\b(?:elevate your|supercharge[ds]?|unleash|seamless(?:ly)?|effortless(?:ly)?|revolutioni[sz]\w+|"
        r"game[- ]chang\w+|cutting[- ]edge|next[- ]gen(?:eration)?|world[- ]class|unlock (?:the|your)|"
        r"empower(?:s|ing)?|to the next level|blazing(?:ly)?[- ]fast)\b", I), MARKUP),
    ("not-just", re.compile(r"\b(?:not just|isn['’]t just|more than just|not another)\b", I), MARKUP),
    ("generic-cta", re.compile(
        r">\s*(?:get started(?: (?:now|free|today|for free))?|learn more|start (?:your )?free trial)\s*(?:[→›]\s*)?<", I), MARKUP),
    ("lorem", re.compile(r"\blorem ipsum\b", I), MARKUP),
    ("sparkle", re.compile(r"<Sparkles?\b|\u2728"), MARKUP),
    ("emoji-icon", re.compile(rf">\s*{EMOJI}\s*<|<(?:h[1-6]|button)\b[^>]*>\s*{EMOJI}"), MARKUP),
    ("accent-word", re.compile(
        r"<h1\b[^>]*>(?:(?!</h1>).){0,400}?<(?:(?:em|i)\b|span\b[^>]*\b(?:italic|accent|highlight)\b)",
        I | re.S), MARKUP),
    ("dead-link", re.compile(r"""\bhref=(?:"#"|'#'|\{["']#["']\})"""), MARKUP),
    ("scroll-reveal", re.compile(r"\bwhileInView\b|\bdata-aos=|\binitial=\{\{\s*opacity:\s*0"), MARKUP),
    ("default-font", re.compile(
        r"font-family:\s*[\"']?(?:Inter|Geist|Space Grotesk|Poppins|Instrument Serif)\b"
        r"|--font[\w-]*:\s*[\"']?(?:Inter|Geist|Space Grotesk|Poppins|Instrument Serif)\b"
        r"|import\s*\{[^}]*\b(?:Inter|Geist|Space_Grotesk|Poppins|Instrument_Serif)\b[^}]*\}\s*from\s*[\"'](?:next/font|geist)",
        I), UI | SCRIPTS),
]

# Searched inside each class attribute.
CLASS_PATTERNS = [
    ("purple-gradient", re.compile(rf"\b(?:from|via|to)-(?:{HUED})-\d{{2,3}}")),
    ("indigo-default", re.compile(rf"\b(?:bg|text|border|ring)-(?:{HUED})-\d{{2,3}}")),
    ("gradient-text", re.compile(r"\bbg-clip-text\b")),
    ("glow-blob", re.compile(r"(?<!backdrop-)\bblur-(?:2xl|3xl|\[\d{2,}px\])")),
    ("glass", re.compile(r"\bbackdrop-blur\b")),
    ("side-stripe", re.compile(r"\bborder-l-(?:[248]|\[\d+px\])(?=.*\bborder-(?:l-)?[a-z]+-\d{2,3})|\bborder-(?:l-)?[a-z]+-\d{2,3}\b.*\bborder-l-(?:[248]|\[\d+px\])", re.S)),
    ("micro-label", re.compile(r"\buppercase\b(?=.*\btracking-(?:wide|\[))|\btracking-(?:wide\w*|\[[^\]]+\]).*\buppercase\b", re.S)),
    ("three-up", re.compile(r"\b(?:md:|lg:|sm:)?grid-cols-3\b")),
    ("all-centred", re.compile(r"\btext-center\b")),
    ("tiny-text", re.compile(r"\btext-\[(?:[6-9]|1[01])(?:\.\d+)?px\]")),
    ("big-radius", re.compile(r"\brounded-(?:2xl|3xl)\b")),
    ("hover-lift", re.compile(r"\bhover:(?:scale-1\d\d|scale-\[1\.|-translate-y-)")),
    ("pulse-dot", re.compile(r"\banimate-(?:pulse|ping)\b(?=.*\brounded-full\b)|\brounded-full\b.*\banimate-(?:pulse|ping)\b", re.S)),
    ("transition-all", re.compile(r"\btransition-all\b")),
]
CLASS_ATTR = re.compile(r"""\bclass(?:Name)?\s*=\s*(?:\{\s*(?:cn|clsx|twMerge)\(([^)]*)\)|\{?\s*(["'`])(.*?)\2)""", re.S)
TILE_SIZE = re.compile(r"\b(?:w|size)-(?:8|9|10|11|12|14|16)\b")
TILE_ROUND = re.compile(r"\brounded-(?:md|lg|xl|2xl|full)\b")
TILE_TINT = re.compile(r"\bbg-[a-z]+-(?:50|100|200|\d{3}/\d+)\b|\bbg-primary/\d+\b|\bbg-gradient-to-")
CSS_BODY = re.compile(r"\{([^{}]*)\}")
GRADIENT = re.compile(r"(?:linear|radial|conic)-gradient\((?:[^()]|\([^()]*\))*\)", I)
HEX = re.compile(r"#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3})\b", I)
COMMENT_HTML = re.compile(r"<!--.*?-->", re.S)
COMMENT_BLOCK = re.compile(r"/\*.*?\*/", re.S)
STYLE_TAG = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S | I)
DOTS = re.compile(r"(?:bg-red-\d{3}|#ff5f5[67]).{0,300}?(?:bg-(?:yellow|amber)-\d{3}|#(?:ffbd2e|febc2e|ffbd2f)).{0,300}?(?:bg-(?:green|emerald)-\d{3}|#(?:27c93f|28c840|28ca42))", re.S | I)
SLOP_OK = re.compile(r"slop-ok(?::\s*([\w-]+(?:\s*,\s*[\w-]+)*))?")


def rgb(value: str) -> tuple[float, float, float]:
    digits = value.lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{3}|[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?", digits):
        raise ValueError(f"not a hex colour: {value}")
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return tuple(int(digits[i:i + 2], 16) / 255 for i in (0, 2, 4))


def contrast(fg: str, bg: str) -> float:
    def luminance(value):
        r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb(value))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def hls(value: str) -> tuple[float, float, float]:
    h, l, s = colorsys.rgb_to_hls(*rgb(value))
    return h * 360, l, s


def is_purple(value: str) -> bool:
    h, l, s = hls(value)
    return 236 <= h <= 300 and s > 0.35 and 0.25 < l < 0.9


def blank(match: re.Match) -> str:
    """Hide a comment but keep every offset and line number."""
    return re.sub(r"[^\n]", " ", match.group())


def class_names(match: re.Match) -> str:
    """The classes in one attribute, including every string inside cn(...)."""
    if match.group(1) is not None:
        return " ".join(re.findall(r"""["'`]([^"'`]*)["'`]""", match.group(1)))
    return match.group(3)


def css_hits(css: str):
    """Yield (rule, offset) for plain CSS."""
    for m in GRADIENT.finditer(css):
        if any(is_purple(c) for c in HEX.findall(m.group())):
            yield "purple-gradient", m.start()
    focus_styled = ":focus-visible" in css
    for m in CSS_BODY.finditer(css):
        body = m.group(1)
        begin = max(css.rfind(c, 0, m.start()) for c in "{};") + 1
        selector = css[begin:m.start()]
        at = begin + len(selector) - len(selector.lstrip())

        def has(pattern):
            return re.search(pattern, body, I)

        if has(r"background-clip:\s*text"):
            yield "gradient-text", at
        if has(r"(?<!-)\bfilter:\s*blur\((?:[4-9]\d|\d{3,})px"):
            yield "glow-blob", at
        if has(r"(?<!-webkit-)\bbackdrop-filter:\s*blur"):
            yield "glass", at
        if has(r"border-left:\s*(?:[3-9]|1\d)px\s+solid"):
            yield "side-stripe", at
        if has(r"text-transform:\s*uppercase") and has(r"letter-spacing:\s*(?:0?\.\d|[1-9])"):
            yield "micro-label", at
        if has(r"text-align:\s*center"):
            yield "all-centred", at
        if has(r"grid-template-columns:\s*(?:repeat\(\s*3\s*,|1fr 1fr 1fr\s*(?:;|$))"):
            yield "three-up", at
        if has(r"font-size:\s*(?:(?:[6-9]|1[01])(?:\.\d+)?px|0?\.[3-6]\d*rem|0?\.7(?:[0-4]\d*)?rem)"):
            yield "tiny-text", at
        if has(r"border-radius:\s*(?:1[6-9]|[2-9]\d)px"):
            yield "big-radius", at
        if has(r"transition:\s*all\b"):
            yield "transition-all", at
        if ":hover" in selector and has(r"transform:[^;]*(?:translateY\(\s*-|scale\(\s*1\.)"):
            yield "hover-lift", at
        if has(r"outline:\s*(?:none|0)\b") and not focus_styled and not has(r"box-shadow:|border-color:"):
            yield "no-focus", at


def is_cream_editorial(text: str) -> bool:
    colours = [hls(c) for c in set(HEX.findall(text))]
    cream = any(25 <= h <= 62 and 0.9 < l < 0.985 and s > 0.2 for h, l, s in colours)
    rust = any(8 <= h <= 26 and 0.35 < l < 0.62 and 0.4 < s < 0.9 for h, l, s in colours)
    serif = re.search(r"(?<!sans-)\bserif\b|Playfair|Fraunces|Instrument Serif|Cormorant", text, I)
    return bool(cream and rust and serif)


def scan_text(text: str, ext: str) -> list[tuple[str, int]]:
    """Return (rule, offset) pairs for one file."""
    clean = COMMENT_HTML.sub(blank, text) if ext in MARKUP else text
    if ext in UI:
        clean = COMMENT_BLOCK.sub(blank, clean)
    hits = [(rule, m.start()) for rule, pattern, exts in TEXT_PATTERNS if ext in exts
            for m in pattern.finditer(clean)]

    if ext in MARKUP:
        for m in CLASS_ATTR.finditer(clean):
            classes, at = class_names(m), m.start()
            hits += [(rule, at) for rule, pattern in CLASS_PATTERNS if pattern.search(classes)]
            if TILE_SIZE.search(classes) and TILE_ROUND.search(classes) and TILE_TINT.search(classes):
                hits.append(("icon-tile", at))
            if re.search(r"(?<!focus:)\boutline-none\b|\bfocus:outline-none\b", classes) \
                    and not re.search(r"\bfocus(?:-visible|-within)?:(?!outline-none)", classes):
                hits.append(("no-focus", at))
        for m in DOTS.finditer(clean):
            hits.append(("fake-window", m.start()))
        for m in re.finditer(r"<h1\b", clean):
            start = max(0, m.start() - 700)
            before = clean[start:m.start()]
            # Navigation often holds rounded buttons; only look after it ends.
            nav_end = max((n.end() for n in re.finditer(r"</(?:nav|header)>", before, I)), default=0)
            pill = None
            for c in CLASS_ATTR.finditer(before, nav_end):
                names = class_names(c)
                rounded_label = "rounded-full" in names and re.search(r"\bpx-", names)
                if rounded_label or re.search(r"\b(?:[\w-]*badge|[\w-]*pill|eyebrow)\b", names, I):
                    pill = c
            if pill:
                hits.append(("hero-pill", start + pill.start()))
        for m in STYLE_TAG.finditer(clean):
            hits += [(rule, m.start(1) + at) for rule, at in css_hits(m.group(1))]
    elif ext in STYLES:
        hits += list(css_hits(clean))

    if ext in UI and is_cream_editorial(clean):
        hits.append(("cream-editorial", 0))
    return hits


def is_kept(rule: str, line: int, lines: list[str]) -> bool:
    for text in lines[max(0, line - 2):line]:
        m = SLOP_OK.search(text)
        if m and (not m.group(1) or rule in re.split(r"\s*,\s*", m.group(1))):
            return True
    return False


def find_files(paths: list[str]):
    for path in paths:
        if os.path.isfile(path):
            yield path
            continue
        for folder, dirs, names in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            for name in sorted(names):
                if os.path.splitext(name)[1].lower() in UI | SCRIPTS and ".min." not in name:
                    yield os.path.join(folder, name)


def scan(paths: list[str]) -> dict:
    found, skipped, count = defaultdict(list), [], 0
    for path in find_files(paths):
        ext = os.path.splitext(path)[1].lower()
        if ext not in UI | SCRIPTS or os.path.getsize(path) > MAX_BYTES:
            skipped.append(path)
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
        count += 1
        lines = text.split("\n")
        starts = [0]
        for line in lines:
            starts.append(starts[-1] + len(line) + 1)
        for rule, at in scan_text(text, ext):
            line = bisect_right(starts, at)
            if not is_kept(rule, line, lines):
                column = at - starts[line - 1]
                shown = lines[line - 1][column if column > 60 else 0:]
                found[rule].append({"file": path, "line": line, "text": " ".join(shown.split())[:100]})
    tells = []
    for rule, (strength, minimum, fix) in RULES.items():
        places = found.get(rule, [])
        if len(places) >= minimum:
            tells.append({"rule": rule, "strength": strength, "count": len(places),
                          "fix": fix, "places": places})
    tells.sort(key=lambda t: t["strength"] != "strong")
    return {"files": count, "skipped": skipped,
            "strong": sum(t["strength"] == "strong" for t in tells),
            "weak": sum(t["strength"] == "weak" for t in tells), "tells": tells}


def report(result: dict, limit: int) -> str:
    out = []
    for tell in result["tells"]:
        out.append(f"{tell['strength']:<6} {tell['rule']} ({tell['count']})  {tell['fix']}")
        for place in tell["places"][:limit]:
            out.append(f"         {place['file']}:{place['line']}  {place['text']}")
        if tell["count"] > limit:
            out.append(f"         and {tell['count'] - limit} more")
    for path in result["skipped"]:
        out.append(f"skipped {path} (too large or not a UI file)")
    out.append(f"\n{result['files']} files, {result['strong']} strong and {result['weak']} weak tells.")
    if result["files"] == 0:
        out.append("Nothing was scanned. Point this at HTML, CSS, JSX, TSX, Vue, Svelte or Astro files.")
    else:
        out.append("A hit is a question, not a verdict. Look at the rendered page too.")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    if argv and argv[0] == "contrast":
        if len(argv) != 3:
            print("usage: slopscan.py contrast FG BG", file=sys.stderr)
            return 2
        try:
            ratio = contrast(argv[1], argv[2])
        except ValueError as error:
            print(error, file=sys.stderr)
            return 2
        level = "passes for all text" if ratio >= 4.5 else "large text only" if ratio >= 3 else "fails"
        print(f"{int(ratio * 100) / 100:.2f}:1  {level}")
        return 0
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--limit", type=int, default=5, help="places shown per tell (default 5)")
    parser.add_argument("--fail-on", type=int, metavar="N", help="exit 1 at N or more strong tells")
    args = parser.parse_args(argv)
    missing = [p for p in args.paths if not os.path.exists(p)]
    if missing:
        print("not found: " + ", ".join(missing), file=sys.stderr)
        return 2
    result = scan(args.paths)
    print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else report(result, args.limit))
    return int(args.fail_on is not None and result["strong"] >= args.fail_on)


if __name__ == "__main__":
    sys.exit(main())
