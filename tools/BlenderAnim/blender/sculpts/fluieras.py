# Fluieras sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fluieras.py -- <the export's Fluieras.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10221-Fluieras.jpg) and brief (CP-dex-4b-towns-more.md,
# "221. Fluieras: a shepherd's flute"), Sound/Grass: a long pale wooden shepherd's flute standing upright, a little bent,
# that is the whole creature. Its top end is the face: two dark brown oval eyes, a leafy sprig over each for a brow,
# and puckered lips that are the flute's mouthpiece. A dark green felt hat with a dark band and a leaf in it sits tilted
# on its top. Down its front a column of five finger holes (the instrument, the part a player must see first) between
# two carved brown zigzag bands, one under the face and one near its open foot; a thumb hole on its back. Twig arms with
# three twig fingers and a few leaves, twig legs on small cream hooves.
# Dropped from the picture: the tune's green curling rings (a drawn effect), the waving raised arm (the rest pose holds
# both arms forward and down).
# Picture ratios (hat top to hooves, 800 px): flute width / height 0.16 (built 0.165, its top a tenth wider); hat brim /
# height 0.23 (0.25); eye height / height 0.05 (0.059); the flute's foot at 0.14 of the height (0.14).
#
# Skeleton: root, body (0, 0, 0.6), head (0, -0.02, 0.8), arms (+-0.08, -0.02, 0.62), legs (+-0.06, 0, 0.3). The flute
# below 0.8 on body, its top, the face and the hat on head.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, lathe, srgb, inside, unit, tri, eye_look, outward, args

# --- colours, sampled from the picture -------------------------------------------------------------------------------
WOOD, WOOD_DK, GRAIN = "#EADDBE", "#D2C09A", "#D9C8A2"
CARVE = "#946C48"
HOLE, HOLE_IN = "#5A4030", "#24180F"
TWIG, TWIG_DK = "#A08A62", "#7E6A48"
HOOF = "#E8DEC6"
LEAF, LEAF_DK = "#78A44C", "#557E36"
HAT, HAT_DK, BAND = "#3F6B3B", "#2F5330", "#24331F"
EYE, EYE_DK = "#4A3022", "#2A1A12"

# --- the frame --------------------------------------------------------------------------------------------------------
H = 1.16
# the flute's centre line, bent a little: (x, z) pairs
AXIS = np.array([(0.028, 0.16), (0.012, 0.36), (-0.012, 0.56), (0.0, 0.76), (0.014, 0.92), (0.018, 1.03)])
FOOT_Z, TOP_Z = 0.165, 1.03


def radius(z):
    """The flute's radius at a height: 0.091 below, its top a tenth wider for the face."""
    return 0.091 + 0.009 * np.clip((z - 0.7) / 0.2, 0, 1)


def ax(z):
    return np.interp(z, AXIS[:, 1], AXIS[:, 0])


def around(P):
    """Angle round the flute's axis (0 straight ahead, +toward +X) and the distance from it."""
    dx = P[:, 0] - ax(P[:, 2])
    return np.arctan2(dx, -P[:, 1]), np.hypot(dx, P[:, 1])


def on_flute(z, th, lift=0.0):
    """A point on the flute's surface at a height and angle, and its outward normal."""
    n = np.array([math.sin(th), -math.cos(th), 0.0])
    return np.array([float(ax(z)), 0.0, z]) + n * (float(radius(z)) + lift), n


def zigzag(k, zc, peaks=8, amp=0.019, half=0.031, w=0.006):
    """A carved band round the flute: a line above and below and a zigzag between them, all round."""
    def mask(P):
        th, d = around(P)
        z = P[:, 2]
        line = zc + amp * tri(th * peaks / (2 * math.pi))
        zz = inside(np.abs(z - line) - w, 0.0025)
        rims = inside(np.abs(np.abs(z - zc) - half) - w * 0.9, 0.0025)
        return np.maximum(zz, rims) * inside(np.abs(z - zc) - half - 0.012, 0.002) * inside(0.07 - d, 0.01)
    k.paint(mask, CARVE)


def leaf_slab(base, d, length, width, face_up=(0, 0, 1.0), thick=0.011):
    """A pointed leaf as a flat plate from its base along d, its face turned toward face_up."""
    d = unit(*d)
    up = np.array(face_up, float); up = up - d * (up @ d)
    ex = np.cross(up, d); ex /= np.linalg.norm(ex)
    t = np.linspace(0, 1, 9)
    w = width * np.sin(np.pi * t) ** 0.8 * (1 - 0.25 * t)
    outline = [(w[i], length * t[i]) for i in range(9)] + [(-w[i], length * t[i]) for i in range(7, 0, -1)]
    return slab(outline, base, ex, d, thick)


