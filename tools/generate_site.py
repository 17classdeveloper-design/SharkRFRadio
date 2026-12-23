#!/usr/bin/env python3
"""Generate the multilingual static site from the configured translations."""
import json
from html import escape
from pathlib import Path
from urllib.parse import quote
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / 'content/site.json').read_text())
LANGS = {key: json.loads((ROOT / f'content/{key}.json').read_text()) for key in SITE['locales']}
BASE = SITE['base_url'].rstrip('/')
POLICIES = ('https://www.sharkrf.com/privacy-policy/', 'https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement', 'https://policies.google.com/privacy')


def e(value):
    return escape(str(value), quote=True)


def current_attr(active, value='page'):
    return f' aria-current="{value}"' if active else ''


def page_path(lang, page='home'):
    return f'{lang}/' + (f'{page}/' if page != 'home' else '')


def paragraphs(values):
    return ''.join(f'<p>{e(value)}</p>' for value in values)


def bullets(values):
    return '<ul>' + ''.join(f'<li>{e(value)}</li>' for value in values) + '</ul>'


def mail_link(label=None, css='text-link'):
    return f'<a class="{css}" href="mailto:{e(SITE["email"])}?subject={quote(SITE["name"], safe="")}">{e(label or SITE["email"])}</a>'


def write_page(path, title, description, content, lang='en', page=None, noindex=False):
    """All local links are relative, supporting both project Pages and local files."""
    directory = Path(path).parent
    depth = len(directory.parts)
    up = '../' * depth
    current = LANGS[lang]
    canonical = BASE + '/' + (page_path(lang, page) if page else path.replace('index.html', ''))
    alternates = ''
    if not noindex:
        alternates = ''.join(f'<link rel="alternate" hreflang="{v["lang"]}" href="{BASE}/{page_path(k, page or "home")}">' for k, v in LANGS.items())
        default = page_path('en', page) if page in ('privacy', 'support') else ''
        alternates += f'<link rel="alternate" hreflang="x-default" href="{BASE}/{default}">'
    nav = ''.join(f'<a{current_attr(k == page)} href="{up}{page_path(lang, k)}">{e(v)}</a>' for k, v in current['nav'].items())
    language_links = ''.join(f'<a lang="{v["lang"]}" href="{up}{page_path(k, page or "home")}"{current_attr(page and k == lang, "true")}>{e(v["name"])}</a>' for k, v in LANGS.items())
    language_menu = f'<details class="language"><summary><span>{e(current["ui"]["language"])} · </span>{e(current["name"])}</summary><div>{language_links}</div></details>'
    html = f'''<!doctype html>
<html lang="{current['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#061922">
  <meta name="color-scheme" content="dark">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{e(title)} · {e(SITE['name'])}</title>
  <meta name="description" content="{e(description)}">
  {('<meta name="robots" content="noindex">' if noindex else '')}
  <link rel="canonical" href="{e(canonical)}">
  {alternates}
  <meta property="og:title" content="{e(title)} · {e(SITE['name'])}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{e(canonical)}">
  <link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{up}assets/site.css">
</head>
<body>
<a class="skip" href="#main">{e(current['ui']['skip'])}</a>
<div class="shell">
  <header class="site-header">
    <a class="brand" href="{up}{page_path(lang)}"><img src="{up}assets/favicon.svg" width="38" height="38" alt=""><span>{e(SITE['name'])}</span></a>
    <nav aria-label="{e(current['ui']['navigation'])}">{nav}</nav>
    {language_menu}
  </header>
  <main id="main">{content}</main>
  <footer class="site-footer"><div><a class="footer-brand" href="{up}{page_path(lang)}">{e(SITE['name'])}</a><p>{e(current['ui']['footer'])}</p></div><div><p>© 2026 {e(SITE['operator'])}</p>{mail_link()}<p><a href="{e(SITE['issues'])}">GitHub Issues</a></p></div></footer>
</div>
</body>
</html>
'''
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('\n'.join(line.rstrip() for line in html.splitlines()) + '\n', encoding='utf-8')


def home(lang, data):
    h = data['home']
    features = ''.join(f'<article class="feature"><h3>{e(title)}</h3><p>{e(body)}</p></article>' for title, body in h['features'])
    steps = ''.join(f'<li><h3>{e(title)}</h3><p>{e(body)}</p></li>' for title, body in h['steps'])
    content = f'''
    <section class="hero">
      <div class="hero-copy"><p class="eyebrow">{e(h['eyebrow'])}</p><h1>{e(h['title'])}</h1><p class="lede">{e(h['intro'])}</p><div class="actions"><a class="button primary" href="support/">{e(h['cta'])}</a><a class="button" href="privacy/">{e(data['nav']['privacy'])}</a></div><p class="locale-note">{e(h['languages'])}</p></div>
      <figure class="app-preview"><div class="sonar" aria-hidden="true"></div><img src="../assets/app-console.png" width="1206" height="2622" alt="{e(h['image_alt'])}" fetchpriority="high"><figcaption>{e(h['caption'])}</figcaption></figure>
    </section>
    <section class="features section-space"><p class="eyebrow">{e(SITE['name'])}</p><h2>{e(h['features_title'])}</h2><div class="feature-grid">{features}</div></section>
    <section class="setup section-space"><h2>{e(h['connect_title'])}</h2><ol class="steps">{steps}</ol></section>
    <section class="requirements section-space"><div><p class="eyebrow">IPHONE / IPAD</p><h2>{e(h['requirements_title'])}</h2><span class="version-tag">iOS 26+ · iPadOS 26+</span></div><div>{bullets(h['requirements'])}</div></section>
    <section class="privacy-callout section-space"><div><h2>{e(h['privacy_title'])}</h2><p>{e(h['privacy_text'])}</p></div><a class="button" href="privacy/">{e(data['ui']['read_privacy'])}</a></section>
    <section class="help-callout"><h2>{e(h['help_title'])}</h2><p>{e(h['help_text'])}</p><a class="button primary" href="support/">{e(data['support']['title'])}</a></section>
    '''
    write_page(f'{lang}/index.html', h['title'], h['description'], content, lang, 'home')


