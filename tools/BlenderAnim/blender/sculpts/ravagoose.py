# Ravagoose (No. 2335 of our own, grown from Zangoose) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ravagoose.py -- <the export's Ravagoose.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2335-Ravagoose.jpg) and its three views: Zangoose grown into a
# fighter: a tall, hunched, white furred beast, its head carried low before a high back, great arms hanging forward to
# paws with four long wine-dark claws each, bent legs set wide, and a thick tail that swings up behind it. Zangoose's one
# red scar has become a coat of them: broken stripes slanting down from the spine, across the shoulders, the forearms and
# the thighs and round the tail, and a star of a scar about one eye. Its ears are upright and end in black tufts.
# The skeleton is Zangoose's, a tenth larger: body (0, 0, 0.358), arms (0.108, -0.011, 0.448), head (0, -0.022, 0.515), ears
# (0.054, -0.011, 0.672), legs (0.076, 0.011, 0.224), tail (0, 0.086, 0.269).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

beast = sibling("raitenko")
Bird, Skin, beast_paw, zig = beast.Bird, beast.Skin, beast.beast_paw, beast.zig
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
lock = sibling("lancerow").lock
normals = sibling("atlascross").normals
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

WHITE, SHADE, LOCK, RED = "#EAE2D8", "#BDAEA6", "#DDD3C9", "#A62F3C"
CLAW, CLAW_LIT, TUFT, EARIN, NOSE = "#43121F", "#8A3348", "#2B2224", "#9A6660", "#5E3D3E"
IRIS, INK, LIP, TOOTH, GUM = "#B5545C", "#1C1012", "#3A2224", "#FBF6EA", "#6A2A34"

HC = np.array([0, -0.172, 0.632])
TAIL = [(0.0, 0.07, 0.285), (0.045, 0.17, 0.212), (0.13, 0.262, 0.2), (0.205, 0.312, 0.285), (0.222, 0.305, 0.405), (0.22, 0.295, 0.525), (0.245, 0.308, 0.632), (0.32, 0.345, 0.725)]
TAILR = [0.052, 0.066, 0.078, 0.085, 0.086, 0.077, 0.05, 0.005]


def lay(b, name, p, n, d, L, w, colour, bone, flick=0.12, mirror=False, sunk=0.5):
    """A point of fur lying on the coat, its root sunk, its tip lifting clear."""
    p, n = np.array(p, float), unit(*n); d = np.array(d, float); d = unit(*(d - n * (n @ d)))
    b.add(name, lock(p - d * L * 0.25 - n * w * sunk * 0.6, d + n * 0.05, L * 1.2, w * 1.7, w * 1.1, up=n, flick=flick), colour, bone, fuse=False, mirror=mirror)


