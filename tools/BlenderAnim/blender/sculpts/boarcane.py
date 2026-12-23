# Boarcane (No. 2326 of our own, grown from Grumpig) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/boarcane.py -- <the export's Boarcane.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2326-Boarcane.jpg) and its three views: Grumpig grown into a seer: a
# black boar standing upright, hunched under a mane that falls from its brow to the small of its back, a mantle of
# violet fur curling off its shoulders, scrolls of violet on its arms, breast and back, a plum belly on thick legs and
# cloven hooves. Grumpig's two pearls are now great glowing orbs carried in its hands, the third is set in its brow; it
# has a long snout between curved tusks, one ear up and one fallen, and the pig's curled tail ends in a violet flame.
# Joints: body (0, 0, 0.368), head (0, -0.011, 0.506), arm (0.085, 0, 0.46), ear (0.064, 0, 0.621), leg (0.074, 0, 0.23),
# tail (0, 0.074, 0.276).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, frames, on_ell, outward, sibling, args

Bird = sibling("glacirune").Bird
lock = sibling("bovarch").strand
lick = sibling("kirinine").lick
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

BODY, LIT, DARK = "#4E435A", "#5C4F6A", "#3A3145"
BELLY, BELLY2, FACE = "#6E4F7C", "#5A4168", "#49424F"
MANE, MANE2, MANE3 = "#332D39", "#403947", "#28232D"
MANTLE, MANTLE2, MARK = "#5E3F74", "#77519A", "#8A5796"
SNOUT, SKIN, HOOF, CLAW = "#7A6178", "#87678B", "#352C3C", "#2A2330"
TUSK, TUSK2, FANG, INK = "#C3AEE2", "#F0E8FA", "#CFC6D2", "#17121C"
ORB, ORB_PALE, ORB_DEEP, FLAME = "#B78CF8", "#E9D9FF", "#8F62E2", "#8C54B4"
EYE_C = "#C982FF"

HC, HR = np.array([0, -0.095, 0.555]), np.array([0.092, 0.098, 0.088])                # the head
ORBS, ORB_R = np.array([0.178, -0.192, 0.382]), 0.047


def cast(tree, o, d):
    q = tree.ray_cast(Vector(o), Vector(unit(*d)))
    return (np.array(q[0]), np.array(q[1])) if q[0] is not None else (None, None)


def scrollwork(b, tree, name, o, n, up, L, W, colour, bone, mirror=False, thick=0.007, lift=0.0026):
    """
    A line of the scrollwork laid on the fused body as a thin closed piece: L its places (across, up) about o as seen
    along -n, W its width at each, drawn to points where W is small. It follows whatever it is laid on.
    """
    o, n = np.array(o, float), unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x)
    m = max(len(L) * 4, 24)
    P = spline([(*p, 0) for p in L], n=m)[:, :2]; w = np.interp(np.linspace(0, len(L) - 1, m), np.arange(len(L)), W)
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1)
    top, low = [], []
    for i in range(m):
        for g in (-0.5, 0.0, 0.5):
            q = P[i] + N[i] * w[i] * g; s = o + x * q[0] + y * q[1]
            p, nr = cast(tree, s + n * 0.3, -n)
            if p is None:
                p, nr = s, n
            top.append(p + nr * lift); low.append(p + nr * (lift - thick))
    k = len(top); V = np.array(top + low); F = []
    for i in range(m - 1):
        for j in range(2):
            a = i * 3 + j
            F += [[a, a + 1, a + 4, a + 3], [k + a, k + a + 3, k + a + 4, k + a + 1]]
        F += [[i * 3, i * 3 + 3, k + i * 3 + 3, k + i * 3], [i * 3 + 2, k + i * 3 + 2, k + i * 3 + 5, i * 3 + 5]]
    F += [[0, k, k + 1, 1], [1, k + 1, k + 2, 2], [k - 3, k - 2, 2 * k - 2, 2 * k - 3], [k - 2, k - 1, 2 * k - 1, 2 * k - 2]]
    b.add(name, outward((V, F)), colour, bone, fuse=False, mirror=mirror)


