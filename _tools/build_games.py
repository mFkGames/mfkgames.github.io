"""Oyun sayfalarını, oyun listelerini ve sitemap.xml'i üretir.  Çalıştır: python _tools/build_games.py
Çıktı: oyunlar/<slug>/ (Türkçe), games/<slug>/ (İngilizce). Bu klasörleri elle düzenleme; games_data.py'yi düzenle."""
import datetime, html, json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from games_data import GAMES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://mfkgames.github.io/"
DIR = {"tr": "oyunlar", "en": "games"}
ICONS = {f.lower(): f for f in os.listdir(os.path.join(ROOT, "icons"))}
ORG = {"@type": "Organization", "@id": SITE + "#org", "name": "mFk Games", "url": SITE}
T = {
 "tr": dict(all="Oyunlar ve Uygulamalar", games="Oyunlar", apps="Uygulamalar", home="Ana Sayfa", feats="Özellikler", more="Diğer oyunlar", moreapps="Diğer uygulamalar", soon="Yakında", play="Google Play'den indir",
            ios="App Store'dan indir", soonmsg="Android ve iPhone için geliştiriliyor. Mağaza bağlantısı yayınlandığında burada olacak.",
            other="English", priv="Gizlilik Politikası", terms="Hizmet Şartları", title="{n} — {g} | mFk Games", game="Mobil Oyun", app="Mobil Uygulama",
            ltitle="Mobil Oyunlar ve Uygulamalar | mFk Games", ldesc="mFk Games'in Android ve iPhone için bütün oyunları ve uygulamaları: bulmaca, aksiyon, strateji, kahve falı, araçlar ve daha fazlası.", shot="{n} oyun içi ekran görüntüsü"),
 "en": dict(all="Games and Apps", games="Games", apps="Apps", home="Home", feats="Features", more="More games", moreapps="More apps", soon="Coming soon", play="Get it on Google Play",
            ios="Download on the App Store", soonmsg="In development for Android and iPhone. The store link will appear here at release.",
            other="Türkçe", priv="Privacy Policy", terms="Terms of Service", title="{n} — {g} | mFk Games", game="Mobile Game", app="Mobile App",
            ltitle="Mobile Games and Apps | mFk Games", ldesc="Every mFk Games title for Android and iPhone: puzzle, action and strategy games, plus fortune, wellness and utility apps.", shot="{n} in-game screenshot"),
}
e = html.escape

def icon(g):
    key = (g["icon"] or g["pkg"] or "com.mfk." + g["slug"]).lower() + ".png"
    if key not in ICONS: sys.exit("İkon yok: icons/" + key)
    return "icons/" + ICONS[key]
def url(lang, slug=""): return SITE + DIR[lang] + "/" + (slug + "/" if slug else "")
def play(g): return "https://play.google.com/store/apps/details?id=" + g["pkg"] if g["pkg"] else None
def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
def crumbs(lang, *items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

def page(lang, slug, title, desc, image, graph, body):
    t, o = T[lang], "en" if lang == "tr" else "tr"
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url(lang, slug)}">
<link rel="alternate" hreflang="tr" href="{url('tr', slug)}">
<link rel="alternate" hreflang="en" href="{url('en', slug)}">
<link rel="alternate" hreflang="x-default" href="{url('en', slug)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="mFk Games">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(lang, slug)}">
<meta property="og:image" content="{SITE}{image}">
<meta name="twitter:card" content="summary">
<meta name="twitter:site" content="@mfkgamesstudio">
<meta name="theme-color" content="#07090e">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/games.css">
{ld({"@context": "https://schema.org", "@graph": graph})}
</head>
<body>
<header class="top"><a class="brand" href="/">mFk <span>Games</span></a>
<nav><a href="/{DIR[lang]}/">{t["all"]}</a><a class="lang" href="/{DIR[o]}/{slug + "/" if slug else ""}" hreflang="{o}" lang="{o}">{t["other"]}</a></nav></header>
<main>
{body}
</main>
<footer>© 2026 mFk Games<a href="/privacy-policy.html">{t["priv"]}</a><a href="/terms-of-service.html">{t["terms"]}</a></footer>
</body>
</html>
'''

def card(lang, g):
    i = 0 if lang == "tr" else 1
    tag = T[lang]["soon"] if not g["pkg"] else g["genre"][i]
    return f'<a class="card" href="/{DIR[lang]}/{g["slug"]}/"><img src="/{icon(g)}" alt="" width="64" height="64" loading="lazy"><span><b>{e(g["name"])}</b><small>{e(tag)}</small></span></a>'

def related(g):
    pool = [x for x in GAMES if bool(x["app"]) == bool(g["app"])]
    same = [x for x in pool if x is not g and x["genre"] == g["genre"]]
    n = pool.index(g)
    rest = [x for x in pool[n + 1:] + pool[:n] if x not in same]
    k = n % len(same) if same else 0
    return (same[k:] + same[:k] + rest)[:4]

def game_page(lang, g):
    t, i = T[lang], 0 if lang == "tr" else 1
    short, long, feats = g[lang]
    genre, kind = g["genre"][i], t["app"] if g["app"] else t["game"]
    stores = [u for u in (play(g), g["ios"]) if u]
    node = {"@type": "MobileApplication" if g["app"] else ["VideoGame", "MobileApplication"], "@id": url(lang, g["slug"]) + "#app", "name": g["name"],
            "url": url(lang, g["slug"]), "description": short + " " + long, "image": SITE + icon(g),
            "operatingSystem": "Android, iOS" if g["ios"] or not g["pkg"] else "Android",
            "applicationCategory": g["app"] or "GameApplication", "author": {"@id": SITE + "#org"}, "publisher": {"@id": SITE + "#org"}}
    if not g["app"]: node.update(genre=genre, gamePlatform=["Android", "iOS"] if g["ios"] or not g["pkg"] else ["Android"])
    if stores: node.update(sameAs=stores, installUrl=stores[0], offers={"@type": "Offer", "price": "0", "priceCurrency": "USD", "availability": "https://schema.org/InStock"})
    shot = f"img/{g['slug']}.jpg"
    has_shot = os.path.exists(os.path.join(ROOT, shot))
    if has_shot: node["screenshot"] = SITE + shot
    btn = ""
    if g["pkg"]: btn += f'<a class="btn play" href="{e(play(g))}" target="_blank" rel="noopener">{t["play"]}</a>'
    if g["ios"]: btn += f'<a class="btn ios" href="{e(g["ios"])}" target="_blank" rel="noopener">{t["ios"]}</a>'
    if not btn: btn = f'<span class="btn soon">{t["soon"]}</span><p class="note">{t["soonmsg"]}</p>'
    body = f'''<p class="crumb"><a href="/">{t["home"]}</a> / <a href="/{DIR[lang]}/">{t["all"]}</a> / {e(g["name"])}</p>
