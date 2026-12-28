# Pick hand frames (approved v8, 28 Dec 2026)

Frames 336-461 (11.2-15.4s) of the final rev20. Scratch dir for frames is `/root/r21`; shared inputs come from `../rev20_check` (override with `PF_DATA`, see `paths.py`).

Inputs: rev19 full render frames (`f19/`), the rev20 check render frames (`all/`, made by `../rev20_check/final4.py` etc.),
painted sprites `src/assets/hand-pick-open-arm.png` and `hand-pick-half-arm.png`.

Order:
1. `reg.py`, `ecc.py`, `track_all.py`, `setup.py` -> `geom.json` (open-hand sprite placement per rev19 frame + camera per frame).
2. `fill.py 336 399` -> `bg/` clean background with the old hand removed (filled from neighbouring frames).
3. `anim2.py` -> hand path: enters from bottom left, rises beside the plant, slides in flat at flower height (from Brie's reference video).
4. `v7fit.py` -> `M_half399.npy` (half-closed painting lined up with rev19 frame 399).
5. `post399.py`, `post399b.py` -> frames 399-461: rev19 hand (with the approved hollows colour table) over the rev20 check frames.
6. `v7build.py 392` -> final sequence: open painting 336-391, half-closed painting 392-398, rev19 pinch from 399.

Rules kept: only original paintings, no warping of fingers; the picked stalk is in front of the fingers while the hand is open
(372-391) and hidden behind the thumb and hand once it closes (392 on); the plant left in the ground stays behind the hand.
Other files here are earlier attempts (jointed-finger rig, held-stem tests) kept for reference.
