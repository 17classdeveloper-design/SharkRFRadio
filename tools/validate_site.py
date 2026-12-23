#!/usr/bin/env python3
"""Check the generated site's routes, anchors, metadata and language parity."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote, urljoin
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
        self.language_links = []
        self.cards = []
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
        if tag == 'a' and 'lang' in a:
            destination = (a['lang'], a.get('href', ''), a.get('aria-current'))
            if 'language-card' in a.get('class', '').split():
                self.cards.append(destination)
            else:
                self.language_links.append(destination)
        for key in ('href', 'src'):
            if key in a:
                self.links.append(a[key])
        if tag == 'img' and 'alt' not in a:
            ERRORS.append(f'{self.path}: image missing alt')
        if tag in ('script', 'iframe'):
            ERRORS.append(f'{self.path}: unexpected active or embedded third-party content')


def check_translation(reference, translation, path):
    """All headings, list items, privacy clauses and support steps must be present."""
    if type(translation) is not type(reference):
        ERRORS.append(f'{path}: wrong translation type')
    elif isinstance(reference, dict):
        if reference.keys() != translation.keys():
            ERRORS.append(f'{path}: mismatched fields {reference.keys() ^ translation.keys()}')
        for key in reference.keys() & translation.keys():
            check_translation(reference[key], translation[key], f'{path}.{key}')
    elif isinstance(reference, list):
        if len(reference) != len(translation):
            ERRORS.append(f'{path}: expected {len(reference)} items, got {len(translation)}')
        for i, (a, b) in enumerate(zip(reference, translation)):
            check_translation(a, b, f'{path}[{i}]')
    elif not translation.strip() or (path.endswith('.id') and translation != reference):
        ERRORS.append(f'{path}: empty text or inconsistent section identifier')


def main():
    locales = {key: json.loads((ROOT / f'content/{key}.json').read_text()) for key in SITE['locales']}
    if len(locales) != len(SITE['locales']):
        ERRORS.append('Duplicate locale in site configuration')
    paths = {ROOT / 'index.html', ROOT / '404.html'}
    for key, data in locales.items():
        if data['lang'].lower() != key:
            ERRORS.append(f'{key}: incorrect language tag')
        check_translation(locales['en'], data, key)
        paths.update(ROOT / key / folder / 'index.html' for folder in ('', 'privacy', 'support'))
    docs = {p.resolve(): Document(p) for p in ROOT.rglob('*.html')}
    if paths != docs.keys():
        raise SystemExit(f'Unexpected or missing pages: {paths ^ docs.keys()}')
    public_urls = set()
    for path, doc in docs.items():
        label = path.relative_to(ROOT)
        if doc.h1 != 1 or not doc.lang or not doc.canonical or not doc.description:
            ERRORS.append(f'{label}: missing or invalid page metadata')
        if len(doc.ids) != len(set(doc.ids)):
            ERRORS.append(f'{label}: duplicate IDs')
        route = label.as_posix().removesuffix('index.html')
        canonical = BASE + '/' + route
        if doc.canonical != canonical:
            ERRORS.append(f'{label}: unexpected canonical URL')
        if route != '404.html':
            public_urls.add(canonical)
        suffix = '/'.join(route.split('/')[1:])
        current = route.partition('/')[0]
        expected = {d['lang']: BASE + '/' + key + '/' + suffix for key, d in locales.items()}
        menu = [(tag, urljoin(canonical, url), active) for tag, url, active in doc.language_links]
        if menu != [(tag, url, 'true' if tag.lower() == current else None) for tag, url in expected.items()]:
            ERRORS.append(f'{label}: language menu does not preserve the current page')
        if route in ('', '404.html'):
            cards = [(tag, urljoin(canonical, url)) for tag, url, _ in doc.cards]
            if cards != list(expected.items()):
                ERRORS.append(f'{label}: incorrect landing page links')
        elif doc.lang != locales[current]['lang']:
            ERRORS.append(f'{label}: incorrect document language')
        if route != '404.html':
            expected['x-default'] = BASE + ('/en/' + suffix if suffix else '/')
            if doc.alternates != expected:
                ERRORS.append(f'{label}: incorrect hreflang destinations')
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
    tree = ET.parse(ROOT / 'sitemap.xml')
    locations = tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
    if len(locations) != len(public_urls) or {loc.text for loc in locations} != public_urls:
        ERRORS.append('Sitemap must list every public page exactly once')
    if ERRORS:
        raise SystemExit('\n'.join(ERRORS))
    print(f'PASS: {len(docs)} HTML pages, {len(locales)} locales, translations, menus, links, anchors, canonical/hreflang and {len(locations)} sitemap URLs.')


if __name__ == '__main__':
    main()
