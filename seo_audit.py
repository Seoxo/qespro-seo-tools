#!/usr/bin/env python3
"""Dependency-free, local HTML SEO checks."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_parts = []
        self.in_title = False
        self.title_count = 0
        self.description = []
        self.canonical = []
        self.robots = []
        self.lang = ''
        self.h1 = 0
        self.headings = []
        self.images = 0
        self.missing_alt = 0
        self.links = 0
        self.viewport = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html': self.lang = a.get('lang') or ''
        elif tag == 'title':
            self.in_title = True
            self.title_count += 1
        elif tag == 'meta':
            name = (a.get('name') or '').lower()
            content = (a.get('content') or '').strip()
            if name == 'description': self.description.append(content)
            if name == 'robots': self.robots.append(content.lower())
            if name == 'viewport': self.viewport = bool(content)
        elif tag == 'link' and 'canonical' in (a.get('rel') or '').lower().split():
            self.canonical.append((a.get('href') or '').strip())
        elif tag in ('h1','h2','h3','h4','h5','h6'):
            self.headings.append(int(tag[1]))
            if tag == 'h1': self.h1 += 1
        elif tag == 'img':
            self.images += 1
            if 'alt' not in a: self.missing_alt += 1
        elif tag == 'a' and a.get('href'): self.links += 1
    def handle_endtag(self, tag):
        if tag == 'title': self.in_title = False
    def handle_data(self, data):
        if self.in_title: self.title_parts.append(data)

def audit(html):
    p = Page()
    p.feed(html)
    p.close()
    title = ' '.join(''.join(p.title_parts).split())
    description = p.description[0] if p.description else ''
    issues = []
    def check(code, condition, message):
        if condition: issues.append({'code': code, 'message': message})
    check('title_missing', not title, 'Add a descriptive page title.')
    check('title_duplicate', p.title_count > 1, 'Keep a single title element.')
    check('title_length', bool(title) and not 20 <= len(title) <= 65, 'Review title length; search display varies.')
    check('description_missing', not description, 'Consider a unique meta description.')
    check('description_duplicate', len(p.description) > 1, 'Keep one meta description.')
    check('description_length', bool(description) and len(description) > 160, 'Review description length; snippets can vary.')
    check('canonical_missing', not p.canonical or not p.canonical[0], 'Review whether a canonical URL is needed.')
    check('canonical_multiple', len(p.canonical) > 1, 'Review conflicting canonical elements.')
    check('canonical_relative', bool(p.canonical and p.canonical[0]) and not (urlparse(p.canonical[0]).scheme in ('http','https') and urlparse(p.canonical[0]).netloc), 'Prefer an absolute HTTP(S) canonical URL.')
    check('noindex', any('noindex' in r.replace(',', ' ').split() for r in p.robots), 'Robots meta asks search engines not to index this page; check intent.')
    check('h1_missing', not p.h1, 'Consider a clear main heading.')
    check('h1_multiple', p.h1 > 1, 'Review whether the main heading structure is clear.')
    check('heading_jump', any(b > a+1 for a,b in zip(p.headings,p.headings[1:])), 'Review skipped heading levels.')
    check('alt_missing', p.missing_alt > 0, f'{p.missing_alt} image(s) lack an alt attribute. Decorative images may use alt="".')
    check('lang_missing', not p.lang.strip(), 'Declare the document language.')
    check('viewport_missing', not p.viewport, 'Review the mobile viewport meta tag.')
    return {'title': title, 'description': description, 'canonical': p.canonical,
            'lang': p.lang, 'h1_count': p.h1, 'image_count': p.images,
            'link_count': p.links, 'issues': issues}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html_file', type=Path, help='Local UTF-8 HTML file')
    parser.add_argument('--json', action='store_true', help='Output JSON')
    args = parser.parse_args()
    try:
        report = audit(args.html_file.read_text(encoding='utf-8-sig'))
    except (OSError, UnicodeError, ValueError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Title: {report['title'] or '(missing)'}")
        print(f"Review items: {len(report['issues'])}")
        for issue in report['issues']:
            print(f"- [{issue['code']}] {issue['message']}")
if __name__ == '__main__':
    main()
