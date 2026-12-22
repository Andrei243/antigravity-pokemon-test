# Savateur (No. 2106 of our own, grown from Hitmonlee) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/savateur.py -- <the export's Savateur.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2106-Savateur.jpg): Hitmonlee drawn out tall, its body that was all
# head parted at last into a head, a chest and a narrow waist. The legs are its springs still, great twisted coils down to
# the calf, then ankles bound in cream wraps between two cuffs of fur, on a bird of prey's feet; the hide is gold with
# darker stripes; the head is masked like a hawk, a pale beak and brows that run back into a crest of plumes, with the
# dark slant of its forebear's eyes under them; and over its shoulders lies a cape of brown feathers in three tiers.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, lathe, sheet, srgb, inside, unit, axes, polygon, on_ell, spline, tri, outward, sibling, args

lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

GOLD, GOLD2, PALE, STRIPE = "#D9A24F", "#BF8640", "#E3C088", "#A5733A"
COIL, COIL2, GROOVE, FOOT, CLAW = "#C08A54", "#B07B47", "#7C5232", "#B5855A", "#75624E"
CAPE, CAPE2, CAPE3, LINING = "#83603F", "#6F5036", "#94704C", "#4F3A2A"
WRAP, WRAP2, FUR, FUR2 = "#EBDDB6", "#D3C296", "#F1E5C2", "#DFCFA4"
MASK, PLUME, TIP, HOLLOW, INK = "#EDD09A", "#CB9048", "#8A6040", "#5C3820", "#23130C"

HC, HR = np.array([0, -0.035, 0.924]), np.array([0.087, 0.1, 0.092])                # the head
KNEE, CALF, ANKLE = np.array([0.118, -0.062, 0.385]), np.array([0.13, 0.008, 0.245]), np.array([0.134, -0.006, 0.075])


