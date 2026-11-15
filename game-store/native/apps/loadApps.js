// Copyright (C) 2026 half144 and PS5 React contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Additional attribution term: see LICENSE-ATTRIBUTION.
import {Http} from '@ps5-react/core';
import {REMOTE_BASE} from '../state/catalog.js';

const MAX = 1 * 1024 * 1024;

/** Loads the remote apps list from the catalog host. */
export async function loadApps() {
  try {
    const response = await Http.request(`${REMOTE_BASE}/apps.json`, {maxBytes: MAX});
    if (!response?.ok) return null;
    const list = JSON.parse(await response.text());
    if (!Array.isArray(list)) return null;
    return list.filter(app => app && typeof app.id === 'string' && typeof app.title === 'string' && app.repo);
  } catch (error) {
    console.error(`apps: load failed: ${error && error.message ? error.message : error}`);
    return null;
  }
}
