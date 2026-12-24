# Cathodion (No. 2312 of our own, grown from Minun) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cathodion.py -- <the export's Cathodion.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2312-Cathodion.jpg), which parts from its written brief (Anodion's
# build in blue): Minun grown stout, its blue spread over the whole coat, cream left on the face, the front, the paws and
# the upper ears. Each ear is a trough round a tube of blue light with a glass bulb screwed into its end; the cheeks are
# still blue discs with a minus, now of light; a cuff of pale glowing fluff at each wrist; and the tail a forked brush as
# broad as its body, blue drawn out to cyan, each half with its glowing minus.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, blade, lathe, srgb, inside, smoothstep, unit, spline, frames, on_ell, outward, scroll, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick, poly_mask = sibling("kirinine").lick, sibling("electrike_first").poly_mask

BLUE, DEEP, CREAM, CYAN = "#1D84F2", "#1F5DBE", "#F9E8C4", "#62F2FC"
NAVY, LINE, METAL = "#14245A", "#4A3A54", "#9FB6C6"
CAM = unit(0.52, -0.85, 0.17)
FLUFF = ("#C6FDFF", "#6FEFFB", "#2FB6EE")

H, HR = np.array([0.0, -0.016, 0.44]), np.array([0.124, 0.108, 0.108])
OVAL = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]


def bar(w, h, turn=0.0):
    """A minus: a bar with round ends, w long and h high."""
    r = h / 2; a = w / 2 - r; P = []
    for c, t0 in ((a, -90), (-a, 90)):
        P += [(c + r * math.cos(math.radians(t0 + t)), r * math.sin(math.radians(t0 + t))) for t in range(0, 181, 30)]
    c, s = math.cos(turn), math.sin(turn)
    return [(x * c - y * s, x * s + y * c) for x, y in P]


# ==== the head ======================================================================================================================
def add_head(b):
    def shape(V):                                                                # heaviest at the cheeks
        V = V.copy(); V[:, 0] *= 1 - 0.09 * V[:, 2]; return V
    b.add("head", ell(H, HR, deform=shape), BLUE, "head")
    b.add("muzzle", ell(H + (0, -0.083, -0.03), (0.045, 0.031, 0.029)), BLUE, "head")
    # the cream face: two round brows with the blue drawn down between them, wide over the cheeks, closed under the chin
    half = [(0.0, 0.046), (0.014, 0.066), (0.036, 0.079), (0.062, 0.076), (0.084, 0.058), (0.096, 0.034), (0.106, 0.014), (0.118, 0.0), (0.132, -0.01), (0.132, -0.06), (0.09, -0.086), (0.04, -0.106), (0.0, -0.112)]
    half = [half[0]] + [tuple(p[:2]) for p in spline([(x, z, 0) for x, z in half[1:]], per=4)]
    O = half + [(-x, z) for x, z in half[-2:0:-1]]
    b.paint(lambda P: poly_mask(P[:, 0], P[:, 2] - H[2], O, 0.0028) * (P[:, 1] < H[1] - 0.012), CREAM, on=["head", "muzzle"])


