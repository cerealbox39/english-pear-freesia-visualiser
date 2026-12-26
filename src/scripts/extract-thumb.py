#!/usr/bin/env python3
"""Cut the closed-pinch thumb from the existing painted hand plate.

The pinch pose is reused as-is. This only isolates the thumb so it can
draw in front of the stem after the fingers close.
"""

from PIL import Image, ImageDraw, ImageFilter
import numpy as np

ARM = "/agent/repos/tmp-4d90b43003747b4f/assets/hand-pick-arm.png"
OUT = "/agent/repos/tmp-4d90b43003747b4f/assets/hand-pick-thumb.png"
PREVIEW = "/tmp/thumb-mask-preview.png"

# Full thumb of the closed pinch, traced on hand-pick-arm.png.
# The tip stays clear of the index finger; the base stops where the
# thumb joins the wrist.
THUMB = [
    (1372, 246),
    (1410, 238),
    (1446, 252),
    (1458, 286),
    (1452, 330),
    (1444, 378),
    (1432, 430),
    (1416, 482),
    (1396, 528),
    (1372, 568),
    (1348, 604),
    (1322, 628),
    (1296, 612),
    (1284, 574),
    (1288, 530),
    (1298, 484),
    (1312, 438),
    (1328, 392),
    (1344, 348),
    (1358, 308),
    (1366, 274),
]


def main():
    arm = Image.open(ARM).convert("RGBA")
    mask = Image.new("L", arm.size, 0)
    ImageDraw.Draw(mask).polygon(THUMB, fill=255)
    # Soften only the cut edge so the painted thumb contour stays intact.
    mask = mask.filter(ImageFilter.GaussianBlur(radius=0.8))
    arm_px = np.array(arm)
    mask_px = np.array(mask).astype(np.float32) / 255.0
    alpha = arm_px[:, :, 3].astype(np.float32) / 255.0
    out = arm_px.copy()
    out[:, :, 3] = np.clip(alpha * mask_px * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(OUT)
    preview = arm.copy()
    tint = Image.new("RGBA", arm.size, (220, 40, 40, 0))
    tint.putalpha(mask)
    Image.alpha_composite(preview, tint).crop((1100, 200, 1560, 700)).save(PREVIEW)
    ys, xs = np.where(out[:, :, 3] > 20)
    print("thumb", OUT, "pixels", int((out[:, :, 3] > 20).sum()), "bbox", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))


if __name__ == "__main__":
    main()
