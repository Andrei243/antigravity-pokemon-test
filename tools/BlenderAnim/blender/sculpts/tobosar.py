# Tobosar sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py), grown from
# Tobel's script (tobel.py, imported: its palette, its drum's soft-edged cylinder, zigzag and hoop, its round eye):
#   blender --background --factory-startup --python sculpts/tobosar.py -- <the export's Tobosar.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10223-Tobosar.jpg) and brief (CP-dex-4b-towns-more.md,
# "223. Tobosar: a drummer"), Sound/Fighting: a stout, hugely muscled tan brute whose belly is a great folk drum, its
# cream skin facing forward in a brown hoop studded with tacks, its blue shell with Tobel's red zigzag showing at the
# sides and running on round the waist as a wrap, a fringe of red, blue and yellow ribbons hanging all round under it.
# Huge shoulders and arms ending in round mallet fists, a rope cuff at each wrist and three ribbons trailing from it.
# Thick bent legs in a wide stance, rope anklets, broad toed feet. A small scowling head sunk between the shoulders:
# heavy brows cutting the eyes on a slope to the nose (Tobel's round eye, white, a dark iris, a glint), a broad flat
# nose, a frowning underbite with two fangs pointing up at its corners, and knots of coiled rope for horns.
# Dropped: the drum's rings of sound (a drawn effect).
# Picture ratios (horns to feet, 790 px): shoulders' width / height 0.82 (built 0.8); head width / height 0.19 (0.21,
# a tenth larger); drum skin / height 0.37 (0.37); fist / height 0.19 (0.19); the whole width / height 1.13 (1.05,
# fists drawn in a little for the board).
#
# Skeleton: root, body (0, 0, 0.62), arms (+-0.36, 0, 0.86), head (0, -0.08, 0.96), legs (+-0.17, 0, 0.42). The trunk,
# the drum and the fringe on body, each arm with its fist, cuff and ribbons on its arm, the head and horns on head.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, lathe, sheet, hull, ring_band, srgb, inside, unit, tri, eye_look, polygon,
                       outward, args, sibling)

tb = sibling("tobel")

# --- colours: Tobel's drum and the drummer's own skin, sampled from the picture ----------------------------------------
BLUE, BLUE_DK, RED, SKIN, HOOP = tb.BLUE, tb.BLUE_DK, tb.RED, tb.SKIN, tb.HOOP
YELLOW = "#E8BC40"
HIDE, HIDE_DK, HIDE_LT = "#CDAC84", "#A8845C", "#DCC09C"
ROPE = "#9A7650"
HOOP_DK = "#8E6A44"
TACK = "#5A4632"
INK, FANG = "#2A1E18", "#F6F0DE"

# --- the frame --------------------------------------------------------------------------------------------------------
H = np.array([0.0, -0.13, 1.06])           # the head's middle, forward of its joint and sunk into the shoulders
HR = np.array([0.135, 0.12, 0.11])
DRUM_C = np.array([0.0, -0.275, 0.6])        # the drum: its axis along -Y, its skin facing forward
DRUM_R, DRUM_FRONT = 0.226, -0.355
RIBBONS = (RED, BLUE, YELLOW)