def add_face(b, tree):
    face = caster(tree, lambda u, v: (np.array([u, -0.45, v]), np.array([0, 1.0, 0])))
    for s in (1, -1):
        a = np.radians(np.arange(0, 360, 30)); t = -0.5 * s
        O = [(0.045 * s + x * math.cos(t) - y * math.sin(t), H[2] + 0.052 + x * math.sin(t) + y * math.cos(t)) for x, y in zip(np.cos(a) * 0.0155, np.sin(a) * 0.0095)]
        b.add(f"browmark{s}", cutout(face, O, 0.002, 0.008, 0.012), BLUE, "head", fuse=False)
        # the cheek: a blue disc on the jaw's side, its minus of light
        d = unit(0.69 * s, -0.69, -0.3); p, n = on_ell(H, HR, d); n = unit(0.72 * s, -0.7, -0.08); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
        disc = caster(tree, lambda u, v, p=p, n=n, x=x, y=y: (p + n * 0.2 + x * u + y * v, -n))
        a = np.radians(np.arange(0, 360, 15))
        b.add(f"cheek{s}", cutout(disc, [(0.0365 * math.cos(t), 0.0365 * math.sin(t)) for t in a], 0.0035, 0.01, 0.014), BLUE, "head", fuse=False)
        b.add(f"minus{s}", cutout(disc, bar(0.047, 0.0155), 0.0075, 0.006, 0.012), CYAN, "head", fuse=False, glow=CYAN)
    p = face([0.0], [H[2] - 0.017], [0.0])[0]
    b.add("nose", ell(p, (0.0125, 0.0085, 0.0085), deform=lambda V: V * np.stack([1 + 0.4 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), "#1F6FC4", "head", fuse=False, surface="skin")
    P = [(0.0, -0.041), (0.012, -0.049), (0.026, -0.0465), (0.0385, -0.036)]
    L = face([q[0] for q in P], [H[2] + q[1] for q in P], [0.0014] * 4)
    b.add("smile", outward(tube(L, [0.0032, 0.0037, 0.0034, 0.0019], seg=8, per=5)), LINE, "head", fuse=False, mirror=True, surface="skin")


# ==== the ears ======================================================================================================================
EAR = np.array([(0.05, 0.0, 0.515), (0.066, 0.004, 0.575), (0.086, 0.01, 0.635), (0.112, 0.016, 0.69)])
EARW = [0.036, 0.041, 0.0465, 0.041]
BULB = np.array([0.127, -0.018, 0.722])


def add_ears(b):
    b.add("ear", blade(EAR, EARW, (0.14, 1, 0), 0.55), CREAM, "ear{s}", mirror=True)
    b.paint(lambda P: inside(P[:, 2] - 0.601 - 0.25 * (np.abs(P[:, 0]) - 0.075), 0.003) * (P[:, 2] > 0.53), BLUE, on=["ear"])
    b.paint(lambda P: (P[:, 2] <= 0.531) * 1.0, BLUE, on=["ear"])


def add_lamps(b, tree):
    """The tube of light up each ear's trough, and the bulb at its end."""
    front = caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    L = spline(EAR, per=8); T = np.gradient(L, axis=0); s = np.linspace(0, 1, len(L)); up, dn = [], []
    for i in range(3, len(L), 2):
        n = unit(T[i][2], 0, -T[i][0]); w = 0.0225 * (0.62 + 0.38 * smoothstep(0.1, 0.6, s[i]))
        up.append((L[i][0] + n[0] * w, L[i][2] + n[2] * w)); dn.append((L[i][0] - n[0] * w, L[i][2] - n[2] * w))
    V, F = cutout(front, up + dn[::-1], 0.0045, 0.012, 0.014)
    b.add("tubelight", (V, F), None, "ear{s}", tint=ramp((V[:, 2] - 0.53) / 0.16, [(0, "#5DF1FD"), (0.45, "#2FB2FB"), (1, "#1476F2")]), fuse=False, mirror=True, glow="#2FB2FB")
    d = unit(0.42, -0.2, 0.9); c = BULB
    b.add("collar", lathe(c - d * 0.052, d, [(0, 0), (0.0185, 0), (0.0205, 0.004), (0.0185, 0.008), (0.021, 0.012), (0.0185, 0.016), (0.021, 0.02), (0.0165, 0.026), (0, 0.026)], seg=20), METAL, "ear{s}", fuse=False, mirror=True, surface="metal")
    V, F = lathe(c - d * 0.036, d, [(0, 0.0), (0.0165, 0.0), (0.0235, 0.012), (0.034, 0.025), (0.0385, 0.04), (0.036, 0.055), (0.0265, 0.069), (0.013, 0.0765), (0, 0.078)], seg=24)
    q = np.abs((V - c) @ CAM) / 0.036
    b.add("bulb", (V, F), None, "ear{s}", tint=ramp(q, [(0, "#3E9FE6"), (0.45, "#7FD6F7"), (0.95, "#B9F7FF")]), fuse=False, mirror=True, glow="#8FE4FB")
    # the filament, drawn on the glass toward either camera
    x = unit(*np.cross(d, CAM)); f = np.cross(x, d)
    for g in (1, -1):
        P = [(-0.009, -0.02), (-0.0165, 0.015), (-0.0075, 0.007), (0.0, 0.02), (0.0075, 0.007), (0.0165, 0.015), (0.009, -0.02)]
        rad = lambda v: np.interp(v + 0.036, [0, 0.012, 0.025, 0.04, 0.055, 0.069], [0.0165, 0.0235, 0.034, 0.0385, 0.036, 0.0265])
        W = [c + x * u + d * v + f * g * math.sqrt(max(rad(v) ** 2 - u * u, 0)) for u, v in P]
        b.add(f"filament{g}", outward(tube(W, 0.0031 * np.ones(7), seg=6, per=3)), "#1C78D8", "ear{s}", fuse=False, mirror=True, glow="#1C78D8")
    # the trough's outer lip curled over at the top
    o = np.array([0.151, -0.012, 0.668])
    b.add("curl", outward(tube([(0.132, 0.004, 0.652), (0.152, -0.002, 0.668), (0.166, -0.012, 0.69), (0.158, -0.02, 0.704), (0.147, -0.021, 0.696)], [0.017, 0.0165, 0.0135, 0.0115, 0.009], seg=12, per=5)), CREAM, "ear{s}", fuse=False, mirror=True)


# ==== the body ======================================================================================================================
def add_body(b):
    b.add("neck", ell((0, -0.002, 0.33), (0.075, 0.064, 0.05)), BLUE, "body")
    b.add("chest", ell((0, 0.002, 0.27), (0.094, 0.08, 0.085)), BLUE, "body")
    b.add("trunk", ell((0, 0.004, 0.182), (0.13, 0.112, 0.118)), BLUE, "body")
    b.add("thigh", ell((0.092, -0.004, 0.128), (0.066, 0.083, 0.082), rot=(0, 8, 0)), BLUE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.1, 0.0, 0.1), (0.104, 0.002, 0.045)], [0.054, 0.046]), BLUE, "leg{s}", mirror=True)
    b.add("foot", ell((0.107, -0.047, 0.0275), (0.046, 0.062, 0.028)), CREAM, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.026, 0, 0.026)):
        b.add(f"toe{i}", ell((0.107 + dx, -0.093 + 14 * dx * dx, 0.023), (0.0172, 0.02, 0.0205)), CREAM, "leg{s}", mirror=True)
    def front(P):
        w = np.interp(P[:, 2], [0.066, 0.085, 0.13, 0.19, 0.25, 0.3, 0.335, 0.36], [0.0, 0.05, 0.083, 0.087, 0.074, 0.062, 0.058, 0.058])
        return inside(np.abs(P[:, 0]) - w, 0.0028) * (P[:, 1] < -0.02) * (P[:, 2] > 0.066)
    b.paint(front, CREAM, on=["neck", "chest", "trunk", "thigh"])


