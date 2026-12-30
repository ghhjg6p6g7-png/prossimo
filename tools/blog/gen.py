#!/usr/bin/env python3
"""Erzeugt /{sprache}/blog/, die Artikelseiten, die Newsletter-Danke-Seite, den RSS-Feed, den Hinweis auf der Startseite,
den Menüpunkt "Blog" auf allen Seiten und die Sitemap-Einträge.
Aufruf im Repo:  python3 tools/blog/gen.py
Kopf, Navigation und Fuß kommen aus {sprache}/contact.html. Beliebig oft wiederholbar.
Artikeltext: tools/blog/posts/<slug>.<sprache>.html (nur <p>, <h2>, <ul> ...). Daten: posts.json. Neue Artikel kommen aus dem OS über einlesen.py (siehe LIESMICH_veroeffentlichen.md);
ein Artikel erscheint erst ab veroeffentlichen_am und nur in den Sprachen aus langs."""
import datetime as dt
import html
import json
import math
import os
import posixpath
import re
import sys
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.dont_write_bytecode = True
from texts import LANGS, LOCALE, MONTHS, T

HERE = Path(__file__).resolve().parent
SITE = HERE.parent.parent
BASE = "https://www.prossimo-solutions.com"
LINKEDIN = "https://www.linkedin.com/in/dariodellaporta/"
E = html.escape
DATA = json.loads((HERE / "posts.json").read_text(encoding="utf-8"))
LIVE = DATA["live"] is True
START = "2027-01-01"
JETZT = dt.datetime.fromisoformat(os.environ["BLOG_JETZT"]) if os.environ.get("BLOG_JETZT") else dt.datetime.now(ZoneInfo("Europe/Paris"))


def faellig(p):
    """Ohne veroeffentlichen_am (ISO, Europe/Paris) sofort, sonst erst ab diesem Zeitpunkt."""
    if not p.get("veroeffentlichen_am"):
        return True
    am = dt.datetime.fromisoformat(p["veroeffentlichen_am"])
    jetzt = JETZT if JETZT.tzinfo else JETZT.replace(tzinfo=ZoneInfo("Europe/Paris"))
    return (am if am.tzinfo else am.replace(tzinfo=ZoneInfo("Europe/Paris"))) <= jetzt


def sprachen(p):
    """Sprachen, in denen der Artikel erscheint (ohne Angabe: alle)."""
    return p.get("langs") or LANGS


POSTS = [p for p in DATA["posts"] if faellig(p)]
PUBLISHED = sorted((p for p in POSTS if p["status"] == "published"), key=lambda p: (p["date"], p["issue"]), reverse=True)


def datum(iso, lang):
    d = dt.date.fromisoformat(iso)
    day = str(d.day)
    if d.day == 1:
        day = {"en": "1", "de": "1", "fr": "1er", "it": "1°"}[lang]
    return "%s%s %s %d" % (day, "." if lang == "de" else "", MONTHS[lang][d.month - 1], d.year)


def absolut(ziel, lang):
    """Relative Links der Vorlage auf Pfade ab Domainwurzel umstellen."""
    if re.match(r"(https?:|mailto:|tel:|data:|#|/|$)", ziel):
        return ziel
    out = posixpath.normpath(posixpath.join("/" + lang, ziel))
    return out + "/" if ziel.endswith("/") and out != "/" else out


def fenster(lang):
    t = T[lang]
    return (
        '<dialog class="br" id="brief" aria-labelledby="brief-h">'
        '<button type="button" class="br-x" aria-label="%(close)s">×</button>'
        '<h2 id="brief-h">Prossimo Tech Blog Newsletter</h2><p class="br-tag">%(brief_tag)s</p>'
        '<form novalidate data-ok="%(ok)s" data-err="%(err)s" data-req="%(req)s">'
        '<label class="br-l" for="brief-name">%(vorname)s</label><input id="brief-name" type="text" autocomplete="given-name" maxlength="60" disabled>'
        '<label class="br-l" for="brief-mail">%(email)s</label><input id="brief-mail" type="email" autocomplete="email" maxlength="254" disabled>'
        '<label class="br-ok"><input type="checkbox" disabled><span>%(consent)s</span></label>'
        '<button class="pill" type="submit" data-on="%(send)s" aria-disabled="true" disabled>%(soon)s</button>'
        '<p class="br-msg" role="status" aria-live="polite"></p></form>'
        % {k: E(v) for k, v in t.items()}
    ) + '<p class="br-priv">%s<a href="/%s/privacy">%s</a>.</p></dialog>' % (E(t["priv"]), lang, E(t["privacy"]))


