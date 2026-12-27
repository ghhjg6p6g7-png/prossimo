#!/usr/bin/env python3
"""Erzeugt /{sprache}/notes/, die Artikelseiten, den RSS-Feed, den Hinweis auf der Startseite und die Sitemap-Einträge.
Aufruf im Repo:  python3 tools/notes/gen.py
Kopf, Navigation und Fuß kommen aus {sprache}/contact.html. Beliebig oft wiederholbar.
Artikeltext: tools/notes/posts/<slug>.<sprache>.html (nur <p>, <h2>, <ul> ...). Daten: posts.json."""
import datetime as dt
import html
import json
import posixpath
import re
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from texts import LANGS, LOCALE, MONTHS, T

HERE = Path(__file__).resolve().parent
SITE = HERE.parent.parent
BASE = "https://www.prossimo-solutions.com"
LINKEDIN = "https://www.linkedin.com/in/dariodellaporta/"
E = html.escape
DATA = json.loads((HERE / "posts.json").read_text(encoding="utf-8"))
LIVE = DATA["live"] is True
PUBLISHED = sorted((p for p in DATA["posts"] if p["status"] == "published"), key=lambda p: p["date"], reverse=True)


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
    priv = E(t["priv"]).replace("{p}", '<span class="br-provider">%s</span>' % E(t["tbd"]))
    return (
        '<dialog class="br" id="brief" aria-labelledby="brief-h">'
        '<button type="button" class="br-x" aria-label="%(close)s">×</button>'
        '<h2 id="brief-h">The Prossimo Brief</h2><p class="br-tag">%(brief_tag)s</p>'
        '<form novalidate data-ok="%(ok)s" data-err="%(err)s" data-req="%(req)s">'
        '<label class="br-l" for="brief-mail">%(email)s</label><input id="brief-mail" type="email" autocomplete="email" maxlength="254" disabled>'
        '<label class="br-ok"><input type="checkbox" disabled><span>%(consent)s</span></label>'
        '<button class="pill" type="submit" data-on="%(send)s" disabled>%(soon)s</button>'
        '<p class="br-msg" role="status" aria-live="polite"></p></form>'
        % {k: E(v) for k, v in t.items()}
    ) + '<p class="br-priv">%s <a href="/%s/privacy">%s</a></p></dialog>' % (priv, lang, E(t["privacy"]))


def brief_knopf(lang, klasse="pill"):
    return '<button type="button" class="%s" data-brief hidden>%s</button>' % (klasse, E(T[lang]["brief_btn"]))


SKRIPTE = '<script src="/assets/newsletter-config.js"></script><script src="/assets/newsletter.js"></script>'


def seite(lang, pfad, datei, title, desc, main, noindex, crumb, og_type="website"):
    """pfad: URL ohne Sprache, z. B. 'notes/' oder 'notes/first-note'."""
    h = (SITE / lang / "contact.html").read_text(encoding="utf-8")
    url = "%s/%s/%s" % (BASE, lang, pfad)
    h = re.sub(r"<title>.*?</title>", lambda m: "<title>%s</title>" % E(title), h, count=1)
    for attr, wert in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc),
                       ('property="og:url"', url), ('property="og:locale"', LOCALE[lang]), ('property="og:type"', og_type)):
        h = re.sub(r'<meta %s content=".*?">' % attr, lambda m: '<meta %s content="%s">' % (attr, E(wert)), h, count=1)
    h = re.sub(r'<meta name="robots" content=".*?">', '<meta name="robots" content="%s">' % ("noindex,follow" if noindex else "index,follow"), h, count=1)
    h = re.sub(r'<link rel="canonical" href=".*?">', '<link rel="canonical" href="%s">' % url, h, count=1)
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s/%s/%s">' % (l, BASE, l, pfad) for l in LANGS)
    alt += '<link rel="alternate" hreflang="x-default" href="%s/en/%s">' % (BASE, pfad)
    h = re.sub(r'(<link rel="alternate" hreflang=".*?">)+', alt, h, count=1)
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "%s/%s/" % (BASE, lang)},
        {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}
    h = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "BreadcrumbList".*?</script>',
               lambda m: '<script type="application/ld+json">%s</script>' % json.dumps(bc, ensure_ascii=False), h, count=1, flags=re.S)
    h = h.replace(' aria-current="page"', "")
    for l in LANGS:  # Sprachwahl, Fuß, Befehlsleiste: dieselbe Seite in der anderen Sprache
        h = h.replace('"../%s/contact"' % l, '"/%s/%s"' % (l, pfad))
    h = re.sub(r'<main id="main">.*?</main>', lambda m: '<main id="main">%s</main>' % main, h, count=1, flags=re.S)
    h = re.sub(r'\b(href|src)="([^"]*)"', lambda m: '%s="%s"' % (m[1], absolut(m[2], lang)), h)
    h = re.sub(r'"u": "([^"]*)"', lambda m: '"u": "%s"' % absolut(m[1], lang), h)
    extra = '<link rel="stylesheet" href="/assets/notes.css"><link rel="alternate" type="application/rss+xml" title="Prossimo Notes" href="/en/notes/feed.xml">'
    h = h.replace('<link rel="stylesheet" href="/assets/site.css">', '<link rel="stylesheet" href="/assets/site.css">' + extra, 1)
    h = h.replace('<script id="i18n"', fenster(lang) + '<script id="i18n"', 1)
    h = h.replace('<script src="/assets/site.js"></script>', '<script src="/assets/site.js"></script>' + SKRIPTE, 1)
    ziel = SITE / lang / datei
    ziel.parent.mkdir(exist_ok=True)
    ziel.write_text(h, encoding="utf-8")


