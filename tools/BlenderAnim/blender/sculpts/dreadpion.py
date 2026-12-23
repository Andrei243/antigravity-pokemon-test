# Dreadpion (No. 2452 of our own, grown from Drapion) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dreadpion.py -- <the export's Dreadpion.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2452-Dreadpion.jpg) and its three views: Drapion grown into a siege
# engine, its lilac gone to plum under armour of night blue. The new thing is the second tail: two thick arches of plate,
# side by side, over the back, spines down their backs, each ending in a plum ball with a hooked sting. Peaked shields rise
# one behind another along the back between two battlements; the arms are short and end in great serrated claws held low
# before it; a small horned head with four lit eyes a side, a row of fangs and two broad tusks; four plated legs.
# Joints: body (0, 0.043, 0.281), tail (0, 0.281, 0.281), arm (0.117, 0.022, 0.354), head (0, -0.162, 0.343),
# leg (0.127, -0.086, 0.187), hind (0.127, 0.184, 0.187).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, srgb, inside, unit, spline, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
pin = sibling("pincerex")
lay_eyes, Claw = pin.lay_eyes, pin.Claw
tone = sibling("guillotyne").tone
rai = sibling("raitenko")
glass, states = rai.glass, rai.states

# each armour in three tones: itself, in the light, in the shade
NAVY = ("#262140", "#3E385B", "#151223")
SHELL = ("#3F2945", "#5E4066", "#24162A")
PLUM = ("#52264B", "#713C68", "#2F152C")
BRICK = ("#583150", "#7C4A6E", "#361B31")
HORN = ("#86607C", "#B089A2", "#543A50")
FLESH, FACE, FACE2, MAW, INK = "#532C50", "#3A2A46", "#4F3C5E", "#190E1C", "#120A16"
MAGENTA, MAGENTA2, GLINT = "#F31CFA", "#B40FC0", "#FFC4FF"
VOXEL, SMOOTH = 0.0068, 3

H = np.array([0.0, -0.236, 0.352])


def armour(b, name, shape, metal, bone, mirror=False, surface="shell"):
    V, F = outward(shape)
    b.add(name, (V, F), None, bone, tint=tone(V, F, metal), fuse=False, mirror=mirror, surface=surface)


def spine(b, name, p, d, L, r, bone, metal=HORN, hook=(0, 0, 0), mirror=False):
    """A short broad spine of horn, four sided, bent a little by hook."""
    p, d = np.array(p, float), unit(*d); x = unit(*np.cross(d, (0.13, 0.31, 0.94))); z = np.cross(x, d)
    armour(b, name, hull([p - d * r * 0.5 + (x * math.cos(q) + z * math.sin(q)) * r for q in (0, 1.57, 3.14, 4.71)] + [p + d * L * 0.5 + np.array(hook) * 0.2 + (x * math.cos(q) + z * math.sin(q)) * r * 0.62 for q in (0, 1.57, 3.14, 4.71)] + [p + d * L + np.array(hook)]), metal, bone, mirror=mirror)


