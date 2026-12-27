#!/usr/bin/env python3
"""Bilingual website guard. No network; run before publishing the site.

The site is two copies of the same markup with the text swapped, so the
failure mode is not a broken page — it is a page that looks finished and has
an English paragraph in the middle of it. That is what this looks for.
"""
import html, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent
PAIRS = [('index.html', 'ar/index.html'), ('privacy.html', 'ar/privacy.html'),
         ('terms.html', 'ar/terms.html'), ('contact.html', 'ar/contact.html'), ('masjids.html', 'ar/masjids.html'),
         ('404.html', 'ar/404.html')]

# Latin that legitimately survives translation: the brand, proper nouns, the
# package id, licence names, and addresses.
ALLOWED = {
    'SalahNow', 'Salah', 'Now', 'Valeed', 'Labs',
    'Google', 'Play', 'Android', 'Tanzil', 'Project', 'GeoNames', 'Creative',
    'Commons', 'Attribution', 'INTERNET', 'English', 'com', 'valeedlabs',
    'salahnow', 'salahnowapp', 'gmail', 'com', 'tanzil', 'net', 'github',
    'https', 'Foundation', 'Furqaan', 'Drive', 'ID',
    # The 2.7.0 legal pages: the host's name, the English translation's own
    # title (quoted as published), and a licence address.
    'GitHub', 'Pages', 'Translation', 'Rowwad', 'Center', 'QuranEnc',
    'creativecommons', 'org', 'licenses',
    # 2027 site: the three typefaces named in the colophon, and the trademark line.
    'Amiri', 'Inter', 'Noto', 'Naskh', 'Arabic', 'LLC',
    # The masjid database page (ODbL): the data source, the licence's short
    # name, the file format and the &copy; entity.
    'OpenStreetMap', 'ODbL', 'SQLite', 'Overpass', 'API', 'copy',
}
# The ODbL asks for these two addresses to be given with the data.
LICENCE_LINKS = {'https://opendatacommons.org/licenses/odbl/1-0/', 'https://www.openstreetmap.org/copyright'}

PLATES = ['now', 'privacy', 'quran', 'qibla', 'lesson', 'tracker']
HONESTY = 'كُتبت العربية بمساعدة نماذج ذكاء اصطناعي وراجعها اثنان منها، ولم يراجعها بعدُ متحدث أصلي'
HONESTY_EN = 'The Arabic was written with the help of AI models and checked by two of them, not yet by a native speaker'
CSP = ("default-src 'none'; img-src 'self' data:; style-src 'self'; font-src 'self'; "
       "base-uri 'none'; form-action 'none'")
PLAY = 'https://play.google.com/store/apps/details?id=com.valeedlabs.salahnow'
BANNED = ['Names of Allah', 'daily card', 'small team', 'Profile tab', 'Hanbali',
          'أسماء الله', 'حنبلي']


def check_page(name, src, problems):
    """No script, no inline style, no handlers, no third party, CSP present."""
    for m in re.finditer(r'<script\b([^>]*)>', src):
        if 'application/ld+json' not in m.group(1):
            problems.append(f'{name}: <script> that is not JSON-LD')
    if re.search(r'<style\b', src): problems.append(f'{name}: inline <style>')
    if re.search(r'\sstyle="', src): problems.append(f'{name}: style attribute')
    if re.search(r'<[^>]+\son[a-z]+\s*=', src): problems.append(f'{name}: inline event handler')
    for m in re.finditer(r'<(?:img|source|script|iframe)\b[^>]*\ssrc(?:set)?="([^"]+)"', src):
        if re.match(r'(https?:)?//', m.group(1)): problems.append(f'{name}: third-party src {m.group(1)[:50]}')
    for m in re.finditer(r'<link\b([^>]*)>', src):
        a = m.group(1); h = re.search(r'href="([^"]+)"', a)
        if h and re.match(r'(https?:)?//', h.group(1)) and not re.search(r'rel="(canonical|alternate)"', a):
            problems.append(f'{name}: third-party link href {h.group(1)[:50]}')
    for m in re.finditer(r'url\(\s*["\']?(https?:|//)', src): problems.append(f'{name}: url() to another origin')
    for m in re.finditer(r'<a\b[^>]*\shref="([^"]+)"', src):
        h = html.unescape(m.group(1))
        if re.match(r'(https?:)?//', h) and not (h == PLAY or h == PLAY + '&hl=ar' or h.startswith(SITE_URL)
                                              or (name.endswith('masjids.html') and h in LICENCE_LINKS)):
            problems.append(f'{name}: link to another origin {h[:60]}')
    csp = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)"', src)
    if not csp or csp.group(1) != CSP: problems.append(f'{name}: CSP meta missing or different')
    body = re.search(r'<body.*?</body>', src, re.S)
    # The generated legal pages legitimately name features (Zakat, the daily
    # card) and the mosque; the banned list guards the pages written by hand.
    if body and not re.search(r'(privacy|terms)\.html$', name):
        txt = re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>', '', body.group(0), flags=re.S))
        for w in BANNED:
            if w.lower() in txt.lower(): problems.append(f'{name}: banned word "{w}"')
    if 'Salah Now' in src: problems.append(f'{name}: "Salah Now" - the name is SalahNow, one word')


SITE_URL = 'https://vu-96.github.io/salahnow'


