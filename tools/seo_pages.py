"""
Halaman kata kunci untuk Google (folder cari/).

Orang jarang mencari nama produk lengkap. Mereka mengetik "kampas rem daimaru",
"filter oli panther", atau "spare part colt diesel jember". Modul ini membuat
satu halaman statis untuk setiap kata kunci seperti itu, berisi semua produk
yang cocok, dan menautkannya dari halaman utama serta halaman produk supaya
Google bisa menemukan dan menampilkannya.

Jenis halaman (hanya dibuat jika produknya minimal MIN_PRODUCTS):
  - jenis part              -> "Kampas Rem"
  - jenis part + merek      -> "Kampas Rem Daimaru"
  - jenis part + kendaraan  -> "Kampas Rem L300"
  - merek                   -> "Spare Part Daimaru"
  - kendaraan               -> "Spare Part Colt Diesel"
  - kategori                -> "Rem & Kampas"

Dipanggil oleh build_pages.py.
"""
import html
import json
import os
import re
from collections import OrderedDict

MIN_PRODUCTS = 3

# Jenis part: (nama tampilan, pola di nama produk). Urutan = urutan tampil.
PART_TYPES = [
    ("Kampas Rem", r"kampas rem|brake ?pad|brake ?shoe|kanvas rem"),
    ("Kampas Rem Tangan", r"rem tangan|hand ?brake|hanrem|hand rem"),
    ("Wheel Cylinder / Kower Rem", r"wheel cylinder|kower"),
    ("Master Rem", r"master rem|brake master"),
    ("Master Kopling", r"master kopling|clutch master"),
    ("Kampas Kopling", r"kampas kopling|plat kopling|clutch disc|dekrup"),
    ("Kabel Gas & Kopling", r"kabel (gas|kopling|rem|speedo)|\bcable\b"),
    ("Fan Belt / Tali Kipas", r"fan ?belt|tali kipas|ban kipas|v-?belt|\bbelt\b"),
    ("Filter Oli", r"filter oli|saringan oli|oil filter"),
    ("Filter Udara", r"filter udara|filter hawa|saringan udara|air filter"),
    ("Filter Solar", r"filter solar|fuel filter|saringan solar|saringan bahan bakar"),
    ("Bearing / Laher", r"bearing|laher"),
    ("Oil Seal", r"oil seal|oli seal|seal roda"),
    ("Caliper Kit / Seal Rem", r"cal?iper kit|kaliper kit"),
    ("Seal Booster Rem", r"seal booster|sil boster"),
    ("Tie Rod", r"tie ?rod|rod end"),
    ("Ball Joint", r"ball ?joint|bal joint"),
    ("Shock Absorber", r"shock|sokbreker|sok breker"),
    ("Karet Stabil & Bushing", r"karet stabil|bushing|bos stabil"),
    ("Baut Roda", r"baut roda"),
    ("As Roda", r"\bas roda"),
    ("Lampu & Mika", r"lampu|bohlam|\bmika\b"),
    ("Spion", r"spion"),
    ("Wiper", r"wiper"),
    ("Handle Pintu", r"hand(e|le|el) pintu|handle bukaan|bukaan pintu"),
    ("Radiator", r"radiator"),
    ("Gasket / Paking", r"gasket|paking|\bpak\b"),
    ("Rocker Arm", r"rocker arm|pelatuk klep"),
    ("Selang", r"selang"),
    ("Kipas", r"kipas radiator|daun kipas|fan blade"),
]

# Kendaraan: (nama tampilan, pola).
VEHICLES = [
    ("Colt Diesel", r"colt diesel|\bps ?1[0-3][05]\b|canter|ragasa|\bfe ?(1|ps)"),
    ("L300", r"l ?300"),
    ("Colt T120SS", r"t ?120"),
    ("Isuzu Panther", r"panther"),
    ("Isuzu Elf", r"\belf\b|nhr ?55|\bnkr"),
    ("Isuzu Traga", r"traga"),
    ("Toyota Kijang", r"kijang"),
    ("Avanza / Xenia", r"avanza|xenia"),
    ("Toyota Innova", r"innova"),
    ("Toyota Dyna / Rino", r"dyna|rino"),
    ("Rush / Terios", r"\brush\b|terios"),
    ("Gran Max", r"gran ?max"),
    ("Daihatsu Zebra / Espass", r"zebra|espass"),
    ("Daihatsu Taft", r"taft"),
    ("Sigra / Calya / Agya / Ayla", r"sigra|calya|agya|ayla"),
    ("Suzuki Carry / Futura", r"carry|futura"),
    ("Suzuki Katana / Jimny", r"katana|jimny"),
    ("Suzuki APV", r"\bapv\b"),
    ("Hino Dutro", r"dutro|hino"),
    ("Pajero Sport / Triton", r"pajero|triton"),
]

