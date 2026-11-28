# Proteu sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/proteu.py -- <the export's Proteu.glb> <out.glb>
# Carpathia No. 10169, the blind cave salamander (CP-dex-3b-river-and-caves-more.md, 169). From its picture: a long,
# eel-like salamander of smooth pale pink skin, its trunk lying level on the ground and tapering to a long tail, its
# neck rising out of the front of the trunk and bending forward into a broad, flat-topped head with a rounded snout; a
# gentle smile line along each side of the snout; no eyes at all, only smooth skin; three feathery bright red gills
# out of each side of the head behind the jaw, each a stalk with a fringe of short red filaments; four tiny legs with
# four little toes each, two at the front of the trunk and two at the back. The picture's pale rings round the head
# (its mind's glow) are a drawn effect and are left out.
# The export has no sculptor in the game: a generated serpent on body and tail (-0.149, 0.186, 0.096), seg1
# (-0.124, -0.123, 0.093), seg2 (0.205, -0.032, 0.089), seg3 (0.082, -0.18, 0.342), head (0, -0.22, 0.473), jaw
# (0, -0.303, 0.464), earL and earR (-+0.135, -0.364, 0.552). The picture's body is not that coil: the trunk is laid
# long and nearly straight back along Y from the neck, its rear and tail bending toward +X (so that the front camera
# sees its length); the tail and the rear trunk are on `body` (the tail bone's joint is 0.16 and more from them and
# would fling them), the middle on seg1, the front and the lower neck on seg2, the upper neck on seg3, the head on
# `head` (the jaw is left empty: the mouth is closed), the gills on earR and earL, whose joints lie at their roots.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, outward, args, sibling

ek = sibling("ekans")

PINK = "#F3C6C3"           # the skin
BELLY = "#E8AFAE"          # a little deeper under the trunk
SMILE = "#C07A7C"
GILL = "#E3333F"
GILL_ROOT = "#EC6B72"

LINE = [(0.17, 0.42, 0.03), (0.11, 0.36, 0.042), (0.05, 0.265, 0.054), (0.012, 0.15, 0.06), (-0.006, 0.03, 0.062),
        (-0.008, -0.07, 0.064), (0.0, -0.15, 0.086), (0.0, -0.205, 0.15), (0.0, -0.228, 0.25), (0.0, -0.24, 0.34),
        (0.0, -0.262, 0.41), (0.0, -0.3, 0.455)]
RADS = [0.012, 0.028, 0.044, 0.055, 0.06, 0.061, 0.059, 0.056, 0.054, 0.053, 0.055, 0.058]
BONES = ["body", "body", "body", "body", "seg1", "seg2", "seg2", "seg2", "seg3", "seg3", "head"]
HC = np.array([0.0, -0.37, 0.476])          # the head's middle
HR = np.array([0.108, 0.112, 0.07])


def gill(k, root, d, length, bone, seed):
    """A feathery gill: a stalk from root along d and a fringe of short filaments on both sides (mirrored)."""
    d = unit(*d)
    rs = np.random.RandomState(seed)
    a1 = np.cross(d, (0, 0, 1.0)); a1 /= np.linalg.norm(a1)
    a2 = np.cross(a1, d)
    root = np.array(root, float)
    tip = root + d * length + a2 * 0.012
    k.add(f"gill{seed}", outward(tube([root, (root + tip) / 2 + a2 * 0.006, tip], [0.0135, 0.011, 0.006], seg=14)),
          GILL, bone, fuse=False, mirror=True, surface="skin")
    n = 0
    for t in (0.34, 0.5, 0.64, 0.77, 0.89):
        b = root + (tip - root) * t
        for side in (1, -1):
            fd = unit(*(d * 0.55 + a2 * side * 0.85 + a1 * rs.uniform(-0.3, 0.3)))
            ln = 0.036 * (1.15 - 0.5 * t)
            k.add(f"fringe{seed}_{n}", outward(tube([b, b + fd * ln * 0.55, b + fd * ln], [0.0085, 0.0068, 0.0042],
                                                    seg=10)), GILL, bone, fuse=False, mirror=True, surface="skin")
            n += 1
    k.add(f"gillroot{seed}", ell(root - d * 0.004, (0.017, 0.017, 0.017), sub=3), GILL_ROOT, bone, fuse=False,
          mirror=True, surface="skin")


def leg(k, name, at, out, bone):
    """A tiny leg out of the trunk's flank (mirrored), its foot on the ground with four little toes."""
    at = np.array(at, float)
    foot = at + np.array(out, float)
    k.add(name, tube([at, (at + foot) / 2 + (0, 0, 0.004), foot], [0.017, 0.015, 0.014]), PINK, bone, mirror=True)
    for j, a in enumerate((-50, -18, 14, 46)):
        r = math.radians(a)
        d = unit(math.sin(r) * 0.8 + 0.25, -math.cos(r), -0.15)
        k.add(f"{name}toe{j}", tube([foot + (0, 0, -0.004), foot + d * 0.026], [0.0095, 0.0085]), PINK, bone,
              mirror=True)


def proteu(src, out):
    k = Kit(src, coat="skin")
    line = ek.Line(LINE, RADS, rise=(0.12, 0.2))
    line.tubes(k, BONES, PINK)

    # the head: broad and flat-topped, rounding to its snout, a little fuller over the gills
    def head_shape(V):
        V = V.copy()
        t = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.22 * t
        V[:, 2] = np.where(V[:, 2] > 0, V[:, 2] * (1 - 0.25 * V[:, 2] ** 2), V[:, 2] * 0.9)
        return V
    k.add("head", ell(HC, HR, deform=head_shape), PINK, "head")
    k.add("jowl", ell(HC + (0, 0.05, -0.03), (0.092, 0.075, 0.056)), PINK, "head")

    k.paint(ek.belly(line, 0.5, 6.2, width=0.5, edge=0.006), BELLY, on=["seg"])
    # the smile along each side of the snout, turning up a little at its back
    def smile(P):
        q = P - HC
        zl = -0.024 + 1.6 * np.clip(q[:, 1] + 0.035, 0, None) ** 2
        return inside(np.abs(q[:, 2] - zl) - 0.0034, 0.0014) * (q[:, 1] < 0.03) * (q[:, 1] > -0.12) \
            * inside(np.linalg.norm(q / HR, axis=1) - 1.25, 0.02)
    k.paint(smile, SMILE, on=["head", "jowl"])

    # four tiny legs
    leg(k, "foreleg", (0.036, -0.12, 0.052), (0.05, -0.012, -0.04), "seg2")
    leg(k, "hindleg", (0.044, 0.12, 0.05), (0.05, 0.01, -0.038), "body")

    # three feathery gills a side, behind the jaw, on the ear bones whose joints are at their roots
    root = HC + np.array([0.086, 0.054, 0.012])
    gill(k, root + (0, 0, 0.022), (0.45, 0.5, 0.85), 0.1, "ear{s}", 1)
    gill(k, root, (0.85, 0.5, 0.18), 0.11, "ear{s}", 2)
    gill(k, root + (0, 0, -0.022), (0.7, 0.45, -0.42), 0.085, "ear{s}", 3)

    # no eyes: the eye states are smooth skin, the same in every state
    def lay(state):
        k.decal(HC + np.array([0.068, -0.045, 0.034]), unit(0.75, -0.55, 0.4), (0.014, 0.014), PINK, eps=0.003,
                rings=20, segs=56, mirror=True)
    k.build(voxel=0.005, smooth=4, band=0.008, wband=0.05)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    proteu(*args())
