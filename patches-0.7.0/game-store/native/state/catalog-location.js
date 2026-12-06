// Copyright (C) 2026 half144 and PS5 React contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Additional attribution term: see LICENSE-ATTRIBUTION.

import {fs, path} from "@ps5-react/core";

const IMAGE_ROOT = "XG5/Images";
const FOLDERS = {covers: "covers", heroes: "heroes", logos: "logos"};

/** Scan XG5/Images/{covers|heroes|logos} for files named by game id (stem). */
export function buildArtIndex() {
  const index = {covers: {}, heroes: {}, logos: {}};
  for (const [key, folder] of Object.entries(FOLDERS)) {
    const dir = path.join(IMAGE_ROOT, folder);
    try {
      if (!fs.exists(dir)) continue;
      for (const name of fs.readdir(dir)) {
        const stem = name.replace(/\.[^.]+$/, "");
        if (!stem) continue;
        index[key][stem] = path.join(dir, name);
      }
    } catch (e) {
      // ignore missing / unreadable
    }
  }
  return index;
}

export function localArtPath(artIndex, id, kind) {
  if (!artIndex || !id) return null;
  const map = artIndex[kind === "cover" ? "covers" : kind === "hero" ? "heroes" : "logos"];
  return map?.[id] || null;
}