def add_body(b):
    k = b.k
    k.add("belly", ell((0, 0.05, 0.276), (0.152, 0.24, 0.106)), FLESH, "body")
    k.add("breast", ell((0, -0.115, 0.3), (0.12, 0.1, 0.088)), FLESH, "body")
    k.add("rump", ell((0, 0.23, 0.31), (0.128, 0.105, 0.09)), FLESH, "body")
    k.add("neck", tube([(0, -0.12, 0.345), (0, -0.21, 0.35)], [0.08, 0.074]), FACE, "head")
    # the shields of the back, each a peaked roof of faces, the second the highest
    def shield(i, y, z, w, L, base, drop):
        P = [(0, y, z), (0, y - L, z - drop * 0.62), (0, y - L * 0.5, z - drop * 0.2)]
        for s in (1, -1):
            P += [(s * w * 0.42, y - 0.004, z - drop * 0.42), (s * w * 0.4, y - L, z - drop * 0.86), (s * w * 0.8, y + 0.004, z - drop * 0.98), (s * w * 0.78, y - L, z - drop * 1.32), (s * w, y + 0.01, base), (s * w * 0.95, y - L * 0.9, base)]
        armour(b, f"shield{i}", hull(np.array(P), merge=2), SHELL, "body")
    for i, r in enumerate(((-0.085, 0.545, 0.118, 0.11, 0.4, 0.105), (0.02, 0.628, 0.138, 0.12, 0.38, 0.16), (0.115, 0.57, 0.135, 0.11, 0.36, 0.13), (0.195, 0.505, 0.13, 0.1, 0.34, 0.1), (0.262, 0.44, 0.122, 0.09, 0.31, 0.075), (0.318, 0.392, 0.112, 0.08, 0.28, 0.06))):
        shield(i, *r)
    # the plates of the flanks, one over the next, down to the legs' roots
    for i, (y0, y1, x, z0, z1) in enumerate(((0.045, 0.145, 0.186, 0.43, 0.292), (0.125, 0.225, 0.18, 0.405, 0.282), (0.205, 0.3, 0.166, 0.375, 0.272), (0.275, 0.352, 0.142, 0.345, 0.268))):
        P = [(x - 0.075, y0, z0), (x - 0.07, y1, z0 - 0.012), (x - 0.012, y0, z0 - 0.028), (x - 0.004, y1, z0 - 0.036), (x, y0, z0 - 0.075), (x + 0.01, y1, z0 - 0.085), (x - 0.012, y0 + 0.012, z1), (x - 0.006, y1 - 0.02, z1 - 0.012), (x - 0.06, y0, z1), (x - 0.06, y1, z1)]
        armour(b, f"flank{i}", hull(np.array(P)), NAVY, "body", mirror=True)
    # segments of plum under the breast
    for i, (y, z, w) in enumerate(((-0.15, 0.248, 0.1), (-0.085, 0.21, 0.122), (-0.015, 0.188, 0.13))):
        armour(b, f"under{i}", hull([(s * w * g, y + dy, z + dz) for s in (1, -1) for g, dy, dz in ((1, -0.03, 0.06), (1, 0.05, 0.05), (0.7, -0.045, 0.0), (0.7, 0.045, -0.012), (0.2, -0.05, -0.012), (0.2, 0.045, -0.022))]), PLUM, "body")
    # the two battlements, leaning out over the shoulders, a raised line along their foot
    for s in (1, -1):
        ex, ez = unit(0.1 * s, 1, -0.02), unit(0.36 * s, 0.02, 1)
        O = [(-0.155, -0.02), (-0.175, 0.07), (-0.15, 0.125)]
        for j in range(5):
            x0 = -0.15 + 0.068 * j; h = 0.152 + 0.018 * math.sin(math.pi * (j + 0.5) / 5); O += [(x0, h), (x0 + 0.04, h + 0.004), (x0 + 0.046, h - 0.034), (x0 + 0.063, h - 0.034)]
        O = O[:-2] + [(0.178, 0.11), (0.165, 0.02), (0.1, -0.03)]
        V, F = slab(O, (0.132 * s, 0.0, 0.388), ex, ez, 0.034); armour(b, f"wall{s}", (V, F), BRICK, "body")
        V, F = slab([(-0.15, 0.02), (-0.155, 0.05), (0.0, 0.078), (0.15, 0.052), (0.145, 0.022), (0.0, 0.045)], (0.132 * s + 0.0185 * s, 0.0, 0.384), ex, ez, 0.014); armour(b, f"course{s}", (V, F), PLUM, "body")


