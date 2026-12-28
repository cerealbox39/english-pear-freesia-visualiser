# Jo Malone English Pear & Freesia — Perfume Visualiser: Project Handoff

> Portable backup and resume guide. Last updated **Sat 26 Dec 2026, ~23:10 SGT** (Run #15 synced, GitHub backup now self-contained).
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
| Latest **rendered** video | **Run #15**: `outputs/rev15/english_pear_freesia_revision_walk.mp4` (15.03s, 1280x720, with audio, 21.0 MB), plus `english_pear_freesia_revision_preview.mp4` (960x540, 2.3 MB), a small-bunches comparison sheet, a pick-sequence strip, and frame grabs. Rendered 26 Dec ~22:50 SGT. Previous render: rev12 in `outputs/rev12/`. |
| Latest **source** | `src/` is byte-identical (all 133 files, git blob hashes checked) to Origin commit `60fe7e49329e843461f8d7583d32fb01e555b25b` ("Scatter small freesia bunches and lock the pick, pluck, and breath", 26 Dec 22:52 SGT) on branch `cursor/pear-freesia-visualiser-536c`. |
| What Run #15 changed | Freesia field re-scattered as small irregular bunches to match the approved `bunches_small5.jpg`; pick reworked so the fingers open behind the stem, then index finger, thumb and middle finger pinch and pull, with layered depth passes so the fingers no longer flip in front of / behind the stem; stem-pluck sound at the snap (~11.68s); louder closing breath (~13.8s) with bird calls kept. |
| Backup completeness | **This GitHub repo is 100% self-contained.** All 97 painted source PNGs in `src/assets/` are full files, each matching its Origin blob hash (37 of them are larger than 256 KiB). The truncated copies in `src-incomplete-do-not-use/` were removed. Nothing needs to be recovered from Origin. |
| Approved by Brie? | The freesia **layout mockup** `bunches_small5.jpg` is approved ("this is great!", 24 Dec ~02:38 SGT). The Run #15 **video** has not been reviewed by Brie yet. |
| Permitted next action | Brie reviews `outputs/rev15/english_pear_freesia_revision_walk.mp4` and either approves it as final for Shipmas Day 7 (Tue 29 Dec) or asks for final tweaks. |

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

### 3.4 26 Dec notes (addressed in Run #15)

- **Layout:** fully match the approved brief / `bunches_small5.jpg`.
- **Hand pickup:** "it's still a little weird how the flower is being picked up. Like the fingers should open up, go behind the stem. Then you use the index finger and the thumb and also maybe a middle finger to pull together. Right now my fingers switch from frame to frame in front and behind the stem really quickly." Evidence sheet: `references/approved/pick_seq.jpg`.
  - Spec: fingers open, go **behind** the stem, then index finger + thumb (+ middle finger) pinch and pull together, with **consistent depth occlusion** (no frame-to-frame flipping in front of / behind the stem).
- **Sound near the end:** search online and simulate a realistic **flower-pluck** sound.
- **Breathing:** slightly **louder**, natural breathing sound. Keep the bird chirps.
- The cloud agent painted 7 new hand poses for this (`assets/hands/wip-2026-12-26/`). Run #14 (26 Dec) made those poses but stopped without exporting a video.
- **Run #15** (finished 26 Dec ~22:52 SGT, Origin commit `60fe7e4`) applied these notes and exported `outputs/rev15/`. Measured here: a peak of −8.2 dB around 11.5–12.1s (the pluck; rev12 was silent there), and the 13.6–15s stretch averages −29.0 dB (rev12: −90.3 dB, near silent), consistent with the louder closing breath plus birds.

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

### 4.2 Source files (`src/`, identical to Origin commit `60fe7e4`)

| File | Role |
|---|---|
| `src/index.html` | Page, start/end screens, mute + replay buttons, import map for Three.js |
| `src/css/style.css` | UI styling |
| `src/js/main.js` | Boot, camera path, frame loop, HUD |
| `src/js/world.js` | Scene construction: trees, ground, freesia/grass scatter, pick target and hand animation |
| `src/js/timeline.js` | Timing constants for the 15s walk |
| `src/js/audio.js` | Procedural soundtrack |
| `src/js/assets.js` | Loads painted PNG sprites |
| `src/assets/*.png` | All 97 painted sprites with transparency (full files) |
| `src/assets/*.jpg` | 18 source painting plates kept in the Origin repo's `assets/` |
| `src/assets/stem-pluck.wav` | Stem-pluck sample (from "Picking Flower" by f4ngy on Freesound, CC BY 4.0) |
| `src/scripts/` | Render and asset scripts: `render-walk.mjs` (headless frame capture, needs puppeteer-core + Chrome), `record-revision-audio.mjs`, `make-pluck.py`, `paint-lawn.py`, `clean-hand-edges.py`, `extract-thumb.py` |
| `src/vendor/three.module.min.js` | Three.js r170 |
| `src/README.md` | Original project README (run/deploy notes) |

### 4.3 Source images: gap closed

The earlier backup could not export painted PNGs larger than 256 KiB, so 20 of them were missing and 11 truncated copies sat in `src-incomplete-do-not-use/`. Run #15 exported all 97 full PNGs (`source-pngs/` and `origin-source-pngs.zip` in the cloud agent artifacts). They are now in `src/assets/`, and every one matches its git blob hash in Origin commit `60fe7e4`. The truncated folder has been removed. `src/` also holds the 18 JPGs and `stem-pluck.wav` from that commit, so it is a complete copy of the source.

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
| `outputs/rev15/` | **Latest render (Run #15)**: full 1280x720 MP4, 960x540 preview, small-bunches comparison vs approved mockup, pick-sequence strip, look-down, pick-open, pick-snap, hold-close, walk-start and 4.5s frame grabs |
| `outputs/rev12/` | Previous render + small version + comparison sheet + frame grabs + audio spectrograms |
| `outputs/history/` | Every earlier render and contact sheet, plus `full.wav`, `last5.wav`, `spec_last5.png` audio checks |
| `history/cloud-agent-prompts/cloud_agent_user_prompts.txt` | Every instruction sent to the cloud agent, verbatim |

---

## 5. Versions: working files and outputs

- **GitHub backup (canonical portable copy):** private repo `cerealbox39/english-pear-freesia-visualiser`, branch `main`, self-contained.
- **Origin repo (original working copy, no longer needed):** `brie-dev/tmp-4d90b43003747b4f` (private), branch `cursor/pear-freesia-visualiser-536c`, latest commit `60fe7e49329e843461f8d7583d32fb01e555b25b`. `main` is the empty initial commit `6cc185e9`.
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
  - 24 Dec 00:42 `d8205daf` Keep orchard clumps sliding past and soften the closing breath
  - 26 Dec 22:52 `60fe7e4` Scatter small freesia bunches and lock the pick, pluck, and breath ← latest, copied into `src/`
- **Latest rendered output:** Run #15 `outputs/rev15/english_pear_freesia_revision_walk.mp4` (15.03s, 1280x720, 21.0 MB) and `english_pear_freesia_revision_preview.mp4` (960x540, 2.3 MB).
- **Previous render:** rev12 `outputs/rev12/english_pear_freesia_small_bunches_walk.mp4` (15.03s, 1280x720, 22.4 MB), `small_bunches_walk_small.mp4` (854x480, 2.9 MB), `english_pear_freesia_small_bunches_comparison.jpg`.
- **Latest WIP assets:** the 7 hand poses from 26 Dec in `assets/hands/wip-2026-12-26/`.
- **Awaiting:** Brie's review of the Run #15 video.

---

## 6. Outage recovery / resume playbook

1. Clone the private GitHub repo: `git clone https://github.com/cerealbox39/english-pear-freesia-visualiser.git` (needs access to the `cerealbox39` account). It contains everything, including the full source. The Notion project record **Jo Malone English Pear & Freesia perfume visualiser** in the Projects database has the checkpoint history and the earlier backup zips as a second copy.
2. Read this file top to bottom, especially section 2 (status) and section 3 (decisions).
3. Look at, in this order:
   - `outputs/rev15/english_pear_freesia_revision_walk.mp4` (latest render), `outputs/rev15/english_pear_freesia_revision_small_bunches_comparison.jpg` and `outputs/rev15/english_pear_freesia_revision_pick_sequence_strip.jpg`
   - `references/approved/bunches_small5.jpg` (approved field)
   - `references/approved/pick_seq.jpg` (finger depth problem)
   - `assets/hands/wip-2026-12-26/` (new hand poses)
   - `references/style/jo-malone-style-inventory.jpg` and `references/real-life/`
4. `src/` is complete (section 4.3); nothing needs recovering from Origin.
5. Run locally: `cd src && python3 -m http.server 4173`.
6. Give a new agent the starter prompt below, with the reference images attached.

### Starter prompt for a new agent

```
You are continuing Brie's Jo Malone English Pear & Freesia perfume visualiser.
Read README.md (PROJECT_HANDOFF) in this repo fully before changing anything.

Goal: a ~15s first-person walk through a pear orchard, painted watercolour on warm cream paper
(Jo Malone label style, freesia in Wild Flowers & Weeds botanical style), ending with one hand
picking a freesia and a gentle breath. Shipmas 2026 Day 7.

Start from src/ (identical to Origin commit 60fe7e4, Run #15). The latest render is
outputs/rev15/english_pear_freesia_revision_walk.mp4, which applied the 26 Dec notes below.
First check whether Brie has reviewed it; only change what she asks for.

The 26 Dec notes (applied in Run #15):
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

- **GitHub (primary portable copy):** private repo https://github.com/cerealbox39/english-pear-freesia-visualiser, branch `main`. First backup commit `b7c0728` (26 Dec). The Run #15 sync adds `outputs/rev15/`, the `60fe7e4` source, and all 97 full painted source PNGs, making the repo self-contained with no Origin dependency.
- **Notion:** the project record holds the checkpoint history, this handoff, and the earlier backup as 88 zip files, `perfume-backup-5mb-01.zip` to `perfume-backup-5mb-88.zip`. Those zips were made **before** Run #15, so they do not contain `outputs/rev15/` or the full source PNGs; use GitHub for the latest version. This workspace caps uploads at 5 MiB, so every zip is under 4.7 MB. Every zip extracts into the same `english-pear-freesia-visualiser/` folder:
  - `-01` (core): this handoff, `SPLIT_FILES.md`, all hand sprites, the rev12 comparison sheet, cloud agent prompts.
  - `-02` to `-05`: the rev12 full 1280x720 video, re-encoded at CRF 20 and split into 4 pieces.
  - `-06` to `-07`: approved references (`bunches_small5.jpg`, `pick_seq.jpg`, `small_clean.jpg`, clump data), the rev12 480p video and frame grabs, and the older `src/`.
  - `-08` to `-16`: field mockups, pick-motion clips, real-life photos, style inventory, truncated source copies (obsolete), start of history outputs.
  - `-17` to `-59`: earlier renders and sheets (`outputs/history/`). Videos over ~18 MB were re-encoded (CRF 21, ad walk CRF 24).
  - `-59` to `-88`: 445 painting plates (`assets/painted-plates-history/`).
- Large videos are stored as pieces (`<name>.mp4.part00`, `.part01`, ...). After unzipping, rejoin each one as described in `SPLIT_FILES.md`: `cat <file>.part00 <file>.part01 ... > <file>`, then check its sha256 against that file.
- To restore from Notion: download every zip into one folder and run `unzip -o 'perfume-backup-5mb-*.zip'` (`-o` because 13 hand sprites appear in both part 01 and the plates parts; the copies are identical), then rejoin the split videos.

## Current state (28 Dec 2026), rev20 work in progress

The released version is still rev19 on `main` (`88cffa3`). This branch (`rev20-wip`) holds the unfinished rev20 work: scripts in `rev20-wip/scripts/` and preview images in `rev20-wip/previews/`. The large frame folders were not pushed, so re-extract frames from `outputs/rev19/english_pear_freesia_rev19_full.mp4` (30 fps).

### Approved by Brie
- **Back-of-hand hollows:** the blue-grey shading that shows the bone hollows on the back of the hand was too dark. A lighter, warmer version is approved; see `previews/hand_hollows_compare.jpg` (frame 382, 12.70s). Apply it across the hand shots (about 11.3–17.2s).

### Stem: still open, the main thing left to do
- **The problem in rev19:** for about 0.5s (around 12.5–13.3s, frames 375–399), the fingers pass through the stem "like magic".
- **Rejected v1:** a stem painted over the fingers. It looked like a bright mint stripe (`previews/stem_fix_*`).
- **Rejected v2:** a grey-sage repaint (`previews/stem_fix_v2_zoom.jpg`). It looks pasted on, with the wrong colour and texture.
- **Brie's rule (must follow):** "it should be like ur finger goes behind the original flower stem and picks it up." Keep the ORIGINAL painted stem pixels, taken from clean-plate frames or scene layers, and draw them IN FRONT of the index and middle fingers from about 12.2 to 13.6s. The fingers slide behind the stem and then pinch it, and the stem sits behind the thumb at the pinch. Nothing gets repainted, and the stem must never flip between in front and behind from one frame to the next.
- **v3 attempt:** `scripts/stem_layer_v3.py` (log in `v3log.txt`, previews `previews/*v3*`). Brie has not seen or approved it. Check it against real flower-picking footage in `references/pick-motion/` before you show her anything.

### Rendering rev20 once the stem is approved
1. Take the rev19 full render frames. Apply the hand-hollows fix over 11.3–17.2s and the approved stem fix over about 12.2–13.6s.
2. Re-encode at 1280×720, 30 fps, about 21.03s, using the UNCHANGED rev19 audio (which is the same as rev18).
3. Write `outputs/rev20/english_pear_freesia_rev20_full.mp4` and a 960×540 `_preview.mp4`.
4. Brie wants a preview before any final render. Send her stills or zooms first.

## rev20 rendered (27 Dec 2026)

Brie approved the stem stills for frames 378 and 396 (28 Dec ~01:32 SGT). rev20 is in `outputs/rev20/`:
`english_pear_freesia_rev20_full.mp4` (1280x720, 30 fps, 631 frames, 21.03s, rev19 audio copied unchanged, audio MD5 identical)
and `english_pear_freesia_rev20_preview.mp4` (960x540), plus `stem_fix_378_zoom.jpg`, `stem_fix_396_zoom.jpg`,
`pick_sequence_strip.jpg` (frames 366–409, rev19 vs rev20) and `hand_hollows_compare.jpg`.

- **Stem:** the original painted stem (taken from rev19's own clean frames, not repainted) is drawn in front of the index,
  middle and ring fingers and behind the thumb and palm for frames 366–409 (12.2–13.63s). Only the picked stem moves in front;
  the neighbouring bud stem and leaves stay behind the fingers as in rev19, because they still overlap the fingers during the
  lift and would otherwise flip. At the snap (frame 410) the stem is already behind the thumb, so there is no flip.
- **Hand hollows:** no script existed, so it was rebuilt as a colour table fitted from `previews/hand_hollows_compare.jpg`
  (which is rev19 frame 381) and applied to the hand from 11.3s until the end card covers the hand (~20s), so there is no
  colour jump at 17.2s.
- Scripts: `rev20-wip/scripts/rev20_final/` (see its README).

## rev20 final (28 Dec 2026): new pick motion, approved by Brie

Brie approved the v8 pick frames ("Ok looks good now", 28 Dec 08:36 UTC) and chose the same sound (rev19 audio unchanged).
`outputs/rev20/english_pear_freesia_rev20_full.mp4` (1280x720, 30 fps, 631 frames, 21.03s, rev19 audio copied, decoded audio MD5
identical) and `_preview.mp4` (960x540) replace the earlier rev20 render.

- **Pick (11.2-15.4s):** rebuilt from Brie's own reference video (a hand taking a cap off a marker). The original open-hand painting
  comes in from the side and slides flat behind the stem at flower height; the original half-closed painting closes on the flower;
  rev19's pinch painting does the pull. No finger is warped or blended. The picked stalk is in front of the fingers while the hand is
  open, then hidden behind the thumb and hand once it closes; the rest of the plant stays behind the hand and in the ground.
- **Sheets:** `pick_frames_v8_1-25.jpg` (frame 1 = 11.0s, +0.2s each) and `pick_closeup_v8_frames_11-13.jpg`.
- **Still there from rev19:** single-frame pose changes at 13.07s, 13.43s and 14.30s (the holding pose).
- Scripts: `rev20-wip/scripts/pick_hand_v8/` (see its README) and `rev20-wip/scripts/rev20_check/` (stems, hollows for the other frames).
