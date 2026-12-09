#!/usr/bin/env python3
"""Check the generated site's routes, anchors, metadata and language parity."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / 'content/site.json').read_text())
BASE = SITE['base_url']
ERRORS = []


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids, self.links, self.alternates = [], [], {}
        self.h1 = 0
        self.lang = self.canonical = self.description = ''
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang = a.get('lang', '')
        if tag == 'h1':
            self.h1 += 1
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'meta' and a.get('name') == 'description':
            self.description = a.get('content', '')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href', '')
        if tag == 'link' and a.get('rel') == 'alternate':
            self.alternates[a.get('hreflang')] = a.get('href')
        for key in ('href', 'src'):
            if key in a:
                self.links.append(a[key])
        if tag == 'img' and 'alt' not in a:
            ERRORS.append(f'{self.path}: image missing alt')
        if tag in ('script', 'iframe'):
            ERRORS.append(f'{self.path}: unexpected active or embedded third-party content')


def main():
    docs = {p.resolve(): Document(p) for p in ROOT.rglob('*.html')}
    assert len(docs) == 11, f'Expected 11 HTML files, got {len(docs)}'
    for path, doc in docs.items():
        label = path.relative_to(ROOT)
        if doc.h1 != 1 or not doc.lang or not doc.canonical or not doc.description:
            ERRORS.append(f'{label}: missing or invalid page metadata')
        if len(doc.ids) != len(set(doc.ids)):
            ERRORS.append(f'{label}: duplicate IDs')
        for href in doc.links:
            url = urlparse(href)
            if href.startswith(BASE + '/'):
                target = ROOT / unquote(urlparse(href[len(BASE) + 1:]).path)
            elif url.scheme or url.netloc:
                if url.scheme not in ('https', 'mailto'):
                    ERRORS.append(f'{label}: unexpected external scheme {href}')
                continue
            else:
                target = path.parent / unquote(url.path) if url.path else path
            target = target.resolve()
            if target.is_dir():
                target /= 'index.html'
            if not target.exists():
                ERRORS.append(f'{label}: broken link {href}')
            elif url.fragment and target in docs and unquote(url.fragment) not in docs[target].ids:
                ERRORS.append(f'{label}: missing anchor {href}')
    locales = {key: json.loads((ROOT / f'content/{key}.json').read_text()) for key in ('en', 'zh-hans', 'zh-hant')}
    for lang, data in locales.items():
        for page in ('home', 'privacy', 'support'):
            suffix = '' if page == 'home' else page + '/'
            doc = docs[ROOT / lang / suffix / 'index.html']
            expected = {other['lang']: BASE + '/' + key + '/' + suffix for key, other in locales.items()}
            expected['x-default'] = BASE + '/en/' + suffix
            if doc.alternates != expected or doc.lang != data['lang']:
                ERRORS.append(f'{lang}/{suffix}: incorrect locale or hreflang destinations')
            if page != 'home':
                if [s['id'] for s in data[page]['sections']] != [s['id'] for s in locales['en'][page]['sections']]:
                    ERRORS.append(f'{lang}/{page}: section parity mismatch')
    tree = ET.parse(ROOT / 'sitemap.xml')
    locations = tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
    if len(locations) != 10 or len({loc.text for loc in locations}) != 10:
        ERRORS.append('Sitemap must contain 10 distinct public pages')
    if ERRORS:
        raise SystemExit('\n'.join(ERRORS))
    print('PASS: 11 HTML pages; links and anchors; 3-language parity; canonical/hreflang metadata; 10 sitemap URLs; no scripts or iframes.')


if __name__ == '__main__':
    main()
