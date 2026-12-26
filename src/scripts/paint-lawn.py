#!/usr/bin/env python3
"""Paint a short olive lawn with watercolor depth.

The approved mockup lawn is short painted grass: fine blade strokes,
yellow-olive patches, and enough local contrast to read as watercolor
rather than a flat speckled wash. The texture stays seamless so the
walk and the look-down share the same ground. Large curved strokes
are avoided because they tile into a repeating swirl on the look-down.
"""

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
import numpy as np

OUT = "/agent/repos/tmp-4d90b43003747b4f/assets/orchard-ground.png"
PREVIEW = "/tmp/lawn-preview.jpg"
SIZE = 2048


def wrap_line(draw, points, fill, width):
    for dx in (-SIZE, 0, SIZE):
        for dy in (-SIZE, 0, SIZE):
            draw.line([(x + dx, y + dy) for x, y in points], fill=fill, width=width)


def seamless_noise(rng, cells):
    grid = rng.random((cells, cells)).astype(np.float32)
    ys = np.linspace(0, cells, SIZE, endpoint=False)
    xs = np.linspace(0, cells, SIZE, endpoint=False)
    y0 = np.floor(ys).astype(int) % cells
    x0 = np.floor(xs).astype(int) % cells
    y1 = (y0 + 1) % cells
    x1 = (x0 + 1) % cells
    fy = (ys - np.floor(ys)).astype(np.float32)
    fx = (xs - np.floor(xs)).astype(np.float32)
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    n00 = grid[y0][:, x0]
    n10 = grid[y0][:, x1]
    n01 = grid[y1][:, x0]
    n11 = grid[y1][:, x1]
    nx0 = n00 * (1 - fx) + n10 * fx
    nx1 = n01 * (1 - fx) + n11 * fx
    return nx0 * (1 - fy)[:, None] + nx1 * fy[:, None]


def stroke(draw, rng, x, y, length, width, color, bend, ang):
    pts = []
    for i in range(4):
        t = i / 3
        a = ang + bend * t
        pts.append((x + np.cos(a) * length * t, y + np.sin(a) * length * t))
    margin = length + 4
    if margin < x < SIZE - margin and margin < y < SIZE - margin:
        draw.line(pts, fill=color, width=width)
    else:
        wrap_line(draw, pts, color, width)


def main():
    rng = np.random.default_rng(41)
    wash = (
        seamless_noise(rng, 4) * 0.28
        + seamless_noise(rng, 11) * 0.34
        + seamless_noise(rng, 24) * 0.38
    )
    patch = seamless_noise(rng, 7)
    fine = seamless_noise(rng, 36)
    base = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    # Soft watercolor patches. Keep the large wash quiet so the tiled
    # look-down does not show a repeating blotch.
    base[:, :, 0] = 142 + (wash - 0.5) * 28 + (patch - 0.5) * 16 + (fine - 0.5) * 10
    base[:, :, 1] = 146 + (wash - 0.5) * 22 + (patch - 0.5) * 14 + (fine - 0.5) * 8
    base[:, :, 2] = 86 + (wash - 0.5) * 16 + (patch - 0.5) * 10 + (fine - 0.5) * 6

    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
    overlay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    dark = [(92, 108, 50, 150), (102, 116, 54, 142), (84, 100, 46, 146)]
    mid = [(128, 136, 66, 138), (142, 146, 74, 128), (118, 128, 60, 134)]
    light = [(178, 174, 108, 124), (190, 184, 116, 112), (166, 164, 100, 118)]

    # Fine upright blades, the way the approved mockup paints the short lawn.
    for _ in range(220000):
        x = float(rng.uniform(0, SIZE))
        y = float(rng.uniform(0, SIZE))
        length = float(rng.uniform(5.4, 9.6))
        ang = float(-1.52 + rng.normal(0.0, 0.42))
        if rng.random() < 0.18:
            ang += np.pi
        roll = rng.random()
        palette = dark if roll < 0.34 else mid if roll < 0.74 else light
        color = palette[int(rng.integers(0, len(palette)))]
        stroke(draw, rng, x, y, length, 1, color, float(rng.normal(0.0, 0.16)), ang)

    for _ in range(160000):
        x = float(rng.uniform(0, SIZE))
        y = float(rng.uniform(0, SIZE))
        length = float(rng.uniform(3.0, 5.6))
        ang = float(-1.50 + rng.normal(0.0, 0.55))
        if rng.random() < 0.22:
            ang += np.pi
        roll = rng.random()
        palette = dark if roll < 0.30 else mid if roll < 0.76 else light
        color = palette[int(rng.integers(0, len(palette)))]
        stroke(draw, rng, x, y, length, 1, color, float(rng.normal(0.0, 0.20)), ang)

    lawn = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    lawn = lawn.filter(ImageFilter.GaussianBlur(radius=0.28))
    lawn = ImageEnhance.Color(lawn).enhance(1.06)
    lawn = ImageEnhance.Contrast(lawn).enhance(1.12)
    arr = np.array(lawn).astype(np.float32)
    arr[:, 0] = arr[:, -1] = (arr[:, 0] + arr[:, -1]) * 0.5
    arr[0, :] = arr[-1, :] = (arr[0, :] + arr[-1, :]) * 0.5
    lawn = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    lawn.save(OUT, optimize=True)
    arr = np.array(lawn)
    edge = np.abs(arr[:, 0].astype(int) - arr[:, -1].astype(int)).mean()
    print(
        "ground",
        lawn.size,
        arr.mean(axis=(0, 1)).round(1),
        "std",
        arr.std(axis=(0, 1)).round(1),
        "edge",
        round(float(edge), 2),
        flush=True,
    )
    lawn.crop((420, 420, 1100, 900)).save(PREVIEW, quality=92)


if __name__ == "__main__":
    main()
