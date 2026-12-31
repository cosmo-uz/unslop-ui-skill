import json
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/unslop-ui/scripts/slopscan.py"
sys.path.insert(0, str(SCRIPT.parent))
import slopscan  # noqa: E402


def rules(text, ext=".tsx"):
    return {rule for rule, _ in slopscan.scan_text(text, ext)}


def scan_files(files):
    with tempfile.TemporaryDirectory() as folder:
        for name, text in files.items():
            path = pathlib.Path(folder, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return slopscan.scan([folder])


# Each rule: something it must catch, and something close that it must leave alone.
CASES = {
    "invented-proof": ("<p>Trusted by</p><b>10,000+</b> happy users", "<p>Open 10 to 8, 3 rooms</p>"),
    "buzzwords": ("<p>Supercharge your day</p>", "<p>Charge your phone at the desk</p>"),
    "not-just": ("<p>It's not just a bag</p>", "<p>Not included: shoes</p>"),
    "generic-cta": ("<a>Get started →</a>", "<a>Book a seat</a>"),
    "lorem": ("<p>Lorem ipsum dolor</p>", "<p>Wash and fold</p>"),
    "icon-tile": ('<div className="w-12 h-12 rounded-xl bg-blue-100"/>', '<img className="w-12 h-12 rounded-full"/>'),
    "three-up": ('<div className="grid md:grid-cols-3"/>', '<div className="grid md:grid-cols-2"/>'),
    "hero-pill": ('<span className="rounded-full px-3">New</span><h1>Hi</h1>',
                  '<nav><a className="rounded-full px-3">Log in</a></nav><h1>Hi</h1>'),
    "all-centred": ('<p className="text-center"/>', '<p className="text-left"/>'),
    "side-stripe": ('<div className="border-l-4 border-blue-500"/>', '<div className="border-l border-gray-200"/>'),
    "purple-gradient": ('<div className="bg-gradient-to-r from-indigo-500 to-pink-500"/>',
                        '<div className="bg-gradient-to-r from-amber-500 to-red-500"/>'),
    "indigo-default": ('<b className="text-indigo-600"/>', '<b className="text-teal-600"/>'),
    "gradient-text": ('<b className="bg-clip-text"/>', '<b className="bg-clip-padding"/>'),
    "glow-blob": ('<i className="blur-3xl"/>', '<i className="backdrop-blur-3xl"/>'),
    "glass": ('<i className="backdrop-blur-md"/>', '<i className="blur-sm"/>'),
    "default-font": ('import { Inter } from "next/font/google"', 'import { Interval } from "luxon"'),
    "micro-label": ('<p className="uppercase tracking-widest"/>', '<p className="uppercase"/>'),
    "accent-word": ("<h1>Laundry, <em>done</em></h1>", "<h1>Laundry</h1><p><em>Done</em></p>"),
    "tiny-text": ('<p className="text-[10px]"/>', '<p className="text-[14px]"/>'),
    "emoji-icon": ("<div>🚀</div>", "<p>Thanks 🎉 everyone</p>"),
    "sparkle": ("<Sparkles />", "<Star />"),
    "fake-window": ('<i className="bg-red-500"/><i className="bg-yellow-500"/><i className="bg-green-500"/>',
                    '<i className="bg-red-500"/><i className="bg-green-500"/>'),
    "big-radius": ('<i className="rounded-2xl"/>', '<i className="rounded-md"/>'),
    "hover-lift": ('<i className="hover:-translate-y-1"/>', '<i className="hover:underline"/>'),
    "scroll-reveal": ("<motion.div whileInView={{ opacity: 1 }}/>", "<motion.div layout/>"),
    "pulse-dot": ('<i className="rounded-full animate-ping"/>', '<i className="animate-pulse h-4 bg-gray-200"/>'),
    "transition-all": ('<i className="transition-all"/>', '<i className="transition-colors"/>'),
    "dead-link": ('<a href="#">About</a>', '<a href="#price">Price</a>'),
    "no-focus": ('<input className="outline-none"/>', '<input className="outline-none focus:ring-2"/>'),
}

CSS_CASES = {
    "purple-gradient": ("a{background:linear-gradient(90deg, #6366f1, rgba(0,0,0,.1))}",
                        "a{background:linear-gradient(90deg, #f59e0b, #ef4444)}"),
    "gradient-text": ("a{-webkit-background-clip: text}", "a{background-clip: padding-box}"),
    "glow-blob": ("a{filter: blur(110px)}", "a{filter: blur(4px)}"),
    "glass": ("a{backdrop-filter: blur(12px)}", "a{filter: none}"),
    "side-stripe": ("a{border-left: 4px solid red}", "a{border-left: 1px solid red}"),
    "micro-label": ("a{text-transform: uppercase; letter-spacing: .15em}", "a{text-transform: uppercase}"),
    "three-up": ("a{grid-template-columns: repeat(3, 1fr)}", "a{grid-template-columns: 2fr 1fr}"),
    "all-centred": ("a{text-align: center}", "a{text-align: left}"),
    "tiny-text": ("a{font-size: 0.7rem}", "a{font-size: 0.75rem}"),
    "big-radius": ("a{border-radius: 20px}", "a{border-radius: 6px}"),
    "transition-all": ("a{transition: all .3s}", "a{transition: color .1s}"),
    "hover-lift": ("a:hover{transform: translateY(-4px)}", "a:active{transform: translateY(1px)}"),
    "no-focus": ("a:focus{outline: none}", "a:focus{outline: none; box-shadow: 0 0 0 2px}"),
    "default-font": ("a{font-family: 'Inter', sans-serif}", "a{font-family: system-ui}"),
    "cream-editorial": ("a{background:#faf5eb;color:#c2552d;font-family:Georgia,serif}",
                        "a{background:#faf5eb;color:#c2552d;font-family:Arial,sans-serif}"),
}


class Rules(unittest.TestCase):
    def test_markup(self):
        for rule, (bad, good) in CASES.items():
            with self.subTest(rule):
                self.assertIn(rule, rules(bad))
                self.assertNotIn(rule, rules(good))

    def test_css(self):
        for rule, (bad, good) in CSS_CASES.items():
            with self.subTest(rule):
                self.assertIn(rule, rules(bad, ".css"))
                self.assertNotIn(rule, rules(good, ".css"))

    def test_every_rule_has_a_case_and_is_documented(self):
        self.assertEqual(set(slopscan.RULES), set(CASES) | set(CSS_CASES))
        tells = (ROOT / "skills/unslop-ui/references/tells.md").read_text(encoding="utf-8")
        for rule in slopscan.RULES:
            with self.subTest(rule):
                self.assertIn(f"`{rule}`", tells)

    def test_cn_reads_every_string(self):
        self.assertIn("gradient-text", rules('<b className={cn("a", on && "bg-clip-text")}/>'))

    def test_rating_stars_are_not_emoji(self):
        self.assertNotIn("emoji-icon", rules("<span>★</span>"))

    def test_style_tag_and_comments(self):
        self.assertIn("glow-blob", rules("<style>a{filter: blur(90px)}</style>", ".html"))
        self.assertEqual(set(), rules("<!-- Lorem ipsum --><p>Hi</p>", ".html"))


class Scan(unittest.TestCase):
    def test_line_numbers(self):
        result = scan_files({"a.html": "<!-- one\ntwo -->\n<p>\nLorem ipsum</p>"})
        self.assertEqual(4, result["tells"][0]["places"][0]["line"])

    def test_slop_ok_keeps_only_the_named_rule(self):
        text = '<!-- slop-ok: dead-link -->\n<a href="#">Lorem ipsum</a>'
        self.assertEqual(["lorem"], [t["rule"] for t in scan_files({"a.html": text})["tells"]])

    def test_threshold_and_ignored_folders(self):
        label = '<p class="uppercase tracking-wide">A</p>\n'
        self.assertEqual([], scan_files({"a.html": label * 2})["tells"])
        self.assertEqual(1, scan_files({"a.html": label * 3})["strong"])
        self.assertEqual(0, scan_files({"node_modules/a.html": label * 3})["files"])

    def test_large_inline_data_is_fast(self):
        data = "a{background:url(data:image/png;base64," + "A" * 900_000 + ")}"
        start = time.perf_counter()
        for ext in (".css", ".tsx"):
            slopscan.scan_text(data, ext)
        slopscan.scan_text(f"<style>{data}</style>", ".html")
        self.assertLess(time.perf_counter() - start, 10)


class CommandLine(unittest.TestCase):
    def run_it(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8")

    def test_examples(self):
        before = self.run_it(ROOT / "examples/before.html", "--json", "--fail-on", 3)
        self.assertEqual(1, before.returncode)
        self.assertGreaterEqual(json.loads(before.stdout)["strong"], 8)
        after = self.run_it(ROOT / "examples/after.html", "--json", "--fail-on", 1)
        self.assertEqual(0, after.returncode, after.stdout)

    def test_contrast(self):
        self.assertIn("21.00:1", self.run_it("contrast", "#000", "#ffffff").stdout)
        self.assertIn("fails", self.run_it("contrast", "#bbb", "#fff").stdout)
        self.assertEqual(2, self.run_it("contrast", "red", "#fff").returncode)

    def test_missing_path(self):
        self.assertEqual(2, self.run_it("no/such/folder").returncode)


if __name__ == "__main__":
    unittest.main()