def brief_knopf(lang, klasse="pill br-open"):
    """Gesperrt: "Anmeldung öffnet ..."; newsletter.js setzt data-on ein, sobald die Anmeldung läuft."""
    return '<button type="button" class="%s" data-brief data-on="%s" aria-disabled="true" hidden>%s</button>' % (klasse, E(T[lang]["send"]), E(T[lang]["soon"]))


SKRIPTE = '<script src="/assets/newsletter-config.js?v=20261228e"></script><script src="/assets/newsletter.js?v=20261228d"></script>'


def seite(lang, pfad, datei, title, desc, main, noindex, crumb, og_type="website", langs=LANGS, og=None):
    """pfad: URL ohne Sprache, z. B. 'blog/' oder 'blog/first-post'."""
    h = (SITE / lang / "contact.html").read_text(encoding="utf-8")
    url = "%s/%s/%s" % (BASE, lang, pfad)
    h = re.sub(r"<title>.*?</title>", lambda m: "<title>%s</title>" % E(title), h, count=1)
    for attr, wert in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc),
                       ('property="og:url"', url), ('property="og:locale"', LOCALE[lang]), ('property="og:type"', og_type)):
        h = re.sub(r'<meta %s content=".*?">' % attr, lambda m: '<meta %s content="%s">' % (attr, E(wert)), h, count=1)
    og_bild = BASE + (og or "/assets/img/og-blog.jpg")   # Dario 28.12.: Linkvorschau zeigt „Prossimo Tech Blog“ statt Foto
    h = re.sub(r'<meta property="og:image" content=".*?">', '<meta property="og:image" content="%s">' % og_bild, h, count=1)
    h = re.sub(r'<meta name="twitter:image" content=".*?">', '<meta name="twitter:image" content="%s">' % og_bild, h, count=1)
    h = re.sub(r'<meta name="robots" content=".*?">', '<meta name="robots" content="%s">' % ("noindex,follow" if noindex else "index,follow"), h, count=1)
    h = re.sub(r'<link rel="canonical" href=".*?">', '<link rel="canonical" href="%s">' % url, h, count=1)
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s/%s/%s">' % (l, BASE, l, pfad) for l in langs)
    alt += '<link rel="alternate" hreflang="x-default" href="%s/en/%s">' % (BASE, pfad)
    h = re.sub(r'(<link rel="alternate" hreflang=".*?">)+', alt, h, count=1)
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "%s/%s/" % (BASE, lang)},
        {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}
    h = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "BreadcrumbList".*?</script>',
               lambda m: '<script type="application/ld+json">%s</script>' % json.dumps(bc, ensure_ascii=False), h, count=1, flags=re.S)
    h = h.replace(' aria-current="page"', "")
    if pfad == "blog/":
        h = h.replace('<li><a href="blog/">', '<li><a href="blog/" aria-current="page">')
    for l in LANGS:  # Sprachwahl, Fuß, Befehlsleiste: dieselbe Seite in der anderen Sprache
        h = h.replace('"../%s/contact"' % l, '"/%s/%s"' % (l, pfad if l in langs else "blog/"))
    h = re.sub(r'<main id="main">.*?</main>', lambda m: '<main id="main">%s</main>' % main, h, count=1, flags=re.S)
    h = re.sub(r'\b(href|src)="([^"]*)"', lambda m: '%s="%s"' % (m[1], absolut(m[2], lang)), h)
    h = re.sub(r'"u": "([^"]*)"', lambda m: '"u": "%s"' % absolut(m[1], lang), h)
    extra = '<link rel="stylesheet" href="/assets/blog.css?v=20261228f"><link rel="alternate" type="application/rss+xml" title="Prossimo Tech Blog" href="/en/blog/feed.xml">'
    h = re.sub(r'(<link rel="stylesheet" href="/assets/site\.css\?v=[^"]*">)', lambda m: m[1] + extra, h, count=1)   # unabhängig von der Version
    h = h.replace('<script id="i18n"', fenster(lang) + '<script id="i18n"', 1)
    h = re.sub(r'(<script src="/assets/site\.js(?:\?v=[^"]*)?"></script>)', lambda m: m[1] + SKRIPTE, h, count=1)
    ziel = SITE / lang / datei
    ziel.parent.mkdir(exist_ok=True)
    ziel.write_text(h, encoding="utf-8")