def build_worn(b, names, **kw):
    """The bird's build, after which the loose pieces whose names begin so bend with the skin they lie on: each of their
    points takes the weights of the fused point nearest it. On one bone each, marks laid on a body that bends sink into it."""
    k = b.k; loose = [p for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(**kw); P, _, W = k.surfaces[kw.get("name") or k.name]; at = len(P)
    kd = KDTree(at)
    for i, v in enumerate(P.tolist()):
        kd.insert(v, i)
    kd.balance()
    for p in loose:
        m = len(p["V"])
        if p["name"].startswith(tuple(names)):
            for i in range(m):
                w = W[kd.find(p["V"][i].tolist())[1]]; w = w / w.sum(); o = np.argsort(-w, kind="stable")[:4]
                for g in ob.vertex_groups:
                    g.remove([at + i])
                for g in o.tolist():
                    if w[g] > 0.01:
                        ob.vertex_groups[g].add([at + i], float(w[g]), "REPLACE")
        at += m
    return ob


def claw(b, name, P, R, bone, axis, mirror=True, f=0.8):
    V, F = lick(P, R, axis, f); n = normals(V, F) @ unit(0.3, -0.45, 0.85)
    c = smoothstep(0.45, 0.95, n)[:, None]
    b.add(name, (V, F), None, bone, tint=srgb(CLAW) * (1 - c) + srgb(CLAW_LIT) * c, fuse=False, mirror=mirror, surface="shell")


def add_body(b):
    b.add("pelvis", ell((0, 0.035, 0.275), (0.122, 0.108, 0.098)), WHITE, "body")
    b.add("belly", ell((0, 0.006, 0.375), (0.122, 0.106, 0.12)), WHITE, "body")
    b.add("chest", ell((0, -0.038, 0.5), (0.152, 0.118, 0.112)), WHITE, "body")
    b.add("hump", ell((0, 0.03, 0.55), (0.142, 0.122, 0.122), rot=(-18, 0, 0)), WHITE, "body")
    b.add("small", ell((0, 0.06, 0.42), (0.115, 0.085, 0.13), rot=(8, 0, 0)), WHITE, "body")
    b.add("pec", ell((0.062, -0.108, 0.515), (0.07, 0.045, 0.052)), WHITE, "body", mirror=True)
    b.add("neck", tube([(0, 0.0, 0.59), (0, -0.07, 0.612), HC + (0, 0.02, -0.005)], [0.108, 0.1, 0.086]), WHITE, "head")
    # bent legs, set wide: a great thigh thrown forward, the hock behind, a broad foot
    b.add("thigh", ell((0.104, 0.004, 0.235), (0.08, 0.1, 0.118), rot=(14, 0, 8)), WHITE, "leg{s}", mirror=True)
    b.add("shank", tube([(0.118, -0.02, 0.19), (0.136, 0.012, 0.125), (0.142, 0.028, 0.085), (0.142, 0.0, 0.04)], [0.068, 0.05, 0.041, 0.042]), WHITE, "leg{s}", mirror=True)
    beast_paw(b, "foot", "leg{s}", WHITE, CLAW, (0.146, -0.028, 0.0), (0.056, 0.078, 0.038), toes=3, claws=0)
    for i, (x, y) in enumerate(((0.108, -0.088), (0.146, -0.102), (0.184, -0.088))):
        d = unit((x - 0.146) * 5, -1, 0); q = np.array([x, y, 0.029])
        claw(b, f"toenail{i}", [q - d * 0.012, q + d * 0.018 + (0, 0, 0.004), q + d * 0.036 - (0, 0, 0.007), q + d * 0.048 - (0, 0, 0.027)], [0.0125, 0.0135, 0.0095, 0.0012], "leg{s}", (1, 0, 0))
    b.add("tail", tube(TAIL, TAILR, seg=22), WHITE, "tail")
    # the shade its shape throws: under the breast, down the belly, inside the legs, under the tail
    b.paint(lambda P: 0.85 * smoothstep(0.035, -0.01, np.abs(P[:, 0]) - 0.105) * smoothstep(0.47, 0.44, P[:, 2] + 0.03 * np.cos(P[:, 0] * 45)) * smoothstep(0.02, -0.03, P[:, 1]), SHADE, on=["belly", "pelvis", "small", "chest", "pec"])
    b.paint(lambda P: 0.85 * smoothstep(0.1, 0.075, np.abs(P[:, 0])) * smoothstep(0.31, 0.25, P[:, 2]), SHADE, on=["thigh", "pelvis", "shank"])
    b.paint(lambda P: 0.6 * smoothstep(0.128, 0.112, np.abs(P[:, 0])) * smoothstep(0.2, 0.16, P[:, 2]), SHADE, on=["shank", "thigh"])
    b.paint(lambda P: 0.75 * smoothstep(0.2, 0.13, P[:, 2]), SHADE, on=["tail"])


# ---- the arms, a mesh of their own ---------------------------------------------------------------------------------------
PAW = np.array([0.168, -0.176, 0.3])


def add_arms(b):
    b.add("delt", ell((0.152, -0.012, 0.525), (0.07, 0.078, 0.086), rot=(0, 18, 0)), WHITE, "arm{s}", mirror=True)
    b.add("upper", tube([(0.15, -0.01, 0.52), (0.196, 0.006, 0.45), (0.21, 0.008, 0.385)], [0.066, 0.061, 0.054]), WHITE, "arm{s}", mirror=True)
    b.add("fore", tube([(0.21, 0.008, 0.385), (0.202, -0.07, 0.345), PAW + (0.006, 0.02, 0.006)], [0.06, 0.067, 0.056]), WHITE, "arm{s}", mirror=True)
    b.add("paw", ell(PAW, (0.054, 0.05, 0.042), rot=(-18, 0, 0)), WHITE, "arm{s}", mirror=True)
    for i, (x, z, L) in enumerate(((-0.046, -0.006, 0.105), (-0.017, 0.012, 0.14), (0.016, 0.012, 0.145), (0.045, -0.004, 0.125))):
        q = PAW + (x, -0.036 + 5 * x * x, z)
        b.add(f"finger{i}", ell(q, (0.0185, 0.026, 0.021)), WHITE, "arm{s}", mirror=True)
        d = unit(x * 4.2, -1, -0.28); down = np.array([0, 0, -1.0]); p = q + d * 0.012
        claw(b, f"claw{i}", [p - d * 0.01, p + d * L * 0.3 + (0, 0, 0.004), p + d * L * 0.56 + down * L * 0.17, p + d * L * 0.72 + down * L * 0.46, p + d * L * 0.74 + down * L * 0.78], np.array([0.0145, 0.0175, 0.0145, 0.0088, 0.001]) * (L / 0.14) ** 0.4, "arm{s}", (1, 0, 0))
    b.paint(lambda P: 0.8 * inside(P[:, 2] - 0.312 - 0.3 * (P[:, 1] + 0.17), 0.02), SHADE, on=["fore", "paw", "finger"])
    b.paint(lambda P: 0.7 * smoothstep(0.16, 0.14, np.abs(P[:, 0])) * inside(P[:, 2] - 0.5, 0.02) * (P[:, 1] > -0.1), SHADE, on=["upper", "delt", "fore"])
    # fur off the elbow, the wrist and the shoulder
    for i, (p, n, d, L, w) in enumerate((((0.24, 0.03, 0.4), (0.6, 0.8, 0), (0.1, 0.6, -0.8), 0.075, 0.022), ((0.232, 0.04, 0.36), (0.4, 0.8, -0.3), (0.05, 0.8, -0.6), 0.085, 0.024), ((0.21, 0.035, 0.335), (0.1, 0.6, -0.8), (0.0, 0.9, -0.35), 0.075, 0.023),
                                       ((0.205, -0.03, 0.3), (0.1, 0.1, -1), (0.05, 0.9, -0.5), 0.065, 0.021), ((0.2, -0.095, 0.282), (0.1, 0.1, -1), (0.05, 0.9, -0.5), 0.055, 0.019), ((0.18, 0.05, 0.56), (0.5, 0.8, 0.2), (0.35, 0.5, -0.8), 0.075, 0.023), ((0.205, 0.035, 0.5), (0.8, 0.6, 0), (0.3, 0.4, -0.85), 0.07, 0.022))):
        lay(b, f"armfur{i}", p, n, d, L, w, WHITE if i % 3 else LOCK, "arm{s}", flick=0.16, mirror=True, sunk=0.6)


def arm_marks(b, tree):
    S = Skin(tree); side = S.of(lambda y, z: (np.array([0.5, y, z]), np.array([-1.0, 0, 0])))
    st = dict(fuse=False, mirror=True)
    for i, r in enumerate(((0.052, 0.545, -0.076, 0.5, 0.0155, 1, 4), (0.03, 0.455, -0.035, 0.425, 0.0125, -1, 3))):
        b.add(f"armstripe{i}", cutout(side, zig(*r[:5], amp=0.011, steps=r[6], flip=r[5]), 0.0045, 0.012, 0.018), RED, "arm{s}", **st)
    # round the forearm: from the top over its outer side
    a, e = np.array([0.206, -0.03, 0.365]), PAW; d = unit(*(e - a)); x = np.array([1.0, 0, 0]); x = unit(*(x - d * (x @ d))); y = np.cross(d, x); y = y if y[2] > 0 else -y
    ring = S.of(lambda u, v: (a + d * v + (x * math.cos(u / 0.06) + y * math.sin(u / 0.06)) * 0.2, -(x * math.cos(u / 0.06) + y * math.sin(u / 0.06))))
    for i, r in enumerate(((0.125, 0.035, -0.045, 0.05, 0.0125, 1, 4), (0.12, 0.085, -0.03, 0.105, 0.0115, -1, 4))):
        b.add(f"forestripe{i}", cutout(ring, zig(*r[:5], amp=0.009, steps=r[6], flip=r[5]), 0.0045, 0.012, 0.018), RED, "arm{s}", **st)


# ---- the scars of the trunk, the legs and the tail ----------------------------------------------------------------------------
def back_ray(u, v):
    """u: metres round from the spine toward +X; v: up it, over the hump's top from 0.56 on."""
    a = u / 0.125; e = max(v - 0.555, 0) / 0.125; c = np.array([0, 0.012, min(v, 0.555)])
    d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
    return c + d * 0.205, -d


def tail_skin():
    L = spline(TAIL, n=160); r = np.interp(np.linspace(0, 1, 160), np.linspace(0, 1, len(TAILR)), TAILR); T, A, B = frames(L, face=(0.52, -0.85, 0.17))
    def at(a, t, lift):
        """a: degrees round from what faces the front camera; t: how far along, 0 to 1."""
        a, t, lift = np.radians(np.ravel(a)), np.ravel(t) * 159, np.ravel(lift); g = lambda M: np.stack([np.interp(t, np.arange(160), M[:, j]) for j in range(3)], 1)
        return g(L) + (g(B) * np.cos(a)[:, None] + g(A) * np.sin(a)[:, None]) * (np.interp(t, np.arange(160), r) + lift)[:, None]
    return at, T


def add_marks(b, tree):
    S = Skin(tree); st = dict(fuse=False, mirror=True)
    at = S.of(back_ray)
    for i, (u0, z0, u1, z1, w, n) in enumerate(((0.006, 0.675, 0.15, 0.585, 0.0165, 5), (0.012, 0.61, 0.185, 0.49, 0.019, 6), (0.07, 0.522, 0.175, 0.425, 0.0145, 4), (0.012, 0.535, 0.075, 0.468, 0.0145, 3),
                                               (0.012, 0.462, 0.165, 0.345, 0.0175, 5), (0.012, 0.385, 0.13, 0.3, 0.015, 4), (0.105, 0.325, 0.19, 0.275, 0.0105, 3))):
        b.add(f"scar{i}", cutout(at, zig(u0, z0, u1, z1, w, amp=0.012, steps=n, flip=(-1) ** i), 0.0045, 0.012, 0.02), RED, "body", **st)
    at = S.of(lambda y, z: (np.array([0.4, y, z]), np.array([-1.0, 0, 0])))                       # on the neck and the hump's side
    for i, r in enumerate(((-0.012, 0.67, -0.052, 0.585, 0.0135, 1, 4), (0.05, 0.668, 0.022, 0.592, 0.0125, -1, 4))):
        b.add(f"neckscar{i}", cutout(at, zig(*r[:5], amp=0.009, steps=r[6], flip=r[5]), 0.0045, 0.012, 0.018), RED, "body", **st)
    at = S.limb(0.104, 0.0, 0.08)
    for i, (u0, z0, u1, z1, w, n) in enumerate(((-0.095, 0.285, 0.055, 0.255, 0.0155, 5), (-0.09, 0.228, 0.035, 0.2, 0.013, 4))):
        b.add(f"legscar{i}", cutout(at, zig(u0, z0, u1, z1, w, amp=0.01, steps=n), 0.0045, 0.012, 0.018), RED, "leg{s}", **st)
    at = S.front()
    for i, (x0, z0, x1, z1, w) in enumerate(((0.118, 0.548, 0.07, 0.497, 0.0105),)):
        b.add(f"breast{i}", cutout(at, zig(x0, z0, x1, z1, w, amp=0.008, steps=3), 0.0045, 0.012, 0.018), RED, "body", **st)
    # round the tail: broken rings, wide ones where it is thickest
    at, _ = tail_skin(); a = np.linspace(-180, 180, 41)
    for i, (t, w, tooth, k) in enumerate(((0.7, 0.026, 0.021, 7), (0.565, 0.02, 0.016, 6), (0.44, 0.0185, 0.015, 6), (0.325, 0.0155, 0.012, 5), (0.23, 0.013, 0.01, 5))):
        z = 2 * np.abs(2 * ((a / 360 * k) % 1) - 1) - 1; z2 = 2 * np.abs(2 * ((a / 360 * k + 0.22) % 1) - 1) - 1
        lean = 0.018 * np.sin(np.radians(a + 40 * i)); wide = w * (1 + 0.18 * np.sin(np.radians(2 * a + 70 * i)))
        lo, hi = t - wide + tooth * z * 0.7 + lean, t + wide + tooth * z2 + lean
        n = len(a) - 1; G = np.stack([at(a[:-1], lo[:-1], np.full(n, -0.006)), at(a[:-1], lo[:-1], np.full(n, 0.0045)), at(a[:-1], (lo + hi)[:-1] / 2, np.full(n, 0.005)), at(a[:-1], hi[:-1], np.full(n, 0.0045)), at(a[:-1], hi[:-1], np.full(n, -0.006))], 1)
        F = [[i_ * 5 + j, i_ * 5 + (j + 1) % 5, ((i_ + 1) % n) * 5 + (j + 1) % 5, ((i_ + 1) % n) * 5 + j] for i_ in range(n) for j in range(5)]
        b.add(f"ring{i}", outward((G.reshape(-1, 3), F)), RED, "tail", fuse=False)


# ---- fur: it lies back, and only its points break the outline ------------------------------------------------------------------
def add_fur(b, tree):
    S = Skin(tree); at = S.of(back_ray); n = 0
    for r, (u, zs, L, w) in enumerate(((0.0, np.linspace(0.69, 0.33, 11), 0.075, 0.021), (0.045, np.linspace(0.685, 0.6, 3), 0.07, 0.019))):
        for j, z in enumerate(zs):
            for s in ((1, -1) if u else (1,)):
                p, q, o = at([u, u, u], [z, z - 0.03, z], [0, 0, 0.05]); m = np.array([s, 1, 1.0]); nr, d = unit(*(o - p)), unit(*(q - p))
                lay(b, f"backfur{n}", p * m, nr * m, (d + np.array([0.12 * math.sin(3 * j), 0, 0])) * m, L * (1 + 0.2 * math.sin(2.3 * j + r)), w, (WHITE, LOCK, WHITE)[(j + r) % 3], "body", flick=0.24, sunk=0.7); n += 1
    # the breast's ruff, hanging under the throat to a point
    fr = S.of(lambda u, v: (np.array([u, -0.178, v]), np.array([0, 1.0, 0])))
    for i, (x, z, L, w) in enumerate(((0.0, 0.51, 0.085, 0.022), (0.03, 0.522, 0.075, 0.02), (0.058, 0.537, 0.065, 0.018), (0.015, 0.545, 0.075, 0.021), (0.045, 0.555, 0.065, 0.019), (0.085, 0.555, 0.055, 0.016))):
        for s in ((1, -1) if x else (1,)):
            p, o = fr([x, x], [z, z], [0, 0.05])
            lay(b, f"ruff{i}{s}", p * (s, 1, 1), unit(*(o - p)), (x * -1.5 * s, -0.12, -1), L, w, WHITE if i % 2 == 0 else LOCK, "body", flick=0.1, sunk=0.5)
    for i, (p, nr, d, L, w) in enumerate((((0.168, 0.05, 0.215), (0.7, 0.7, 0), (0.15, 0.6, -0.8), 0.06, 0.016), ((0.145, 0.085, 0.19), (0.4, 0.9, 0), (0.1, 0.6, -0.8), 0.065, 0.017), ((0.12, 0.085, 0.17), (0.1, 1, 0), (0.0, 0.6, -0.8), 0.055, 0.016), ((0.17, 0.055, 0.105), (0.4, 0.8, 0), (0.1, 0.8, -0.6), 0.04, 0.012), ((0.15, 0.066, 0.1), (0.0, 0.9, 0), (0.0, 0.8, -0.6), 0.04, 0.012))):
        lay(b, f"legfur{i}", p, nr, d, L, w, WHITE if i % 2 else LOCK, "leg{s}", flick=0.15, mirror=True, sunk=0.6)
    # the tail's: from its under side and its tip, all toward its end
    at, T = tail_skin(); n = 0
    for t, L, w, angs in ((0.16, 0.06, 0.017, (165, 200)), (0.22, 0.065, 0.018, (150, 185, 225)), (0.29, 0.065, 0.018, (165, 205, 95)), (0.385, 0.065, 0.018, (150, 185, 225, 90)), (0.51, 0.06, 0.018, (165, 205, 95, 275)), (0.63, 0.06, 0.018, (150, 185, 225, 90, 270)), (0.745, 0.075, 0.022, (165, 215, 115, 65, 265)), (0.83, 0.085, 0.022, (190, 140, 90, 240, 290)), (0.9, 0.075, 0.018, (165, 95, 230))):
        for a in angs:
            p, o = at([a, a], [t, t], [0, 0.05]); d = T[int(t * 159)]
            lay(b, f"tailfur{n}", p, unit(*(o - p)), d + unit(*(o - p)) * 0.05, L * (1 + 0.15 * math.sin(2.1 * n)), w, (WHITE, WHITE, LOCK)[n % 3], "tail", flick=0.2, sunk=0.6); n += 1


# ---- the head ---------------------------------------------------------------------------------------------------------------------
def add_head(b):
    st = dict(bone="head")
    b.add("skull", ell(HC, (0.093, 0.092, 0.084)), WHITE, **st)
    b.add("cheek", ell(HC + (0.05, 0.01, -0.026), (0.052, 0.062, 0.054)), WHITE, mirror=True, **st)
    b.add("muzzle", tube([HC + (0, -0.05, -0.018), HC + (0, -0.105, -0.032), HC + (0, -0.15, -0.043)], [0.058, 0.0435, 0.03]), WHITE, **st)
    b.add("jaw", tube([HC + (0, -0.03, -0.058), HC + (0, -0.09, -0.066), HC + (0, -0.13, -0.067)], [0.044, 0.031, 0.0205]), WHITE, **st)
    b.add("brow", tube([HC + (0.016, -0.094, 0.012), HC + (0.042, -0.086, 0.032), HC + (0.072, -0.056, 0.047)], [0.0125, 0.0165, 0.0125]), WHITE, mirror=True, **st)
    b.add("nose", ell(HC + (0, -0.177, -0.035), (0.0215, 0.0165, 0.016)), NOSE, fuse=False, surface="shell", **st)
    b.add("noselit", ell(HC + (0.003, -0.188, -0.026), (0.0095, 0.004, 0.004), sub=2), "#97716F", fuse=False, surface="shell", **st)
    # upright ears, hollow and dark inside, a black tuft at each point
    a, m, t = np.array([0.062, -0.128, 0.69]), np.array([0.086, -0.12, 0.742]), np.array([0.108, -0.112, 0.79])
    face = unit(0.42, -0.9, 0.05)
    b.add("ear", outward(lick([a - (0.004, -0.008, 0.018), a + (0, 0, 0.01), m, t], [0.034, 0.0385, 0.028, 0.0065], face, 0.52)), WHITE, "ear{s}", fuse=False, mirror=True)
    b.add("earin", outward(lick([p + face * 0.0135 for p in (a + (0.002, 0, 0.002), a + (0.004, 0, 0.018), m, t - (0.004, 0, 0.006))], [0.0205, 0.0255, 0.0175, 0.003], face, 0.36)), EARIN, "ear{s}", fuse=False, mirror=True)
    for i, (o, d, L, r) in enumerate((((0, 0, -0.02), (0.36, 0.1, 1), 0.08, 0.0145), ((-0.006, 0.0, -0.026), (0.12, 0.1, 1), 0.058, 0.0115), ((0.005, 0.003, -0.03), (0.7, 0.2, 1), 0.056, 0.011))):
        d = unit(*d); p = t + np.array(o)
        b.add(f"tuft{i}", outward(lick([p - d * 0.012, p + d * L * 0.3, p + d * L * 0.65 + (0.003, 0, 0), p + d * L], [r * 0.7, r, r * 0.6, 0.001], face, 0.6)), TUFT, "ear{s}", fuse=False, mirror=True)
    for i, (o, d, L) in enumerate((((-0.02, -0.018, 0.0), (0.5, -0.2, 1), 0.04), ((-0.005, -0.022, -0.004), (0.35, -0.2, 1), 0.045))):
        lay(b, f"earfur{i}", a + o, face, d, L, 0.0115, WHITE, "ear{s}", flick=0.08, mirror=True, sunk=0.2)
    # fur off the cheeks, and a crown of it between the ears
    for i, (o, nr, d, L, w) in enumerate((((0.088, 0.004, 0.006), (1, -0.4, 0.2), (0.55, 0.9, 0.05), 0.07, 0.02), ((0.093, -0.002, -0.026), (1, -0.4, 0), (0.6, 0.8, -0.35), 0.075, 0.021), ((0.08, -0.018, -0.055), (0.8, -0.5, -0.4), (0.5, 0.6, -0.75), 0.07, 0.02), ((0.05, -0.02, -0.078), (0.4, -0.4, -0.9), (0.3, 0.5, -0.9), 0.055, 0.018))):
        lay(b, f"cheekfur{i}", HC + o, nr, d, L, w, WHITE if i % 2 == 0 else LOCK, "head", flick=0.14, mirror=True, sunk=0.55)
    for i, (x, y) in enumerate(((0, -0.03), (0.026, -0.018), (-0.026, -0.018), (0.012, 0.008), (-0.014, 0.01))):
        lay(b, f"crown{i}", HC + (x, y, 0.08), (x * 4, -0.2, 1), (x * 6, 0.9, 0.35), 0.055, 0.016, (WHITE, LOCK)[i % 2], "head", flick=0.18, sunk=0.6)


def add_face(b, tree):
    S = Skin(tree); st = dict(fuse=False)
    side = S.of(lambda y, z: (np.array([0.35, y - 0.05, z]), unit(-1, 0.143, 0)))
    c = lambda dy, dz: (HC[1] + dy, HC[2] + dz)
    # the snarl: gum and teeth drawn back along each side of the muzzle, a dark lip round it
    lip = [c(-0.155, -0.056), c(-0.13, -0.05), c(-0.105, -0.044), c(-0.082, -0.034), c(-0.058, -0.03), c(-0.05, -0.044), c(-0.06, -0.061), c(-0.085, -0.066), c(-0.115, -0.066), c(-0.145, -0.065)]
    b.add("lip", cutout(side, lip, 0.0036, 0.01, 0.014), LIP, "head", mirror=True, **st)
    for i, (y, w, h) in enumerate(((-0.13, 0.0092, 0.0165), (-0.111, 0.0098, 0.0125), (-0.0915, 0.0098, 0.0125), (-0.072, 0.0098, 0.0125))):
        z = np.interp(y, [-0.155, -0.13, -0.105, -0.082, -0.058], [-0.056, -0.05, -0.044, -0.034, -0.03]) - 0.0035
        b.add(f"tooth{i}", cutout(side, [c(y - w, z - 0.0005), c(y + w, z + 0.001), c(y, z - h)], 0.0062, 0.008, 0.02), TOOTH, "head", mirror=True, surface="shell", **st)

    # the star of a scar round the +X eye
    n = unit(0.62, -0.78, 0.1); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); p = EYE
    star = S.of(lambda u, v: (p + x * u + y * v + n * 0.2, -n))
    pts = [(-0.05, -0.012), (-0.028, 0.012), (-0.036, 0.058), (-0.012, 0.03), (0.01, 0.024), (0.034, 0.045), (0.031, 0.021), (0.066, 0.026), (0.04, 0.003), (0.052, -0.014), (0.03, -0.014), (0.034, -0.05), (0.014, -0.025), (-0.02, -0.024)]
    b.add("star", cutout(star, pts, 0.0032, 0.01, 0.013), RED, "head", **st)


