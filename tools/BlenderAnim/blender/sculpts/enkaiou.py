# Enkaiou (No. 2244 of our own, grown from Entei) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/enkaiou.py -- <the export's Enkaiou.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2244-Enkaiou.jpg): Entei burnt dark and grown heavy, a volcano that
# walks: where the grey blades fanned from its back a ridge of split rock stands up, molten in every crack, its new
# feature, and pours a mantle of ash cloud away behind; the red and gold plate of its face is a crown of old bone, five
# points over the brow set with embers, a blade down either cheek; the mane black brown and shaggy to the chest; the
# shackles gone for guards of bone at wrist, elbow, shoulder and knee, on legs like pillars bent at the joint.
# On raitenko.py's frame of the three beasts.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, unit, spline, on_ell, outward, sibling, args

r = sibling("raitenko")
Bird, Skin, cutout = r.Bird, r.Skin, r.cutout
steady, lay_eyes, lick = r.steady, r.lay_eyes, r.lick
lay, blaze = sibling("pyreon").lay, sibling("pyreon").blaze

BROWN, BROWN2, MANE, MANE2, MANE3 = "#5E483A", "#6E5847", "#46342A", "#38291F", "#543F32"
BONE, BONE2, BONE3 = "#C2B196", "#8D7862", "#AE9C82"
ROCK, ROCK2, ROCK3, LAVA, LAVA2, EMBER = "#4C3B33", "#5D473B", "#3D302B", "#FF7A1E", "#FFB52E", "#FF6A18"
ASH, ASH2, ASH3, GLOWN = "#79736C", "#8B857E", "#666059", "#7D685D"
CLAW, NOSE, INK = "#33281F", "#30261F", "#1C130E"

HC, HS = np.array([0.0, -0.335, 0.505]), 0.112


def h(x, y, z):
    return HC + np.array([x, y, z]) * HS


def hp(shape):
    return np.asarray(shape[0]) * HS + HC, shape[1]


# ==== the body =====================================================================================================================
def foreline(z):
    return np.interp(z, [0.06, 0.13, 0.25, 0.36], [-0.215, -0.205, -0.182, -0.2])


def hindline(z):
    return np.interp(z, [0.06, 0.14, 0.21, 0.29], [0.25, 0.265, 0.212, 0.168])


def add_body(b):
    b.add("chest", ell((0, -0.165, 0.43), (0.165, 0.15, 0.17)), BROWN, "body")
    b.add("middle", ell((0, 0.03, 0.425), (0.143, 0.2, 0.142)), BROWN, "body")
    b.add("rump", ell((0, 0.185, 0.43), (0.145, 0.125, 0.145)), BROWN, "body")
    b.add("withers", ell((0, -0.08, 0.525), (0.14, 0.17, 0.09)), BROWN, "body")
    r.beast_leg(b, "fore", "leg{s}", BROWN, ((0.138, -0.185, 0.405), (0.088, 0.112, 0.165)), (6, 0, 0),
                [(0.148, -0.2, 0.36), (0.164, -0.18, 0.25), (0.17, -0.204, 0.135), (0.17, -0.216, 0.065)], [0.092, 0.081, 0.068, 0.07])
    r.beast_leg(b, "hind", "hind{s}", BROWN, ((0.122, 0.19, 0.35), (0.09, 0.128, 0.158)), (-12, 0, 0),
                [(0.13, 0.16, 0.285), (0.143, 0.21, 0.21), (0.15, 0.265, 0.142), (0.15, 0.25, 0.062)], [0.09, 0.07, 0.055, 0.058])
    r.beast_paw(b, "paw", "leg{s}", BROWN, CLAW, (0.172, -0.24, 0.0), (0.086, 0.094, 0.052), claws=1.75)
    r.beast_paw(b, "hpaw", "hind{s}", BROWN, CLAW, (0.153, 0.222, 0.0), (0.073, 0.082, 0.045), claws=1.5)
    # swollen forearm and calf
    b.add("forearm", ell((0.176, -0.172, 0.27), (0.068, 0.075, 0.085)), BROWN, "leg{s}", mirror=True)
    for i, (bone, x, y, z, L) in enumerate((("hind{s}", 0.15, 0.3, 0.16, 0.055), ("hind{s}", 0.152, 0.3, 0.125, 0.045), ("leg{s}", 0.165, -0.105, 0.2, 0.05))):
        d = unit(0.1, 0.8, -0.6); p = np.array((x, y, z))
        b.add(f"tuft{i}", lick([p - d * 0.025, p + d * L * 0.4, p + d * L], [0.022, 0.018, 0.0015], (1, 0, 0), 0.6), BROWN, bone, fuse=False, mirror=True)


