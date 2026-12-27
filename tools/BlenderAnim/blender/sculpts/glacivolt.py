# Glacivolt (No. 2881 of our own, grown from Arctozolt) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glacivolt.py -- <the export's Glacivolt.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2881-Glacivolt.jpg): the shivering halves of Arctozolt healed into
# one beast that no longer feels the cold. The bird is now its whole front, a yellow eagle's head on a feathered neck, a
# yellow breast and two arms like a great ape's, shaggy and twice as thick below as above, that hang from its shoulders to
# the ground and end in hooked hands of ice; the frozen sea beast is its hind part, pale blue, on two heavy legs with a tail
# that curls up behind; and the snow that capped the forebear has frozen hard into a mantle of crystals, tall over the
# shoulders, hanging in a short point before the breast and lying in rows down the back.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, smoothstep, outward, tri, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
lick = sibling("kirinine").lick
pelt = sibling("majesthound").pelt
lit = sibling("excavabbit").lit
eyes_of = sibling("excavabbit").eyes_of
crystal = sibling("borealeon").crystal
ease = sibling("aurelias").ease

YEL = ("#B8922A", "#EBD02E", "#F8E860")                                   # shade, feather, light
# its hide is a blue well below its ice, whose darkest shade stays paler, since its shiny has slate for the one and lilac for the other
HIDE, HIDED = "#98C0DC", "#76A2C8"
FROST, ICE = "#D6E8F1", ("#F3FAFD", "#E2F0F7", "#CDE2ED", "#B4D2E2")       # light first
HAND = ("#B4D2E2", "#DDECF4", "#F3FAFD")
BEAK, INK = ("#7E7046", "#B09E68", "#D2C290"), "#1D1A1C"

H, HR = np.array([0, -0.158, 0.742]), np.array([0.088, 0.092, 0.084])      # the head


# ==== the beast ================================================================================================================
TAIL = [(0, 0.060, 0.320), (0.030, 0.165, 0.245), (0.090, 0.260, 0.205), (0.165, 0.318, 0.235), (0.215, 0.332, 0.325), (0.228, 0.322, 0.425), (0.246, 0.320, 0.510), (0.290, 0.330, 0.560)]
TRAD = [0.132, 0.106, 0.082, 0.066, 0.053, 0.041, 0.027, 0.006]


def add_body(b):
    A = lambda n, c, r, col=HIDE, bone="body", **kw: b.add(n, ell(c, r, **kw), col, bone)
    A("belly", (0, 0.000, 0.350), (0.146, 0.150, 0.130)); A("rump", (0, 0.065, 0.345), (0.140, 0.110, 0.125))
    A("chest", (0, -0.100, 0.452), (0.148, 0.116, 0.124), YEL[1])
    A("mantle", (0, -0.035, 0.500), (0.166, 0.150, 0.118), FROST, rot=(-28, 0, 0)); b.add("collar", ell((0.088, -0.085, 0.520), (0.084, 0.092, 0.068)), FROST, "body", mirror=True)
    b.add("neck", tube([(0, -0.085, 0.520), (0, -0.120, 0.600), (0, -0.145, 0.690)], [0.102, 0.090, 0.084], seg=22), YEL[1], "head"); A("throat", (0, -0.174, 0.590), (0.060, 0.046, 0.080), YEL[1], "head")
    b.add("tail", tube(TAIL, TRAD, seg=20), HIDE, "tail")
    b.add("thigh", ell((0.122, 0.030, 0.250), (0.080, 0.106, 0.118), rot=(-12, 0, 0)), HIDE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.130, 0.012, 0.210), (0.140, 0.010, 0.130), (0.143, 0.020, 0.060)], [0.078, 0.060, 0.060]), HIDE, "leg{s}", mirror=True)
    b.add("foot", ell((0.146, -0.012, 0.032), (0.069, 0.084, 0.032)), HIDE, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((-0.040, -0.058), (0.002, -0.074), (0.044, -0.060))):
        b.add(f"toe{i}", ell((0.146 + x, y, 0.024), (0.0240, 0.036, 0.0235), sub=3), HIDE, "leg{s}", mirror=True)
        P = [(0.146 + x * 1.05, y - 0.018, 0.027), (0.146 + x * 1.15, y - 0.044, 0.026), (0.146 + x * 1.22, y - 0.066, 0.006)]; V, F = outward(tube(P, [0.0185, 0.0150, 0.0015], seg=10, per=4)); b.add(f"claw{i}", (V, F), None, "leg{s}", tint=lit(V, F, HAND), fuse=False, mirror=True, surface="shell")


