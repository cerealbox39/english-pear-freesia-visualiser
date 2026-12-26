# Jo Malone English Pear & Freesia — Perfume Visualiser: Project Handoff

> Portable backup and resume guide. Last updated **Sat 26 Dec 2026, ~21:35 SGT**.
> Purpose: if there is ever an outage, start from a new account, pull this repo (and the matching Notion project record), and continue with no lost context.

---

## 1. Project overview and goal

- **What:** a first-person 3D walkthrough that visualises how **Jo Malone London English Pear & Freesia** smells, capturing both visuals and sound.
- **Look:** hand-painted **watercolour on warm cream paper**, in the style of the English Pear & Freesia box/label art, with freesias drawn in the delicate 2019 **Wild Flowers & Weeds** botanical style. No Jo Malone logos or product shots in the scene.
- **Length:** about **15 seconds**, one continuous shot, 1280x720, 30 fps, with browser-generated sound (Web Audio API, no copyrighted audio files).
- **Story beats (current approved version):**
  1. **0–9s** slow, deliberate stroll through a pear orchard: whole leafy pear trees with small Williams pears on both sides, white freesia scattered across the floor to the horizon. No hand on screen.
  2. **9–10s** the view looks down and squats toward the freesia.
  3. **10–13s** one solid painted hand enters once, pinches the stem, pulls, the stem snaps, and the hand brings the flower close. The forearm runs off the frame edge (never a floating cut-off arm).
  4. **13–15s** a gentle breath while the held flower rises and settles.
- **Context:** a Brie build for **Shipmas 2026**, planned as **Day 7 (Tue 29 Dec 2026)**.

---

## 2. Current status (read this first)

| Item | State |
|---|---|
| Latest **rendered** video | **rev12**: `outputs/rev12/english_pear_freesia_small_bunches_walk.mp4` (15.03s, 1280x720, 30 fps, AAC audio, 22.4 MB). Rendered 24 Dec ~05:35 SGT. |
| Latest **pushed** source | Origin repo `brie-dev/tmp-4d90b43003747b4f`, branch `cursor/pear-freesia-visualiser-536c`, commit `d8205daf345b759febae2d46d05033a2fdda4ef1` ("Keep orchard clumps sliding past and soften the closing breath", 24 Dec 00:42 SGT). |
| **Important mismatch** | The pushed source is the version **before** the approved small-bunches field. The cloud agent transcript shows **no commit or push after 24 Dec 00:42 SGT**, so the code that rendered rev12 (small bunches + birds-only last 5s) was **never pushed**. Treat rev12's video as the visual target, and expect to rebuild the small-bunches field in code from the approved mockup. |
| Latest WIP assets | 7 watercolour hand-pick pose sprites painted 26 Dec 16:50–16:57 SGT: `assets/hands/wip-2026-12-26/`. |
| In progress | A follow-up revision ("Run #15") was requested on 26 Dec to fully match the approved freesia layout, fix the finger grip/depth on the stem, add a flower-pluck sound and make the breathing slightly louder. As of this backup, Origin still shows `d8205daf` as the branch tip and no new MP4 has appeared in the cloud agent artifacts. When it finishes, sync its output and commit into this backup. |
| Approved by Brie? | The freesia **layout mockup** `bunches_small5.jpg` is approved ("this is great!", 24 Dec ~02:38 SGT). The rev12 **video** has not been approved: Brie's 24 Dec review said the field doesn't fully match the freesia layout, and on 26 Dec she said the flower pickup is still weird. |

---

## 3. Complete conversation and iteration log

Times are SGT. The full text of every instruction sent to the cloud agent is in `history/cloud-agent-prompts/cloud_agent_user_prompts.txt`.

### 3.1 Build and storyline (22–23 Dec)