def uebersicht(lang):
    t = T[lang]
    if PUBLISHED:
        liste = "".join(
            '<a class="nt-card" href="/%s/notes/%s"><span class="nt-meta">%s</span><h2>%s</h2><p>%s</p></a>'
            % (lang, p["slug"], E(datum(p["date"], lang)), E(p["title"][lang]), E(p["summary"][lang] or t["follows"])) for p in PUBLISHED)
    else:
        liste = '<div class="nt-card"><span class="nt-kicker">%s</span><h2>%s</h2><p>%s</p></div>' % (
            E(t["series"].format(n=1)), E(t["start"]), E(t["when"]))
    liste += '<div class="nt-card"><h2>The Prossimo Brief</h2><p>%s</p><div class="ctas">%s</div></div>' % (E(t["brief_tag"]), brief_knopf(lang))
    main = (
        '<section class="hero dk"><div class="wrap n" style="text-align:center"><nav class="crumbs h-anim" style="justify-content:center" aria-label="Breadcrumb">'
        '<a href="/%s/">Home</a> <span>›</span> <span>Notes</span></nav><h1 class="h1 h-anim" style="animation-delay:.1s">Notes.</h1>'
        '<p class="lead h-anim" style="animation-delay:.3s;margin:22px auto 0;max-width:620px">%s</p></div></section>'
        '<section class="sec tight lt"><div class="wrap"><div class="nt-list">%s</div><p class="nt-feed"><a href="/en/notes/feed.xml">%s</a></p></div></section>'
    ) % (lang, E(t["tagline"]), liste, E(t["rss"]))
    seite(lang, "notes/", "notes/index.html", "Notes | Prossimo Business Solutions", t["desc"], main, not LIVE, "Notes")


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
        body = '<p>%s <a href="/en/notes/%s" hreflang="en">%s</a></p>' % (E(t["follows"]), p["slug"], E(t["orig"]))
    else:
        raise SystemExit("Text fehlt: %s" % quelle)
    if take:
        meinung = '<aside class="nt-take"><h2>%s</h2>%s</aside>' % (E(t["take"]), "".join("<p>%s</p>" % E(a) for a in take))
    elif ph:
        meinung = '<aside class="nt-take"><h2>%s</h2><p>%s</p></aside>' % (E(t["take"]), E(t["ph_take"]))
    else:
        meinung = ""
    lis = "".join('<li><a href="%s" target="_blank" rel="noopener">%s</a><small>%s · %s</small></li>'
                  % (E(s["url"]), E(s["title"]), E(s["source"]), E(datum(s["date"], lang))) for s in p["sources"])
    if not lis and ph:
        lis = "<li><small>%s</small></li>" % E(t["ph_src"])
    lesen = '<section class="nt-read"><h2>%s</h2><ul>%s</ul></section>' % (E(t["read"]), lis) if lis else ""
    main = (
        '<article class="nt-art"><div class="nt-col">'
        '<nav class="crumbs" aria-label="Breadcrumb"><a href="/{lang}/">Home</a> <span>›</span> <a href="/{lang}/notes/">Notes</a></nav>'
        '<span class="nt-kicker">{series}</span><h1>{title}</h1><p class="nt-meta">{by} · <time datetime="{iso}">{date}</time></p>'
        '<div class="nt-body">{body}{take}</div>{read}<p class="nt-ai">{ai}</p>'
        '<div class="nt-author"><b>Dario Della Porta</b><p>{author}</p><a href="{li}" target="_blank" rel="noopener">LinkedIn</a></div>'
        '<div class="nt-sub"><h2>The Prossimo Brief</h2><p>{tag}</p>{knopf}</div></div></article>'
    ).format(lang=lang, series=E(t["series"].format(n=p["issue"])), title=E(title), by=E(t["by"]), iso=p["date"], date=E(datum(p["date"], lang)),
             body=body, take=meinung, read=lesen, ai=E(t["ai"]), author=E(t["author"]), li=LINKEDIN, tag=E(t["brief_tag"]), knopf=brief_knopf(lang))
    seite(lang, "notes/" + p["slug"], "notes/%s.html" % p["slug"], title + " | Prossimo Notes", p["summary"][lang] or t["desc"], main, ph or not LIVE, "Notes", "article")


