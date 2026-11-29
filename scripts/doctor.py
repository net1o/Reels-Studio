#!/usr/bin/env python3
import shutil,sys
for name in ("python","ffmpeg","ffprobe"):
    print(f"{name}: {shutil.which(name) or 'MISSING'}")
try:
    import edge_tts
    print("edge-tts: OK")
except Exception:
    print("edge-tts: MISSING")
