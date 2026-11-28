# Mascuta sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mascuta.py -- <the export's Mascuta.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10228-Mascuta.jpg) and brief (CP-dex-4b-towns-more.md,
# "228. Mascuta: a little mask"): a little carved wooden mask walking on two peg legs. The mask is a thick oval puck of
# brown wood, taller than wide, its front painted red with bold white bands: a ridge down the nose that forks up into
# the forehead, a white ring round each eyehole, two stripes down each cheek and an arch under the chin, a dark
# outline round the painted face and a few chips where the wood shows through. Two big eyeholes, dark with the
# wood's wall showing at their lower edge and a tiny glint in each; a small white nose; a dark slit of a mouth. Two
# short wooden pegs stand up and out from its crown (its "small horns", cut flat and pale at their ends), and a
# cloud of cream wool covers its crown and the top of its back, in scalloped locks. Its back is bare wood with the
# grain round a knot. Two stubby wooden legs, a thick upper part stepping down to a narrow peg.
# The first of its line (Mascuta, Mascaron): the mask's puck, paint, eyeholes and mouth are functions Mascaron takes
# through sibling("mascuta").
#
# Skeleton: root, body (0, 0, 0.36), legL (-0.08, 0.02, 0.16), legR (0.08, 0.02, 0.16). The mask, pegs and wool on
# body; each leg on its own bone.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, eye_look, args, lathe, polygon

# --- the line's palette -----------------------------------------------------------------------------------------------
WOOD, WOOD_DK, WOOD_LT = "#9A6A42", "#6A4426", "#C8A06C"
RED, WHITE, OUTLINE = "#C64A3A", "#F2EADA", "#4A2E1E"
HOLE, HOLE_RIM, GLINT = "#1A110C", "#7A4E30", "#FFFFFF"
WOOL, WOOL_SH = "#F1E9D6", "#D2C3A6"
MOUTH = "#2A1A12"

# --- the frame --------------------------------------------------------------------------------------------------------
P_EXP = 3.0
MASK = dict(c=(0, 0.0, 0.335), r=(0.168, 0.075, 0.232))
# The face's features in the mask's own (u, w): u across the half-width, w up the half-height
FACE = dict(eye_u=0.47, eye_w=0.12, eye_r=(0.30, 0.27), nose_w=-0.33, mouth_w=-0.56, bold=1.0)
EYE_HALF = (0.05, 0.062)
MOUTH_HALF = (0.042, 0.013)


def puck(p=P_EXP):
    """A deform making the unit sphere a thick oval puck: its face to -Y and its back nearly flat."""
    def f(V):
        rho = np.sqrt(V[:, 0] ** 2 + V[:, 2] ** 2); y = np.abs(V[:, 1])
        t = (rho ** p + y ** p) ** (-1 / p)
        return V * t[:, None]
    return f


def front_y(mask, x, z, p=P_EXP):
    """The mask's front at (x, z): where a patch's centre lies on it."""
    c, r = mask["c"], mask["r"]
    rho = min(math.hypot(x / r[0], (z - c[2]) / r[2]), 0.999)
    return c[1] - r[1] * (1 - rho ** p) ** (1 / p)


def uw(P, mask):
    c, r = mask["c"], mask["r"]
    return (P[:, 0] - c[0]) / r[0], (P[:, 2] - c[2]) / r[2]


def seg(u, w, a, b):
    """Distance in (u, w) from a segment a..b."""
    a, b = np.array(a, float), np.array(b, float)
    e = b - a
    t = np.clip(((u - a[0]) * e[0] + (w - a[1]) * e[1]) / (e @ e), 0, 1)
    return np.hypot(u - (a[0] + t * e[0]), w - (a[1] + t * e[1]))