def add_body(k):
    k.add("chest", ell((0, 0.0, 0.725), (0.108, 0.076, 0.078)), GOLD, "body")
    k.add("waist", tube([(0, 0.0, 0.71), (0, 0.004, 0.63), (0, 0.006, 0.555)], [0.08, 0.058, 0.07]), GOLD, "body")
    k.add("hips", ell((0, 0.006, 0.535), (0.088, 0.07, 0.056)), GOLD, "body")
    k.add("neck", tube([(0, 0.006, 0.78), (0, -0.002, 0.84), (0, -0.018, 0.895)], [0.062, 0.05, 0.056]), GOLD, "body")
    # the pale of its front: a breast in two halves, a long belly, and the inner thighs' line
    def front(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        half = np.interp(z, [0.5, 0.54, 0.6, 0.655, 0.67, 0.7, 0.75, 0.79], [0.008, 0.024, 0.036, 0.05, 0.082, 0.092, 0.08, 0.03])
        return inside(x - half, 0.004) * (y < 0)
    k.paint(front, PALE, on=["chest", "waist", "hips"])
    # stripes that come round the flanks from behind, each to a point
    def stripes(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        a = np.degrees(np.arctan2(x, -y))                                              # 0 before it, 180 behind
        m = np.zeros(len(P))
        for z0, w, reach in ((0.53, 0.013, 46), (0.571, 0.0145, 40), (0.613, 0.0145, 44), (0.653, 0.0125, 54), (0.695, 0.012, 72), (0.852, 0.011, 40), (0.88, 0.01, 60)):
            h = w * np.clip((a - reach) / 45, 0, 1)
            m = np.maximum(m, inside(np.abs(z - z0 - 0.00035 * (a - 90)) - h, 0.0022) * (a > reach))
        return m
    k.paint(stripes, STRIPE, on=["chest", "waist", "hips", "neck"])
    k.add("chestline", outward(tube([(x, -0.0725 + 5.0 * x * x, 0.668 + 0.9 * abs(x) ** 1.4) for x in (-0.072, -0.04, 0, 0.04, 0.072)], [0.002, 0.0045, 0.0045, 0.0045, 0.002], seg=7, per=4)), STRIPE, "body", fuse=False)


def add_legs(k):
    """The springs: one coil after another down a bent leg, those of the thigh lying aslant like twisted rope."""
    path = spline([(0.052, 0.004, 0.545), (0.088, -0.036, 0.47), KNEE, (0.131, -0.024, 0.315), CALF], n=60)
    k.add("core", outward(tube(path[::6], np.interp(np.linspace(0, 1, 10), [0, 0.5, 1], [0.05, 0.046, 0.036]), seg=14, per=3)), GROOVE, "leg{s}", fuse=False, mirror=True)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    n = 9
    for i in range(n):
        t = (i + 0.5) / n
        at = lambda s: np.array([np.interp(s * cum[-1], cum, path[:, j]) for j in range(3)])
        c, d = at(t), unit(*(at(min(t + 0.05, 1)) - at(max(t - 0.05, 0))))
        r = float(np.interp(t, [0, 0.22, 0.5, 0.62, 1], [0.057, 0.066, 0.0585, 0.056, 0.0465]))
        L = cum[-1] / n * float(np.interp(t, [0, 0.5, 1], [1.28, 1.1, 0.98]))
        slant = float(np.interp(t, [0, 0.45, 0.6, 1], [0.62, 0.5, 0.16, 0.05]))
        a = unit(*(d + np.array([slant, -0.35 * slant, 0])))
        k.add(f"coil{i}", lathe(c - a * L / 2, a, [(0, 0), (r * 0.7, 0.0), (r * 0.9, L * 0.1), (r, L * 0.32), (r * 1.01, L * 0.55), (r * 0.93, L * 0.84), (r * 0.72, L), (0, L)], seg=26), COIL if i % 2 else COIL2,
              "leg{s}", fuse=False, mirror=True)
    # the ankle bound in cloth, a cuff of fur over it and another under
    m = 5
    A, B = CALF * 0.86 + ANKLE * 0.14, ANKLE
    rs = np.random.RandomState(8)
    for i in range(m):
        c = A + (B - A) * (i + 0.5) / m; L = np.linalg.norm(B - A) / m
        r = 0.0415 - 0.0025 * i + (0.004 if i == m - 1 else 0)
        w = unit(*((A - B) / np.linalg.norm(A - B) + np.array([0.24 * (-1) ** i, rs.uniform(-0.12, 0.12), 0])))
        k.add(f"wrap{i}", lathe(c, w, [(0, -L * 0.72), (r * 0.96, -L * 0.72), (r * 1.05, -L * 0.5), (r * 1.06, L * 0.4), (r * 0.98, L * 0.66), (0, L * 0.66)], seg=22), WRAP if i % 2 == 0 else WRAP2, "leg{s}", fuse=False, mirror=True, surface="cloth")
    up = unit(*(A - B))
    for nm, c, r, h, count in (("cuff", CALF * 0.98 + (0, 0, 0.0), 0.046, 0.052, 12), ("sock", ANKLE + (0, -0.004, -0.004), 0.043, 0.036, 11)):
        k.add(nm, lathe(c, up, [(0, -h * 0.5), (r * 0.98, -h * 0.45), (r * 1.13, -h * 0.1), (r * 1.1, h * 0.28), (r * 0.86, h * 0.5), (0, h * 0.5)], seg=24), FUR2, "leg{s}", fuse=False, mirror=True, surface="fur")
        x, y = axes(up)
        for i in range(count * 2):                                                    # its tufts: a ring that falls and a ring that lifts
            fall = i < count
            a = 2 * math.pi * (i + (0 if fall else 0.5)) / count
            o = x * math.cos(a) + y * math.sin(a)
            b = c + o * r * 0.93 + up * (h * 0.3 if fall else 0)
            d = unit(*(o * (0.2 if fall else 0.26) - up * (1 if fall else -1)))
            q = h * ((1.18 + 0.16 * (i % 2)) if fall else 0.72)
            k.add(f"{nm}tuft{i}", lick([b - d * q * 0.12, b + d * q * 0.3, b + d * q * 0.7, b + d * q + o * 0.003], [0.015, 0.0205, 0.0155, 0.002], o, 0.62), FUR if fall else FUR2, "leg{s}", fuse=False, mirror=True, surface="fur")
    # a hawk's foot: three great toes before and one behind
    F = np.array([0.136, -0.024, 0.036])
    k.add("foot", ell(F, (0.045, 0.05, 0.036)), FOOT, "leg{s}", mirror=True)
    for i, (a, L) in enumerate(((-32, 0.07), (2, 0.078), (38, 0.07), (178, 0.045))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); b = F + d * 0.03 - (0, 0, 0.004)
        k.add(f"toe{i}", tube([b, b + d * L * 0.5 + (0, 0, 0.002), b + d * L + (0, 0, -0.009)], [0.027, 0.0245, 0.0215]), FOOT, "leg{s}", mirror=True)
        t = b + d * L + (0, 0, -0.006)
        k.add(f"toeclaw{i}", outward(tube([t + d * 0.008 + (0, 0, 0.006), t + d * 0.034 + (0, 0, 0.007), t + d * 0.056 + (0, 0, -0.022)], [0.0165, 0.0135, 0.002], seg=10, per=4)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_arms(k):
    S, E, W = np.array([0.112, 0.004, 0.748]), np.array([0.178, 0.022, 0.615]), np.array([0.222, -0.045, 0.505])
    k.add("shoulder", ell(S, (0.043, 0.042, 0.042)), GOLD, "arm{s}", mirror=True)
    k.add("arm", tube([S, (S + E) / 2 + (0.008, 0, 0.004), E, (E + W) / 2 + (0.004, 0.004, 0), W], [0.039, 0.0355, 0.031, 0.0325, 0.0235]), GOLD, "arm{s}", mirror=True)
    P = W + (0.008, -0.02, -0.032)
    k.add("palm", ell(P, (0.028, 0.026, 0.034), rot=(20, -10, 0)), GOLD, "arm{s}", mirror=True)
    k.paint(lambda P_: inside(P_[:, 2] - 0.462 + 0.2 * (np.abs(P_[:, 0]) - 0.23), 0.02) * (np.abs(P_[:, 0]) > 0.185), GOLD2, on=["palm", "arm"])
    d = unit(0.1, -0.3, -1); side = unit(0.62, -0.75, 0.25)
    for i, (w, L, c) in enumerate(((-1.15, 0.056, 0.5), (-0.4, 0.074, 0.32), (0.25, 0.078, 0.3), (0.95, 0.068, 0.42))):
        b = P + side * w * 0.021 + d * 0.016
        m = b + unit(*(d + side * w * 0.45)) * L * 0.55
        t = m + unit(*(d + side * w * 0.12 + np.array([-0.75, -0.35, 0]) * c)) * L * 0.45
        k.add(f"finger{i}", outward(tube([b, m, t], [0.0148, 0.0142, 0.0125], seg=10, per=5)), GOLD2, "arm{s}", fuse=False, mirror=True)
        g = unit(*(t - m))
        k.add(f"claw{i}", outward(tube([t, t + g * 0.018, t + g * 0.036 + np.array([-0.75, -0.35, 0]) * 0.012], [0.0112, 0.0085, 0.0015], seg=8, per=4)), CLAW, "arm{s}", fuse=False, mirror=True, surface="shell")


def cape_at(th, z):
    """The cape's surface: th degrees round from behind (+ toward +X), at a height; from the neck over the shoulders and
    then outward as it falls, more behind and to the sides than before."""
    a = np.radians(th)
    rx = np.interp(z, [0.47, 0.56, 0.66, 0.74, 0.785, 0.82, 0.85], [0.225, 0.205, 0.186, 0.168, 0.128, 0.076, 0.064])
    ry = np.interp(z, [0.47, 0.56, 0.66, 0.74, 0.785, 0.82, 0.85], [0.205, 0.168, 0.136, 0.112, 0.092, 0.071, 0.062])
    f = np.cos(a)
    return np.stack([rx * np.sin(a), 0.004 + ry * f * np.where(f > 0, 1.0, 0.86), z * np.ones_like(a)], -1)


def add_cape(k):
    # the fall of it behind, its hem in long torn points
    hem = lambda th: 0.53 - 0.03 * np.cos(np.radians(th * 1.6)) + 0.034 * tri(th / 38.0 + 0.27) + 0.035 * (np.abs(th) / 92) ** 3
    def fall(inner):
        def at(u, v):
            th = -96 + 192 * u
            z = 0.79 + (hem(th) - 0.79) * v
            P = cape_at(th, z)
            fold = 1 + 0.03 * np.sin(np.radians(th * 7.5)) * v
            return P * np.stack([fold, fold, np.ones_like(fold)], -1) * ((0.955, 0.94, 1) if inner else (1, 1, 1)) + np.array([0, 0, 0.004 if inner else 0])
        return at
    k.add("cape", outward(sheet(fall(False), 61, 12, 0.013)), CAPE, "body", fuse=False, surface="cloth")
    k.add("lining", outward(sheet(fall(True), 61, 8, 0.008)), LINING, "body", fuse=False, surface="cloth")
    # the mantle over the shoulders, open at the throat, and its feathers in three tiers
    mant = lambda u, v: cape_at(-158 + 316 * u, 0.838 - (0.118 - 0.02 * np.cos(np.radians(-158 + 316 * u)) * -1) * v)
    k.add("mantle", outward(sheet(mant, 65, 10, 0.014)), CAPE2, "body", fuse=False, surface="cloth")
    n = 0
    for row, (z, count, L, w, col) in enumerate(((0.735, 17, 0.092, 0.029, CAPE), (0.778, 15, 0.08, 0.0275, CAPE3), (0.812, 13, 0.066, 0.0235, CAPE))):
        for i in range(count):
            th = -152 + 304 * i / (count - 1)
            zz = z + (0.012 if abs(th) > 120 else 0)
            p, q = cape_at(np.array([th, th + 4, th]), np.array([zz, zz, zz - 0.02])), None
            t = unit(*(p[2] - p[0])); s = unit(*(p[1] - p[0])); nr = np.cross(s, t)
            nr = nr if nr @ (p[0] - (0, 0, p[0][2])) > 0 else -nr
            t = unit(*(t + nr * 0.1))
            b = p[0] + nr * 0.006 - t * 0.012
            l = L * (0.94 + 0.12 * ((i * 7) % 3) / 2)
            P = [b, b + t * l * 0.35 + nr * 0.003, b + t * l * 0.68 + nr * 0.002, b + t * l * 0.9 + nr * 0.002, b + t * l * 1.04 + nr * 0.008]
            k.add(f"feather{n}", lick(P, [w * 0.75, w, w * 0.92, w * 0.5, 0.002], nr, 0.36), (col, CAPE2, col)[(i + row) % 3], "body", fuse=False, surface="cloth")
            n += 1
    # a rolled collar that crosses at the throat
    L = [cape_at(np.array([t]), np.array([z]))[0] * (1.06, 1.06, 1) for t, z in ((-168, 0.8), (-140, 0.822), (-100, 0.84), (-50, 0.852), (0, 0.858), (50, 0.852), (100, 0.84), (140, 0.822), (168, 0.8))]
    k.add("collar", outward(tube(L, [0.012, 0.0165, 0.0165, 0.0165, 0.0175, 0.0165, 0.0165, 0.0165, 0.012], seg=12, per=6)), CAPE2, "body", fuse=False, surface="cloth")


def add_head(k):
    at = lambda *p: HC + np.array(p) * 1.11
    k.add("head", ell(HC, HR), GOLD, "body")
    k.add("muzzle", ell(at(0, -0.052, -0.03), (0.057, 0.057, 0.05)), GOLD, "body")
    k.paint(lambda P: inside(P[:, 2] - HC[2] + 0.034 + 0.25 * np.clip(P[:, 1] + 0.06, 0, 1), 0.004) * inside(np.abs(P[:, 0]) - 0.042, 0.005) * (P[:, 1] < -0.03) * (P[:, 2] > 0.83), HOLLOW, on=["muzzle", "head", "neck"])
    # the beak: a pale ridge from the brow, hooked over at its end
    k.add("beak", outward(blade([at(0, -0.078, 0.042), at(0, -0.102, 0.014), at(0, -0.121, -0.02), at(0, -0.121, -0.058), at(0, -0.104, -0.084)], [0.014, 0.0235, 0.0255, 0.0175, 0.002], (1, 0, 0), 0.92)), MASK, "body", fuse=False, surface="shell")
    f = (0.52, -0.85, 0.17)
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        # the brow, over the eye and back to the temple; the cheek under it; both the mask's pale
        k.add(f"brow{s}", lick([at(0.006, -0.1, 0.022) * m, at(0.03, -0.092, 0.042) * m, at(0.058, -0.064, 0.067) * m, at(0.077, -0.02, 0.077) * m, at(0.086, 0.03, 0.088) * m], [0.0135, 0.018, 0.02, 0.022, 0.006], (0.6 * s, -0.5, 0.65), 0.75), MASK, "body", fuse=False, surface="shell")
        k.add(f"cheek{s}", lick([at(0.012, -0.108, -0.03) * m, at(0.036, -0.09, -0.041) * m, at(0.062, -0.058, -0.039) * m, at(0.081, -0.012, -0.01) * m, at(0.09, 0.034, 0.016) * m], [0.0145, 0.0165, 0.0185, 0.0175, 0.005], (0.75 * s, -0.55, -0.2), 0.7), MASK, "body", fuse=False, surface="shell")
        # the crest: plumes thrown back and out from the temple, pale down their middles and dark at their ends
        for i, (b, d, L, w) in enumerate((((0.05, 0.004, 0.058), (0.3, 0.5, 1.0), 0.18, 0.0315), ((0.07, 0.01, 0.042), (0.5, 0.62, 0.8), 0.168, 0.0305), ((0.079, 0.016, 0.018), (0.64, 0.72, 0.5), 0.14, 0.0265), ((0.072, 0.022, -0.008), (0.66, 0.8, 0.22), 0.095, 0.021))):
            b, d = at(*b) * m, unit(*(np.array(d) * m)); nr = unit(*(np.array([0.55 * s, -0.75, 0.35])))
            out_ = unit(*(np.array([0, 0.3, -0.6]))) if i else unit(0, 0.6, -0.2)
            bend = lambda t: out_ * L * 0.13 * t * t
            P = [b - d * L * 0.12, b + d * L * 0.25 + bend(0.25), b + d * L * 0.55 + bend(0.55), b + d * L * 0.8 + bend(0.8), b + d * L + bend(1.0)]
            k.add(f"plume{s}{i}", lick(P, [w * 0.7, w, w * 0.95, w * 0.6, 0.002], nr, 0.5), PLUME, "body", fuse=False)
            o = nr * w * 0.3
            for g in (1, -1):                                                         # seen from before and from behind
                k.add(f"plumevane{s}{i}{g}", lick([p + o * g for p in (P[0], P[1], P[2] * 0.6 + P[1] * 0.4, P[2], P[2] * 0.6 + P[3] * 0.4)], [w * 0.4, w * 0.56, w * 0.5, w * 0.34, 0.002], nr, 0.5), MASK, "body", fuse=False)
                k.add(f"plumetip{s}{i}{g}", lick([P[2] * 0.35 + P[3] * 0.65 + o * 0.55 * g, P[3] + o * 0.62 * g, P[3] * 0.5 + P[4] * 0.5 + o * 0.5 * g, P[4] + d * 0.003], [0.003, w * 0.52, w * 0.36, 0.002], nr, 0.6), TIP, "body", fuse=False)
        for i, (x, z, L) in enumerate(((0.022, 0.072, 0.045), (0.05, 0.05, 0.036))):       # two short points on the back of the crown
            b = at(x, 0.052, z) * m
            k.add(f"nub{s}{i}", outward(tube([b - np.array([0, 0.01, 0.01]), b + np.array([0.1 * s, 0.5, 0.6]) * L, b + np.array([0.15 * s, 0.7, 1.05]) * L], [0.0165, 0.012, 0.002], seg=9, per=4)), GOLD2, "body", fuse=False)


# ---- the eyes: its forebear's dark almonds, slanting down to the beak, each with its glint ----------------------------
ALMOND = [(-1.0, -0.6), (-0.5, 0.0), (0.05, 0.42), (0.6, 0.72), (1.0, 0.72), (0.98, 0.1), (0.6, -0.5), (0.05, -0.85), (-0.55, -0.9)]


def eye(u, v):
    c = np.tile(srgb(INK), (len(u), 1))
    r = np.hypot((u - 0.12) / 0.62, (v + 0.12) / 0.62)
    c[r < 1] = srgb("#6E3B16")
    c[r < 0.72] = srgb("#A9621F")
    c[np.hypot((u - 0.02) / 0.24, (v + 0.12) / 0.42) < 1] = srgb(INK)
    c[np.hypot((u - 0.3) / 0.17, (v - 0.12) / 0.2) < 1] = (1, 1, 1)
    return c


def savateur(src, out):
    k = Kit(src, coat="skin")
    add_body(k)
    add_legs(k)
    add_arms(k)
    add_cape(k)
    add_head(k)
    k.build(voxel=0.0072, smooth=4, band=0.006, wband=0.025)
    n = unit(0.62, -0.78, 0.04)
    p = on_ell(HC, HR, (0.52, -0.84, 0.05))[0]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0025), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.042, 0.0345), ALMOND, eye, GOLD, INK, rimwide=1.14, shut=1.0, line=0.2))
    k.export(out)


if __name__ == "__main__":
    savateur(*args())
