# Fangliscor (No. 2472 of our own, grown from Gliscor) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fangliscor.py -- <the export's Fangliscor.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2472-Fangliscor.jpg): Gliscor grown out of its round lilac shell into
# a gaunt purple night-beast: a bat's furrowed face with two sabres for fangs and burning eyes; wings apart from its arms
# now, thrown up behind it on bony spars, plum within and black without, torn along their hems, with great hooked claws at
# their joints; plates of brown stone down breast and belly, on the hips, the shoulders and the back; arms cased in stone
# that end in ragged pincers; and a ringed scorpion's tail whose sting is one great hook. It hovers, its legs drawn up.
# The arms and the wings both hang on wing{s} (0.085, 0, 0.674), which is its shoulder: each follows it in part (ease).
# What a later lot may take: shield (a faceted plate laid on any skin from an outline seen from the front or behind),
# membrane (a bat's wing on its fingers, each face its own colour, its hem torn) and jaw (a serrated pincer's finger).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, frames, axes, srgb, inside, smoothstep, unit, spline, on_ell, tri, outward, sibling, args

rg = sibling("regimonolith")
Golem, block, faced = rg.Golem, rg.block, rg.faced
g_ = sibling("glacirune")
ramp, vane = g_.ramp, g_.vane
gu = sibling("guillotyne")
lick, lay_eyes, steady = gu.lick, gu.lay_eyes, gu.steady
dry = sibling("dryadeon")
painted, ear = dry.painted, dry.ear
segmented = sibling("meganeuron").segmented
fang = sibling("anomalorex").fang

PURPLE, PURPLE_LT, PURPLE_DK, NAVY, NAVY_DK = "#4A3160", "#5E4377", "#37244B", "#29253F", "#1D1A2F"
PLUM, PLUM_DK, SHADE, SHADE2 = "#663F63", "#4A2B4C", "#262036", "#17131F"
STONE = ("#9C8661", "#7D694C", "#473A2D")
STONE2 = ("#8C7655", "#6E5B43", "#3E3328")
CLAW, HORN, HORN_DK, IVORY = "#A2907C", "#7F666C", "#4C3944", "#E6D9C0"
EYE, INK, MAW, GUM = "#F58A1E", "#170C1C", "#2A0E1C", "#8A3448"
CAM = unit(0.52, -0.85, 0.17)

HC, HR = np.array([0.0, -0.104, 0.772]), np.array([0.079, 0.082, 0.07])


# ==== what others may take =====================================================================================================
def shield(b, name, tree, outline, high, tones, bone, seed=0, way=1, sunk=0.012, ridge=0.0, inner=0.62):
    """A plate of stone on the skin: outline is its corners in x and z as seen from the front (way 1) or from behind (-1);
    it stands high out of the skin with a bevel all round; ridge lifts a crest down its middle."""
    O = np.array(outline, float); c = O.mean(0); P = []
    def skin(x, z):
        h = tree.ray_cast(Vector((x, -0.7 * way, z)), Vector((0, way, 0))); return (np.array(h[0]), np.array(h[1])) if h[0] is not None else (None, None)
    for x, z in O:
        p, n = skin(x, z)
        if p is None:
            p, n = skin(*(c + (np.array([x, z]) - c) * 0.8))
        if p is None:
            continue
        P += [p - n * sunk, p + n * high * 0.55]
        q, m = skin(*(c + (np.array([x, z]) - c) * inner)); P.append(q + m * high)
    if ridge:
        for z in (c[1] + (O[:, 1].max() - c[1]) * 0.5, c[1] + (O[:, 1].min() - c[1]) * 0.5):
            q, m = skin(c[0], z); P.append(q + m * (high + ridge))
    b.stone(name, hull(P, merge=5), tones, bone, seed, wild=0.045)