def lesezeit(lang, p):
    """Minuten bei 200 Wörtern je Minute; ohne Übersetzung zählt das englische Original."""
    for l in (lang, "en"):
        f = HERE / "posts" / ("%s.%s.html" % (p["slug"], l))
        if f.exists():
            return max(1, math.ceil(len(re.sub(r"<[^>]+>", " ", f.read_text(encoding="utf-8")).split()) / 200))
    return 0


def karte(lang, p, lead):
    t = T[lang]
    meta = '<time datetime="%s">%s</time>' % (p["date"], E(datum(p["date"], lang)))
    if lesezeit(lang, p):
        meta += " · " + E(t["mins"].format(n=lesezeit(lang, p)))
    return ('<a class="nt-card%s" href="/%s/blog/%s"><span class="nt-kicker">%s</span><h2>%s</h2><p class="nt-2">%s</p>'
            '<span class="nt-meta">%s</span></a>') % (" nt-lead" if lead else "", lang, p["slug"], E(t["series"].format(n=p["issue"])),
                                                    E(p["title"][lang]), E(p["summary"][lang] or t["follows"]), meta)


def uebersicht(lang):
    t = T[lang]
    eigene = [p for p in PUBLISHED if lang in sprachen(p)]
    if eigene:
        issue, date = eigene[0]["issue"], eigene[0]["date"]
        liste = "".join(karte(lang, p, i == 0) for i, p in enumerate(eigene))
    elif PUBLISHED:   # noch keine Übersetzung: auf das englische Original verweisen
        p = PUBLISHED[0]
        issue, date = p["issue"], p["date"]
        liste = '<a class="nt-card nt-lead" href="/en/blog/%s" hreflang="en"><span class="nt-kicker">%s</span><h2 lang="en">%s</h2><p>%s</p><span class="nt-meta">%s</span></a>' % (
            p["slug"], E(t["series"].format(n=p["issue"])), E(p["title"]["en"]), E(t["follows"]), E(t["orig"]))
    else:
        issue, date = 1, START
        liste = '<div class="nt-card nt-lead"><span class="nt-kicker">%s</span><h2>%s</h2></div>' % (   # Dario 28.12.: Satz „Zum Start …“ raus
            E(t["series"].format(n=1)), E(t["start"]))
    main = (
        '<section class="nt-mast"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/%s/">Home</a> <span>›</span> <span>Blog</span></nav>'
        '<h1>Prossimo Tech Blog</h1><p class="nt-dateline"><span>%s</span><time datetime="%s">%s</time></p><p class="nt-standfirst">%s</p><p class="nt-weekly">%s</p></div></section>'
        '<section class="nt-front"><div class="wrap"><div class="nt-list">%s</div>'
        '<div class="nt-sub"><h2>Prossimo Tech Blog Newsletter</h2><p>%s</p>%s</div>'
        '<p class="nt-feed"><a href="/en/blog/feed.xml">%s</a></p></div></section>'
    ) % (lang, E(t["issue"].format(n=issue)), date, E(datum(date, lang)), E(t["tagline"]), E(t["weekly"]), liste, E(t["brief_tag"]), brief_knopf(lang), E(t["rss"]))
    seite(lang, "blog/", "blog/index.html", "Prossimo Tech Blog | Prossimo Business Solutions", t["desc"], main, not LIVE, "Blog")


