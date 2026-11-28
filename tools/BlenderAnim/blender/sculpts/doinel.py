# Doinel (Carpathia No. 10193) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/doinel.py -- <the export's Doinel.glb> <out.glb>
# Written to be grown from: doinatoare.py imports its helpers and palette (sibling("doinel")): the mist's blues, the
# sad almond eye and its brow, the mouth open in song, the trailing wisp, the board check.
#
# The design, from the project's picture (docs/art/reference/gemini/carpathia/10193-Doinel.jpg): a little pale-blue
# ghost shaped like a teardrop, its round top to one side and its point drawn up into a wisp on the other (+X); large
# melancholy eyes, dark blue and glossy, their tops sloping down toward the outer corners, under thin brows whose
# inner ends are raised; a small round mouth open in a quiet song; two small nubs of arms; a long tail trailing from
# its foot, swept out to the +X side and back, ending in a thin curl; a paler sheen on its top, its underside and tail a
# deeper blue. The floating staff of music and the little wisps round it are drawn effects and are left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, eye_look, polygon, args

# The picture's colours, sampled
MIST, DEEP, SHEEN, BLUSH = "#CBEBF4", "#9CC8DE", "#E9FCFC", "#A9DCEB"
IRIS, IRISLOW, RIM, GLINT, BROW, MOUTH, MOUTHIN = "#2E5678", "#4F8FAE", "#1E3550", "#FFFFFF", "#3E6688", "#4A5876", "#2A3048"


# --- the line's helpers ----------------------------------------------------------------------------------------------
def hit(shape, o, d):
    """Where a ray from o along d first meets a part's own mesh: a place on a part before the body is fused."""
    V, F = shape
    h = BVHTree.FromPolygons(V.tolist(), F).ray_cast(Vector(o), Vector(unit(*d)))
    return np.array(h[0])


# The sad almond: its top slopes down toward the outer corner (u outward, v up), a little fuller below
SAD = [(-1.0, 0.42), (-0.7, 0.72), (-0.1, 0.76), (0.5, 0.46), (0.98, 0.0), (0.9, -0.48), (0.45, -0.86), (-0.2, -0.9),
       (-0.75, -0.62), (-1.0, -0.1)]


def sad_outline(side):
    """The outline for an eye laid by hand: u runs toward +X on both eyes, so the -X eye's is turned over."""
    return polygon(SAD if side > 0 else [(-a, b) for a, b in SAD])


def sad_eye(iris=IRIS, low=IRISLOW, rim=RIM, glint=GLINT):
    """A big glossy eye: a dark rim at the edge, the iris dark above and lighter below, a large glint up and out
    and a small one low and in."""
    I, L, R, G = srgb(iris), srgb(low), srgb(rim), srgb(glint)
    def look(u, v):
        c = np.tile(I, (len(u), 1))
        t = smoothstep(-0.1, -0.75, v)[:, None]
        c = c * (1 - t * 0.85) + L * t * 0.85
        c[np.hypot(u * 1.0, v * 1.05) > 0.86] = R
        c[((u - 0.22) / 0.34) ** 2 + ((v - 0.3) / 0.3) ** 2 < 1] = G
        c[((u + 0.36) / 0.13) ** 2 + ((v + 0.3) / 0.13) ** 2 < 1] = G
        return c
    return look


def wisp(k, name, pts, radii, color, bone):
    """A thick tapering lobe of mist through points, fused into the body."""
    k.add(name, tube(pts, radii, seg=18, per=10), color, bone)


def board(ob):
    """The game's board: a square of 1.3 x max(height, 0.85 x max(width, length)); four corners show 0.853 w + 0.522 l,
    and the true span is the width seen along the camera's right, turned 31.5 degrees."""
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    s = 0.853 * w + 0.522 * l
    span = max(np.ptp(V @ np.array([0.853, 0.522, 0])), np.ptp(V @ np.array([0.853, -0.522, 0])))
    print(f"BOARD: height {h:.3f} width {w:.3f} length {l:.3f}; corners {s:.3f} of square {sq:.3f} = {s / sq:.2f};"
          f" true span {span:.3f} = {span / sq:.2f}")


