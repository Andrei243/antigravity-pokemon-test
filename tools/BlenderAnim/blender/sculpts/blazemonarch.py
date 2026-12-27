# Blazemonarch (No. 2668 of our own, grown from Pyroar) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/blazemonarch.py -- <the export's Blazemonarch.glb> <out.glb>
# From its drawing and its three views, measured in its own height: a sturdy tan lion with a broad, calm face, cream at the
# cheeks and the chin, turned to whoever looks at him; round it a wide mane of dark red run through with tongues of orange
# and gold, that goes all the way round the face, down the breast to one point between the forelegs and along the back to
# the rump; over the brow a crown of tall flames about an orange stone; golden fur wound round the forelegs; and a long
# tail that curves up to a flame. The mane is four closed sheets whose hems alone part (majesthound.py's pelt), its fire
# painted into their locks.
# blazemonarch(mane=0) is the lioness (blazemonarchf.py): the same beast with a bare neck, breast and elbows.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, frames, smoothstep, inside, outward, sibling, args

mh = sibling("majesthound")
ex, lx, so, ramp, lick, eyes_of, pelt, round_, pillow, traced = mh.ex, mh.lx, mh.so, mh.ramp, mh.lick, mh.eyes_of, mh.pelt, mh.round_, mh.pillow, mh.traced
cutout = sibling("totemsight").cutout

TAN, TANDK, TANLT, CREAM, CREAMDK = "#C48D50", "#9A683A", "#D9A66A", "#F0DBAE", "#D2B47E"
RED, REDDK, REDLT, FIRE, GOLD = "#B02E1F", "#7E1D18", "#CB4522", "#EC7A26", "#F9BE3C"
BAND, BANDDK, BANDLT, NOSE, INK, CLAW, IRIS = "#F0B433", "#C97E20", "#FAD666", "#5B3328", "#2A1812", "#352A2A", "#E8702A"
SC = 0.776
UP, E = np.array([0, 0, 1.0]), np.array([0.8525, 0.5227, 0])
FORE = {"R": (0.105, -0.225, 0), "L": (0.105, -0.18, 0)}
HIND = {"R": (0.112, 0.235, 0), "L": (0.112, 0.185, 0)}


def burn(seed=0.0, every=2, start=0.18, wide=0.62, lo=RED, dk=REDDK, lt=REDLT):
    """The colours of a tier of the mane: dark red from its root, brighter to its points, and up every so many locks one tongue
    of fire, orange about a golden heart, that sways as it goes and ends in a point both ways."""
    def tone(u, w, s, i):
        C = ramp(w, [(0, dk), (0.3, lo), (0.75, lo), (1, lt)]); e = smoothstep(0.84, 1.0, np.abs(s)) * smoothstep(0.35, 0.7, w); C = C * (1 - 0.6 * e[:, None]) + srgb(dk) * 0.6 * e[:, None]
        on = (np.round(i + seed) % every == 0); t = np.clip((w - start) / (0.97 - start), 0, 1); lens = np.sin(np.pi * t ** 0.8) ** 0.9 * wide; d = np.abs(s - 0.3 * np.sin(5.5 * w + seed)); a = smoothstep(0.0, 0.1, lens - d) * on; g = smoothstep(0.0, 0.1, lens * 0.52 - d) * on
        C = C * (1 - a[:, None]) + srgb(FIRE) * a[:, None]; return C * (1 - g[:, None]) + srgb(GOLD) * g[:, None]
    return tone