def check_css(problems):
    css = (ROOT / 'site.css')
    if not css.exists():
        problems.append('site.css is missing'); return
    t = css.read_text(encoding='utf-8')
    if 'letter-spacing' in t: problems.append('site.css: letter-spacing')
    if 'text-transform' in t: problems.append('site.css: text-transform')
    for prop in ('margin-left:', 'margin-right:', 'padding-left:', 'padding-right:', 'border-left:',
                 'border-right:', 'text-align:left', 'text-align:right', 'float:'):
        if prop in t.replace(' ', ''): problems.append(f'site.css: physical direction "{prop}"')
    if 'tobottomright' in t.replace(' ', ''):
        if not re.search(r'\[dir="rtl"\][^{}]*\{[^}]*to bottom left', t):
            problems.append('site.css: "to bottom right" gradient without a [dir="rtl"] "to bottom left" rule')
    stripped = re.sub(r'url\("data:[^)]*\)', '', t)
    # token blocks are the two :root declarations
    stripped = re.sub(r':root\{[^}]*\}', '', stripped)
    lits = re.findall(r'#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(', stripped)
    if lits: problems.append(f'site.css: colour literal outside the token blocks: {lits[:4]}')


def text_nodes(src):
    body = re.search(r'<body.*?</body>', src, re.S)
    if not body:
        return []
    b = re.sub(r'<(script|style|template)\b.*?</\1>', '', body.group(0), flags=re.S)
    return [m.group(1).strip() for m in re.finditer(r'>([^<>]+)<', b)
            if m.group(1).strip()]

def main():
    problems = []
    for en_name, ar_name in PAIRS:
        en = ROOT / en_name
        ar = ROOT / ar_name
        if not ar.exists():
            problems.append(f'{ar_name} is missing'); continue
        ar_src = ar.read_text(encoding='utf-8')
        en_src = en.read_text(encoding='utf-8')

        if 'lang="ar"' not in ar_src or 'dir="rtl"' not in ar_src:
            problems.append(f'{ar_name}: not declared as Arabic right-to-left')
        if 'lang="en"' not in en_src:
            problems.append(f'{en_name}: not declared as English')

        # The two pages must be the same page, not two different designs.
        def tags(s):
            body = re.search(r'<body.*?</body>', s, re.S).group(0)
            # The authoritative-language notice is the ONE element the Arabic
            # legal pages carry and the English ones do not. It is deliberate
            # — an Arabic reader has to be told which text governs — so it is
            # excluded here rather than allowed to hide a real divergence.
            body = re.sub(r'<p class="note".*?</p>', '', body, flags=re.S)
            return re.findall(r'<(\w+)', body)
        if tags(en_src) != tags(ar_src):
            problems.append(
                f'{ar_name}: markup differs from {en_name} — the Arabic site '
                f'must be the same page, not a second design')

        # A translated legal page must say which language governs.
        if ar_name in ('ar/privacy.html', 'ar/terms.html'):
            if 'النص الإنجليزي هو المرجع' not in ar_src:
                problems.append(
                    f'{ar_name}: no authoritative-language notice. A courtesy '
                    f'translation of a legal text must say so.')

        # Physical CSS directions break RTL silently.
        # Text and box spacing must mirror. Absolute POSITIONING is left out
        # on purpose: a centred decoration uses `left:50%` with a transform,
        # which is direction-neutral, and rewriting it as a logical property
        # actively broke the hero arc in Arabic.
        for prop in ('text-align:left', 'text-align:right',
                     'margin-left:', 'margin-right:',
                     'padding-left:', 'padding-right:',
                     'border-left:', 'border-right:'):
            if prop in ar_src.replace(' ', ''):
                problems.append(f'{ar_name}: physical CSS "{prop}" — use a '
                                f'logical property so RTL mirrors')

        # English prose left in an Arabic page.
        words = re.compile(r'\b[A-Za-z][A-Za-z\'’]{2,}\b')
        # File paths, the query and addresses are code, not prose.
        prose = re.sub(r'<(code|pre)\b.*?</\1>', ' ', ar_src, flags=re.S)
        prose = re.sub(r'https?://\S+', ' ', prose)
        for node in text_nodes(prose):
            stray = [w for w in words.findall(node) if w not in ALLOWED]
            if len(stray) >= 3:
                problems.append(
                    f'{ar_name}: English left in "{node[:60]}" ({stray[:4]})')

        # An Arabic page showing English app screenshots is the "translated,
        # not designed" failure in picture form. The Arabic captures live
        # beside the page, so the Arabic homepage must not reach up a level
        # for them.
        if ar_name == 'ar/index.html':
            for shot in PLATES:
                if re.search(rf'\.\./img/{shot}-', ar_src):
                    problems.append(f'{ar_name}: uses the English {shot} plate')
                if not (ROOT / 'ar' / 'img' / f'{shot}-720.webp').exists():
                    problems.append(f'ar/img/{shot}-720.webp is missing')
            if HONESTY not in re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', ar_src)):
                problems.append(f'{ar_name}: the AI-review honesty line is missing')
        if en_name == 'index.html':
            if HONESTY_EN not in re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', en_src)):
                problems.append(f'{en_name}: the AI-review honesty line is missing')

        # Self-containment, on every page of both languages.
        for name, src in ((en_name, en_src), (ar_name, ar_src)):
            check_page(name, src, problems)

        # Both directions of the language switch, on both pages.
        for name, src in ((en_name, en_src), (ar_name, ar_src)):
            if name.endswith('404.html'):
                continue  # a 404 has no stable twin to point at
            if 'hreflang="ar"' not in src or 'hreflang="en"' not in src:
                problems.append(f'{name}: no language switch')
            if 'rel="canonical"' not in src:
                problems.append(f'{name}: no canonical URL')

    check_css(problems)
    for p in problems:
        print('FAIL', p)
    print(f'\n{len(PAIRS)} page pairs · {len(problems)} problems')
    return len(problems)

if __name__ == '__main__':
    sys.exit(min(main(), 250))