<article>
<div class="head"><img class="icon" src="/{icon(g)}" alt="{e(g["name"])}" width="128" height="128">
<div><p class="genre">{e(genre)}</p><h1>{e(g["name"])}</h1><p class="lead">{e(short)}</p></div></div>
<div class="btns">{btn}</div>
{f'<img class="shot" src="/{shot}" alt="{e(t["shot"].format(n=g["name"]))}" width="1280" height="720">' if has_shot else ""}
<p>{e(long)}</p>
<h2>{t["feats"]}</h2>
<ul>{"".join(f"<li>{e(f)}</li>" for f in feats)}</ul>
</article>
<h2>{t["moreapps" if g["app"] else "more"]}</h2>
<div class="grid">{"".join(card(lang, x) for x in related(g))}</div>'''
    graph = [ORG, node, crumbs(lang, (t["home"], SITE), (t["all"], url(lang)), (g["name"], url(lang, g["slug"])))]
    label = genre if g["app"] else f"{genre} · {kind}"
    return page(lang, g["slug"], t["title"].format(n=g["name"], g=label), short, shot if has_shot else icon(g), graph, body)

def list_page(lang):
    t = T[lang]
    graph = [ORG, {"@type": "ItemList", "name": t["all"], "numberOfItems": len(GAMES), "itemListElement": [
        {"@type": "ListItem", "position": n + 1, "name": g["name"], "url": url(lang, g["slug"])} for n, g in enumerate(GAMES)]},
        crumbs(lang, (t["home"], SITE), (t["all"], url(lang)))]
    body = f'<h1>{t["all"]}</h1>\n<p class="lead">{e(t["ldesc"])}</p>\n' + "".join(
        f'<h2>{t[k]}</h2>\n<div class="grid">{"".join(card(lang, g) for g in GAMES if bool(g["app"]) == app)}</div>\n' for k, app in (("games", False), ("apps", True)))
    return page(lang, "", t["ltitle"], t["ldesc"], "og-cover.png", graph, body)

def write(path, text):
    path = os.path.join(ROOT, path); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f: f.write(text)

def main():
    today = datetime.date.today().isoformat()
    urls = [(SITE, None), (SITE + "privacy-policy.html", None), (SITE + "terms-of-service.html", None)]
    for slug in [""] + [g["slug"] for g in GAMES]:
        for lang in DIR:
            g = next((x for x in GAMES if x["slug"] == slug), None)
            write(f"{DIR[lang]}/{slug + '/' if slug else ''}index.html", game_page(lang, g) if g else list_page(lang))
            urls.append((url(lang, slug), slug))
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u, slug in urls:
        alt = "" if slug is None else "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(l, slug)}"/>' for l in DIR)
        out.append(f"  <url><loc>{u}</loc>" + (f"<lastmod>{today}</lastmod>" if slug is not None or u == SITE else "<lastmod>2026-11-12</lastmod>") + alt + "</url>")
    write("sitemap.xml", "\n".join(out + ["</urlset>", ""]))
    print(len(GAMES), "sayfa konusu,", len(urls), "adres")
main()