def curl(c, r0, r1, turns, start, hand=1, n=16):
    """A spiral's places from its heart out, in the plane of a scroll."""
    t = np.linspace(0, 1, n); a = start + hand * 2 * math.pi * turns * t; r = r0 + (r1 - r0) * t
    return [(c[0] + q * math.cos(p), c[1] + q * math.sin(p)) for q, p in zip(r, a)]


def add_body(k):
    k.add("belly", ell((0, -0.022, 0.29), (0.143, 0.133, 0.15)), BODY, "body")
    k.add("chest", ell((0, 0.0, 0.42), (0.142, 0.115, 0.112)), BODY, "body")
    k.add("hump", ell((0, 0.05, 0.492), (0.118, 0.1, 0.09)), BODY, "body")
    k.add("seat", ell((0, 0.035, 0.265), (0.128, 0.1, 0.11)), BODY, "body")
    k.add("thigh", ell((0.104, -0.006, 0.195), (0.08, 0.096, 0.108), rot=(12, 0, 0)), BODY, "leg{s}", mirror=True)
    k.add("shank", tube([(0.114, -0.03, 0.15), (0.119, 0.002, 0.104), (0.122, 0.006, 0.075), (0.125, -0.012, 0.045)], [0.056, 0.042, 0.036, 0.04]), BODY, "leg{s}", mirror=True)
    # plum down the front, its upper edge a point between the scrolls
    def front(P):
        r = np.hypot(P[:, 0] / 0.115, (P[:, 2] - 0.275) / (0.17 + 0.03 * (P[:, 2] > 0.275)))
        return inside(r - 1, 0.09) * inside(P[:, 1] + 0.05, 0.03)
    k.paint(front, BELLY, on=["belly", "chest"])
    k.paint(lambda P: 0.8 * inside(P[:, 2] - 0.2, 0.035) * inside(P[:, 1] + 0.02, 0.03), BELLY2, on=["belly"])
    k.paint(lambda P: 0.7 * inside(np.linalg.norm((np.abs(P) * (1, 0, 0) + P * (0, 1, 1) - (0.13, -0.075, 0.2)) / (0.06, 0.06, 0.075), axis=1) - 1, 0.25), LIT, on=["thigh"])
    k.paint(lambda P: 0.6 * inside(P[:, 2] - 0.1, 0.02), DARK, on=["shank"])
    # the hooves: two blunt horn toes, and the dewclaws behind
    for i, s in enumerate((-1, 1)):
        c = np.array([0.127 + 0.026 * s, -0.036, 0.0]); P = []
        for x, y, z in ((-1, 1.1, 0), (1, 1.1, 0), (1, -0.5, 0), (0.35 * -s, -1.35, 0), (-1, -0.5, 0), (-0.72, 0.85, 0.05), (0.72, 0.85, 0.05), (0.66, -0.25, 0.046), (0.25 * -s, -0.85, 0.036), (-0.66, -0.25, 0.046)):
            P.append(c + (x * 0.0245, y * 0.039, z + 0.0005))
        k.add(f"hoof{i}", hull(np.array(P), merge=5), HOOF, "leg{s}", fuse=False, mirror=True, surface="shell")
        k.add(f"dew{i}", hull(np.array([(0.127 + 0.024 * s + a * 0.011, 0.032 + d, z) for a, d, z in ((-1, 0, 0.062), (1, 0, 0.062), (0, -0.014, 0.066), (0, 0.012, 0.03), (0.4, -0.01, 0.03))])), HOOF, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_arms(k):
    k.add("shoulder", ell((0.142, 0.008, 0.44), (0.07, 0.078, 0.08)), BODY, "arm{s}", mirror=True)
    k.add("arm", tube([(0.15, 0.01, 0.43), (0.212, 0.02, 0.352), (0.212, -0.06, 0.318), (0.19, -0.135, 0.318)], [0.066, 0.056, 0.05, 0.039]), BODY, "arm{s}", mirror=True)
    k.add("palm", ell(ORBS + (0.003, 0.012, -0.053), (0.043, 0.047, 0.021)), DARK, "arm{s}", mirror=True)
    k.paint(lambda P: inside(P[:, 1] + 0.035 - 0.35 * (P[:, 2] - 0.32), 0.02) * inside(np.abs(P[:, 0]) * -1 + 0.12, 0.01) * inside(P[:, 2] - 0.4, 0.02), DARK, on=["arm", "palm"])


def add_orbs(b):
    """The orbs, light in light, and the fingers that come up round them."""
    def pearl(name, c, r, bone, mirror=False, deep=ORB_DEEP):
        V, F = ell((0, 0, 0), (1, 1, 1), sub=4)
        a = np.clip(1 - np.linalg.norm(V - unit(0.2, -0.75, 0.62), axis=1) / 1.25, 0, 1)[:, None]; e = np.clip(-V[:, 2] * 0.7 - 0.1, 0, 1)[:, None]
        C = srgb(ORB) * (1 - a) + srgb(ORB_PALE) * a; C = C * (1 - e) + srgb(deep) * e
        b.add(name, (V * r + c, F), None, bone, tint=C, fuse=False, mirror=mirror, glow=ORB)
        for i, (d, q) in enumerate((((0.05, -0.78, 0.62), 0.25), ((0.5, -0.82, 0.26), 0.1))):
            n = unit(*d); V, F = ell((0, 0, 0), (1, 1, 1), sub=2); V = V * r * q; V = V - np.outer(V @ n, n) * 0.75
            b.add(f"{name}glint{i}", (V + c + n * r * 0.97, F), "#FFFFFF", bone, fuse=False, mirror=mirror, glow="#FFFFFF")
    pearl("orb", ORBS, ORB_R, "arm{s}", True)
    pearl("brow", HC + (0, -0.083, 0.069), 0.0255, "head")
    # the brow pearl's setting
    n = unit(0, -0.8, 0.6); c = HC + (0, -0.083, 0.069); x = np.array([1.0, 0, 0]); y = np.cross(n, x)
    b.add("setting", outward(tube([c - n * 0.006 + (x * math.cos(t) + y * math.sin(t)) * 0.0275 for t in np.linspace(0, 2 * math.pi, 25)], [0.0058] * 25, seg=8, per=1)), INK, "head", fuse=False)
    for i, (a, up) in enumerate(((-62, 0.35), (-8, 0.2), (150, 0.55))):       # two fingers before, the thumb within
        t = math.radians(a); o = np.array([math.sin(t), -math.cos(t), 0])
        P = [ORBS + o * 0.028 - (0, 0, 0.057), ORBS + o * 0.05 - (0, 0, 0.041), ORBS + o * 0.06 - (0, 0, 0.018), ORBS + o * 0.0585 - (0, 0, 0.004)]
        b.add(f"finger{i}", outward(tube(P, [0.0175, 0.0175, 0.0155, 0.0135], seg=12, per=4)), SKIN, "arm{s}", fuse=False, mirror=True)
        b.add(f"claw{i}", lick([P[3], ORBS + o * 0.057 + (0, 0, 0.012), ORBS + o * 0.049 + (0, 0, 0.028), ORBS + o * 0.036 + (0, 0, 0.04)], [0.0095, 0.0118, 0.0085, 0.0015], (0, 0, 1), 1.0), CLAW, "arm{s}", fuse=False, mirror=True, surface="shell")


def add_head(b):
    k = b.k
    k.add("head", ell(HC, HR), FACE, "head")
    k.add("cheek", ell(HC + (0.045, -0.015, -0.035), (0.062, 0.074, 0.058)), FACE, "head", mirror=True)
    k.add("nape", tube([(0, 0.02, 0.49), HC + (0, 0.04, 0.0)], [0.098, 0.09]), FACE, "head")
    k.add("snout", tube([HC + (0, -0.05, -0.012), HC + (0, -0.115, -0.034), HC + (0, -0.165, -0.05)], [0.066, 0.05, 0.042], seg=20), FACE, "head")
    k.add("jaw", ell(HC + (0, -0.082, -0.073), (0.046, 0.072, 0.028)), FACE, "head")
    k.add("lip", ell(HC + (0.033, -0.125, -0.062), (0.026, 0.036, 0.024)), FACE, "head", mirror=True)
    k.add("browridge", tube([HC + (0.018, -0.106, 0.026), HC + (0.05, -0.084, 0.044), HC + (0.082, -0.045, 0.045)], [0.0165, 0.018, 0.012]), FACE, "head", mirror=True)
    k.paint(lambda P: 0.55 * inside(P[:, 1] - HC[1] + 0.115, 0.03), SNOUT, on=["snout", "lip"])
    n = unit(0, -1, -0.12); c = HC + (0, -0.205, -0.054)
    V, F = ell((0, 0, 0), (0.043, 0.015, 0.035), rot=(7, 0, 0), deform=lambda V: V / (np.abs(V) ** 2.6).sum(1, keepdims=True) ** (1 / 2.6))
    b.add("disc", (V + c, F), SNOUT, "head", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(c + (0.0155 * s, -0.0125, 0.001), (0.0082, 0.005, 0.0132), rot=(7, 14 * s, 0), sub=3), INK, "head", fuse=False)
    # the tusks, out of the lower lip, round and up, clear of the eyes; a small fang behind each
    P = [HC + np.array(p) for p in ((0.03, -0.142, -0.079), (0.062, -0.165, -0.083), (0.1, -0.166, -0.062), (0.122, -0.147, -0.022), (0.121, -0.122, 0.018))]
    V, F = lick(P, [0.0145, 0.0175, 0.0165, 0.0125, 0.0015], (0, 0, 1), 1.0)
    t = smoothstep(HC[2] - 0.06, HC[2] + 0.01, V[:, 2])[:, None]
    b.add("tusk", (V, F), None, "head", tint=srgb(TUSK) * (1 - t) + srgb(TUSK2) * t, fuse=False, mirror=True, surface="shell")
    b.add("fang", lick([HC + np.array(p) for p in ((0.04, -0.15, -0.07), (0.052, -0.166, -0.055), (0.056, -0.166, -0.028))], [0.0095, 0.0085, 0.001], (0, 0, 1), 1.0), FANG, "head", fuse=False, mirror=True, surface="shell")
    # the sly line of the mouth, back from the tusk
    L = [HC + np.array(p) for p in ((0.052, -0.13, -0.05), (0.066, -0.098, -0.052), (0.083, -0.066, -0.047), (0.092, -0.045, -0.032))]
    b.add("smile", outward(tube(L, [0.004, 0.0045, 0.0042, 0.0015], seg=8, per=4)), INK, "head", fuse=False, mirror=True)
    # one ear up, one fallen
    for nm, bone, P, W in (("R", "earR", ((0.06, -0.018, 0.058), (0.088, -0.018, 0.09), (0.122, -0.012, 0.128), (0.146, -0.002, 0.168)), (0.026, 0.0385, 0.03, 0.002)),
                           ("L", "earL", ((-0.056, -0.018, 0.058), (-0.082, -0.022, 0.09), (-0.115, -0.034, 0.093), (-0.137, -0.046, 0.058), (-0.143, -0.05, 0.03)), (0.026, 0.04, 0.042, 0.028, 0.002))):
        P = [HC + np.array(p) for p in P]
        ax = (0.25, 1, 0) if nm == "R" else (-0.2, 1, 0.5)
        b.add("ear" + nm, lick(P, W, ax, 0.42), FACE, bone, fuse=False)
        f = np.array([0.1, -0.0135, 0]) if nm == "R" else np.array([0, -0.0135, -0.003])
        f[0] = 0
        b.add("earpit" + nm, lick([p + f * (1 - 0.3 * i / 3) for i, p in enumerate(P[:-1])] + [P[-2] * 0.35 + P[-1] * 0.65 + f * 0.6], [w * 0.62 for w in W[:-1]] + [0.0015], ax, 0.3), "#6E5470", bone, fuse=False)


def add_mane(b, tree):
    """The mane: rows of long black locks from the brow over the hump to the small of the back, lying as a coat."""
    rs = np.random.RandomState(2326); n = 0
    def tuft(o, d, way, L, r, colour, bone, flick):
        nonlocal n
        p, nr = cast(tree, o, d)
        if p is not None:
            lock(b, f"mane{n}", p - nr * r * 0.2, nr, way, L, r, colour, bone, flick=flick, f=0.6); n += 1
    C = np.array([0, 0.0, 0.47])
    # rows round the head and the hump, the lowest first; e the height of the row, seen from behind
    for r, (z, wide, L, rad, m) in enumerate(((0.375, 0.05, 0.115, 0.021, 4), (0.42, 0.08, 0.125, 0.023, 5), (0.465, 0.1, 0.13, 0.024, 7), (0.505, 0.108, 0.13, 0.024, 8), (0.545, 0.105, 0.125, 0.024, 8), (0.58, 0.09, 0.12, 0.023, 7))):
        for i in range(m):
            x = wide * (2 * (i + 0.5 * (r % 2) + 0.25) / m - 1)
            tuft((x, 0.5, z + 0.012 * rs.randn()), (0, -1, 0), (x * 1.6, 0.25, -1), L * rs.uniform(0.85, 1.25), rad, (MANE, MANE2, MANE3)[(i + r) % 3], "body" if z < 0.52 else "head", 0.12)
    # over the crown, thrown back, the outline broken
    for i, (x, y) in enumerate(((0, -0.135), (0.03, -0.12), (-0.03, -0.12), (0.012, -0.095), (-0.016, -0.09), (0.045, -0.08), (-0.045, -0.08), (0.0, -0.055), (0.03, -0.045), (-0.03, -0.045), (0.055, -0.03), (-0.055, -0.03), (0.012, -0.01), (-0.015, -0.005))):
        tuft((x, y, 0.9), (0, 0, -1), (x * 3, 1, 0.1), rs.uniform(0.085, 0.115), 0.022, (MANE2, MANE, MANE3)[i % 3], "head", 0.26)
    # the cheeks' ruff and the beard
    for i, (z, L) in enumerate(((0.035, 0.05), (0.005, 0.06), (-0.025, 0.064), (-0.055, 0.062))):
        for s in (1, -1):
            tuft(HC + (0.4 * s, 0.022 - 0.012 * i, z), (-s, 0, 0), (0, 0.7 - 0.15 * i, -0.75), L, 0.018, (FACE, MANE2)[i % 2], "head", 0.3)
    for i, x in enumerate((0, 0.03, -0.03, 0.058, -0.058)):
        lock(b, f"beard{i}", HC + (x, -0.05 + 0.5 * abs(x), -0.085 + 0.2 * abs(x)), (x * 3, -1, -0.3), (x, 0.1, -1), 0.07 - 0.2 * abs(x), 0.02, (MANE, MANE2)[i % 2], "head", flick=0.12)
    # shags at the elbows and the hocks and under the belly
    for i, (o, a, d, L) in enumerate((((0.212, 0.02, 0.345), (0.9, 0.3, 0), (0.2, 0.9, -0.5), 0.075), ((0.212, 0.01, 0.33), (0.7, 0.3, -0.6), (0.3, 0.9, -0.5), 0.075), ((0.212, -0.02, 0.325), (0.9, 0, -0.35), (0.1, 0.9, -0.5), 0.07), ((0.212, -0.03, 0.32), (0.3, 0, -1), (0.2, 1, -0.3), 0.07),
                                      ((0.205, -0.07, 0.318), (0.9, 0, -0.3), (0.0, 0.9, -0.5), 0.06), ((0.205, -0.08, 0.318), (0.2, 0, -1), (0.1, 1, -0.35), 0.06), ((0.212, 0.02, 0.36), (0.5, 0.9, 0.1), (0.4, 0.7, -0.6), 0.07), ((0.212, 0.015, 0.34), (0.1, 0.9, -0.4), (0.2, 0.7, -0.8), 0.07))):
        a = np.array(unit(*a)); p, nr = cast(tree, np.array(o) + a * 0.12, -a)
        lock(b, f"elbow{i}", p, nr, d, L, 0.0165, (MANE2, DARK)[i % 2], "arm{s}", flick=0.22, mirror=True)
    for i, a in enumerate(range(-150, 180, 42)):
        t = math.radians(a); d = np.array([math.sin(t), -math.cos(t), 0])
        p, nr = cast(tree, np.array([0.115, -0.018, 0.134]) + d * 0.2, -d)
        lock(b, f"hem{i}", p, nr, d * 0.1 + (0, 0, -1), 0.056 + 0.012 * (i % 2), 0.0175, (BODY, DARK)[i % 2], "leg{s}", flick=0.2, mirror=True)


def add_mantle(b, tree):
    """The violet mantle: a collar that comes to a point on the breast and curls off the shoulders in tongues."""
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        def on(p, off=0.008):
            p = np.array(p) * m; c = np.array([0, 0.01, 0.43]); d = p - c
            q, nr = cast(tree, c + d * 4, -d)
            return q + nr * off
        band = [on(p) for p in ((0.004, -0.13, 0.375), (0.05, -0.12, 0.425), (0.1, -0.08, 0.475), (0.142, -0.01, 0.51), (0.15, 0.06, 0.5))]
        b.add(f"mantle{s}", lick(band, [0.004, 0.027, 0.038, 0.045, 0.036], unit(0.6 * s, -0.4, 0.7), 0.62), MANTLE, "body", fuse=False)
        for i, (a, d, L, r) in enumerate((((0.166, -0.05, 0.485), (0.9, -0.2, -0.35), 0.07, 0.02), ((0.182, 0.0, 0.495), (1, 0.12, -0.05), 0.082, 0.023), ((0.18, 0.045, 0.51), (0.8, 0.55, 0.3), 0.09, 0.023), ((0.15, 0.075, 0.535), (0.5, 0.8, 0.65), 0.085, 0.021), ((0.16, 0.085, 0.475), (0.7, 0.8, -0.3), 0.085, 0.022), ((0.12, -0.1, 0.45), (0.7, -0.45, -0.7), 0.06, 0.017))):
            p = np.array(a) * m; d = unit(*(np.array(d) * m)); u = np.array([0, 0, 1.0]); L, r = L * 0.86, r * 1.08
            b.add(f"tongue{s}{i}", lick([p - d * 0.04, p + d * L * 0.2, p + d * L * 0.62 - u * 0.004, p + d * L * 0.92 + u * 0.016, p + d * L * 0.95 + u * 0.036], [r * 0.9, r, r * 0.72, r * 0.36, 0.0015], (0.3 * s, 0.4, 1), 0.7), (MANTLE, "#6B4785")[i % 2], "body", fuse=False)
        # curls lying on it
        for i, (c, n, r) in enumerate((((0.152, -0.028, 0.525), (0.75 * s, -0.45, 0.55), 0.026), ((0.108, -0.092, 0.478), (0.45 * s, -0.85, 0.3), 0.02))):
            c = np.array(c) * m; n = unit(*n); x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x)
            P = [c + n * 0.012 + (x * u * s + y * v) for u, v in curl((0, 0), 0.004, r, 1.35, 0.6)]
            b.add(f"curl{s}{i}", outward(tube(P, np.linspace(0.0045, 0.0062, len(P)), seg=8, per=2)), MANTLE2, "body", fuse=False)