def add_arms(b):
    b.add("arm", tube([(0.07, 0.0, 0.302), (0.116, -0.018, 0.27), (0.137, -0.055, 0.236), (0.141, -0.076, 0.222)], [0.037, 0.0375, 0.031, 0.028]), BLUE, "arm{s}", mirror=True)
    b.add("paw", ell((0.144, -0.109, 0.2), (0.0275, 0.032, 0.0265), rot=(28, 0, 0)), CREAM, "arm{s}", mirror=True)


def add_fluff(b):
    an = sibling("anodion")
    # the cuffs: rings of pale glowing fluff
    d = unit(0.07, -0.79, -0.54); c = np.array([0.142, -0.083, 0.2165]); x = unit(*np.cross(d, (0, 0, 1.0))); y = np.cross(x, d)
    an.add_pom(b, "cuff", [(c + (x * math.cos(t) + y * math.sin(t)) * 0.0265, 0.0205) for t in np.linspace(0, 2 * math.pi, 7, endpoint=False)], "arm{s}", tones=FLUFF, mirror=True, n=10, sub=2)
    # fur where the head meets the shoulders, at the breast, by the ears' roots
    for i, a in enumerate(np.arange(80, 281, 25)):
        t = math.radians(a); n = np.array([math.sin(t), -math.cos(t), 0.0]); o = np.array([0, 0.0, 0.333]) + n * (0.077, 0.067, 0)
        w = 0.02 + 0.003 * (i % 2); dd = unit(n[0] * 0.75, n[1] * 0.75, -0.8)
        b.add(f"ruff{i}", lick([o - dd * 0.02 - n * 0.01, o + dd * 0.012 + n * 0.007, o + dd * 0.032 + n * 0.011, o + dd * 0.05 + n * 0.015], [w * 0.8, w, w * 0.65, 0.0015], n, 0.6), BLUE if i % 2 else "#2A92F6", "body", fuse=False)
    for i, (x0, ln) in enumerate(((0.0, 0.048), (0.014, 0.036), (-0.014, 0.036))):
        o = np.array([x0, -0.077 + abs(x0) * 0.3, 0.303]); dd = unit(x0 * 9, -0.25, -1)
        b.add(f"bib{i}", lick([o - dd * 0.012, o + dd * ln * 0.35 + (0, -0.004, 0), o + dd * ln * 0.7 + (0, -0.005, 0), o + dd * ln + (0, -0.004, 0)], [0.009, 0.0115, 0.0075, 0.0012], (0, 1, 0), 0.6), "#EFD9B2", "body", fuse=False)
    for i, (p, dd, ln) in enumerate((((0.083, -0.01, 0.524), (0.9, -0.2, 0.42), 0.036), ((0.1, -0.006, 0.506), (0.95, -0.15, 0.1), 0.034), ((0.024, -0.02, 0.537), (-0.35, -0.3, 0.9), 0.034), ((0.118, 0.0, 0.455), (0.85, 0.35, -0.35), 0.034), ((0.12, 0.006, 0.425), (0.8, 0.4, -0.55), 0.034))):
        p, dd = np.array(p), unit(*dd)
        b.add(f"tuft{i}", lick([p - dd * 0.012, p + dd * ln * 0.3, p + dd * ln * 0.68, p + dd * ln], [0.013, 0.0145, 0.009, 0.0013], (0, 1, 0), 0.7), BLUE, "head", fuse=False, mirror=True)


