# Eurypterox (No. 2141 of our own, grown from Kabutops) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/eurypterox.py -- <the export's Eurypterox.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2141-Eurypterox.jpg): Kabutops gone down on six legs into the sea
# scorpion behind it: a low deep body under broken plates of teal shell that run to grey stone at their edges, a horned
# mask of rock with two cold lights for eyes, the scythes grown half as long as the beast and carried high on stone
# forearms, a pair of pincers on blue arms beside them and a heavier pair below at the ground; and a tail of nine joints,
# stone over blue, that curls up behind and opens into a broad paddle between two lesser fins.
# The skeleton gives the scythes and the upper pincers one bone a side (arm) and the lower pincers another (claw); of its
# four pairs of legs the drawing has three, so the foremost (leg) carries nothing.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, unit, spline, frames, outward, sibling, args

g = sibling("glacirune")
ramp, vane = g.ramp, g.vane

STONE, STONE2, STONE3, PALE = "#5B6C6E", "#445458", "#6E7F80", "#98A5A8"
TEAL, TEAL2, TEAL3 = "#3F8088", "#32696F", "#549AA0"
BLUE, BLUE2, DEEP = "#2B6885", "#22546C", "#1C4153"
FIN, FIN2, VEIN, INK, LIGHT = "#4C7F8A", "#3B6874", "#2C4F5A", "#10191D", "#C4F7F0"

H, HR = np.array([0, -0.292, 0.272]), np.array([0.116, 0.096, 0.1])


def rock(k, name, pts, colour, bone, **kw):
    k.add(name, hull(pts, merge=4), colour, bone, fuse=False, surface="shell", **kw)


# ---- the trunk and its plates ---------------------------------------------------------------------------------------------
def around(a, y, lift=0.0):
    """The back's surface: a degrees from straight up toward +X, y along it."""
    t = np.clip((y + 0.2) / 0.46, 0, 1)
    rx = np.interp(t, [0, 0.25, 0.6, 1], [0.15, 0.182, 0.165, 0.112]) + lift
    rz = np.interp(t, [0, 0.25, 0.6, 1], [0.135, 0.165, 0.14, 0.095]) + lift
    cz = np.interp(t, [0, 0.5, 1], [0.27, 0.272, 0.255])
    q = math.radians(a)
    return np.array([rx * math.sin(q), y, cz + rz * math.cos(q)])


def add_body(k):
    k.add("chest", ell((0, -0.09, 0.268), (0.15, 0.14, 0.118)), BLUE2, "body")
    k.add("belly", ell((0, 0.09, 0.255), (0.142, 0.19, 0.108)), BLUE2, "body")
    k.add("throat", ell((0, -0.215, 0.255), (0.105, 0.09, 0.085)), BLUE2, "head")
    k.paint(lambda P: 0.8 * inside(P[:, 2] - 0.18, 0.02), "#4A6F88", on=["chest", "belly"])
    for y in (-0.12, -0.04, 0.04, 0.12, 0.2):
        k.paint(lambda P, y=y: inside(np.abs(P[:, 1] - y) - 0.005, 0.005) * (P[:, 2] < 0.26), DEEP, on=["chest", "belly"])


