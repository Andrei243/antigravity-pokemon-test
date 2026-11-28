# Pricolel (Carpathia No. 10234) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/pricolel.py -- <the export's Pricolel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10234-Pricolel.jpg) and its brief (CP-dex-4b-towns-more.md,
# 234): a scruffy black pup, its fur matted into ragged locks over the neck, the shoulders, the back and the chest; a
# big head with a short charcoal-grey muzzle, a black nose, grey cheeks and a grey beard of tufts; glowing yellow eyes
# under a black brow scowling down toward the nose; ragged ears with mauve linings, one standing, one flopped over at
# its torn tip; the chest charcoal grey; the legs black above and charcoal grey below a ragged line; oversized grey
# paws with pale claws; a low feathery black tail. The mist at its feet is a drawn effect, left out.
#
# Written to be grown from (pricolici.py imports it with sibling("pricolel")): the colours, the locks, the ears, the
# eyes and the tail are the functions and constants below; the calls that build Pricolel are under __main__.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, hull, outward, srgb, inside, smoothstep, tri, unit, eye_look, polygon,
                       args)

BLACK, CHAR, GREYP = "#26262B", "#55555D", "#6E6E77"     # the coat, the charcoal of the legs and face, the pale tufts
LINING, NOSE, CLAW = "#5C4855", "#121216", "#A4A4AC"
YELLOW, GLINT, INK, MOUTH = "#F4E636", "#FFFBC8", "#0C0C10", "#141418"
LINE = "#8A8A92"                                         # the shut eye's line, light on the black


# --- shared by the line ----------------------------------------------------------------------------------------------
def on_ell(c, r, d):
    """The point of an ellipsoid's surface along a direction from its middle."""
    d = unit(*d)
    return np.array(c, float) + d / np.linalg.norm(d / np.array(r, float))


def spike(base, d, length, w, t, side=None):
    """A solid tapering lock (a tuft of fur, a claw, a fang): a flat-faced hull, w wide and t thick at its root."""
    base = np.array(base, float)
    d = unit(*d)
    if side is None:
        side = np.cross(d, (0, 0, 1.0))
        if np.linalg.norm(side) < 1e-3:
            side = np.array([1.0, 0, 0])
    side = np.array(side, float); side = side - d * (side @ d); side /= np.linalg.norm(side)
    face = np.cross(d, side)
    pts = [base + side * w, base - side * w, base + face * t, base - face * t,
           base + d * length * 0.45 + side * w * 0.62, base + d * length * 0.45 - side * w * 0.62,
           base + d * length]
    return hull(pts)


def nearest(P, pts, n=40):
    """For points P, how far along a polyline (0 to 1) the nearest point of it lies, and that point."""
    pts = np.array(pts, float)
    seg = np.vstack([pts[i] + (pts[i + 1] - pts[i]) * t for i in range(len(pts) - 1)
                     for t in np.linspace(0, 1, n, endpoint=False)] + [pts[-1:]])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(seg, axis=0), axis=1))])
    best = np.zeros(len(P), int); dist = np.full(len(P), 9.0)
    for i in range(len(seg)):
        d = np.linalg.norm(P - seg[i], axis=1)
        m = d < dist
        dist[m] = d[m]; best[m] = i
    return L[best] / L[-1], seg[best]


def ear(k, name, pts, root_r, back, outer, lining, bone, lining_w=0.6):
    """A ragged ear on one side, fused: a blade through pts flat across back (its back face's normal), the outer
    colour; a mauve lining painted on its front face. pts may bend (a flopped ear)."""
    pts = [np.array(p, float) for p in pts]
    n = len(pts)
    radii = [root_r * (1 - 0.88 * i / (n - 1)) ** 0.8 for i in range(n)]
    k.add(name, blade(pts, radii, back, 0.36), outer, bone)
    f = unit(*back)

    def lin(P):
        t, q = nearest(P, pts)
        off = P - q
        nrm = off @ f
        across = np.linalg.norm(off - np.outer(nrm, f), axis=1)
        w = root_r * lining_w * (1 - np.clip(t / 0.9, 0, 1)) ** 0.7
        near = np.linalg.norm(P - pts[0], axis=1) < np.linalg.norm(pts[-1] - pts[0]) * 1.3 + root_r
        return inside(across - w, 0.0025) * (nrm < -0.001) * (t > 0.08) * near
    k.paint(lin, lining, on=[name])