# ==== the tail: a brush that forks into two great lobes ===========================================================================
LOBES = (
    ("near", [(0.02, 0.08, 0.11), (0.082, 0.142, 0.108), (0.152, 0.182, 0.158), (0.19, 0.196, 0.24), (0.168, 0.19, 0.312), (0.13, 0.182, 0.335)], [0.04, 0.052, 0.076, 0.084, 0.06, 0.03]),
    ("far", [(0.01, 0.09, 0.13), (0.03, 0.155, 0.185), (0.06, 0.208, 0.275), (0.07, 0.23, 0.365), (0.038, 0.224, 0.425), (0.006, 0.216, 0.435)], [0.04, 0.048, 0.066, 0.07, 0.05, 0.026]))
TAILC = [(0, "#1B4FA8"), (0.3, "#1D74E0"), (0.62, "#1F9BF6"), (0.85, "#3CCDF9"), (1, "#7DF3FC")]


def add_tail(b):
    n0 = 0
    for tag, pts, rad in LOBES:
        L = spline(pts, per=8); m = len(L); s = np.linspace(0, 1, m); R = np.interp(s, np.linspace(0, 1, len(rad)), rad)
        core = blade(pts, np.array(rad) * 0.93, CAM, 0.62)
        b.add(f"tail{tag}", core, "#1D74E0", "tail")
        z0, z1 = (0.13, 0.33) if tag == "near" else (0.2, 0.41)
        b.paint(lambda P, z0=z0, z1=z1: smoothstep(z0, z1, P[:, 2] + 0.35 * (P[:, 0] - 0.12)) * (0.9 if z0 < 0.15 else 0.45), "#2FB8F8", on=[f"tail{tag}"])
        T, A, B = frames(L, face=CAM); js = int(m * (0.62 if tag == "near" else 0.66)); sx = unit(*np.cross((0, 0, 1.0), CAM)); sy = np.cross(CAM, sx)
        for row, j in enumerate(range(3, m - 2, 5)):
            k = 10 if R[j] > 0.055 else 8
            for q in range(k):
                a = 2 * math.pi * (q + 0.5 * (row % 2)) / k; c, z = math.cos(a), math.sin(a)
                if abs(c) < 0.45 and row % 2:                                      # its broad faces nearly smooth, its edge all points
                    continue
                n = unit(*(A[j] * c * 0.62 + B[j] * z)); o = L[j] + (A[j] * c + B[j] * z * 0.62) * R[j] * 0.88
                g = min(j + 7, m - 1); e = L[g] + (A[g] * c + B[g] * z * 0.62) * (R[g] + 0.006) + T[g] * (0.012 if g == m - 1 else 0)
                if any(abs((w - L[js]) @ sx) < 0.066 and abs((w - L[js]) @ sy) < 0.03 for w in (o, (o + e) / 2, e)) and abs(z) > 0.3:       # clear of the minus
                    continue
                ln = 0.058 + 0.016 * abs(c); d = unit(*(unit(*(e - o)) + n * (0.1 + 0.32 * abs(c) ** 3))); w = 0.021
                V, F = lick([o - d * 0.014 - n * 0.005, o + d * ln * 0.3 + n * 0.002, o + d * ln * 0.68 + n * 0.002, o + d * ln + n * 0.003], [w * 0.8, w, w * 0.7, 0.0014], n, 0.55)
                t = (1.0 if tag == "near" else 0.7) * (0.62 * s[j] + 0.16 * abs(c)) + (0.38 if tag == "near" else 0.3) * np.clip((V - o) @ d / ln, 0, 1) ** 1.3
                b.add(f"fur{tag}{row}{q}", (V, F), None, "tail", tint=ramp(np.clip(t, 0, 1), TAILC), fuse=False); n0 += 1
        # the minus of light, on the face each camera sees
        tree = BVHTree.FromPolygons(core[0].tolist(), core[1]); j = js
        x = unit(*np.cross((0, 0, 1.0), CAM)); y = np.cross(CAM, x)
        for g in (1, -1):
            f = CAM * g; at = caster(tree, lambda u, v, f=f, o=L[j]: (o + f * 0.3 + x * u + y * v, -f))
            b.add(f"sign{tag}{g}", cutout(at, bar(0.1, 0.031), 0.025, 0.02, 0.016), CYAN, "tail", fuse=False, glow=CYAN)


