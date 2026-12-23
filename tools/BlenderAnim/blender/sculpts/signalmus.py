# Signalmus (No. 2702 of our own, grown from Dedenne) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/signalmus.py -- <the export's Signalmus.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2702-Signalmus.jpg): Dedenne grown into a stout hamster of a station:
# orange with a cream front that runs from the brow to the seat, a peak of orange down to its nose, two pink pouches as
# round as balls at its cheeks, its whiskers grown into two ringed iron aerials out of its crown, each with a lit dish at
# its tip, and its tail an iron cable wound in a long coil that ends in a plug.
# Importable: clean_eyes (a pair of patch eyes whose closed lines are laid strokes, so that they never comb), cable (a round tube wound in a coil), dish and ringed (a horn of iron rings).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, lathe, polygon, srgb, inside, smoothstep, unit, spline, frames, outward, on_ell, sibling, args

g_ = sibling("glacirune"); Bird, ramp = g_.Bird, g_.ramp
clip = sibling("pharaurum").clip; steady = sibling("tripluma").steady; so = sibling("somnarna"); states = sibling("raitenko").states; eased = sibling("mephitarch").eased
cutout = sibling("totemsight").cutout
q_ = sibling("dryadeon"); seen, stroke = q_.seen, q_.stroke

ORANGE, SHADE, CREAM, CREAM2 = "#F6841F", "#CF6A20", "#F3E4BE", "#DCC49A"
PINK, PINK2, PINK3 = "#F08FA2", "#CB6680", "#FAC3CB"
SKIN, SKIN2, EARIN = "#DE9A78", "#B9705A", "#D79A78"
IRON, IRON2, IRON3 = "#5E676A", "#3E4649", "#8A9496"
RIM, LIT, HEART, BRASS = "#8E8B62", "#FFEE86", "#FFFAC4", "#D9A62E"
INK, EYE, EYE2 = "#2A151B", "#36171F", "#6A3038"

HC, HR = np.array([0, -0.002, 0.244]), np.array([0.082, 0.077, 0.092])


def solid(R):
    """Rings of points (n x m x 3) made into one closed piece, each end shut by a point at its middle."""
    n, m = R.shape[:2]; V = np.vstack([R.reshape(-1, 3), R[0].mean(0)[None], R[-1].mean(0)[None]])
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)]
    F += [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, n * m - m + j, n * m - m + (j + 1) % m] for j in range(m)]
    return outward((V, F))


def clean_eyes(b, p, n, half, outline, look, ink, rim=None, rimwide=1.2, cut=(0.35, 0.45), line=0.3, lift=0.0, fine=0.007, shut=None):
    """
    A pair of eyes in the five states on the built body, in the model's own units: p the +X eye's middle, n the way it
    looks; outline in shares of half, u outward; look(u, v) the open eye; cut the fierce brow's height and slope. A closed
    eye is a stroke of ink (or shut) laid on the skin as it is painted, with no lid of its own to match.
    """
    k = b.k; P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); m = np.array([-1, 1, 1.0]); n = unit(*n); p = np.array(p, float)
    E = [(1, steady(k, p, n, reach=0.0022), n), (-1, steady(k, p * m, n * m, reach=0.0022), n * m)]; plain = Bird(k)
    def lay(state):
        for s, q, d in E:
            if state in ("Open", "Fierce"):
                O = clip(outline, *cut) if state == "Fierce" else outline; R = [(u * rimwide, v * rimwide) for u, v in outline]; R = clip(R, cut[0] + 0.16, cut[1]) if state == "Fierce" else R
                if rim:
                    k.decal(q, d, half, rim, eps=0.003 + lift, rings=6, segs=72, outline=polygon([(s * u, v) for u, v in R][::s]))
                k.decal(q, d, half, look if s > 0 else (lambda u, v: look(-u, v)), eps=0.005 + lift, rings=24, segs=72, outline=polygon([(s * u, v) for u, v in O][::s]))
            else:
                f = so.Face(tree, q * (s, 1, 1), n, s); at = f.at; f.at = lambda u, v, l, at=at: at(u, v, np.asarray(l) + lift)
                so.eye(plain, f, "eye" + "LR"[s > 0], state, [], half, shut or ink, line=line, fine=fine, width=0.92)
    states(plain, lay)


def ringed(b, name, pts, r0, r1, rings, bone, mirror=False, m=14):
    """A horn of iron: rings one on another, each a little narrower at its top, a dark seam between."""
    P = spline(pts, n=241); _, A, B = frames(P); an = 2 * math.pi * np.arange(m) / m; R, C = [], []
    for i in range(rings):
        for f, g, c in ((0.0, 0.88, IRON2), (0.1, 0.9, IRON2), (0.13, 1.0, IRON3), (0.3, 1.0, IRON), (0.94, 1.0, IRON), (0.999, 0.9, IRON2)):
            t = (i + f) / rings; j = int(round(t * 240)); r = (r0 + (r1 - r0) * t) * g
            R.append(P[j] + (P[min(j + 1, 240)] - P[j]) * (t * 240 - j) + r * (np.cos(an)[:, None] * A[j] + np.sin(an)[:, None] * B[j])); C.append(np.tile(srgb(c), (m, 1)))
    V, F = solid(np.array(R)); C = np.vstack(C + [srgb(IRON2)[None]] * 2)
    b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="metal")