| When | Input / decision | Output |
|---|---|---|
| 22 Dec | Original brief: browser 3D first-person walkthrough, ~10s, scent story pear → freesia → patchouli, Three.js static page, start/mute/replay, generated sound. | First version. |
| 23 Dec ~03:17 | **Rejected:** not lifelike, pears huge vs trees, jumped from orchard to a separate long-grass area. New main design: painted watercolour on cream paper like the English Pear & Freesia label; freesia in Wild Flowers & Weeds botanical style; one orchard, one continuous shot. | `english_pear_freesia_orchard_walk.mp4` |
| 23 Dec ~03:38 | Still not like the label. Add leafy canopies, many more freesias, remove amber ending, match painted Williams pear, iterate against the label to ~95% similarity. | Refinement run, stopped at a deadline. |
| 23 Dec ~05:03 | "look at actual pear tree to craft the drawing; same with the field of freesia." Use Brie's own pear tree photo + real reference sheet; scale pears down to real proportions. **Origin of the real-life reference rule.** | `english_pear_freesia_scaled_orchard_walk.mp4` (05:16) |
| 23 Dec ~10:31 | Start already walking through a dense garden of whole pear trees (no hanging-leaf curtain); on look-down, fingers run through the freesia bed. | `..._dense_garden_fingers_walk.mp4`, `..._garden_walk_fingers_through_freesia.mp4` |
| 23 Dec ~10:49 | "too choppy", "the hand is weird", must run smooth continuously; then "i kneel down to hold a flower". | `..._kneel_hold_walk.mp4` |
| 23 Dec ~11:26 | Remove the floating brushing hand. Walk with no hand, then look down and squat, then one hand picks a freesia. Base poses on real references. | `..._squat_pick_walk.mp4` |
| 23 Dec ~12:10 | Hand reaches in empty and the flower appears in one frame; freesia looks stretched/fisheye. Keep freesia upright like real photos. | `..._upright_pick_walk.mp4` |
| 23 Dec ~13:37 | Find clips/GIFs of people picking flowers: pinch, pull, stem snaps, hold the short stem where the fingers meet, bring it close. Reference: iStock POV clip (`references/pick-motion/istock_pov.mp4`, `ref_pinch_pull.jpg`, `ref_lift_close.jpg`). | `..._snap_pick_walk.mp4` |
| 23 Dec ~16:27 | Forearm floating (cut off mid-air) → arm must run off frame edge. Walk too fast → slower, deliberate steps. Add a breath with sound after the pick. Freesia fields to the horizon. | ad walk revision |
| 23 Dec ~16:29 | "make it 1000% please like an advertisement". | `..._ad_walk.mp4` |
| 23 Dec ~17:05 | Grass cut off flat at frame edges → clumps must grow fully. | ad walk revision |
| 23 Dec ~19:09 | Grass and clumps disappear instead of rolling away like the trees; breath more subtle; flower motion on inhale smoother; walk is better. Tighten to ~12–15s. | `..._smooth_walk.mp4`, then `..._clumps_roll_walk.mp4` (24 Dec 01:50) |

### 3.2 Freesia field iterations (24 Dec, ~01:55–02:38)

All mockups are in `references/freesia-field-mockups/`; the approved one is in `references/approved/`.

1. The freesia field in the clumps-roll render was **too dense**.
2. Mocked at **80%** coverage (`mock80.jpg`).
3. Reduced to **60%** (`mock60.jpg`).
4. Made **more randomly dispersed**, like a wild meadow (`mock60_random_try1.jpg`, `mock60_random_try2.jpg`).
5. **Wild freesia among taller grass** (`wild_dense.jpg`, `wild_sparse.jpg`).
6. Corrected the grass: **taller grass only where the freesia tufts are**, short normal grass everywhere else (`tall_around.jpg`, `short_between.jpg`).
7. Picked **Mockup B**.
8. Grass **50% shorter**.
9. Flowers **30% smaller** (`flowers_smaller.jpg`, `flowers_smaller2.jpg`).
10. Scattered into **irregular bunch sizes** (`bunches_irregular.jpg` … `bunches_irregular10.jpg`).
11. **Rejected `bunches_irregular8.jpg`**: some bunches too big, and the back of the orchard was empty.
12. **Approved `bunches_small5.jpg`** ("this is great!", ~02:38 SGT): seed 9, radmul 140, pull 0.65, jitter 18; **178 groups** `{1: 98, 2: 41, 3: 23, 4: 12, 5: 4}`, regrouped from `clumps_small.pkl` (317 clumps) over `small_clean.jpg`.

