# Glacivolt (No. 2881 of our own, grown from Arctozolt) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glacivolt.py -- <the export's Glacivolt.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2881-Glacivolt.jpg): the shivering halves of Arctozolt healed into
# one beast that no longer feels the cold. The bird is now its whole front, a great yellow eagle's head on a feathered
# neck and two shaggy arms that reach the ground and end in claws of ice; the frozen sea beast is its hind part, pale
# blue, on two heavy legs with a tail that curls up behind; and the snow that capped the forebear has frozen hard into a
# mantle of crystals, tall over the shoulders, hanging before the breast and lying in rows down the back.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, smoothstep, outward, tri, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
lick = sibling("kirinine").lick
Fur = sibling("dambarel").Fur
lit = sibling("excavabbit").lit
eyes_of = sibling("excavabbit").eyes_of
crystal = sibling("borealeon").crystal
ease = sibling("aurelias").ease

YEL = ("#B08C20", "#E6C92A", "#F6E45A")                                   # shade, feather, light
HIDE, HIDED, HIDEL = "#ACD0E6", "#8AB3D2", "#BCDCEC"
FROST, ICE = "#C3DBEA", ("#DCEEF7", "#B2D5E9", "#88B8DB", "#6297C6")       # light first
HAND = ("#7FA6C6", "#B2D3E7", "#E2F0F7")
BEAK, INK = ("#7E7046", "#B09E68", "#D2C290"), "#1D1A1C"

H, HR = np.array([0, -0.158, 0.742]), np.array([0.088, 0.092, 0.084])      # the head


# ==== the beast ================================================================================================================
TAIL = [(0, 0.060, 0.320), (0.030, 0.165, 0.245), (0.090, 0.260, 0.205), (0.165, 0.318, 0.235), (0.215, 0.332, 0.325), (0.228, 0.322, 0.425), (0.246, 0.320, 0.510), (0.290, 0.330, 0.560)]
TRAD = [0.132, 0.106, 0.082, 0.066, 0.053, 0.041, 0.027, 0.006]


def add_body(b):
    A = lambda n, c, r, col=HIDE, bone="body", **kw: b.add(n, ell(c, r, **kw), col, bone)
    A("belly", (0, 0.000, 0.350), (0.146, 0.150, 0.130)); A("rump", (0, 0.065, 0.345), (0.140, 0.110, 0.125))
    A("chest", (0, -0.100, 0.455), (0.142, 0.112, 0.120), YEL[1])
    A("mantle", (0, -0.035, 0.500), (0.166, 0.150, 0.118), FROST, rot=(-28, 0, 0)); b.add("collar", ell((0.088, -0.085, 0.520), (0.084, 0.092, 0.068)), FROST, "body", mirror=True)
    b.add("neck", tube([(0, -0.085, 0.520), (0, -0.120, 0.600), (0, -0.145, 0.690)], [0.108, 0.097, 0.088], seg=22), YEL[1], "head"); A("throat", (0, -0.178, 0.560), (0.066, 0.052, 0.092), YEL[1], "head")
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
    # the breast's feathers end over the belly in a ragged fringe
    e = lambda P: 0.338 + 0.10 * np.abs(P[:, 0]) + 0.012 * tri(P[:, 0] / 0.034)
    b.paint(lambda P: inside(P[:, 2] - e(P), 0.003), HIDE, on=["chest"]); b.paint(lambda P: inside(e(P) - P[:, 2], 0.003) * inside(P[:, 1] + 0.045, 0.012), YEL[1], on=["belly", "chest"])
    # frost: down off the mantle onto the rump, and along the top of the tail, dripping at its edge
    L = spline(TAIL, n=80); R = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, 8), TRAD)
    def rime(P):
        j = np.argmin(((P[:, None] - L[None]) ** 2).sum(2), 1); s = j / 79.0; h = (P[:, 2] - L[j, 2]) / R[j] - 0.25 * (P[:, 0] - L[j, 0]) / R[j]
        w = 0.35 + 0.22 * tri(P[:, 0] / 0.05 + 0.3) * tri(P[:, 1] / 0.043) + 0.25 * np.sin(s * 23); top = inside(w - h, 0.05) * (s < 0.52)
        return np.maximum(top, inside(0.70 + 0.05 * tri(P[:, 0] / 0.03) - s, 0.01) * inside(-h - 1.2 + 0.9 * np.sin(s * 40), 0.1))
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
    for p, d, L, w in (((0.0, -0.206, 0.448), (0, -0.14, -1), 0.150, 0.082), ((0.050, -0.203, 0.466), (0.02, -0.18, -1), 0.108, 0.074), ((0.094, -0.190, 0.488), (0.16, -0.24, -1), 0.128, 0.076), ((0.138, -0.170, 0.512), (0.36, -0.30, -0.95), 0.112, 0.074), ((0.178, -0.138, 0.526), (0.60, -0.26, -0.85), 0.134, 0.078), ((0.200, -0.088, 0.530), (0.80, 0.02, -0.72), 0.126, 0.076), ((0.196, -0.030, 0.518), (0.74, 0.32, -0.72), 0.138, 0.076),
                       ((0.026, -0.202, 0.492), (0.10, -0.52, -0.80), 0.082, 0.060), ((0.074, -0.190, 0.516), (0.30, -0.56, -0.66), 0.090, 0.062), ((0.120, -0.172, 0.538), (0.52, -0.56, -0.42), 0.094, 0.062), ((0.168, -0.128, 0.552), (0.84, -0.34, -0.28), 0.104, 0.064)):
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