SKIP_BRANDS = {"", "original", "asli"}


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def _matches(pattern, name):
    return re.search(pattern, name.lower()) is not None


def build_index(prods):
    """Kumpulkan semua halaman kata kunci: slug -> info halaman."""
    types = {label: [p for p in prods if _matches(rx, p["name"])] for label, rx in PART_TYPES}
    vehicles = {label: [p for p in prods if _matches(rx, p["name"])] for label, rx in VEHICLES}
    brands = OrderedDict()
    for p in sorted(prods, key=lambda p: p["brand"].lower()):
        if p["brand"].lower() not in SKIP_BRANDS:
            brands.setdefault(p["brand"], []).append(p)

    pages = OrderedDict()

    def add(kind, title, items, parent=None, part=None, brand=None, vehicle=None):
        if len(items) < MIN_PRODUCTS:
            return None
        slug = slugify(title)
        if slug in pages:
            return slug
        pages[slug] = {"kind": kind, "title": title, "items": items, "parent": parent,
                       "part": part, "brand": brand, "vehicle": vehicle, "children": []}
        if parent and parent in pages:
            pages[parent]["children"].append(slug)
        return slug

    for label, _ in PART_TYPES:
        top = add("part", label, types[label], part=label)
        if not top:
            continue
        for b, bitems in brands.items():
            add("part-brand", f"{label} {b}", [p for p in types[label] if p in bitems], parent=top, part=label, brand=b)
        for v, _ in VEHICLES:
            add("part-vehicle", f"{label} {v}", [p for p in types[label] if p in vehicles[v]], parent=top, part=label, vehicle=v)

    for b, bitems in brands.items():
        add("brand", f"Spare Part {b}", bitems, brand=b)
    for v, _ in VEHICLES:
        add("vehicle", f"Spare Part {v}", vehicles[v], vehicle=v)
    return pages


def add_categories(pages, prods, cat_names):
    for key, label in cat_names.items():
        items = [p for p in prods if p["cat"] == key]
        if len(items) >= MIN_PRODUCTS:
            pages["kategori-" + key] = {"kind": "category", "title": label, "items": items, "parent": None,
                                        "part": None, "brand": None, "vehicle": None, "children": [], "cat": key}


def links_for_product(p, pages):
    """Halaman kata kunci yang memuat produk ini (untuk 'Lihat juga' di halaman produk)."""
    out = [(slug, pg["title"]) for slug, pg in pages.items() if pg["kind"] != "category" and p in pg["items"]]
    order = {"part-brand": 0, "part-vehicle": 1, "part": 2, "brand": 3, "vehicle": 4}
    out.sort(key=lambda s: order.get(pages[s[0]]["kind"], 9))
    return out[:8]


def _rupiah(n):
    return "Rp" + f"{n:,}".replace(",", ".")


def _list(words, limit=6):
    words = [w for w in words if w][:limit]
    if len(words) <= 1:
        return "".join(words)
    return ", ".join(words[:-1]) + " dan " + words[-1]