def look(u, v):
    C = np.tile(srgb("#152A66"), (len(u), 1))
    C[v < -0.18 - 0.12 * u] = srgb("#2F7FB4")
    C[np.hypot((u + 0.02) / 0.44, (v - 0.02) / 0.48) < 1] = srgb("#0D1536")
    C[np.hypot((u + 0.28) / 0.31, (v - 0.45) / 0.27) < 1] = (1, 1, 1)
    q = np.abs(u - 0.36) ** 0.62 * 1.25 + np.abs(v + 0.3) ** 0.62
    C[q < 0.62] = srgb("#FFE46A")
    C[np.hypot(u, v) > 0.88] = srgb("#0D1536")
    return C


def cathodion(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_head(b); add_ears(b)
    tree = b.skin(0.0055)
    add_lamps(b, tree); add_face(b, tree)
    add_body(b); add_arms(b); add_fluff(b); add_tail(b)
    b.build(voxel=0.0058, smooth=4, band=0.005, wband=0.03)
    E = []
    for s in (1, -1):
        d = unit(0.47 * s, -0.86, 0.1); p, _ = on_ell(H, HR, d); n = unit(0.42 * s, -0.9, 0.06); E.append((steady(k, p, n, reach=0.0026), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0275, 0.0325), OVAL, look, CREAM, "#0D1536", rimwide=0.96, shut=1.0, line=0.19, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    cathodion(*args())
