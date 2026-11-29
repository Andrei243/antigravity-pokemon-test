# The Eternal Flower Floette sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/floetteeternal.py -- <Floette-Eternal.glb> <out.glb>
#
# The base with changes: Floette's sprite (floette.py, copied, since its function takes nothing that reaches the parts;
# through it Flabébé's script, sibling("flabébé"): its wing, its eye, its face's patches), in the colours of its Mega
# (floettemega.py: the strands, the tail and the heart leaf blue, the puffs red, the flower's dark and its red). From
# the pictures: the flower it holds is no five-petalled cup but four long dark petals in an X, each round and full by
# the heart and drawn out into a long thin point that flicks at its end, the two upper ones the longest; between their
# roots a red bow of four short red petals round a red knot. No sepal, leaf or stamens. The stem is red, held in the
# same hand, and runs on under it to a point. The flower is turned to face the front, tilted back some 45 degrees.
# The Eternal's joints stand 0.003 over Floette's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, slab, srgb, unit, args, outward, sibling

fb = sibling("flabébé")

WHITE_ = fb.WHITE_
BLUE, BLUE_DARK = "#3E6AD0", "#2A50B0"          # floettemega.py's
PUFF, STEM = "#D8323E", "#D42A36"
DARK, RED = "#2C2C36", "#D8283A"
EYE_GREY = srgb("#2E2E3A")

DZ = 0.003


def Z(x, y, z):
    return np.array([x, y, z + DZ])


HC = Z(0.0, -0.004, 0.264)
HR = np.array([0.064, 0.056, 0.058])
EYE_D = (0.39, -0.9, -0.13)
EYE_HALF = (0.017, 0.023)
HAND = Z(0.074, -0.004, 0.212)          # out at the +X side, under the head, clear of the face

# --- the flower's frame: its heart, its face (to the front, tilted back), two axes in its plane
FC = Z(0.07, 0.055, 0.415)
N = unit(0.12, -0.75, 0.66)
A = np.array([1.0, 0, 0]) - N * N[0]; A /= np.linalg.norm(A)
U = np.cross(N, A); U /= np.linalg.norm(U)
if U[2] < 0:
    U = -U


def P(s, t, h=0.0):
    return FC + A * s + U * t + N * h


def petal(k, name, ang, length, colour, width, f, h=0.0, flick=0.25):
    """A petal out from the heart toward ang (degrees in the plane from +X): full by the heart, drawn to a point."""
    a = math.radians(ang)
    d = np.array([math.cos(a), math.sin(a)])
    q = np.array([-d[1], d[0]])
    path = [(0.03, 0.0, 0.18), (0.26, 0.0, 1.0), (0.48, 0.01, 0.72), (0.7, 0.04, 0.3), (0.88, 0.07, 0.16), (1.0, 0.06 + flick, 0.07)]
    pts, radii = [], []
    for s, side, r in path:
        v = d * s * length + q * side * length * 0.25
        pts.append(P(v[0], v[1], h - 0.01 * s))
        radii.append(max(width * r, 0.004))
    k.add(name, outward(blade(pts, radii, N, f)), colour, "stem", fuse=False, surface="leaf")


def flower(k):
    for i, (ang, length) in enumerate(((146, 0.27), (36, 0.26), (-28, 0.2), (-158, 0.16))):
        petal(k, f"petal{i}", ang, length, DARK, 0.06, 0.62, flick=0.25 if i % 2 else -0.25)
    for i, ang in enumerate((92, 4, -92, 196)):
        petal(k, f"bow{i}", ang, 0.105, RED, 0.038, 0.5, h=0.012, flick=0.0)
    V, F = ell((0, 0, 0), (0.024, 0.024, 0.017), sub=3)
    k.add("knot", outward((V @ np.stack([A, U, N], axis=1).T + P(0, 0, 0.016), F)), RED, "stem", fuse=False,
          surface="leaf")


