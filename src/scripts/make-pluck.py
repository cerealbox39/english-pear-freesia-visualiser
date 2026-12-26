#!/usr/bin/env python3
"""Trim the real flower-pick recording so the stem snap starts at the detach.

Source: Freesound "Picking Flower" by f4ngy, CC BY 4.0.
https://freesound.org/people/f4ngy/sounds/240784/
"""

import subprocess

SRC = "/tmp/pluck-src/pick.wav"
OUT = "/agent/repos/tmp-4d90b43003747b4f/assets/stem-pluck.wav"

# The recorded break lands at about 0.190s. Keep a few milliseconds of
# the approach, then the fibrous snap and its short tail.
subprocess.check_call(
    [
        "ffmpeg",
        "-y",
        "-i",
        SRC,
        "-af",
        "atrim=start=0.182:end=0.330,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.004,afade=t=out:st=0.12:d=0.028,highpass=f=180,loudnorm=I=-16:TP=-1.5:LRA=7",
        "-ar",
        "44100",
        "-ac",
        "1",
        "-sample_fmt",
        "s16",
        OUT,
    ]
)
print("wrote", OUT)
