# PS5 Jailbreak Manual (Y2JB) — for Ravix & Claude

**Why this exists:** So you never have to rediscover this after a reset, and so Claude can talk you through it from this doc if you're stuck.
**Works for:** PS5 Slim (CFI-2000B), **FW 12.4** (p2jb supports FW 9.00 – 12.40)
**Method:** Y2JB — exploit via the **YouTube app** (PPSA01650)

---

## 1. What Y2JB actually is (mental model)

- Y2JB = a **userland code-execution exploit** that runs inside the **YouTube app** (JS engine). No USB, no soldering, no jig.
- The Y2JB UI is a **web page served by the exploited YouTube app**. On PC, open YouTube in a browser, then navigate to the Y2JB URL.
- Release has two parts:
  - `Y2JB_backup_*.zip` — **pre-made backup files** for a **non-jailbroken** console. Restoring via Sony's official backup/restore **factory-resets the console** but leaves the exploit pre-loaded. This is the "restore from backup" path after a reset.
  - `Y2JB_download0_*.zip` — the YouTube app exploit payload (`download0.dat`).
- The jailbreak flow (from `main.js`, verified against the actual files in `~/Downloads/y2jb_update/`):
  1. **userland exploit** → JS code running in YouTube with kernel-access primitives
  2. **kernel exploit** (`p2jb.js`) — FW 12.4 uses `start_p2jb()` (cr_ref overflow via kqueueex). `start_lapse()` only for FW ≤ 10.01.
  3. **elfldr stage** — `load_aioshellcode()` makes **elfldr listen on `127.0.0.1:9021`** (confirmed in `p2jb.js` stage_elfldr + `autoload.js`).
  4. **autoloader** (`autoload.js`) — waits for elfldr :9021, then injects **`ps5-unified-autoloader.elf`** to `127.0.0.1:9021`. This is done **on-console** (localhost), so no PC needed for this step.
  5. The unified autoloader **stays running** and exposes the **Payload Manager web UI** (the port was `9090` in the older flow — verify with a port scan; see §6).

---

## 2. Files & where they live

| File | Location on PC | Purpose |
|---|---|---|
| `y2jb_update/` (extracted release) | `~/Downloads/y2jb_update/` | All exploit JS + ELF files |
| `p2jb.js` | `~/Downloads/y2jb_update/p2jb.js` | **FW 12.4 kernel exploit** — P2JB 2.3 (Y2JB port), offsets FW 9.00–12.40 |
| `ps5-unified-autoloader.elf` | `~/Downloads/y2jb_update/` | The autoloader, injected on-console to :9021 |
| `update.js` | `~/Downloads/y2jb_update/` | Y2JB updater (fflate ZIP extraction) — checks USB0-7 + /data for `y2jb_update.zip` |
| `payload_sender.py` | `~/payload_sender.py` | PC-side sender: connect → raw `sendall` → close. **No handshake.** Default port 9021. |
| `y2jb_update.zip` | `~/Downloads/y2jb_update.zip` | The updater ZIP (for the `update.js` path) |
| `p2jb.js` (old copy) | `~/Downloads/p2jb.js` | Older/duplicate copy — **differs** from `y2jb_update/p2jb.js`. Prefer the `y2jb_update` one. |
| `download0.dat` | `~/Downloads/download0.dat` | Exploit payload for a jailbroken console |

**Local paths on the PS5 (from the JS):**
- YouTube sandbox dir: `/mnt/sandbox/<TITLE_ID>_000/download0/cache/splash_screen/`
- The dir where the exploit files get served/extracted: `.../splash_screen/aHR0cHM6Ly93d3cueW91dHViZS5jb20vdHY=` (base64 of `https://www.youtube.com/tv`)
- `TITLE_ID` is detected at runtime via sysctl (`get_title_id()` in `misc.js`) — don't hardcode it.
- updater checks: `/mnt/usb0..7/y2jb_update.zip`, `/mnt/usb0..7/ps5_autoloader/y2jb_update.zip`, `/data/y2jb_update.zip`, `/data/ps5_autoloader/y2jb_update.zip`
- autoloader looks for `ps5-unified-autoloader.elf` in the splash_screen dir (searches `_000`, `_001`, `_002`).

---

## 3. The working flow (after a reset)