def dish(b, name, p, d, r, bone, mirror=False):
    """A round dish of iron, lit inside, with its feed on a cone in the middle; p the back of its bowl, d the way it looks."""
    d = unit(*d); bowl = [(0, 0), (0.34 * r, 0.03 * r), (0.7 * r, 0.2 * r), (0.95 * r, 0.46 * r), (r, 0.56 * r), (0.93 * r, 0.6 * r), (0.86 * r, 0.52 * r), (0.6 * r, 0.3 * r), (0, 0.2 * r)]
    b.add(name + "bowl", lathe(p, d, bowl, seg=30), RIM, bone, fuse=False, mirror=mirror, surface="metal")
    V, F = lathe(p, d, [(0, 0.1 * r), (0.62 * r, 0.24 * r), (0.87 * r, 0.545 * r), (0.62 * r, 0.36 * r), (0.3 * r, 0.25 * r), (0, 0.23 * r)], seg=30)
    f = np.linalg.norm((V - p) - np.outer((V - p) @ d, d), axis=1) / r
    b.add(name + "lit", (V, F), None, bone, tint=ramp(f, [(0, HEART), (0.45, LIT), (1, "#FFDF5E")]), fuse=False, mirror=mirror, glow=LIT)
    b.add(name + "cone", lathe(p, d, [(0, 0.2 * r), (0.2 * r, 0.22 * r), (0.06 * r, 0.95 * r), (0, 0.95 * r)], seg=12), "#F2C63C", bone, fuse=False, mirror=mirror, glow="#F2C63C")
    b.add(name + "feed", outward(ell(p + d * 1.02 * r, (0.15 * r,) * 3, sub=2)), HEART, bone, fuse=False, mirror=mirror, glow=LIT)


def cable(lead, o, d, R, turns, pitch, after, phase=0.0, per=20):
    """The line of a cable: in along lead, wound turns times round the axis from o along d at R (a function of the share of
    the coil), out along after."""
    d = unit(*d); a = unit(*np.cross(d, (0, 0, 1.0))); c = np.cross(d, a); n = int(turns * per) + 1; t = np.linspace(0, turns, n)
    r = np.array([R(x / turns) for x in t]); w = phase + 2 * math.pi * t
    H = np.array(o) + np.outer(t * pitch, d) + r[:, None] * (np.cos(w)[:, None] * a + np.sin(w)[:, None] * c)
    head = spline([*lead, H[0], H[2]], per=5)[:-5] if len(lead) else np.zeros((0, 3)); tail = spline([H[-3], H[-1], *after], per=6)[6:]
    return np.vstack([head, H, tail])