def add_legs(b):
    k = b.k
    for i, (bone, y, k0, f0) in enumerate((("leg{s}", -0.066, (0.222, -0.05, 0.296), (0.268, -0.056, 0.0)), ("hind{s}", 0.19, (0.21, 0.226, 0.296), (0.256, 0.286, 0.0)))):
        kn, ft = np.array(k0), np.array(f0); hip = np.array([0.112, y, 0.272])
        armour(b, f"haunch{i}", tube([hip, hip * 0.5 + kn * 0.5 + (0, 0, 0.008), kn - (0, 0, 0.012)], [0.066, 0.062, 0.05], seg=10, per=3), PLUM, bone, mirror=True)
        # the shank: a tall plate with a point over the knee, a shorter one under it
        o = unit(1, (kn[1] - y) * 2.2, 0); q = np.cross((0, 0, 1.0), o); a = ft + (-0.008, -0.004, 0.075)
        armour(b, f"shank{i}", hull([kn + o * 0.034 + (0, 0, 0.098), kn + q * 0.056 + (0, 0, 0.012), kn - q * 0.056 + (0, 0, 0.012), kn + o * 0.06 + (0, 0, 0.0), kn - o * 0.036 + q * 0.03, kn - o * 0.036 - q * 0.03, kn * 0.42 + a * 0.58 + o * 0.044, kn * 0.42 + a * 0.58 + q * 0.04, kn * 0.42 + a * 0.58 - q * 0.04, kn * 0.42 + a * 0.58 - o * 0.03]), NAVY, bone, mirror=True)
        armour(b, f"greave{i}", hull([kn * 0.55 + a * 0.45 + o * 0.036 + (0, 0, 0.02)] + [kn * 0.5 + a * 0.5 + v for v in (q * 0.045, -q * 0.045, o * 0.046, -o * 0.036)] + [a + v - (0, 0, 0.022) for v in (q * 0.056, -q * 0.056, o * 0.06, -o * 0.046)] + [a + o * 0.057 + (0, 0, 0.03)]), NAVY, bone, mirror=True)
        f = unit(0.42, -0.9 if i == 0 else -0.55, 0); e = np.array([-f[1], f[0], 0]); c = ft + (0, 0, 0.0)
        armour(b, f"foot{i}", hull([c + e * u * 0.048 + f * v * 0.05 + (0, 0, z) for u, v, z in ((-0.8, -0.9, 0.002), (0.8, -0.9, 0.002), (-1, 0.7, 0.002), (1, 0.7, 0.002), (-0.7, -0.7, 0.06), (0.7, -0.7, 0.06), (-0.8, 0.45, 0.046), (0.8, 0.45, 0.046), (0, 1.25, 0.024), (0, 1.25, 0.002))]), PLUM, bone, mirror=True)
        for j, t in enumerate((-0.85, 0.0, 0.85)):
            p = c + e * t * 0.036 + f * (0.054 - 0.014 * abs(t)) + (0, 0, 0.022); d = unit(*(f + e * t * 0.4))
            armour(b, f"nail{i}{j}", lick([p - d * 0.012, p + d * 0.022 + (0, 0, 0.004), p + d * 0.045 - (0, 0, 0.022)], [0.0155, 0.0145, 0.002], e, 0.85), HORN, bone, mirror=True)