### 3a. First-time setup (once, after reset)
1. Get the release from GitHub: `https://github.com/Gezine/Y2JB/releases` (Gezine).
2. Restore the **Y2JB backup** via Sony's official backup/restore (Settings → System → Backup/Restore). **This factory-resets the console** but pre-loads the exploit. ⚠️ After this, the PS5 is on stock firmware with Y2JB installed.

### 3b. Jailbreak (every boot — jailbreak does NOT persist across reboot)
1. PS5 boots to stock. Open **YouTube**.
2. On PC, open the Y2JB URL (the one that serves the exploit page) — or use the `download0` trick to load the exploit page into the YouTube app. The page runs the stages: userland → kernel (p2jb) → elfldr → autoloader.
3. **Watch the PS5 screen**: the Y2JB UI shows progress (0% → 100%). Notifications confirm each stage:
   - "FW : 12.4 / Title ID : ... / AppVer : ..." (boot)
   - Stage 7: "elfldr running — send your ELF to `<ps5-ip>:9021`" — if you see this, the kernel exploit + elfldr are up.
   - "Successfully loaded unified autoloader" — autoloader is in.
4. If everything succeeded, the **Payload Manager web UI** is now up on the PS5 (see §4 for ports).

**Boot log server (optional):** `main.js` line 39 has `LOG_SERVER = 'http://192.168.1.180:8080/log'` — the exploit can post progress logs to a PC at that address. Not required.

### 3c. If a stage fails
- **No notification / YouTube shows the splash but nothing happens** → exploit page didn't load or failed. Re-try: close & reopen YouTube, reload the page.
- **"Unsupported fw"** → wrong Y2JB version for the firmware.
- **Jailbreak partially done (elfldr up, autoloader failed)** → you can **send the ELF manually** from PC: `python3 ~/payload_sender.py <ps5-ip> 9021 ~/Downloads/y2jb_update/ps5-unified-autoloader.elf`
- **Autoloader "Payload not found"** → `ps5-unified-autoloader.elf` isn't in the splash_screen dir; the updater should place it (update.zip path), or copy it via FTP (§5).
- **Kernel exploit crashed / console froze** → hold power → safe mode → rebuild database or reset. **Hardware is NEVER damaged** — worst case is data loss on reset.

---

## 4. Ports & services on the jailbroken console