def add_shell(k):
    """Six rows of broken plates over the back, each row over the next one behind; the outer ones stone."""
    rs = np.random.RandomState(2141)
    Y = np.linspace(-0.205, 0.215, 7)
    for r in range(6):
        y0, y1 = Y[r] - 0.012, Y[r + 1] + 0.03
        cuts = [-104, -63, -23, 23, 63, 104] if r % 2 == 0 else [-104, -76, -40, 0, 40, 76, 104]
        base = 0.022 - 0.0028 * r
        for i, (a0, a1) in enumerate(zip(cuts, cuts[1:])):
            a0 -= 2; a1 += 2; m = (a0 + a1) / 2; side = abs(m) > 62
            j = lambda s: rs.uniform(-s, s)
            P = [around(a, y0, l) for a in (a0, a1) for l in (-0.012, base - 0.012)]
            P += [around(a + j(3), y1 + j(0.008), l) for a in (a0, a1) for l in (base - 0.012, base + 0.014)]
            P += [around(m + j(7), y1 + 0.032 + j(0.01), base + 0.018), around(m + j(6), (y0 + y1) / 2 + j(0.015), base + 0.022 + 0.008 * (abs(m) < 30)), around((a0 + m) / 2, y1 + 0.014 + j(0.008), base + 0.014), around((a1 + m) / 2, y1 + 0.016 + j(0.008), base + 0.014)]
            c = (STONE, STONE2, STONE)[(i + r) % 3] if side else (TEAL, TEAL3, TEAL2, TEAL)[(i * 3 + r) % 4]
            rock(k, f"shell{r}{i}", P, c, "body")
            if not side and abs(m) > 30:                                       # stone creeping up from the hem of the teal
                e = a1 if m > 0 else a0
                rock(k, f"hem{r}{i}", [around(e + s, y, base + l) for s, y, l in ((-np.sign(m) * 13, y1 + 0.004, 0.017), (np.sign(m) * 3, y1 + 0.006, 0.018), (np.sign(m) * 3, y0 + 0.03, 0.012), (-np.sign(m) * 7, y1 - 0.03, 0.021), (0, y1 + 0.01, -0.01), (np.sign(m) * 2, y0 + 0.03, -0.01))], STONE2, "body")


# ---- the mask -------------------------------------------------------------------------------------------------------------
def add_head(k):
    k.add("skull", ell(H, HR), STONE, "head", surface="shell")
    k.add("muzzle", ell(H + (0, -0.066, -0.038), (0.066, 0.046, 0.046)), STONE, "head", surface="shell")
    k.add("jaw", ell(H + (0, -0.035, -0.082), (0.06, 0.055, 0.03)), STONE2, "head", surface="shell")
    k.paint(lambda P: 0.55 * inside(P[:, 2] - H[2] + 0.055, 0.02), STONE2, on=["skull", "muzzle"])
    q = lambda *L: [H + np.array(p) for p in L]
    # the brow: a peaked plate over the crown and a heavy one down over each eye
    rock(k, "crown", q((0, -0.112, 0.022), (0.034, -0.105, 0.04), (-0.034, -0.105, 0.04), (0.052, -0.07, 0.092), (-0.052, -0.07, 0.092), (0, -0.075, 0.118), (0, 0.0, 0.142), (0.066, 0.01, 0.112), (-0.066, 0.01, 0.112), (0, 0.07, 0.1), (0.05, 0.06, 0.08), (-0.05, 0.06, 0.08), (0, -0.05, 0.0)), STONE, "head")
    rock(k, "browplate", q((0.012, -0.125, 0.0), (0.022, -0.116, 0.03), (0.05, -0.112, 0.058), (0.05, -0.118, 0.026), (0.088, -0.092, 0.046), (0.09, -0.074, 0.08), (0.122, -0.036, 0.062), (0.118, -0.02, 0.092), (0.05, -0.05, 0.07), (0.1, 0.0, 0.05)), STONE3, "head", mirror=True)
    rock(k, "temple", q((0.104, -0.06, 0.048), (0.118, -0.03, 0.0), (0.126, 0.01, 0.05), (0.112, 0.03, 0.09), (0.12, 0.03, -0.02), (0.08, 0.05, 0.0), (0.08, 0.04, 0.09), (0.1, -0.02, -0.04)), STONE2, "head", mirror=True)
    rock(k, "nose", q((0, -0.137, 0.012), (0.024, -0.126, 0.0), (-0.024, -0.126, 0.0), (0.032, -0.126, -0.034), (-0.032, -0.126, -0.034), (0, -0.142, -0.042), (0, -0.13, -0.056), (0, -0.09, 0.0), (0, -0.1, -0.05)), STONE3, "head")
    rock(k, "cheek", q((0.044, -0.11, -0.048), (0.078, -0.096, -0.022), (0.106, -0.056, -0.022), (0.108, -0.036, -0.062), (0.082, -0.066, -0.088), (0.052, -0.098, -0.078), (0.06, -0.04, -0.05)), STONE, "head", mirror=True)
    # horns: one at each temple, and a scatter of thorns up the forehead
    for nm, b, d, L, r, c in (("horn", (0.1, 0.0, 0.082), (0.5, -0.12, 1), 0.085, 0.027, STONE3), ("spur", (0.118, -0.012, 0.03), (0.95, -0.2, 0.45), 0.05, 0.02, STONE3), ("thornlow", (0.062, -0.106, 0.052), (0.2, -0.7, 0.75), 0.04, 0.0155, PALE)):
        k.add(nm, outward(tube(q(b, np.array(b) + np.array(unit(*d)) * L * 0.5, np.array(b) + np.array(unit(*d)) * L + (0, 0.0, L * 0.16)), [r, r * 0.72, 0.002], seg=8, per=3)), c, "head", fuse=False, mirror=True, surface="shell")
    for i, (x, y, z, L, r) in enumerate(((0.0, -0.105, 0.072, 0.045, 0.0165), (0.03, -0.07, 0.108, 0.036, 0.0135), (-0.034, -0.055, 0.116, 0.034, 0.0135), (0.0, -0.02, 0.138, 0.034, 0.013))):
        b = np.array([x, y, z]); d = unit(x * 5, -0.5 + 3 * (y + 0.1), 1)
        k.add(f"thorn{i}", outward(tube(q(b - d * 0.012, b + d * L * 0.5, b + d * L), [r, r * 0.7, 0.002], seg=7, per=2)), PALE, "head", fuse=False, surface="shell")
    # hooks at the mouth: two great and two small
    for nm, P, R, c in (("hook", ((0.07, -0.078, -0.07), (0.084, -0.105, -0.108), (0.066, -0.132, -0.142), (0.036, -0.146, -0.156)), [0.025, 0.024, 0.0165, 0.002], STONE3),
                        ("tooth", ((0.026, -0.1, -0.068), (0.031, -0.118, -0.095), (0.02, -0.126, -0.118)), [0.0145, 0.012, 0.002], PALE)):
        k.add(nm, outward(tube(q(*P), R, seg=9, per=4)), c, "head", fuse=False, mirror=True, surface="shell")