def _intro(pg, store, city):
    items = pg["items"]
    lo, hi = min(p["min"] for p in items), max(p["max"] for p in items)
    in_stock = sum(1 for p in items if p["stock"] > 0)
    brands = sorted({p["brand"] for p in items if p["brand"].lower() not in SKIP_BRANDS},
                    key=lambda b: (-sum(1 for p in items if p["brand"] == b), b.lower()))
    vehicles = [v for v, rx in VEHICLES if any(_matches(rx, p["name"]) for p in items)]
    makes = sorted({m for p in items for m in p["makes"]}, key=lambda m: -sum(1 for p in items if m in p["makes"]))
    t = pg["title"]
    s = (f"{store} di {city} menyediakan {len(items)} produk {t} "
         f"dengan harga mulai {_rupiah(lo)}" + (f" sampai {_rupiah(hi)}" if hi != lo else "") + ". ")
    if in_stock:
        s += f"{in_stock} di antaranya sedang tersedia. "
    if vehicles and pg["kind"] not in ("vehicle", "part-vehicle"):
        s += f"Cocok untuk {_list(vehicles)}. "
    elif makes and pg["kind"] not in ("vehicle", "part-vehicle"):
        s += f"Untuk kendaraan {_list(makes)}. "
    if brands and pg["kind"] not in ("brand", "part-brand"):
        s += f"Merek yang tersedia antara lain {_list(brands)}. "
    s += "Klik produk untuk melihat foto, varian, dan stok, lalu beli dengan aman lewat Shopee, Tokopedia, atau TikTok Shop."
    return s


def _meta(pg, store, city):
    items = pg["items"]
    lo = min(p["min"] for p in items)
    return (f"Jual {pg['title']} di {city}: {len(items)} produk, harga mulai {_rupiah(lo)}. "
            f"Cek foto, varian, dan stok di {store}, beli aman lewat Shopee, Tokopedia, atau TikTok Shop.")[:300]


def _related(slug, pg, pages):
    """Tautan ke halaman kata kunci yang berdekatan."""
    rel = []
    if pg["parent"]:
        rel.append(pg["parent"])
        rel += [s for s in pages[pg["parent"]]["children"] if s != slug]
    rel += pg["children"]
    if pg["brand"]:
        rel.append(slugify(f"Spare Part {pg['brand']}"))
    if pg["vehicle"]:
        rel.append(slugify(f"Spare Part {pg['vehicle']}"))
    if pg["kind"] in ("brand", "vehicle"):
        key = "brand" if pg["kind"] == "brand" else "vehicle"
        rel += [s for s, o in pages.items() if o["kind"].startswith("part-") and o[key] == pg[key]]
    seen, out = set(), []
    for s in rel:
        if s in pages and s != slug and s not in seen:
            seen.add(s)
            out.append(s)
    return out[:24]


def render(slug, pg, pages, ctx):
    e = html.escape
    site, store, city = ctx["site"], ctx["store"], ctx["city"]
    url = f"{site}cari/{slug}.html"
    title = pg["title"]
    items = sorted(pg["items"], key=lambda p: (p["stock"] <= 0, not p["img"], p["min"]))
    img_base = ctx["img_base"]

    crumbs = [("Beranda", site), ("Pencarian populer", site + "cari/")]
    if pg["parent"]:
        crumbs.append((pages[pg["parent"]]["title"], f"{site}cari/{pg['parent']}.html"))
    crumbs.append((title, url))
    crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}
    list_ld = {"@context": "https://schema.org", "@type": "ItemList", "name": title, "numberOfItems": len(items),
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{site}produk/{p['u']}.html", "name": p["name"]}
                                   for i, p in enumerate(items[:50])]}

    def price(p):
        return _rupiah(p["min"]) if p["min"] == p["max"] else _rupiah(p["min"]) + " – " + _rupiah(p["max"])

    cards = "".join(
        f'<li><a class="sp-rel" href="../produk/{e(p["u"])}.html">'
        + (f'<img src="{e(img_base + p["img"][0])}_tn" alt="{e(p["name"])}" loading="lazy" width="160" height="160">' if p["img"] else '<span class="kw-noimg" aria-hidden="true"></span>')
        + f'<span>{e(p["name"])}</span><b>{price(p)}</b>'
        + ('<em class="kw-out">Stok habis, tanyakan dulu</em>' if p["stock"] <= 0 else "")
        + "</a></li>" for p in items)
    related = _related(slug, pg, pages)
    chips = "".join(f'<a class="kw-chip" href="{s}.html">{e(pages[s]["title"])}</a>' for s in related)
    crumb_html = " › ".join(
        (f'<a href="{"../" if u == site else ("./" if u == site + "cari/" else e(u.rsplit("/", 1)[1]))}">{e(n)}</a>' if u != url else f"<span>{e(n)}</span>")
        for n, u in crumbs)

    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} – Harga &amp; Stok | {e(store)} {e(city.split(',')[0])}</title>