def bild_tag(p, x, lang, klasse, lazy=True):
    """Titelbild oder Grafik eines Artikels (Dateien in assets/blog/<slug>/, kopiert von einlesen.py). Alternativtext in der Sprache, sonst Englisch."""
    alt = x.get("alt", {}).get(lang) or x.get("alt", {}).get("en", "")
    return ('<figure class="%s" style="margin:28px 0"><img src="/assets/blog/%s/%s?v=%s" width="%d" height="%d"%s alt="%s" style="display:block;width:100%%;height:auto;border-radius:12px"></figure>'
            % (klasse, E(p["slug"]), E(x["datei"]), E(x.get("sha256", "")[:8]), x["width"], x["height"], ' loading="lazy"' if lazy else "", E(alt)))


def mit_bildern(p, body, lang):
    """[[grafik:n]] im Text durch die Grafik ersetzen; Platzhalter ohne Grafik verschwinden, Grafiken ohne Platzhalter kommen ans Ende."""
    grafiken = (p.get("bild") or {}).get("grafiken", [])
    benutzt = set()

    def ersetzen(m):
        n = int(m[1])
        if not 0 < n <= len(grafiken) or n in benutzt:
            return ""
        benutzt.add(n)
        return bild_tag(p, grafiken[n - 1], lang, "nt-grafik")

    body = re.sub(r"<p>\[\[grafik:(\d)\]\]</p>\n?|\[\[grafik:(\d)\]\]", lambda m: ersetzen((m[0], m[1] or m[2])), body)
    return body + "".join(bild_tag(p, g, lang, "nt-grafik") for i, g in enumerate(grafiken, 1) if i not in benutzt)


def artikel(lang, p):
    t = T[lang]
    ph = p["status"] != "published"
    title = p["title"][lang]
    quelle = HERE / "posts" / ("%s.%s.html" % (p["slug"], lang))
    take = p["take"].get(lang)
    if quelle.exists():
        body = quelle.read_text(encoding="utf-8")
    elif ph:
        body = '<div class="nt-ph"><p>%s</p></div>' % E(t["ph_text"] + ("" if lang == "en" else " " + t["follows"]))
    elif lang != "en":
        body = '<p>%s <a href="/en/blog/%s" hreflang="en">%s</a></p>' % (E(t["follows"]), p["slug"], E(t["orig"]))
    else:
        raise SystemExit("Text fehlt: %s" % quelle)
    body = mit_bildern(p, body, lang)
    cover = (p.get("bild") or {}).get("cover")
    if take:
        meinung = '<aside class="nt-take"><h2>%s</h2>%s</aside>' % (E(t["take"]), "".join("<p>%s</p>" % E(a) for a in take))
    elif ph:
        meinung = '<aside class="nt-take"><h2>%s</h2><p>%s</p></aside>' % (E(t["take"]), E(t["ph_take"]))
    else:
        meinung = ""
    lis = "".join('<li><a href="%s" target="_blank" rel="noopener">%s</a><small>%s · %s</small></li>'
                  % (E(s["url"]), E(s["title"]), E(s["source"]), E(datum(s["date"], lang))) for s in p["sources"] if re.match(r"https?://", s["url"]))
    if not lis and ph:
        lis = "<li><small>%s</small></li>" % E(t["ph_src"])
    lesen = '<section class="nt-read"><h2>%s</h2><ul>%s</ul></section>' % (E(t["read"]), lis) if lis else ""
    main = (
        '<article class="nt-art"><div class="nt-col">'
        '<nav class="crumbs" aria-label="Breadcrumb"><a href="/{lang}/">Home</a> <span>›</span> <a href="/{lang}/blog/">Blog</a></nav>'
        '<span class="nt-kicker">{series}</span><h1>{title}</h1><p class="nt-meta">{by} · <time datetime="{iso}">{date}</time></p>{cover}'
        '<div class="nt-body">{body}{take}</div>{read}'
        '<div class="nt-author"><b>Dario Della Porta</b><p>{author}</p><a href="{li}" target="_blank" rel="noopener">LinkedIn</a></div>'
        '<div class="nt-sub"><h2>Prossimo Tech Blog Newsletter</h2><p>{tag}</p>{knopf}</div></div></article>'
    ).format(lang=lang, series=E(t["series"].format(n=p["issue"])), title=E(title), by=E(t["by"]), iso=p["date"], date=E(datum(p["date"], lang)),
             body=body, take=meinung, read=lesen, author=E(t["author"]), li=LINKEDIN, tag=E(t["brief_tag"]), knopf=brief_knopf(lang),
             cover="")   # Dario 30.12.2026: Titelbild nicht auf der Artikelseite (Titel stand sonst zweimal), nur als Vorschaubild beim Teilen (og:image)
    seite(lang, "blog/" + p["slug"], "blog/%s.html" % p["slug"], title + " | Prossimo Tech Blog", p["summary"][lang] or t["desc"], main, ph or not LIVE, "Blog", "article", sprachen(p),
          "/assets/blog/%s/%s?v=%s" % (p["slug"], cover["datei"], cover.get("sha256", "")[:8]) if cover else None)


