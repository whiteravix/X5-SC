# Flash Drive Diagnosis — NAND USB2DISK (VID ffff:1201)

**Date:** 2026-10-02
**Device:** USB flash drive, exposed on Linux as `/dev/sdb`
**Symptom:** "No Media / 0 bytes" — capacity reads 0 B in every tool

## What I found by probing the hardware directly

Raw USB descriptor dump (via sysfs):

```
idVendor  = 0xffff
idProduct = 0x1201
bcdDevice = 0.00
Manufacturer / Product / Serial strings: EMPTY (iMfr=0, iProduct=0, iSerial=0)
Class: Mass Storage (Bulk-Only, SCSI)
Speed: High Speed 480 Mbps — USB link itself is healthy
```

SCSI INQUIRY (via sg_raw):

```
Vendor: "NAND"
Product: "USB2DISK"
Revision: "0.00"
```

`lsblk` shows `sdb 0B disk NAND USB2DISK` — the kernel sees the controller but no capacity.

READ commands (READ10) time out / DID_ERROR. SYNCHRONIZE CACHE fails. MODE SENSE returns nothing useful. **The controller is alive on the USB bus but its firmware can no longer talk to the NAND — classic "no media" state.**

## Identification

`VID ffff:1201` + product string `USB2DISK` is the well-documented signature of a **FirstChip FC1178 / FC1179 (or chipYC2019) controller** that has lost/corrupted its firmware. This exact signature appears all over repair forums (Elektroda, flashdrive-repair.com, Reddit).

## Fix path

The firmware lives in the controller's ROM; when the flashed firmware corrupts, the drive falls back to this anonymous "USB2DISK" bootloader mode. A **FirstChip MpTool** reflashes it:

1. **Windows machine required** (MPTools are Windows-only). Boot Windows, or use a VM with USB passthrough.
2. Download FirstChip MpTool — pick the newest that detects the drive:
   - **MpTools 20211024**: https://www.usbdev.ru/?wpfb_dl=10172
   - **MpTools 20200430 (English, covers FC1178/FC1179/yC2019)**: https://www.usbdev.ru/files/firstchip/fc1179mptools/
   - Mirror collection: https://knowinsidegadget.blogspot.com/2020/07/firstchip-flash-drive-fc1178-fc1179.html
3. Run the MPTool **as Administrator**, press Start / "MP" — it re-detects the FC controller and rebuilds the firmware + partition.
4. Repartition/format in Windows Disk Management, then verify real capacity with MediaTester (https://github.com/dkrahmer/MediaTester).

## Caveats

- **Everything on the drive is wiped** by the MPTool. No data recovery from this state without chip-off (desolder NAND).
- Some FC1178BC units report Flash ID `4040404F7FFF` in the MPTool — that means the controller↔NAND link is physically dead and **no software can fix it**. If the MPTool shows that Flash ID, the drive is trash.
- Antivirus will scream at MPTools — known false positives; run in a VM if paranoid.
- usbdev.ru blocks non-browser fetchers (403) — download via a real browser.

## Sources

- Elektroda thread (same VID/PID, 0.0G): https://www.elektroda.com/rtvforum/topic4057860.html
- Elektroda — GoodRam 0.0GB fixed with FC MpTools 20180903/1.0.3.9: https://www.elektroda.com/rtvforum/topic3526846.html
- Elektroda — FC1178BC USB2DISK flashing guide (dead-NAND caveat): https://www.elektroda.com/qa,flash-firstchip-fc1178bc-usb2disk-guide.html
- FirstChip tool list: https://knowinsidegadget.blogspot.com/2020/07/firstchip-flash-drive-fc1178-fc1179.html
- FC MpTool pages: http://www.flashdrive-repair.com/2014/05/download-fc-mptool-v402-for-fixing.html