def tongue(b, name, pts, wide, face, bone, stops=(REDLT, FIRE, GOLD), f=0.42, heart=0.55, n=15, m=12, mirror=False, **kw):
    """One flame along a curve: half its width at its points, flattened toward face, its edge, its body and its heart coloured."""
    L = spline(np.array(pts, float), n=n); T, A, B = frames(L, face=face); t = np.linspace(0, 1, n); r = np.maximum(np.interp(t, np.linspace(0, 1, len(wide)), wide), 0.0008); a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    V = (L[:, None] + A[:, None] * (np.cos(a)[None] * r[:, None])[..., None] + B[:, None] * (np.sin(a)[None] * r[:, None] * f)[..., None]).reshape(-1, 3); F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    s, w = np.abs(np.tile(np.cos(a), n)), np.repeat(t, m); C = np.tile(srgb(stops[1]), (n * m, 1)); e = np.clip(smoothstep(0.62, 0.95, s) + smoothstep(0.55, 0.95, w), 0, 1)[:, None]; C = C * (1 - e) + srgb(stops[0]) * e; g = (smoothstep(0.0, 0.2, heart * (1 - w / 0.72) - s) * (w < 0.72))[:, None]; C = C * (1 - g) + srgb(stops[2]) * g
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, mirror=mirror, surface="fur", **kw)


def paw(b, name, T, bone, r=(0.056, 0.07, 0.04)):
    A = lambda s: np.array(T[s], float); b.each(name, lambda s: ell(A(s) + (0, -0.022, r[2] * 0.95), r), TAN, bone)
    for i, q in enumerate((-0.75, -0.26, 0.26, 0.75)):
        t = lambda s, q=q: A(s) + (q * r[0] * 0.95, -0.022 - r[1] * (0.86 - 0.26 * q * q), r[2] * 0.62)
        b.each(f"{name}toe{i}", lambda s, t=t: ell(t(s), (r[0] * 0.3, r[1] * 0.36, r[2] * 0.66), sub=3), TAN, bone)
        b.each(f"{name}claw{i}", lambda s, t=t: lick([t(s) + (0, -r[1] * 0.24, 0.004), t(s) + (0, -r[1] * 0.46, 0.0), t(s) + (0, -r[1] * 0.56, -0.018)], [0.0098, 0.0082, 0.001], (1, 0, 0), 0.9), CLAW, bone, fuse=False, surface="shell")


def add_body(b):
    b.add("chest", ell((0, -0.185, 0.43), (0.135, 0.13, 0.16)), TAN, "body"); b.add("barrel", ell((0, 0.02, 0.395), (0.112, 0.21, 0.115)), TAN, "body"); b.add("rump", ell((0, 0.17, 0.395), (0.115, 0.12, 0.12)), TAN, "body")
    b.add("neck", tube([(0, -0.15, 0.49), (0, -0.225, 0.58), (0, -0.3, 0.66)], [0.12, 0.1, 0.085], seg=22), TAN, "head")
    A = lambda T, s: np.array(T[s], float)
    b.each("shoulder", lambda s: ell((0.095, -0.17 + 0.4 * (FORE[s][1] + 0.2), 0.4), (0.062, 0.082, 0.12), rot=(12, 0, 0)), TAN, "leg{s}")
    b.each("fore", lambda s: tube([(0.102, -0.165 + 0.5 * (FORE[s][1] + 0.2), 0.36), A(FORE, s) + (0, 0.032, 0.25), A(FORE, s) + (0, 0.008, 0.13), A(FORE, s) + (0, 0, 0.05)], [0.064, 0.053, 0.0445, 0.046], seg=18), TAN, "leg{s}")
    b.each("thigh", lambda s: ell((0.098, 0.165 + 0.4 * (HIND[s][1] - 0.2), 0.36), (0.066, 0.1, 0.13), rot=(-16, 0, 0)), TAN, "hind{s}")
    b.each("shin", lambda s: tube([(0.106, 0.13 + 0.5 * (HIND[s][1] - 0.2), 0.3), A(HIND, s) + (0, -0.015, 0.225), A(HIND, s) + (0, 0.042, 0.145), A(HIND, s) + (0, 0.018, 0.05)], [0.066, 0.052, 0.0385, 0.041], seg=18), TAN, "hind{s}")
    paw(b, "paw", FORE, "leg{s}"); paw(b, "hpaw", HIND, "hind{s}", (0.052, 0.066, 0.036))
    b.add("tail", tube([TAILAT(0, 0.41, 0.19), TAILAT(0.07, 0.33), TAILAT(0.16, 0.262), TAILAT(0.25, 0.27), TAILAT(0.3, 0.345), TAILAT(0.28, 0.44)], [0.042, 0.029, 0.0235, 0.0215, 0.02, 0.0185], seg=14), TAN, "tail")
    T = ["chest", "barrel", "rump", "thigh", "shoulder"]; b.paint(lambda P: 0.85 * smoothstep(0.33, 0.29, P[:, 2]) * (np.abs(P[:, 0]) < 0.075) * smoothstep(-0.12, -0.05, P[:, 1]), CREAMDK, on=["chest", "barrel", "rump"])
    b.paint(lambda P: 0.45 * smoothstep(0.24, 0.08, P[:, 2]), TANDK, on=["fore", "shin", "paw", "hpaw"]); b.paint(lambda P: 0.6 * smoothstep(0.075, 0.045, np.abs(P[:, 0])) * (P[:, 2] < 0.33), TANDK, on=["thigh", "shin", "fore", "shoulder"])