def add_body(b):
    k = b.k
    def pear(V):
        V = V.copy(); V[:, :2] *= (1 - 0.1 * V[:, 2:]); return V
    k.add("trunk", ell((0, 0.004, 0.118), (0.099, 0.086, 0.107), deform=pear), ORANGE, "body")
    k.add("waist", ell((0, 0.004, 0.186), (0.08, 0.076, 0.07)), ORANGE, "body")
    k.add("head", ell(HC, HR), ORANGE, "head")
    k.add("muzzle", ell((0, -0.066, 0.226), (0.036, 0.026, 0.027)), ORANGE, "head")
    k.add("belly", ell((0, -0.03, 0.105), (0.073, 0.069, 0.086)), ORANGE, "body")
    k.add("haunch", ell((0.07, -0.026, 0.078), (0.046, 0.066, 0.064), rot=(0, -8, 0)), ORANGE, "leg{s}", mirror=True)
    k.add("rump", ell((0, 0.05, 0.075), (0.066, 0.05, 0.058)), ORANGE, "body")
    k.add("foot", ell((0.066, -0.07, 0.0145), (0.0265, 0.038, 0.0145)), SKIN, "leg{s}", mirror=True)
    for i, x in enumerate((-0.0165, 0, 0.0165)):
        k.add(f"toe{i}", ell((0.068 + x, -0.106 + 0.12 * abs(x), 0.0115), (0.0098, 0.013, 0.0112)), SKIN, "leg{s}", mirror=True)
    k.add("shoulder", ell((0.082, -0.022, 0.166), (0.026, 0.03, 0.032)), ORANGE, "arm{s}", mirror=True)
    k.add("arm", tube([(0.086, -0.026, 0.166), (0.097, -0.058, 0.138), (0.08, -0.092, 0.132), (0.056, -0.107, 0.137)], [0.026, 0.0265, 0.023, 0.018]), ORANGE, "arm{s}", mirror=True)
    k.add("hand", ell((0.045, -0.112, 0.137), (0.0165, 0.0135, 0.0155)), SKIN, "arm{s}", mirror=True)
    for i, (z, L) in enumerate(((0.0095, 0.017), (0.001, 0.02), (-0.0075, 0.018))):
        k.add(f"finger{i}", outward(tube([(0.042, -0.118, 0.137 + z), (0.036 - L, -0.121, 0.1345 + z * 1.4)], [0.0064, 0.0054], seg=8)), "#CF8A6C", "arm{s}", fuse=False, mirror=True, surface="skin")

    # the cream front: round each eye and the muzzle, narrower at the throat, wide over the belly; a peak of orange between
    Z = [0.015, 0.03, 0.06, 0.1, 0.14, 0.175, 0.205, 0.235, 0.262, 0.28, 0.291, 0.297]
    X = [0.03, 0.055, 0.067, 0.07, 0.066, 0.055, 0.054, 0.064, 0.067, 0.058, 0.04, 0.012]
    z_, x_ = spline([(z, x, 0) for z, x in zip(Z, X)], per=6)[:, :2].T
    def front(P):
        x, z = np.abs(P[:, 0]), P[:, 2]; peak = np.interp(z, [0.234, 0.24, 0.25, 0.27, 0.3], [-0.02, 0.002, 0.0085, 0.017, 0.03])
        return inside(x - np.interp(z, z_, x_, left=0, right=0), 0.0032) * inside(peak - x, 0.0032) * (P[:, 1] < -0.012)
    k.paint(front, CREAM, on=["trunk", "waist", "head", "belly", "muzzle", "rump", "haunch"])
    k.paint(lambda P: 0.7 * inside(P[:, 2] - 0.035, 0.018) * front(P), CREAM2, on=["trunk", "belly"])
    k.paint(lambda P: 0.55 * smoothstep(0.075, 0.03, P[:, 2]) * (1 - front(P)), SHADE, on=["trunk", "haunch", "rump"])
    k.paint(lambda P: 0.55 * inside(P[:, 2] - 0.009, 0.004), SKIN2, on=["foot", "toe"])