def on_head(x, z, c=H, r=HR):
    """The point on the head's front at x, z, and its outward normal."""
    t = 1 - ((x - c[0]) / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2
    y = c[1] - r[1] * math.sqrt(max(t, 0.02))
    p = np.array([x, y, z])
    return p, unit(*((p - c) / np.array(r) ** 2))


def turned(shape, c, d):
    """A shape made about the origin along z, turned so that z runs along d, set at c."""
    V, F = shape
    d = unit(*d)
    a = np.cross(d, (0, 0, 1.0))
    a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-6 else np.array([1.0, 0, 0])
    b = np.cross(d, a)
    return V @ np.stack([a, b, d]) + np.array(c), F


def ribbon(pts, width, thick=0.013, across=(0, 0, 1.0), taper=0.75):
    """A flat cloth ribbon down a path of points, its face across 'across' (roughly), a little narrower at its end."""
    pts = np.array(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    acr = np.array(across, float)
    def at(u, v):
        P = np.stack([np.interp(u, s, pts[:, i]) for i in range(3)], -1)
        T = np.stack([np.interp(np.clip(u + 0.02, 0, 1), s, pts[:, i]) - np.interp(np.clip(u - 0.02, 0, 1), s, pts[:, i])
                      for i in range(3)], -1)
        T /= np.linalg.norm(T, axis=-1, keepdims=True)
        A = acr - T * (T @ acr)[..., None]
        A /= np.linalg.norm(A, axis=-1, keepdims=True)
        w = width * (1 - (1 - taper) * u)
        return P + A * ((v - 0.5) * w)[..., None]
    return outward(sheet(at, 16, 3, thick))


def add_trunk(k):
    k.add("belly", ell((0, -0.02, 0.6), (0.37, 0.31, 0.3)), HIDE, "body")
    k.add("chest", ell((0, -0.04, 0.85), (0.36, 0.26, 0.17)), HIDE, "body")
    k.add("traps", ell((0, 0.03, 0.97), (0.3, 0.18, 0.11)), HIDE, "body")
    k.add("pec", ell((0.15, -0.2, 0.86), (0.17, 0.1, 0.11), rot=(0, 0, -8)), HIDE, "body", mirror=True)
    k.add("delt", ell((0.42, -0.02, 0.87), (0.16, 0.15, 0.15)), HIDE, "arm{s}", mirror=True)
    # the waist wrap the drum's shell runs on into, blue with Tobel's zigzag
    k.add("wrap", ell((0, 0.0, 0.455), (0.355, 0.3, 0.075), deform=tb.drum_shape(6)), BLUE, "body", surface="leather")
    k.paint(tb.zigzag_mask((0, 0.0), 0.36, 0.39, 0.52, 10, 0.022), RED, on=["wrap"])
    # a shade under the pecs for their mass
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.765) - 0.012, 0.012) * inside(P[:, 1] + 0.18, 0.02)
            * inside(np.abs(P[:, 0]) - 0.3, 0.02) * 0.5, HIDE_DK, on=["pec", "chest"])


def add_drum(k):
    """The drum on the belly: a blue shell with the zigzag (fused, so the paint holds), a cream skin and a tacked hoop."""
    k.add("drumshell", turned(ell((0, 0, 0), (DRUM_R, DRUM_R, 0.09), deform=tb.drum_shape(), sub=5),
                              DRUM_C, (0, -1, 0)), BLUE, "body", surface="leather")
    def zig(P):
        Q = P - DRUM_C
        th = np.arctan2(Q[:, 0], Q[:, 2])
        a = -Q[:, 1]                                       # along the axis, forward
        line = 0.052 + 0.026 * tri(th * 9 / (2 * math.pi) + 0.5)
        return (inside(np.abs(a - line) - 0.012, 0.003) * inside(np.hypot(Q[:, 0], Q[:, 2]) - DRUM_R - 0.02, 0.01)
                * inside(-np.hypot(Q[:, 0], Q[:, 2]) + DRUM_R - 0.03, 0.01))
    k.paint(zig, RED, on=["drumshell"])
    front = DRUM_C[1] - 0.09
    k.add("drumskin", lathe((0, front + 0.004, DRUM_C[2]), (0, -1, 0),
                            [(0, 0), (DRUM_R - 0.01, 0), (DRUM_R - 0.012, 0.008), (0.14, 0.014), (0, 0.017)], seg=72),
          SKIN, "body", fuse=False, surface="leather")
    k.add("drumhoop", lathe((0, front, DRUM_C[2]), (0, -1, 0),
                            [(DRUM_R - 0.018, -0.02), (DRUM_R + 0.016, -0.02), (DRUM_R + 0.02, -0.012),
                             (DRUM_R + 0.02, 0.012), (DRUM_R + 0.014, 0.02), (DRUM_R - 0.018, 0.02)], seg=80),
          HOOP_DK, "body", fuse=False, surface="shell")
    for i in range(14):
        a = 2 * math.pi * (i + 0.5) / 14
        p = (math.sin(a) * (DRUM_R + 0.002), front - 0.021, DRUM_C[2] + math.cos(a) * (DRUM_R + 0.002))
        k.add(f"tack{i}", outward(ell(p, (0.012, 0.008, 0.012), sub=2)), TACK, "body", fuse=False, surface="metal")
    # the drum's strap: from the hoop's top over the +X shoulder, across the back to the wrap at the -X hip (fused,
    # standing a little proud of the trunk, so the back carries the drum too)
    pts = [(0.1, -1, 0.82), (0.5, -1, 0.92), (0.8, -0.2, 0.99), (0.6, 0.8, 0.96), (0.25, 1, 0.84),
           (-0.3, 1, 0.68), (-0.8, 0.6, 0.53)]
    pts = [proud(x, y, z) for x, y, z in pts]
    k.add("strap", tube(pts, [0.027] * len(pts)), ROPE, "body", surface="cloth")
    # the back's groove down the spine and the shade under the shoulder blades
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.012, 0.012) * inside(np.abs(P[:, 2] - 0.8) - 0.17, 0.03)
            * inside(0.1 - P[:, 1], 0.02) * 0.55, HIDE_DK, on=["belly", "chest", "traps"])


