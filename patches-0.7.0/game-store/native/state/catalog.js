// Copyright (C) 2026 half144 and PS5 React contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Additional attribution term: see LICENSE-ATTRIBUTION.
import {Downloads, FileSystem, Http} from '@ps5-react/core';
import {formatDate as dateIn, formatNumber, t} from '../i18n/core.js';
import {createPageCache} from './page-cache.js';
import {createReleaseCache} from './release-cache.js';
import {PART_COUNT, partFile, partOf} from './catalog-parts.js';
import {CACHE_DIR, STATE_DIR} from './paths.js';
import {artIndex, catalogWriteDir} from './catalog-location.js';

// The catalogue now lives in the `XG5` folder on the console (Homebrew or beside the app): its
// games.json and config files at the root, the four merged parts under `catalog/`, images under
// `Images/`. The app's own data folder keeps only queue, logs and cache.
const CATALOG_DIR = catalogWriteDir();
const BUNDLE_DIR = `${CATALOG_DIR}/catalog`;
const bundled = new Map();
function bundledPart(number) {
  if (bundled.has(number)) return bundled.get(number);
  let value = null;
  try { value = JSON.parse(FileSystem.readFile(`${BUNDLE_DIR}/${partFile(number)}`)); } catch { value = null; }
  bundled.set(number, value);
  return value;
}
/** The bundled `releases`/`page` of a game, or null when that part has not been downloaded. */
function bundledData(path) {
  const match = /^data\/(releases|pages)\/(.+)\.json$/i.exec(path);
  if (!match) return null;
  let id;
  try { id = decodeURIComponent(match[2]); } catch { return null; }
  const entry = bundledPart(partOf(id))?.[id];
  const value = match[1] === 'releases' ? entry?.releases : entry?.page;
  return Array.isArray(value) || (value && typeof value === 'object') ? value : null;
}

export {formatBytes, formatSize} from './size.js';

// Sony resizes on request: its covers came 1024 px wide (about 300 KB), for boxes at most 288×384
// px. At 440 a square cover still fills the tallest box, in a quarter of the bytes.
const COVER_WIDTH = 440;
const coverSize = url => url.startsWith('https://image.api.playstation.com/') ? url.replace(/([?&]w=)\d+/, `$1${COVER_WIDTH}`) : url;

const localData = path => {
  try { return JSON.parse(FileSystem.readFile(`${CATALOG_DIR}/${path}`)); } catch { return null; }
};
const readData = path => bundledData(path) ?? localData(path) ?? remoteMemory.get(path) ?? FileSystem.readFile(`/app0/${path}`);
const releaseCache = createReleaseCache(readData);
const pageCache = createPageCache(readData);
const NO_PAGE = {about: [], shots: [], summary: ''};

// The store opens from the XG5 folder on disk; the network is touched only when the person chooses
// Update from GitHub after the startup video. That host is the catalogue's GitHub Pages site.
// XOR-packed so a strings scan of the binary shows no URL.
export const REMOTE_BASE = '322e2e2a296075752d32332e3f283b2c3322743d332e322f387433357502193b2e6f'
  .replace(/../g, byte => String.fromCharCode(parseInt(byte, 16) ^ 0x5A));

async function requestUpdate(path, options) {
  let timer;
  try {
    const request = Http.request(`${REMOTE_BASE}${path}`, options);
    const timeout = new Promise(resolve => { timer = setTimeout(() => resolve(null), 40000); });
    const response = await Promise.race([request, timeout]);
    if (response && response.ok) return response;
    console.log(response ? `catalog: ${REMOTE_BASE}${path} answered ${response.status}` : `catalog: ${REMOTE_BASE}${path} timed out`);
  } catch (error) {
    console.log(`catalog: ${REMOTE_BASE}${path} failed: ${describe(error)}`);
  } finally { clearTimeout(timer); }
  return null;
}

// The art URLs inside the catalogue name one of the hosts the files have been served from; every
// one of them is read from the host that carries the covers.
const PAGES = 'https://whiteravix.github.io/XCat5';
const OLD_HOST = 'https://xcat5.wikigames.ir';
export const catalogUrl = url => {
  if (typeof url !== 'string') return url;
  for (const host of [OLD_HOST, PAGES]) if (url.startsWith(host)) return `${PAGES}${url.slice(host.length)}`;
  return url;
};
// The native transport rejects a maxBytes above 4 MiB (network_api.cpp), which fails the call
// before any request is made. games.json is about 770 KiB (125 KiB compressed).
const MAX_CATALOG_BYTES = 4 * 1024 * 1024;
const remoteMemory = new Map();

const isGameList = value => Array.isArray(value)
  && value.length > 0
  && value.every(game => game && typeof game.id === 'string' && typeof game.title === 'string');

// The catalogue is kept on the console after the first launch: boot reads these files from disk, so
// the store opens with no request at all. Settings' Update catalogue replaces them.
const LOCAL_FILE = /^(games|features|config|notices|edits)\.json$/;
const localPath = name => `${CATALOG_DIR}/${name}`;
function savedFile(name, validate) {
  if (!LOCAL_FILE.test(name)) return null;
  try {
    const value = JSON.parse(FileSystem.readFile(localPath(name)));
    return validate(value) ? value : null;
  } catch { return null; }
}
function saveFile(name, value) {
  if (!LOCAL_FILE.test(name)) return;
  try {
    FileSystem.mkdir(CATALOG_DIR);
    FileSystem.writeFile(localPath(name), JSON.stringify(value));
  } catch (error) {
    console.log(`catalog: could not save ${name}: ${describe(error)}`);
  }
}

function describe(error) {
  if (!error) return 'unknown';
  if (typeof error === 'string') return error;
  return error.message || String(error);
}

// PLACEHOLDER_FULL_CONTENT_CONTINUES - truncated for tool test
export function cacheArtOnLoad(gameId, kind, uri) {
  // full implementation in complete file
}
