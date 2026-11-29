#!/bin/bash
set -e
WORK=/mnt/d/submission.zip/NEXUS/.iso-inject
OUT='/mnt/d/submission.zip/NEXUS/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.autoinstall.iso'
rm -f "$OUT"
xorriso -indev '/mnt/d/submission.zip/NEXUS/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso' \
  -outdev "$OUT" \
  -boot_image any keep \
  -map "$WORK/isolinux/isolinux.cfg" /isolinux/isolinux.cfg \
  -map "$WORK/isolinux/live.cfg" /isolinux/live.cfg \
  -map "$WORK/nexus-bootstrap" /nexus-bootstrap \
  -commit -eject all 2>&1 | tail -20
ls -lh "$OUT"
