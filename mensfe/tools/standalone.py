"""Builds self-contained, flat-named HTML files (fonts and images inlined, links rewritten)."""
import base64, hashlib, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "redesign"))
OUT = sys.argv[1]
CACHE = os.path.join(OUT, ".fontcache")
os.makedirs(CACHE, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"

DIRS = {"a": "A-Harbour", "b": "B-Clear", "c": "C-Stories", "d": "D-Forum-Dark", "d-light": "D-Forum-Light"}
PAGES = {"home": "1-Home", "boards": "2-Boards", "board": "2-Board", "topic": "3-Topic", "article": "4-Information-Page"}

def name(d, page):
    return f"Mensfe-{DIRS[d]}-{PAGES[page]}.html"

def fetch(url):
    f = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest())
    if not os.path.exists(f):
        with open(f, "wb") as fh:
            fh.write(subprocess.check_output(["curl", "-sSfL", "--compressed", "-A", UA, url]))
    return open(f, "rb").read()

def inline_fonts(html):
    def repl(m):
        url = m.group(1).replace("&amp;", "&")
        css = fetch(url).decode()
        # keep latin subsets only
        blocks = re.findall(r"/\* ([\w-]+) \*/\s*(@font-face\s*{[^}]*})", css)
        keep = [b for s, b in blocks if s in ("latin", "latin-ext")] or re.findall(r"@font-face\s*{[^}]*}", css)
        out = []
        for b in keep:
            b = re.sub(r"url\((https://fonts\.gstatic\.com/[^)]+)\)",
                       lambda u: "url(data:font/woff2;base64," + base64.b64encode(fetch(u.group(1))).decode() + ")", b)
            out.append(b)
        return "<style>\n" + "\n".join(out) + "\n</style>"
    html = re.sub(r'<link[^>]+href="(https://fonts\.googleapis\.com/css2[^"]+)"[^>]*>', repl, html)
    return re.sub(r'<link[^>]+rel="preconnect"[^>]*>\s*', "", html)

def rewrite_links(html, d):
    def repl(m):
        attr, target = m.group(1), m.group(2)
        mm = re.fullmatch(r"(?:\.\./)?(?:(a|b|c|d|d-light)/)?(home|boards|board|topic|article)\.html(#.*)?", target)
        if not mm:
            return m.group(0)
        dd = mm.group(1) or d
        return f'{attr}="{name(dd, mm.group(2))}{mm.group(3) or ""}"'
    return re.sub(r'(href)="([^"]+)"', repl, html)

def inline_images(html):
    return re.sub(r'src="(previews/[^"]+\.jpg)"',
                  lambda m: 'src="data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(ROOT, m.group(1)), "rb").read()).decode() + '"', html)

made = []
for d in DIRS:
    for f in sorted(os.listdir(os.path.join(ROOT, d))):
        page = f[:-5]
        html = open(os.path.join(ROOT, d, f), encoding="utf-8").read()
        html = rewrite_links(inline_fonts(html), d)
        open(os.path.join(OUT, name(d, page)), "w", encoding="utf-8").write(html)
        made.append(name(d, page))
idx = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
idx = re.sub(r'href="(a|b|c|d|d-light)/(\w+)\.html"', lambda m: f'href="{name(m.group(1), m.group(2))}"', idx)
idx = inline_images(inline_fonts(idx))
open(os.path.join(OUT, "Mensfe-0-Overview-Choose-a-Direction.html"), "w", encoding="utf-8").write(idx)
print("\n".join(["Mensfe-0-Overview-Choose-a-Direction.html"] + made))