def paint_face(k, mask, face, on, edge=0.004):
    """The mask's painted face: red with bold white bands, a dark outline, a few chips of bare wood."""
    c, r = mask["c"], mask["r"]
    b = face["bold"]
    sc = r[0]          # a stripe's width in metres is its share of u times the half-width
    def rr(P):
        u, w = uw(P, mask); return np.hypot(u, w)
    front = lambda P: inside(P[:, 1] - c[1], 0.004)
    face_m = lambda P: front(P) * inside(rr(P) - 0.92, edge / sc)
    k.paint(lambda P: front(P) * inside(rr(P) - 0.965, edge / sc), OUTLINE, on=on)
    k.paint(face_m, RED, on=on)
    eu, ew, er = face["eye_u"], face["eye_w"], face["eye_r"]
    def white(P):
        u, w = uw(P, mask)
        m = np.zeros(len(P))
        for s in (1, -1):
            e = np.hypot((u - s * (eu + 0.03)) / er[0], (w - (ew - 0.04)) / er[1])
            m = np.maximum(m, inside(e - 1.32, 0.05))                                   # the ring round each hole
            m = np.maximum(m, inside(seg(u, w, (s * 0.12, 0.2), (s * 0.48, 0.86)) - 0.065 * b, 0.025))   # the fork
            m = np.maximum(m, inside(seg(u, w, (s * 0.5, -0.3), (s * 0.3, -0.72)) - 0.06 * b, 0.025))    # cheek stripes
            m = np.maximum(m, inside(seg(u, w, (s * 0.84, -0.18), (s * 0.66, -0.62)) - 0.06 * b, 0.025))
        m = np.maximum(m, inside(np.abs(u) - 0.075 * b, 0.025) * inside(w - 0.95, 0.03) * inside(face["nose_w"] - 0.05 - w, 0.03))
        ring = np.abs(np.hypot(u / 0.9, (w - face["mouth_w"] + 0.42) / 0.9 * 1.4) - 0.36)
        m = np.maximum(m, inside(ring - 0.055 * b, 0.025) * inside(w - (face["mouth_w"] - 0.08), 0.02))   # chin arch
        return m * face_m(P)
    k.paint(white, WHITE, on=on)
    for (cu, cw, cr) in ((0.32, 0.58, 0.04), (-0.6, -0.42, 0.035), (0.58, -0.68, 0.035), (-0.2, 0.72, 0.03)):
        k.paint(lambda P, cu=cu, cw=cw, cr=cr: face_m(P) * inside(np.hypot(*(np.array(uw(P, mask)) - np.array([[cu], [cw]]))) - cr, 0.01),
                WOOD, on=on)


def grain(k, centre, radii, on, col=WOOD_DK, width=0.0045, normal_y=1):
    """Rings of grain round a knot on the mask's back."""
    centre = np.array(centre, float)
    def m(P):
        d = np.hypot(P[:, 0] - centre[0], (P[:, 2] - centre[2]) * 0.8)
        g = np.zeros(len(P))
        for r in radii:
            g = np.maximum(g, inside(np.abs(d - r) - width, 0.002))
        return g * inside(centre[1] - P[:, 1], 0.004) * inside(d - radii[-1] - 0.01, 0.004)
    k.paint(m, col, on=on)


def hole_look(glint=True):
    """An eyehole: dark, its wooden wall showing at its lower edge, a tiny glint."""
    ch, cr, cg = srgb(HOLE), srgb(HOLE_RIM), srgb(GLINT)
    def look(u, v):
        c = np.tile(cr, (len(u), 1))
        c[u * u + (v - 0.1) ** 2 < 0.74] = ch
        if glint:
            c[((u - 0.2) / 0.16) ** 2 + ((v - 0.32) / 0.16) ** 2 < 1] = cg
        return c
    return look


def eyeholes(k, mask, face, half, glint=True, normal_out=0.14):
    """The eyeholes in the five states: open is the dark hole; the others close it in white, the ring's colour."""
    c, r = mask["c"], mask["r"]
    look = hole_look(glint)
    def lay(state):
        for s in (1, -1):
            x, z = s * face["eye_u"] * r[0], c[2] + face["eye_w"] * r[2]
            f = eye_look(state, look, srgb(WHITE), srgb(HOLE), line=0.2)
            lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal((x, front_y(mask, x, z), z), unit(s * normal_out, -1, 0.03), half, lk, eps=0.0025, rings=20, segs=56)
    return lay


def mouth(k, mask, face, half):
    c, r = mask["c"], mask["r"]
    z = c[2] + face["mouth_w"] * r[2]
    k.decal((0, front_y(mask, 0, z), z), (0, -1, 0.05), half, MOUTH,
            outline=polygon([(1, 0), (0.55, 1), (-0.55, 1), (-1, 0), (-0.55, -1), (0.55, -1)]),
            eps=0.0025, rings=12, segs=60)


def nose(k, mask, face, size, bone):
    c, r = mask["c"], mask["r"]
    z = c[2] + face["nose_w"] * r[2]
    y = front_y(mask, 0, z)
    k.add("nose", ell((0, y + size[1] * 0.25, z + size[2] * 0.3), size),
          WHITE, bone, surface="shell")