# --- Doinel ----------------------------------------------------------------------------------------------------------
C = np.array([0.0, -0.005, 0.395])          # the teardrop's round middle (the body's bone at 0, 0, 0.331)
R = np.array([0.158, 0.142, 0.19])


def doinel(src, out):
    k = Kit(src, coat="skin")

    # The teardrop: a round top, narrowing below into the tail's root; its point drawn up and over to +X as a wisp
    def drop(V):
        V = V.copy()
        s = 1 - 0.2 * np.clip(-V[:, 2], 0, 1) ** 1.6
        V[:, 0] *= s; V[:, 1] *= s
        return V
    BODY = ell(C, R, deform=drop)
    k.add("body", BODY, MIST, "body")
    wisp(k, "crest", [C + (0.05, 0.02, 0.15), C + (0.08, 0.03, 0.185), C + (0.105, 0.05, 0.2), C + (0.13, 0.07, 0.19)],
         [0.045, 0.03, 0.02, 0.015], MIST, "body")
    # Two small nubs of arms, low on the flanks, hanging down and out
    for s, nm in ((1, "R"), (-1, "L")):
        k.add("nub" + nm, ell(C + (0.14 * s, -0.04, -0.075), (0.032, 0.03, 0.055), rot=(0, -28 * s, 0)), MIST, "body")
    # The tail, trailing from the foot: down, then out to +X and back, thinning to a curl that lifts at its end
    wisp(k, "tail", [C + (0.04, 0.01, -0.13), (0.09, 0.04, 0.16), (0.16, 0.08, 0.11), (0.23, 0.1, 0.095), (0.29, 0.08, 0.105),
                     (0.33, 0.03, 0.13)], [0.075, 0.05, 0.036, 0.027, 0.02, 0.015], MIST, "tail")

    # The deeper blue under the body and along the tail, the sheen on the top
    k.paint(lambda P: smoothstep(0.34, 0.18, P[:, 2]) * 0.9, DEEP, on=["body", "tail", "nub"])
    k.paint(lambda P: inside(np.linalg.norm((P - (C + (-0.05, -0.05, 0.11))) / (0.06, 0.06, 0.045), axis=1) - 1, 0.02)
            * 0.8, SHEEN, on=["body"])

    # Faint cheeks, the brows (inner ends raised), the little round mouth: in every state
    for s in (1, -1):
        d = unit(0.55 * s, -0.85, -0.22)
        k.decal(hit(BODY, C + d * 0.4, -d), d, (0.02, 0.012), BLUSH, eps=0.003, rings=8, segs=40)
        d = unit(0.36 * s, -0.86, 0.44)
        k.decal(hit(BODY, C + d * 0.4, -d), d, (0.024, 0.0065), BROW, up=unit(0.42 * s, 0, 1), eps=0.003, rings=8,
                segs=40)
    dm = unit(-0.05, -1, -0.32)
    def mouth(u, v):
        c = np.tile(srgb(MOUTH), (len(u), 1))
        c[np.hypot(u, v * 0.9) < 0.6] = srgb(MOUTHIN)
        return c
    k.decal(hit(BODY, C + dm * 0.4, -dm), dm, (0.013, 0.016), mouth, eps=0.003, rings=10, segs=44)

    k.build(voxel=0.0045, band=0.006, wband=0.05)
    board(k.ob)

    look = sad_eye()
    eyes = []
    for s in (1, -1):
        d = unit(0.38 * s, -0.9, 0.17)
        eyes.append((s, hit(BODY, C + d * 0.4, -d), d))
    def lay(state):
        for s, E, d in eyes:
            f = eye_look(state, look, srgb(MIST), srgb(RIM), line=0.17)
            fn = (lambda u, v, f=f: f(u, v)) if s > 0 else (lambda u, v, f=f: f(-u, v))
            k.decal(E, d, (0.03, 0.03), fn, eps=0.0035, rings=20, segs=56, outline=sad_outline(s))
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    doinel(*args())
