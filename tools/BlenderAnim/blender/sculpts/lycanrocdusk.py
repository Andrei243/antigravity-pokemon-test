# Lycanroc (Dusk Form) on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lycanrocdusk.py -- <the export's Lycanroc-Dusk.glb> <out.glb>
# The Midday Form (lycanroc.py) with changes, built through the kit's variant: its body, face, ears, mane and rocks
# kept to the digit (the same skeleton), the coat turned orange and the eyes green as the pictures have them, the
# bushy upright tail swapped for the Dusk Form's long white tail swept back and up with a grey tip, the legs white
# from the elbow and hock down, two more dark rocks in the collar beside the jaw and white tufts standing up out of
# the mane over the shoulders.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import tube, inside, unit, lumpy, ell, args, sibling, variant

r_ = sibling("rockruff")
sibling("lycanroc_first")

ORANGE, GREEN = "#E2752F", "#3DB45A"
WHITE, GREY, ROCK = "#F2F0EE", "#A9A29E", "#4E423C"


def own(k):
    # White legs: up to the elbow in front, past the hock behind
    k.paint(lambda P: inside(P[:, 2] - 0.135, 0.003) * (P[:, 1] < -0.02), WHITE, on=["leg", "paw", "shoulder"])
    k.paint(lambda P: inside(P[:, 2] - 0.105, 0.003) * (P[:, 1] > 0.02), WHITE, on=["hind", "hpaw", "thigh"])

    # The long tail swept back, a little up and out toward +X, white with a grey tip
    TB = np.array([0.0, 0.16, 0.2])
    d = unit(0.72, 0.65, 0.3)
    up = np.array([0, 0, 1.0])
    pts = [TB, TB + d * 0.06 + up * 0.005, TB + d * 0.14 + up * 0.015, TB + d * 0.22 + up * 0.045]
    k.add("tailroot", tube(pts[:2], [0.032, 0.05]), WHITE, "tail")
    k.add("tailbody", tube(pts[1:], [0.05, 0.062, 0.046], seg=20), WHITE, "tail",)
    k.add("tailtipg", tube([pts[3] - d * 0.012, pts[3] + d * 0.045 + up * 0.035], [0.044, 0.02]), GREY, "tail")
    for i, f in enumerate((0.07, 0.13, 0.19)):
        base = TB + d * f + up * (0.05 + 0.012 * i) + np.array([0.02, 0, 0])
        k.add(f"tailfur{i}", r_.spike(base, d * 0.8 + up * 0.7, 0.07, 0.026, 0.016), WHITE, "tail",
              fuse=False, surface="fur")
    k.add("tailfurtip", r_.spike(pts[3] + d * 0.03 + up * 0.012, d + up * 0.3, 0.05, 0.02, 0.013), GREY, "tail",
          fuse=False, surface="fur")

    # White tufts standing up out of the mane over the shoulders, laid back
    for i, (x, y, dd) in enumerate(((0.05, -0.02, (0.35, 0.55, 1)), (-0.05, -0.02, (-0.35, 0.55, 1)),
                                    (0.02, 0.05, (0.15, 0.9, 0.8)))):
        k.add(f"manetuft{i}", r_.spike((x, y, 0.29), dd, 0.1, 0.03, 0.018), WHITE, "body", fuse=False, surface="fur")

    # Two more dark rocks in the collar, out beside the jaw
    for s in (1, -1):
        k.add(f"collarrock{'R' if s > 0 else 'L'}", r_.rock((s * 0.075, -0.2, 0.17), (s * 1, -0.55, -0.1), 0.075,
                                                           0.02, seed=21 + s), ROCK, "body", fuse=False, surface="shell")


def lycanroc_dusk(src, out):
    variant("lycanroc_first", "lycanroc", src, out, recolor={"#D6B4A2": ORANGE, "#4C9EE0": GREEN},
            skip=("tailroot", "tail", "tailtip", "tailfur*"), own=own)


if __name__ == "__main__":
    lycanroc_dusk(*args())