Approved look: small, uneven bunches (singles, pairs, small groups) scattered irregularly on short grass, clearly visible grass between bunches, the back of the orchard still filled with small freesias to the horizon, nearest bunches not crowded against the bottom edge.

### 3.3 rev12 render (24 Dec)

- Instruction (24 Dec 02:39): make the walk match `bunches_small5.jpg` throughout, including the look-down; keep everything already approved.
- **Audio (24 Dec):** "the last 5s sounds really weird. just keep the bird sound" → in the last 5 seconds keep only birds, remove breath, footsteps, etc.
- Result: `english_pear_freesia_small_bunches_walk.mp4` + comparison sheet. Measured here: last 5s mean volume −50.8 dB vs −35.0 dB for the first 5s (consistent with a stripped-back ending).
- Review (24 Dec): the field does **not fully match** the approved freesia layout; ground looks flatter, flowers read more like small white marks than distinct little bunches.

### 3.4 26 Dec notes (pending in the next revision)

- **Layout:** fully match the approved brief / `bunches_small5.jpg`.
- **Hand pickup:** "it's still a little weird how the flower is being picked up. Like the fingers should open up, go behind the stem. Then you use the index finger and the thumb and also maybe a middle finger to pull together. Right now my fingers switch from frame to frame in front and behind the stem really quickly." Evidence sheet: `references/approved/pick_seq.jpg`.
  - Spec: fingers open, go **behind** the stem, then index finger + thumb (+ middle finger) pinch and pull together, with **consistent depth occlusion** (no frame-to-frame flipping in front of / behind the stem).
- **Sound near the end:** search online and simulate a realistic **flower-pluck** sound.
- **Breathing:** slightly **louder**, natural breathing sound. Keep the bird chirps.
- The cloud agent painted 7 new hand poses for this (`assets/hands/wip-2026-12-26/`) but had not exported a new video when this backup was made.

### 3.5 Standing creative rules

1. **Always use real-life references** for real objects, landscapes and movements: start from any photo Brie shares, find more real examples online as needed, and check the result against them, while keeping the watercolour art style she chose.
2. Agents replicate well from source material (a recording, reference images, a GIF of the exact movement) but do poorly when asked to invent from a text description. Give style examples, lock keyframes, and for every awkward frame have the agent find a real clip/GIF of that movement and replicate it.
3. Keep the painted watercolour-on-cream-paper style as the top priority; keep real proportions.
4. One continuous shot, no cuts, no popping/vanishing clumps, smooth 30 fps.
5. Verify by extracting frames and comparing against the approved reference; say plainly what is not fixed.

---

## 4. Architecture, pipeline and resources

### 4.1 Tech stack

- **Static web page**: `index.html` + `css/style.css` + ES modules in `js/`. No build step.
- **Three.js r170** (vendored at `vendor/three.module.min.js`, byte-identical to npm `three@0.170.0`), used for a 3D scene of flat painted billboard sprites (trees, freesia, grass, hands) over a painted ground, with a cream paper grain overlay.
- **Web Audio API** procedural sound (`js/audio.js`): breeze, airy freshness, floral tones, low hum, bees, leaf rustles, bird chirps (scheduled at 3.2, 6.4, 9.6, 12.4s), breath.
- **Timeline** in `js/timeline.js` (15s; walk, look/squat, pick beats, breath).
- **Run locally:** `cd src && python3 -m http.server 4173`, open http://localhost:4173, press **Begin the walk**.
- **Recording:** the cloud agent rendered MP4s with audio from the page (headless browser capture + ffmpeg). The page exposes the audio capture stream (`audio.captureStream()`).
- **Mockup tooling:** the freesia layout mockups were composited in Python (PIL/numpy) by cutting painted freesia clumps out of rendered frames (`clumps_small.pkl`, `sprites.pkl`) and re-scattering them over a cleaned background (`small_clean.jpg`).