TRUNK = [((0, -0.02, 0.6), (0.37, 0.31, 0.3)), ((0, -0.04, 0.85), (0.36, 0.26, 0.17)), ((0, 0.03, 0.97), (0.3, 0.18, 0.11)),
         ((0.42, -0.02, 0.87), (0.16, 0.15, 0.15)), ((-0.42, -0.02, 0.87), (0.16, 0.15, 0.15)),
         ((0.15, -0.2, 0.86), (0.17, 0.1, 0.11)), ((-0.15, -0.2, 0.86), (0.17, 0.1, 0.11))]


def proud(x, y, z, lift=0.014):
    """A point pushed out from the trunk's upright axis at its height until it stands just outside every trunk mass."""
    c = np.array([0, 0.0, z]); d = np.array([x, y, 0.0]); d /= np.linalg.norm(d)
    t = 0.0
    while t < 1.0:
        q = c + d * t
        if all((((q - np.array(m)) / np.array(r)) ** 2).sum() > 1 for m, r in TRUNK):
            break
        t += 0.002
    return c + d * (t + lift)


def add_fringe(k, n=24):
    """Ribbons of the three colours hanging all round under the wrap."""
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        rx, ry = 0.34, 0.29
        p0 = np.array([math.sin(a) * rx, -math.cos(a) * ry, 0.405])
        out = np.array([math.sin(a), -math.cos(a), 0]) * 0.03
        L = 0.13 + 0.025 * ((i * 7) % 3)
        k.add(f"fringe{i}", ribbon([p0, p0 + out * 0.5 + (0, 0, -L * 0.5), p0 + out + (0, 0, -L)], 0.04, 0.012,
                                    across=(math.cos(a), math.sin(a), 0)), RIBBONS[i % 3], "body", fuse=False,
              surface="cloth")


