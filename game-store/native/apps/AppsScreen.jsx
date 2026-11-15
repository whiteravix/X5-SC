// Copyright (C) 2026 half144 and PS5 React contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Additional attribution term: see LICENSE-ATTRIBUTION.
import {useCallback, useEffect, useState} from 'react';
import {View, Text, Image, ScrollView, FocusScope, Http} from '@ps5-react/core';
import {useT} from '../i18n/index.js';
import {formatBytes} from '../state/size.js';
import {ButtonHints} from '../ui/ButtonHints.jsx';
import {FocusRing} from '../ui/FocusRing.jsx';
import {HINT} from '../ui/Legend.jsx';
import {colors} from '../ui/colors.js';
import {loadApps} from './loadApps.js';
import {resolveLatest} from './resolveLatest.js';

const HINTS = [HINT.select, HINT.back, HINT.sections];

function AppRow({app, focusKey, autoFocus, status, onPress}) {
  const detail = status?.tag
    ? `${status.tag}${status.size ? ` · ${formatBytes(status.size)}` : ''}`
    : status?.error
      ? status.error
      : status?.loading
        ? '…'
        : app.category || '';
  return (
    <View focusKey={focusKey} autoFocus={autoFocus} onPress={onPress}
      className="h-[88px] flex-row items-center gap-4 rounded-xl px-4 focused:bg-surface-2">
      <FocusRing />
      <Image source={{uri: app.icon}} resizeMode="cover"
        style={{width: 64, height: 64, borderRadius: 12, backgroundColor: colors.surface}} />
      <View className="min-w-0 flex-1 gap-0.5">
        <Text className="font-sans text-[17px] font-semibold text-fg truncate">{app.title}</Text>
        <Text className="font-sans text-[14px] text-muted truncate">
          {app.developer}{app.category ? ` · ${app.category}` : ''}
        </Text>
        <Text className="font-sans text-[13px] text-subtle truncate">{detail}</Text>
      </View>
      <Text className="font-sans text-[14px] font-semibold text-fg">
        {status?.loading ? '…' : 'Download'}
      </Text>
    </View>
  );
}

/** Homebrew apps from the catalog host. Cross resolves the latest GitHub release. */
export function AppsScreen({onBack}) {
  const t = useT();
  const [apps, setApps] = useState(null);
  const [status, setStatus] = useState({});
  const [notice, setNotice] = useState('');

  useEffect(() => {
    let live = true;
    loadApps().then(list => { if (live) setApps(list); });
    return () => { live = false; };
  }, []);

  const download = useCallback(async app => {
    setStatus(s => ({...s, [app.id]: {loading: true}}));
    setNotice('');
    const latest = await resolveLatest(app);
    if (!latest) {
      setStatus(s => ({...s, [app.id]: {error: 'Could not reach GitHub'}}));
      setNotice(`Could not resolve latest for ${app.title}`);
      return;
    }
    setStatus(s => ({...s, [app.id]: {tag: latest.tag, size: latest.size, url: latest.url}}));
    setNotice(`${app.title} ${latest.tag} — ${latest.name}`);
    try {
      await Http.request(latest.url, {maxBytes: 64 * 1024});
    } catch (error) {
      console.log(`[apps] download start ${app.id}: ${error && error.message ? error.message : error}`);
    }
  }, []);

  return (
    <FocusScope autoFocus onBack={() => { onBack(); return true; }}>
      <View className="flex-1">
        <View className="flex-row items-end justify-between px-8 pt-8 pb-6">
          <Text className="font-sans text-xl font-semibold tracking-tight text-fg">
            {t('nav.apps') === 'nav.apps' ? 'Apps' : t('nav.apps')}
          </Text>
          <Text className="max-w-[520px] text-end font-sans text-sm text-muted line-clamp-2">{notice}</Text>
        </View>
        <ScrollView className="flex-1 px-8">
          <View className="gap-2 pb-10">
            {apps == null ? (
              <Text className="font-sans text-base text-muted">Loading…</Text>
            ) : !apps.length ? (
              <Text className="font-sans text-base text-muted">No apps listed.</Text>
            ) : apps.map((app, index) => (
              <AppRow key={app.id} app={app} focusKey={`apps:${app.id}`} autoFocus={index === 0}
                status={status[app.id]} onPress={() => download(app)} />
            ))}
          </View>
        </ScrollView>
        <ButtonHints hints={HINTS} />
      </View>
    </FocusScope>
  );
}