### 4.2 Source files (`src/`, from Origin commit `d8205daf`)

| File | Role |
|---|---|
| `src/index.html` | Page, start/end screens, mute + replay buttons, import map for Three.js |
| `src/css/style.css` | UI styling |
| `src/js/main.js` | Boot, camera path, frame loop, HUD |
| `src/js/world.js` | Scene construction: trees, ground, freesia/grass scatter, pick target and hand animation |
| `src/js/timeline.js` | Timing constants for the 15s walk |
| `src/js/audio.js` | Procedural soundtrack |
| `src/js/assets.js` | Loads painted PNG sprites |
| `src/assets/*.png` | Painted sprites with transparency |
| `src/vendor/three.module.min.js` | Three.js r170 |
| `src/README.md` | Original project README (run/deploy notes) |

### 4.3 Known gap: large source images

The Origin file reader available for this backup returns at most 256 KiB per file, so **20 painted PNGs larger than 256 KiB could not be exported intact**:

`canopy-bough.png`, `freesia-clump-b.png`, `freesia-clump.png`, `freesia-drift.png`, `freesia-picked.png`, `freesia-stem-b.png`, `freesia-stem-c.png`, `freesia-stem.png`, `hand-brush.png`, `hand-fingers.png`, `hand-hold.png`, `hand-pick-arm.png`, `hand-pick.png`, `orchard-ground.png`, `orchard-row.png`, `overhead-canopy.png`, `paper-grain.png`, `pear-tree-a.png`, `pear-tree-b.png`, `pear-tree-c.png`.

- 11 truncated copies are kept only for reference in `src-incomplete-do-not-use/`. **Do not use them.**
- To recover them: clone/download the Origin repo directly (`https://origin.cursor.com/brie-dev/tmp-4d90b43003747b4f.git`, branch `cursor/pear-freesia-visualiser-536c`) or have a cloud agent on that repo copy `assets/` out. `assets/painted-plates-history/` holds the earlier JPG painting plates the sprites were cut from, which can be used to re-cut sprites if the originals are lost.
- `vendor/three.module.min.js` was restored exactly from npm `three@0.170.0` (git blob hash matches `282d1087`).

### 4.4 Resource table

| Path in backup | Role |
|---|---|
| `references/approved/bunches_small5.jpg` | **Approved freesia layout mockup** (24 Dec) |
| `references/approved/small_clean.jpg` | Cleaned background the small-bunch mockups were composited on |
| `references/approved/clumps_small.pkl` | 317 extracted freesia clump cut-outs (cx, cy, by, area, rgba, x0, y0) |
| `references/approved/sprites.pkl` | 31 clump sprites used for mockups |
| `references/approved/small5_vs.jpg`, `small5_full_compare.jpg` | Comparisons around the approved mockup |
| `references/approved/pick_seq.jpg` | 26 Dec pick-sequence frames showing fingers flipping in front of/behind the stem |
| `references/freesia-field-mockups/` | All intermediate field mockups (80%, 60%, random, wild, grass fixes, smaller flowers, irregular bunches incl. rejected `bunches_irregular8.jpg`) |
| `references/style/jo-malone-style-inventory.jpg` | Style inventory: English Pear & Freesia box art (main style reference) and Wild Flowers & Weeds 2019 bottles (freesia drawing style) |
| `references/real-life/` | Real photos: Brie's pear tree, orchard rows, pears among leaves, Williams pears, wild/garden freesia, labelled sheet `real_refs.jpg` |
| `references/pick-motion/` | Real clips and frame sheets of hands picking flowers (incl. iStock POV clip, `ref_pinch_pull.jpg`, `ref_lift_close.jpg`) |
| `assets/hands/wip-2026-12-26/` | 7 new hand-pick poses (26 Dec): `hand-pick-open.jpg`, `hand-pick-pinch.jpg`, `hand-open-matched.jpg`, `hand-pick-open-close.jpg`, `hand-side-open.jpg`, `hand-pick-open-v2.jpg`, `hand-pick-half.jpg`. JPG on black background, not yet cut out or wired in. |
| `assets/hands/earlier-2026-12-23/` | Earlier watercolour hand studies |
| `assets/painted-plates-history/` | 445 painting plates/variants generated 23 Dec (trees, boughs, freesia, grass, labels) |
| `outputs/rev12/` | Latest render + small version + comparison sheet + frame grabs + audio spectrograms |
| `outputs/history/` | Every earlier render and contact sheet, plus `full.wav`, `last5.wav`, `spec_last5.png` audio checks |
| `history/cloud-agent-prompts/cloud_agent_user_prompts.txt` | Every instruction sent to the cloud agent, verbatim |