def membrane(b, name, bone, rays, front, back, cut=0.16, thick=0.009, n=10, nu=26, seed=0, mirror=True, start=0.02):
    """A bat's wing: skin hung on its fingers (each a line from the wrist to its tip), its hem drawn up between them and torn
    into points; front(u, x) and back(u, x) colour its two faces (u from the wrist out, x the place among the fingers).
    front is the face turned to -Y."""
    R = [spline(r, n=33) for r in rays]; m = len(R); rs = np.random.RandomState(seed); torn = rs.uniform(0.0, 1.0, 400)
    nv = n * (m - 1) + 1; edge = np.zeros(nv)
    for j in range(nv):
        g = (j / n) % 1.0; edge[j] = cut * math.sin(math.pi * g) ** 0.75 + (0.075 * torn[j] * (1 if j % 2 else -0.25) * (0.12 < g < 0.9))
    def at(u, v):
        x = np.clip(v, 0, 1) * (m - 1); i = np.minimum(x.astype(int), m - 2); g = x - i; j = np.rint(v * (nv - 1)).astype(int)
        q = np.clip(start + (0.985 - start) * u * (1 - edge[j]), 0, 1) * 32
        C = np.stack([np.stack([np.interp(q, np.arange(33), r[:, c]) for c in range(3)], -1) for r in R])
        a = np.take_along_axis(C, i[None, ..., None], 0)[0]; c = np.take_along_axis(C, i[None, ..., None] + 1, 0)[0]
        return a + (c - a) * g[..., None] + np.array([0, 1.0, 0]) * (0.02 * np.sin(np.pi * g) * np.sin(np.pi * np.clip(u, 0, 1) * 0.8))[..., None]
    A = at(np.array([[0.5, 0.5], [0.6, 0.6]]), np.array([[0.4, 0.45], [0.4, 0.45]])); nr = np.cross(A[1, 0] - A[0, 0], A[0, 1] - A[0, 0])
    f, g = (lambda u, v: front(u, v * (m - 1))), (lambda u, v: back(u, v * (m - 1)))
    if nr[1] > 0:
        f, g = g, f
    painted(b, name, at, nu, nv, thick, f, g, bone, mirror=mirror)
    return R