<meta name="description" content="{e(_meta(pg, store, city.split(',')[0]))}">
<link rel="canonical" href="{e(url)}">
<meta name="theme-color" content="#0a0820">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)} | {e(store)}">
<meta property="og:description" content="{e(_meta(pg, store, city.split(',')[0]))}">
<meta property="og:url" content="{e(url)}">
{f'<meta property="og:image" content="{e(img_base + items[0]["img"][0])}">' if items[0]["img"] else ''}
<link rel="icon" type="image/svg+xml" href="../assets/img/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..900&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/css/style.css?v={ctx['ver']}">
<script type="application/ld+json">{json.dumps(crumb_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(list_ld, ensure_ascii=False)}</script>
</head>
<body class="sp">
{ctx['sprite']}
<header class="header"><div class="container header__inner">
<a href="../" class="brand"><img src="../assets/img/logo.png" alt="{e(store)}" width="900" height="324"></a>
<a href="../#katalog" class="btn btn--line sp-back"><svg class="ico" aria-hidden="true"><use href="#i-left"/></svg> Semua produk</a>
</div></header>
<main class="container sp-main">
<nav class="sp-crumbs" aria-label="Breadcrumb">{crumb_html}</nav>
<header class="kw-head">
<h1 class="kw-title">{e(title)}</h1>
<p class="kw-intro">{e(_intro(pg, store, city.split(',')[0]))}</p>
</header>
{f'<nav class="kw-chips" aria-label="Pencarian terkait">{chips}</nav>' if chips else ''}
<section class="sp-related kw-list" aria-label="Daftar produk {e(title)}"><h2 class="sp-h2">{len(items)} produk {e(title)}</h2><ul>{cards}</ul></section>
</main>
<footer class="footer sp-footer"><div class="container footer__bottom">
<p>© {ctx['year']} {e(store)} · {e(city)} · {e(ctx['hours'])}</p>
<p><a href="./" style="color:inherit">Semua pencarian populer</a> · <a href="../" style="color:inherit">Kembali ke katalog</a></p>
</div></footer>
</body>
</html>"""


GROUPS = [
    ("part", "Jenis part"),
    ("part-brand", "Jenis part + merek"),
    ("part-vehicle", "Jenis part + kendaraan"),
    ("vehicle", "Spare part per kendaraan"),
    ("brand", "Spare part per merek"),
    ("category", "Kategori"),
]


def render_hub(pages, ctx):
    e = html.escape
    site, store, city = ctx["site"], ctx["store"], ctx["city"].split(",")[0]
    sections = ""
    for kind, label in GROUPS:
        group = [(s, p) for s, p in pages.items() if p["kind"] == kind]
        if not group:
            continue
        group.sort(key=lambda sp: sp[1]["title"])
        links = "".join(f'<a class="kw-chip" href="{s}.html">{e(p["title"])} <small>{len(p["items"])}</small></a>' for s, p in group)
        sections += f'<section class="kw-group"><h2 class="sp-h">{e(label)}</h2><div class="kw-chips">{links}</div></section>'
    crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Beranda", "item": site},
        {"@type": "ListItem", "position": 2, "name": "Pencarian populer", "item": site + "cari/"}]}
    desc = f"Daftar lengkap spare part mobil dan truk di {store} {city}: per jenis part, merek, dan kendaraan. Kampas rem, filter, bearing, lampu, dan lainnya."
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cari Spare Part per Jenis, Merek &amp; Kendaraan | {e(store)} {e(city)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(site)}cari/">
<meta name="theme-color" content="#0a0820">
<link rel="icon" type="image/svg+xml" href="../assets/img/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..900&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/css/style.css?v={ctx['ver']}">
<script type="application/ld+json">{json.dumps(crumb_ld, ensure_ascii=False)}</script>
</head>
<body class="sp">
{ctx['sprite']}
<header class="header"><div class="container header__inner">
<a href="../" class="brand"><img src="../assets/img/logo.png" alt="{e(store)}" width="900" height="324"></a>
<a href="../#katalog" class="btn btn--line sp-back"><svg class="ico" aria-hidden="true"><use href="#i-left"/></svg> Semua produk</a>
</div></header>
<main class="container sp-main">
<nav class="sp-crumbs" aria-label="Breadcrumb"><a href="../">Beranda</a> › <span>Pencarian populer</span></nav>
<header class="kw-head">
<h1 class="kw-title">Cari spare part per jenis, merek &amp; kendaraan</h1>
<p class="kw-intro">Semua produk {e(store)} {e(city)} dikelompokkan supaya mudah ditemukan. Angka di setiap tautan adalah jumlah produknya.</p>
</header>
{sections}
</main>
<footer class="footer sp-footer"><div class="container footer__bottom">
<p>© {ctx['year']} {e(store)} · {e(ctx['city'])} · {e(ctx['hours'])}</p>
<p><a href="../" style="color:inherit">Kembali ke katalog</a></p>
</div></footer>
</body>
</html>"""


def homepage_block(pages):
    """Tautan statis untuk halaman utama: kata kunci terpopuler dan semua merek/kendaraan."""
    e = html.escape
    top_parts = sorted((s for s, p in pages.items() if p["kind"] == "part"), key=lambda s: -len(pages[s]["items"]))[:12]
    top_combo = sorted((s for s, p in pages.items() if p["kind"] in ("part-brand", "part-vehicle")), key=lambda s: -len(pages[s]["items"]))[:24]
    vehicles = sorted((s for s, p in pages.items() if p["kind"] == "vehicle"), key=lambda s: -len(pages[s]["items"]))
    brands = sorted((s for s, p in pages.items() if p["kind"] == "brand"), key=lambda s: -len(pages[s]["items"]))

    def chips(slugs):
        return "".join(f'<a class="kw-chip" href="cari/{s}.html">{e(pages[s]["title"])}</a>' for s in slugs)

    return f"""<section class="section" id="pencarian" aria-labelledby="pencarianTitle">
      <div class="container">
        <div class="section__head">
          <p class="kicker">07 — Pencarian populer</p>
          <h2 id="pencarianTitle">Cari per jenis part, merek, dan kendaraan</h2>
          <p>Langsung ke daftar produk yang Anda butuhkan.</p>
        </div>
        <div class="kw-home">
          <div><h3 class="kw-home__h">Jenis part</h3><div class="kw-chips">{chips(top_parts)}</div></div>
          <div><h3 class="kw-home__h">Paling dicari</h3><div class="kw-chips">{chips(top_combo)}</div></div>
          <div><h3 class="kw-home__h">Per kendaraan</h3><div class="kw-chips">{chips(vehicles)}</div></div>
          <div><h3 class="kw-home__h">Per merek</h3><div class="kw-chips">{chips(brands)}</div></div>
        </div>
        <p class="kw-home__all"><a class="btn btn--line" href="cari/">Lihat semua pencarian ({len(pages)})</a></p>
      </div>
    </section>"""


def write_all(root, prods, cat_names, ctx):
    pages = build_index(prods)
    add_categories(pages, prods, cat_names)
    out = os.path.join(root, "cari")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".html"):
            os.remove(os.path.join(out, f))
    for slug, pg in pages.items():
        with open(os.path.join(out, slug + ".html"), "w", encoding="utf-8") as fh:
            fh.write(render(slug, pg, pages, ctx))
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render_hub(pages, ctx))

    idx_path = os.path.join(root, "index.html")
    idx = open(idx_path, encoding="utf-8").read()
    block = "<!-- SEO-LINKS:START (dibuat otomatis oleh tools/seo_pages.py) -->\n    " + homepage_block(pages) + "\n    <!-- SEO-LINKS:END -->"
    if "<!-- SEO-LINKS:START" in idx:
        idx = re.sub(r"<!-- SEO-LINKS:START.*?<!-- SEO-LINKS:END -->", lambda m: block, idx, flags=re.S)
    else:
        idx = idx.replace("  </main>\n\n  <footer", "    " + block + "\n  </main>\n\n  <footer", 1)
    open(idx_path, "w", encoding="utf-8").write(idx)
    return pages
