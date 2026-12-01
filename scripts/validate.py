#!/usr/bin/env python3
"""Checks this repository's templates and profile as Community Applications reads them.

  python3 scripts/validate.py [--check-urls] ca_profile.xml templates/*.xml

A template (root <Container>) needs a name Unraid takes, an image, its registry page, a network, support and project
links, an overview of 80 characters or more, a category, an icon and its own raw address (TemplateURL); each <Config>
all of its attributes, with values Unraid knows, and no two the same Target. The profile (root <CommunityApplications>)
needs a <Profile> of 40 characters or more, an icon and a web page. With --check-urls, every icon, page and template
address must answer. Exits 1 on any problem, saying each.
"""
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

CONTAINER_NEEDS = ['Name', 'Repository', 'Registry', 'Network', 'Support', 'Project', 'Overview', 'Category', 'Icon',
                   'TemplateURL']
CONFIG_ATTRS = ['Name', 'Target', 'Default', 'Mode', 'Description', 'Type', 'Display', 'Required', 'Mask']
ALLOWED = {
    'Type': {'Port', 'Path', 'Variable', 'Label', 'Device'},
    'Display': {'always', 'advanced', 'always-hide', 'advanced-hide'},
    'Required': {'true', 'false'},
    'Mask': {'true', 'false'},
}


def text(root, tag):
    found = root.find(tag)
    return (found.text or '').strip() if found is not None else ''


def answers(url):
    for method in ('HEAD', 'GET'):
        try:
            req = urllib.request.Request(url, method=method, headers={'User-Agent': 'template-check'})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status < 400
        except urllib.error.HTTPError as e:
            if e.code not in (403, 405):
                return False
        except (urllib.error.URLError, TimeoutError):
            return False
    return False


def check(path, check_urls):
    problems = []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return [f'not well-formed XML: {e}']
    urls = []
    if root.tag == 'Container':
        for tag in CONTAINER_NEEDS:
            if not text(root, tag):
                problems.append(f'<{tag}> is missing or empty')
        if not re.fullmatch(r'[A-Za-z0-9_-]+', text(root, 'Name')):
            problems.append('<Name> may hold only letters, digits, - and _')
        if len(text(root, 'Overview')) < 80:
            problems.append('<Overview> is under 80 characters')
        if text(root, 'Privileged') not in ('', 'true', 'false'):
            problems.append('<Privileged> is true or false')
        targets = set()
        for config in root.findall('Config'):
            name = config.get('Name', '?')
            for attr in CONFIG_ATTRS:
                if attr not in config.attrib:
                    problems.append(f'Config "{name}" has no {attr}')
            for attr, allowed in ALLOWED.items():
                if attr in config.attrib and config.get(attr) not in allowed:
                    problems.append(f'Config "{name}": {attr} is one of {sorted(allowed)}')
            kind, mode = config.get('Type'), config.get('Mode', '')
            if kind == 'Port' and mode not in ('tcp', 'udp'):
                problems.append(f'Config "{name}": a port\'s Mode is tcp or udp')
            if kind == 'Path' and not re.fullmatch(r'(rw|ro)(,(slave|shared))?', mode):
                problems.append(f'Config "{name}": a path\'s Mode is rw or ro')
            target = config.get('Target')
            if target in targets:
                problems.append(f'Config "{name}": Target {target} is used twice')
            targets.add(target)
        urls = [text(root, t) for t in ('Icon', 'TemplateURL', 'Project', 'Support', 'Registry')]
    elif root.tag == 'CommunityApplications':
        if len(text(root, 'Profile')) < 40:
            problems.append('<Profile> is under 40 characters')
        for tag in ('Icon', 'WebPage'):
            if not text(root, tag):
                problems.append(f'<{tag}> is missing or empty')
        urls = [text(root, t) for t in ('Icon', 'WebPage', 'Forum')]
    else:
        return [f'the root is <{root.tag}>, not <Container> or <CommunityApplications>']
    if check_urls:
        for url in filter(None, urls):
            if not answers(url):
                problems.append(f'{url} does not answer')
    return problems


def main(args):
    check_urls = '--check-urls' in args
    files = [a for a in args if not a.startswith('--')]
    if not files:
        print(__doc__)
        return 1
    failed = False
    for path in files:
        problems = check(path, check_urls)
        print(f'{path}: {"ok" if not problems else ""}')
        for p in problems:
            print(f'  {p}')
        failed = failed or bool(problems)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