DANKE_SLUG = {"de": "danke", "en": "thanks", "fr": "merci", "it": "grazie"}


def danke(lang):
    """Seite nach dem Bestätigungs-Klick (Double-Opt-in). Immer noindex, nicht in der Sitemap.
    Ab 14.1.2027 00:00 Europe/Paris (erster Newsletter) wechselt der Datums-Satz."""
    t = T[lang]
    main = (
        '<section class="nt-art"><div class="nt-col" style="text-align:center"><h1>%s</h1>'
        '<p class="lead" id="nl-datum" data-next="%s">%s</p>'
        "<script>if(Date.now()>=Date.parse('2027-01-14T00:00:00+01:00')){var d=document.getElementById('nl-datum');d.textContent=d.getAttribute('data-next')}</script>"
        '<p class="nt-ai">%s</p><p style="margin-top:28px"><a class="pill" href="/%s/blog/">%s</a></p></div></section>'
    ) % (E(t["thx_h"]), E(t["thx_next"]), E(t["thx_first"]), E(t["thx_more"]), lang, E(t["thx_btn"]))
    slug = DANKE_SLUG[lang]
    seite(lang, "blog/" + slug, "blog/%s.html" % slug, t["thx_h"] + " | Prossimo Tech Blog", t["thx_more"], main, True, "Blog")
    # Sprachlinks zeigen auf die Danke-Seite der jeweiligen Sprache (eigene Adresse je Sprache)
    f = SITE / lang / "blog" / ("%s.html" % slug)
    h = f.read_text(encoding="utf-8")
    for l in LANGS:
        if l != lang:
            h = h.replace("/%s/blog/%s\"" % (l, slug), "/%s/blog/%s\"" % (l, DANKE_SLUG[l]))
    f.write_text(h, encoding="utf-8")


def menue():
    """Menüpunkt "Blog" nach den Preisen: Kopfmenü, Fuß, Handy-Menü und Befehlsleiste. Beliebig oft wiederholbar."""
    for lang in LANGS:
        for f in sorted((SITE / lang).glob("*.html")):
            h = alt = f.read_text(encoding="utf-8")
            h = re.sub(r'(<li><a href="pricing"[^>]*>[^<]*</a></li>)(?!<li><a href="blog/")', r'\1<li><a href="blog/">Blog</a></li>', h)
            h = re.sub(r'(<a href="pricing"[^>]*>[^<]*</a>)(<a href="contact")', r'\1<a href="blog/">Blog</a>\2', h)
            h = re.sub(r'(\{"l": "[^"]*", "u": "pricing", "k": ""\})(?!, \{"l": "Blog")', r'\1, {"l": "Blog", "u": "blog/", "k": ""}', h)
            if h != alt:
                f.write_text(h, encoding="utf-8")