def add_head(b):
    b.add("skull", ell(H, HR), YEL[1], "head"); b.add("face", ell(H + (0, -0.046, -0.014), (0.066, 0.058, 0.058)), YEL[1], "head"); b.add("nape", ell(H + (0, 0.036, 0.004), (0.088, 0.078, 0.086)), YEL[1], "head")
    B = H + (0, 0.012, -0.004); g.beak(b, B, lambda t: ramp(t, [(0, BEAK[1]), (0.3, BEAK[2]), (0.7, BEAK[1]), (1, BEAK[0])]), BEAK[0], size=1.12)
    for s in (1, -1):
        b.add(f"nostril{s}", ell(B + (s * 0.0305, -0.128, 0.018), (0.0060, 0.0100, 0.0050), rot=(12, 0, 0), sub=2), INK, "head", fuse=False, surface="shell")
        V, F = outward(tube([B + np.array(p) * (s, 1, 1) for p in ((0.024, -0.152, -0.036), (0.037, -0.112, -0.034), (0.053, -0.076, -0.026), (0.066, -0.044, -0.014))], [0.0090, 0.0140, 0.0110, 0.0040], seg=9, per=4)); b.add(f"gape{s}", (V, F), None, "head", tint=lit(V, F, BEAK), fuse=False, surface="shell")