def guard(b, name, p, n, up, w, ht, t, colour, bone, lean=0.2, seed=0, mirror=True):
    """A split of old bone grown out of the hide: a kite of uneven corners, its point standing off along up."""
    rs = np.random.RandomState(seed); p, n = np.array(p, float), unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n))); x = np.cross(u, n); P = []
    for a, c, g in ((-0.5, -0.8, 1), (0.35, -1.0, 1), (0.95, -0.3, 1), (0.75, 0.35, 1), (-0.9, -0.1, 1), (-0.55, 0.6, 1)):
        a, c = a * rs.uniform(0.85, 1.1), c * rs.uniform(0.9, 1.05)
        q = p + x * a * w + u * c * ht + n * lean * ht * max(c, 0) ** 2
        P += [q - n * t * 0.8, q * 1.0 + n * t * 0.15, p + x * a * w * 0.55 + u * c * ht * 0.62 + n * (t + lean * ht * max(c, 0) ** 2)]
    P.append(p + u * ht * 1.25 + x * 0.1 * w + n * lean * ht * 1.35)
    b.add(name, hull(P, merge=5), colour, bone, fuse=False, mirror=mirror, surface="shell")


def add_guards(b, tree):
    S = Skin(tree); side = S.side()
    def on(y, z, up, w, ht, t, bone, name, colour=BONE, lean=0.2, n=(1, -0.1, 0.12), seed=1):
        guard(b, name, side([y], [z], [0.0])[0], n, up, w, ht, t, colour, bone, lean, seed)
    on(-0.155, 0.51, (0, 0.18, 1), 0.031, 0.082, 0.016, "leg{s}", "shoulderA", lean=0.25, n=(0.95, 0, 0.35), seed=3)
    on(-0.21, 0.47, (0, -0.25, 1), 0.02, 0.042, 0.012, "leg{s}", "shoulderB", BONE3, 0.15, (0.95, -0.2, 0.25), 4)
    on(-0.1, 0.475, (0, 0.35, 1), 0.02, 0.045, 0.012, "leg{s}", "shoulderC", BONE3, 0.15, (0.95, 0.2, 0.25), 5)
    on(-0.125, 0.29, (0, 0.55, 1), 0.026, 0.07, 0.015, "leg{s}", "elbowA", lean=0.35, n=(0.8, 0.6, 0.1), seed=6)
    on(-0.12, 0.215, (0, 0.6, 1), 0.022, 0.045, 0.012, "leg{s}", "elbowB", BONE3, 0.3, (0.8, 0.6, 0.0), 7)
    on(-0.2, 0.235, (0, -0.4, 1), 0.017, 0.034, 0.01, "leg{s}", "elbowC", BONE3, 0.1, (1, -0.2, 0), 8)
    p = S.limb(0.143, lambda z: 0.19, 0.07)(np.array([0.05]), np.array([0.255]), [0.0])[0]
    guard(b, "knee", p, (0.75, -0.65, 0.2), (0, -0.2, 1), 0.026, 0.045, 0.013, BONE, "hind{s}", 0.12, 9)
    # the guard over each paw: a cuff of three lobes round the front of the wrist
    for tag, bone, x, y, z, R in (("cuff", "leg{s}", 0.17, foreline, 0.118, 0.075), ("hcuff", "hind{s}", 0.15, hindline, 0.105, 0.062)):
        at = S.limb(x, y, R)
        for i, (a, g) in enumerate(((-4, 0.85), (42, 1.0), (88, 1.05), (134, 0.85))):          # degrees from the outer side to the front
            q = math.radians(a); n = np.array([math.cos(q), -math.sin(q), 0.12]); p = at(np.array([q * R]), np.array([z]), [0.0])[0]
            guard(b, f"{tag}{i}", p, n, (0, 0, 1), R * 0.6 * g, R * 0.36 * g, 0.0125, (BONE, BONE3)[i % 2], bone, 0.18, 20 + i)


# ==== the ridge ====================================================================================================================
def crest(s):
    return np.interp(s, [0, 0.1, 0.2, 0.3, 0.42, 0.52, 0.64, 0.76, 0.88, 1.0], [0.68, 0.8, 0.855, 0.8, 0.82, 0.725, 0.71, 0.62, 0.605, 0.545])


