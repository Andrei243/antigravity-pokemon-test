# Duraludon's Gigantamax form sculpted on the skeleton and clips of the game's own export of it (sculptkit.py), its
# way of making things copied from duraludon.py (every part a flat-faced hull, the eyes yellow glaring almonds on
# thin fused plates on the head's side facets, the dark star hands, the white steel):
#   blender --background --factory-startup --python sculpts/duraludongmax.py -- <the export's Duraludon-Gmax.glb> <out.glb>
#
# The design, from the references, largest mass first: a skyscraper. (1) The tower: Duraludon's neck and head grown
# into a tall tapering prism from the hips to a spire, nine tenths of the height and a third of it wide at its foot,
# set back in steps, white below and darkening up its height to a dark slate top, with rows of lit blue windows up
# its right front face; its top a spire of two prongs, the eyes small yellow lights under them. (2) A pyramid of blue
# glass down its front from the ground to half its height, its base as wide as the tower's foot, pale cyan low and
# deep blue high. (3) Two great dark star hands (each some 0.3 of the height across) on short white arms with dark
# grooves round the wrists. (4) Squat white haunches and long flat feet with small dark claws. (5) A short white tail
# out behind to +X, its tip a white block with dark prongs (the small dark star low on the pictures' right).
# Two wisps of the red cloud circle the tower under the eyes, on the head bone, as the game's sculptor puts them.
# The art raises one arm; here both are carried forward and a little down. Left out: nothing drawn round it.
# Bones: body (0, 0, 0.32), head (0, 0, 0.5), arms (+-0.16, 0, 0.46), legs (+-0.09, 0, 0.22), tail (0, 0.1, 0.2).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, hull, srgb, unit, eye_look, args, polygon, outward, max_cloud, MAX_RED

WHITE, PALE, GREY, SLATE, DARK = "#DDE0E9", "#B4B4C0", "#86828F", "#5C5866", "#433F4C"
STAR, NAVY, INK, YELLOW = "#33354A", "#2D3A5E", "#151826", "#F3D23E"
WINDOW = "#7FD4F4"
GLASS = ("#8FE8F2", "#56B2E8", "#3C6ED0")


def plan(w, yf, yb):
    """The tower's section at one height: a ridge down the front, front corners, sides, back corners, back."""
    pts = [(0, yf - 0.035), (0.72 * w, yf), (w, (yf + yb) / 2 + 0.01), (0.72 * w, yb), (0, yb + 0.015)]
    pts += [(-x, y) for x, y in pts[1:4][::-1]]
    return pts


# The tower's sections, bottom up: (z, half width, front, back) at their foot and their top, colour, bone
SECTIONS = [
    ("hips", (0.08, 0.215, -0.15, 0.135), (0.34, 0.195, -0.145, 0.125), WHITE, "body"),
    ("trunk", (0.345, 0.188, -0.14, 0.12), (0.54, 0.152, -0.122, 0.1), WHITE, "body"),
    ("tower1", (0.545, 0.146, -0.118, 0.096), (0.7, 0.12, -0.1, 0.08), PALE, "head"),
    ("tower2", (0.705, 0.116, -0.096, 0.077), (0.84, 0.094, -0.082, 0.064), GREY, "head"),
    ("tower3", (0.845, 0.09, -0.079, 0.061), (0.95, 0.07, -0.068, 0.052), SLATE, "head"),
]


def sec(z):
    """The tower's (half width, front, back) at height z."""
    for _, lo, hi, _, _ in SECTIONS:
        if lo[0] - 0.006 <= z <= hi[0] + 0.006:
            t = min(max((z - lo[0]) / (hi[0] - lo[0]), 0), 1)
            return tuple(lo[i] + (hi[i] - lo[i]) * t for i in (1, 2, 3))
    raise ValueError(z)


def facet_pt(z, i, t):
    """A point of the tower's surface at height z on the facet from plan point i to i + 1, t along it."""
    P = plan(*sec(z))
    a, b = np.array(P[i]), np.array(P[(i + 1) % len(P)])
    p = a + (b - a) * t
    return np.array([p[0], p[1], z])


