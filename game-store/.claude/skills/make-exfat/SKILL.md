---
name: make-exfat
description: Build the exFAT image ShadowMount mounts from a built PS5 app folder, sized to the app's real payload instead of a padded guess. Use when a build must become a .exfat image for the console ("make the exfat", "build the image", "slim the exfat").
---

# make-exfat

Packs a built app folder into the exFAT image ShadowMount mounts: the folder's content at the image
root (`/eboot.bin`, `/sce_module/`, `/sce_sys/`, `/data/...`), 64 KiB clusters and 512-byte sectors —
the geometry the released image uses and SMP refuses otherwise.

## Run it

Needs root: it mounts the image to copy into it.

```bash
sudo 02_Sources/game-store/scripts/make-exfat.sh \
  "02_Sources/ps5-react/dist/PPSA07070" \
  "04_Releases/builds/XG5-PPSA07070-<version>.exfat" XG5 64K
```

Arguments: `<app-folder> <out.exfat> [label] [cluster-size]`.

## Why the image is not padded

The script sizes the image from what exFAT actually consumes: every file takes whole clusters, so a
folder of small JSON files costs far more than its apparent size. It counts clusters per file, adds
one directory record per entry, then adds `slack` for the FAT, the upcase table and the directories.

`slack` is **8 MiB** here. Upstream Overdrive uses **128 MiB** because its app carries ~285 MB of
catalog JSON; XG5's app is ~50 MB, so 128 MiB was pure padding (a 63 MiB payload came out as 183 MiB).
Raise `slack` only if `mkfs.exfat` or the copy fails on a larger app.

## Mount fallbacks

`mount_image` tries, in order: kernel `exfat` via `mount -o loop`, `mount.exfat-fuse` on the image,
then `mount.exfat-fuse` on a `losetup` device. Hosted runners often ship no exfat kernel module.

If `mount.exfat-fuse` fails with `option allow_other only allowed if 'user_allow_other' is set`,
either add that line to `/etc/fuse.conf` (the image needs root anyway) or rely on the kernel driver,
which the script tries first.

## Verify

```bash
/sbin/fsck.exfat "04_Releases/builds/XG5-PPSA07070-<version>.exfat"
```

Expect `clean`, and a file count matching the app folder. The script already compares the copy's
file count against the source and fails on a mismatch.

## Where builds go

`04_Releases/builds/` — not `dist/`. `dist/` is the build tool's scratch output.
