import importlib.util
import re
import requests
from bs4 import BeautifulSoup

spec = importlib.util.spec_from_file_location('d', '/home/ravix/Claude/XG5 Project/03_Catalog/tools/discover-missing.py')
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
row = {'id': 'CUSA18536', 'title': "Assassin's Creed® Valhalla", 'platform': 'ps4'}
response = requests.get('https://top2download.biz/assassins-creed-valhalla/', headers=d.HEADERS, timeout=30)
soup = BeautifulSoup(response.text, 'html.parser')
heading = soup.find(['h1', 'h2'])
title = soup.title.get_text(' ', strip=True) if soup.title else ''
head = heading.get_text(' ', strip=True) if heading else ''
print('title:', title[:160])
print('head:', head[:160])
print('wanted:', d.significant(row['title']))
clean = re.sub(r'\bv?\d+(?:\.\d+)+\b', ' ', f'{title} {head}')
print('clean:', clean[:160])
print('head tokens:', sorted(set(d.tokens(clean)))[:60])
print('extras:', {w for w in set(d.tokens(clean)) if d.SEQUEL.match(w)} - {w for w in d.significant(row['title']) if w.isdigit() or w in d.ROMAN})
print('score:', d.page_score(requests.Session(), 'https://top2download.biz/assassins-creed-valhalla/', row))