def document(lang, data, page):
    d = data[page]
    toc = ''.join(f'<a href="#{s["id"]}">{e(s["title"])}</a>' for s in d['sections'])
    sections = ''
    for section in d['sections']:
        body = paragraphs(section.get('paragraphs', []))
        if section.get('items'):
            body += bullets(section['items'])
        sections += f'<section class="document-section" id="{section["id"]}"><h2>{e(section["title"])}</h2>{body}</section>'
    intro = f'<div class="summary-box"><p>{e(d["summary"])}</p></div>'
    if page == 'support':
        issue_url = SITE['issues'] + '/new?title=' + quote('[' + SITE['name'] + '] ')
        intro += f'<section class="contact-panel"><a class="button primary" href="{e(issue_url)}">{e(d["issue_cta"])}</a><p>{e(d["issue_note"])}</p>{mail_link()}<p class="small">{e(d["email_note"])}</p></section>'
        sections += f'<p class="resource-link"><a href="https://manuals.sharkrf.com/">{e(d["manual"])}</a> · <a href="../privacy/">{e(data["nav"]["privacy"])}</a></p>'
    else:
        sections += f'<div class="contact-panel">{mail_link()}<p><a href="../support/">{e(data["support"]["title"])}</a></p></div>'
        links = ''.join(f'<li><a href="{url}">{e(label)}</a></li>' for url, label in zip(POLICIES, d['providers']))
        sections += f'<section class="document-section"><h2>{e(d["providers_title"])}</h2><ul>{links}</ul></section>'
    content = f'''<div class="document-heading"><p class="eyebrow">{e(SITE['name'])}</p><h1>{e(d['title'])}</h1><p class="lede">{e(d['description'])}</p><p class="meta">{e(data['ui']['updated'])} <time datetime="{SITE['updated']}">{SITE['updated']}</time> · iPhone &amp; iPad</p></div>
    <div class="document-layout"><aside class="toc"><nav aria-label="{e(data['ui']['toc'])}"><p>{e(data['ui']['toc'])}</p>{toc}</nav></aside><div class="document-body">{intro}{sections}<a class="back-link" href="../">{e(data['ui']['back'])}</a></div></div>'''
    write_page(f'{lang}/{page}/index.html', d['title'], d['description'], content, lang, page)


def main():
    for lang, data in LANGS.items():
        home(lang, data)
        for page in ('privacy', 'support'):
            document(lang, data, page)
    languages = ''.join(f'<a class="language-card" lang="{d["lang"]}" href="{lang}/"><span>{e(d["name"])}</span><small>{e(d["nav"]["home"])} · {e(d["nav"]["privacy"])} · {e(d["nav"]["support"])}</small></a>' for lang, d in LANGS.items())
    content = f'<section class="language-landing"><p class="eyebrow">IPHONE &amp; IPAD · OPENSPOT COMPANION</p><h1>{e(SITE["name"])}</h1><p class="lede">Choose your language</p><div class="language-grid">{languages}</div></section>'
    write_page('index.html', 'Choose your language', 'Choose a language for product information, privacy and technical support for SpotLink on iPhone and iPad.', content)
    recovery = ''.join(f'<a class="language-card" lang="{d["lang"]}" href="{lang}/"><span>{e(d["name"])}</span><small>{e(d["ui"]["not_found"])} · {e(d["ui"]["back"])}</small></a>' for lang, d in LANGS.items())
    write_page('404.html', 'Page not found', 'Choose a language to return to ' + SITE['name'] + '.', f'<section class="language-landing"><h1>404</h1><div class="language-grid">{recovery}</div></section>', noindex=True)
    # GitHub's custom 404 can run at any path depth: assets/navigation need absolute URLs.
    not_found = ROOT / '404.html'
    not_found.write_text(re.sub(r'(href|src)="(?!https:|mailto:|#)([^"]+)"', lambda m: f'{m[1]}="{BASE}/{m[2]}"', not_found.read_text()))
    urls = [BASE + '/'] + [BASE + '/' + page_path(lang, page) for lang in LANGS for page in ('home', 'privacy', 'support')]
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{url}</loc><lastmod>{SITE["updated"]}</lastmod></url>\n' for url in urls) + '</urlset>\n')
    (ROOT / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: ' + BASE + '/sitemap.xml\n')
    (ROOT / '.nojekyll').touch()
    print(f'Generated {len(urls) - 1} localized pages, language selector, 404 and sitemap.')


if __name__ == '__main__':
    main()