def lock(k, name, root, d, length, r0, r1, col, bone, droop=0.3, surface="fur"):
    """A lock of wool or fleece: a fused tapering tube out along d, its tip drooping."""
    root = np.array(root, float); d = unit(*d)
    mid = root + d * length * 0.5 + np.array([0, 0, -droop * length * 0.15])
    tip = root + d * length + np.array([0, 0, -droop * length * 0.5])
    k.add(name, tube([root, mid, tip], [r0, (r0 + r1) * 0.55, r1]), col, bone, surface=surface)


def peg(k, name, root, d, length, radius, bone):
    """A short wooden peg cut flat: a loose turned piece and a pale disc on its end."""
    d = unit(*d)
    k.add(name, lathe(root, d, [(0, 0), (radius, 0), (radius * 1.05, length * 0.75), (radius * 0.95, length), (0, length)],
                      seg=18), WOOD, bone, fuse=False, surface="shell")
    k.add(name + "cut", lathe(np.array(root) + d * length, d, [(0, -0.001), (radius * 0.82, -0.001), (radius * 0.82, 0.003),
                                                                (0, 0.003)], seg=18), WOOD_LT, bone, fuse=False, surface="shell")


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f"
          % (0.853 * w + 0.522 * l, np.ptp(proj), 1.3 * max(h, 0.85 * max(w, l))))


def mascuta(src, dest):
    k = Kit(src, coat="shell")
    c, r = MASK["c"], MASK["r"]

    # The mask: a thick wooden puck, its front painted, its back bare with the grain
    k.add("mask", ell(c, r, deform=puck(), sub=5), WOOD, "body", surface="shell")
    nose(k, MASK, FACE, (0.024, 0.02, 0.036), "body")

    # The wool over its crown and the top of its back, in scalloped locks
    W = np.array([0, 0.055, 0.465])
    k.add("wool", ell(W, (0.175, 0.105, 0.125)), WOOL, "body", surface="fur")
    k.add("woolback", ell((0, 0.085, 0.36), (0.14, 0.06, 0.15)), WOOL, "body", surface="fur")
    n = 0
    for i in range(13):
        th = math.radians(-112 + 224 * i / 12)
        d = (math.sin(th), 0.25 + 0.35 * (i % 2), math.cos(th))
        dd = unit(*d)
        lock(k, f"woollock{n}", W + dd * 0.095, d, 0.06 + 0.012 * (i % 3), 0.056, 0.036, WOOL, "body", droop=0.5); n += 1
    for i in range(6):
        th = math.radians(-75 + 30 * i)
        root = (math.sin(th) * 0.11, 0.11, 0.34 + 0.05 * (i % 2))
        lock(k, f"woollock{n}", root, (math.sin(th) * 0.5, 0.6, -0.6), 0.06, 0.045, 0.03, WOOL, "body", droop=0.4); n += 1

    # The legs: a thick upper part stepping down to a narrow peg, the peg darker, its foot cut pale
    for s, bone in ((1, "legR"), (-1, "legL")):
        k.add(f"leg{bone}", tube([(s * 0.082, 0.012, 0.18), (s * 0.092, 0.012, 0.1), (s * 0.098, 0.012, 0.058)],
                                 [0.037, 0.034, 0.031]), WOOD, bone, surface="shell")
        k.add(f"peg{bone}", tube([(s * 0.098, 0.012, 0.06), (s * 0.101, 0.012, 0.035), (s * 0.102, 0.012, 0.02)],
                                 [0.02, 0.019, 0.018]), WOOD_DK, bone, surface="shell")

    # The pegs on its crown
    for s in (1, -1):
        peg(k, f"horn{'R' if s > 0 else 'L'}", (s * 0.112, -0.005, 0.47), (s * 0.55, -0.12, 0.83), 0.09, 0.027, "body")

    paint_face(k, MASK, FACE, on=["mask", "nose"])
    k.paint(lambda P: inside(P[:, 2] - 0.38, 0.06), WOOL_SH, on=["wool", "woollock"])
    grain(k, (0.04, 0.05, 0.2), (0.022, 0.044, 0.068), on=["mask"])
    k.paint(lambda P: inside(P[:, 2] - 0.026, 0.004), WOOD_LT, on=["peg"])
    mouth(k, MASK, FACE, MOUTH_HALF)

    k.build(voxel=0.0042, smooth=3, band=0.006, wband=0.035)
    board(k.ob)
    k.eye_states(eyeholes(k, MASK, FACE, EYE_HALF))
    k.export(dest)


if __name__ == "__main__":
    mascuta(*args())
