#!/usr/bin/env python3
"""sharpness.py <video> [<frame> ...]

1. Edge sharpness over the first 40 frames. A take from a start picture opens
   extra crisp and then settles: trim to about where the numbers level off.
2. For each frame given: how much detail is lost when it is shrunk to 1080p or
   720p and enlarged again, in the sharpest tenth of the picture. Near 1 means
   the frame holds little that the smaller size could not hold; a crisp 2K
   still gave 4.6 at 1080p.
"""
import sys

import cv2
import numpy as np

if len(sys.argv) < 2:
    sys.exit(__doc__)
want = {int(x) for x in sys.argv[2:]}
cap = cv2.VideoCapture(sys.argv[1])
early, detail, i = [], [], 0
while i <= max(want | {40}):
    ok, frame = cap.read()
    if not ok:
        break
    if i <= 40 and i % 4 == 0 or i in want:
        g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if i <= 40 and i % 4 == 0:
            early.append(f"{i}:{cv2.Laplacian(g, cv2.CV_64F).var():.0f}")
        if i in want:
            h, w = g.shape
            g, vals = g.astype(np.float32), []
            for small in (1080, 720):
                if small >= h:
                    vals.append(f"{small}p n/a")
                    continue
                d = cv2.resize(g, (round(w * small / h), small), interpolation=cv2.INTER_AREA)
                e = (g - cv2.resize(d, (w, h), interpolation=cv2.INTER_LANCZOS4)) ** 2
                t = e[:h // 64 * 64, :w // 64 * 64].reshape(h // 64, 64, w // 64, 64).mean((1, 3)).ravel()
                vals.append(f"{small}p {np.sqrt(np.sort(t)[-max(1, len(t) // 10):].mean()):.1f}")
            detail.append(f"frame {i}: detail lost at " + ", ".join(vals))
    i += 1
print("early sharpness:", " ".join(early))
print("\n".join(detail))
for f in sorted(want):
    if f >= i:
        print(f"frame {f}: past the end of the video")