def paint_body(b):
    hide = ["belly", "rump", "tail", "thigh"]
    b.paint(lambda P: inside(P[:, 2] - 0.262 + 0.4 * (P[:, 1] - 0.0), 0.035) * inside(np.abs(P[:, 0]) - 0.105, 0.02), HIDED, on=["belly", "rump"])
    # frost: down off the mantle onto the rump, and along the top of the tail, dripping at its edge
    L = spline(TAIL, n=80); R = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, 8), TRAD)
    def rime(P):
        j = np.argmin(((P[:, None] - L[None]) ** 2).sum(2), 1); s = j / 79.0; h = (P[:, 2] - L[j, 2]) / R[j] - 0.25 * (P[:, 0] - L[j, 0]) / R[j]
        w = 0.34 + 0.20 * np.sin(s * 34 + 2.0 * np.sign(P[:, 0] - L[j, 0])) + 0.10 * np.sin(s * 71 + 1.0); top = inside(w - h, 0.16) * inside(s - 0.54, 0.03)
        return np.maximum(top, inside(0.70 + 0.05 * np.sin(P[:, 0] * 60 + P[:, 1] * 45) - s, 0.03))
    b.paint(rime, FROST, on=["tail", "rump"])


# ==== the mantle of ice ==========================================================================================================
def add_mantle(b, tree):
    n = [0]
    def ice(p, d, L, w, face=None, both=True, bone="body", thick=0.62):
        for s in ((1, -1) if both and abs(p[0]) > 1e-6 else (1,)):
            m = np.array([s, 1, 1.0]); q, e = np.array(p, float) * m, np.array(d, float) * m
            f = unit(*(np.array(face, float) * m)) if face is not None else unit(*(q - (0, -0.02, 0.44)))
            crystal(b, f"ice{n[0]}", q, e, f, L, w, bone, seed=n[0] * 3 + 5, tones=ICE, thick=thick, peak=0.60, root=0.70, sink=0.24); n[0] += 1
    # tall ones over the shoulders, thrown up and back like wings
    for p, d, L, w in (((0.092, -0.010, 0.590), (0.30, 0.42, 1.0), 0.245, 0.084), ((0.050, 0.030, 0.585), (0.16, 0.62, 0.90), 0.180, 0.070), ((0.126, -0.030, 0.575), (0.58, 0.40, 0.95), 0.200, 0.076), ((0.140, 0.010, 0.555), (0.72, 0.66, 0.62), 0.185, 0.072), ((0.150, -0.045, 0.555), (0.92, 0.26, 0.60), 0.150, 0.066),
                       ((0.112, 0.040, 0.550), (0.50, 0.92, 0.42), 0.165, 0.066), ((0.150, -0.005, 0.520), (0.95, 0.52, 0.14), 0.140, 0.062)):
        ice(p, d, L, w, (0.52, -0.80, 0.25))
    # the collar: a low row that stands out round the neck, and under it one that hangs before the breast to a point
    for p, d, L, w in (((0.112, -0.150, 0.548), (0.50, -0.42, 0.72), 0.135, 0.062), ((0.142, -0.112, 0.560), (0.82, -0.22, 0.56), 0.150, 0.064), ((0.156, -0.070, 0.550), (0.98, 0.00, 0.34), 0.145, 0.062)):
        ice(p, d, L, w, (0.2, -0.75, 0.6))
    for p, d, L, w in (((0.0, -0.214, 0.512), (0, -0.18, -1), 0.112, 0.078), ((0.050, -0.208, 0.524), (0.02, -0.22, -1), 0.090, 0.070), ((0.094, -0.192, 0.538), (0.16, -0.26, -1), 0.100, 0.072), ((0.138, -0.170, 0.550), (0.36, -0.32, -0.95), 0.096, 0.070), ((0.176, -0.138, 0.548), (0.60, -0.26, -0.85), 0.120, 0.076), ((0.200, -0.088, 0.530), (0.80, 0.02, -0.72), 0.126, 0.076), ((0.196, -0.030, 0.518), (0.74, 0.32, -0.72), 0.138, 0.076),
                       ((0.026, -0.206, 0.542), (0.10, -0.58, -0.70), 0.072, 0.056), ((0.074, -0.192, 0.556), (0.30, -0.60, -0.56), 0.080, 0.058), ((0.120, -0.172, 0.566), (0.52, -0.58, -0.36), 0.088, 0.060), ((0.168, -0.128, 0.552), (0.84, -0.34, -0.28), 0.104, 0.064)):
        ice(p, d, L, w, (p[0] * 3.0, -0.62, 0.42) if p[1] < -0.09 else (0.9, 0.1, 0.45))
    # rows lying down the back and the flanks, each over the next
    back = lambda a, t: (lambda o, d: tree.ray_cast(Vector(o - d * 0.5), Vector(d)))(np.array([0, -0.045 + 0.155 * t, 0.500 - 0.115 * t]), -np.array([math.sin(math.radians(a)), 0.60 * math.cos(math.radians(a)), 0.80 * math.cos(math.radians(a))]))
    for r, (t, A, L, w) in enumerate(((0.18, (0, 34, 66), 0.120, 0.066), (0.46, (17, 50, 80), 0.122, 0.066), (0.74, (0, 34, 66, 92), 0.120, 0.064), (1.02, (17, 50, 80), 0.112, 0.060), (1.26, (0, 34, 64), 0.096, 0.054))):
        for a in A:
            q = back(a, t)
            if q[0] is None:
                continue
            p, nr = np.array(q[0]), np.array(q[1]); d = np.array([0.10 * math.sin(math.radians(a)), 0.62, -0.80]); d = unit(*(d - nr * (d @ nr))); ice(p + nr * 0.004, d + nr * 0.24, L, w, nr, thick=0.5)
    # splinters on the tail, and icicles under its tip
    for p, d, L, w in (((0.045, 0.190, 0.340), (0.2, 0.6, 0.9), 0.062, 0.032), ((0.075, 0.235, 0.288), (0.35, 0.5, 0.9), 0.056, 0.030), ((0.140, 0.292, 0.298), (0.1, 0.4, 1.0), 0.050, 0.028)):
        ice(p, d, L, w, (0.5, -0.8, 0.2), both=False, bone="tail")
    for p, L, w in (((0.270, 0.324, 0.546), 0.062, 0.022), ((0.250, 0.318, 0.520), 0.088, 0.026), ((0.252, 0.324, 0.432), 0.060, 0.022), ((0.150, 0.345, 0.196), 0.056, 0.024)):
        ice(p, (0.05, 0.02, -1), L, w, (0.5, -0.8, 0.1), both=False, bone="tail")