def TAILAT(d, z, y=0.2):
    """The tail stands in one plane, broad to both of the game's cameras: d along it, z high."""
    return np.array([0, y, z]) + E * d + (0, 0.05 * min(d / 0.1, 1), 0)


def add_tail_flame(b):
    O = [(585, 905, 1), (540, 880), (490, 862), (432, 828, 1), (478, 832), (430, 770), (402, 705), (388, 596, 1), (418, 640), (436, 690), (442, 620), (470, 552), (505, 500), (524, 450, 1), (524, 495), (508, 545), (560, 500), (592, 440, 1), (602, 470), (612, 440), (598, 378, 1), (640, 425), (658, 482), (648, 540), (622, 592), (664, 526, 1), (656, 584), (618, 650), (620, 716), (644, 664), (664, 616, 1), (662, 690), (676, 760), (654, 822), (690, 824, 1), (654, 866), (640, 905, 1)]
    K = 0.00072; o = TAILAT(0.278, 0.43); n = np.array([0.5227, -0.8525, 0]); at = lambda u, v, h: o + E * ((612 - u) * K)[:, None] + UP * ((895 - v) * K)[:, None] + n * h[:, None]
    H = traced([(616, 895, 1), (540, 836), (480, 776), (448, 700, 1), (480, 738), (476, 680), (500, 622), (548, 560, 1), (530, 640), (548, 730), (582, 760), (574, 700), (566, 640, 1), (606, 720), (622, 820)])
    def tone(u, v, k):
        C = ramp(k, [(0, RED), (0.3, REDLT), (0.6, FIRE), (1, FIRE)]); s = lx.poly_mask(u, v, H, 7)[:, None]; return C * (1 - s) + srgb(GOLD) * s
    pillow(b, "tailflame", traced(O), at, 0.045, "tail", tone, fine=11.0, rim=0.004, surface="fur")


