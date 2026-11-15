// Copyright (C) 2026 half144 and PS5 React contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Additional attribution term: see LICENSE-ATTRIBUTION.
import {Http} from '@ps5-react/core';

const API = 'https://api.github.com/repos';
const MAX = 2 * 1024 * 1024;

function matchAsset(app, name) {
  if (app.asset) return name === app.asset;
  if (app.assetPrefix || app.assetSuffix) {
    if (app.assetPrefix && !name.startsWith(app.assetPrefix)) return false;
    if (app.assetSuffix && !name.endsWith(app.assetSuffix)) return false;
    return true;
  }
  return /\.zip$/i.test(name) && !/kit|linux|macos|windows|sha256/i.test(name);
}

/**
 * Resolves the current GitHub release download for an app entry from apps.json.
 * Uses /releases/latest, or the newest release (including prereleases) when app.prerelease is true.
 */
export async function resolveLatest(app) {
  try {
    let release;
    if (app.prerelease) {
      const response = await Http.request(`${API}/${app.repo}/releases?per_page=15`, {maxBytes: MAX});
      if (!response?.ok) return null;
      const list = JSON.parse(await response.text());
      if (!Array.isArray(list) || !list.length) return null;
      release = list[0];
    } else {
      const response = await Http.request(`${API}/${app.repo}/releases/latest`, {maxBytes: MAX});
      if (!response?.ok) return null;
      release = JSON.parse(await response.text());
    }
    const asset = (release.assets || []).find(a => matchAsset(app, a.name));
    if (!asset?.browser_download_url) return null;
    return {
      tag: release.tag_name || '',
      name: asset.name,
      url: asset.browser_download_url,
      size: asset.size || 0,
    };
  } catch (error) {
    console.error(`apps: resolve ${app.id} failed: ${error && error.message ? error.message : error}`);
    return null;
  }
}
