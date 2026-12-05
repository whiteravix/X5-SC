#!/usr/bin/env python3
"""Local catalogue editor for the XG5 catalogue folder.

    python3 catalog-editor.py [--catalog DIR] [--port 8766]

Serves a small UI on 127.0.0.1 that previews each game the way the app's game page shows it
(cover/hero/logo, about, screenshots, warning, release groups) and edits games.json,
data/releases/<id>.json and data/pages/<id>.json. Adding a game creates its empty files; uploading
art writes covers/heroes/logos. A Rebuild button runs tools/build-catalog-parts.mjs.
"""
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

ART_BASE = 'https://whiteravix.github.io/XCat5'
ID_OK = re.compile(r'^[A-Za-z0-9_-]{4,32}$')
KEEP = ('covers', 'heroes', 'logos')
# Editor-only files stay out of the catalogue folder, which is what ships to consoles.
EDITOR_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUP_DIR = os.path.join(EDITOR_DIR, 'backups')
DEFAULT_CATALOG = os.path.abspath(os.path.join(EDITOR_DIR, '..', 'xg5-catalog'))


class Catalog:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.games_path = os.path.join(self.root, 'games.json')
        self.lock = __import__('threading').Lock()

    def path(self, *parts):
        return os.path.join(self.root, *parts)

    def games(self):
        with open(self.games_path, encoding='utf-8') as file_obj:
            return json.load(file_obj)

    def game(self, title_id):
        return next((game for game in self.games() if game.get('id') == title_id), None)

    def read_json(self, relative, default):
        try:
            with open(self.path(relative), encoding='utf-8') as file_obj:
                return json.load(file_obj)
        except (OSError, ValueError):
            return default

    def write_json(self, relative, value):
        path = self.path(relative)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        temp = path + '.tmp'
        with open(temp, 'w', encoding='utf-8') as file_obj:
            json.dump(value, file_obj, ensure_ascii=False, indent=2)
            file_obj.write('\n')
        os.replace(temp, path)

    def save_games(self, games):
        with self.lock:
            if os.path.isfile(self.games_path):
                # The backup is the editor's, not the catalogue's: it stays in the editor folder.
                os.makedirs(BACKUP_DIR, exist_ok=True)
                name = re.sub(r'[^A-Za-z0-9_.-]+', '_', self.root.strip('/')) or 'catalog'
                shutil.copyfile(self.games_path, os.path.join(BACKUP_DIR, f'{name}.games.json.bak'))
            self.write_json('games.json', games)

    def save_game(self, title_id, patch):
        games = self.games()
        target = next((game for game in games if game.get('id') == title_id), None)
        if target is None:
            return None
        for key, value in patch.items():
            if key == 'id':
                continue
            target[key] = value
        self.save_games(games)
        return target

    def add_game(self, title_id, title, platform):
        games = self.games()
        if any(game.get('id') == title_id for game in games):
            raise ValueError('that title id already exists')
        game = {'id': title_id, 'title': title, 'platform': platform, 'work': None, 'providers': [],
                'direct': True, 'genres': [], 'releaseDate': '', 'recommendations': 0,
                'metacritic': None, 'sizeGb': None, 'art': {}, 'warning': None}
        games.append(game)
        self.save_games(games)
        self.write_json(f'data/releases/{title_id}.json', [])
        self.write_json(f'data/pages/{title_id}.json', {'about': [], 'shots': [], 'summary': ''})
        return game

    def local_art(self, title_id, kind):
        for ext in ('jpg', 'jpeg', 'png', 'webp'):
            name = f'{kind}s/{title_id}.{ext}'
            if os.path.isfile(self.path(name)):
                return name
        return None

    def game_bundle(self, title_id):
        return {
            'game': self.game(title_id),
            'releases': self.read_json(f'data/releases/{title_id}.json', []),
            'page': self.read_json(f'data/pages/{title_id}.json', {'about': [], 'shots': [], 'summary': ''}),
            'local': {kind: self.local_art(title_id, kind) for kind in ('cover', 'hero', 'logo')},
        }

    def save_art(self, title_id, kind, filename, data):
        ext = (os.path.splitext(filename or '')[1] or '.jpg').lower().lstrip('.')
        if ext not in ('jpg', 'jpeg', 'png', 'webp'):
            raise ValueError('image must be jpg, png or webp')
        folder = self.path(f'{kind}s')
        os.makedirs(folder, exist_ok=True)
        target = os.path.join(folder, f'{title_id}.{ext}')
        # A replacement in another format must not leave the old file to win the preview lookup.
        for other in ('jpg', 'jpeg', 'png', 'webp'):
            stale = os.path.join(folder, f'{title_id}.{other}')
            if stale != target and os.path.isfile(stale):
                os.remove(stale)
        with open(target, 'wb') as file_obj:
            file_obj.write(data)
        url = f'{ART_BASE}/{kind}s/{title_id}.{ext}'
        game = self.save_game(title_id, {'art': {**(self.game(title_id) or {}).get('art', {}), kind: url}})
        return {'url': url, 'game': game}

    def rebuild(self):
        script = self.path('tools', 'build-catalog-parts.mjs')
        result = subprocess.run(['node', script], cwd=self.root, capture_output=True, text=True, timeout=120)
        version = ''
        try:
            with open(self.path('data', 'catalog-version.json'), encoding='utf-8') as file_obj:
                version = json.load(file_obj).get('version', '')
        except (OSError, ValueError):
            pass
        return {'ok': result.returncode == 0, 'output': (result.stdout + result.stderr).strip()[-2000:],
                'version': version}


CATALOG = None