WIDE = {5: [0.0015, 0.0115, 0.012, 0.008, 0.0015], 4: [0.0015, 0.0115, 0.01, 0.0015], 3: [0.0015, 0.0105, 0.0015]}


def add_marks(b, tree):
    for s, a in ((1, "R"), (-1, "L")):
        f = lambda L: [(u * s, v) for u, v in L]
        o, n, up = (0.19 * s, -0.02, 0.425), (0.92 * s, -0.38, 0.12), (0, 0, 1)
        bone = "arm" + a
        scrollwork(b, tree, f"armcurl{a}", o, n, up, f(curl((0.004, 0.006), 0.005, 0.034, 1.5, 0.4, -1, 18)), [0.004] + [0.0095] * 14 + [0.008, 0.006, 0.002], MARK, bone)
        for i, L in enumerate((((-0.052, 0.012), (-0.04, -0.026), (-0.012, -0.042), (0.03, -0.046), (0.045, -0.066)), ((-0.05, -0.022), (-0.034, -0.052), (-0.004, -0.066), (0.02, -0.09)), ((0.045, 0.01), (0.05, -0.02), (0.06, -0.04)))):
            scrollwork(b, tree, f"armline{a}{i}", o, n, up, f(L), WIDE[len(L)], MARK, bone)
        o, n = (0.062 * s, -0.1, 0.4), (0.32 * s, -1, 0.12)
        scrollwork(b, tree, f"breastcurl{a}", o, n, up, f(curl((0.0, 0.004), 0.004, 0.022, 1.3, 0.2, 1, 14)), [0.003] + [0.0085] * 11 + [0.006, 0.002], MARK, "body")
        for i, L in enumerate((((0.036, -0.02), (0.012, -0.036), (-0.018, -0.042), (-0.04, -0.075), (-0.042, -0.1)), ((0.05, -0.035), (0.022, -0.056), (0.002, -0.075), (-0.008, -0.11)))):
            scrollwork(b, tree, f"breastline{a}{i}", o, n, up, f(L), WIDE[len(L)], MARK, "body")
        o, n = (0.062 * s, 0.13, 0.3), (0.25 * s, 1, 0.0)
        g = lambda L: [(-u * s, v) for u, v in L]
        for i, L in enumerate((((0.03, 0.09), (0.0, 0.05), (0.014, 0.01), (-0.012, -0.03), (-0.02, -0.075)), ((0.055, 0.052), (0.026, 0.026), (0.03, -0.012), (0.006, -0.05)), ((0.05, 0.0), (0.036, -0.03), (0.026, -0.065)))):
            scrollwork(b, tree, f"backline{a}{i}", o, n, up, g(L), WIDE[len(L)], MARK, "body")
        scrollwork(b, tree, f"cheekmark{a}", HC + (0.078 * s, -0.052, 0.0), (0.85 * s, -0.55, 0.0), up, f(((0.012, 0.032), (0.026, 0.02), (0.02, -0.002), (-0.004, -0.012), (-0.03, -0.004))), [0.0015, 0.007, 0.0085, 0.0065, 0.0015], MARK, "head")