def add_mane(b, mane):
    # down the breast to one point, over the shoulders, and up between them
    if mane:
        R = round_([(0, -0.335, 0.6), (0.1, -0.22, 0.62), (0, -0.09, 0.64)]); H = round_([(0, -0.345, 0.235), (0.075, -0.335, 0.32), (0.155, -0.27, 0.365), (0.185, -0.16, 0.4), (0.16, -0.04, 0.45), (0.08, 0.03, 0.51), (0, 0.05, 0.53)])
        way = [(1.5, 1.08, 0.93), (1.1, 1.0, 0.86), (1.5, 1.12, 0.92), (1.1, 1.0, 0.86), (1.4, 1.1, 0.9), (1.1, 1.0, 0.86)]; gaps = [0.9] + [q[2] for q in way]
        lk = [(2.3, 1.1, 0.0, gaps[0])] + [(w, l, -0.4, g) for w, l, g in way] + [(1.2, 1.0, 0.0, gaps[-1])] + [(w, l, 0.4, g) for (w, l, _), g in zip(way[::-1], gaps[:-1][::-1])]
        pelt(b, "breast", mh.cape(R, H, out=0.6, drop=1.15, sweep=0.05), lk, "body", burn(0, 2), nu=11, nv=20, thick=0.026, puff=0.02, flick=0.022, start=-lk[0][0] / 2 / sum(q[0] for q in lk), furrow=(0.4, 0.95), surface="fur")
    # along the back to the rump, in two long points with the tail between them
    L = spline([(0, y, z) for y, z in ((-0.2, 0.66), (-0.08, 0.61), (0.03, 0.55), (0.13, 0.525), (0.22, 0.505), (0.305, 0.45), (0.385, 0.375))], n=80)[:, 1:]; big = 1.0 if mane else 0.72
    def at(u, w):
        q = u * 2 - 1; i = np.clip(w, 0, 1.15) / 1.15 * 79; y, z = (np.interp(i, np.arange(80), L[:, k]) for k in (0, 1)); half = np.interp(w, [0, 0.25, 0.6, 1, 1.15], [0.075, 0.15, 0.152, 0.15, 0.135]) * big
        z = z if mane else z + 0.016 * smoothstep(0.1, 0.45, w)              # hers lies clear of the haunches that rise under it
        return np.stack([np.sin(q * 1.35) / math.sin(1.35) * half, y - 0.06 * q ** 2 * w, z - (half * 0.72) * np.abs(q) ** 2.2 * np.interp(w, [0, 0.3, 1.1], [0.5, 1.0, 0.75])], -1)
    lk = [(1.0, 0.72, 0.4, 0.7), (1.2, 0.9, 0.4, 0.8), (1.5, 1.12, 0.35, 0.82), (1.0, 0.92, 0.0, 0.82), (1.5, 1.12, -0.35, 0.8), (1.2, 0.9, -0.4, 0.7), (1.0, 0.72, -0.4, 0.62)]
    if not mane:
        lk = [(1.0, 0.56, 0.4, 0.52), (1.2, 0.76, 0.4, 0.66)] + lk[2:4] + [(1.5, 1.1, -0.35, 0.66), (1.2, 0.76, -0.4, 0.52), (1.0, 0.56, -0.4, 0.5)]
    pelt(b, "cape", at, lk, "body", burn(0, 2, 0.3), nu=13, nv=18, valley=0.62, thick=0.024 if mane else 0.05, puff=0.016 if mane else 0.012, flick=0.02 if mane else 0.0, closed=False, furrow=(0.45, 0.9), surface="fur")


def add_cuffs(b, mane):
    for sd, s in (("R", 1), ("L", -1)):
        c = np.array(FORE[sd]) * (s, 1, 1)
        def ring(z0, z1, r0, r1, lean):
            def at(u, w):
                a = 2 * math.pi * u; q = np.clip(w, 0, 1.3); r = r0 + (r1 - r0) * q ** 1.3; z = z0 + (z1 - z0) * q; back = np.interp(z, [0.05, 0.13, 0.25, 0.36], [0, 0.008, 0.032, 0.055]); return np.stack([c[0] + r * np.sin(a), c[1] + back - r * np.cos(a) * 1.05 + lean * q ** 2, z], -1)
            return at
        def gold(u, w, s_, i):
            C = ramp(w, [(0, BANDDK), (0.25, BAND), (0.7, BAND), (1, BANDLT)]); e = smoothstep(0.8, 1, np.abs(s_)) * smoothstep(0.3, 0.6, w) * 0.7; return C * (1 - e[:, None]) + srgb(BANDDK) * e[:, None]
        K = dict(nu=7, nv=9, thick=0.013, puff=0.008, flick=0.008, furrow=(0.35, 0.9), surface="fur")
        pelt(b, "cuff" + sd, ring(0.2, 0.085, 0.045, 0.063, -0.004), [(1 + 0.3 * (i % 2), 0.94 + 0.12 * (i % 2), 0.0) for i in range(8)], "leg" + sd, gold, valley=0.7, **K)
        pelt(b, "cuffup" + sd, ring(0.165, 0.315, 0.045, 0.072, 0.02), [(1 + 0.3 * (i % 2), 0.9 + 0.16 * (i % 2) + 0.1 * (2 < i < 6), 0.0) for i in range(8)], "leg" + sd, gold, valley=0.62, **K)
        if mane:                                                             # the dark lock at his elbow is his mane's last: she has none
            p = np.array([0.135 * s, c[1] + 0.075, 0.4]); tongue(b, "elbow" + sd, [p, p + (0.012 * s, 0.028, -0.06), p + (0.006 * s, 0.04, -0.12), p + (0, 0.02, -0.19)], [0.008, 0.034, 0.03, 0.001], (0.9 * s, -0.3, 0.1), "leg" + sd, (REDDK, RED, REDLT), heart=0.4, f=0.5)