# ==== the bird =================================================================================================================
def feather(b, name, P, r, axis, tones, bone, f=0.42, mirror=False):
    V, F = lick(P, r * np.interp(np.linspace(0, 1, len(P)), [0, 0.28, 0.62, 0.85, 1], [0.62, 1.0, 0.86, 0.46, 0.03]), axis, f)
    L = spline(P, per=8); a = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1.0); C = ramp(a, [(0, tones[0]), (0.35, tones[1]), (0.75, tones[1]), (1, tones[2])]); N = lit(V, F, ("#747474", "#BEBEBE", "#F4F4F4")) / srgb("#BEBEBE")
    b.add(name, (V, F), None, bone, tint=np.clip(C * (0.45 + 0.55 * N), 0, 1), fuse=False, mirror=mirror, surface="fur")


BK = 0.86                                                                             # its beak's size


def add_head(b):
    b.add("skull", ell(H, HR), YEL[1], "head"); b.add("face", ell(H + (0, -0.046, -0.014), (0.066, 0.058, 0.058)), YEL[1], "head"); b.add("nape", ell(H + (0, 0.036, 0.004), (0.088, 0.078, 0.086)), YEL[1], "head")
    B = H + (0, 0.012, -0.004); g.beak(b, B, lambda t: ramp(t, [(0, BEAK[1]), (0.3, BEAK[2]), (0.7, BEAK[1]), (1, BEAK[0])]), BEAK[0], size=BK)
    for s in (1, -1):
        b.add(f"nostril{s}", ell(B + np.array((s * 0.0305, -0.128, 0.018)) * (BK / 1.12), (0.0060, 0.0100, 0.0050), rot=(12, 0, 0), sub=2), INK, "head", fuse=False, surface="shell")