def add_tail(b):
    c = np.array([0.112, 0.185, 0.255]); ex, ez = unit(0.88, 0.4, 0), np.array([0, 0, 1.0]); ey = np.cross(ez, ex)
    th = np.linspace(0, 1.12, 15) * 2 * math.pi - 1.75
    P = [(0.02, 0.115, 0.262), (0.045, 0.145, 0.232)] + [c + ex * math.cos(t) * 0.036 + ez * math.sin(t) * 0.036 + ey * 0.024 * i / 14 for i, t in enumerate(th)] + [c + ex * 0.05 + ez * -0.03 + ey * 0.026]
    b.add("tail", outward(tube(P, [0.02, 0.016] + [0.0135] * 14 + [0.012, 0.0115], seg=10, per=3)), DARK, "tail", fuse=False)
    e = np.array(P[-1])
    for i, (d, L, r) in enumerate((((0.35, 0, 1), 0.1, 0.021), ((0.85, 0, 0.62), 0.075, 0.016), ((0.95, 0, 0.0), 0.05, 0.0125), ((-0.05, 0, 1), 0.058, 0.0135))):
        d = unit(*(ex * d[0] + ez * d[2])); q = unit(*np.cross(ey, d))
        b.add(f"tailflame{i}", lick([e - d * 0.008, e + d * L * 0.3 + q * 0.004, e + d * L * 0.65 + q * 0.002, e + d * L - q * 0.012], [0.01, r, r * 0.7, 0.0015], ey, 0.7), (FLAME, MANTLE2)[i % 2], "tail", fuse=False)