# ---- the eyes -------------------------------------------------------------------------------------------------------------------
EYE = HC + np.array([0.0555, -0.077, 0.004])
CUT = [(-1.0, -0.72), (-0.5, -0.2), (0.0, 0.22), (0.55, 0.62), (1.0, 0.72), (0.96, 0.05), (0.6, -0.6), (0.05, -0.92), (-0.55, -0.98)]


def look(u, v):
    c = np.tile(srgb("#FAF3EA"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.6, (v + 0.2) / 0.76)
    c[q < 1] = srgb(IRIS); c[(q > 0.82) & (q < 1)] = srgb("#5A2026"); c[np.hypot((u + 0.02) / 0.27, (v + 0.2) / 0.42) < 1] = srgb(INK)
    c[np.hypot((u + 0.2) / 0.15, (v + 0.02) / 0.17) < 1] = srgb("#FFFFFF")
    return c


def add_eyes(b):
    k = b.k; n = unit(0.62, -0.78, 0.1)
    E = [(steady(k, EYE * (s, 1, 1), n * (s, 1, 1), reach=0.0022), n * (s, 1, 1)) for s in (1, -1)]
    def layer(state):
        open_ = state in ("Open", "Fierce")
        lay_eyes(k, state, E[:1], (0.0275, 0.0215), CUT, look, WHITE if open_ else "#B43C49", INK, rimwide=1.26, shut=0.98, line=0.24, rings=32, segs=104, lift=0.0035)
        _other(k, state, E[1])                              # on the plain fur, with no scar
    k.eye_states(layer)


def _other(k, state, at):
    """The -X eye: lay_eyes gives its second place the outline and the colours mirrored, so it is asked with a first that is left out."""
    keep = len(k.decals)
    lay_eyes(k, state, [at, at], (0.0275, 0.0215), CUT, look, WHITE, INK, rimwide=1.26, shut=0.98, line=0.24, rings=32, segs=104)
    each = (len(k.decals) - keep) // 2
    del k.decals[keep:keep + each]


def ravagoose(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    add_head(b)
    voxel = 0.0076
    tree = b.skin(voxel, 4)
    add_marks(b, tree)
    add_fur(b, tree)
    add_face(b, tree)
    build_worn(b, ("scar", "legscar", "neckscar", "breast", "ring", "backfur", "ruff", "legfur", "tailfur"), voxel=voxel, smooth=4, band=0.006, wband=0.035)
    body = k.surfaces[k.name]
    add_arms(b)
    arm_marks(b, b.skin(voxel, 4))
    b.build(voxel=voxel, smooth=4, band=0.006, wband=0.035, name="arms")
    k.surfaces[k.name] = body
    add_eyes(b)
    k.export(out)


if __name__ == "__main__":
    ravagoose(*args())