def locks(k, name, spec, colour, bone, w, t, mirror=False):
    """Locks of fur: (base, direction, length) each, loose hulls standing out of the body so their tips lift clear."""
    for i, (b, d, ln) in enumerate(spec):
        # broad at the root and short: a matted tuft, never a spine
        k.add(f"{name}{i}", spike(b, d, ln * 0.85, w * 1.35, t * 1.25), colour, bone, fuse=False, mirror=mirror,
              surface="fur")


def clipped(top, n=96):
    """The unit circle cut off above v = top(u): an eye's outline under a brow."""
    pts = []
    for th in np.linspace(0, 2 * math.pi, n, endpoint=False):
        du, dv = math.cos(th), math.sin(th)
        t = 1.0
        if dv > top(du):
            lo, hi = 0.0, 1.0
            for _ in range(40):
                t = (lo + hi) / 2
                if t * dv > top(t * du):
                    hi = t
                else:
                    lo = t
            t = lo
        pts.append((t * math.cos(th), t * math.sin(th)))
    return pts


def eye_open(colour, glint, top, rim=0.84):
    """A glowing eye with no pupil: the colour, paler toward its middle and paler still in a glint up and out, a dark
    rim, the brow's dark edge on top."""
    Cc, G, K = srgb(colour), srgb(glint), srgb(INK)

    def look(u, v):
        r = np.hypot(u, v)
        c = Cc[None] * (1 - 0.35 * np.clip(1 - r / 0.5, 0, 1))[:, None] + G[None] * (0.35 * np.clip(1 - r / 0.5, 0, 1))[:, None]
        c[((u - 0.18) / 0.22) ** 2 + ((v - 0.12) / 0.2) ** 2 < 1] = G
        c[r > rim] = K
        c[v > top(u) - 0.12] = K
        return c
    return look


def lay_eyes(k, state, E, n, half, look, outline, lid, line_col, up=(0, 0, 1), eps=0.0032):
    """Both eyes laid by hand, a side each, u outward on both, the open and fierce eyes cut by the brow."""
    f = eye_look(state, look, srgb(lid), srgb(line_col), line=0.16)
    for side in (1, -1):
        m = np.array([side, 1, 1.0])
        out_ = polygon([(side * a, b) for a, b in outline]) if state in ("Open", "Fierce") else None
        col = f if side == 1 else (lambda a, b, g=f: g(-a, b))
        k.decal(np.array(E) * m, np.array(n) * m, half, col, up=np.array(up, float) * m, eps=eps, outline=out_,
                rings=20, segs=56)


def ragged(P, z0, amp, freq):
    """1 below a ragged line round a limb: the charcoal stocking's edge."""
    ang = np.arctan2(P[:, 1], P[:, 0])
    return inside(P[:, 2] - (z0 + amp * tri(ang * freq / (2 * math.pi) + P[:, 0] * 7)), 0.003)


# --- Pricolel ---------------------------------------------------------------------------------------------------------
# joints: body (0, 0, 0.3), head (0, -0.15, 0.38), ears (+-0.05, -0.19, 0.49), legs (+-0.075, -0.13, 0.27),
# hinds (+-0.075, 0.15, 0.27), tail (0, 0.19, 0.33)
LX = 0.077
FY, HY = -0.13, 0.15
BZ = 0.275
HC = np.array([0.0, -0.215, 0.43])
HR = np.array([0.107, 0.1, 0.096])
BROW = (0.16, 0.48)             # a scowl: the eye's top runs down toward the nose


def eye_top(u):
    return BROW[0] + BROW[1] * u