def add_arms(k):
    """Huge arms hanging forward and a little out, ending in round mallet fists, rope cuffs, three ribbons each."""
    for side, s in (("R", 1), ("L", -1)):
        q = np.array([s, 1, 1.0])
        sh, el, wr = np.array((0.43, -0.02, 0.84)) * q, np.array((0.51, -0.06, 0.64)) * q, np.array((0.5, -0.14, 0.5)) * q
        k.add(f"upper{side}", tube([sh, el], [0.12, 0.1]), HIDE, f"arm{side}")
        k.add(f"bicep{side}", ell((0.47 * s, -0.1, 0.74), (0.1, 0.1, 0.12)), HIDE, f"arm{side}")
        k.add(f"fore{side}", tube([el, wr], [0.1, 0.085]), HIDE, f"arm{side}")
        fist_c = np.array((0.5 * s, -0.2, 0.42))
        k.add(f"fist{side}", turned(ell((0, 0, 0), (0.118, 0.118, 0.1), deform=tb.drum_shape(4)), fist_c,
                                    (0.3 * s, -0.95, -0.25)), HIDE, f"arm{side}")
        cuff = np.array((0.5 * s, -0.16, 0.495))
        d = unit(0, 0.42, 1)
        k.add(f"cuffblue{side}", ring_band(cuff + d * 0.012, d, 0.086, 0.026, thick=0.012), BLUE, f"arm{side}",
              fuse=False, surface="cloth")
        k.add(f"cuffred{side}", ring_band(cuff - d * 0.017, d, 0.088, 0.024, thick=0.012), RED, f"arm{side}",
              fuse=False, surface="cloth")
        for j, col in enumerate(RIBBONS):
            r0 = cuff + np.array((0.07 * s, 0.02 + 0.025 * j, -0.03))
            pts = [r0, r0 + (0.03 * s, 0.03, -0.12), r0 + (0.05 * s, 0.06 + 0.02 * j, -0.26 + 0.03 * j),
                   r0 + (0.03 * s, 0.1 + 0.02 * j, -0.34 + 0.04 * j)]
            k.add(f"ribbon{j}{side}", ribbon(pts, 0.042, 0.012, across=(0, 1, 0.2)), col, f"arm{side}", fuse=False,
                  surface="cloth")


def add_legs(k):
    """Thick legs bent at the knee in a wide stance, rope anklets, broad feet with three toes."""
    for side, s in (("R", 1), ("L", -1)):
        q = np.array([s, 1, 1.0])
        hip, knee, ank = np.array((0.17, 0.0, 0.42)) * q, np.array((0.26, -0.07, 0.23)) * q, np.array((0.29, -0.02, 0.09)) * q
        k.add(f"thigh{side}", tube([hip, knee], [0.14, 0.115]), HIDE, f"leg{side}")
        k.add(f"shin{side}", tube([knee, ank], [0.11, 0.092]), HIDE, f"leg{side}")
        k.add(f"foot{side}", ell((0.3 * s, -0.08, 0.052), (0.115, 0.15, 0.05)), HIDE, f"leg{side}")
        for t in (-1, 0, 1):
            k.add(f"toe{t}{side}", ell(((0.3 + 0.055 * t) * s, -0.205 + 0.012 * abs(t), 0.032), (0.033, 0.04, 0.03)),
                  HIDE, f"leg{side}")
        k.add(f"anklet{side}", ring_band(ank + (0, -0.005, 0.03), unit(0.1 * s, -0.25, 1), 0.098, 0.04, thick=0.016),
              ROPE, f"leg{side}", fuse=False, surface="cloth")
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.035) - 0.002, 0.006) * inside(P[:, 1] + 0.19, 0.01) * 0.6, HIDE_DK,
            on=["toe"])


def add_head(k):
    k.add("head", ell(H, HR), HIDE, "head")
    k.add("jaw", ell(H + (0, -0.035, -0.07), (0.125, 0.1, 0.07)), HIDE, "head")
    k.add("browridge", ell(H + (0, -0.075, 0.035), (0.115, 0.05, 0.03)), HIDE, "head")
    k.add("nose", ell(H + (0, -0.118, -0.008), (0.048, 0.032, 0.03)), HIDE_LT, "head")
    # knots of coiled rope for horns, two each side, curling outward
    for s, side in ((1, "R"), (-1, "L")):
        for j, (x, z, out, up) in enumerate(((0.045, 1.135, 0.06, 0.05), (0.1, 1.11, 0.08, 0.03))):
            p0 = np.array([x * s, H[1] + 0.02, z])
            pts = [p0, p0 + (out * 0.4 * s, -0.005, up + 0.02), p0 + (out * s, 0.0, up + 0.03),
                   p0 + (out * 1.3 * s, 0.01, up), p0 + (out * 1.15 * s, 0.015, up - 0.025)]
            k.add(f"horn{j}{side}", outward(tube(pts, [0.026, 0.024, 0.022, 0.02, 0.018])), ROPE, "head", fuse=False,
                  surface="cloth")
            for t in (0.35, 0.7):
                c = p0 + (out * t * 1.1 * s, 0, up * min(1, t * 1.6) + 0.015)
                k.add(f"hornband{j}{t}{side}", outward(ell(c, (0.024, 0.026, 0.027), sub=2)), HIDE_DK, "head",
                      fuse=False, surface="cloth")
    # the fangs of the underbite, pointing up at the mouth's corners
    for s, side in ((1, "R"), (-1, "L")):
        b = H + (0.05 * s, -0.142, -0.068)
        k.add(f"fang{side}", hull([b + (-0.012, 0, 0), b + (0.012, 0, 0), b + (0, 0.012, 0), b + (0, -0.004, -0.002),
                                   b + (0.002 * s, -0.004, 0.032)]), FANG, "head", fuse=False, surface="shell")


