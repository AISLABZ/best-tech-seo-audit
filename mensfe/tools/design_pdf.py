"""Builds designs-pdf/Mensfe-Design-Directions.html (A4, page-sized slices of each screen) for PDF export."""
import base64, glob, math, os, shutil, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOTS, PREV = os.path.join(ROOT, "screenshots"), os.path.join(ROOT, "redesign", "previews")
TILES = os.path.join(ROOT, "designs-pdf", ".tiles")
OUT = os.path.join(ROOT, "designs-pdf", "Mensfe-Design-Directions.html")

def tiles_for(path):
    """Even slices ~1400px tall; a short leftover is spread across the other slices."""
    h = int(subprocess.check_output(["identify", "-format", "%h", path]))
    n = max(1, math.ceil((h - 400) / 1400))
    th = math.ceil(h / n)
    stem = os.path.join(TILES, os.path.basename(path)[:-4])
    subprocess.check_call(["convert", path, "-crop", f"1000x{th}", "+repage", "-quality", "82", stem + "__%02d.jpg"])
    return sorted(glob.glob(stem + "__*.jpg"))

def img(p):
    return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()

DIRS = [
    ("A-Harbour", "A · Harbour", "Bold and branded website front: deep sea-teal from the current banner, sunset-gold calls to action, latest discussions on the first screen.", "a", ["1-Home", "2-Boards", "3-Topic", "4-Information-Page"]),
    ("B-Clear", "B · Clear", "Clean and clinical, like a modern health service crossed with a forum app: boards in a sidebar and a live topic feed on the homepage.", "b", ["1-Home", "2-Boards", "3-Topic", "4-Information-Page"]),
    ("C-Stories", "C · Stories", "Warm and editorial: serif headings, sand and forest green, leading with members' own stories.", "c", ["1-Home", "2-Boards", "3-Topic", "4-Information-Page"]),
    ("D-Forum-Dark", "D · Forum (dark)", "A true message board, modernised: the board index is the homepage, with category colours, an illustrated shoreline banner and classic posts with profile panels.", "d", ["1-Home", "2-Board", "3-Topic", "4-Information-Page"]),
    ("D-Forum-Light", "D · Forum (light)", "The same forum design in its daylight theme. Members can switch between dark and light.", "d-light", ["1-Home", "2-Board", "3-Topic", "4-Information-Page"]),
]
NAMES = {"1-Home": "Homepage", "2-Boards": "Board index", "2-Board": "Board (topic list)", "3-Topic": "Topic view", "4-Information-Page": "Information page"}
CSS = """@page{size:A4;margin:11mm}*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:10.5pt/1.5 Arial,Helvetica,sans-serif;color:#14232A}h1,h2{font-family:Georgia,serif;margin:0}
.pg{height:274mm;overflow:hidden;break-after:page;display:flex;flex-direction:column}.pg:last-child{break-after:auto}
.cover{background:#133F4A;color:#fff;padding:20mm;border-radius:4mm;justify-content:center}
.cover h1{font-size:34pt;color:#fff;margin:5mm 0}.cover p{color:#D3E3E6;font-size:13pt;max-width:150mm}.eb{font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:9pt;color:#F2C877}
.head{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid #14232A;padding-bottom:2mm;margin-bottom:4mm;flex-shrink:0}.head h2{font-size:16pt}.head span{font-size:9pt;color:#5C6970}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:4mm}.grid figure{margin:0;border:1px solid #DCE2E3;border-radius:2mm;overflow:hidden}
.grid img{display:block;width:100%;height:46mm;object-fit:cover;object-position:top}.grid figcaption{padding:2mm 3mm;font-size:8.6pt;line-height:1.35}.grid b{display:block;font-size:10pt}.rec{outline:2.5px solid #E8A93C}
.intro{display:flex;gap:6mm;align-items:flex-start}.intro .d{flex:1}.intro .d img{width:100%;display:block;border:1px solid #DCE2E3;border-radius:2mm}
.intro .m{width:52mm;flex-shrink:0;border:4px solid #14232A;border-radius:6mm;overflow:hidden}.intro .m img{width:100%;display:block}
.slice{flex:1;min-height:0;display:flex;align-items:flex-start;justify-content:center}.slice img{max-width:100%;max-height:100%;display:block;border:1px solid #DCE2E3}"""

shutil.rmtree(TILES, ignore_errors=True); os.makedirs(TILES)
h = ['<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title>Mensfe Design Directions</title><style>' + CSS + "</style></head><body>"]
h.append('<section class="pg cover"><p class="eb">Mensfe forum redesign · Design directions</p><h1>Four designs for the new Mensfe</h1><p>Each direction shows the homepage on desktop and mobile, the forum board page, a topic page and a medical information page. Direction D comes in dark and light themes.</p><p style="font-size:10pt;margin-top:8mm">Sample posts and usernames are illustrative; counts shown as [n] are placeholders.<br><br>Prepared for Mensfe · December 2026</p></section>')
h.append('<section class="pg"><div class="head"><h2>The four directions at a glance</h2><span>Recommended: D · Forum</span></div><div class="grid">')
for key, title, desc, d, _ in DIRS:
    cls = ' class="rec"' if d.startswith("d") else ""
    h.append(f'<figure{cls}><img src="{img(os.path.join(PREV, d + "-home-hero.jpg"))}" alt="{title}"><figcaption><b>{title}</b>{desc}</figcaption></figure>')
h.append("</div></section>")
for key, title, desc, d, pages in DIRS:
    h.append(f'<section class="pg"><div class="head"><h2>{title}</h2><span>Homepage on desktop and mobile</span></div><p style="margin:0 0 5mm">{desc}</p><div class="intro"><div class="d"><img src="{img(os.path.join(PREV, d + "-home-hero.jpg"))}" alt=""></div><div class="m"><img src="{img(os.path.join(PREV, d + "-home-mobile.jpg"))}" alt=""></div></div></section>')
    for pg in pages:
        tiles = tiles_for(os.path.join(SHOTS, f"Mensfe-{key}-{pg}.jpg"))
        for i, t in enumerate(tiles, 1):
            part = f" ({i} of {len(tiles)})" if len(tiles) > 1 else ""
            h.append(f'<section class="pg"><div class="head"><h2>{title}</h2><span>{NAMES[pg]}{part}</span></div><div class="slice"><img src="{img(t)}" alt="{title} {NAMES[pg]}{part}"></div></section>')
h.append("</body></html>")
open(OUT, "w", encoding="utf-8").write("".join(h))
shutil.rmtree(TILES, ignore_errors=True)
print(OUT)