# ---- limbs ----------------------------------------------------------------------------------------------------------------
def shaft(k, name, P, R, colour, bone, seg=7):
    """A limb of rough stone: a tube of few sides, its rings uneven."""
    rs = np.random.RandomState(len(name) * 7 + int(R[0] * 1000))
    for i in range(len(P) - 1):
        a, b = np.array(P[i], float), np.array(P[i + 1], float); d = unit(*(b - a)); x = unit(*np.cross(d, (0.3, 0.5, 0.8))); y = np.cross(d, x)
        pts = []
        for f, r in ((-0.06, R[i] * 0.7), (0.12, R[i]), (0.55, (R[i] + R[i + 1]) * 0.47), (0.92, R[i + 1] * 1.05), (1.06, R[i + 1] * 0.7)):
            for j in range(seg):
                q = 2 * math.pi * (j + rs.uniform(-0.2, 0.2)) / seg
                pts.append(a + (b - a) * f + (x * math.cos(q) + y * math.sin(q)) * r * rs.uniform(0.9, 1.08))
        rock(k, f"{name}{i}", pts, colour[i % len(colour)], bone, mirror=True)


def pincer(k, tag, bone, wrist, d, up, size):
    """A claw: a knuckle of stone, a long hooked finger and a short one closing on it, toothed within."""
    w, d = np.array(wrist, float), unit(*d); u = np.array(up, float); u = unit(*(u - d * (u @ d))); s = np.cross(d, u)
    at = lambda f, v, o=0.0: w + (d * f + u * v + s * o) * size
    rs = np.random.RandomState(int(size * 1000))
    P = [at(f, v, o) for f, v, o in ((-0.15, 0.2, 0.18), (-0.15, -0.2, 0.18), (-0.15, 0.2, -0.18), (-0.15, -0.2, -0.18), (0.3, 0.42, 0.22), (0.3, -0.42, 0.22), (0.3, 0.42, -0.22), (0.3, -0.42, -0.22), (0.75, 0.42, 0.13), (0.75, -0.34, 0.13), (0.75, 0.42, -0.13), (0.75, -0.34, -0.13), (0.4, 0.56, 0), (0.42, 0.0, 0.3), (0.42, 0.0, -0.3), (0.05, 0.42, 0.05))]
    rock(k, f"{tag}palm", P, STONE, bone, mirror=True)
    for nm, L, R in (("long", ((0.55, 0.3), (1.0, 0.44), (1.5, 0.3), (1.92, -0.1)), (0.24, 0.23, 0.155, 0.01)), ("short", ((0.6, -0.26), (0.95, -0.36), (1.25, -0.26), (1.45, -0.06)), (0.15, 0.14, 0.09, 0.01))):
        V, F = tube([at(*p) for p in L], np.array(R) * size, seg=8, per=4)
        t = np.clip(((V - w) @ d / size - 0.55) / 1.3, 0, 1)
        V = V - np.outer((V - w) @ s * 0.35, s)
        k.add(f"{tag}{nm}", outward((V, F)), None, bone, tint=ramp(t, [(0, TEAL2), (0.4, TEAL3), (1, PALE)]), fuse=False, mirror=True, surface="shell")
    for i, (f, v, h) in enumerate(((1.02, 0.24, -0.14), (1.3, 0.2, -0.13), (1.52, 0.1, -0.11))):
        rock(k, f"{tag}nick{i}", [at(f - 0.1, v + 0.06), at(f + 0.1, v + 0.04), at(f, v, 0.07), at(f, v, -0.07), at(f + 0.05, v + h)], PALE, bone, mirror=True)