def add_plumage(b):
    n = 0; low = ("#D6B728", YEL[1], YEL[2])
    # off the brow and the crown, back and down the nape
    for x, y, z, d, L, r in ((0.0, -0.050, 0.070, (0, 0.62, 0.70), 0.085, 0.026), (0.030, -0.036, 0.070, (0.18, 0.72, 0.66), 0.088, 0.026), (0.0, 0.000, 0.084, (0, 0.86, 0.46), 0.110, 0.030), (0.044, 0.004, 0.072, (0.30, 0.88, 0.34), 0.112, 0.030), (0.066, -0.016, 0.050, (0.45, 0.88, 0.16), 0.092, 0.027), (0.0, 0.050, 0.080, (0, 1.0, 0.16), 0.118, 0.032),
                             (0.044, 0.056, 0.062, (0.32, 0.94, 0.02), 0.112, 0.031), (0.074, 0.030, 0.030, (0.62, 0.78, -0.10), 0.096, 0.030), (0.0, 0.092, 0.046, (0, 0.94, -0.34), 0.108, 0.032), (0.048, 0.090, 0.024, (0.36, 0.84, -0.42), 0.104, 0.032), (0.082, 0.040, -0.012, (0.62, 0.62, -0.52), 0.096, 0.031), (0.080, -0.004, -0.030, (0.62, 0.34, -0.76), 0.088, 0.029), (0.0, 0.100, 0.000, (0, 0.74, -0.68), 0.100, 0.032), (0.060, 0.080, -0.030, (0.44, 0.58, -0.70), 0.100, 0.032)):
        for s in ((1, -1) if x else (1,)):
            p, d_ = H + np.array([x * s, y, z]), unit(d[0] * s, d[1], d[2]); o = unit(*(p - H + np.array([0, -0.01, 0.0]))); o = unit(*(o - d_ * (o @ d_))); feather(b, f"crest{n}", [p - d_ * L * 0.32 - o * 0.014, p - o * 0.002, p + d_ * L * 0.5 + o * 0.004, p + d_ * L + o * 0.006], r, o, low if n % 3 else YEL, "head", f=0.5); n += 1
    # the neck's: rows hanging to a point before the breast
    C = lambda z: np.array([0, np.interp(z, [0.48, 0.60, 0.70], [-0.092, -0.122, -0.148]), z])
    for r, (z, A, L, w) in enumerate(((0.660, (16, 48, 80, 112), 0.090, 0.030), (0.612, (0, 32, 64, 96), 0.096, 0.032), (0.562, (15, 45, 74), 0.104, 0.033), (0.525, (0, 26), 0.112, 0.033))):
        for a in A:
            for s in ((1, -1) if a else (1,)):
                q = math.radians(a) * s; o = np.array([math.sin(q), -math.cos(q), 0]); R = np.interp(z, [0.50, 0.58, 0.66], [0.098, 0.103, 0.092]) + 0.012 * max(math.cos(q), 0); p = C(z) + o * R; d = unit(o[0] * 0.10, o[1] * 0.10 + 0.16, -1.0)
                feather(b, f"neck{n}", [p - d * L * 0.35 - o * 0.014, p - o * 0.002, p + d * L * 0.5 + o * 0.004, p + d * L + o * 0.006], w, o, low if (r + n) % 3 else YEL, "head", f=0.42); n += 1


def add_fringe(b, tree):
    """The breast's last feathers, over the belly."""
    fur = Fur(b, tree); S = [(0, YEL[1]), (0.6, "#DDBE28"), (1, YEL[2])]
    for r, (z, A, L) in enumerate(((0.392, (-50, -25, 0, 25, 50), 0.085), (0.415, (-62, -37, -12, 12, 37, 62), 0.080))):
        for a in A:
            q = math.radians(a); fur.tuft("fringe", (math.sin(q) * 0.15, -0.085 - math.cos(q) * 0.14, z + 0.0002 * abs(a)), (0, 0, -1), L, 0.050, S, "body", flick=0.012, thick=0.26, stem=0.6)


SH, EL, WR = np.array([0.142, -0.095, 0.475]), np.array([0.192, -0.100, 0.318]), np.array([0.190, -0.190, 0.140])