def add_arms(b):
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); bone = "arm" + side
        # the shoulder's dome, three bands of it, and the short arm of plum
        S, E, W = np.array([0.158, 0.0, 0.378]) * m, np.array([0.252, -0.024, 0.4]) * m, np.array([0.28, -0.08, 0.375]) * m
        armour(b, "arm" + side, tube([S, S * 0.45 + E * 0.55 + (0, 0, 0.012), E, W], [0.06, 0.058, 0.054, 0.046], seg=10, per=3), PLUM, bone)
        for i, (t, r, w) in enumerate(((0.05, 0.098, 0.05), (0.4, 0.088, 0.046), (0.7, 0.075, 0.036))):
            c = S * (1 - t) + E * t; d = unit(*(E - S)); u = unit(*(np.array([0, -0.1, 1.0]) - d * (np.array([0, -0.1, 1.0]) @ d))); q = np.cross(d, u); P = []
            for a in np.radians((-118, -80, -42, 0, 42, 80, 118)):
                v = u * math.cos(a) + q * math.sin(a); P += [c + v * r * 0.92 - d * w, c + v * r + d * w * 0.4, c + v * r * 0.86 + d * w]
            armour(b, f"pauldron{i}{side}", hull(np.array(P)), NAVY, bone)
        # the claw, its points down before the body and turned a little in
        g = Claw(b.k, side, bone, np.array([0.252, -0.156, 0.288]) * m, np.array([-0.24, -0.56, -0.86]) * m, np.array([0.3, -0.88, 0.42]) * m, 0.108)
        def put(nm, shape, metal):
            armour(b, nm + side, g.put(shape), metal, bone)
        o = 1 if g.M[0, 0] * s > 0 else -1                                                      # which way across it is outward
        # the gauntlet: a block of night blue, flared to three points at the wrist, a ridge down its middle
        P = [(x * o, y, z) for x, y, z in ((0.86, -1.42, 0.0), (0.4, -0.92, 0.42), (-0.4, -0.72, 0.42), (-0.68, -0.72, 0.0), (0.4, -0.8, -0.42), (-0.4, -0.7, -0.42), (1.02, -0.45, 0.1), (1.12, 0.3, 0.1), (-0.96, 0.0, 0.1), (-1.0, 0.36, 0.1), (0.62, 0.5, 0.6), (-0.55, 0.46, 0.58), (0.12, -0.2, 0.68), (0.55, 0.5, -0.55), (-0.5, 0.46, -0.55), (0.0, 0.66, 0.5))]
        put("gauntlet", hull(np.array(P), merge=5), NAVY)
        for i, (x, y, h) in enumerate(((0.28, -0.34, 0.36), (-0.12, 0.1, 0.3))):               # two lozenges of plum on it
            put(f"stud{i}", hull(np.array([(x * o, y - h, 0.58), (x * o + 0.22, y + 0.1, 0.6), (x * o - 0.22, y - 0.1, 0.62), (x * o, y + h, 0.62), (x * o, y, 0.79), (x * o, y, 0.4)])), BRICK)
        for i, (y, L) in enumerate(((-0.62, 0.24), (0.0, 0.22))):
            put(f"spur{i}", hull(np.array([(o * 0.88, y - 0.2, 0.12), (o * 0.88, y + 0.22, 0.12), (o * 0.88, y, -0.18), (o * 0.88, y, 0.34), (o * (1.1 + L), y - 0.36, 0.1)])), HORN)
        # two fingers, their teeth set in a paler rim
        def finger(nm, sd, L, R, deep):
            L = np.array(L, float) * (sd, 1, 1); V, F = tube(L, R, seg=12, per=5); V = V * (1, 1, deep)
            lead = np.clip(-(V[:, 0] - np.interp(V[:, 1], L[:, 1], L[:, 0])) * sd / 0.4, -1, 1); shp = g.put((V, F))
            C = tone(*shp, PLUM); inner = np.clip(lead * 1.6 - 0.3, 0, 1)[:, None]; C = C * (1 - inner * 0.75) + srgb(PLUM[2]) * inner * 0.75
            b.add(nm + side, shp, None, bone, tint=C, fuse=False, surface="shell")
            Q = spline(L, n=41); rr = np.interp(np.linspace(0, 1, 41), np.linspace(0, 1, len(R)), R); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0], T[:, 2] * 0], 1) * sd
            for i, q in enumerate((11, 17, 23, 29, 34)):
                c, r = Q[q] + N[q] * rr[q] * 0.8, 0.165 - 0.011 * i
                put(f"{nm}tooth{i}", hull(np.array([c + T[q] * r, c - T[q] * r, c + (0, 0, r), c - (0, 0, r), c + N[q] * r * 1.9 - T[q] * r * 0.15])), HORN)
        finger("great", o, [(0.45, 0.25, 0), (0.86, 0.75, 0), (0.98, 1.35, 0), (0.74, 1.95, 0), (0.2, 2.42, 0)], [0.56, 0.54, 0.45, 0.28, 0.02], 0.74)
        finger("small", -o, [(0.42, 0.25, 0), (0.78, 0.7, 0), (0.86, 1.2, 0), (0.66, 1.66, 0), (0.3, 1.98, 0)], [0.5, 0.47, 0.39, 0.24, 0.02], 0.72)