def add_plumage(b):
    n = 0; low = ("#D6B728", YEL[1], YEL[2])
    # off the brow and the crown, back and down the nape
    for x, y, z, d, L, r in ((0.0, -0.050, 0.070, (0, 0.62, 0.70), 0.085, 0.026), (0.030, -0.036, 0.070, (0.18, 0.72, 0.66), 0.088, 0.026), (0.0, 0.000, 0.084, (0, 0.86, 0.46), 0.110, 0.030), (0.044, 0.004, 0.072, (0.30, 0.88, 0.34), 0.112, 0.030), (0.066, -0.016, 0.050, (0.45, 0.88, 0.16), 0.092, 0.027), (0.0, 0.050, 0.080, (0, 1.0, 0.16), 0.118, 0.032),
                             (0.044, 0.056, 0.062, (0.32, 0.94, 0.02), 0.112, 0.031), (0.074, 0.030, 0.030, (0.62, 0.78, -0.10), 0.096, 0.030), (0.0, 0.092, 0.046, (0, 0.94, -0.34), 0.108, 0.032), (0.048, 0.090, 0.024, (0.36, 0.84, -0.42), 0.104, 0.032), (0.082, 0.040, -0.012, (0.62, 0.62, -0.52), 0.096, 0.031), (0.080, -0.004, -0.030, (0.62, 0.34, -0.76), 0.088, 0.029), (0.0, 0.100, 0.000, (0, 0.74, -0.68), 0.100, 0.032), (0.060, 0.080, -0.030, (0.44, 0.58, -0.70), 0.100, 0.032)):
        for s in ((1, -1) if x else (1,)):
            p, d_ = H + np.array([x * s, y, z]), unit(d[0] * s, d[1], d[2]); o = unit(*(p - H + np.array([0, -0.01, 0.0]))); o = unit(*(o - d_ * (o @ d_))); feather(b, f"crest{n}", [p - d_ * L * 0.32 - o * 0.014, p - o * 0.002, p + d_ * L * 0.5 + o * 0.004, p + d_ * L + o * 0.006], r, o, low if n % 3 else YEL, "head", f=0.5); n += 1


def add_ruff(b):
    """The neck's feathers: a sheet from under the cheeks whose hem hangs in locks, lowest in a point over the breast, and a
    shorter one over it from behind the beak."""
    for j, (top, low, back, n, over) in enumerate(((0.700, 0.500, 0.590, 9, 0.0), (0.735, 0.604, 0.640, 8, 0.010))):
        def at(u, w, top=top, low=low, back=back, over=over):
            a = 2 * math.pi * np.asarray(u, float); w = np.asarray(w, float); z = top + (low + (back - low) * ((1 - np.cos(a)) / 2) ** 0.7 - top) * w; y = np.interp(z, [0.48, 0.60, 0.70, 0.74], [-0.106, -0.124, -0.148, -0.156])
            r = np.interp(z, [0.48, 0.56, 0.66, 0.74], [0.096, 0.094, 0.090, 0.080]) + over * smoothstep(0.1, 0.5, w) + 0.006 * w - 0.030 * (1 - smoothstep(0, 0.22, w)); return np.stack(np.broadcast_arrays(r * np.sin(a), y - r * 1.06 * np.cos(a), z), -1)
        q = shag(21 + j, n, (0.84, 0.96), 0.0, (0.66, 0.78)); q[0] = (1.15, 0.985, 0.0, 0.70); pelt(b, f"ruff{j}", at, q, "head", feathered(0.45, YEL[1] if j else YEL[0]), nu=11, nv=11, thick=0.016, puff=0.013, flick=0.004, start=-0.5 / n, surface="fur")