# ---- the head, written looking straight ahead -------------------------------------------------------------------------------
def add_head(b):
    f = "head"
    b.add("skull", ell((0, -0.32, 0.69), (0.104, 0.1, 0.095)), TAN, f); b.add("cheek", ell((0.064, -0.352, 0.636), (0.053, 0.068, 0.057)), TAN, f, mirror=True)
    b.add("bridge", tube([(0, -0.385, 0.738), (0, -0.425, 0.692), (0, -0.466, 0.65)], [0.044, 0.038, 0.032], seg=16), TAN, f)
    b.add("browridge", ell((0.047, -0.402, 0.726), (0.039, 0.024, 0.017), rot=(0, 10, 14)), TAN, f, mirror=True)
    b.add("lip", ell((0.03, -0.445, 0.612), (0.04, 0.044, 0.034)), CREAM, f, mirror=True); b.add("chin", ell((0, -0.424, 0.576), (0.036, 0.04, 0.03)), CREAM, f)
    b.paint(lambda P: 0.6 * inside(np.hypot((np.abs(P[:, 0]) - 0.05) / 0.028, (P[:, 2] - 0.695) / 0.02) - 1, 0.35) * (P[:, 1] < -0.32), TANDK, on=["skull", "cheek", "browridge"])
    b.paint(lambda P: smoothstep(0.0, 0.012, np.abs(P[:, 0]) - 0.082 + 0.35 * np.clip(P[:, 2] - 0.655, 0, 1)) * smoothstep(0.7, 0.68, P[:, 2]), CREAM, on=["cheek", "skull"])


def add_face(b, tree):
    near = lambda x, z: np.array(tree.ray_cast(Vector((x, -0.8, z)), Vector((0, 1, 0)))[0])
    def nose(V):
        V = V.copy(); d = np.clip(-V[:, 2], 0, 1); V[:, 0] *= 1 - 0.6 * d; return V
    b.add("nose", ell(near(0, 0.655) + (0, 0.004, 0), (0.0315, 0.016, 0.021), sub=3, deform=nose), NOSE, "head", fuse=False, surface="skin")
    r = lambda n, t: np.interp(np.linspace(0, 1, n), [0, 0.7, 1], t)
    b.add("philtrum", outward(tube([near(0, 0.637), near(0, 0.622), near(0, 0.607)], [0.0036, 0.0034, 0.0032], seg=6, per=4)), INK, "head", fuse=False, surface="skin")
    for s in (1, -1):
        L = spline([near(x * s, z) for x, z in ((0.001, 0.607), (0.014, 0.599), (0.032, 0.597), (0.047, 0.5945), (0.056, 0.589))], n=16); b.add(f"mouth{s}", outward(tube(L, r(16, [0.0036, 0.0046, 0.0012]), seg=6, per=1)), INK, "head", fuse=False, surface="skin")
        f = so.Face(tree, (0.036 * s, -0.41, 0.749), unit(0.3 * s, -0.85, 0.45)); b.add(f"browspot{s}", cutout(f.at, so.oval(0.0135, 0.0095, (0.0, 0.0), n=12), 0.003, 0.006, 0.014), CREAM, "head", fuse=False, surface="fur")
    lx.lock(b, "beard", [(0, -0.43, 0.572), (0, -0.44, 0.545), (0, -0.437, 0.512)], [0.028, 0.022, 0.001], (0, 1, 0.2), CREAM, "head", f=0.8, fuse=False, seg=12, surface="fur")