def ridge_at(s, f, lift=0.0):
    """The mountain's own surface: s from the withers (0) to the rump (1), f across it from -1 (its -X foot) to 1."""
    y = -0.2 + 0.5 * s; w = np.interp(s, [0, 0.2, 0.5, 0.8, 1], [0.125, 0.152, 0.137, 0.103, 0.06]); foot = np.interp(s, [0, 0.4, 1], [0.535, 0.485, 0.485])
    q = abs(f); z = foot + (crest(s) - foot) * (1 - q ** 1.12)
    slope = (crest(s) - foot) / w; n = unit(math.copysign(slope, f) if q > 0.04 else 0, 0, 1)
    return np.array([w * f, y, z]) + n * lift


def add_ridge(b):
    """A mountain of glowing rock under a skin of dark split stones: the cells of a broken field, each drawn in from its
    neighbours, so that the fire shows in a net of cracks between them."""
    m, c = 26, 15
    S, G = np.linspace(0.02, 0.96, m), np.linspace(-0.96, 0.96, c)
    V = np.array([ridge_at(s, f) for s in S for f in G]); low = V.copy(); low[:, 2] = np.minimum(V[:, 2] - 0.02, 0.49)
    n = m * c; F = []
    for i in range(m - 1):
        for j in range(c - 1):
            q = [i * c + j, i * c + j + 1, i * c + c + j + 1, i * c + c + j]; F += [q, [n + k for k in q[::-1]]]
    rim = [j for j in range(c)] + [i * c + c - 1 for i in range(1, m)] + [(m - 1) * c + j for j in range(c - 2, -1, -1)] + [i * c for i in range(m - 2, 0, -1)]
    F += [[a, n + a, n + d, d] for a, d in zip(rim, rim[1:] + rim[:1])]
    hot = np.clip((np.concatenate([V, V])[:, 2] - 0.53) / 0.2, 0, 1)[:, None]
    b.add("fire", outward((np.vstack([V, low]), F)), None, "body", tint=srgb(LAVA)[None] * (1 - hot) + srgb(LAVA2)[None] * hot, fuse=False, glow=LAVA)
    # the stones: metres along (0.5 m of it) and over (some 0.42) the ridge
    rs = np.random.RandomState(2244); A, B = 0.5, 0.21; seeds = []
    for i in range(8):
        for f in (-0.82, -0.42, 0.0, 0.42, 0.82):
            off = 0.5 if abs(f) == 0.42 else 0.0
            seeds.append(((i + 0.25 + off + rs.uniform(-0.2, 0.2)) * A / 7.6, (f + rs.uniform(-0.09, 0.09)) * B))
    seeds = np.array(seeds)
    for i, p in enumerate(seeds):
        C = [np.array(q, float) for q in ((-0.02, -B * 1.08), (A * 1.03, -B * 1.08), (A * 1.03, B * 1.08), (-0.02, B * 1.08))]
        for j, q in enumerate(seeds):
            if i == j:
                continue
            d = q - p; L = np.linalg.norm(d); d = d / L; far = (p + q) / 2 @ d - 0.0092; new = []
            for a, e in zip(C, C[1:] + C[:1]):
                ia, ie = a @ d <= far, e @ d <= far
                if ia:
                    new.append(a)
                if ia != ie:
                    new.append(a + (e - a) * ((far - a @ d) / ((e - a) @ d)))
            C = new
            if len(C) < 3:
                break
        if len(C) < 3:
            continue
        C = np.array(C); mid = C.mean(0); P = []
        up = 0.008 + 0.011 * rs.rand() * (abs(p[1]) < 0.15)
        for q in C:
            P.append(ridge_at(q[0] / A, np.clip(q[1] / B, -1.08, 1.08), -0.012)); P.append(ridge_at(q[0] / A, np.clip(q[1] / B, -1.08, 1.08), 0.006))
            g = mid + (q - mid) * rs.uniform(0.5, 0.78); P.append(ridge_at(g[0] / A, g[1] / B, 0.006 + up * rs.uniform(0.7, 1.25)))
        b.add(f"stone{i}", hull(P, merge=8), (ROCK, ROCK2, ROCK3, ROCK2)[rs.randint(4)], "body", fuse=False, surface="shell")
    for i, (s, f, size, lean) in enumerate(((0.22, 0.05, 0.085, 0.2), (0.44, 0.1, 0.09, -0.15), (0.56, 0.35, 0.095, 0.2), (0.7, 0.15, 0.1, 0.15), (0.84, 0.2, 0.075, -0.15), (0.35, -0.4, 0.09, 0.2))):
        blaze(b, f"flame{i}", ridge_at(s, f, 0.012), size, "body", lean)
    # stones scattered down its flank
    for i, (s, f, z) in enumerate(((0.3, 1.13, 0.014), (0.5, 1.2, 0.012), (0.68, 1.2, 0.013), (0.4, 1.38, 0.009), (0.8, 1.35, 0.01))):
        for g in (1, -1):
            c = ridge_at(s, 1.0 * g) + np.array([(f - 1) * 0.13 * g, 0, -(f - 1) * 0.1 - 0.0])
            b.add(f"scree{i}{g}", hull([c + rs.normal(size=3) * z * 0.7 for _ in range(9)], merge=4), ROCK2, "body", fuse=False, surface="shell")


