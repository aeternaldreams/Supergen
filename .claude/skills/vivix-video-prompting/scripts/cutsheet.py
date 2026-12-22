#!/usr/bin/env python3
"""cutsheet.py <video> <out.jpg> <frame> [<frame> ...]

For each cut (the first frame number of the new shot), put the last frame
before it and the first frame after it side by side, with their average colour,
so jumps in position, props, brightness and warmth are easy to see.
"""
import sys

import cv2
import numpy as np

if len(sys.argv) < 4:
    sys.exit(__doc__)
video, out, cuts = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
cap = cv2.VideoCapture(video)
fps = cap.get(cv2.CAP_PROP_FPS) or 24
need = {c - 1 for c in cuts} | set(cuts)
got, i = {}, 0
while i <= max(need):
    ok, frame = cap.read()
    if not ok:
        break
    if i in need:
        w = 800
        small = cv2.resize(frame, (w, round(frame.shape[0] * w / frame.shape[1])), interpolation=cv2.INTER_AREA)
        b, g, r = small.reshape(-1, 3).mean(0)
        label = f"{i / fps:.2f}s  rgb {r:.0f} {g:.0f} {b:.0f}"
        cv2.putText(small, label, (8, 26), 0, 0.7, (0, 0, 0), 5)
        cv2.putText(small, label, (8, 26), 0, 0.7, (0, 255, 255), 2)
        got[i] = small
    i += 1
missing = need - set(got)
if missing:
    sys.exit(f"The video ends before frame(s) {sorted(missing)}")
rows = [np.hstack([got[c - 1], got[c]]) for c in cuts]
half = (len(rows) + 1) // 2
if len(rows) > 3:
    if len(rows) % 2:
        rows.append(np.zeros_like(rows[0]))
    sheet = np.hstack([np.vstack(rows[:half]), np.vstack(rows[half:])])
else:
    sheet = np.vstack(rows)
cv2.imwrite(out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
print(out, f"{len(cuts)} cuts")
