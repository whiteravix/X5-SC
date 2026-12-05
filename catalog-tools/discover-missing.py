#!/usr/bin/env python3
"""Find the site page of each catalogued game that the four new scrapes missed.

Reads ../catalog-untouched.md, asks each site's WordPress search API by game name, and keeps each
game's best-matching console page. The title IDs come from the links on that page, not from the old
catalogue entry. Writes one URL list per site to ../scrape-missing/<site>/urls.txt plus found.json.
"""
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote_plus, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'scrape-missing')
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                         '(KHTML, like Gecko) Chrome/126.0 Safari/537.36',
           'Accept-Language': 'fa-IR,fa;q=0.9,en;q=0.8'}
SITES = {
    'p30day': {'host': 'www.p30day.ir', 'api': 'https://www.p30day.ir/wp-json/wp/v2/search?search={}&per_page=20'},
    'top2': {'host': 'top2download.biz', 'api': 'https://top2download.biz/wp-json/wp/v2/search?search={}&per_page=20'},
}
ID_RE = re.compile(r'\b(?:PPSA|PPSX|CUSA|PCAS|UCES|ULES|BLES|BCUS)\d{5}\b', re.I)
CONSOLE = re.compile(r'(?:^|[-/])(?:ps[45])(?:[-/]|\d|$)|PS[45]|playstation[-\s]?[45]', re.I)


def norm(value):
    value = value.lower().replace('™', '').replace('®', '')
    return re.sub(r'[^a-z0-9]+', ' ', value).strip()


def rows():
    out = []
    with open(os.path.join(ROOT, 'catalog-untouched.md'), encoding='utf-8') as file_obj:
        for line in file_obj:
            match = re.match(r'\| (\w+\d{5}) \| (.+?) \| (ps[45]) \| (.*?) \| (\d+) \|', line)
            if match:
                out.append({'id': match.group(1), 'title': match.group(2), 'platform': match.group(3)})
    return out


def search(session, site, query):
    try:
        response = session.get(SITES[site]['api'].format(quote_plus(query)), headers=HEADERS, timeout=30)
        if response.status_code == 200:
            items = response.json()
            if isinstance(items, list):
                return [item for item in items if isinstance(item, dict) and item.get('url')]
    except (requests.RequestException, ValueError):
        pass
    return []


def queries_for(title, platform):
    """Search text without ™/®/© and apostrophes: the API misses titles that carry them."""
    clean = title.replace('™', ' ').replace('®', ' ').replace('©', ' ')
    clean = re.sub(r"[’'`]", '', clean)
    clean = re.sub(r'\s+', ' ', clean).strip()
    # The query keeps the source's own words ("Assassins", not the singularised matcher form).
    words = [word for word in norm(clean).split() if len(word) >= 3 and word not in STOP]
    out = [clean, f'{clean} {platform}', ' '.join(words[:3]), ' '.join(words[:2])]
    return list(dict.fromkeys(query for query in out if query))


def candidates(session, site, row):
    """Console-looking search hits for the title, closest title first."""
    wanted = norm(row['title'])
    hits = []
    for query in queries_for(row['title'], row['platform']):
        hits.extend(search(session, site, query))
    seen, found = set(), []
    for item in hits:
        url = str(item.get('url') or '').split('#')[0]
        parsed = urlparse(url)
        if parsed.hostname != SITES[site]['host'] or url in seen:
            continue
        title = str(item.get('title') or '')
        blob = norm(f'{title} {parsed.path}')
        if not CONSOLE.search(f'{url} {title}'):
            continue
        score = sum(word in blob for word in wanted.split()) / max(1, len(wanted.split()))
        seen.add(url)
        found.append((score, url))
    found.sort(key=lambda pair: -pair[0])
    return [url for _, url in found[:6]]


STOP = {'the', 'and', 'of', 'for', 'edition', 'definitive', 'deluxe', 'complete', 'gold',
        'remastered', 'remake', 'game', 'ps4', 'ps5', 'a'}