def pricolel(src, out_path):
    k = Kit(src, coat="fur")

    # --- a short deep trunk, the belly low; shoulders and thighs fused over the legs ---------------------------
    k.add("chest", ell((0, -0.085, BZ + 0.02), (0.09, 0.085, 0.1)), BLACK, "body")
    k.add("middle", ell((0, 0.02, BZ), (0.082, 0.13, 0.092)), BLACK, "body")
    k.add("belly", ell((0, 0.0, 0.215), (0.066, 0.11, 0.058)), BLACK, "body")
    k.add("rump", ell((0, 0.125, BZ + 0.008), (0.086, 0.08, 0.09)), BLACK, "body")
    k.add("neck", tube([(0, -0.1, 0.33), (0, -0.15, 0.38), (0, -0.18, 0.41)], [0.072, 0.068, 0.064]), BLACK, "head")

    k.add("shoulder", ell((LX - 0.006, FY + 0.008, 0.215), (0.05, 0.06, 0.082)), BLACK, "leg{s}", mirror=True)
    k.add("leg", tube([(LX, FY, 0.2), (LX + 0.004, FY - 0.004, 0.11), (LX + 0.006, FY - 0.008, 0.042)],
                      [0.042, 0.037, 0.035]), BLACK, "leg{s}", mirror=True)
    k.add("paw", ell((LX + 0.007, FY - 0.03, 0.027), (0.048, 0.06, 0.029)), CHAR, "leg{s}", mirror=True)
    k.add("thigh", ell((LX - 0.004, HY + 0.004, 0.225), (0.058, 0.076, 0.088)), BLACK, "hind{s}", mirror=True)
    k.add("hind", tube([(LX, HY + 0.012, 0.19), (LX + 0.004, HY + 0.026, 0.11), (LX + 0.006, HY + 0.008, 0.042)],
                       [0.043, 0.037, 0.035]), BLACK, "hind{s}", mirror=True)
    k.add("hpaw", ell((LX + 0.007, HY - 0.018, 0.027), (0.048, 0.058, 0.029)), CHAR, "hind{s}", mirror=True)
    # the charcoal stockings below a ragged line
    k.paint(lambda P: ragged(P - np.array([0, FY, 0]), 0.12, 0.018, 7) * (P[:, 1] < -0.03), CHAR,
            on=["leg", "paw", "shoulder"])
    k.paint(lambda P: ragged(P - np.array([0, HY, 0]), 0.105, 0.018, 7) * (P[:, 1] > 0.03), CHAR,
            on=["hind", "hpaw", "thigh"])
    # pale claws, three a paw
    for bone, y in (("leg{s}", FY - 0.03), ("hind{s}", HY - 0.018)):
        for i, dx in enumerate((-0.024, 0.0, 0.024)):
            a = np.array([LX + 0.007 + dx, y - 0.052, 0.018])
            k.add(f"claw{bone[:4]}{i}", spike(a + (0, 0.014, 0), (dx * 2, -1, -0.5), 0.03, 0.01, 0.008), CLAW, bone,
                  fuse=False, mirror=True, surface="shell")

    # --- the big head: a short charcoal muzzle, grey cheeks, a black nose -------------------------------------
    k.add("head", ell(HC, HR), BLACK, "head")
    k.add("cheek", ell(HC + (0.05, -0.04, -0.035), (0.048, 0.05, 0.045)), CHAR, "head", mirror=True)
    k.add("muzzle", ell(HC + (0, -0.088, -0.03), (0.048, 0.064, 0.042), rot=(6, 0, 0)), CHAR, "head")
    k.add("chin", ell(HC + (0, -0.07, -0.066), (0.04, 0.05, 0.026)), CHAR, "head")
    k.add("nose", outward(ell(HC + (0, -0.152, -0.016), (0.023, 0.016, 0.018))), NOSE, "head", fuse=False,
          surface="skin")
    # the black brow and crown down to the eyes, the grey below
    def brow(P):
        d = (P - HC) / HR
        crown = inside(-(d[:, 2] - (0.12 + 0.25 * np.clip(np.abs(d[:, 0]) - 0.15, 0, None))), 0.05)
        return crown * inside(np.linalg.norm(d, axis=1) - 1.25, 0.05) * (d[:, 1] > -1.5)
    k.paint(brow, BLACK, on=["head", "cheek", "muzzle"])
    # the mouth: a dark line under the muzzle's front, drawn back to the cheeks
    CM, CC = srgb(MOUTH), srgb(CHAR)
    def mouth(u, v):
        c = np.tile(CC, (len(u), 1))
        c[np.abs(v + 0.3 * u * u) < 0.22] = CM
        return c
    k.decal(HC + (0, -0.135, -0.05), unit(0, -1, -0.35), (0.04, 0.014), mouth, eps=0.0025, rings=10, segs=48)

    # --- the chest charcoal, a ragged edge ----------------------------------------------------------------------
    k.paint(lambda P: inside(P[:, 1] - (-0.1 + 0.012 * tri(P[:, 2] * 28)), 0.003) * inside(np.abs(P[:, 0]) - 0.06, 0.006)
            * (P[:, 2] > 0.16) * (P[:, 2] < 0.36), CHAR, on=["chest", "neck", "belly"])

    # --- the ears: the left standing, ragged; the right flopped over at its tip --------------------------------
    ear(k, "earL", [(-0.05, -0.2, 0.495), (-0.072, -0.19, 0.56), (-0.096, -0.178, 0.635)], 0.046, unit(-0.35, 1, 0.2),
        BLACK, LINING, "earL")
    ear(k, "earR", [(0.05, -0.2, 0.495), (0.088, -0.195, 0.552), (0.132, -0.19, 0.575), (0.168, -0.2, 0.545)], 0.045,
        unit(0.25, 1, 0.45), BLACK, LINING, "earR")
    # the torn edges: a notch out of the flopped ear's tip, a nick in the standing ear's outer edge
    k.add("tear", ell((0.152, -0.2, 0.556), (0.012, 0.03, 0.014)), BLACK, "earR", carve=True)
    k.add("nick", ell((-0.098, -0.19, 0.592), (0.012, 0.03, 0.011)), BLACK, "earL", carve=True)

    # --- matted locks: over the crown, the cheeks, the neck's ruff, the back, the chest and the elbows --------
    locks(k, "crown", [((0.0, -0.2, 0.505), (0.1, -0.6, 0.75), 0.05), ((0.025, -0.17, 0.51), (0.3, 0.2, 1), 0.045),
                       ((-0.03, -0.16, 0.505), (-0.4, 0.3, 1), 0.042)], BLACK, "head", 0.022, 0.013)
    locks(k, "beard", [((0.075, -0.26, 0.37), (0.6, -0.2, -0.75), 0.045), ((0.09, -0.21, 0.385), (0.85, 0.1, -0.5), 0.05),
                       ((0.035, -0.29, 0.355), (0.25, -0.4, -0.9), 0.04)], CHAR, "head", 0.02, 0.012, mirror=True)
    locks(k, "ruff", [((0.07, -0.13, 0.38), (0.7, 0.3, 0.55), 0.07), ((0.08, -0.08, 0.34), (0.75, 0.5, 0.3), 0.07),
                      ((0.055, -0.15, 0.42), (0.45, 0.2, 0.85), 0.06)], BLACK, "body", 0.03, 0.017, mirror=True)
    locks(k, "back", [((0.0, -0.1, 0.39), (0, 0.6, 0.8), 0.075), ((0.0, -0.02, 0.37), (0.2, 0.75, 0.6), 0.07),
                      ((0.0, 0.06, 0.365), (-0.15, 0.8, 0.55), 0.065), ((0.0, 0.14, 0.36), (0.1, 0.85, 0.5), 0.06),
                      ((0.04, 0.02, 0.36), (0.55, 0.6, 0.55), 0.055), ((-0.04, 0.09, 0.355), (-0.55, 0.6, 0.55), 0.055)],
          BLACK, "body", 0.03, 0.017)
    locks(k, "chest", [((0.0, -0.17, 0.27), (0, -0.4, -0.9), 0.055), ((0.04, -0.16, 0.285), (0.4, -0.4, -0.85), 0.05),
                       ((-0.04, -0.16, 0.285), (-0.4, -0.4, -0.85), 0.05)], CHAR, "body", 0.025, 0.015)
    locks(k, "elbow", [((LX + 0.03, FY + 0.03, 0.18), (0.5, 0.6, -0.6), 0.045)], BLACK, "leg{s}", 0.022, 0.013, mirror=True)
    locks(k, "flank", [((LX + 0.02, HY + 0.02, 0.29), (0.6, 0.5, -0.5), 0.05)], BLACK, "hind{s}", 0.025, 0.015, mirror=True)

    # --- the low feathery tail, back and a little to +X, tufted -------------------------------------------------
    TAIL = [(0, 0.19, 0.31), (0.02, 0.27, 0.31), (0.05, 0.34, 0.325), (0.075, 0.39, 0.35)]
    k.add("tail", tube(TAIL, [0.04, 0.042, 0.032, 0.014], seg=20), BLACK, "tail")
    locks(k, "tailtuft", [((0.075, 0.385, 0.348), (0.45, 0.85, 0.3), 0.06), ((0.07, 0.37, 0.345), (0.2, 0.7, 0.75), 0.05),
                          ((0.07, 0.37, 0.335), (0.75, 0.55, -0.3), 0.05), ((0.04, 0.32, 0.33), (0.1, 0.45, 0.9), 0.045),
                          ((0.045, 0.32, 0.31), (0.6, 0.35, -0.7), 0.045), ((0.015, 0.26, 0.315), (-0.2, 0.4, 0.9), 0.04)],
          BLACK, "tail", 0.022, 0.014)

    k.build(voxel=0.0052, smooth=3, band=0.006, wband=0.04)

    # --- the eyes: glowing yellow under the black brow -------------------------------------------------------
    de = unit(0.52, -0.8, 0.22)
    E = on_ell(HC, HR, de) + (0, 0, 0.003)
    out_ = clipped(eye_top)
    look = eye_open(YELLOW, GLINT, eye_top)

    def eyes(state):
        lay_eyes(k, state, E, de, (0.028, 0.022), look, out_, BLACK, LINE)
    k.eye_states(eyes)
    k.export(out_path)


if __name__ == "__main__":
    pricolel(*args())