def strands(k, c, r, colour, bone, size=1.0, dirs=((0.2, -0.42, 0.88), (0.36, -0.66, 0.66), (0.5, -0.72, 0.46), (0.6, -0.7, 0.34))):
    """Two strands from the crown curling down over the brows, lying on the head (Floette's, blue)."""
    for sx in (1, -1):
        pts = []
        for d in dirs:
            p, n = fb.on_ell(c, r, (d[0] * sx, d[1], d[2]))
            pts.append(p + n * 0.0035 * size)
        k.add("strand" + ("R" if sx > 0 else "L"),
              outward(blade(pts, [0.0065 * size, 0.009 * size, 0.0095 * size, 0.008 * size], (0, -0.7, 0.7), 0.5)),
              colour, bone, fuse=False, surface="leaf")


def open_mouth(k, c, r, d, half, face):
    p, nrm = fb.on_ell(c, r, d)
    f = srgb(face)
    mr, tg = srgb("#8E2430"), srgb("#F08A9A")
    def look(u, v):
        col = np.tile(f, (len(u), 1))
        inner = (v < 0.45) & (u * u + ((v - 0.45) / 1.35) ** 2 < 0.82)
        col[inner] = mr
        col[inner & (v < -0.35) & (np.abs(u) < 0.55)] = tg
        return col
    k.decal(p, nrm, half, look, eps=0.0015, rings=12, segs=48)


def floetteeternal(src, out):
    k = Kit(src, coat="leaf")
    # --- the sprite: Floette's, blue and red where it was teal and yellow ---
    k.add("chest", ell(Z(0, -0.002, 0.2), (0.027, 0.023, 0.024)), WHITE_, "body")
    k.add("dress", ell(Z(0, 0.0, 0.17), (0.029, 0.026, 0.032)), BLUE, "body")
    k.add("tail", tube([Z(0, 0.0, 0.152), Z(0.004, -0.006, 0.118), Z(0.01, -0.012, 0.09)], [0.022, 0.014, 0.0095]),
          BLUE, "legR")
    k.add("heartleaf", slab(fb.wing_outline(0.05, 0.024, notch=0.13), Z(0.012, -0.014, 0.036), (0, 0, 1.0),
                            (1.0, 0, 0), 0.012), BLUE_DARK, "legR", fuse=False, surface="leaf")
    k.add("armR", tube([Z(0.022, -0.002, 0.204), Z(0.048, -0.008, 0.21), HAND + (-0.006, 0.0, -0.002)],
                       [0.0095, 0.009, 0.0095]), WHITE_, "armR")
    k.add("handR", ell(HAND + (-0.002, 0.002, -0.002), (0.012, 0.011, 0.012)), WHITE_, "armR")
    k.add("armL", tube([Z(-0.022, -0.002, 0.204), Z(-0.03, -0.026, 0.192), Z(-0.022, -0.04, 0.186)],
                       [0.0095, 0.009, 0.0095]), WHITE_, "armL")
    k.add("handL", ell(Z(-0.02, -0.043, 0.185), (0.0115, 0.011, 0.011)), WHITE_, "armL")
    k.add("neck", ell(Z(0, -0.003, 0.214), (0.022, 0.02, 0.016)), WHITE_, "head")
    k.add("head", ell(HC, HR), WHITE_, "head")
    for sx in (1, -1):
        k.add("puff" + ("R" if sx > 0 else "L"), ell(Z(0.058 * sx, 0.004, 0.272), (0.019, 0.021, 0.022), sub=3), PUFF,
              "head")
    fb.wing(k, "ear", Z(0.054, 0.006, 0.27), (1.0, 0.12, -0.82), 0.12, 0.031, 0.012, WHITE_, "head", notch=0.13)
    strands(k, HC, HR, BLUE, "head")
    open_mouth(k, HC, HR, (0, -1, -0.5), (0.0135, 0.0095), WHITE_)
    # --- the red stem through the hand at the side, a point below it, up behind the head to the flower's back ---
    k.add("stem", outward(tube([Z(0.07, -0.01, 0.13), HAND, Z(0.082, 0.036, 0.31), FC - N * 0.015],
                               [0.0055, 0.0078, 0.0078, 0.0078])), STEM, "stem", fuse=False, surface="leaf")
    flower(k)
    k.build(voxel=0.0036, smooth=4, band=0.004, wband=0.03)

    def eyes(state):
        fb.lay_eyes(k, HC, HR, EYE_D, EYE_HALF, fb.black_eye(EYE_GREY), WHITE_, state)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    floetteeternal(*args())