def startseite(lang):
    """Hinweis oben im Kopfbereich und Abschnitt nach der Referenzzeile; zwischen Markern, damit wiederholbar."""
    t = T[lang]
    f = SITE / lang / "index.html"
    h = f.read_text(encoding="utf-8")
    h = re.sub(r"<!--notes:(\w+)-->.*?<!--/notes:\1-->", "", h, flags=re.S)
    block = lambda name, inhalt: "<!--notes:%s-->%s<!--/notes:%s-->" % (name, inhalt, name)
    h = h.replace('</head>', block("css", '<link rel="stylesheet" href="../assets/notes.css">') + '</head>', 1)
    h = h.replace('<div class="txt">\n<h1', '<div class="txt">' + block("pill", '<a class="hero-pill" href="notes/">%s</a>' % E(t["start"])) + '\n<h1', 1)
    teaser = ('<section class="sec tight"><div class="wrap n"><div class="nt-teaser rv"><span class="nt-kicker">Notes</span><h2 class="h2">%s</h2>'
              '<p class="lead">%s</p><div class="ctas">%s<a class="lnk" href="notes/">%s</a></div></div></div></section>') % (
        E(t["start"]), E(t["tagline"] + " " + t["when"]), brief_knopf(lang), E(t["open"]))
    h, n = re.subn(r'(<section class="dk trust".*?</section>)', lambda m: m[1] + block("teaser", teaser), h, count=1, flags=re.S)
    assert n == 1 and "notes:pill" in h, "Startseite %s: Einfügestelle fehlt" % lang
    h = h.replace('<script src="../assets/site.js"></script>', '<script src="../assets/site.js"></script>' + block("js", fenster(lang) + SKRIPTE), 1)
    f.write_text(h, encoding="utf-8")


def feed():
    items = ""
    for p in PUBLISHED:
        url = "%s/en/notes/%s" % (BASE, p["slug"])
        when = dt.datetime.combine(dt.date.fromisoformat(p["date"]), dt.time(12), ZoneInfo("Europe/Paris"))
        items += "<item><title>%s</title><link>%s</link><guid isPermaLink=\"true\">%s</guid><pubDate>%s</pubDate><description>%s</description></item>\n" % (
            E(p["title"]["en"]), url, url, format_datetime(when), E(p["summary"]["en"]))
    (SITE / "en" / "notes" / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n<channel>\n'
        "<title>Prossimo Notes</title>\n<link>%s/en/notes/</link>\n<description>%s</description>\n<language>en</language>\n"
        '<atom:link href="%s/en/notes/feed.xml" rel="self" type="application/rss+xml"/>\n%s</channel>\n</rss>\n'
        % (BASE, E(T["en"]["tagline"]), BASE, items), encoding="utf-8")


def sitemap():
    sm = SITE / "sitemap.xml"
    s = re.sub(r"<url><loc>[^<]*/notes/[^<]*</loc>.*?</url>\n?", "", sm.read_text(encoding="utf-8"))
    add = ""
    for pfad, stand in [("notes/", "2026-12-27")] + [("notes/" + p["slug"], p["date"]) for p in PUBLISHED]:
        alt = "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s/%s/%s"/>' % (l, BASE, l, pfad) for l in LANGS)
        add += "".join("<url><loc>%s/%s/%s</loc><lastmod>%s</lastmod><priority>0.6</priority>%s</url>\n" % (BASE, l, pfad, stand, alt) for l in LANGS)
    sm.write_text(s.replace("</urlset>", add + "</urlset>"), encoding="utf-8")


if __name__ == "__main__":
    for lang in LANGS:
        uebersicht(lang)
        for p in DATA["posts"]:
            artikel(lang, p)
        startseite(lang)
    feed()
    sitemap()
    print("fertig: live=%s, veröffentlicht=%d" % (LIVE, len(PUBLISHED)))