def add_smoke(k):
    """The mantle of ash: billows that rise out of the ridge's back and drift away behind, lit from below."""
    b = Bird(k)
    T = [((0.03, 0.055, 0.8), 0.06, GLOWN), ((0.0, 0.1, 0.735), 0.07, GLOWN), ((0.05, 0.14, 0.695), 0.06, GLOWN), ((-0.055, 0.13, 0.715), 0.055, ASH3), ((-0.02, 0.05, 0.725), 0.06, GLOWN), ((0.06, 0.05, 0.735), 0.05, GLOWN), ((-0.04, 0.22, 0.735), 0.06, ASH3), ((0.05, 0.12, 0.84), 0.105, ASH), ((-0.05, 0.09, 0.855), 0.09, ASH2), ((0.0, 0.05, 0.9), 0.08, ASH2), ((0.07, 0.2, 0.88), 0.09, ASH2), ((-0.02, 0.21, 0.85), 0.09, ASH),
         ((0.13, 0.13, 0.8), 0.08, ASH2), ((0.16, 0.22, 0.8), 0.085, ASH), ((0.08, 0.29, 0.8), 0.085, ASH3), ((-0.1, 0.17, 0.79), 0.075, ASH3), ((0.19, 0.3, 0.76), 0.07, ASH2), ((0.07, 0.19, 0.74), 0.085, ASH3), ((0.13, 0.35, 0.735), 0.06, ASH3),
         ((-0.13, 0.08, 0.81), 0.06, ASH), ((0.15, 0.06, 0.855), 0.055, ASH), ((0.0, 0.14, 0.935), 0.06, ASH2), ((0.12, 0.17, 0.915), 0.055, ASH), ((0.2, 0.24, 0.86), 0.05, ASH2), ((-0.08, 0.26, 0.82), 0.055, ASH2), ((0.235, 0.27, 0.8), 0.045, ASH),
         ((0.03, 0.33, 0.77), 0.055, ASH2), ((0.21, 0.35, 0.715), 0.045, ASH3), ((0.11, 0.25, 0.755), 0.05, GLOWN), ((-0.06, 0.02, 0.86), 0.055, ASH)]
    T = [((x + 0.015, y + 0.035, z - 0.012), q, c) for (x, y, z), q, c in T]
    # it leaves the ridge's shoulder and hangs out behind, clear of the lower rocks, which glow under it to the rump
    r.puffs(b, "ash", "body", T)
    b.add("stem", tube([(0.0, 0.05, 0.67), (0.01, 0.1, 0.725), (0.03, 0.17, 0.79)], [0.06, 0.07, 0.08], seg=14), GLOWN, "body")
    b.add("wisp", tube([(0.19, 0.345, 0.728), (0.245, 0.395, 0.712), (0.29, 0.42, 0.728), (0.315, 0.42, 0.768), (0.305, 0.415, 0.793)], [0.055, 0.038, 0.022, 0.011, 0.007], seg=12), ASH, "body")
    C, R = np.array([q[0] for q in T]), np.array([q[1] for q in T])
    def folds(P):
        D = np.sort(np.linalg.norm(P[:, None] - C[None], axis=2) - R[None], axis=1)
        return 0.8 * inside(D[:, 1] - D[:, 0] - 0.0065, 0.009)
    b.paint(folds, "#4C4640", on=["ash"])
    b.build(voxel=0.0095, smooth=2, band=0.02, wband=0.09, name="cloud")


