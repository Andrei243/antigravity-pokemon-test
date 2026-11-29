# Jellicent-Female sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/jellicentfemale.py -- <the export's Jellicent-Female.glb> <out.glb>
#
# The base with changes: jellicent.py's (the male's) function copied and changed, its dome, crown, the blue under the
# puff and the two side tentacles kept to the digit, with Frillish-Female's lash, feathers and colours
# (frillishfemale.py). From her one picture (the 3D model): a pink dome under a pale pink crown; round it, lower than
# his moustache, a ring of round white billows all the way round, showing the dome's face above it; larger round eyes
# set a little wider and lower than his (a maroon rim, a red ring, a blue middle, a glint), each with two lashes
# curling out at its outer corner; red lips in the shape of a heart under them. Below the billows his two side
# tentacles, pink, their cloud-like paddles a deeper pink in a pale rim, and three hanging ones as white notched
# feathers with no spots.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, inside, smoothstep, unit, eye_look, sibling, args

f = sibling("frillish")
j = sibling("jellicent")
ff = sibling("frillishfemale")

PINK, BILLOW, SHADE, CROWN = "#F2A0C6", "#F7EEF4", "#E2D2E2", "#FAD9E8"
RIB, EDGE = "#EC8DBD", "#FADDEA"
MAROON, RED, BLUE, WHITE = ff.MAROON, ff.RED, ff.BLUE, "#FFFFFF"
LIPS, LIPS_D = "#D8223E", "#7A1030"

D, DR = j.D, j.DR
VOXEL = j.VOXEL
EYE_ARC, EYE_Z, EYE_HALF = 0.074, 0.648, (0.029, 0.034)     # larger, wider and lower than his (0.062, 0.672)
RING_Z = 0.468


def billows(k):
    """A ring of round white billows all round the dome, lower than his puff, its front row under the face."""
    n = 9
    for i in range(n):
        th = 2 * math.pi * i / n                               # 0 at the front
        R = 0.19
        r = 0.098 + 0.008 * math.cos(th)
        c = np.array([R * math.sin(th), D[1] - R * math.cos(th), RING_Z + 0.012 * math.cos(2 * th)])
        k.add(f"billow{i}_", ell(c, (r, r * 0.95, r * 0.86)), BILLOW, "body")


def heart(u, v):
    g, r, d = srgb(PINK), srgb(LIPS), srgb(LIPS_D)
    c = np.tile(g, (len(u), 1))
    x, y = u * 1.25, v * 1.25 + 0.15
    q = (x * x + y * y - 1) ** 3 - x * x * y ** 3
    c[q < 0.08] = d
    c[q < 0] = r
    c[np.hypot(u + 0.35, v - 0.25) < 0.14] = srgb("#F07088")
    return c


def jellicent_female(src, out):
    k = Kit(src, coat="fur")
    k.add("head", ell(D, DR), PINK, "body")
    k.add("under", ell((0, 0.0, 0.415), (0.135, 0.125, 0.075)), PINK, "body")
    billows(k)
    k.paint(lambda P: smoothstep(RING_Z - 0.01, RING_Z - 0.08, P[:, 2]) * 0.8, SHADE, on=["billow"])
    f.crown(k, np.array([0, 0.01, D[2] + DR[2] + 0.004]), 0.03, CROWN)

    # --- the lips and the lashes, in every eye state -------------------------------------------------------------------
    d = f.head_dir(0.0, 0.603, D, DR)
    k.decal(f.on_ell(D, DR, d), d, (0.032, 0.029), heart, eps=0.004, rings=16, segs=64)
    for s in (1, -1):
        for da, dz in ((0.032, 0.014), (0.037, -0.004)):
            dl = f.head_dir((EYE_ARC + da) * s, EYE_Z + dz, D, DR)
            ff.lash(k, f.on_ell(D, DR, dl), dl, (0.014, 0.012), s, PINK)

    # --- the tentacles: his two side ones, pink; three hanging feathers ------------------------------------------------
    def paddle_w(t):
        w = 0.018 + 0.06 * smoothstep(0.1, 0.62, t)
        w *= 1 + 0.16 * math.sin(t * 6 * math.pi) * smoothstep(0.35, 0.7, t)
        return w * (math.sqrt(max(1 - ((t - 0.72) / 0.285) ** 2, 0)) if t > 0.72 else 1)

    def hang_w(t):
        return (0.024 + 0.038 * math.sin(math.pi * min(t / 0.8, 1) ** 0.75)) * (1 - smoothstep(0.62, 1.0, t) * 0.92)

    for s, bout, bfront in ((1, "tentacle3", "tentacle4"), (-1, "tentacle1", "tentacle0")):
        m = np.array([s, 1, 1.0])
        arm = [(0.04, 0.0, 0.39), (0.11, -0.03, 0.33), (0.18, -0.07, 0.29), (0.235, -0.1, 0.275), (0.265, -0.11, 0.28)]
        f.tentacle(k, f"arm{s}", bout, [np.array(p) * m for p in arm], paddle_w, unit(-0.25 * s, -0.5, 0.83), RIB, EDGE,
                   thick=0.024)
        hang = [(0.035, -0.035, 0.38), (0.075, -0.07, 0.28), (0.105, -0.08, 0.18), (0.105, -0.07, 0.09),
                (0.075, -0.055, 0.04)]
        ff.feather(k, f"plume{s}", bfront, [np.array(p) * m for p in hang], hang_w, unit(0.4 * s, -0.92, 0.0),
                   thick=0.024)
    mid = [(0.0, 0.0, 0.38), (0.0, -0.02, 0.28), (0.01, -0.025, 0.17), (0.0, -0.015, 0.08), (-0.02, -0.01, 0.035)]
    ff.feather(k, "plumemid", "tentacle2", mid, hang_w, unit(0, -1, 0), thick=0.024)

    k.build(voxel=VOXEL, smooth=6, band=0.004)

    # --- the eyes: round, larger than his, a maroon rim, a red ring, a blue middle -------------------------------------
    look_open = f.round_eye(MAROON, RED, BLUE, WHITE)

    def eyes(state):
        for side in (1, -1):
            d = f.head_dir(EYE_ARC * side, EYE_Z, D, DR)
            look = eye_look(state, look_open, srgb(PINK), srgb(MAROON), line=0.17)
            col = look if side == 1 else (lambda u, v, g=look: g(-u, v))
            k.decal(f.on_ell(D, DR, d), d, EYE_HALF, col, eps=0.0035, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    jellicent_female(*args())