def jaw(b, name, bone, pts, wide, face, teeth, side=1, thick=0.034, mirror=True, n=31, colours=(HORN_DK, HORN, "#8F757A")):
    """One finger of a pincer: a thick curved blade, ridged down both faces, ragged along its inner edge (side: 1 or -1)."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); w = np.interp(t, np.linspace(0, 1, len(wide)), wide) / 2
    saw = 1 - 0.42 * ((t * teeth) % 1.0) * (t > 0.12) * (t < 0.88)
    l, r = (w * saw, w) if side > 0 else (w, w * saw)
    (V, F), s, u, f = vane(L, l, r, face, thick)
    C = ramp(s, [(0, colours[0]), (0.3, colours[1]), (1, colours[2])]) * np.where(np.abs(u) > 0.5, 0.86, 1.08)[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, surface="shell")


# ==== the body =================================================================================================================
def add_body(b):
    b.add("chest", ell((0, 0.008, 0.628), (0.112, 0.082, 0.088)), NAVY, "body")
    b.add("ribs", ell((0, 0.006, 0.565), (0.092, 0.07, 0.075)), NAVY, "body")
    b.add("waist", ell((0, 0.008, 0.495), (0.07, 0.057, 0.07)), NAVY, "body")
    b.add("hips", ell((0, 0.014, 0.432), (0.088, 0.068, 0.056)), PURPLE, "body")
    b.add("hump", ell((0, 0.032, 0.695), (0.085, 0.066, 0.052)), NAVY, "body")
    b.add("neck", tube([(0, 0.012, 0.69), (0, -0.045, 0.735), (0, -0.075, 0.76)], [0.074, 0.066, 0.06]), NAVY, "head")
    for s in (1, -1):
        q = "R" if s > 0 else "L"
        b.add(f"thigh{q}", tube([(0.062 * s, 0.01, 0.435), (0.098 * s, -0.022, 0.375), (0.124 * s, -0.05, 0.322)], [0.062, 0.061, 0.044]), PURPLE, f"leg{q}")
        b.add(f"shin{q}", tube([(0.125 * s, -0.047, 0.32), (0.118 * s, 0.0, 0.265), (0.108 * s, 0.044, 0.215)], [0.043, 0.04, 0.027]), PURPLE, f"leg{q}")
        b.add(f"hock{q}", tube([(0.108 * s, 0.042, 0.215), (0.109 * s, 0.014, 0.175), (0.112 * s, -0.012, 0.146)], [0.028, 0.026, 0.03]), PURPLE, f"leg{q}")
        b.add(f"foot{q}", ell((0.114 * s, -0.028, 0.139), (0.034, 0.04, 0.023)), PURPLE, f"leg{q}")
        for i, (dx, a) in enumerate(((-0.019, -10), (0.019, 14))):
            t = math.radians(a * s); d = np.array([math.sin(t), -math.cos(t), 0])
            p = np.array([(0.114 + dx) * s, -0.052, 0.137]); b.add(f"toe{q}{i}", tube([p, p + d * 0.03], [0.0195, 0.0185]), PURPLE_DK, f"leg{q}")
            fang(b, f"toeclaw{q}{i}", p + d * 0.036 + (0, 0, 0.004), d + np.array([0, 0, -0.16]), 0.044, 0.0165, CLAW, f"leg{q}", side=(0, 0, -1), hook=0.2)
        fang(b, f"spur{q}", (0.108 * s, 0.064, 0.214), (0.06 * s, 0.85, 0.5), 0.07, 0.019, CLAW, f"leg{q}", side=(0, 0, 1), hook=0.35)
    b.paint(lambda P: 0.6 * smoothstep(0.05, 0.02, np.abs(P[:, 0])) * (P[:, 1] > 0.0) * (P[:, 2] > 0.4) * (P[:, 2] < 0.75), NAVY_DK, on=["chest", "ribs", "waist", "hump"])


def add_armour(b, tree):
    m = lambda O, s: [(x * s, z) for x, z in O]
    for s, q, o in ((1, "R", 0), (-1, "L", 40)):
        shield(b, f"pec{q}", tree, m([(0.004, 0.655), (0.03, 0.672), (0.078, 0.678), (0.103, 0.66), (0.1, 0.615), (0.072, 0.586), (0.03, 0.576), (0.004, 0.596)], s), 0.017, STONE, "body", 1 + o)
        for i, (z, w, h) in enumerate(((0.556, 0.062, 0.024), (0.517, 0.055, 0.021), (0.482, 0.049, 0.019))):
            shield(b, f"ab{q}{i}", tree, m([(0.002, z + h * 0.9), (w * 0.6, z + h), (w * 1.05, z + h * 0.35), (w, z - h * 0.55), (w * 0.4, z - h), (0.002, z - h * 0.75)], s), 0.0135, STONE2 if i % 2 else STONE, "body", 5 + i + o)
        shield(b, f"flank{q}", tree, m([(0.07, 0.572), (0.088, 0.582), (0.086, 0.545), (0.066, 0.53)], s), 0.011, STONE2, "body", 9 + o)
        # the hip's flange, a point thrown up and out at its side
        p = np.array([0.074 * s, -0.03, 0.455])
        b.stone(f"hipplate{q}", hull([p + np.array(v) * (s, 1, 1) for v in ((-0.034, -0.03, 0.012), (-0.03, -0.032, -0.03), (0.0, -0.034, -0.012), (0.012, -0.02, 0.026), (0.026, 0.004, 0.05), (0.03, 0.03, 0.02), (0.022, 0.026, -0.024), (-0.01, -0.02, -0.036), (-0.01, 0.02, 0.0), (0.006, -0.034, 0.008))], merge=4), STONE, "body", 12 + o)
        # the shoulder's crags, rising to points behind the arm
        for i, (c, d, L, r) in enumerate((((0.072, -0.028, 0.692), (0.42, -0.1, 1), 0.075, 0.03), ((0.098, 0.004, 0.692), (0.75, 0.1, 1), 0.085, 0.031), ((0.05, -0.052, 0.69), (0.15, -0.35, 1), 0.045, 0.024))):
            c, d = np.array(c) * (s, 1, 1), unit(d[0] * s, d[1], d[2]); x, y = axes(d); rs = np.random.RandomState(20 + i + o); P = []
            for t, g in ((-0.35, 1.0), (0.25, 1.0), (0.6, 0.62)):
                P += [c + d * L * t + (x * math.cos(a) + y * math.sin(a) * 0.8) * r * g * rs.uniform(0.88, 1.12) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
            b.stone(f"crag{q}{i}", hull(P + [c + d * L], merge=4), STONE if i % 2 else STONE2, "body", 20 + i + o)
        # and plates down either side of the spine
        for i, (x, z, w, h) in enumerate(((0.058, 0.675, 0.024, 0.032), (0.052, 0.61, 0.023, 0.031), (0.044, 0.545, 0.02, 0.028), (0.06, 0.452, 0.026, 0.03))):
            shield(b, f"back{q}{i}", tree, m([(x - w * 0.6, z + h), (x + w * 0.5, z + h * 0.8), (x + w, z), (x + w * 0.4, z - h), (x - w * 0.7, z - h * 0.6), (x - w, z + h * 0.2)], s), 0.013, STONE if i % 2 else STONE2, "body", 30 + i + o, way=-1)
        # knees
        k = np.array([0.128 * s, -0.09, 0.332])
        b.stone(f"knee{q}", hull([k + np.array(v) * (s, 1, 1) for v in ((-0.026, 0.02, 0.0), (0.028, 0.022, 0.0), (-0.02, -0.004, 0.02), (0.02, -0.004, 0.022), (0, -0.014, 0.0), (-0.014, 0.0, -0.034), (0.016, 0.0, -0.034), (0.016, 0.004, 0.062), (0.0, 0.03, 0.03), (0, 0.02, -0.03))], merge=4), STONE, f"leg{q}", 44 + o)
    # the guard that comes to a point between the thighs
    shield(b, "guard", tree, [(-0.058, 0.462), (0.0, 0.47), (0.058, 0.462), (0.05, 0.425), (0.022, 0.388), (0.0, 0.372), (-0.022, 0.388), (-0.05, 0.425)], 0.018, STONE, "body", 60, ridge=0.012)
    # tufts that stand along the hump and the nape
    for i, (x, y, z, d, L) in enumerate(((0, -0.02, 0.795, (0, 0.55, 1), 0.05), (0, 0.022, 0.765, (0, 0.8, 1), 0.06), (0, 0.06, 0.735, (0, 1, 0.8), 0.06), (0.032, 0.03, 0.75, (0.35, 0.8, 1), 0.045), (-0.032, 0.03, 0.75, (-0.35, 0.8, 1), 0.045), (0.028, 0.07, 0.715, (0.3, 1, 0.55), 0.045), (-0.028, 0.07, 0.715, (-0.3, 1, 0.55), 0.045), (0, 0.082, 0.69, (0, 1, 0.3), 0.045))):
        d = unit(*d); p = np.array([x, y, z]) - d * 0.012
        b.add(f"tuft{i}", lick([p, p + d * L * 0.5, p + d * L * 0.85 + (0, 0, 0.004), p + d * L * 1.1], [0.021, 0.0175, 0.0085, 0.001], (1, 0, 0), 0.65), NAVY, "body", fuse=False, surface="fur")


TB = unit(0.62, 0.78, 0)
TAIL = [(-0.01, 0.45), (0.04, 0.4), (0.07, 0.325), (0.115, 0.262), (0.185, 0.235), (0.255, 0.255), (0.297, 0.312), (0.295, 0.372)]


def tail_at(a, z, o=0.0):
    return np.array([0, 0.045, z]) + TB * a + np.cross(TB, (0, 0, 1.0)) * o


def add_tail(b):
    nv, nd, s1, s2 = (srgb(c) for c in (NAVY, NAVY_DK, STONE[0], STONE[1]))
    def colour(q, a):
        f = q % 1.0; low = np.sin(np.radians(a)) * SIGN                                              # 1 along its outer, lower side
        C = np.tile(nv, (len(q), 1)) * (0.85 + 0.45 * f)[:, None]
        m = smoothstep(0.14, 0.2, low)[:, None]; C = C * (1 - m) + (s2 * (1 - f[:, None]) + s1 * f[:, None]) * m
        C[f > 0.88] *= 0.5; return C
    SIGN = -1.0
    L, T, B, R = segmented(b, "tail", [tail_at(*p) for p in TAIL], [0.052, 0.05, 0.047, 0.043, 0.039, 0.035, 0.031, 0.026], 10, "tail", colour, np.cross(TB, (0, 0, 1.0)), flare=0.2, per=8, na=56)
    e = np.array([0.29, 0.388]); c = e + np.array([-0.062, 0.03])
    b.add("bulb", outward(ell(tail_at(0.29, 0.392), (0.034, 0.034, 0.036), sub=3)), HORN, "tail", fuse=False, surface="shell")
    ring = [c + np.array([math.cos(t), math.sin(t)]) * r for t, r in zip(np.radians([-18, 18, 58, 100, 142, 184, 222]), (0.062, 0.066, 0.07, 0.072, 0.072, 0.068, 0.062))]
    V, F = tube([tail_at(*p) for p in ring], [0.03, 0.033, 0.033, 0.029, 0.022, 0.013, 0.001], seg=12, per=5)
    t = np.clip(np.repeat(np.linspace(0, 1, (len(V) - 2) // 12), 12), 0, 1); t = np.concatenate([t, [0, 1]])
    b.add("hook", outward((V, F)), None, "tail", tint=ramp(t, [(0, HORN_DK), (0.25, HORN), (0.8, "#92787D"), (1, "#B09A98")]), fuse=False, surface="shell")
    fang(b, "barb", tail_at(*(e + (-0.022, 0.0))), tail_at(-0.075, 0.02) - tail_at(0, 0), 0.042, 0.0145, HORN, "tail", side=(0, 0, 1), hook=0.4)


# ==== the arms =================================================================================================================
SH, EL, WR = np.array([0.138, 0.002, 0.655]), np.array([0.208, 0.02, 0.556]), np.array([0.222, -0.052, 0.41])


def add_arms(b):
    a = "wing{s}"
    b.add("deltoid", ell(SH, (0.054, 0.054, 0.056)), PURPLE, a, mirror=True)
    b.add("upper", tube([SH, (SH + EL) / 2 + (0.006, 0, 0), EL], [0.046, 0.042, 0.036]), PURPLE, a, mirror=True)
    b.add("fore", tube([EL, (EL + WR) / 2, WR], [0.036, 0.042, 0.034]), PURPLE_DK, a, mirror=True)


def add_gauntlets(b):
    """The stone that cases each forearm, its crags thrown up and out, and the pincers."""
    e = unit(*(WR - EL)); x0, y0 = axes(e)
    for s, q, o in ((1, "R", 0), (-1, "L", 40)):
        w = f"wing{q}"; M = np.array([s, 1, 1.0])
        for j, (t0, r, L) in enumerate(((0.3, 0.05, 0.3), (0.56, 0.055, 0.3), (0.86, 0.056, 0.26))):
            rs = np.random.RandomState(100 + j + o); P = []
            for t, g in ((t0 - L * 0.62, 0.9), (t0, 1.06), (t0 + L * 0.6, 0.93)):
                P += [(EL + (WR - EL) * t + (x0 * math.cos(u) + y0 * math.sin(u)) * r * g * rs.uniform(0.92, 1.08)) * M for u in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
            b.stone(f"cuff{q}{j}", hull(P, merge=8), STONE2 if j == 1 else STONE, w, 100 + j + o)
        for j, (t0, d, L, r, off) in enumerate(((0.62, (0.42, 0.1, 1), 0.135, 0.032, (0.044, -0.004, 0)), (0.86, (0.75, -0.05, 1), 0.105, 0.03, (0.05, -0.012, 0)), (0.7, (0.1, -0.3, 1), 0.095, 0.03, (0.012, -0.048, 0)))):
            c = EL + (WR - EL) * t0 + np.array(off); d = unit(*d); x, y = axes(d); rs = np.random.RandomState(110 + j + o); P = []
            for t, g in ((-0.25, 0.95), (0.2, 1.1), (0.55, 0.72)):
                P += [(c + d * L * t + (x * math.cos(u) + y * math.sin(u) * 0.75) * r * g * rs.uniform(0.9, 1.1)) * M for u in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
            b.stone(f"spike{q}{j}", hull(P + [(c + d * L) * M], merge=4), STONE if j != 1 else STONE2, w, 110 + j + o)
        for j, (p, n) in enumerate((((0.178, -0.032, 0.675), (0.6, -0.7, 0.3)), ((0.186, -0.004, 0.668), (0.95, -0.2, 0.3)))):
            p, n = np.array(p) * M, unit(n[0] * s, n[1], n[2]); x, y = axes(n)
            b.stone(f"scale{q}{j}", hull([p + x * 0.011 * u + y * 0.015 * v + n * h for u, v, h in ((1, 0, -0.004), (-1, 0, -0.004), (0, 1.1, -0.004), (0, -1.1, -0.004), (0.4, 0.4, 0.006), (-0.4, -0.3, 0.006), (0.2, -0.5, 0.005))], merge=2), STONE, w, 120 + j + o)
    b.add("knuckle", outward(ell(WR + e * 0.028, (0.043, 0.038, 0.034), sub=3)), HORN_DK, "wing{s}", fuse=False, mirror=True, surface="shell")
    face = unit(0.38, -0.92, 0.05); c = WR + e * 0.035
    lat = unit(*np.cross((0, 0, 1.0), -face)); lat = lat * np.sign(lat[0]); at = lambda a, d: c + lat * a + np.array([0, -0.12, -1.0]) * d
    jaw(b, "bigjaw", "wing{s}", [at(0.018, -0.008), at(0.052, 0.036), at(0.058, 0.09), at(0.034, 0.142), at(-0.012, 0.172)], [0.05, 0.068, 0.062, 0.044, 0.003], face, 6, side=SIDE, thick=0.044)
    jaw(b, "thumb", "wing{s}", [at(-0.022, -0.004), at(-0.05, 0.03), at(-0.054, 0.072), at(-0.034, 0.108)], [0.04, 0.047, 0.036, 0.003], face, 5, side=-SIDE, thick=0.038)


SIDE = 1


# ==== the wings ================================================================================================================
WS, WE, WW = np.array([0.078, 0.066, 0.69]), np.array([0.196, 0.088, 0.8]), np.array([0.19, 0.036, 0.955])
RAYS = [[WW, (0.312, 0.062, 0.915), (0.418, 0.108, 0.785), (0.464, 0.146, 0.615), (0.458, 0.166, 0.465)],
        [WW, (0.276, 0.078, 0.875), (0.352, 0.128, 0.725), (0.378, 0.168, 0.54), (0.362, 0.186, 0.365)],
        [WW, (0.234, 0.085, 0.862), (0.272, 0.13, 0.735), (0.284, 0.158, 0.61), (0.278, 0.168, 0.495)],
        [WW, (0.206, 0.082, 0.862), (0.202, 0.11, 0.765), (0.194, 0.128, 0.665), (0.184, 0.132, 0.565)],
        [WW, WE + (0, 0.012, 0.012), (0.142, 0.092, 0.735), (0.092, 0.092, 0.665), (0.07, 0.084, 0.565)]]


def add_wings(b):
    w = "wing{s}"
    pl, pd, sh, s2 = (srgb(c) for c in (PLUM, PLUM_DK, SHADE, SHADE2))
    fold = lambda x: (0.5 - 0.5 * np.cos(2 * np.pi * x))[:, None]
    front = lambda u, x: (pd * (1 - fold(x)) + pl * fold(x)) * (0.82 + 0.3 * u)[:, None]
    back = lambda u, x: s2 * (1 - fold(x)) + sh * fold(x)
    R = membrane(b, "vane", w, RAYS, front, back, seed=7)
    for i, r in enumerate(R[:4]):
        g = (0.0165, 0.0145, 0.0125, 0.0115)[i]
        b.add(f"finger{i}", outward(tube(r[::4], g * np.interp(np.linspace(0, 1, 9), [0, 0.3, 0.8, 1], [1.15, 1, 0.75, 0.55]), seg=9, per=3)), NAVY if i % 2 else PURPLE_DK, w, fuse=False, mirror=True, surface="skin")
        d = unit(*(r[-1] - r[-3])); fang(b, f"tip{i}", r[-1] - d * 0.006, d, 0.045 - 0.005 * i, g * 0.66, NAVY, w, side=(-1, 0, 0), hook=0.18, mirror=True)
    b.add("spar", outward(tube([WS, (WS + WE) / 2 + (0.002, 0.004, -0.004), WE], [0.04, 0.031, 0.029], seg=14, per=5)), NAVY, w, fuse=False, mirror=True, surface="skin")
    b.add("spar2", outward(tube([WE, (WE + WW) / 2 + (0.01, 0.004, 0), WW], [0.029, 0.026, 0.03], seg=14, per=5)), PURPLE_DK, w, fuse=False, mirror=True, surface="skin")
    b.add("elbow", outward(ell(WE, (0.031, 0.031, 0.033), sub=2)), NAVY, w, fuse=False, mirror=True, surface="skin")
    # the wrist and what it is known by: three great claws, and stone over its knuckles
    b.add("wrist", outward(ell(WW + (0.0, -0.004, 0.004), (0.041, 0.037, 0.038), sub=3)), PURPLE, w, fuse=False, mirror=True, surface="skin")
    for i, (o, d, L, r, h, sd) in enumerate((((-0.014, -0.014, 0.026), (-0.72, -0.62, 0.5), 0.142, 0.03, 0.34, (0, -0.2, -1)), ((-0.02, -0.024, -0.008), (-0.55, -0.85, -0.12), 0.098, 0.0235, 0.42, (0.1, 0, -1)), ((0.016, -0.034, 0.0), (0.12, -0.95, -0.2), 0.092, 0.0225, 0.42, (0, 0, -1)))):
        claw(b, f"wristclaw{i}", WW + np.array(o), d, L, r, w, sd, h)

    for s, q, o in ((1, "R", 0), (-1, "L", 40)):
        for j, (c, half, rot) in enumerate((((0.028, 0.004, 0.026), (0.03, 0.03, 0.017), (0, 28, 10)), ((0.06, 0.012, 0.012), (0.024, 0.026, 0.0155), (0, 38, 0)), ((-0.004, 0.012, 0.034), (0.022, 0.026, 0.014), (0, 5, 0)), ((0.088, 0.022, -0.008), (0.019, 0.021, 0.013), (0, 42, 0)))):
            b.stone(f"knuck{q}{j}", block((WW + np.array(c)) * (s, 1, 1), half, rot=(rot[0], rot[1] * s, rot[2] * s), seed=130 + j + o, cham=0.42, jit=0.07), STONE if j % 2 == 0 else STONE2, f"wing{q}", 130 + j + o)


def claw(b, name, p, d, L, r, bone, side, hook):
    """A great claw: dark horn at its root, pale at its point, curved over toward side."""
    p, d = np.array(p, float), unit(*d); s = np.array(side, float); s = unit(*(s - d * (s @ d)))
    P = [p + d * L * t + s * L * hook * t * t for t in (-0.12, 0.2, 0.5, 0.78, 1.0)]
    V, F = tube(P, [r, r * 0.97, r * 0.76, r * 0.42, 0.0012], seg=10, per=4); t = np.clip((V - p) @ d / L, 0, 1)
    b.add(name, outward((V, F)), None, bone, tint=ramp(t, [(0, "#5E4C48"), (0.25, "#8C7866"), (0.7, "#B5A48C"), (1, "#D9CDB4")]), fuse=False, mirror=True, surface="shell")


# ==== the head =================================================================================================================
def add_head(b):
    h = lambda x, y, z: HC + np.array([x, y, z])
    b.add("skull", ell(HC, HR), PURPLE, "head")
    b.add("snout", ell(h(0, -0.068, -0.014), (0.05, 0.042, 0.035)), PURPLE, "head")
    b.add("lip", ell(h(0.03, -0.074, -0.027), (0.028, 0.027, 0.0225)), PURPLE, "head", mirror=True)
    b.add("cheek", ell(h(0.056, -0.018, -0.032), (0.03, 0.044, 0.036)), PURPLE, "head", mirror=True)
    b.add("jaw", ell(h(0, -0.05, -0.077), (0.045, 0.047, 0.0215), rot=(10, 0, 0)), PURPLE, "head")
    b.add("throat", ell(h(0, -0.008, -0.062), (0.056, 0.05, 0.036)), PURPLE_DK, "head")
    b.add("maw", ell(h(0, -0.052, -0.052), (0.047, 0.044, 0.0165)), MAW, "head")
    # a furrowed brow that comes down to the nose
    b.add("brow", tube([h(0.076, -0.03, 0.04), h(0.05, -0.072, 0.036), h(0.017, -0.096, 0.014)], [0.0135, 0.018, 0.0145]), PURPLE_LT, "head", mirror=True)
    b.add("nose", ell(h(0, -0.106, 0.002), (0.024, 0.0165, 0.0195)), PURPLE_DK, "head")
    b.add("nostril", outward(ell(h(0.0125, -0.121, 0.0), (0.0062, 0.0045, 0.0085), rot=(0, 24, 0), sub=2)), INK, "head", fuse=False, mirror=True)

    # the sabres, then the small teeth above and below
    b.add("sabre", lick([h(0.032, -0.086, -0.026), h(0.037, -0.107, -0.056), h(0.0375, -0.108, -0.098), h(0.033, -0.098, -0.136), h(0.028, -0.082, -0.162)], [0.0135, 0.0145, 0.0125, 0.0085, 0.001], (1, 0, 0), 0.9), IVORY, "head", fuse=False, mirror=True, surface="shell")
    for i, (x, y, L) in enumerate(((0.0075, -0.108, 0.019), (0.0195, -0.106, 0.017), (0.052, -0.07, 0.022), (0.058, -0.045, 0.018))):
        fang(b, f"tooth{i}", h(x, y, -0.041), (0, 0, -1), L, 0.0056, IVORY, "head", side=(0, 1, 0), hook=0.1, mirror=True, n=5)
    for i, (x, y, L) in enumerate(((0.0085, -0.094, 0.017), (0.022, -0.088, 0.019), (0.0425, -0.066, 0.017))):
        fang(b, f"low{i}", h(x, y, -0.071), (0, -0.1, 1), L, 0.0054, IVORY, "head", side=(0, 1, 0), hook=0.1, mirror=True, n=5)
    # its ears: tall, sharp and deep, ribbed inside
    E = [h(0.044, 0.018, 0.034), h(0.072, 0.026, 0.078), h(0.096, 0.03, 0.128), h(0.112, 0.026, 0.186)]
    b.add("earroot", ell(h(0.05, 0.016, 0.044), (0.028, 0.024, 0.026)), PURPLE, "ear{s}", mirror=True)
    p, pd, pk, pr = (srgb(c) for c in (PURPLE, PURPLE_DK, "#7B5474", "#593650"))
    def front(a, t):
        q = np.interp(t, [0, 0.15, 0.6, 0.93], [0.72, 0.82, 0.74, 0.05]); C = np.tile(p, (len(a), 1)); m = (np.abs(a) < q) & (t < 0.94)
        arc = np.sin(17 * (t + 0.22 * a * a) + 2.0 * a); C[m] = (pk * (1 - 0.5 * smoothstep(0.35, 0.8, arc)[:, None]) + pr * 0.5 * smoothstep(0.35, 0.8, arc)[:, None])[m]; return C
    ear(b, E, [(0, 0.03), (0.16, 0.044), (0.4, 0.046), (0.65, 0.032), (0.86, 0.014), (1, 0.003)], (0.42, -1, 0.05), 0.5, front, lambda a, t: ramp(t, [(0, PURPLE), (1, PURPLE_DK)]), thick=0.012)
    for i, (x, y, z, d, L) in enumerate(((0.074, 0.0, -0.03, (1, 0.5, -0.2), 0.034), (0.066, 0.0, -0.06, (0.9, 0.4, -0.7), 0.032))):
        d = unit(*d); q = h(x, y, z); b.add(f"cheekpt{i}", lick([q - d * 0.01, q + d * L * 0.5, q + d * L], [0.017, 0.0125, 0.001], (0.5, -1, 0.1), 0.6), PURPLE, "head", fuse=False, mirror=True, surface="fur")
    b.add("mark", outward(ell(h(0.034, -0.084, 0.032), (0.0075, 0.004, 0.0085), rot=(-20, 0, 25), sub=2)), "#E07A3A", "head", fuse=False, mirror=True)


def look(u, v):
    """A burning eye: amber to its rim, a pale heart, a slit."""
    q = np.hypot(u, v); C = ramp(np.clip(q, 0, 1), [(0, "#FFD56A"), (0.45, "#FFA52E"), (0.85, "#E96E12"), (1, "#C4500A")])
    C[np.hypot((u + 0.04) / 0.13, (v + 0.02) / 0.62) < 1] = srgb("#2A0E08")
    C[np.hypot((u + 0.36) / 0.15, (v - 0.12) / 0.17) < 1] = srgb("#FFF6DC"); return C


CUT = [(-1.0, -0.3), (-0.5, 0.05), (0.0, 0.36), (0.5, 0.62), (0.92, 0.76), (1.0, 0.25), (0.82, -0.32), (0.4, -0.76), (-0.1, -0.88), (-0.6, -0.72)]


def fangliscor(src, out):
    k = Kit(src, coat="fur"); b = Golem(k)
    ease = sibling("aurelias").ease
    add_body(b)
    add_head(b)
    parts, paints = k.parts, k.paints
    k.parts = [p for p in parts if p["fuse"] and p["bone"] not in ("head", "earL", "earR")]; tree = b.skin(0.0072); k.parts = parts
    add_armour(b, tree)
    add_tail(b)
    b.build(voxel=0.0072, smooth=4, band=0.005, wband=0.03)
    d = unit(0.42, -0.9, 0.05); p = on_ell(HC, HR, unit(0.5, -0.84, 0.21))[0]
    E = [(steady(k, p * (s, 1, 1), d * (s, 1, 1), reach=0.0025), d * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0285, 0.0235), CUT, look, PURPLE, INK if state in ("Open", "Fierce") else "#EE9634", rimwide=1.2, shut=1.0, line=0.17 if state == "Fierce" else 0.24, rings=28, segs=92, cut=True))
    add_arms(b)
    add_gauntlets(b)
    ease(b.build(voxel=0.0075, smooth=4, band=0.005, wband=0.03, name="arms"), {"wing": 0.42})
    b.add("wingroot", ell(WS + (0.0, -0.004, 0), (0.045, 0.04, 0.045)), NAVY, "wing{s}", mirror=True)
    add_wings(b)
    ease(b.build(voxel=0.009, smooth=3, band=0.005, wband=0.03, name="wings"), {"wing": 0.5})
    k.export(out)


if __name__ == "__main__":
    fangliscor(*args())