ROMAN = {'ii', 'iii', 'iv', 'vi', 'vii', 'viii', 'ix', 'x'}
SEQUEL = re.compile(r'^(?:[2-9]|1[0-9]|ii|iii|iv|v|vi|vii|viii|ix|x)$')


def tokens(text):
    # Exact words, singularised: "Bound" is not "Unbound", "Assassins" is "Assassin".
    out = []
    for word in norm(text).split():
        if len(word) > 3 and word.endswith('s') and not word.endswith('ss'):
            word = word[:-1]
        out.append(word)
    return out


def significant(title):
    return [word for word in tokens(title) if word not in STOP and (len(word) >= 3 or word.isdigit())]


def page_check(session, url, row):
    """(exact, loose): exact when the page names this game and no sequel; loose is the word share."""
    wanted = significant(row['title'])
    if not wanted:
        return False, 0
    try:
        response = session.get(url, headers=HEADERS, timeout=30)
        if response.status_code != 200:
            return False, 0
    except requests.RequestException:
        return False, 0
    soup = BeautifulSoup(response.text, 'html.parser')
    heading = soup.find(['h1', 'h2'])
    title = soup.title.get_text(' ', strip=True) if soup.title else ''
    head = heading.get_text(' ', strip=True) if heading else ''
    # Version strings are not sequel numbers. The site's own name ("تاپ 2 دانلود") is not either,
    # so sequel numbers are read from the page's heading only, never the document title.
    def strip_versions(value):
        return re.sub(r'\bv?\d+(?:\.\d+)+\b', ' ', value)

    all_tokens = set(tokens(f'{strip_versions(title)} {strip_versions(head)} {url}'))
    share = sum(word in all_tokens for word in wanted) / len(wanted)
    if share < 1:
        return False, share
    game_numbers = {word for word in wanted if word.isdigit() or word in ROMAN}
    extras = {word for word in set(tokens(strip_versions(head or title))) if SEQUEL.match(word)} - game_numbers
    return (False, share) if extras else (True, 1)


def find_one(site, row):
    session = requests.Session()
    best = (0, None, False)
    for url in candidates(session, site, row):
        exact, score = page_check(session, url, row)
        if exact:
            return site, row['id'], url, None, True
        if score > best[0]:
            best = (score, url, False)
        time.sleep(0.15)
    # A loose match is still the same franchise or a bundle page; the report marks it as loose.
    return site, row['id'], (best[1] if best[0] >= 0.5 else None), None, best[2]


def main():
    games = rows()
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    if limit:
        games = games[:limit]
    print(f'{len(games)} games to look up on {len(SITES)} sites', flush=True)
    os.makedirs(OUT, exist_ok=True)
    jobs = [(site, row) for site in SITES for row in games]
    found = {site: [] for site in SITES}
    misses = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for site, title_id, url, error, exact in pool.map(lambda job: find_one(*job), jobs):
            if url:
                found[site].append({'id': title_id, 'url': url, 'exact': exact})
                print(f"FOUND{'=' if exact else '~'} {site} {title_id} {url}", flush=True)
            else:
                misses.append({'site': site, 'id': title_id})
    for site, items in found.items():
        folder = os.path.join(OUT, site)
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, 'urls.txt'), 'w', encoding='utf-8') as file_obj:
            file_obj.write('\n'.join(item['url'] for item in items) + ('\n' if items else ''))
        print(f'{site}: {len(items)} page(s) with the exact title id', flush=True)
    with open(os.path.join(OUT, 'found.json'), 'w', encoding='utf-8') as file_obj:
        json.dump({'found': found, 'misses': misses}, file_obj, ensure_ascii=False, indent=2)
    print(f'misses: {len(misses)} (see {OUT}/found.json)', flush=True)


if __name__ == '__main__':
    main()