# --- the face: patches on the fused head, laid before the body's build ----------------------------------------------
CH, CI = srgb(HIDE), srgb(INK)


def add_face(k):
    # the nostrils, under the nose's tip
    tip = H + np.array((0, -0.148, -0.018))
    for s in (1, -1):
        k.decal(tip + (0.019 * s, 0, 0), unit(0.35 * s, -1, -0.35), (0.01, 0.007), INK, eps=0.003, rings=6, segs=24)
    # the frown, its corners drawn down to the fangs
    def mouth(u, v):
        c = np.tile(CH, (len(u), 1))
        c[(np.abs(v - (0.35 - 0.8 * u * u)) < 0.26) & (np.abs(u) < 0.9)] = CI
        return c
    p, n = on_head(0.0, H[2] - 0.065, H + (0, -0.035, -0.005), (0.125, 0.1, 0.07))
    k.decal(H + (0, -0.153, -0.06), unit(0, -1, 0.05), (0.06, 0.022), mouth, eps=0.003, rings=12, segs=56)
    # heavy brows sloping down to the nose, over the eyes' cut
    for s in (1, -1):
        pts = [(-1, -0.25), (-0.6, 0.15), (0.2, 0.55), (1.0, 0.95), (1.0, 0.35), (0.2, -0.05), (-0.6, -0.45)]
        if s < 0:
            pts = [(-x, y) for x, y in pts][::-1]
        p, n = on_head(0.062 * s, H[2] + 0.04, H + (0, -0.075, 0.035), (0.115, 0.05, 0.03))
        k.decal(p, unit(n[0] * 0.8, n[1], n[2] + 0.2), (0.05, 0.026), INK, eps=0.003, outline=polygon(pts), rings=10,
                segs=48)


# the eye: Tobel's round eye, cut by the brow's line sloping down toward the nose (u outward, v up)
CUT = [(math.cos(t), max(-1.0, min(math.sin(t), 0.3 + 0.35 * math.cos(t)))) for t in np.linspace(0, 2 * math.pi, 41)[:-1]]
EYE_X, EYE_Z, EYE_HALF = 0.058, H[2] + 0.008, (0.034, 0.031)


def lay_eyes(k, state):
    look = eye_look(state, tb.round_eye(), CH, CI, line=0.17)
    p, n = on_head(EYE_X, EYE_Z)
    n = unit(n[0] * 1.1, n[1], n[2] + 0.05)
    k.decal(p, n, EYE_HALF, look, eps=0.0035, outline=polygon(CUT), rings=20, segs=56)
    q = np.array([-1, 1, 1.0])
    k.decal(p * q, n * q, EYE_HALF, lambda u, v: look(-u, v), eps=0.0035,
            outline=polygon([(-x, y) for x, y in CUT]), rings=20, segs=56)


def tobosar(src, dest):
    k = Kit(src, coat="fur")
    add_trunk(k)
    add_drum(k)
    add_fringe(k)
    add_arms(k)
    add_legs(k)
    add_head(k)
    add_face(k)
    k.build(voxel=0.0098, smooth=4, band=0.008, wband=0.07)
    tb.board(k.ob)
    k.eye_states(lambda s: lay_eyes(k, s))
    k.export(dest)


if __name__ == "__main__":
    tobosar(*args())
