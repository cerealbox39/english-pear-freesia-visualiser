#!/usr/bin/env python3
"""Remove the olive keying fringe from the existing painted hand plates.

The poses stay the same paintings. Only the semi-transparent edge pixels
are cleaned so the lawn does not show through as a second outline.
"""

from PIL import Image
import numpy as np

ROOT = "/agent/repos/tmp-4d90b43003747b4f/assets"
PLATES = [
    "hand-pick-arm.png",
    "hand-pick-open-arm.png",
    "hand-pick-half-arm.png",
    "hand-pick-thumb.png",
]


def clean(path):
    image = Image.open(path).convert("RGBA")
    arr = np.array(image).astype(np.float32)
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3]
    opaque = alpha >= 240
    # Pull fringe colour toward nearby solid paint so a soft edge does not
    # read as a pale duplicate contour.
    solid = rgb.copy()
    weight = opaque.astype(np.float32)
    for _ in range(6):
        padded_rgb = np.pad(solid, ((1, 1), (1, 1), (0, 0)), mode="edge")
        padded_w = np.pad(weight, ((1, 1), (1, 1)), mode="edge")
        acc = np.zeros_like(solid)
        wacc = np.zeros_like(weight)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                acc += padded_rgb[1 + dy : 1 + dy + solid.shape[0], 1 + dx : 1 + dx + solid.shape[1]] * padded_w[
                    1 + dy : 1 + dy + weight.shape[0], 1 + dx : 1 + dx + weight.shape[1], None
                ]
                wacc += padded_w[1 + dy : 1 + dy + weight.shape[0], 1 + dx : 1 + dx + weight.shape[1]]
        grown = wacc > 0
        solid[grown] = acc[grown] / wacc[grown, None]
        weight = np.maximum(weight, grown.astype(np.float32) * 0.85)

    fringe = (alpha > 0) & (alpha < 240)
    rgb[fringe] = solid[fringe]
    alpha[alpha < 18] = 0
    # Keep a short soft edge, but stop the lawn from showing through it.
    mid = (alpha >= 18) & (alpha < 210)
    alpha[mid] = np.clip(alpha[mid] * 1.18, 0, 255)
    arr[:, :, :3] = rgb
    arr[:, :, 3] = alpha
    Image.fromarray(arr.astype(np.uint8), "RGBA").save(path)
    print("cleaned", path, "fringe", int(fringe.sum()), flush=True)


if __name__ == "__main__":
    for name in PLATES:
        clean(f"{ROOT}/{name}")