def add_ears(b):
    c = np.array([0.114, -0.372, 0.772]); n = unit(0.4, -0.9, 0.15); x = unit(*np.cross(UP, n)); y = np.cross(n, x)
    def dish(r, h, z0):
        V, F = ell((0, 0, 0), (1, 1, 1), sub=3 if z0 == 0 else 2); return outward((c + np.outer(V[:, 0] * r, x) + np.outer(V[:, 1] * r * 1.08, y) + np.outer(V[:, 2] * h + z0, n), F))
    b.add("ear", dish(0.041, 0.019, 0), TAN, "head", fuse=False, mirror=True, surface="fur"); b.add("earin", dish(0.027, 0.0095, 0.0125), TANDK, "head", fuse=False, mirror=True, surface="fur")
    lx.lock(b, "eartuft", [c + n * 0.012 - y * 0.03, c + n * 0.024 - y * 0.008, c + n * 0.022 + y * 0.014], [0.014, 0.0105, 0.001], n, CREAM, "head", f=0.6, fuse=False, mirror=True, seg=8, surface="fur")


def add_halo(b):
    """The mane about the face: two tiers that open round it like a sunflower's, the hinder one longer and hanging lower."""
    def wheel(c, r0, y0, y1, reach, fall):
        T = np.array(reach, float)
        def at(u, w):
            a = 2 * math.pi * u; d = np.abs((np.degrees(a) + 180) % 360 - 180); r1 = np.interp(d, T[:, 0], T[:, 1]); q = np.clip(w, 0, 1.3); r = r0 + (r1 - r0) * np.sin(np.clip(q, 0, 1.2) * math.pi / 2 * 0.95) ** 0.95
            return np.stack([r * np.sin(a), y0 + (y1 - y0) * q ** 1.8, c - r * np.cos(a) - fall * q ** 2], -1)
        return at
    lk = lambda n, l: [(1.3 if i % 2 == 0 else 0.95, l * (1.14 if i % 2 == 0 else 0.95) + 0.04 * math.sin(2.3 * i), 0.35 * (1 if i > n / 2 else -1) * (i > 0), 0.6) for i in range(n)]
    start = lambda L: -L[0][0] / 2 / sum(q[0] for q in L)
    L = lk(14, 1.0); pelt(b, "manefar", wheel(0.675, 0.085, -0.27, -0.09, [(0, 0.27), (50, 0.25), (90, 0.235), (140, 0.225), (180, 0.22)], 0.05), L, nod, burn(1, 2), nu=9, nv=16, thick=0.026, puff=0.018, flick=0.03, start=start(L), furrow=(0.35, 0.9), surface="fur")
    L = lk(14, 1.0); pelt(b, "manenear", wheel(0.675, 0.092, -0.335, -0.215, [(0, 0.2), (45, 0.2), (90, 0.19), (140, 0.17), (180, 0.165)], 0.035), L, "head", burn(0, 2, 0.12), nu=9, nv=14, thick=0.026, puff=0.018, flick=0.03, start=start(L), furrow=(0.35, 0.9), surface="fur")
    def collar(u, w):
        a = np.radians(118) * (2 * u - 1); d = np.abs(np.degrees(a)); q = np.clip(w, 0, 1.3); r = 0.07 + (np.interp(d, [0, 40, 80, 118], [0.165, 0.162, 0.152, 0.128]) - 0.07) * q; return np.stack([r * np.sin(a), -0.392 + 0.05 * q ** 1.6 + 0.045 * (d / 118) ** 2, 0.667 - r * np.cos(a)], -1)
    def cream(u, w, s, i):
        C = ramp(w, [(0, CREAMDK), (0.45, "#E6CC99"), (0.75, CREAM), (1, CREAM)]); e = smoothstep(0.84, 1.0, np.abs(s)) * smoothstep(0.55, 0.8, w) * 0.7; return C * (1 - e[:, None]) + srgb(CREAMDK) * e[:, None]
    pelt(b, "collar", collar, [(1.0, 0.98, 0.45), (1.4, 1.16, 0.5), (1.3, 1.1, 0.4), (1.5, 1.2, 0.0), (1.3, 1.1, -0.4), (1.4, 1.16, -0.5), (1.0, 0.98, -0.45)], "head", cream, nu=11, nv=13, valley=0.76, thick=0.024, puff=0.008, flick=0.01, closed=False, furrow=(0.55, 0.95), surface="fur")      # cream from ear to ear under the jaw