def add_face(b, tree):
    k = b.k
    at = seen(tree, (0, -0.07, 0.232), (0, -1, 0.05))
    # nose, mouth, the pale spots of its brow
    b.add("nose", outward(ell((0, -0.0915, 0.2365), (0.0088, 0.0062, 0.0062), sub=3)), "#C5785E", "head", fuse=False, surface="skin")
    for i, P in enumerate(([(0, -0.003), (0.0, -0.011)], [(0, -0.0105), (0.006, -0.0165), (0.014, -0.0155), (0.0185, -0.0095)])):
        b.add(f"mouth{i}", cutout(at, stroke(P, 0.0021), 0.0014, 0.005, 0.006), INK, "head", fuse=False, mirror=bool(i), surface="skin")
    p, n = on_ell(HC, HR, (0.36, -0.78, 0.62)); at = seen(tree, p, n)
    V = [(0.0105 * math.cos(a) , 0.0068 * math.sin(a) + 0.18 * 0.0105 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    b.add("spot", cutout(at, V, 0.0016, 0.005, 0.008), "#FBF0D2", "head", fuse=False, mirror=True)
    # its pouches, glossy balls
    c, r = np.array([0.093, -0.022, 0.208]), 0.0525
    V, F = outward(ell(c, (r * 0.96, r, r * 0.98), sub=4)); N = (V - c) / r; l = N @ unit(0.1, -0.45, 0.88)
    C = ramp(l, [(-1, PINK2), (-0.55, PINK2), (0.0, PINK), (0.6, PINK), (1, "#F6A3B2")])
    b.add("pouch", (V, F), None, "head", tint=C, fuse=False, mirror=True, surface="skin")
    d = unit(0.02, -0.74, 0.64); p = c + d * (r + 0.0002); x = unit(*np.cross((0, 0, 1), d)); y = np.cross(d, x)
    def shine(u, v, l):
        q = d + (np.outer(np.ravel(u), x) + np.outer(np.ravel(v), y)) / r; q /= np.linalg.norm(q, axis=1, keepdims=True); return c + q * (r * 0.985 + np.ravel(np.broadcast_to(l, np.shape(u))))[:, None]
    b.add("shine", cutout(shine, [(0.0135 * math.cos(a), 0.0075 * math.sin(a) + 0.004 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], 0.0028, 0.004, 0.008), PINK3, "head", fuse=False, mirror=True, surface="skin")


def add_ears(b):
    c, n = np.array([0.079, 0.004, 0.318]), unit(0.36, -0.9, 0.12)
    x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x); M = np.stack([x, y, n], 1)
    V, F = ell((0, 0, 0), (0.0285, 0.0305, 0.0135), sub=3); b.add("ear", outward((V @ M.T + c, F)), ORANGE, "ear{s}", fuse=False, mirror=True, surface="fur")
    b.add("earrim", outward(tube([c + x * 0.0215 * math.cos(a) + y * 0.0235 * math.sin(a) + n * 0.009 for a in np.linspace(0, 2 * math.pi, 25)], [0.0068] * 25, seg=8, per=1)), ORANGE, "ear{s}", fuse=False, mirror=True, surface="fur")
    V, F = ell((0, 0, 0), (0.019, 0.021, 0.005), sub=3); C = ramp(V[:, 1] / 0.021, [(-1, "#E6B18E"), (0.2, EARIN), (1, "#A9654C")])
    b.add("earin", outward((V @ M.T + c + n * 0.0105, F)), None, "ear{s}", tint=C, fuse=False, mirror=True, surface="skin")


def add_aerials(b):
    P = [(0.034, -0.006, 0.312), (0.041, -0.008, 0.352), (0.058, -0.012, 0.392), (0.086, -0.018, 0.428)]
    ringed(b, "aerial", P, 0.0195, 0.0095, 7, "ear{s}", mirror=True)
    dish(b, "dish", np.array(P[-1]) + (0.001, -0.002, 0.004), (0.42, -0.72, 0.55), 0.043, "ear{s}", mirror=True)


def add_tail(b):
    d = unit(0.52, 0.5, 0.72)
    L = cable([(0.01, 0.075, 0.05), (0.035, 0.115, 0.03)], (0.066, 0.135, 0.077), d, lambda t: 0.052 + 0.015 * math.sin(math.pi * min(t * 1.1, 1)), 7.55, 0.0215, [(0.172, 0.178, 0.246), (0.158, 0.188, 0.272), (0.165, 0.186, 0.3), (0.186, 0.178, 0.318)], phase=1.9)
    V, F = outward(tube(L, [0.0094] * len(L), seg=8, per=1)); N = np.repeat(L, 8, axis=0)
    j = np.concatenate([np.zeros(16, int), np.repeat(np.arange(len(L)), 8), np.full(16, len(L) - 1), [0, len(L) - 1]]); q = (V - L[j]) / 0.0094
    b.add("cable", (V, F), ramp(np.array([0.5]), [(0, IRON), (1, IRON)])[0], "tail", tint=ramp(q @ unit(0.1, -0.4, 0.9), [(-1, IRON2), (-0.2, IRON2), (0.25, IRON), (0.75, IRON), (1, IRON3)]), fuse=False, surface="metal")
    e = L[-1]; w = unit(*(L[-1] - L[-5]))
    b.add("plug", lathe(e - w * 0.004, w, [(0, 0), (0.0135, 0), (0.0175, 0.007), (0.0175, 0.032), (0.0155, 0.036), (0, 0.036)], seg=16), IRON, "tail", fuse=False, surface="metal")
    s = unit(*np.cross(w, (0.52, -0.85, 0.17)))
    for i in (1, -1):
        p = e + w * 0.03 + s * 0.0078 * i; b.add(f"prong{i}", outward(tube([p, p + w * 0.024], [0.0042, 0.0036], seg=8)), BRASS, "tail", fuse=False, surface="metal")


def look(u, v):
    """A dark brown eye, warm below, a large glint above and a small one beneath."""
    C = np.tile(srgb(EYE), (len(u), 1)); C[v < -0.38 + 0.25 * u * u] = srgb(EYE2); C[np.hypot(u, v) > 0.9] = srgb(INK)
    C[np.hypot((u + 0.2) / 0.3, (v - 0.4) / 0.3) < 1] = (1, 1, 1); C[np.hypot((u - 0.36) / 0.15, (v + 0.36) / 0.15) < 1] = srgb("#E9C9C4")
    return C


def signalmus(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0042)
    add_face(b, tree); add_ears(b); add_aerials(b); add_tail(b)
    ob = b.build(voxel=0.0042, smooth=4, band=0.004, wband=0.026)
    for s in "LR":                                                          # its elbows stand over the arm's joint: a whole turn would hide the hands in its chest
        eased(ob, f"arm{s}", "body", 0.42)
    n = unit(0.42, -0.9, 0.1); p = on_ell(HC, HR, (0.47, -0.86, 0.2))[0]
    O = [(math.cos(a) * 1.0, math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    clean_eyes(b, p, n, (0.0185, 0.0215), O, look, INK, cut=(0.42, 0.42), line=0.27)
    k.export(out)


if __name__ == "__main__":
    signalmus(*args())