TAIL = [(0.06, 0.27, 0.325), (0.105, 0.365, 0.335), (0.134, 0.428, 0.4), (0.142, 0.457, 0.505), (0.14, 0.44, 0.625), (0.132, 0.373, 0.728), (0.126, 0.285, 0.76), (0.118, 0.19, 0.722)]


def add_tails(b):
    """Two tails alike, side by side: nine ringed plates each, night blue behind and plum within the bend, a spine or two on
    each; then a ball and its sting."""
    L = spline(TAIL, n=181); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    mid = np.array([0.13, 0.25, 0.53])
    N = L - mid; N[:, 0] = 0; N -= T * (N * T).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True); X = np.cross(T, N)
    seg = 14; ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    n = 10; edge = np.linspace(0, 172, n + 1)
    for i in range(n):
        a, e = int(edge[i]), int(edge[i + 1]); r = np.interp(i / (n - 1), [0, 0.3, 1], [0.0665, 0.0625, 0.048]); V = []
        for j, g in ((max(a - 3, 0), 0.78), (a, 0.86), (int(a * 0.35 + e * 0.65), 1.0), (e, 1.06), (min(e + 1, 180), 0.8)):
            sq = [1 + 0.07 * math.cos(4 * q) for q in ang]
            V += [L[j] + (N[j] * math.cos(q) + X[j] * math.sin(q)) * r * g * f for q, f in zip(ang, sq)]
        F = [[u * seg + v, u * seg + (v + 1) % seg, (u + 1) * seg + (v + 1) % seg, (u + 1) * seg + v] for u in range(4) for v in range(seg)] + [list(range(seg))[::-1], [4 * seg + v for v in range(seg)]]
        V, F = outward((np.array(V), F)); back = np.tile(np.cos(ang), 5) > -0.35
        C = np.where(back[:, None], tone(V, F, NAVY), tone(V, F, PLUM)); C[:seg * 2] *= 0.72
        b.add(f"ring{i}", (V, F), None, "tail", tint=C, fuse=False, mirror=True, surface="shell")
        c = int(a * 0.4 + e * 0.6)
        for h, q in enumerate(((0.0,) if i % 2 else (0.95, -0.95))):
            if i == 0:
                continue
            o = N[c] * math.cos(q) + X[c] * math.sin(q)
            spine(b, f"barb{i}{h}", L[c] + o * r * 0.94, o + T[c] * 0.55, 0.054 if q == 0 else 0.046, 0.0185, "tail", metal=HORN if q == 0 else BRICK, mirror=True)
    c = L[-1] + T[-1] * 0.022; d = T[-1]
    V, F = ell(c, (0.0605, 0.0605, 0.0605), sub=3); C = tone(V, F, PLUM)
    b.add("ball", (V, F), None, "tail", tint=C, fuse=False, mirror=True, surface="shell")
    for i, (u, w) in enumerate((((0.5, -0.55, 0.62), 0.0155), ((-0.42, -0.72, 0.42), 0.0125))):
        u = unit(*u); b.add(f"shine{i}", outward(ell(c + u * 0.0575, (w, w, w * 0.6), sub=2)), "#A75E9C", "tail", fuse=False, mirror=True, surface="shell")
    for i, o in enumerate((N[-1] + d * 0.4, X[-1] + d * 0.3, -X[-1] + d * 0.3, X[-1] * 0.7 - N[-1] * 0.7, -X[-1] * 0.7 - N[-1] * 0.7)):
        o = unit(*o); spine(b, f"thorn{i}", c + o * 0.054, o, 0.05, 0.017, "tail", mirror=True)
    p = c + d * 0.042 - N[-1] * 0.012
    armour(b, "sting", lick([p, p + d * 0.05 + (0, -0.006, 0), p + d * 0.082 + (0, -0.036, 0.0), p + d * 0.094 + (0, -0.082, 0.012)], [0.029, 0.0265, 0.017, 0.002], (1, 0, 0), 0.85), HORN, "tail", mirror=True)


