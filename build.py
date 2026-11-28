"""Build the Dino Coloring Pages gallery from the coloring-book project.

Usage: uv run --with pillow python build.py
Copies each captioned page as a print PNG plus a web JPG and a thumbnail,
and writes index.html. Sections and their source folders are listed below.
"""
import csv, glob, html, os, re, shutil
from PIL import Image

INSP = os.path.expanduser("~/coloring-book/inspiration")
DPI = 200                                  # print resolution of the Letter PDFs
LETTER = (int(8.5 * DPI), int(11 * DPI))   # portrait, in pixels
MARGIN = int(0.5 * DPI)


def letter_page(im):
    """Fit a page onto US Letter (orientation matched) with half-inch margins."""
    W, H = LETTER if im.height >= im.width else LETTER[::-1]
    scale = min((W - 2 * MARGIN) / im.width, (H - 2 * MARGIN) / im.height)
    fit = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    page = Image.new("L", (W, H), 255)
    page.paste(fit.convert("L"), ((W - fit.width) // 2, (H - fit.height) // 2))
    return page

SRC = os.path.expanduser("~/coloring-book/images")
HERE = os.path.dirname(os.path.abspath(__file__))
# Pages left out of the public site on purpose (a specific residence).
EXCLUDE = {"rita-atkinson"}
SECTIONS = [
    ("zoo", "San Diego Dino Zoo", "Dinosaurs living alongside the real residents of the San Diego Zoo.",
     ["sd-zoo-dinos"]),
    ("sd", "Dinosaurs of San Diego", "UC San Diego, La Jolla and around town, with dinosaurs who have always lived here.",
     ["ucsd-dinos", "sd-dinos"]),
    ("first", "First Sketches", "Where it started: a dinosaur surfing in La Jolla.",
     ["dino-surf-la-jolla-anime", "dino-surf-la-jolla-calm"]),
]


def slug_of(fn):
    s = re.sub(r"-captioned\.png$", "", fn)
    return re.sub(r"^\d{4}-\d{2}-\d{2}-(ucsd-dino-)?", "", s)


def title_of(path):
    # caption text lives only in the image; derive a readable title from the slug
    return path.replace("-", " ").title()


for d in ("print", "web", "thumb"):
    shutil.rmtree(os.path.join(HERE, d), ignore_errors=True)
    os.makedirs(os.path.join(HERE, d))

sections_html, nav, published = [], [], {}
total = 0
for sid, name, blurb, folders in SECTIONS:
    cards, section_pages = [], []
    for folder in folders:
        for fn in sorted(os.listdir(os.path.join(SRC, folder))):
            if not fn.endswith("-captioned.png"):
                continue
            slug = slug_of(fn)
            if slug in EXCLUDE:
                continue
            key = f"{sid}-{slug}"
            src = os.path.join(SRC, folder, fn)
            im = Image.open(src).convert("RGB")
            lp = letter_page(im)
            lp.save(os.path.join(HERE, "print", key + ".pdf"), resolution=DPI, quality=92)
            section_pages.append(lp)
            w = im.copy(); w.thumbnail((1600, 1600)); w.save(os.path.join(HERE, "web", key + ".jpg"), quality=85)
            t = im.copy(); t.thumbnail((640, 640)); t.save(os.path.join(HERE, "thumb", key + ".jpg"), quality=80)
            title = html.escape(title_of(slug))
            published[key] = title_of(slug)
            cards.append(
                f'<figure><a href="web/{key}.jpg" class="open" data-print="print/{key}.pdf" data-title="{title}">'
                f'<img src="thumb/{key}.jpg" width="{t.width}" height="{t.height}" loading="lazy" alt="{title} coloring page"></a>'
                f'<figcaption>{title} <a class="dl" href="print/{key}.pdf" download>⬇ print</a></figcaption></figure>')
            total += 1
    allpdf = f"print/all-{sid}.pdf"
    section_pages[0].save(os.path.join(HERE, allpdf), save_all=True, append_images=section_pages[1:], resolution=DPI, quality=92)
    nav.append(f'<a href="#{sid}">{html.escape(name)}</a>')
    sections_html.append(f'<section id="{sid}"><h2>{html.escape(name)}</h2><p>{html.escape(blurb)} '
                         f'<a class="dl" href="{allpdf}" download>⬇ print all {len(cards)} (PDF)</a></p>'
                         f'<div class="grid">{"".join(cards)}</div></section>')

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dino Coloring Pages · San Diego</title>
<style>
:root {{ --ink:#2b2b2b; --paper:#fbf8f1; --accent:#5b8c5a; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family: Georgia, 'Iowan Old Style', serif; color:var(--ink); background:var(--paper); }}
header {{ text-align:center; padding:2.5rem 1rem 1rem; }}
h1 {{ font-size:clamp(1.8rem,5vw,3rem); margin:0 0 .4rem; }}
header p {{ margin:.2rem auto; max-width:40rem; line-height:1.5; }}
nav {{ position:sticky; top:0; background:var(--paper); border-bottom:1px solid #e4dccb; display:flex; gap:1rem;
       justify-content:center; flex-wrap:wrap; padding:.6rem; z-index:5; }}
nav a {{ color:var(--accent); text-decoration:none; font-weight:bold; }}
section {{ max-width:1300px; margin:0 auto; padding:1.5rem 1rem; }}
h2 {{ margin:.5rem 0 .2rem; }}
section > p {{ margin:0 0 1rem; color:#555; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:1.2rem; }}
figure {{ margin:0; background:#fff; border-radius:10px; box-shadow:0 2px 8px rgba(0,0,0,.08); overflow:hidden; }}
figure img {{ width:100%; height:auto; display:block; }}
figcaption {{ padding:.55rem .8rem; display:flex; justify-content:space-between; align-items:center; font-size:.95rem; }}
.dl {{ font-size:.85rem; color:var(--accent); text-decoration:none; white-space:nowrap; }}
#lb {{ position:fixed; inset:0; background:rgba(20,20,20,.92); display:none; flex-direction:column; align-items:center;
       justify-content:center; z-index:10; padding:1rem; }}
#lb.on {{ display:flex; }}
#lb img {{ max-width:100%; max-height:82vh; background:#fff; border-radius:6px; }}
#lb .bar {{ color:#fff; margin-top:.8rem; display:flex; gap:1.2rem; align-items:center; font-size:1.05rem; }}
#lb .bar a, #lb button {{ color:#fff; background:none; border:1px solid #888; border-radius:6px; padding:.35rem .8rem;
       font:inherit; cursor:pointer; text-decoration:none; }}
footer {{ text-align:center; padding:2rem 1rem 3rem; color:#777; font-size:.9rem; }}
</style></head><body>
<header><h1>🦕 Dino Coloring Pages</h1>
<p>{total} free coloring pages of real San Diego places, where dinosaurs have always lived.</p>
<p>Tap a page to see it big. <b>⬇ print</b> gives a PDF sized for US Letter paper.</p></header>
<nav>{"".join(nav)}</nav>
{"".join(sections_html)}
<footer>Made with love in San Diego. Pages are AI-generated from real photos of each place; free for personal use. <a href="credits.html">Photo credits</a>.</footer>
<div id="lb" role="dialog" aria-modal="true"><img alt=""><div class="bar">
<button id="prev" aria-label="Previous">‹</button><span id="lbt"></span>
<a id="lbp" download>⬇ print</a><button id="next" aria-label="Next">›</button><button id="close">✕</button></div></div>
<script>
const links=[...document.querySelectorAll('a.open')], lb=document.getElementById('lb'), im=lb.querySelector('img');
let i=0;
function show(k){{ i=(k+links.length)%links.length; const a=links[i]; im.src=a.href; im.alt=a.dataset.title;
  document.getElementById('lbt').textContent=a.dataset.title; document.getElementById('lbp').href=a.dataset.print; lb.classList.add('on'); }}
links.forEach((a,k)=>a.addEventListener('click',e=>{{e.preventDefault(); show(k);}}));
document.getElementById('prev').onclick=()=>show(i-1);
document.getElementById('next').onclick=()=>show(i+1);
document.getElementById('close').onclick=()=>lb.classList.remove('on');
lb.addEventListener('click',e=>{{ if(e.target===lb) lb.classList.remove('on'); }});
document.addEventListener('keydown',e=>{{ if(!lb.classList.contains('on')) return;
  if(e.key==='Escape') lb.classList.remove('on'); if(e.key==='ArrowLeft') show(i-1); if(e.key==='ArrowRight') show(i+1); }});
let x0=null; lb.addEventListener('touchstart',e=>x0=e.touches[0].clientX);
lb.addEventListener('touchend',e=>{{ if(x0===null) return; const dx=e.changedTouches[0].clientX-x0;
  if(Math.abs(dx)>50) show(dx<0?i+1:i-1); x0=null; }});
</script></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page)

src_rows = {}
for f in glob.glob(os.path.join(INSP, "*", "SOURCES.tsv")):
    folder = os.path.basename(os.path.dirname(f))
    for r in csv.reader(open(f), delimiter="\t"):
        if len(r) >= 5:
            src_rows[f"{folder}/{r[0]}"] = r
items = []
for line in open(os.path.join(HERE, "page_sources.tsv")):
    key, photo = line.rstrip("\n").split("\t")
    if key.split("-", 1)[1] in EXCLUDE or key not in published:
        continue
    r = src_rows.get(photo)
    if r:
        t = html.escape(r[1].removeprefix("File:"))
        items.append(f'<li><b>{html.escape(published[key])}</b>: based on <a href="{html.escape(r[2])}">{t}</a> '
                     f'by {html.escape(r[4])}, {html.escape(r[3])}</li>')
credits = (f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Photo credits · Dino Coloring Pages</title><style>body{{font-family:Georgia,serif;max-width:50rem;margin:2rem auto;padding:0 1rem;line-height:1.5;background:#fbf8f1;color:#2b2b2b}} a{{color:#5b8c5a}}</style></head><body>
<h1>Photo credits</h1><p>Each coloring page was drawn by an AI image model from a real photo of the place, then changed into line art with dinosaurs added.
These are the photos the pages are based on, with their photographers and licenses. <a href="./">Back to the gallery</a>.</p>
<ul>{"".join(sorted(items))}</ul></body></html>""")
open(os.path.join(HERE, "credits.html"), "w").write(credits)
print(total, "pages")