def shag(seed, n, long=(0.80, 1.0), mid=0.0, up=(0.70, 0.80)):
    """Locks for a hem: n of them unlike one another; mid: how much longer the middle ones hang; up: how high they part."""
    g = np.random.RandomState(seed); return [(g.uniform(0.8, 1.25), g.uniform(*long) + mid * math.sin(math.pi * (i + 0.5) / n), g.uniform(-0.4, 0.4), g.uniform(*up)) for i in range(n)]


def feathered(shade=0.5, root=YEL[0]):
    """The colours of a shaggy layer: dark where the layer over it lies, bright below, its points lit, now and then a lock in the shade."""
    def tone(u, w, s, i):
        C = ramp(w, [(0, root), (shade, YEL[1]), (0.8, YEL[1]), (1, YEL[2])]); k = 0.34 * smoothstep(0.1, 0.95, np.abs(s)) * smoothstep(0.35, 0.9, w) + 0.30 * (np.asarray(i).astype(int) % 3 == 1) * smoothstep(0.3, 0.7, w)
        return C + (srgb(YEL[0]) - C) * np.clip(k, 0, 1)[:, None]
    return tone


def add_breast(b):
    """The breast's feathers: one sheet round the front whose hem alone parts into locks over the belly."""
    def at(u, w):
        a = (np.asarray(u, float) - 0.5) * math.radians(184); w = np.asarray(w, float); rx, ry = np.interp(w, [0, 0.5, 1], [0.146, 0.158, 0.150]), np.interp(w, [0, 0.5, 1], [0.122, 0.134, 0.116])
        return np.stack(np.broadcast_arrays(rx * np.sin(a), -0.088 - ry * np.cos(a), 0.520 - 0.205 * w), -1)
    pelt(b, "breast", at, shag(3, 8, (0.82, 0.92), 0.08, (0.62, 0.74)), "body", feathered(0.62), nu=11, nv=12, thick=0.018, puff=0.014, closed=False, surface="fur")


SH, EL, WR = np.array([0.150, -0.090, 0.480]), np.array([0.228, -0.122, 0.322]), np.array([0.228, -0.206, 0.186])