def add_scythes(k):
    bone = "arm{s}"
    k.add("shoulder", ell((0.128, -0.035, 0.335), (0.052, 0.055, 0.052)), BLUE, bone, mirror=True)
    k.add("upper", outward(tube([(0.13, -0.035, 0.34), (0.185, -0.01, 0.385), (0.225, 0.02, 0.41)], [0.04, 0.034, 0.036], seg=12, per=4)), BLUE, bone, fuse=False, mirror=True, surface="shell")
    k.add("ring", outward(ell((0.225, 0.022, 0.412), (0.043, 0.043, 0.036), sub=3)), BLUE2, bone, fuse=False, mirror=True, surface="shell")
    shaft(k, "fore", [(0.225, 0.022, 0.42), (0.262, 0.07, 0.54), (0.238, 0.082, 0.675)], [0.038, 0.043, 0.04], (STONE2, STONE), bone)
    # the scythe: broad at its heel over the elbow, bowed forward and down to its point; (forward, up) from the elbow
    E = np.array([0.24, 0.08, 0.665]); fw, n = unit(-0.1, -1, 0), unit(1, -0.1, 0); up = np.array([0, 0, 1.0])
    back = spline([(-0.06, 0.0, 0), (0.0, 0.068, 0), (0.11, 0.066, 0), (0.23, 0.0, 0), (0.332, -0.115, 0), (0.392, -0.255, 0), (0.405, -0.415, 0)], n=13)[:, :2]
    edge = spline([(-0.02, -0.055, 0), (0.035, -0.09, 0), (0.095, -0.108, 0), (0.165, -0.155, 0), (0.25, -0.225, 0), (0.335, -0.32, 0), (0.405, -0.415, 0)], n=13)[:, :2]
    at = lambda p, o=0.0: E + fw * p[0] + up * p[1] + n * o
    rs = np.random.RandomState(41)
    back[1:-2] += rs.uniform(-0.007, 0.007, (10, 2)); back[1] += (-0.012, 0.018)
    for i in range(12):
        t = i / 12; th = [0.031 * (1 - ((i + e) / 12) ** 2.2) + 0.0008 for e in (0, 1)]
        ring, lip = [], []
        for e in (0, 1):
            b, q = back[i + e], edge[i + e]; m = b + (q - b) * 0.42; w = b + (q - b) * 0.74
            ring += [at(b, min(0.004, th[e])), at(b, -min(0.004, th[e])), at(m, th[e]), at(m, -th[e]), at(w, th[e] * 0.55), at(w, -th[e] * 0.55)]
            v = b + (q - b) * 0.72
            tip = q + (q - b) * (0.0 if i == 11 and e else (0.14 if (i + e) % 2 else -0.08))
            lip += [at(v, th[e] * 0.5), at(v, -th[e] * 0.5), at(tip)]
        rock(k, f"scythe{i}", ring, (STONE, "#526265")[(i // 2) % 2], bone, mirror=True)
        rock(k, f"lip{i}", lip, PALE if i % 2 else "#8C99A1", bone, mirror=True)
    rock(k, "heel", [at((-0.055, -0.02), 0.024), at((-0.055, -0.02), -0.024), at((-0.075, 0.05), 0.0), at((0.01, 0.085), 0.01), at((0.01, 0.085), -0.01), at((0.03, -0.05), 0.028), at((0.03, -0.05), -0.028), at((0.05, 0.05), 0.022), at((0.05, 0.05), -0.022)], STONE3, bone, mirror=True)
    # the upper pincers, on blue arms before the scythes
    k.add("arm2", outward(tube([(0.2, -0.005, 0.395), (0.262, -0.07, 0.415), (0.29, -0.14, 0.4)], [0.034, 0.028, 0.026], seg=12, per=4)), BLUE, bone, fuse=False, mirror=True, surface="shell")
    k.add("elbow2", outward(ell((0.262, -0.07, 0.415), (0.034, 0.034, 0.034), sub=2)), BLUE2, bone, fuse=False, mirror=True, surface="shell")
    pincer(k, "hi", bone, (0.293, -0.152, 0.39), (0.05, -0.75, -0.66), (0.35, -0.6, 0.8), 0.088)


def add_pincers(k):
    bone = "claw{s}"
    k.add("hip", ell((0.098, -0.185, 0.2), (0.046, 0.05, 0.046)), BLUE, bone, mirror=True)
    k.add("arm1", outward(tube([(0.105, -0.19, 0.2), (0.172, -0.225, 0.195), (0.212, -0.285, 0.15)], [0.04, 0.034, 0.033], seg=12, per=4)), BLUE, bone, fuse=False, mirror=True, surface="shell")
    k.add("elbow1", outward(ell((0.174, -0.227, 0.193), (0.042, 0.042, 0.04), sub=2)), BLUE2, bone, fuse=False, mirror=True, surface="shell")
    pincer(k, "lo", bone, (0.215, -0.295, 0.14), (-0.12, -0.85, -0.42), (0.95, 0.1, 0.35), 0.112)


def add_legs(k):
    for i, (bone, y, ky, ty) in enumerate((("leg1{s}", -0.03, -0.06, -0.095), ("leg2{s}", 0.07, 0.085, 0.085), ("hind{s}", 0.165, 0.225, 0.285))):
        hip, knee, toe = np.array([0.125, y, 0.2]), np.array([0.226 - 0.012 * i, ky, 0.226 - 0.008 * i]), np.array([0.288 - 0.02 * i, ty, 0.006])
        k.add(f"hip{i}", ell(hip, (0.042, 0.042, 0.042)), BLUE, bone, mirror=True)
        k.add(f"thigh{i}", outward(tube([hip, (hip + knee) / 2 + (0, 0, 0.012), knee], [0.034, 0.033, 0.028], seg=12, per=4)), BLUE, bone, fuse=False, mirror=True, surface="shell")
        d = toe - knee; o = unit(d[0], 0, 0) * 1.0; s = np.array([0, 1.0, 0])
        a = knee + np.array([-0.006, 0, 0.034])
        ring = lambda f, w, t: [knee + d * f + s * w, knee + d * f - s * w, knee + d * f + np.array([1.0, 0, 0.3]) * t, knee + d * f - np.array([1.0, 0, 0.3]) * t * 0.8]
        rock(k, f"shin{i}", [a] + ring(0.05, 0.027, 0.026) + ring(0.3, 0.03, 0.026) + ring(0.5, 0.024, 0.02), TEAL, bone, mirror=True)
        rock(k, f"spike{i}", ring(0.44, 0.0265, 0.0225) + ring(0.66, 0.0215, 0.018) + [toe], STONE2, bone, mirror=True)


# ---- the tail ---------------------------------------------------------------------------------------------------------------
TAIL = [(0, 0.215, 0.258), (0.01, 0.315, 0.232), (0.03, 0.41, 0.238), (0.055, 0.49, 0.285), (0.074, 0.532, 0.36), (0.084, 0.542, 0.44), (0.088, 0.53, 0.515)]
WIDE = [0.112, 0.1, 0.088, 0.076, 0.064, 0.054, 0.045]


def add_tail(k):
    L = spline(TAIL, n=61); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    R = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 7), WIDE)
    X = np.array([1.0, 0, 0]) - T * T[:, :1]; X /= np.linalg.norm(X, axis=1, keepdims=True); U = np.cross(X, T)       # U: the stone's side, up and then forward
    cut = [0, 8, 16, 24, 31, 38, 44, 50, 55, 60]
    k.add("tailroot", ell(L[1], (0.105, 0.09, 0.088)), BLUE2, "tail")
    k.add("tailcore", tube(L[::6], R[::6] * 0.72, seg=14, per=2), DEEP, "tail")
    rs = np.random.RandomState(9)
    for i, (a, b) in enumerate(zip(cut, cut[1:])):
        m = (a + b) // 2; c, t, x, u, r = L[m], T[m], X[m], U[m], R[m]; h = np.linalg.norm(L[b] - L[a]) * 0.5
        # the blue belly of the joint: a barrel swollen toward its rear rim
        V, F = tube([c - t * h * 1.05, c - t * h * 0.4, c + t * h * 0.55, c + t * h * 1.02], [r * 0.82, r * 0.96, r * 1.02, r * 0.86], seg=18, per=2)
        k.add(f"barrel{i}", outward((V, F)), None, "tail", tint=ramp(np.clip(((V - c) @ t) / h * 0.5 + 0.5, 0, 1), [(0, DEEP), (0.3, BLUE2), (0.75, BLUE), (1, "#3B86A4")]), fuse=False, surface="shell")
        # the stone over it, in a plate each side of its ridge
        for s in (1, -1):
            j = lambda q: 1 + rs.uniform(-q, q)
            p = lambda ang, f, lift: c + t * h * f + (x * math.sin(math.radians(ang)) * s + u * math.cos(math.radians(ang))) * (r * lift)
            P = [p(-2, -1.0, 1.0), p(-2, -1.0, 0.8), p(92, -0.9, 1.0), p(92, -0.9, 0.8), p(-4, 1.05, 1.26 * j(0.03)), p(-4, 1.0, 0.85), p(84, 1.05, 1.18 * j(0.03)), p(96, 0.95, 0.85), p(44, 1.42 * j(0.06), 1.28), p(48, -0.95, 1.05), p(6, 1.3 * j(0.05), 1.34), p(42, 0.2, 1.24)]
            rock(k, f"tergum{i}{s}", P, (STONE, STONE2, STONE3)[(i + (s > 0) * 2) % 3], "tail")
    # the paddle, turned toward the front camera and leaning back a little, and a fin each side of it
    c, t = L[-1], unit(0.1, -0.14, 1)
    face = unit(0.5, -0.82, 0.12); side = unit(*np.cross(t, face)) * -1
    side = side if side[0] > 0 else -side
    s = np.linspace(0, 1, 15); P = [c + t * (0.012 + 0.302 * f) + side * 0.016 * math.sin(math.pi * f) for f in s]
    w = 0.112 * np.interp(s, [0, 0.12, 0.3, 0.5, 0.68, 0.82, 0.93, 1], [0.28, 0.56, 0.9, 1, 0.94, 0.72, 0.38, 0.04]); w2 = w * (1 - 0.1 * np.sin(s * 9))
    shp, f, u_, sd = vane(P, w, w2, face, 0.034)
    k.add("paddle", shp, None, "tail", tint=ramp(f, [(0, VEIN), (0.25, FIN2), (0.6, FIN), (1, "#5F939C")]) * (1 - 0.1 * (u_ > 0.5))[:, None], fuse=False, surface="shell")
    for i, (f0, q, ln) in enumerate(((0.26, 1, 0.8), (0.42, 1, 0.82), (0.58, 1, 0.75), (0.34, -1, 0.8), (0.5, -1, 0.82), (0.66, -1, 0.72))):
        for z in (1, -1):
            j = int(f0 * 14); b = np.array(P[j]); e = min(j + 3, 14)
            q1 = np.array(P[e]) + side * q * w[e] * ln
            up = lambda p, g_: p + face * z * (0.0165 * (1 - g_) + 0.0055)
            k.add(f"vein{i}{z}", outward(tube([up(b + side * q * 0.012, 0.05), up((b * 0.55 + q1 * 0.45) - t * 0.004, 0.42), up(q1, 0.85)], [0.0058, 0.005, 0.0015], seg=6, per=3)), VEIN, "tail", fuse=False, surface="shell")
    for z in (1, -1):
        x = side * 0.03
        rock(k, f"midrib{z}", [c - t * 0.02 + x + face * z * 0.012, c - t * 0.02 - x + face * z * 0.012, c + t * 0.05 + x * 0.95 + face * z * 0.024, c + t * 0.05 - x * 0.95 + face * z * 0.024, c + t * 0.05 + face * z * 0.034, c + t * 0.06, c + t * 0.175 + side * 0.008 + face * z * 0.02], (STONE2, STONE)[z > 0], "tail")
    for i, (q, ln) in enumerate(((1, 0.185), (-1, 0.15))):
        d = unit(*(side * q * 0.86 + t * 0.62)); o = c - t * 0.03 + side * q * 0.03
        Q = [o + d * ln * f_ + t * ln * 0.16 * f_ * f_ for f_ in np.linspace(0, 1, 9)]
        w = 0.036 * np.array([0.35, 0.72, 0.98, 1, 0.92, 0.76, 0.54, 0.28, 0.02])
        shp, f, u_, sd = vane(Q, w, w, face, 0.022)
        k.add(f"finlet{i}", shp, None, "tail", tint=ramp(f, [(0, FIN2), (0.5, FIN), (1, "#5F939C")]) * (1 - 0.14 * (u_ > 0.5))[:, None], fuse=False, surface="shell")


def look(u, v):
    r = np.hypot((u + 0.05) / 0.95, (v + 0.1) / 0.85)
    return ramp(np.clip(r, 0, 1), [(0, "#FFFFFF"), (0.5, "#D9FBF5"), (1, "#7FD6DA")])


def eurypterox(src, out):
    kit = Kit(src, coat="shell")
    k = g.Bird(kit)
    add_body(k)
    add_shell(k)
    add_head(k)
    add_scythes(k)
    add_pincers(k)
    add_legs(k)
    add_tail(k)
    k.build(voxel=0.0068, smooth=4, band=0.006, wband=0.03)
    g.eyes(k, H, HR, look, STONE2, INK, de=(0.56, -0.83, 0.07), half=(0.031, 0.0205), glow=LIGHT)
    kit.export(out)


if __name__ == "__main__":
    eurypterox(*args())