def panel(z0, z1, i, t0, t1, proud=0.006, back=0.004):
    """A flat plate lying on facet i of the tower between heights z0 and z1, t0 to t1 along it, standing proud."""
    c = [facet_pt(z, i, t) for z in (z0, z1) for t in (t0, t1)]
    e = c[1] - c[0]; v = c[2] - c[0]
    n = np.cross(e, v); n /= np.linalg.norm(n)
    mid = np.mean(c, axis=0)
    if np.dot(n, mid - np.array([0, 0, mid[2]])) < 0:
        n = -n
    return [p + n * h for p in c for h in (-back, proud)], n


def join(shapes):
    """Several shapes as one (one glowing piece is one material)."""
    V, F, off = [], [], 0
    for v, f in shapes:
        V.append(np.asarray(v)); F += [[j + off for j in q] for q in f]; off += len(v)
    return np.vstack(V), F


def star(c, n, rim, reach, points=4, turn=math.pi / 4):
    """A dark faceted star: a pyramid on an octagon facing n, and points out round its rim."""
    e1 = np.cross(n, (0, 0, 1.0)); e1 /= np.linalg.norm(e1)
    e2 = np.cross(n, e1)
    ring = [c + rim * (math.cos(t) * e1 + math.sin(t) * e2) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    parts = [hull(ring + [c + n * rim * 0.75, c - n * rim * 0.4])]
    for j in range(points):
        t = turn + j * 2 * math.pi / points
        r = math.cos(t) * e1 + math.sin(t) * e2
        q = np.cross(n, r)
        base = c + r * rim * 0.6
        pt = [base + q * sq * rim * 0.45 + n * sn * rim * 0.32 for sq in (-1, 1) for sn in (-1, 1)]
        pt += [c + r * reach + n * rim * 0.08]
        parts.append(hull(pt))
    return parts


def duraludon_gmax(src, out_path):
    k = Kit(src, coat="metal")
    # --- (1) the tower, set back in steps, white to slate --------------------------------------------------------
    for name, lo, hi, col, bone in SECTIONS:
        pts = [(x, y, z) for z, w, yf, yb in (lo, hi) for x, y in plan(w, yf, yb)]
        k.add(name, hull(pts), col, bone, fuse=False, surface="metal")
    # the spire: a tall prong at the front right and a shorter one behind it on the left
    top = [(x, y, 0.95) for x, y in plan(0.064, -0.062, 0.046)]
    k.add("spire", hull(top + [(0.018, -0.03, 1.065), (-0.012, -0.03, 1.04)]), DARK, "head", fuse=False,
          surface="metal")
    prong = [(x - 0.03, y + 0.03, z) for x, y in ((-0.028, -0.024), (0.028, -0.024), (0.028, 0.024), (-0.028, 0.024))
             for z in (0.97,)] + [(-0.036, 0.034, 1.015)]
    k.add("prong", hull(prong), DARK, "head", fuse=False, surface="metal")
    # lit windows: thick rows up the right front face, and up the left back face for the back camera
    rows = []
    for z in (0.575, 0.645, 0.715, 0.785, 0.855):
        p, _ = panel(z, z + 0.032, 0, 0.16, 0.82)
        rows.append(hull(p))
    for z in (0.62, 0.71, 0.8):
        p, _ = panel(z, z + 0.032, 4, 0.2, 0.84)
        rows.append(hull(p))
    k.add("windows", join(rows), WINDOW, "head", fuse=False, glow=WINDOW, surface="plastic")

    # --- (2) the pyramid of glass down the front, pale low and deep high -------------------------------------------
    BASES = [np.array(p) for p in ((-0.2, -0.16, 0.035), (0.2, -0.16, 0.035), (0.0, -0.31, 0.035))]
    APEX = np.array((0.0, -0.135, 0.58))
    def at(z):
        t = (z - BASES[0][2]) / (APEX[2] - BASES[0][2])
        return [b + (APEX - b) * t for b in BASES]
    for i, (z0, z1) in enumerate(((0.035, 0.2), (0.208, 0.39), (0.398, 0.58))):
        pts = at(z0) + (at(z1) if z1 < 0.58 else [APEX])
        k.add(f"glass{i}", hull(pts), GLASS[i], "body", fuse=False, glow=GLASS[i], surface="plastic")
    # a white sill under the glass
    sill = [b * np.array([1.08, 1.0, 0]) + np.array([0, -0.012 if b[0] == 0 else 0.004, z])
            for b in BASES for z in (0.0, 0.036)]
    k.add("sill", hull(sill), WHITE, "body", fuse=False, surface="metal")

    # --- (4) squat haunches and long flat feet ------------------------------------------------------------------
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        th = []
        for z, x0, x1, y0, y1 in ((0.34, 0.06, 0.2, -0.08, 0.09), (0.19, 0.05, 0.3, -0.14, 0.14),
                                  (0.05, 0.08, 0.27, -0.11, 0.1)):
            th += [(x0, y0 + 0.02, z), (x1 - 0.02, y0, z), (x1, (y0 + y1) / 2, z), (x1 - 0.02, y1, z), (x0, y1, z)]
        k.add(f"thigh{side}", hull(np.array(th) * m), WHITE, f"leg{side}", fuse=False, surface="metal")
        foot = [(x, y, z) for x in (0.09, 0.28) for y in (-0.2, 0.08) for z in (0.0, 0.055)]
        foot += [(0.185, -0.22, 0.028)]
        k.add(f"foot{side}", hull(np.array(foot) * m), WHITE, f"leg{side}", fuse=False, surface="metal")
        for j, x in enumerate((0.12, 0.185, 0.25)):
            c = [(x - 0.022, -0.2, 0.0), (x + 0.022, -0.2, 0.0), (x - 0.018, -0.2, 0.04),
                 (x + 0.018, -0.2, 0.04), (x, -0.255, 0.0), (x, -0.24, 0.012)]
            k.add(f"claw{side}{j}", hull(np.array(c) * m), NAVY, f"leg{side}", fuse=False, surface="metal")

    # --- (3) short white arms carried forward and a little down, great dark star hands -----------------------------
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        bone = f"arm{side}"
        sh = [(x, y, z) for x in (0.15, 0.27) for y in (-0.07, 0.065) for z in (0.4, 0.53)] + [(0.29, 0.0, 0.465)]
        k.add(f"shoulder{side}", hull(np.array(sh) * m), WHITE, bone, fuse=False, surface="metal")
        a0, a1 = np.array([0.245, -0.03, 0.47]), np.array([0.275, -0.2, 0.43])
        d = unit(*(a1 - a0)); u = unit(1, 0, 0); v = np.cross(d, u); v /= np.linalg.norm(v); u = np.cross(v, d)
        arm = [p + u * su * 0.058 + v * sv * 0.054 for p in (a0, a1) for su in (-1, 1) for sv in (-1, 1)]
        k.add(f"forearm{side}", hull(np.array(arm) * m), WHITE, bone, fuse=False, surface="metal")
        # two dark grooves round the wrist
        grooves = []
        for f in (0.62, 0.8):
            p = a0 + (a1 - a0) * f
            grooves.append(hull([p + d * sd * 0.011 + u * su * 0.065 + v * sv * 0.061
                                 for sd in (-1, 1) for su in (-1, 1) for sv in (-1, 1)]))
        k.add(f"grooves{side}", join(grooves), STAR, bone, fuse=False, surface="metal")
        c = np.array([0.285, -0.27, 0.425])
        n = unit(0.3, -0.95, 0.08)
        for j, sh_ in enumerate(star(c, n, 0.088, 0.17)):
            k.add(f"star{side}{j}", outward((sh_[0] * m, sh_[1])), STAR, bone, fuse=False, surface="metal")

    # --- (5) a short white tail out behind to +X, a white tip with dark prongs --------------------------------------
    path = [np.array(p) for p in ((0.0, 0.11, 0.24), (0.08, 0.25, 0.2), (0.16, 0.35, 0.2), (0.23, 0.42, 0.23))]
    sizes = [0.075, 0.062, 0.052, 0.046]
    for i in range(3):
        p0, p1 = path[i], path[i + 1]
        d = unit(*(p1 - p0))
        u = np.cross(d, (0, 0, 1.0)); u /= np.linalg.norm(u)
        v = np.cross(u, d)
        q1 = p1 - d * 0.012
        pts = [p + u * su * r + v * sv * r * 0.9 for p, r in ((p0, sizes[i]), (q1, sizes[i + 1] * 1.05))
               for su in (-1, 1) for sv in (-1, 1)]
        k.add(f"tail{i}", hull(pts), WHITE, "tail", fuse=False, surface="metal")
    tip = path[-1] + unit(0.55, 0.65, 0.5) * 0.025
    td = unit(0.6, 0.7, 0.4)
    for j, sh_ in enumerate(star(tip, td, 0.048, 0.1, points=3, turn=math.pi / 2)):
        k.add(f"tailstar{j}", sh_, STAR, "tail", fuse=False, surface="metal")

    # --- the red clouds: a wisp at each side of the tower under the eyes, its head a puff's width clear of the wall
    # and its tail trailing out sideways and curling up (the pictures'; laid round the tower they read as a collar)
    for s in (1, -1):
        pts = [(s * x, y, z) for x, y, z in ((0.17, -0.015, 0.79), (0.23, 0.0, 0.8), (0.29, 0.02, 0.815),
                                             (0.335, 0.045, 0.845), (0.345, 0.07, 0.885))]
        k.add(f"cloud{'R' if s > 0 else 'L'}", max_cloud(pts, 0.048), MAX_RED, "head", fuse=False, glow=MAX_RED)

    # --- the eyes' plates: thin, fused, just proud of the tower's side-front facets near its top -------------------
    ZE = 0.885
    a, b = facet_pt(ZE, 1, 0.0), facet_pt(ZE, 1, 1.0)
    ea = unit(*(b - a)); en = unit(-ea[1], ea[0], 0)
    if en[0] < 0:
        en = -en
    ec = a + (b - a) * 0.5
    k.add("eyeplate", outward(hull([ec + en * h + ea * x + np.array([0, 0, z])
                                    for h in (-0.012, 0.0015) for x in (-0.04, 0.04) for z in (-0.032, 0.032)])),
          SLATE, "head", mirror=True)
    k.build(voxel=0.003, smooth=2, band=0.003, wband=0.02)

    # a yellow glaring eye: an angular almond, navy rimmed, a dark slit toward the front (u runs toward the back)
    Y, N, K = srgb(YELLOW), srgb(NAVY), srgb(INK)
    W = srgb(SLATE)
    def glare(u, v):
        c = np.tile(Y, (len(u), 1))
        c[((u + 0.25) / 0.22) ** 2 + (v / 0.75) ** 2 < 1] = K
        return c
    shape = [(-1.0, 0.25), (-0.55, -0.55), (0.6, -0.65), (1.0, -0.2), (0.75, 0.55), (-0.3, 0.75)]
    def lay(state):
        if state == "Fierce":
            def look(u, v):
                c = glare(u, v)
                c[v > 0.05 - 0.45 * u] = W
                return c
        else:
            look = eye_look(state, glare, W, N, line=0.18)
        for s in (1, -1):
            m = np.array([s, 1, 1.0])
            out_ = polygon([(s * x * 1.18, y * 1.18) for x, y in shape])
            inn = polygon([(s * x, y) for x, y in shape])
            f = look if s > 0 else (lambda u, v, lk=look: lk(-u, v))
            k.decal((ec + en * 0.0015) * m, en * m, (0.034, 0.024), NAVY, up=(0, 0, 1), eps=0.0012, outline=out_,
                    rings=12, segs=72)
            k.decal((ec + en * 0.0015) * m, en * m, (0.034, 0.024), f, up=(0, 0, 1), eps=0.0022, outline=inn,
                    rings=20, segs=72)
    k.eye_states(lay)
    k.export(out_path)


if __name__ == "__main__":
    duraludon_gmax(*args())