def startseite(lang):
    """Hinweis oben im Kopfbereich und Abschnitt nach der Referenzzeile; zwischen Markern, damit wiederholbar."""
    t = T[lang]
    f = SITE / lang / "index.html"
    h = f.read_text(encoding="utf-8")
    h = re.sub(r"<!--(notes|blog):(\w+)-->.*?<!--/\1:\2-->", "", h, flags=re.S)
    block = lambda name, inhalt: "<!--blog:%s-->%s<!--/blog:%s-->" % (name, inhalt, name)
    h = h.replace('</head>', block("css", '<link rel="stylesheet" href="../assets/blog.css?v=20261228f">') + '</head>', 1)
    # 30.12.2026 (Dario): nach dem Start zeigt das Feld den neuesten Artikel und führt direkt hin (vorher stand dort weiter „erscheint am 1. Januar“)
    eigene = [p for p in PUBLISHED if lang in sprachen(p)]
    neu, ziel_lang = (eigene[0], lang) if eigene else ((PUBLISHED[0], "en") if PUBLISHED else (None, lang))
    if neu:
        satz, href = t["latest"].format(t=neu["title"][ziel_lang]), ("blog/%s" % neu["slug"] if ziel_lang == lang else "/en/blog/%s" % neu["slug"])
    else:
        satz, href = t["start"], "blog/"
    h = h.replace('<div class="txt">\n<h1', '<div class="txt">' + block("pill", '<a class="hero-pill" href="%s">%s</a>' % (href, E(satz))) + '\n<h1', 1)
    teaser = ('<section class="sec tight"><div class="wrap n"><div class="nt-teaser rv"><span class="nt-kicker">Prossimo Tech Blog</span><h2 class="h2">%s</h2>'
              '<p class="lead">%s</p><p class="nt-brief"><b>Prossimo Tech Blog Newsletter.</b> %s</p><div class="ctas">%s<a class="lnk" href="blog/">%s</a></div></div></div></section>') % (
        E(satz), E(t.get("tagline_start", t["tagline"])), E(t["brief_tag"]), brief_knopf(lang), E(t["open"]))   # Startseite siezt (Dario 30.12.)
    h, n = re.subn(r'(<section class="dk trust".*?</section>)', lambda m: m[1] + block("teaser", teaser), h, count=1, flags=re.S)
    assert n == 1 and "blog:pill" in h, "Startseite %s: Einfügestelle fehlt" % lang
    h = re.sub(r'(<script src="\.\./assets/site\.js(?:\?v=[^"]*)?"></script>)', lambda m: m[1] + block("js", fenster(lang) + SKRIPTE), h, count=1)
    f.write_text(h, encoding="utf-8")


def feed():
    (SITE / "en" / "blog").mkdir(exist_ok=True)
    items = ""
    for p in PUBLISHED:
        url = "%s/en/blog/%s" % (BASE, p["slug"])
        when = dt.datetime.combine(dt.date.fromisoformat(p["date"]), dt.time(12), ZoneInfo("Europe/Paris"))
        items += "<item><title>%s</title><link>%s</link><guid isPermaLink=\"true\">%s</guid><pubDate>%s</pubDate><description>%s</description></item>\n" % (
            E(p["title"]["en"]), url, url, format_datetime(when), E(p["summary"]["en"]))
    (SITE / "en" / "blog" / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n<channel>\n'
        "<title>Prossimo Tech Blog</title>\n<link>%s/en/blog/</link>\n<description>%s</description>\n<language>en</language>\n"
        '<atom:link href="%s/en/blog/feed.xml" rel="self" type="application/rss+xml"/>\n%s</channel>\n</rss>\n'
        % (BASE, E(T["en"]["tagline"]), BASE, items), encoding="utf-8")


def sitemap():
    sm = SITE / "sitemap.xml"
    s = re.sub(r"<url><loc>[^<]*/(?:notes|blog)/[^<]*</loc>.*?</url>\n?", "", sm.read_text(encoding="utf-8"))
    add = ""
    for pfad, stand, langs in [("blog/", "2026-12-27", LANGS)] + [("blog/" + p["slug"], p["date"], sprachen(p)) for p in PUBLISHED]:
        alt = "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s/%s/%s"/>' % (l, BASE, l, pfad) for l in langs)
        add += "".join("<url><loc>%s/%s/%s</loc><lastmod>%s</lastmod><priority>0.6</priority>%s</url>\n" % (BASE, l, pfad, stand, alt) for l in langs)
    sm.write_text(s.replace("</urlset>", add + "</urlset>"), encoding="utf-8")


if __name__ == "__main__":
    menue()
    for lang in LANGS:
        uebersicht(lang)
        for p in POSTS:
            if lang in sprachen(p):
                artikel(lang, p)
        startseite(lang)
        danke(lang)
    feed()
    sitemap()
    print("fertig: live=%s, veröffentlicht=%d" % (LIVE, len(PUBLISHED)))
