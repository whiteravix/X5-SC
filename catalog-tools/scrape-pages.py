#!/usr/bin/env python3
"""Run the user's multi-site scraper over the pages discover-missing.py found.

Loads /home/ravix/Downloads/n/multi_dl_tool_resume.py as a module (its own data folder untouched),
points its DATA_DIR at ../scrape-missing, and extracts each site's urls.txt with variant grouping.
"""
import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = '/home/ravix/Downloads/n/multi_dl_tool_resume.py'
OUT = os.path.join(ROOT, 'scrape-missing')

spec = importlib.util.spec_from_file_location('multi_dl_tool', TOOL)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)
tool.DATA_DIR = OUT

for site in ('p30day', 'top2'):
    path = os.path.join(OUT, site, 'urls.txt')
    if not os.path.isfile(path):
        print(f'{site}: no urls.txt, skipped')
        continue
    with open(path, encoding='utf-8') as file_obj:
        urls = [line.strip() for line in file_obj if line.strip()]
    if not urls:
        print(f'{site}: empty list, skipped')
        continue
    print(f'{site}: scraping {len(urls)} page(s)', flush=True)
    job = tool.new_job('downloads')
    tool.job_downloads(job, site, urls, exts=['rar', 'zip', '7z', 'pkg'], group_variants=True, resume=True)
    for line in job.get('log') or []:
        print(line, flush=True)
    result = job.get('result') or {}
    print(f"{site}: status={job['status']} games={result.get('game_count')} links={result.get('total_links')}",
          flush=True)
    if job['status'] == 'error':
        sys.exit(1)
