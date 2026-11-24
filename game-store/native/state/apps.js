// Copyright (C) 2026 half144 and PS5 React contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Additional attribution term: see LICENSE-ATTRIBUTION.
import {Http, Image} from '@ps5-react/core';
import {REMOTE_BASE} from './catalog.js';

// The apps feed is a small JSON list on the catalog host (apps.json). Its download links are not
// release files: each is `/api/latest`, which redirects to the project's newest asset, so the
// catalog never needs editing for a new version.
let list = [];
let loaded = false;

export const apps = () => list;

export async function loadApps() {
  if (loaded) return true;
  try {
    // The site's own copy is a CDN hit; the admin function costs a cold start. The list changes
    // only when a release is deployed, so the static copy comes first and the function is the
    // fallback for a host whose files are stale.
    let response = await Http.request(`${REMOTE_BASE}/apps.json`, {maxBytes: 512 * 1024}).catch(() => null);
    if (!response?.ok) response = await Http.request(`${REMOTE_BASE}/api/read?path=apps.json`, {maxBytes: 512 * 1024});
    if (!response.ok) { console.log(`apps: answered ${response.status}`); return false; }
    const data = JSON.parse(await response.text());
    if (!Array.isArray(data)) { console.log('apps: not a list'); return false; }
    list = data.filter(app => app && typeof app.id === 'string' && typeof app.title === 'string');
    // Resolve each app's newest asset here, once per tab visit: the download then goes straight to
    // the asset URL instead of a Vercel redirect → GitHub redirect chain, whose HTML hop made the
    // engine ask for browser verification. A failed lookup keeps the redirect link as a fallback.
    await Promise.all(list.map(async app => {
      try {
        const response = await Http.request(`${latestUrl(app)}&json=1`, {maxBytes: 4096});
        if (!response.ok) return;
        const answer = await response.json();
        if (answer && typeof answer.url === 'string' && /\.(zip|ffpkg|ffpfsc|ffpfs|exfat|pkg)$/i.test(answer.url)) {
          app.assetUrl = answer.url;
          app.assetVersion = answer.version || '';
        }
      } catch (error) { console.log(`apps: ${app.id} asset not resolved: ${error.message}`); }
    }));
    // Built and warmed now, not when the tab opens: the cards render their first frame with the art
    // already on disk.
    list.forEach(app => appGame(app));
    try { Image.warm(list.map(app => app.cover).filter(Boolean)); } catch (error) {
      console.log(`apps: covers not warmed: ${error.message}`);
    }
    loaded = true;
    return true;
  } catch (error) {
    console.log(`apps: load failed: ${error && error.message ? error.message : error}`);
    return false;
  }
}

export const latestUrl = app => app.assetUrl
  || `${REMOTE_BASE}/api/latest?repo=${encodeURIComponent(app.repo || '')}`
  + (app.match ? `&match=${encodeURIComponent(app.match)}` : '');

// An app shown through the game UI: the same fields a catalog card and page read, so the screens
// need no app-specific code. Its one "release" is the latest-asset redirect.
const built = new Map();
export function appGame(app) {
  if (!built.has(app.id)) {
    built.set(app.id, {
      id: app.id,
      title: app.title,
      platform: 'ps5',
      platforms: ['ps5'],
      app: true,
      genres: [app.category || 'Apps'],
      providers: ['Apps'],
      developer: app.developer || '',
      publisher: app.developer || '',
      recommendations: 0,
      sizeGb: 0,
      metacritic: null,
      releaseDate: '',
      features: [],
      titleId: app.id,
      art: {cover: app.cover, hero: app.cover, tint: '#3a3a44', coverFallbacks: []},
      about: [app.summary].filter(Boolean),
      shots: [],
      releases: [{
        id: `${app.id}-latest`, format: 'binary', filename: `${app.id}.binary`,
        url: latestUrl(app), browserUrl: '', requiresBrowser: false,
        sizeBytes: null, provider: 'Apps', source: 'Apps', label: 'Latest release', version: app.assetVersion || '',
      }],
    });
  }
  return built.get(app.id);
}
