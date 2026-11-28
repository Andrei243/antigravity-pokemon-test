# Covoron sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/covoron.py -- <the export's Covoron.glb> <out.glb>
#
# Carpathia's flying carpet (No. 10210, Normal/Psychic), Covoras grown, from its picture
# (docs/art/reference/gemini/carpathia/10210-Covoron.jpg) and its brief (CP-dex-4b-towns-more.md, "210. Covoron: a
# flying carpet"): a great woven carpet gliding level in a slow wave, high at its front, dipping behind its middle and
# rising again at its back; Covoras's border (a cream edge, a black band, a red stripe) round a field grown red, with
# black zigzags down both long sides, a tree of life on a black lozenge at the front, a large stepped medallion in the
# middle and another behind; long fringes hanging from both long edges like legs, curling at their ends, and fringes
# fanned out at both ends; two calm half-shut eyes, Covoras's eyes with a red lid lowered, on the front's down-curl
# toward its +X corner.
#
# Skeleton: root, body (0, 0, 0.214) under the dip, seg1 (0, -0.14, 0.278), seg2 (0, 0.14, 0.195), head
# (0, -0.42, 0.276) and tail (0, 0.42, 0.304) at the ends, fringeL/fringeR (-+0.3, 0, 0.214) at the long edges. The
# carpet in lengths on the bones it lies over, the end fringes on head and tail, the side fringes on fringeL/fringeR.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, outward, srgb, inside, tri, unit, args, sibling

cv = sibling("covoras")
CREAM, RED, BLACK, FRINGE, FRINGE_DK = cv.CREAM, cv.RED, cv.BLACK, cv.FRINGE, cv.FRINGE_DK
FIELD = "#8C332E"           # the field, a deeper red than the stripes (sampled: #944139 under the picture's light)

HALF, THICK, G = 0.25, 0.022, 1.6
PATH = [(-0.428, 0.206), (-0.398, 0.255), (-0.335, 0.292), (-0.25, 0.302), (-0.15, 0.286), (-0.04, 0.247),
        (0.07, 0.213), (0.17, 0.214), (0.27, 0.244), (0.36, 0.283), (0.425, 0.298)]
EYE_S, EYE_XS, EYE_HALF = 0.102, (0.152, 0.03), (0.05, 0.042)


def bone_by_y(y):
    if y < -0.33:
        return "head"
    if y < -0.07:
        return "seg1"
    if y < 0.07:
        return "body"
    if y < 0.33:
        return "seg2"
    return "tail"


def segment_mask(rug, segs, half, edge=0.003):
    """A woven line through (s, x) segments, half wide."""
    def m(P):
        s, x = rug.coords(P)
        Q = np.stack([s, x], 1)
        out = np.zeros(len(P))
        for a, b in segs:
            a, b = np.array(a, float), np.array(b, float)
            ab = b - a
            t = np.clip(((Q - a) @ ab) / (ab @ ab), 0, 1)
            d = np.linalg.norm(Q - (a + t[:, None] * ab), axis=1)
            out = np.maximum(out, cv.inside(d - half, edge))
        return out
    return m


def field(k, rug):
    """The field inside the border: grown red, with a thin cream line along the border and black zigzags down both
    long sides."""
    def from_edge(d0, d1=9.0):
        def m(P):
            s, x = rug.coords(P)
            d = cv.edge_distance(rug, s, x)
            return inside(d0 - d, 0.003) * inside(d - d1, 0.003)
        return m
    k.paint(from_edge(0.066), FIELD)
    def zig(P):
        s, x = rug.coords(P)
        d = rug.half - np.abs(x)
        mid = 0.088 + 0.016 * tri(s / 0.07)
        inner = (s > 0.06) & (s < rug.L - 0.06)
        return inside(np.abs(d - mid) - 0.011, 0.003) * inner
    k.paint(zig, BLACK)