def add_head(b):
    k = b.k
    k.add("skull", ell(H + (0, 0.018, 0.012), (0.098, 0.09, 0.086)), FACE, "head")
    k.add("mask", ell(H + (0, -0.042, -0.006), (0.082, 0.062, 0.082)), FACE, "head")
    k.add("cheek", ell(H + (0.056, -0.026, -0.03), (0.041, 0.05, 0.045)), FACE, "head", mirror=True)
    k.add("snout", tube([H + (0, -0.075, 0.03), H + (0, -0.098, -0.008), H + (0, -0.1, -0.03)], [0.027, 0.03, 0.023], seg=14), FACE, "head")
    k.add("chin", ell(H + (0, -0.066, -0.094), (0.046, 0.036, 0.034)), FACE, "head")
    k.paint(lambda P: inside(np.abs(P[:, 2] - H[2] + 0.076) - 0.017, 0.004) * inside(np.abs(P[:, 0]) - 0.062, 0.006) * (P[:, 1] < H[1] - 0.04), MAW, on=["mask", "cheek", "snout", "chin", "skull"])
    k.paint(lambda P: 0.8 * inside(np.abs(P[:, 0]) - 0.0085, 0.006) * (P[:, 2] > H[2] - 0.01) * (P[:, 1] < H[1]), FACE2, on=["skull", "mask", "snout"])
    # heavy brows running down to the nose over the great eyes
    armour(b, "brow", hull([H + v for v in ((0.006, -0.108, 0.0), (0.014, -0.098, 0.022), (0.05, -0.086, 0.03), (0.09, -0.052, 0.04), (0.094, -0.036, 0.026), (0.05, -0.09, 0.014), (0.01, -0.114, -0.006), (0.05, -0.07, 0.03), (0.02, -0.08, 0.01))]), (FACE2, "#6C557E", FACE), "head", mirror=True)
    # the crown: a cap of plate drawn into points, a crest between
    armour(b, "crown", hull([H + v for v in ((0.0, -0.066, 0.086), (0.03, -0.056, 0.074), (0.075, -0.03, 0.084), (0.1, 0.0, 0.06), (0.102, 0.055, 0.04), (0.075, 0.075, 0.09), (0, 0.075, 0.108), (0, -0.01, 0.112), (-0.03, -0.056, 0.074), (-0.075, -0.03, 0.084), (-0.1, 0.0, 0.06), (-0.102, 0.055, 0.04), (-0.075, 0.075, 0.09))]), SHELL, "head")
    for i, (p, d, L, r) in enumerate((((0.078, -0.02, 0.08), (0.4, -0.32, 1), 0.062, 0.021), ((0.098, 0.0, 0.03), (1, 0.12, 0.45), 0.05, 0.0195), ((0.092, 0.0, -0.022), (1, 0.15, -0.2), 0.042, 0.0185))):
        spine(b, f"horn{i}", H + p, d, L, r, "head", metal=SHELL, mirror=True)
    # fangs over the dark of the mouth, and two broad tusks bent in under it
    for i, (x, z, L, r) in enumerate(((0.013, -0.052, 0.046, 0.0125), (0.037, -0.05, 0.04, 0.0125), (0.058, -0.046, 0.03, 0.011))):
        p = H + (x, -0.104 + 9 * x * x, z); armour(b, f"fang{i}", hull([p + v for v in ((r, 0, 0), (-r, 0, 0), (0, -r * 0.9, 0), (0, r, 0), (r * 0.2 * (i - 1), -0.004, -L))]), HORN, "head", mirror=True)
    for i, x in enumerate((0.0255, 0.049)):
        p = H + (x, -0.096 + 9 * x * x, -0.092); armour(b, f"lower{i}", hull([p + v for v in ((0.01, 0, 0), (-0.01, 0, 0), (0, -0.009, 0), (0, 0.01, 0), (0, -0.003, 0.026))]), HORN, "head", mirror=True)
    t = H + (0.1, -0.05, -0.05)
    armour(b, "tusk", hull([t + v for v in ((-0.02, 0.02, 0.028), (0.026, 0.024, 0.02), (0.002, -0.022, 0.03), (-0.024, 0.0, -0.01), (0.036, 0.0, -0.03), (0.004, -0.04, -0.028), (0.03, -0.014, -0.066), (-0.012, -0.026, -0.062), (0.004, -0.004, -0.058))]), HORN, "head", mirror=True)
    armour(b, "tusktip", hull([t + v for v in ((0.031, -0.012, -0.056), (-0.013, -0.026, -0.052), (0.008, -0.04, -0.045), (0.006, 0.0, -0.052), (0.014, -0.034, -0.092), (-0.004, -0.028, -0.086), (-0.03, -0.048, -0.138))]), HORN, "head", mirror=True)


