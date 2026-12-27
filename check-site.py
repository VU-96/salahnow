#!/usr/bin/env python3
"""Site acceptance check (blueprint section 8.2). Python standard library only,
no network. Run from anywhere; exits non-zero on any failure.

Missing plate images are expected until the phone capture pass has happened:
they fail loudly on purpose, and the site is not published in that state.
"""
import html, pathlib, re, struct, sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
import site_text as ST  # noqa: E402

PAGES = ['index.html', 'privacy.html', 'terms.html', 'contact.html', '404.html', 'masjids.html',
         'ar/index.html', 'ar/privacy.html', 'ar/terms.html', 'ar/contact.html', 'ar/404.html', 'ar/masjids.html']
VOID = {'meta', 'link', 'img', 'br', 'hr', 'input', 'source', 'area', 'base', 'col', 'wbr', 'embed', 'param', 'track'}
SITE = ST.SITE
problems = []


def fail(msg):
    problems.append(msg)


def webp_size(path):
    b = path.read_bytes()[:40]
    if b[:4] != b'RIFF' or b[8:12] != b'WEBP':
        return None
    kind = b[12:16]
    if kind == b'VP8 ':
        w, h = struct.unpack('<HH', b[26:30]); return w & 0x3fff, h & 0x3fff
    if kind == b'VP8L':
        v = struct.unpack('<I', b[21:25])[0]; return (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
    if kind == b'VP8X':
        return (int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1)
    return None


def svg_ratio(path):
    s = path.read_text(encoding='utf-8', errors='replace')
    m = re.search(r'viewBox="[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', s)
    return (float(m.group(1)), float(m.group(2))) if m else None


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.ids, self.h1, self.imgs, self.refs = [], [], 0, [], []
        self.meta, self.links, self.html_attrs, self.title = [], [], {}, ''
        self.errors, self._t = [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html': self.html_attrs = a
        if 'id' in a: self.ids.append(a['id'])
        if tag == 'h1': self.h1 += 1
        if tag == 'title': self._t = True
        if tag == 'meta': self.meta.append(a)
        if tag == 'link': self.links.append(a)
        if tag == 'img': self.imgs.append(a)
        for k in ('href', 'src'):
            if k in a and tag != 'link' or (tag == 'link' and k == 'href' and k in a):
                self.refs.append((tag, k, a[k], a))
        if 'srcset' in a:
            for part in a['srcset'].split(','):
                self.refs.append((tag, 'srcset', part.strip().split()[0], a))
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID: return
        if tag == 'title': self._t = False
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f'unexpected </{tag}> (open: {self.stack[-3:]})'); return
        self.stack.pop()

    def handle_data(self, d):
        if self._t: self.title += d

    def close(self):
        super().close()
        if self.stack: self.errors.append(f'unclosed: {self.stack}')


parsed = {}
for name in PAGES:
    path = ROOT / name
    if not path.exists():
        fail(f'{name}: missing'); continue
    p = P(); src = path.read_text(encoding='utf-8')
    p.feed(src); p.close()
    parsed[name] = (p, src)
    for e in p.errors: fail(f'{name}: markup: {e}')
    dup = {i for i in p.ids if p.ids.count(i) > 1}
    if dup: fail(f'{name}: duplicate id {sorted(dup)}')
    if p.h1 != 1: fail(f'{name}: {p.h1} h1 elements, need 1')


def resolve(page, ref):
    """Map a reference found on `page` to a local path, or None if external."""
    ref = ref.split('#')[0].split('?')[0]
    if ref.startswith('mailto:'): return None
    if ref.startswith(SITE + '/'): ref = '/salahnow/' + ref[len(SITE) + 1:]
    if ref.startswith('https://') or ref.startswith('http://') or ref.startswith('//'): return None
    if ref.startswith('/salahnow/'): t = ROOT / ref[len('/salahnow/'):]
    elif ref.startswith('/'): return ROOT / '__bad_absolute__'
    elif ref == '': t = (ROOT / page)
    else: t = (ROOT / page).parent / ref
    if ref.endswith('/') or t.is_dir(): t = t / 'index.html'
    if ref == '': t = ROOT / page
    return t


# Links, images, head, text
for name, (p, src) in parsed.items():
    for tag, k, ref, a in p.refs:
        full = ref
        t = resolve(name, ref)
        if t is None:
            if tag in ('a',) or (tag == 'link' and a.get('rel') in ('canonical', 'alternate')): continue
            if ref.startswith('mailto:'): continue
            fail(f'{name}: external {k}={ref[:60]}'); continue
        if not t.exists():
            fail(f'{name}: {k}={ref} -> {t.relative_to(ROOT) if ROOT in t.parents else t} does not exist')
        elif '#' in ref and t.suffix == '.html':
            frag = ref.split('#', 1)[1]
            tp = parsed.get(str(t.relative_to(ROOT)))
            if frag and tp and frag not in tp[0].ids: fail(f'{name}: #{frag} not an id on {t.name}')
    for im in p.imgs:
        for k in ('alt', 'width', 'height', 'src'):
            if k not in im: fail(f'{name}: img {im.get("src")} lacks {k}')
        if 'src' not in im or 'width' not in im: continue
        t = resolve(name, im['src'])
        if t and t.exists():
            if t.suffix == '.webp':
                sz = webp_size(t)
                if sz != (int(im['width']), int(im['height'])):
                    fail(f'{name}: {im["src"]} is {sz}, tag says {im["width"]}x{im["height"]}')
            elif t.suffix == '.svg':
                r = svg_ratio(t)
                if r and abs(r[0] / r[1] - int(im['width']) / int(im['height'])) > 0.01:
                    fail(f'{name}: {im["src"]} ratio {r[0]/r[1]:.3f} != tag')
        if 'srcset' in im and '/' in im['src'] and '-720.' in im['src']:
            for w in (480, 960):
                if not (t.parent / t.name.replace('-720.', f'-{w}.')).exists():
                    fail(f'{name}: plate width {w} missing for {im["src"]}')
    h = p.html_attrs
    if 'lang' not in h: fail(f'{name}: no lang')
    if name.startswith('ar/') and (h.get('lang') != 'ar' or h.get('dir') != 'rtl'): fail(f'{name}: not lang=ar dir=rtl')
    if not p.title.strip(): fail(f'{name}: no <title>')
    mn = {m.get('name') or m.get('property'): m.get('content') for m in p.meta}
    if not mn.get('description'): fail(f'{name}: no description')
    if mn.get('color-scheme') != 'light dark': fail(f'{name}: no color-scheme meta')
    if not any(l.get('rel') == 'canonical' for l in p.links) and name != '404.html' and name != 'ar/404.html':
        fail(f'{name}: no canonical')
    # og:image must exist locally (home pages)
    if name in ('index.html', 'ar/index.html'):
        img = mn.get('og:image'); t = resolve(name, img or '')
        if not t or not t.exists(): fail(f'{name}: og:image {img} does not exist')

# CSS urls
css = (ROOT / 'site.css').read_text(encoding='utf-8')
for u in re.findall(r'url\("?([^")]+)"?\)', css):
    if u.startswith('data:'): continue
    if not (ROOT / u).exists(): fail(f'site.css: url({u}) does not exist')

# Text against the blueprint


def body_text(src):
    b = re.search(r'<body.*?</body>', src, re.S).group(0)
    b = re.sub(r'<script.*?</script>', '', b, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', b)))


def flat(*parts):
    return re.sub(r'\s+', ' ', ' '.join(parts))


for lang, name in (('en', 'index.html'), ('ar', 'ar/index.html')):
    if name not in parsed: continue
    t = T = ST.T[lang]
    text = body_text(parsed[name][1])
    need = [t['lede'], t['support'], t['contents'], *t['toc'], t['privacy']['lede'], t['privacy']['p1'],
            t['privacy']['p2'], *t['privacy']['rows'], t['privacy']['p3'], t['privacy']['link'],
            *t['prayer'], *t['quran'], *t['qibla'], *t['learn'], *t['record'], *t['reading'][:-1],
            flat(*t['reading'][-1]).replace(' ,', ','), t['closing'], *t['links'], t['colophon'], t['copy'], t['tm'],
            *t['captions']]
    for s in need:
        s2 = re.sub(r'\s+', ' ', s)
        if s2 not in text and s2.replace('  ', ' ') not in text:
            # the T25.3 sentence is split by a link: compare without the gap
            if flat(*t['reading'][-1]) not in text and s2 not in text:
                fail(f'{name}: missing text "{s[:50]}"')
    pg = parsed[name][0]
    mn = {m.get('name') or m.get('property'): m.get('content') for m in pg.meta}
    if pg.title.strip() != t['title']: fail(f'{name}: title is not H1')
    if mn.get('description') != t['desc']: fail(f'{name}: description is not H2')
    for i, alt in enumerate(t['alts']):
        if not any(im.get('alt') == alt for im in pg.imgs): fail(f'{name}: alt P{i+1} missing')
    if not any(im.get('alt') == t['badge_alt'] for im in pg.imgs): fail(f'{name}: badge alt missing')
    if len([im for im in pg.imgs if im.get('alt') == t['badge_alt']]) != 2: fail(f'{name}: need 2 badges')

for lang, name, key in (('en', 'contact.html', 'contact'), ('ar', 'ar/contact.html', 'contact'),
                        ('en', '404.html', 'nf'), ('ar', 'ar/404.html', 'nf')):
    if name not in parsed: continue
    text = body_text(parsed[name][1])
    for k, s in ST.T[lang][key].items():
        if k in ('title', 'desc'): continue
        if s not in text: fail(f'{name}: missing text "{s[:50]}"')
    if key == 'contact' and ST.EMAIL not in text: fail(f'{name}: email missing')

# Design guards (WEBSITE-APPLIKE-BLUEPRINT sections 2 and 8): the colour tokens
# are the app's, no warm cream survives, and the CSP stays true on every page.
TOKENS = {  # variable: (light, dark); dark None = same as light
    '--ground': ('#F2F2F7', '#0B1626'), '--surface': ('#FFFFFF', '#15263C'), '--well': ('#E5E5EB', '#1D3048'),
    '--tint': ('#DDF0E8', '#1D3A4A'), '--hairline': ('#E4E5EC', '#22354E'), '--rule': ('#C7CAD4', '#22354E'),
    '--text': ('#141C1A', '#ECEFF4'), '--muted': ('#55615E', '#A9B3C1'), '--accent': ('#0F5C4A', '#8FD3B6'),
    '--done': ('#0F5C4A', '#8FD3B6'), '--on-done': ('#FFFFFF', '#0B1626'), '--gold-text': ('#8A6200', '#E3C27A'),
    '--outline': ('#7B858A', '#74849A'), '--brand': ('#0F5C4A', '#13283F'), '--brand-track': ('#276C5C', '#2B3E52'),
    '--on-brand': ('#FFFFFF', None), '--on-brand-soft': ('#EDF3F0', None), '--on-brand-muted': ('#DCE6E1', None),
    '--gold-on-brand': ('#E3C27A', None), '--end-fajr': ('#0F4C5C', '#142F4A'), '--end-asr': ('#1E5A3E', '#1A2F3C'),
    '--end-maghrib': ('#1F4860', '#2A2A3C'), '--end-isha': ('#0E3B47', '#101F36'), '--bezel': ('#1B1D1C', '#060B14'),
}
BANNED_HEX = ['#1B1B18', '#5E5A50', '#CFC8B6', '#86837A', '#86661A', '#F3EEDF', '#EFEBE1']


def decls(block):
    return dict((k.strip(), v.strip()) for k, v in re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', block + ';'))


light_m = re.search(r':root\{([^}]*)\}', css)
dark_m = re.search(r'@media \(prefers-color-scheme:dark\)\{\s*:root\{([^}]*)\}', css)
if not light_m or not dark_m:
    fail('site.css: light or dark :root block missing')
else:
    ld, dd = decls(light_m.group(1)), decls(dark_m.group(1))
    if '--lattice' not in ld: fail('site.css: --lattice missing from :root')
    for var, (lt, dk) in TOKENS.items():
        if ld.get(var, '').upper() != lt: fail(f'site.css: {var} light is {ld.get(var)!r}, app token is {lt}')
        want = dk or lt
        got = dd.get(var, ld.get(var, '')) if dk is None else dd.get(var, '')
        if got.upper() != want: fail(f'site.css: {var} dark is {got!r}, app token is {want}')
    outside = css.replace(light_m.group(0), '', 1).replace(dark_m.group(0), '', 1)
    outside = re.sub(r'url\("data:[^)]*\)', '', outside)
    stray = re.findall(r'#[0-9a-fA-F]{3,8}\b', outside)
    if stray: fail(f'site.css: hex colour outside the token blocks: {stray[:4]}')
for n, src in [('site.css', css)] + [(n, v[1]) for n, v in parsed.items()]:
    for hx in BANNED_HEX:
        if hx.lower() in src.lower(): fail(f'{n}: banned cream colour {hx}')
for n, (p, src) in parsed.items():
    if re.search(r'\sstyle\s*=', src): fail(f'{n}: style attribute breaks the CSP')
    if re.search(r'<style\b', src): fail(f'{n}: <style> element breaks the CSP')
    for m in re.finditer(r'<script\b([^>]*)>', src):
        if 'type="application/ld+json"' not in m.group(1): fail(f'{n}: <script> that is not JSON-LD')
    csp = [m.get('content') for m in p.meta if m.get('http-equiv') == 'Content-Security-Policy']
    if csp != [ST.CSP]: fail(f'{n}: CSP meta differs from site_text.CSP')

# Home structure (blueprint 8.4): the shapes the design is made of must all be there.
IDS = [c[0] for c in ST.CHAPTERS]
for name in ('index.html', 'ar/index.html'):
    if name not in parsed: continue
    src = parsed[name][1]
    cnt = lambda pat: len(re.findall(pat, src))
    if cnt(r'<header class="now ') != 1: fail(f'{name}: need exactly one header.now')
    chips = re.search(r'<ol class="chips"[^>]*>(.*?)</ol>', src, re.S)
    hrefs = re.findall(r'<a href="#([^"]+)"', chips.group(1)) if chips else []
    if hrefs != IDS: fail(f'{name}: contents chips {hrefs} do not match the chapter ids {IDS}')
    for want, pat, label in ((5, r'class="tile"', '.tile'), (2, r'class="chapter plain"', '.plain'),
                             (6, r'class="phone"', '.phone')):
        if cnt(pat) != want: fail(f'{name}: {cnt(pat)} {label}, need {want}')
    if cnt(r'<details\b') != 1 or not re.search(r'<details[^>]*>\s*<summary', src): fail(f'{name}: need one <details> with a <summary>')
    if cnt(r'<svg class="tick') != 2 or cnt(r'<svg class="tick on"') != 1: fail(f'{name}: need two ticks, one .on')
    tc = [m.get('content') for m in parsed[name][0].meta if m.get('name') == 'theme-color']
    if tc != ['#0F5C4A', '#13283F']: fail(f'{name}: theme-color {tc} is not the brand pair')
    for i in IDS:
        if i not in parsed[name][0].ids: fail(f'{name}: chapter id {i} missing')

# Budgets
sizes = {}


def sz(rel):
    f = ROOT / rel
    return f.stat().st_size if f.exists() else 0


for lang, name, pre in (('en', 'index.html', ''), ('ar', 'ar/index.html', 'ar/')):
    if name not in parsed: continue
    fonts = ['amiri-latin', 'inter-latin'] if lang == 'en' else ['amiri-arabic', 'naskh-arabic', 'inter-latin']
    badge = f'{pre}img/google-play-badge-{lang}.svg'
    first = sz(name) + sz('site.css') + sum(sz(f'fonts/{f}.woff2') for f in fonts) + sz(badge) + sz(f'{pre}img/now-720.webp') + sz('logo.webp')
    allb = sz(name) + sz('site.css') + sum(sz(f'fonts/{f}.woff2') for f in fonts + ['amiri-latin']
                                           if not (f == 'amiri-latin' and f in fonts)) + sz(badge) \
        + sum(sz(f'{pre}img/{s}-720.webp') for s in ST.PLATES)
    lim = (300_000, 800_000) if lang == 'en' else (450_000, 950_000)
    print(f'{name}: first view {first:,} B (budget {lim[0]:,}), all at 720 {allb:,} B (budget {lim[1]:,}), html {sz(name):,} B')
    if first > lim[0]: fail(f'{name}: first view {first:,} over {lim[0]:,}')
    if allb > lim[1]: fail(f'{name}: total {allb:,} over {lim[1]:,}')
for n in PAGES:
    if sz(n) > 30_000: fail(f'{n}: {sz(n):,} B over 30 KB')
print(f'site.css: {sz("site.css"):,} B (budget 14,000)')
if sz('site.css') > 14_000: fail('site.css over 14 KB')
for s in ST.PLATES:
    for pre in ('', 'ar/'):
        f = ROOT / f'{pre}img/{s}-720.webp'
        if f.exists() and f.stat().st_size > 90_000: print(f'note: {pre}img/{s}-720.webp is {f.stat().st_size:,} B, over the 90 KB target')

# The masjid page offers the ODbL database: the file it links must exist and
# its SHA-256 must be the one the page prints (the one inside the app).
import hashlib
for mp in ('masjids.html', 'ar/masjids.html'):
    src = (ROOT / mp).read_text(encoding='utf-8')
    links = set(re.findall(r'masjids/masjids-([0-9a-f]{12})\.db', src))
    shas = set(re.findall(r'\b[0-9a-f]{64}\b', src))
    if len(links) != 1 or len(shas) != 1: fail(f'{mp}: expected one database link and one SHA-256'); continue
    db = ROOT / f'masjids/masjids-{links.pop()}.db'
    if not db.exists(): fail(f'{mp}: {db.name} missing'); continue
    real = hashlib.sha256(db.read_bytes()).hexdigest()
    sha = shas.pop()
    if real != sha or not db.name[8:20] == sha[:12]: fail(f'{mp}: SHA-256 on the page does not match {db.name}')
    if f'{db.stat().st_size:,}' not in src: fail(f'{mp}: byte count of {db.name} not on the page')

for m in problems: print('FAIL', m)
print(f'\n{len(PAGES)} pages · {len(problems)} problems')
sys.exit(min(len(problems), 250))