def twig(k, name, pts, r0, r1, bone, color=TWIG):
    k.add(name, tube(pts, np.linspace(r0, r1, len(pts))), color, bone, surface="leather")


def add_flute(k):
    zs = np.linspace(FOOT_Z, 0.82, 8)
    k.add("flute", tube([(ax(z), 0, z) for z in zs], [radius(z) for z in zs], seg=24), WOOD, "body")
    # ended under the crown: its rounded cap reaches up into the hat by its radius
    zs = np.linspace(0.76, TOP_Z - 0.065, 6)
    k.add("top", tube([(ax(z), 0, z) for z in zs], [radius(z) for z in zs], seg=24), WOOD, "head")
    # the mouthpiece's puckered lips, a little toward +X under the eyes
    k.add("lips", ell((0.03, -0.088, 0.852), (0.034, 0.03, 0.031)), WOOD_DK, "head")
    # the grain: a few long darker streaks
    for th0, z0, z1 in ((0.5, 0.2, 0.68), (-0.9, 0.3, 0.95), (1.6, 0.25, 0.9), (2.6, 0.2, 0.8), (-2.2, 0.35, 0.95),
                        (-0.35, 0.78, 0.98), (3.1, 0.3, 0.7)):
        k.paint(lambda P, th0=th0, z0=z0, z1=z1: inside(np.abs(around(P)[0] - th0 - 0.04 * np.sin(P[:, 2] * 30)) - 0.035, 0.02)
                * inside(np.abs(P[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2, 0.03) * 0.55, GRAIN, on=["flute", "top"])
    # the carved bands and the open foot's dark lip
    zigzag(k, 0.725)
    zigzag(k, 0.27, amp=0.015, half=0.024)
    k.paint(lambda P: inside(np.abs(P[:, 2] - (FOOT_Z + 0.03)) - 0.006, 0.0025) * inside(0.07 - around(P)[1], 0.01),
            CARVE, on=["flute"])


def add_holes(k):
    """Five finger holes down the front, and a thumb hole behind: dark ovals, a darker middle."""
    cd, ci = srgb(HOLE), srgb(HOLE_IN)
    def hole(u, v):
        c = np.tile(cd, (len(u), 1))
        c[u * u + v * v < 0.45] = ci
        return c
    for z in (0.625, 0.56, 0.495, 0.43, 0.365):
        p, n = on_flute(z, 0.06)
        k.decal(p, n, (0.019, 0.022), hole, eps=0.003, rings=8, segs=32, surface="shell")
    p, n = on_flute(0.56, math.pi)
    k.decal(p, n, (0.019, 0.022), hole, eps=0.003, rings=8, segs=32)
    # the mouthpiece's hole, on the front of the lips
    k.decal((0.032, -0.118, 0.852), unit(0.15, -1, 0.0), (0.014, 0.013), hole, eps=0.003, rings=8, segs=32)


def add_brows(k):
    """A sprig of leaves over each eye for a brow, leaning out and up."""
    for s in (1, -1):
        base = np.array([0.015 * s + 0.014, -0.083, 0.972])
        k.add(f"browtwig{'R' if s > 0 else 'L'}", outward(tube([base, base + (0.03 * s, -0.004, 0.01)], [0.008, 0.007])),
              TWIG, "head", fuse=False, surface="leather")
        for d, L, W in (((0.9 * s, -0.3, 0.4), 0.062, 0.021), ((0.3 * s, -0.4, 0.86), 0.048, 0.018)):
            k.add(f"brow{'R' if s > 0 else 'L'}{L}", leaf_slab(base + (0.012 * s, 0, 0.004), d, L, W, (0, -1, 0.3)),
                  LEAF, "head", fuse=False, surface="leaf")


def add_hat(k):
    """The tilted felt hat: a brim, a dented crown, a dark band and a leaf on its +X side."""
    tilt = unit(0.2, 0.05, 1)
    c = np.array([0.03, 0.002, TOP_Z - 0.006])
    k.add("brim", lathe(c, tilt, [(0, -0.004), (0.12, -0.006), (0.15, 0.002), (0.152, 0.014), (0.1, 0.02), (0, 0.024)],
                        seg=56), HAT, "head", fuse=False, surface="cloth")
    k.add("crown", lathe(c, tilt, [(0, 0.01), (0.088, 0.012), (0.09, 0.05), (0.08, 0.098), (0.05, 0.112), (0.02, 0.1),
                                   (0, 0.104)], seg=48), HAT_DK, "head", fuse=False, surface="cloth")
    k.add("band", lathe(c, tilt, [(0, 0.012), (0.093, 0.013), (0.094, 0.036), (0, 0.037)], seg=48), BAND, "head",
          fuse=False, surface="cloth")
    at = c + tilt * 0.03 + np.array([0.09, -0.02, 0.0])
    for d, L in (((0.5, -0.5, 0.75), 0.06), ((0.9, 0.2, 0.5), 0.05)):
        k.add(f"hatleaf{L}", leaf_slab(at, d, L, 0.02, (0.6, -0.8, 0.2)), LEAF, "head", fuse=False, surface="leaf")


def add_arms(k):
    """Twig arms held forward and down, three twig fingers spread, a leaf at the elbow and the hand."""
    for s, side in ((1, "R"), (-1, "L")):
        q = np.array([s, 1, 1.0])
        sh, el, wr = np.array((0.06, -0.02, 0.625)), np.array((0.15, -0.065, 0.56)), np.array((0.175, -0.13, 0.47))
        twig(k, f"arm{side}", [sh * q, el * q, wr * q], 0.022, 0.018, f"arm{side}")
        for i, d in enumerate(((0.05, -0.035, -0.04), (0.01, -0.055, -0.045), (-0.03, -0.035, -0.045))):
            twig(k, f"finger{i}{side}", [wr * q, (wr + np.array(d)) * q], 0.0165, 0.0145, f"arm{side}")
        k.add(f"elbowleaf{side}", leaf_slab(el * q + (0, -0.01, 0.012), (0.55 * s, -0.5, 0.65), 0.05, 0.018, (0, -1, 0.3)),
              LEAF, f"arm{side}", fuse=False, surface="leaf")
        k.add(f"handleaf{side}", leaf_slab((wr + (0.045, -0.03, -0.035)) * q, (0.7 * s, -0.4, -0.2), 0.045, 0.017,
                                           (0, -0.4, 1)), LEAF_DK, f"arm{side}", fuse=False, surface="leaf")


def add_legs(k):
    """Twig legs out of the flute's foot, knees a little bent, on small cloven cream hooves."""
    for s, side in ((1, "R"), (-1, "L")):
        q = np.array([s, 1, 1.0])
        top, knee, ank = np.array((0.045, 0.0, 0.25)), np.array((0.08, -0.03, 0.115)), np.array((0.07, -0.005, 0.042))
        twig(k, f"leg{side}", [top * q, knee * q, ank * q], 0.029, 0.023, f"leg{side}")
        for t in (1, -1):
            k.add(f"hoof{t}{side}", ell((0.07 * s + 0.014 * t, -0.03, 0.022), (0.02, 0.032, 0.023)), HOOF, f"leg{side}",
                  surface="shell")
    k.paint(lambda P: inside(P[:, 2] - 0.035, 0.003) * inside(0.12 - np.abs(P[:, 0]), 0.01), HOOF, on=["hoof", "leg"])


def round_eye():
    ce, cd = srgb(EYE), srgb(EYE_DK)
    def look(u, v):
        c = np.tile(ce, (len(u), 1))
        c[(u * u + (v + 0.1) ** 2) < 0.3] = cd
        c[((u - 0.18) / 0.26) ** 2 + ((v - 0.35) / 0.24) ** 2 < 1] = (1, 1, 1)
        return c
    return look


def lay_eyes(k, state):
    look = eye_look(state, round_eye(), srgb(WOOD), srgb(EYE_DK), line=0.17)
    for s in (1, -1):
        th = 0.5 * s + 0.12
        p, n = on_flute(0.928, th)
        n = unit(n[0], n[1], 0.06)
        f = look if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(look)
        k.decal(p, n, (0.027, 0.034), f, eps=0.003, rings=20, segs=56)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f (%.2f, %.2f)"
          % (0.853 * w + 0.522 * l, np.ptp(proj), sq, (0.853 * w + 0.522 * l) / sq, np.ptp(proj) / sq))


def fluieras(src, dest):
    k = Kit(src, coat="shell")
    add_flute(k)
    add_holes(k)
    add_legs(k)
    add_arms(k)
    add_brows(k)
    add_hat(k)
    k.build(voxel=0.0058, smooth=4, band=0.006, wband=0.05)
    board(k.ob)
    k.eye_states(lambda s: lay_eyes(k, s))
    k.export(dest)


if __name__ == "__main__":
    fluieras(*args())