---

## 5. Versions: working files and outputs

- **Origin repo:** `brie-dev/tmp-4d90b43003747b4f` (private), branch `cursor/pear-freesia-visualiser-536c`, latest pushed commit `d8205daf345b759febae2d46d05033a2fdda4ef1`. `main` is the empty initial commit `6cc185e9`.
- **Cloud agent:** `bc-80827dbf-5b12-5405-af9c-f98bdd83536c` (https://cursor.com/agents/bc-80827dbf-5b12-5405-af9c-f98bdd83536c).
- **Commit history on the branch (SGT):**
  - 23 Dec 02:38 `0a7491ce` Add a first-person English Pear and Freesia orchard walk
  - 23 Dec 03:32 `6ea5c54d` Repaint the orchard walk as a cream-paper watercolour
  - 23 Dec 10:45 `06eeae64` Open the orchard walk among pear trees and brush through freesia
  - 23 Dec 11:09 `792f7c5b` Kneel through the freesia and hold one flower
  - 23 Dec 11:45 `66648369` Walk the orchard, then squat and pick one freesia
  - 23 Dec 13:04 `e0f6e025` Keep freesia upright and pick the flower from the stem
  - 23 Dec 16:19 `9f59e110` Snap the freesia stem and bring the picked flower close
  - 23 Dec 18:18 `fe78a314` Slow the orchard walk and keep grass clumps whole
  - 23 Dec 20:15 `4c7d71e3` Keep orchard clumps sliding past and ease the closing breath
  - 24 Dec 00:42 `d8205daf` Keep orchard clumps sliding past and soften the closing breath ← latest pushed
- **Latest rendered output:** rev12 `outputs/rev12/english_pear_freesia_small_bunches_walk.mp4` (15.03s, 1280x720, 22.4 MB), `small_bunches_walk_small.mp4` (854x480, 2.9 MB), `english_pear_freesia_small_bunches_comparison.jpg`.
- **Latest WIP assets:** the 7 hand poses from 26 Dec in `assets/hands/wip-2026-12-26/`.
- **Next output:** the 26 Dec follow-up revision should produce the updated MP4 and ideally a commit; add both here when available.

---

## 6. Outage recovery / resume playbook

1. Open the Notion project record **Jo Malone English Pear & Freesia perfume visualiser** in the Projects database and download the backup files attached there (start with `perfume-backup-5mb-01.zip`). If a private GitHub repo `english-pear-freesia-visualiser` exists by then, clone that instead.
2. Read this file top to bottom, especially section 2 (status) and section 3 (decisions).
3. Look at, in this order:
   - `outputs/rev12/english_pear_freesia_small_bunches_walk.mp4` (latest render) and `outputs/rev12/english_pear_freesia_small_bunches_comparison.jpg`
   - `references/approved/bunches_small5.jpg` (approved field)
   - `references/approved/pick_seq.jpg` (finger depth problem)
   - `assets/hands/wip-2026-12-26/` (new hand poses)
   - `references/style/jo-malone-style-inventory.jpg` and `references/real-life/`
4. Recover the full `src/assets/` PNGs from Origin if possible (section 4.3).
5. Run locally: `cd src && python3 -m http.server 4173`.
6. Give a new agent the starter prompt below, with the reference images attached.

### Starter prompt for a new agent

```
You are continuing Brie's Jo Malone English Pear & Freesia perfume visualiser.
Read README.md (PROJECT_HANDOFF) in this repo fully before changing anything.

Goal: a ~15s first-person walk through a pear orchard, painted watercolour on warm cream paper
(Jo Malone label style, freesia in Wild Flowers & Weeds botanical style), ending with one hand
picking a freesia and a gentle breath. Shipmas 2026 Day 7.

Start from src/ (Origin commit d8205daf). Note: that code predates the approved small-bunches
field; the latest render is outputs/rev12/english_pear_freesia_small_bunches_walk.mp4.

Do the 26 Dec notes:
1. Make the freesia field fully match references/approved/bunches_small5.jpg: small uneven
   bunches (singles, pairs, small groups), irregular scatter, short grass with slightly taller
   grass only at freesia bases, back of the orchard filled to the horizon, nearest bunches not
   crowded at the bottom edge. Match it through the whole walk, including the look-down.
2. Fix the pick (see references/approved/pick_seq.jpg): fingers open and go BEHIND the stem,
   then index finger, thumb and middle finger pinch and pull together. Keep depth consistent;
   fingers must not flip in front of and behind the stem between frames. Use the poses in
   assets/hands/wip-2026-12-26/ if helpful, and real clips in references/pick-motion/.
3. Add a realistic flower-pluck sound near the end (search online for real references).
4. Make the breathing sound slightly louder and natural. Keep the bird chirps.

Keep everything already approved: watercolour style, hand-free walk, look-down and squat,
forearm running off the frame edge, upright freesia, pinch-pull-snap pick, clumps sliding out
of frame without popping, ~15s, 30 fps.

Always use real-life references for objects, landscapes and movements, and check results
against them while keeping the watercolour style. Verify with extracted frames compared to
bunches_small5.jpg and a pick-sequence sheet, and check the audio. Commit and push your work,
and deliver the new MP4 plus comparison sheets.
```

---

## 7. Backup status

- Local package assembled at `/workspace/perfume-handoff/repo/` on 26 Dec 2026 (full copy, 441 MB, `perfume-backup-full.zip`, including the original rev12 22.4 MB MP4 and original-quality history renders).
- **GitHub:** not pushed. See the Notion record for the current state.
- **Notion:** the project record holds this handoff plus the backup as 88 zip files, `perfume-backup-5mb-01.zip` to `perfume-backup-5mb-88.zip`. This workspace caps uploads at 5 MiB, so every zip is under 4.7 MB. Every zip extracts into the same `english-pear-freesia-visualiser/` folder:
  - `-01` (core): this handoff, `SPLIT_FILES.md`, all hand sprites, the rev12 comparison sheet, cloud agent prompts.
  - `-02` to `-05`: the rev12 full 1280x720 video, re-encoded at CRF 20 and split into 4 pieces.
  - `-06` to `-07`: approved references (`bunches_small5.jpg`, `pick_seq.jpg`, `small_clean.jpg`, clump data), the rev12 480p video and frame grabs, and `src/`.
  - `-08` to `-16`: field mockups, pick-motion clips, real-life photos, style inventory, truncated source copies (reference only), start of history outputs.
  - `-17` to `-59`: earlier renders and sheets (`outputs/history/`). Videos over ~18 MB were re-encoded (CRF 21, ad walk CRF 24).
  - `-59` to `-88`: 445 painting plates (`assets/painted-plates-history/`).
- Large videos are stored as pieces (`<name>.mp4.part00`, `.part01`, ...). After unzipping, rejoin each one as described in `SPLIT_FILES.md`: `cat <file>.part00 <file>.part01 ... > <file>`, then check its sha256 against that file.
- To restore: download every zip into one folder and run `unzip -o 'perfume-backup-5mb-*.zip'` (`-o` because 13 hand sprites appear in both part 01 and the plates parts; the copies are identical), then rejoin the split videos.