def add_arms(b):
    """Arms like a great ape's: thick with feathers from the shoulder to the wrist, three coats of them, each a closed sheet
    whose hem alone is parted into locks; under the last a hooked hand of ice, its fingers just over the ground."""
    b.add("upper", tube([SH, (SH + EL) / 2 + (0.006, 0, 0), EL, (EL + WR) / 2 + (0.004, -0.004, 0), WR], [0.056, 0.060, 0.068, 0.076, 0.066], seg=22), YEL[1], "arm{s}", mirror=True)
    L = spline([SH, (SH + EL) / 2 + (0.008, 0.006, 0), EL, (EL + WR) / 2 + (0.004, 0, 0), WR, WR + (WR - EL) * 0.36 + (0, 0.008, 0)], n=100); T = np.gradient(L, axis=0)
    T = np.array([T[max(i - 16, 0):i + 17].mean(0) for i in range(100)]); T /= np.linalg.norm(T, axis=1, keepdims=True)                  # the rings turn slowly at the elbow, so that none cuts the next
    X = np.cross(T, (0, 1.0, 0.2)); X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(T, X); t_ = np.linspace(0, 1, 100); thick = lambda t: np.interp(t, [0, 0.25, 0.5, 0.78, 1], [0.064, 0.070, 0.078, 0.087, 0.083])
    for sd, sg in (("R", 1), ("L", -1)):
        for j, (t0, t1, over, n) in enumerate(((0.46, 1.00, 0.0, 8), (0.18, 0.84, 0.007, 7), (-0.02, 0.56, 0.012, 7))):
            def at(u, w, t0=t0, t1=t1, over=over, sg=sg):
                a = 2 * math.pi * np.asarray(u, float); t = np.clip(t0 + (t1 - t0 + (0.05 if t1 < 1 else 0.0) * np.cos(a * 1.0 + 1.3 * t1 * 5)) * np.asarray(w, float), 0, 1); g = lambda M: np.stack([np.interp(t, t_, M[:, k]) for k in range(3)], -1); r = (thick(t) + over) * (0.90 + 0.10 * smoothstep(0, 0.35, w)) + 0.010 * np.asarray(w) ** 2
                return (g(L) + g(X) * (np.cos(a) * r)[..., None] + g(Y) * (np.sin(a) * r)[..., None]) * (sg, 1, 1)
            pelt(b, f"shag{sd}{j}", at, shag(11 * j + (sg < 0) * 5 + 2, n, (0.84, 1.0), 0.0, (0.52, 0.66) if j else (0.68, 0.80)), "arm" + sd, feathered(0.4), nu=11, nv=12, thick=0.018, puff=0.013, flick=0.010 if j else 0.002, start=0.07 * j, surface="fur")
    # the hand: a palm in the feathers, three fingers that go down and hook back, a thumb that stands off and hooks toward them
    w = WR + (0.000, -0.016, -0.050); b.add("palm", ell(w, (0.050, 0.038, 0.044)), HAND[1], "arm{s}", mirror=True)
    def digit(name, P, R, claw):
        b.add(name, tube(P, R, seg=14, per=4), HAND[1], "arm{s}", mirror=True); e = np.array(P[-1]); d = unit(*(e - np.array(P[-2])))
        V, F = outward(tube([e - d * 0.006, e + d * R[-1] * 0.7, e + d * R[-1] * 0.9 + np.array(claw) * 0.5, e + d * R[-1] * 0.6 + np.array(claw)], [R[-1] * 0.95, R[-1] * 0.86, R[-1] * 0.56, 0.0015], seg=9, per=4)); b.add(name + "claw", (V, F), None, "arm{s}", tint=lit(V, F, HAND), fuse=False, mirror=True, surface="shell")
    for i, (x, y) in enumerate(((-0.040, -0.014), (0.003, -0.028), (0.046, -0.012))):
        q = w + (x, y, -0.018); digit(f"finger{i}", [q, q + (x * 0.28, -0.030, -0.030), q + (x * 0.40, -0.030, -0.062)], [0.0205, 0.0205, 0.0170], (-x * 0.15, 0.030, -0.022))
    q = w + (-0.042, 0.004, 0.006); digit("thumb", [q, q + (-0.042, -0.014, -0.006), q + (-0.058, -0.028, -0.042)], [0.0195, 0.0190, 0.0155], (0.028, -0.008, -0.026))
    b.paint(lambda P: inside(P[:, 2] - 0.066 - 0.012 * tri(P[:, 0] / 0.021), 0.004), HAND[2], on=["finger", "thumb"])
    ob = b.build(voxel=0.0100, smooth=4, band=0.006, wband=0.02, name="arms"); ease(ob, {"arm": 0.50})


EYE = [(-1.0, -0.30), (-0.55, 0.24), (0.0, 0.54), (0.55, 0.66), (1.0, 0.44), (0.94, -0.14), (0.58, -0.64), (0.05, -0.86), (-0.55, -0.76)]


def glacivolt(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b); paint_body(b)
    tree = b.skin(0.0100)
    add_mantle(b, tree); add_plumage(b); add_ruff(b); add_breast(b)
    def weigh(P, W, bi):
        w = W[:, bi["head"]].copy(); s = smoothstep(0.500, 0.640, P[:, 2]); W[:, bi["head"]] = w * s; W[:, bi["body"]] += w * (1 - s)
        w = W[:, bi["tail"]].copy(); s = smoothstep(0.09, 0.26, P[:, 1]); W[:, bi["tail"]] = w * s; W[:, bi["body"]] += w * (1 - s); return W
    k.weigh = weigh
    b.build(voxel=0.0100, smooth=4, band=0.007, wband=0.05)
    add_arms(b)
    ring = lambda x, y, r, q: [(x + r * math.cos(t), y + q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    eyes_of(b, tree, H + (0.062, -0.070, 0.018), unit(0.70, -0.71, 0.06), (0.0270, 0.0225), EYE, [(None, "#F1F3F6", None), (ring(-0.10, -0.12, 0.44, 0.60), "#A9BCD4", None), (ring(-0.12, -0.12, 0.20, 0.42), INK, None), (ring(-0.30, 0.12, 0.13, 0.16), "#FFFFFF", None)], INK, brow=(0.16, 0.55), rim=1.10,
            lashes=([(-1.24, -0.16), (-0.60, 0.42), (0.1, 0.78), (0.8, 0.84), (1.30, 0.62)], 0.0056))
    k.export(out)


if __name__ == "__main__":
    glacivolt(*args())