def add_cowl(b, wide=1.0):
    """The mane behind the head: over the crown of it and down the neck to the shoulders."""
    T = np.array([(0, 0.03, 0.795, 0), (0.12, 0.085, 0.785, 0), (0.3, 0.132, 0.74, 0.004), (0.55, 0.158, 0.65, 0.02), (0.8, 0.17, 0.555, 0.045), (1.12, 0.172, 0.43, 0.09)])
    def at(u, w):
        a = np.radians(112) * (2 * u - 1); r, z, y = (np.interp(w, T[:, 0], T[:, j]) for j in (1, 2, 3)); return np.stack([r * np.sin(a) * wide, -0.285 + y + r * np.cos(a), z], -1)
    pelt(b, "cowl", at, [(1.4 if i % 2 == 0 else 1.0, 1.1 if i % 2 == 0 else 0.94, 0.3 * (1 if i < 4 else -1) * (i != 4), 0.8) for i in range(9)], nod, burn(1, 2, 0.35), nu=9, nv=16, thick=0.026, puff=0.02, flick=0.025, closed=False, furrow=(0.4, 0.9), surface="fur")


def add_nape(b):
    """The lioness's one mane, from her crown down the back of her head to what lies along her back."""
    L = spline([(0, y, z) for y, z in ((-0.315, 0.79), (-0.24, 0.772), (-0.203, 0.7), (-0.17, 0.635), (-0.105, 0.585), (-0.02, 0.548))], n=60)[:, 1:]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); t = np.arange(60)
    def at(u, w):
        q = u * 2 - 1; i = np.clip(w, 0, 1.12) / 1.12 * 59; y, z, ty, tz = (np.interp(i, t, V) for V in (L[:, 0], L[:, 1], T[:, 0], T[:, 1])); half = np.interp(w, [0, 0.3, 0.7, 1.1], [0.05, 0.072, 0.078, 0.07]); d = half * 0.42 * q ** 2 - 0.006
        return np.stack([np.sin(q * 1.2) / math.sin(1.2) * half, y + tz * d, z - ty * d], -1)
    pelt(b, "nape", at, [(1.0, 0.94, 0.3, 0.8), (1.5, 1.1, 0.0, 0.8), (1.0, 0.94, -0.3, 0.8)], nod, burn(1, 2, 0.2), nu=13, nv=20, thick=0.024, puff=0.014, flick=0.015, closed=False, furrow=(0.4, 0.9), surface="fur")


def nod(P, nb, bi):
    k = smoothstep(0.4 * SC, 0.62 * SC, P[:, 2]); W = np.zeros((len(P), nb)); W[:, bi["head"]] = 0.45 + 0.55 * k; W[:, bi["body"]] = 0.55 * (1 - k); return W


