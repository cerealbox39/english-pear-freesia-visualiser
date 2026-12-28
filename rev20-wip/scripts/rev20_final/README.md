# rev20 final: stem pinch fix + hand hollows

Run order (paths in the scripts point at a scratch dir `/root/r20`; rev19 frames go in `/root/r20/f19/%04d.png`,
extracted with `ffmpeg -i outputs/rev19/english_pear_freesia_rev19_full.mp4 -vsync 0 -start_number 0 f19/%04d.png`):

1. `params.json` — camera zoom/shift per frame relative to frame 360 (`track.fit`). Camera is static 384–~440.
2. `build_plate.py` — clean plate of the picked freesia from rev19's own frames (original painted pixels).
3. `stem.py` → `centerline.npy`; `layer2.py` → stem layer `A.npy`/`F.npy` (stalk corridor + flower head, unmixed from the ground at the edges).
4. Thumb outline: `edges_open.json` (open hand 364–398, keyframe 390, tracked with `edge.shift_track`),
   `thumb_polys.json` (pinch 399–402 fixed polygon in `masks.py`, 403–428 tracked from frame 404 with `thumbtrack.py`).
5. `final.stem_frame(n)` — frames 366–409: stem drawn over the index/middle/ring fingers, behind the thumb and palm.
   At 410 (snap) the stem is fully behind the thumb, so ending there causes no front/behind flip.
6. `hollows.hollow_frame(I)` — colour table `lut_s5.npy` (x1.4) fitted from the approved preview
   (rev19 frame 381), applied to hand pixels 339–599 (11.3s until the hand is covered by the end card).
7. `render.py` → frames; encode with rev19 audio copied unchanged (`-c:a copy`).