| Port | Service |
|---|---|
| **9021** | **elfldr** — accepts raw ELF/JS via TCP, **no banner, no handshake** (connect → `sendall` → close). The canonical way to inject payloads. Binds on all interfaces (PC-reachable). |
| **9090** | Payload Manager web UI (older flow's autoloader port — **verify**, see below) |
| 6969 | elf-arsenal web UI (after you load elf-arsenal) |
| 8080 | Homebrew Launcher / other payloads' HTTP |
| 5910 | Game Compressor |
| 5911 | 7z-extractor (ps5-7z-extractor ELF) |
| 9040 | DPI (direct package installer) |
| 2121 | FTP server payload |
| 50000 | ⚠️ **Gotcha:** this is a *kernel memory constant* used by p2jb's triplet-finder, NOT a listening port. A prior session mis-read an open 50000 as the elfldr port. **Use 9021.** |

> **Verify ports when in doubt:** `nmap -p 9021,9090,6969,8080,9040,2121 <ps5-ip>` or a python socket scan. Ports change per payload — don't assume.

---

## 5. FTP (for moving files onto the PS5)

- Use an FTP payload (e.g. `ftpsrv-ps5.elf` in `~/Downloads/`, loaded via elfldr :9021 or Payload Manager).
- Then: `curl --noproxy "*" ftp://<ps5-ip>:2121/` — **`--noproxy "*"` is required** (PC has a proxy that breaks direct LAN connections).
- Payloads dir on console: `/data/pldmgr/payloads/7Z/`

---

## 6. Post-jailbreak: your homebrew tools

After the jailbreak + autoloader, load payloads from the **Payload Manager web UI** or send ELFs directly to :9021:

```bash
# Example: load elf-arsenal
python3 ~/payload_sender.py <ps5-ip> 9021 ~/workspace/elf-arsenal/<elf>.elf

# Upload a payload via FTP (proxy quirk!)
curl --noproxy "*" -T file.elf ftp://<ps5-ip>:2121/data/pldmgr/payloads/7Z/
```

**Known working tools (from memory, details in `~/workspace/project-docs/`):**
- **ps5-7z-extractor** (~/workspace/ps5-7z-extractor) — 7z/RAR extractor, web UI :5911. **CRASH LESSON below.**
- **elf-arsenal** (~/workspace/elf-arsenal) — all-in-one: cheats, FTP, trophies, kstuff-lite, nanoDNS, NP fake sign-in, web UI :6969.
- **7z/RAR Archive Manager** (~/workspace/ps5-7z-_-rar-archive-manager)
- **PS5-Game-Compressor** (~/workspace/PS5-Game-Compressor) — GameCompressor :5910
- **Homebrew Launcher tile PKG** (~/workspace/IV9999-FAKE00000_00-HOMEBREWLOADER01.pkg)
- **PS5 Upload Server v6.0** (Manos) — `~/workspace/ps5_upload_server.elf` — PC-side uploads TO the PS5

---

## 7. ⚠️ CRASH LESSON (the thing that forced the last reset — read before any payload dev)

The PS5 **kernel-panicked** when a payload used **`elfldr_spawn()` to spawn `unrar_ps5.elf` as a child process** — ptrace + breakpoint injection + RFMEM shared memory on a CPU-bound decompressor. Console went to safe mode; only a rebuild/reset recovered it. **Hardware was fine; data (games) was lost.**

**The rules that came out of it:**
1. **Never spawn a CPU-heavy decompressor (unrar/7z) as a child of your web payload.**
2. unrar-ps5 is a **standalone payload** — inject it on its own via elfldr :9021 (its README's only documented method), let it run its own process, read its `config.ini` (filename=, extract_location=, archive_password=), and monitor its **log file** (`/data/unrar/unrar.log`). Never ptrace it, never elfldr_spawn it.
3. Safe pattern for background heavy work: `system("elf ... &")` — shell forks, child becomes independent orphan, no kernel ops.
4. Short-lived escalated work (like mini-dpi tile install, seconds only): `elfldr_spawn` + `jb_escalate_pid` is proven OK (elf-arsenal does it).
5. Terminal commands: `fork()` + `execv()`, not `system()` (shell teardown crashed for `ls`).
6. No honest guarantee of zero-crash exists on PS5 homebrew — test incrementally (tiny file → big file), keep a power cable handy, and accept that worst case = safe mode + possible data loss.

**y2jb-updater (`update.js`) is crash-safe by design:** it extracts ZIPs **in-process with fflate (pure JS)** — no child processes, no ptrace. That's the "extraction" you saw — mirror that model: embed the decompressor, don't spawn one.

---

## 8. Recovering from a crash / frozen console

1. **Frozen or black screen:** hold the power button ~10s until the console beeps and powers off.
2. Power on → usually boots to **Safe Mode** after a kernel panic.
3. Safe Mode options:
   - **Rebuild Database** — safest, keeps games/saves, fixes corrupted software index. Try FIRST.
   - **Reset PS5** — factory reset, loses installed games. Last resort.
4. After reset: redo §3a (restore Y2JB backup) → §3b (jailbreak). Your PC files (`~/Downloads/y2jb_update/`, `~/workspace/`, `~/payload_sender.py`) survive.

---

## 9. Key gotchas checklist

- [ ] **`--noproxy "*"`** for ALL direct LAN (FTP to PS5, payload sending).
- [ ] **elfldr port is 9021**, not 50000 (that's a kernel constant).
- [ ] **No handshake** — elfldr takes raw bytes, close immediately after sendall.
- [ ] **p2jb.js is the FW 12.4 kernel exploit**; `ps5-unified-autoloader.elf` is the loader stage — they are different files with different jobs.
- [ ] Jailbreak does NOT survive reboot. Every boot = redo §3b.
- [ ] Two `p2jb.js` copies on disk differ — use `~/Downloads/y2jb_update/p2jb.js`.
- [ ] PS5 IP: `10.148.40.221` (may change; re-check when unsure).
- [ ] After any payload load, **port-scan** before assuming a UI is at a specific port.

---

## 10. Useful references

- Y2JB (Gezine): https://github.com/Gezine/Y2JB — exploit, releases, `payload_sender.py` reference
- y2jb-updater (itsPLK): https://github.com/itsPLK/y2jb-updater — `update.js` source (fflate extraction model)
- unrar-ps5 (bizkut): https://github.com/bizkut/unrar-ps5 — standalone-payload model, config.ini
- ps5-payload-dev SDK: env `PS5_PAYLOAD_SDK=/tmp/ps5-payload-sdk-old make` (see memory: `ps5_homebrew.md`)