def add_crown(b, high):
    O = np.array([0, -0.36, 0.77]); c = lambda x, z, y: O + (x, y, z * high)
    Z = (REDLT, FIRE, GOLD); D = (REDDK, RED, REDLT)
    tongue(b, "crown0", [c(0, -0.028 / high, -0.045), c(0.0, 0.07, -0.045), c(-0.012, 0.15, -0.02), c(0.004, 0.235, 0.0), c(-0.002, 0.3, 0.012)], [0.03, 0.046, 0.04, 0.02, 0.001], (0, -1, 0.15), "head", Z, heart=0.55)
    for i, (P, w, S) in enumerate((([(0.034, -0.02, -0.035), (0.052, 0.06, -0.03), (0.05, 0.13, -0.01), (0.068, 0.2, 0.0)], 0.032, Z), ([(0.062, -0.02, -0.02), (0.098, 0.05, -0.01), (0.108, 0.115, 0.005), (0.142, 0.185, 0.01)], 0.033, Z), ([(0.085, 0.0, 0.03), (0.13, 0.045, 0.045), (0.152, 0.085, 0.05), (0.195, 0.12, 0.05)], 0.03, Z),
                                   ([(0.02, 0.0, 0.03), (0.032, 0.09, 0.035), (0.022, 0.16, 0.05), (0.036, 0.225, 0.06)], 0.034, D), ([(0.056, 0.0, 0.035), (0.082, 0.08, 0.045), (0.084, 0.14, 0.055), (0.108, 0.195, 0.065)], 0.034, D), ([(0.0, 0.01, 0.075), (0.012, 0.09, 0.09), (-0.004, 0.15, 0.115), (0.01, 0.2, 0.14)], 0.036, D))):
        for s in ((1, -1) if P[0][0] else (1,)):
            tongue(b, f"crown{i + 1}{s}", [c(x * s, z, y) for x, z, y in P], [w * 0.75, w, w * 0.72, 0.001], (0.25 * s, -1, 0.15), "head", S, heart=0.48)
    p = c(0, 0, -0.089) + (0, 0, -0.006); V, F = ell((0, 0, 0), (0.0185, 0.013, 0.036), sub=2, deform=lambda V: V * np.stack([(1 - np.abs(V[:, 2])) ** 0.35, np.ones(len(V)), np.ones(len(V))], 1)); b.add("stone", outward((V + p, F)), "#F07C2C", "head", fuse=False, surface="shell")


CALM = [(-1.12, -0.3), (-0.6, 0.24), (0.0, 0.54), (0.6, 0.6), (1.16, 0.4), (0.92, -0.22), (0.45, -0.68), (-0.1, -0.82), (-0.7, -0.68)]


def blazemonarch(src, out, mane=1.0, crown=1.0):
    k = Kit(src, coat="fur"); b = mh.Hound(k, SC)
    add_body(b); add_tail_flame(b); add_mane(b, mane); add_cuffs(b, mane)
    b.look((0, -0.24, 0.6), yaw=15, size=1.16); add_head(b); tree = b.skin(0.0082); add_face(b, tree); add_ears(b); add_crown(b, crown)
    if mane:
        add_cowl(b); add_halo(b)
    else:
        add_nape(b)
    b.ahead()
    def weigh(P, W, bi):
        h = W[:, bi["head"]] * (1 - smoothstep(0.47, 0.62, P[:, 2] / SC)); W[:, bi["head"]] -= h; W[:, bi["body"]] += h; return W
    k.weigh = weigh; b.build(voxel=0.009, smooth=4, band=0.006, wband=0.05)
    b.again()
    eyes_of(b, tree, (0.0505, -0.41, 0.6925), unit(0.4, -0.91, 0.08), (0.026, 0.0175), CALM,
            [(None, "#F6E3C0", None), (so.oval(0.6, 0.98, (0.02, -0.06), n=20), lambda u, v: ramp(v, [(-0.8, "#F7A548"), (0.2, IRIS), (0.8, "#A33A18")]), None), (so.oval(0.27, 0.5, (0.02, -0.04), n=14), "#24120C", None), (so.oval(0.15, 0.19, (0.2, 0.2), n=10), "#FFFFFF", None)],
            INK, brow=(0.1, 0.45), line=0.34, rim=1.2, base=0.002, lashes=([(-1.3, -0.16), (-0.6, 0.38), (0.05, 0.7), (0.7, 0.74), (1.36, 0.5)], 0.006))
    b.ahead(); k.export(out)


if __name__ == "__main__":
    blazemonarch(*args())
