#!/usr/bin/env python3
"""Writes the six hand-made pages (home, contact, 404; English and Arabic)
from tools/site_text.py, so the two languages are the same markup tag for tag.
The generated legal pages come from the app repo (tool/build_legal.py), not here.

    python3 -I tools/build-pages.py
"""
import html, pathlib, re, struct, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import site_text as ST  # noqa: E402

esc = lambda s: html.escape(s, quote=False)
qesc = lambda s: html.escape(s, quote=True)

OPENER = ('<div class="opener" aria-hidden="true"><svg viewBox="0 0 16 16" width="16" height="16">'
          '<rect x="2.56" y="2.56" width="10.88" height="10.88"/>'
          '<rect x="2.56" y="2.56" width="10.88" height="10.88" transform="rotate(45 8 8)"/></svg></div>')

FONTS = {'en': ['amiri-latin', 'inter-latin'], 'ar': ['amiri-arabic', 'naskh-arabic', 'inter-latin']}


def webp_size(path):
    if not path.exists():
        return 720, 1440  # placeholder until the capture pass; check-site.py fails on the missing file
    b = path.read_bytes()[:40]
    if b[12:16] == b'VP8 ':
        w, h = struct.unpack('<HH', b[26:30]); return w & 0x3fff, h & 0x3fff
    if b[12:16] == b'VP8L':
        v = struct.unpack('<I', b[21:25])[0]; return (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
    return (int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1)


def paths(lang, kind):
    """(asset prefix, link prefix to home, own dir)"""
    if kind == '404': return '/salahnow/', '/salahnow/', '/salahnow/'
    return ('', '', '') if lang == 'en' else ('../', '', '')


def head(lang, kind, title, desc, canon=None, theme=('#F2F2F7', '#0B1626')):
    a = paths(lang, kind)[0]
    ar = lang == 'ar'
    h = [f'<!DOCTYPE html>\n<html lang="{lang}"{" dir=\"rtl\"" if ar else ""}>\n<head>',
         '<meta charset="UTF-8">',
         '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
         f'<title>{esc(title)}</title>',
         f'<meta name="description" content="{qesc(desc)}">',
         '<meta name="color-scheme" content="light dark">',
         f'<meta name="theme-color" content="{theme[0]}" media="(prefers-color-scheme: light)">',
         f'<meta name="theme-color" content="{theme[1]}" media="(prefers-color-scheme: dark)">',
         f'<meta http-equiv="Content-Security-Policy" content="{ST.CSP}">']
    if kind == '404': h.append('<meta name="robots" content="noindex">')
    h += [f'<link rel="icon" type="image/png" sizes="512x512" href="{a}logo.png">',
          f'<link rel="apple-touch-icon" href="{a}logo-180.png">']
    if canon: h.append(f'<link rel="canonical" href="{canon}">')
    return h


def tail_head(lang, kind):
    a = paths(lang, kind)[0]
    h = [f'<link rel="preload" href="{a}fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>'
         for f in FONTS[lang]]
    h.append(f'<link rel="stylesheet" href="{a}site.css">')
    return h


def masthead(lang, kind, page):
    """page: file name the other-language link points to."""
    t = ST.T[lang]
    if kind == '404':
        home = '/salahnow/' + ('ar/' if lang == 'ar' else '')
        other = '/salahnow/' + ('' if lang == 'ar' else 'ar/') + '404.html'
        cur = ''
    else:
        home = 'index.html'
        other = ('../' if lang == 'ar' else 'ar/') + page
        cur = ' aria-current="page"' if (kind == 'home') else ''
    ol = 'en' if lang == 'ar' else 'ar'
    oname = 'English' if lang == 'ar' else 'العربية'
    return (f'<a class="skip" href="#main">{esc(t["skip"])}</a>\n<header class="masthead">\n'
            f'  <a class="wordmark" href="{home}"{cur}>{ST.NAME}</a>\n'
            f'  <a class="switch" href="{other}" lang="{ol}" hreflang="{ol}">{oname}</a>\n</header>')


def colophon(lang, kind, page, badge):
    t = ST.T[lang]
    if kind == '404':
        root = '/salahnow/'; own = root + ('ar/' if lang == 'ar' else '')
        en, ar = root + '404.html', root + 'ar/404.html'
        links = [own + 'privacy.html', own + 'terms.html', own + 'contact.html', own + 'masjids.html']
    else:
        links = ['privacy.html', 'terms.html', 'contact.html', 'masjids.html']
        en = ('../' if lang == 'ar' else '') + page
        ar = ('' if lang == 'ar' else 'ar/') + page
    cur = lambda l: ' aria-current="true"' if l == lang else ''
    cp = ' aria-current="page"' if (kind == 'contact') else ''
    out = ['<footer class="colophon">',
           '  <div class="lang">',
           f'    <a href="{en}" lang="en" hreflang="en"{cur("en")}>English</a>',
           '    <span aria-hidden="true">·</span>',
           f'    <a href="{ar}" lang="ar" hreflang="ar"{cur("ar")}>العربية</a>',
           '  </div>', '  <ul role="list">']
    for i, (href, name) in enumerate(zip(links, t['links'])):
        out.append(f'    <li><a href="{href}"{cp if i == 2 else ""}>{esc(name)}</a></li>')
    out += ['  </ul>', '  <div class="rule" aria-hidden="true"></div>',
            f'  <p>{esc(t["colophon"])}</p>', f'  <p><bdi>{esc(t["copy"])}</bdi></p>']
    if badge: out.append(f'  <p>{esc(t["tm"])}</p>')
    out.append('</footer>')
    return '\n'.join(out)


def badge_link(lang, size_attr=True):
    t = ST.T[lang]
    href = ST.PLAY + ('&amp;hl=ar' if lang == 'ar' else '')
    w = round(60 * 238.96 / 70.87)
    return (f'<a class="badge" href="{href}"><img src="img/google-play-badge-{lang}.svg" '
            f'width="{w}" height="60" alt="{qesc(t["badge_alt"])}"></a>')


def plate(lang, i, first=False):
    t = ST.T[lang]; stem = ST.PLATES[i]
    w, h = webp_size(ROOT / ('ar/' if lang == 'ar' else '') / f'img/{stem}-720.webp')
    if first: sizes = '(min-width:900px) 320px, min(100vw - 40px, 280px)'
    else: sizes = '(min-width:900px) 240px, min(100vw - 80px, 280px)'
    load = 'loading="eager" fetchpriority="high"' if first else 'loading="lazy" decoding="async"'
    return (f'<figure class="plate">\n  <span class="phone"><img src="img/{stem}-720.webp" srcset="img/{stem}-480.webp 480w, '
            f'img/{stem}-720.webp 720w, img/{stem}-960.webp 960w"\n        sizes="{sizes}" width="{w}" '
            f'height="{h}" alt="{qesc(t["alts"][i])}" {load}></span>\n  <figcaption>{esc(t["captions"][i])}</figcaption>\n</figure>')


def now_header(lang):
    """The home page's header: the app's Now header (blueprint 3.2)."""
    t = ST.T[lang]; a = paths(lang, 'home')[0]
    other = ('../' if lang == 'ar' else 'ar/') + 'index.html'
    ol = 'en' if lang == 'ar' else 'ar'
    oname = 'English' if lang == 'ar' else 'العربية'
    return (f'<a class="skip" href="#main">{esc(t["skip"])}</a>\n<header class="now brand end-fajr">\n'
            f'  <div class="now-bar">\n    <img class="mark" src="{a}logo.webp" width="512" height="512" alt="">\n'
            f'    <a class="pill" href="{other}" lang="{ol}" hreflang="{ol}">{oname}</a>\n  </div>\n'
            f'  <div class="now-body">\n    <div class="now-text">\n      <h1>{ST.NAME}</h1>\n'
            f'      <p class="lede">{esc(t["lede"])}</p>\n      <p class="support">{esc(t["support"])}</p>\n'
            f'      {badge_link(lang)}\n    </div>\n    {plate(lang, 0, True)}\n  </div>\n</header>')


def rows(items, cls='rows'):
    return (f'<ul class="{cls}" role="list">\n' +
            '\n'.join(f'  <li>{x}</li>' for x in items) + '\n</ul>')


INFO_SVG = ('<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.2"/>'
            '<path d="M12 11v6M12 7.6v.2"/></svg>')
TICK_ON = ('<svg class="tick on" viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="18"/>'
           '<path d="M10.5 18.5l5 5 10-11"/></svg>')
TICK_OFF = '<svg class="tick" viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="17"/></svg>'
END = {'qibla': 'end-asr', 'learn': 'end-asr', 'record': 'end-maghrib'}  # the day moves on down the page


def chapter(lang, cid, ti, key, pi):
    t = ST.T[lang]; name = t['toc'][ti]
    if key == 'privacy':
        p = t['privacy']
        text = [f'<details class="info">\n  <summary><span class="lede">{esc(p["lede"])}</span>{INFO_SVG}</summary>\n'
                f'  <p>{esc(p["p1"])}</p>\n</details>',
                f'<p>{esc(p["p2"])}</p>',
                rows([esc(r) for r in p['rows']]), f'<p>{esc(p["p3"])}</p>',
                f'<p class="link-line"><a href="privacy.html">{esc(p["link"])}</a></p>']
    elif key == 'reading':
        *plain, (pre, link) = t['reading']
        text = [rows([esc(x) for x in plain] + [f'<span>{esc(pre)}<a href="contact.html">{esc(link)}</a></span>'])]
    elif key == 'record':
        items = [esc(x) for x in t[key]]
        items[0] += TICK_ON; items[1] += TICK_OFF  # the two states of a prayer in the record
        text = [rows(items)]
    else:
        text = [rows([esc(x) for x in t[key]])]
    out = [f'<section class="chapter{"" if pi is not None else " plain"}" aria-labelledby="{cid}">',
           f'<h2 class="opener" id="{cid}">{esc(name)}</h2>']
    if pi is not None:
        out += ['<div class="tile">', '<div class="tile-text">', *text, '</div>',
                '<div class="' + ' '.join(['band', 'brand'] + ([END[cid]] if cid in END else [])) + '">',
                plate(lang, pi), '</div>', '</div>']
    else:
        out += text
    out.append('</section>')
    return '\n'.join(out)


def home(lang):
    t = ST.T[lang]; ar = lang == 'ar'
    pre = 'ar/' if ar else ''
    canon = f'{ST.SITE}/{pre}'
    card = f'{ST.SITE}/{pre}share-card.jpg'
    h = head(lang, 'home', t['title'], t['desc'], canon, theme=('#0F5C4A', '#13283F'))
    h += [f'<link rel="alternate" hreflang="en" href="{ST.SITE}/">',
          f'<link rel="alternate" hreflang="ar" href="{ST.SITE}/ar/">',
          f'<link rel="alternate" hreflang="x-default" href="{ST.SITE}/">',
          f'<meta property="og:title" content="{qesc(t["title"])}">',
          f'<meta property="og:description" content="{qesc(t["desc"])}">',
          '<meta property="og:type" content="website">',
          f'<meta property="og:url" content="{canon}">',
          f'<meta property="og:locale" content="{lang}">',
          f'<meta property="og:site_name" content="{ST.NAME}">',
          f'<meta property="og:image" content="{card}">',
          '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
          '<meta property="og:image:type" content="image/jpeg">',
          f'<meta property="og:image:alt" content="{qesc(t["og_alt"])}">',
          '<meta name="twitter:card" content="summary_large_image">',
          f'<meta name="twitter:title" content="{qesc(t["title"])}">',
          f'<meta name="twitter:description" content="{qesc(t["desc"])}">',
          f'<meta name="twitter:image" content="{card}">']
    h += tail_head(lang, 'home')
    ld = ('{\n  "@context": "https://schema.org",\n  "@type": "MobileApplication",\n'
          f'  "name": "{ST.NAME}",\n  "operatingSystem": "Android",\n  "applicationCategory": "LifestyleApplication",\n'
          f'  "description": "{t["desc"] if not ar else t["desc"]}",\n  "url": "{canon}",\n  "image": "{card}",\n'
          '  "author": {\n    "@type": "Organization",\n    "name": "Valeed Labs"\n  }\n}')
    h.append(f'<script type="application/ld+json">\n{ld}\n</script>')
    toc = ['<nav aria-labelledby="h-contents">', f'<h2 class="opener" id="h-contents">{esc(t["contents"])}</h2>',
           '<ol class="chips" role="list">']
    for cid, ti, _, _ in ST.CHAPTERS:
        toc.append(f'  <li><a href="#{cid}">{esc(t["toc"][ti])}</a></li>')
    toc += ['</ol>', '</nav>']
    body = [now_header(lang), '<main id="main" class="page">', '\n'.join(toc)]
    body += [chapter(lang, *c) for c in ST.CHAPTERS]
    body += ['<section class="closing">', '<div class="closing-inner">', f'<p>{esc(t["closing"])}</p>',
             badge_link(lang), '</div>', '</section>', '</main>', colophon(lang, 'home', 'index.html', True)]
    return '\n'.join(h) + '\n</head>\n<body>\n' + '\n'.join(body) + '\n</body>\n</html>\n'


def contact(lang):
    t = ST.T[lang]; c = t['contact']; pre = 'ar/' if lang == 'ar' else ''
    canon = f'{ST.SITE}/{pre}contact.html'
    h = head(lang, 'contact', c['title'], c['desc'], canon)
    h += [f'<link rel="alternate" hreflang="en" href="{ST.SITE}/contact.html">',
          f'<link rel="alternate" hreflang="ar" href="{ST.SITE}/ar/contact.html">'] + tail_head(lang, 'contact')
    body = [masthead(lang, 'contact', 'contact.html'), '<main id="main" class="wrap">',
            f'<h1>{esc(c["h1"])}</h1>', f'<p>{esc(c["p1"])}</p>',
            f'<a class="email" href="mailto:{ST.EMAIL}">{ST.EMAIL}</a>', f'<p>{esc(c["p2"])}</p>',
            f'<p class="link-line"><a href="privacy.html">{esc(c["link"])}</a></p>', '</main>',
            colophon(lang, 'contact', 'contact.html', False)]
    return '\n'.join(h) + '\n</head>\n<body class="plain">\n' + '\n'.join(body) + '\n</body>\n</html>\n'


def notfound(lang):
    t = ST.T[lang]; n = t['nf']
    h = head(lang, '404', n['title'], n['h1']) + tail_head(lang, '404')
    home = '/salahnow/' + ('ar/' if lang == 'ar' else '')
    body = [masthead(lang, '404', '404.html'), '<main id="main" class="wrap">',
            f'<h1>{esc(n["h1"])}</h1>', f'<p class="link-line"><a href="{home}">{esc(n["link"])}</a></p>', '</main>',
            colophon(lang, '404', '404.html', False)]
    note = ('<!-- A 404 is served at any depth, so its stylesheet, font and home links are absolute\n'
            '     (/salahnow/site.css, /salahnow/, /salahnow/ar/). If the site moves to its own domain, change these three paths. -->\n')
    return '\n'.join(h) + '\n</head>\n<body class="plain">\n' + note + '\n'.join(body) + '\n</body>\n</html>\n'


def main():
    out = {'index.html': home('en'), 'ar/index.html': home('ar'), 'contact.html': contact('en'),
           'ar/contact.html': contact('ar'), '404.html': notfound('en'), 'ar/404.html': notfound('ar')}
    for name, src in out.items():
        (ROOT / name).write_text(src, encoding='utf-8')
        print(f'wrote {name} ({len(src.encode()):,} B)')


if __name__ == '__main__':
    main()