def tree_of_life(k, rug, sc):
    """A tree of life on a black lozenge, cream-edged: a stem along the carpet and three pairs of branches swept to
    the front, a small diamond for its crown."""
    cv.diamond(k, rug, sc, 0.0, 0.11, 0.13, [(1.0, CREAM), (0.86, BLACK)], step=0.012)
    segs = [((sc - 0.075, 0), (sc + 0.07, 0))]
    for j, ds in enumerate((0.04, 0.0, -0.04)):
        w = 0.05 - 0.008 * j
        for side in (1, -1):
            segs.append(((sc + ds + 0.01, 0), (sc + ds - w * 0.8, side * w)))
    k.paint(segment_mask(rug, segs, 0.0068), CREAM)
    cv.diamond(k, rug, sc - 0.085, 0.0, 0.022, 0.022, [(1.0, CREAM), (0.5, RED)], step=0.008)


def side_fringes(k, rug, every, r):
    """Long fringes hanging from both long edges like legs, each tied in a knot, curling forward and out at its end."""
    n = 0
    for s in np.arange(0.1, rug.L - 0.06, every):
        for side, bone in ((1, "fringeR"), (-1, "fringeL")):
            e = rug.mid(s, side * (rug.half - 0.006))
            drop = e[2] - 0.05
            wav = 0.006 * math.sin(n * 1.7)
            o = np.array([side, 0, 0])
            pts = [e, e + o * 0.016 + np.array([0, wav, -drop * 0.3]),
                   e + o * 0.022 + np.array([0, -wav, -drop * 0.68]),
                   e + o * 0.026 + np.array([0, -0.012, -drop * 0.93]),
                   e + o * 0.034 + np.array([0, -0.026, -drop * 0.98]),
                   e + o * 0.038 + np.array([0, -0.026, -drop * 0.86])]
            k.add(f"side{n}", outward(tube(np.array(pts), [r * 1.15, r, r, r * 0.95, r * 0.85, r * 0.75], seg=10, per=5)),
                  FRINGE, bone, fuse=False, surface="cloth")
            k.add(f"side{n}k", outward(ell(e + o * 0.005 + np.array([0, 0, -0.012]), (r * 1.7,) * 3, sub=2)), FRINGE_DK,
                  bone, fuse=False, surface="cloth")
            k.add(f"side{n}b", outward(ell(e + o * 0.017 + np.array([0, 0, -drop * 0.34]), (r * 1.4,) * 3, sub=2)),
                  FRINGE_DK, bone, fuse=False, surface="cloth")
            n += 1


def covoron(src, dest):
    k = Kit(src, coat="cloth")
    rug = cv.Rug(PATH, HALF, THICK)
    edges = np.linspace(0, rug.L, 13)
    cuts = [(a, b, bone_by_y(rug.mid((a + b) / 2)[1])) for a, b in zip(edges[:-1], edges[1:])]
    cv.lay_rug(k, rug, cuts)

    # the weave: Covoras's border, the field grown red, the motifs
    cv.border(k, rug, g=G, edge=0.003)
    field(k, rug)
    tree_of_life(k, rug, 0.255)
    big = [(1.0, BLACK), (0.84, CREAM), (0.68, RED), (0.52, BLACK), (0.34, CREAM), (0.17, BLACK)]
    cv.diamond(k, rug, rug.L * 0.53, 0.0, 0.115, 0.14, big, step=0.014, edge=0.003)
    cv.diamond(k, rug, rug.L - 0.13, 0.0, 0.08, 0.12, [(1.0, BLACK), (0.74, CREAM), (0.5, RED), (0.26, BLACK)],
               step=0.014, edge=0.003)

    # (the eyes lie on the red field itself, their red almonds its own colour)

    side_fringes(k, rug, 0.072, 0.0062)
    cv.end_fringe(k, rug, True, 11, 0.075, 0.0052, "head", spread=0.3, lift=-0.035, curl=0.022, g=G)
    cv.end_fringe(k, rug, False, 11, 0.075, 0.0052, "tail", spread=0.3, lift=-0.035, curl=0.022, g=G, name="rfringe")

    k.build(voxel=0.0045, smooth=3, band=0.005, wband=0.06)
    cv.board(k)
    k.eye_states(cv.lay_eyes(k, rug, EYE_S, EYE_XS, EYE_HALF, lid=FIELD, half_shut=0.34, eps=0.0028))
    k.export(dest)


if __name__ == "__main__":
    covoron(*args())