EYE = [(-1.0, -0.55), (-0.5, -0.12), (0.0, 0.25), (0.5, 0.58), (0.95, 0.72), (1.0, 0.2), (0.75, -0.45), (0.25, -0.8), (-0.35, -0.88), (-0.8, -0.78)]


def look(u, v):
    r = np.clip(np.hypot(u - 0.05, (v + 0.15) * 1.2), 0, 1)[:, None]
    C = srgb("#E7B8FF") * (1 - r) + srgb("#B25CF6") * r
    C[np.hypot((u + 0.22) / 0.15, (v + 0.05) / 0.17) < 1] = (1, 1, 1)
    return C


def boarcane(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k)
    add_arms(k)
    add_head(b)
    tree = b.skin(0.0072)
    add_mane(b, tree); add_mantle(b, tree); add_marks(b, tree); add_orbs(b); add_tail(b)
    b.build(voxel=0.0072, smooth=4, band=0.008, wband=0.032)
    n = unit(0.62, -0.78, 0.05); p = HC + (0.053, -0.089, 0.0145)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.026, 0.02), EYE, look, FACE if state != "Fierce" else INK, INK if state in ("Open", "Fierce") else "#B98FD6", rimwide=1.24, shut=1.0, line=0.22, rings=40, segs=128))
    k.export(out)


if __name__ == "__main__":
    boarcane(*args())
