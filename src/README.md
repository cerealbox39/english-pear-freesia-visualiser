# English Pear & Freesia

A first-person orchard walk for the scent of English Pear & Freesia. The scene is painted as a watercolour drawing on warm cream paper. The page is a static site: open it locally or host the folder as-is.

## Run locally

ES modules need a local server. From this folder:

```bash
python3 -m http.server 4173
```

Then open [http://localhost:4173](http://localhost:4173).

Press **Begin the walk**. The camera stays in one pear orchard for about 15 seconds:

1. **0–9s** a slow stroll among whole leafy pear trees, with trunks, full canopies, and small Williams pears in clusters close on both sides. Small wild freesia bunches scatter irregularly across short grass through to the horizon, with slightly taller grass only where the bunches grow. Grass and freesia clumps stay drawn as they pass the camera and slide out of the frame. No hand is on screen. Leaves rustle, and a bee is nearby.
2. **9–10s** the view looks down and squats toward the same scattered freesia and short grass, still with no hand on screen.
3. **10–13s** one solid painted hand enters once with the fingers open behind the stem, then the index finger, thumb, and middle finger pinch and pull. The stem snaps, and the hand holds the flower by the short stem and brings it close. The forearm stays in frame until it leaves at the edge. A short stem-pluck sounds at the snap.
4. **13–15s** a gentle inhale as the flower comes close, with the view and the held flower rising and settling together. The orchard bed drops away and the bird calls remain.

Use **Mute** and **Replay** during or after the walk. Most of the orchard sound is generated in the browser with the Web Audio API. The stem pluck is trimmed from “Picking Flower” by f4ngy on Freesound, used under CC BY 4.0.

## Deploy

Upload the repository contents to any static host. No build step is required. Three.js is vendored in `vendor/`.