class Handler(BaseHTTPRequestHandler):
    server_version = 'XG5CatalogEditor/1.0'

    def log_message(self, fmt, *args):
        pass

    def send_json(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, content_type):
        with open(path, 'rb') as file_obj:
            body = file_obj.read()
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self, limit=30 * 1024 * 1024):
        length = int(self.headers.get('Content-Length') or 0)
        if length <= 0 or length > limit:
            raise ValueError('bad request size')
        return json.loads(self.rfile.read(length) or b'{}')

    def do_GET(self):
        parsed = urlparse(self.path)
        route = unquote(parsed.path)
        try:
            if route == '/':
                return self.send_file(os.path.join(os.path.dirname(__file__), 'catalog-editor.html'),
                                      'text/html; charset=utf-8')
            if route == '/api/root':
                return self.send_json(200, {'root': CATALOG.root,
                                            'games': sum(1 for _ in CATALOG.games())})
            if route == '/api/games':
                games = CATALOG.games()
                return self.send_json(200, [{'id': g.get('id'), 'title': g.get('title'),
                                             'platform': g.get('platform'),
                                             'work': g.get('work'),
                                             'cover': (g.get('art') or {}).get('cover'),
                                             'localCover': CATALOG.local_art(g.get('id'), 'cover')}
                                            for g in games])
            match = re.match(r'^/api/game/([^/]+)$', route)
            if match:
                bundle = CATALOG.game_bundle(match.group(1))
                return self.send_json(200 if bundle['game'] else 404, bundle)
            match = re.match(r'^/media/(.+)$', route)
            if match:
                relative = match.group(1)
                path = os.path.abspath(os.path.join(CATALOG.root, relative))
                if not path.startswith(CATALOG.root + os.sep) or not path.lower().endswith(
                        ('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                    return self.send_json(404, {'error': 'not found'})
                if not os.path.isfile(path):
                    return self.send_json(404, {'error': 'not found'})
                ext = os.path.splitext(path)[1].lower()
                kind = 'image/png' if ext == '.png' else 'image/webp' if ext == '.webp' else 'image/jpeg'
                return self.send_file(path, kind)
            return self.send_json(404, {'error': 'not found'})
        except Exception as error:  # keep the editor alive on a bad request
            return self.send_json(500, {'error': str(error)})

    def do_POST(self):
        global CATALOG
        route = unquote(urlparse(self.path).path)
        try:
            payload = self.body()
            match = re.match(r'^/api/game/([^/]+)$', route)
            if match:
                game = CATALOG.save_game(match.group(1), payload)
                return self.send_json(200 if game else 404, game or {'error': 'no such game'})
            match = re.match(r'^/api/releases/([^/]+)$', route)
            if match:
                releases = payload.get('releases')
                if not isinstance(releases, list):
                    raise ValueError('releases must be a list')
                CATALOG.write_json(f'data/releases/{match.group(1)}.json', releases)
                return self.send_json(200, {'saved': len(releases)})
            match = re.match(r'^/api/page/([^/]+)$', route)
            if match:
                page = payload.get('page')
                if not isinstance(page, dict):
                    raise ValueError('page must be an object')
                page = {'about': [str(x) for x in page.get('about') or []],
                        'shots': [str(x) for x in page.get('shots') or []],
                        'summary': str(page.get('summary') or '')}
                CATALOG.write_json(f'data/pages/{match.group(1)}.json', page)
                return self.send_json(200, page)
            if route == '/api/open':
                target = os.path.expanduser(str(payload.get('path') or '').strip())
                if not target or not os.path.isdir(target):
                    raise ValueError('folder not found: ' + (target or '(empty)'))
                if not os.path.isfile(os.path.join(target, 'games.json')):
                    raise ValueError('that folder has no games.json')
                CATALOG = Catalog(target)
                return self.send_json(200, {'root': CATALOG.root,
                                            'games': sum(1 for _ in CATALOG.games())})
            if route == '/api/new':
                title_id = str(payload.get('id') or '').strip().upper()
                if not ID_OK.match(title_id):
                    raise ValueError('title id must be letters/digits, 4-32 characters')
                game = CATALOG.add_game(title_id, str(payload.get('title') or title_id).strip(),
                                        'ps5' if payload.get('platform') == 'ps5' else 'ps4')
                return self.send_json(200, game)
            if route == '/api/upload':
                title_id = str(payload.get('id') or '').strip()
                kind = str(payload.get('kind') or '')
                if kind not in ('cover', 'hero', 'logo') or not ID_OK.match(title_id):
                    raise ValueError('bad upload target')
                raw = str(payload.get('data') or '')
                if ',' in raw:
                    raw = raw.split(',', 1)[1]
                data = base64.b64decode(raw, validate=False)
                if not data:
                    raise ValueError('empty image')
                return self.send_json(200, CATALOG.save_art(title_id, kind, payload.get('filename'), data))
            if route == '/api/rebuild':
                return self.send_json(200, CATALOG.rebuild())
            return self.send_json(404, {'error': 'not found'})
        except Exception as error:
            return self.send_json(400, {'error': str(error)})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--catalog', default=os.environ.get('XG5_CATALOG', DEFAULT_CATALOG))
    parser.add_argument('--port', type=int, default=8766)
    args = parser.parse_args()
    global CATALOG
    CATALOG = Catalog(args.catalog)
    if not os.path.isfile(CATALOG.games_path):
        raise SystemExit(f'games.json not found in {CATALOG.root}')
    server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    print(f'Catalogue editor → http://127.0.0.1:{args.port}/')
    print(f'Catalogue        → {CATALOG.root}')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nbye')


if __name__ == '__main__':
    main()