GREAT = [(-1.0, -0.72), (-0.4, -0.05), (0.2, 0.42), (0.95, 0.95), (0.98, 0.35), (0.7, -0.35), (0.2, -0.82), (-0.45, -0.98)]
SMALL = [(-1.0, -0.7), (-0.3, 0.35), (0.3, 0.72), (1.0, 0.95), (0.75, 0.05), (0.2, -0.68), (-0.4, -0.95)]


def look(u, v):
    r = np.clip(np.hypot(u * 0.9 - 0.05, v * 1.1 + 0.05), 0, 1)[:, None]
    c = srgb(MAGENTA) * (1 - 0.35 * r ** 3) + srgb(MAGENTA2) * 0.35 * r ** 3
    c[np.hypot((u - 0.1) / 0.26, (v + 0.1) / 0.24) < 1] = srgb(GLINT)
    return c


# a side's four eyes: place on the head, the way it looks, half size, its outline
EYES = [((0.046, -0.088, -0.014), (0.5, -0.86, 0.05), (0.0325, 0.0215), GREAT), ((0.034, -0.086, 0.041), (0.36, -0.9, 0.22), (0.0175, 0.0135), SMALL),
        ((0.083, -0.046, 0.022), (0.74, -0.66, 0.1), (0.0165, 0.014), SMALL), ((0.063, -0.058, 0.062), (0.55, -0.75, 0.38), (0.014, 0.011), SMALL)]


def dreadpion(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b)
    add_legs(b)
    add_arms(b)
    add_tails(b)
    add_head(b)
    b.build(voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.03)
    places = []
    for p, n, half, o in EYES:
        places.append([(steady(k, H + np.array(p) * (s, 1, 1), unit(*(np.array(n) * (s, 1, 1))), reach=0.0022), unit(*(np.array(n) * (s, 1, 1)))) for s in (1, -1)])
    def lay(state):
        for i, (E, (_, _, half, o)) in enumerate(zip(places, EYES)):
            lay_eyes(k, state, E, half, o, look, FACE, INK if state in ("Open", "Fierce") else MAGENTA2, rimwide=1.36, shut=0.95, line=0.28, rings=26 if i == 0 else 14, segs=80 if i == 0 else 44)
        glass(b, state, places[0], EYES[0][2], GREAT, look)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    dreadpion(*args())
