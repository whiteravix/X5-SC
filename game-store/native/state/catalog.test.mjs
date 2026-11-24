// Copyright (C) 2026 half144 and PS5 React contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Additional attribution term: see LICENSE-ATTRIBUTION.

// One card per work: history and favorites saved under a hidden twin must open the work's listed
// card, never the twin itself — that put a second card of the same game on the first screen.
import assert from 'node:assert/strict';
import test from 'node:test';
import {Http} from '@ps5-react/core';
import {activeNotice, getGame, loadRemoteCatalog, loadRemoteConfig, listedId, reloadCatalog, REMOTE_BASE, twins, warmGame} from './catalog.js';

const CATALOG = [
  {id: 'CUSA57220', title: 'EA SPORTS FC 27', platform: 'ps4', work: 101, genres: [], art: {}},
  {id: 'PPSA34015', title: 'EA SPORTS FC 27', platform: 'ps5', work: 101, genres: [], art: {}},
];

test('the packed catalog host decodes whole', () => {
  // The address exists only assembled in memory; assert its shape, never spell it out here.
  assert.match(REMOTE_BASE, /^https:\/\/[a-z0-9.-]+(\.[a-z]+)+(\/[A-Za-z0-9_-]*)?$/);
});

test('a hidden twin maps to its work’s listed card, whichever platform was saved', async () => {
  Http.request = async () => ({ok: true, status: 200, text: async () => JSON.stringify(CATALOG)});
  assert.equal(await loadRemoteCatalog(), true);
  assert.deepEqual(twins.map(twin => twin.id), ['CUSA57220']);
  assert.equal(listedId('CUSA57220'), 'PPSA34015');
  assert.equal(listedId('PPSA34015'), 'PPSA34015');
});

// Opening a game warms every edition at once; the transport drops the ninth request in flight, and
// the dropped file left the page without sources. Catalog reads share three slots: a game's links
// and page text load together, and the cap stays under eight however many pages ask.
test('catalog files share two requests at a time and never more', async () => {
  let live = 0, most = 0;
  Http.request = async url => {
    live++; most = Math.max(most, live);
    await new Promise(resolve => setTimeout(resolve, 5));
    live--;
    const body = url.includes('/pages/') ? '{"about":[],"shots":[]}' : '[]';
    return {ok: true, status: 200, text: async () => body};
  };
  await Promise.all(['PPSA00001', 'PPSA00002', 'PPSA00003'].map(warmGame));
  assert.equal(most, 2);
});

// The owner edits the catalog on the host: a title, a cover and a game's summary change with no
// rebuild, and an expired notice never shows.
test('remote config, edits and notices apply without touching games.json', async () => {
  const bodies = {
    'config.json': JSON.stringify({strings: {en: {'notice.continue': 'OK'}}}),
    'notices.json': JSON.stringify([
      {id: 'old', en: ['expired'], fa: [], expires: '2000-01-01'},
      {id: 'now', en: ['Maintenance tonight.'], fa: ['امشب'], expires: '2999-01-01'},
    ]),
    'edits.json': JSON.stringify({PPSA1: {title: 'Fixed Title', art: {cover: 'covers/PPSA1.jpg'}, page: {summary: 'Edited'}}}),
    'games.json': JSON.stringify([{id: 'PPSA1', title: 'Old', platform: 'ps5', work: 1, genres: [], art: {cover: 'old.jpg'}}]),
    'features.json': '[]',
  };
  Http.request = async url => {
    const name = Object.keys(bodies).find(key => url.includes('path=' + key));
    const body = name ? bodies[name] : url.includes('data/pages/') ? '{"about":[],"shots":[]}' : '[]';
    return {ok: true, status: 200, text: async () => body};
  };
  const config = await loadRemoteConfig();
  assert.equal(config.strings.en['notice.continue'], 'OK');
  assert.equal(activeNotice(Date.parse('2026-11-18T12:00:00Z'))?.id, 'now');
  assert.equal(activeNotice(Date.parse('3000-01-01T12:00:00Z')), null);
  await reloadCatalog();
  assert.equal(getGame('PPSA1').title, 'Fixed Title');
  assert.equal(getGame('PPSA1').art.cover, 'covers/PPSA1.jpg');
  await warmGame('PPSA1');
 
  assert.equal(getGame('PPSA1').shortDescription, 'Edited');
});
