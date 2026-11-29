# Eiscue-Noice sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/eiscuenoice.py -- <the export's Eiscue-Noice.glb> <out.glb>
# A form of the base with changes: eiscue.py's penguin body, flippers, legs and feet as they are (its body() through
# sibling), and in place of the cube of ice the bare head. From the references: a small head as wide as the body
# and some three fifths as tall as wide, a squashed oval of pale cyan sitting straight on the shoulders; two small
# upright oval eyes, white rimmed in dark, their lids drooping (the 3D picture's tired look); a little white oval beak
# between and under them; the one black hair from its top, longer than over the cube and kinked twice. The white of
# the front reaches up under the head (no lilac there now that it shows), lilac low on the belly as the drawing has
# it, and the jagged cyan mark on both sides of the white as the drawing has it (the base has it at +X alone).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, eye_look, args, outward, polygon, inside, smoothstep, sibling

e_ = sibling("eiscue")
BLACK, WHITE, LILAC, CYAN = e_.BLACK, e_.WHITE, e_.LILAC, e_.CYAN
HEAD, HEAD_LOW, EYE_WHITE, RIM, BEAK = "#A6DCEC", "#C4E9F3", "#F6F8FA", "#2C4256", "#EEF1F5"

H_C, H_R = np.array([0.0, -0.004, 0.305]), np.array([0.079, 0.068, 0.047])
EYE_X, EYE_Z, EYE_HALF = 0.033, 0.313, (0.0135, 0.0195)


def flat_bottom(V):
    V = V.copy()
    V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.8, V[:, 2])
    return V


def front(P):
    """The base's white front (eiscue.py's body)."""
    d = ((P[:, 0] / 0.056) ** 2 + ((P[:, 2] - 0.135) / 0.13) ** 2) - 1
    return inside(d * 0.03, 0.0015) * smoothstep(0.0, 0.02, -(P[:, 1] - e_.B_C[1]) - 0.02)


def head(k):
    k.add("head", ell(H_C, H_R, deform=flat_bottom), HEAD, "head", surface="shell")
    k.paint(lambda P: smoothstep(H_C[2] - 0.01, H_C[2] - 0.04, P[:, 2]) * (P[:, 2] > 0.268), HEAD_LOW, on=["head"])
    # the little beak, a white oval between and under the eyes
    k.add("beak", ell((0.0, H_C[1] - H_R[1] + 0.004, 0.289), (0.017, 0.011, 0.0095)), BEAK, "head", fuse=False,
          surface="shell")
    top = H_C[2] + H_R[2]
    k.add("hair", outward(tube([(0, 0.0, top - 0.01), (0.003, 0.0, top + 0.035), (0.026, 0.004, top + 0.05),
                                (0.022, 0.006, top + 0.072), (0.036, 0.008, top + 0.104)],
                               [0.0088, 0.0088, 0.0085, 0.0082, 0.0075], seg=10)), BLACK, "head", fuse=False)


def chest(k):
    k.paint(lambda P: front(P) * smoothstep(0.195, 0.215, P[:, 2]), WHITE, on=["body"])
    k.paint(lambda P: front(P) * inside(P[:, 2] - 0.075, 0.012), LILAC, on=["body"])
    # the jagged cyan mark at the -X edge of the white too
    k.decal((-0.05, -0.05, 0.19), unit(-0.72, -0.69, 0.0), (0.018, 0.04), CYAN, eps=0.0018, rings=8, segs=36,
            outline=polygon([(0.7, 1.0), (-0.6, 0.55), (0.1, 0.25), (-0.8, -0.05), (0.0, -0.35), (-0.6, -0.7),
                             (0.7, -1.0), (0.9, 0.0)]))


def eye_open(u, v):
    c = np.tile(srgb(EYE_WHITE), (len(u), 1))
    c[u * u + v * v > 0.76 ** 2] = srgb(RIM)
    lid = 0.5 - 0.28 * u                       # the lid drooping toward the outer corner
    c[v > lid] = srgb(HEAD)
    c[np.abs(v - lid) < 0.16] = srgb(RIM)
    c[u * u + v * v > 0.98] = srgb(RIM)
    return c


def eyes(k, state):
    look = eye_look(state, eye_open, srgb(HEAD), srgb(RIM), line=0.16)
    p = np.array([EYE_X, 0.0, EYE_Z])
    y = H_C[1] - H_R[1] * math.sqrt(max(1 - (EYE_X / H_R[0]) ** 2 - ((EYE_Z - H_C[2]) / H_R[2]) ** 2, 0.0))
    p[1] = y
    n = (p - H_C) / H_R ** 2
    n = n / np.linalg.norm(n)
    k.decal(p, n, EYE_HALF, look, eps=0.0022, rings=20, segs=56, mirror=True)


def eiscue_noice(src, dest):
    k = Kit(src, coat="fur")
    e_.body(k)
    chest(k)
    head(k)
    k.build(voxel=0.0048, band=0.004, wband=0.04)
    k.eye_states(lambda state: eyes(k, state))
    k.export(dest)


if __name__ == "__main__":
    eiscue_noice(*args())