# ==== the mane =====================================================================================================================
MC, MR = np.array([0, -0.225, 0.475]), np.array([0.178, 0.125, 0.222])


def add_mane(b):
    b.add("mane", ell(MC, MR), MANE, "head")
    b.add("nape", ell((0, -0.17, 0.585), (0.14, 0.12, 0.095)), MANE, "head")
    b.add("bib", ell((0, -0.255, 0.35), (0.125, 0.092, 0.13)), MANE, "body")
    rs = np.random.RandomState(44); n = 0
    # rings round the face from the outer edge in, every lock thrown back and away from it
    for q, (ring, count, L, w) in enumerate(((1.28, 20, 0.115, 0.03), (0.98, 18, 0.125, 0.032), (0.7, 15, 0.115, 0.03))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / count + rs.uniform(-0.08, 0.08); ca, sa = math.sin(a), math.cos(a)
            d = np.array([ca * math.sin(ring), -math.cos(ring), sa * math.sin(ring)])
            p, nr = on_ell(MC, MR, d)
            low = max(-sa, 0)
            t = np.array([ca * 0.75, 0.75 - 0.75 * low, sa * 0.6 - 0.35])
            lay(b, f"lock{n}", p, nr, t, L * rs.uniform(0.88, 1.2), w * rs.uniform(0.9, 1.1), (MANE, MANE2, MANE, MANE3)[rs.randint(4)], "head", flick=0.15 if q == 0 else 0.12, sway=rs.uniform(-0.1, 0.1))
            n += 1
    for i, (x, y, z, L) in enumerate(((0.0, -0.23, 0.675, 0.12), (0.055, -0.22, 0.66, 0.12), (0.03, -0.165, 0.685, 0.1), (0.09, -0.165, 0.655, 0.11), (0.115, -0.17, 0.605, 0.12))):     # over the crown, to the ridge
        for g in (1, -1) if x else (1,):
            lay(b, f"nape{i}{g}", (x * g, y, z - 0.008), (x * 4 * g, -0.1, 1), (x * 3 * g, 1, 0.1), L, 0.031, (MANE3, MANE, MANE2)[i % 3], "head", flick=0.12)
    for i, (x, z, L) in enumerate(((0.0, 0.29, 0.115), (0.05, 0.305, 0.11), (0.095, 0.325, 0.105), (0.025, 0.255, 0.1), (0.07, 0.275, 0.095))):      # to a ragged hem between the forelegs
        for g in (1, -1) if x else (1,):
            p, nr = on_ell((0, -0.255, 0.35), (0.125, 0.092, 0.13), (x * g / 0.09, -0.8, (z - 0.35) / 0.13))
            lay(b, f"hem{i}{g}", p, nr, (x * g, 0.1, -1), L, 0.028, (MANE, MANE2, MANE3)[i % 3], "body", flick=0.16)


# ==== the head =====================================================================================================================
def add_head(b):
    A = lambda n, s, c, **kw: b.add(n, hp(s), c, "head", **kw)
    A("skull", ell((0, 0, 0.05), (0.96, 0.98, 0.88)), BROWN2)
    A("cheek", ell((0.5, -0.3, -0.3), (0.46, 0.5, 0.5)), BROWN2, mirror=True)
    A("snout", tube([(0, -0.6, 0.02), (0, -1.05, -0.08), (0, -1.32, -0.18)], [0.52, 0.46, 0.4], seg=18), BROWN2)
    A("pad", ell((0.24, -1.33, -0.36), (0.31, 0.32, 0.26)), BROWN2, mirror=True)
    A("chin", ell((0, -1.12, -0.7), (0.34, 0.36, 0.24)), BROWN2)
    kw = dict(fuse=False, surface="shell")
    A("nose", hull([(-0.3, -1.62, 0.06), (0.3, -1.62, 0.06), (0.1, -1.74, -0.24), (-0.1, -1.74, -0.24), (-0.18, -1.45, 0.16), (0.18, -1.45, 0.16), (-0.25, -1.74, -0.06), (0.25, -1.74, -0.06), (0, -1.4, -0.2)], merge=1), NOSE, **kw)
    for s in (1, -1):
        A(f"lip{s}", outward(tube([(0.0, -1.67, -0.28), (0.02 * s, -1.66, -0.46), (0.24 * s, -1.57, -0.6), (0.46 * s, -1.32, -0.6), (0.58 * s, -1.05, -0.7)], [0.035, 0.045, 0.05, 0.045, 0.02], seg=8, per=5)), INK, fuse=False)
    for i, (x, L) in enumerate(((0.0, 0.5), (0.17, 0.42), (0.32, 0.36))):
        A(f"beard{i}", lick([(x, -1.18 + x * 0.4, -0.8), (x * 1.1, -1.2 + x * 0.4, -0.98), (x * 1.25, -1.08 + x * 0.4, -0.84 - L)], [0.17, 0.15, 0.01], (0, 1, 0), 0.6), BROWN if i % 2 else BROWN2, fuse=False, mirror=i > 0)
    A("ear", ell((1.05, 0.2, 0.5), (0.3, 0.16, 0.34), rot=(0, 35, 0), sub=3), BROWN, fuse=False, mirror=True)
    A("earin", ell((1.1, 0.07, 0.5), (0.18, 0.1, 0.22), rot=(0, 35, 0), sub=3), MANE2, fuse=False, mirror=True)


def add_crown(b):
    """The crown: one plate of bone bent round the brow, five points standing from it, and a blade down each cheek."""
    size = []
    def bent(R, back=0.12):
        def at(u, v, l):
            size.append(len(u)); a = u / R
            y = -np.cos(a) * (R * 0.98 + l) + back * np.clip(v - 0.5, 0, 9) ** 1.3 - 0.06 * np.clip(0.45 - v, 0, 1) * np.cos(a)
            return HC + np.stack([np.sin(a) * (R + l), y, v], 1) * HS
        return at
    def bone(name, at, O, lift, thick, mirror=False, fine=0.16):
        size.clear(); V, F = cutout(at, O, lift, thick, fine); n = size[0]
        C = np.tile(srgb(BONE2), (len(V), 1)); z = np.clip(((V[:n, 2] - HC[2]) / HS - 0.3) / 1.6, 0, 1)[:, None]; C[:n] = srgb(BONE) * (0.92 + 0.12 * z)
        b.add(name, (V, F), None, "head", tint=C, fuse=False, mirror=mirror, surface="shell")
    at = bent(1.12)
    half = [(0.0, 0.06), (0.17, 0.12), (0.42, 0.33), (0.78, 0.44), (1.12, 0.42), (1.42, 0.66), (1.66, 1.02), (1.68, 1.42), (1.4, 1.1), (1.16, 0.98), (1.14, 1.3), (1.0, 1.72), (0.78, 1.36), (0.68, 1.06), (0.46, 0.98), (0.36, 1.24), (0.27, 1.5), (0.0, 2.02)]
    bone("crown", at, half + [(-u, v) for u, v in half[-2:0:-1]], 0.09, 0.15)
    side = bent(1.24, 0.0)
    bone("blade", side, [(0.98, 0.0), (1.3, 0.2), (1.74, 0.26), (1.6, -0.1), (1.78, -0.42), (1.48, -0.56), (1.3, -0.95), (1.02, -1.42), (0.98, -0.95), (1.05, -0.6), (0.9, -0.32)], 0.09, 0.14, mirror=True)
    gem = lambda u, v, w, t, lean=0.0: [(u, v - t), (u + w, v - t * 0.05), (u + lean, v + t), (u - w, v + t * 0.05)]
    st = dict(fuse=False, glow=EMBER)
    for i, (u, v, w, t) in enumerate(((0, 0.72, 0.12, 0.25), (0, 1.2, 0.06, 0.13))):
        b.add(f"gem{i}", cutout(at, gem(u, v, w, t), 0.135, 0.06, 0.2), EMBER, "head", **st)
    for i, (u, v, w, t, q) in enumerate(((0.13, 1.5, 0.05, 0.12, 0.0), (0.3, 0.68, 0.07, 0.15, 0.06), (0.64, 0.78, 0.075, 0.15, 0.08), (0.92, 1.1, 0.06, 0.14, 0.05))):
        b.add(f"gems{i}", cutout(at, gem(u, v, w, t, q), 0.135, 0.06, 0.2), EMBER, "head", mirror=True, **st)
    for i, (u, v, w, t, q) in enumerate(((1.2, -0.14, 0.07, 0.2, -0.05), (1.26, -0.46, 0.065, 0.13, 0.04), (1.16, -0.72, 0.055, 0.11, 0.02))):
        b.add(f"mark{i}", cutout(side, gem(u, v, w, t, q), 0.135, 0.06, 0.2), EMBER, "head", mirror=True, **st)


def add_breastplate(b, tree):
    """Splinters of bone splayed over the breast, out of one stem."""
    at = Skin(tree).front()
    for i, (x, z, d, L, w) in enumerate(((0.0, 0.282, (0.0, -1), 0.046, 0.019), (0.022, 0.292, (0.8, 0.7), 0.072, 0.015), (0.03, 0.279, (1, 0.22), 0.07, 0.0145), (0.026, 0.265, (0.95, -0.2), 0.048, 0.012), (0.0, 0.297, (0.05, 1), 0.036, 0.017))):
        d = np.array(d) / np.linalg.norm(d); s = np.array((-d[1], d[0])); o = np.array((x, z))
        O = [o - d * 0.02, o + s * w + d * L * 0.25, o + d * L + s * w * 0.3, o - s * w * 0.8 + d * L * 0.2]
        b.add(f"splint{i}", cutout(at, [tuple(q) for q in O], 0.028 + 0.002 * i, 0.03, 0.02), (BONE, BONE3)[i % 2], "body", fuse=False, mirror=x > 0, surface="shell")


def add_tail(b):
    P = [(0.0, 0.27, 0.47), (0.04, 0.35, 0.42), (0.1, 0.392, 0.31), (0.17, 0.4, 0.232), (0.235, 0.382, 0.24)]
    b.add("tail", outward(tube(P, [0.042, 0.032, 0.027, 0.0245, 0.023], seg=12, per=6)), BROWN, "tail", fuse=False)
    o = np.array(P[-1]); s = unit(*np.cross((0, 0, 1.0), r.CAM))
    for i, (a, L, w, c, y) in enumerate(((0.0, 0.17, 0.034, GLOWN, 0.0), (0.5, 0.12, 0.03, MANE2, 0.014), (-0.55, 0.115, 0.03, MANE, 0.014), (0.22, 0.13, 0.028, MANE, -0.016), (-0.2, 0.1, 0.028, MANE2, -0.018), (0.95, 0.075, 0.024, MANE, 0.0), (-0.95, 0.07, 0.024, MANE2, 0.0))):
        d = unit(*(np.array([0.1, 0, 1]) + s * a)); q = o + r.CAM * y * -1
        b.add(f"tuft{i}t", lick([q - d * 0.02, q + d * L * 0.3 + s * a * 0.012, q + d * L * 0.65 - s * 0.006, q + d * L + s * 0.012], [0.016, w, w * 0.62, 0.0015], r.CAM, 0.8), c, "tail", fuse=False)
    blaze(b, "ember", o + r.CAM * 0.028 + (0, 0, 0.03), 0.09, "tail", 0.15)


def look(u, v):
    q = np.hypot((u + 0.1) / 0.9, (v + 0.1) / 0.85)
    C = np.tile(srgb("#FF6A14"), (len(u), 1)); C[q < 0.8] = srgb("#FFA024"); C[q < 0.5] = srgb("#FFE36A")
    return C


EYE = [(-1.0, -0.62), (-0.5, -0.08), (0.05, 0.34), (0.55, 0.66), (1.0, 0.82), (0.98, 0.1), (0.62, -0.55), (0.05, -0.88), (-0.55, -0.92)]


def enkaiou(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_smoke(k)
    add_body(b); add_head(b); add_mane(b)
    tree = b.skin(0.0095)
    add_guards(b, tree); add_breastplate(b, tree); add_ridge(b); add_crown(b); add_tail(b)
    b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.05)
    E = []
    for s in (1, -1):
        n = unit(0.42 * s, -0.9, 0.05); p = h(0.44 * s, -0.92, 0.1)
        E.append((steady(k, p, n, reach=0.0025), n))
    def lay_(state):
        lay_eyes(k, state, E, (0.0315, 0.0225), EYE, look, BROWN2, INK if state in ("Open", "Fierce") else "#E8822E", rimwide=1.3, shut=1.0, line=0.2 if state == "Squeeze" else 0.3)     # shut, the fire shows along the lid
        r.glass(b, state, E, (0.0315, 0.0225), EYE, look)
    r.states(b, lay_)
    k.export(out)


if __name__ == "__main__":
    enkaiou(*args())