def add_arms(b):
    """Arms like a great ape's, thick with feathers to the wrist, each on a hand of ice with its knuckles to the ground."""
    b.add("upper", tube([SH, (SH + EL) / 2 + (0.006, 0, 0), EL, (EL + WR) / 2 + (0.004, -0.004, 0), WR + (0, 0.004, 0.014)], [0.066, 0.068, 0.068, 0.073, 0.066], seg=22), YEL[1], "arm{s}", mirror=True)
    tree = b.skin(0.0100); fur = Fur(b, tree); S = [(0, YEL[1]), (0.6, YEL[1]), (1, "#EED438")]; M = [(0, YEL[1]), (0.5, "#DFC129"), (1, "#D6B626")]
    P = spline([SH, EL, WR], n=60); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for r, (t, m, L, w) in enumerate(((0.22, 6, 0.170, 0.050), (0.50, 7, 0.175, 0.050), (0.76, 10, 0.140, 0.046))):
        j = int(t * 59); d = T[j]; x = unit(*np.cross(d, (0, 1.0, 0.2))); y = np.cross(d, x)
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / m; o = x * math.cos(a) + y * math.sin(a); p = P[j] + o * 0.071
            for s in (1, -1):
                k = np.array([s, 1, 1.0]); fur.tuft("shag", p * k, d * k, L * (1 + 0.10 * math.sin(i * 2.3 + r)), w, S if (i + r) % 2 else M, "arm" + "LR"[s > 0], flick=0.024 if r < 2 else 0.012, thick=0.09, stem=0.55, bend=0.35 * s * math.sin(i * 1.7), sink=0.004)
    # the hand: a palm sunk in the feathers, three fingers bent to the ground and a thumb
    w = WR + (0, -0.008, -0.010); b.add("palm", ell(w + (0, -0.014, -0.034), (0.058, 0.048, 0.044)), HAND[1], "arm{s}", mirror=True)
    for i, (x, y, k) in enumerate(((-0.040, -0.030, 1.1), (0.002, -0.048, 1.2), (0.044, -0.032, 1.1))):
        q = w + (x, y, -0.042); P = [q + (0, 0.014, 0.010), q + (x * 0.25, -0.020 * k, -0.012), np.array([q[0] + x * 0.34, q[1] - 0.036 * k, 0.034])]; b.add(f"finger{i}", tube(P, [0.0225, 0.0225, 0.0195], seg=14, per=4), HAND[1], "arm{s}", mirror=True)
        e = P[-1]; V, F = outward(tube([e + (0, 0.004, 0.004), e + (x * 0.10, -0.024, -0.004), e + (x * 0.12, -0.036, -0.032)], [0.0185, 0.0150, 0.0015], seg=9, per=4)); b.add(f"talon{i}", (V, F), None, "arm{s}", tint=lit(V, F, HAND), fuse=False, mirror=True, surface="shell")
    q = w + (-0.042, -0.006, -0.026); P = [q, q + (-0.026, -0.020, -0.018), q + (-0.030, -0.040, -0.044)]; b.add("thumb", tube(P, [0.0210, 0.0200, 0.0165], seg=14, per=4), HAND[1], "arm{s}", mirror=True)
    V, F = outward(tube([P[-1] + (0, 0.004, 0.004), P[-1] + (0.004, -0.016, -0.012), P[-1] + (0.014, -0.022, -0.030)], [0.0145, 0.0115, 0.0015], seg=9, per=4)); b.add("talont", (V, F), None, "arm{s}", tint=lit(V, F, HAND), fuse=False, mirror=True, surface="shell")
    b.paint(lambda P: inside(P[:, 2] - 0.052 - 0.012 * tri(P[:, 0] / 0.021), 0.004), HAND[2], on=["finger", "palm", "thumb"])
    ob = b.build(voxel=0.0100, smooth=4, band=0.006, wband=0.02, name="arms"); ease(ob, {"arm": 0.50})


EYE = [(-1.0, -0.40), (-0.55, 0.02), (0.0, 0.36), (0.55, 0.62), (1.0, 0.66), (1.0, 0.05), (0.62, -0.58), (0.05, -0.88), (-0.55, -0.82)]


def glacivolt(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b); paint_body(b)
    tree = b.skin(0.0100)
    add_mantle(b, tree); add_plumage(b); add_fringe(b, tree)
    def weigh(P, W, bi):
        w = W[:, bi["head"]].copy(); s = smoothstep(0.500, 0.640, P[:, 2]); W[:, bi["head"]] = w * s; W[:, bi["body"]] += w * (1 - s)
        w = W[:, bi["tail"]].copy(); s = smoothstep(0.09, 0.26, P[:, 1]); W[:, bi["tail"]] = w * s; W[:, bi["body"]] += w * (1 - s); return W
    k.weigh = weigh
    b.build(voxel=0.0100, smooth=4, band=0.007, wband=0.05)
    add_arms(b)
    ring = lambda x, y, r, q: [(x + r * math.cos(t), y + q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    eyes_of(b, tree, H + (0.062, -0.070, 0.018), unit(0.70, -0.71, 0.06), (0.0345, 0.0280), EYE, [(None, "#F1F3F6", None), (ring(-0.10, -0.12, 0.44, 0.60), "#A9BCD4", None), (ring(-0.12, -0.12, 0.20, 0.42), INK, None), (ring(-0.30, 0.12, 0.13, 0.16), "#FFFFFF", None)], INK, brow=(0.16, 0.55), rim=1.18,
            lashes=([(-1.30, -0.46), (-0.55, 0.12), (0.2, 0.64), (1.0, 0.98), (1.45, 1.12)], 0.0115))
    k.export(out)


if __name__ == "__main__":
    glacivolt(*args())
