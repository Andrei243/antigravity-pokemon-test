# Ironwyrm (No. 2208 of our own, grown from Steelix) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ironwyrm.py -- <the export's Ironwyrm.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2208-Ironwyrm.jpg) and its three views: Steelix sunk so deep and pressed
# so long that its steel is rock again: twice as many boulders, iron grey and earth brown, each cut in flat faces, dark
# slabs down the throat, clear crystals grown in clusters out of every joint; a dragon's skull of cut stone, its heavy jaw
# set with crooked teeth, a burning white eye under a horned brow, and over it all a crown of great crystals.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, hull, srgb, unit, on_ell, spline, frames, args, sibling

g = sibling("glacirune")
lay_eyes = sibling("pincerex").lay_eyes
steady = sibling("tripluma").steady

GREY, GREY2, BROWN, BROWN2, DARK, SOCKET = "#63666B", "#75777A", "#75654D", "#665844", "#484B51", "#2A2C31"
ICE, ICE2, ICE3, TOOTH, TOOTH2, GUM = "#F4FAFE", "#D3E3F0", "#AFC8DC", "#CFC4A8", "#B8AC90", "#17161A"
LIGHT = (0.46, 0.5, 0.54)                                                    # a faint light: the game asks only for one channel over 0.4


class Rocks:
    """Flat-faced stones, a colour to a face: hull() gives every face points of its own, and Bird takes a colour a point."""

    def __init__(s, k):
        s.b, s.n = g.Bird(k), 0

    def __call__(s, name, pts, colours, bone, merge=5.0, wild=0.13, glow=None, mirror=False, surface="shell"):
        V, F = hull(pts, merge=merge); s.n += 1
        rs = np.random.RandomState(9000 + s.n); C = np.zeros((len(V), 3)); mid = V.mean(0)
        for f in F:
            c = srgb(colours[rs.randint(len(colours))])
            C[f] = np.clip(c * rs.uniform(1 - wild, 1 + wild), 0, 1)
        s.b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface=surface, **({"glow": glow} if glow else {}))


def boulder(at, t, r, length, seed, n=15, low=0.0):
    """A sphere cut by planes set evenly round it, drawn out along the way t the body runs there."""
    rs = np.random.RandomState(seed)
    i = np.arange(n) + 0.5; ph = np.arccos(1 - 2 * i / n); th = math.pi * (1 + 5 ** 0.5) * i
    N = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + rs.normal(size=(n, 3)) * 0.13
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    a = rs.uniform(0, 6.28); q = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); N = N @ q
    d = rs.uniform(0.86, 1.0, n)
    V, _ = ell((0, 0, 0), (1, 1, 1), sub=4)
    V = V / np.maximum((V @ N.T / d[None]).max(1), 0.3)[:, None]
    t = unit(*t); A = np.cross(t, (0, 0, 1.0)); A = unit(*A) if np.linalg.norm(A) > 1e-3 else np.array([1.0, 0, 0]); B = np.cross(t, A)
    P = np.array(at) + (V[:, :1] * A + V[:, 1:2] * B) * r + V[:, 2:] * t * length
    P[:, 2] = np.maximum(P[:, 2], low)
    return P


def crystal(b, d, L, w, face=(0.52, -0.85, 0.17), seed=0):
    """A clear crystal: six-sided, widest past its middle, cut to a slanting point."""
    rs = np.random.RandomState(seed)
    b, d = np.array(b, float), unit(*d); n = np.array(face, float); n = n - d * (n @ d); n = unit(*n) if np.linalg.norm(n) > 1e-3 else unit(*np.cross(d, (1, 0.2, 0))); x = np.cross(d, n)
    P = []
    for f, s in ((-0.12, 0.62), (0.62 + rs.uniform(-0.06, 0.06), 1.0)):
        for j in range(6):
            q = math.pi / 3 * j + 0.26
            P.append(b + d * L * (f + 0.07 * math.cos(q + rs.uniform(0, 1))) + (x * math.cos(q) + n * math.sin(q) * 0.82) * w * s)
    return P + [b + d * L + x * w * rs.uniform(-0.3, 0.3)]


# ---- the chain -----------------------------------------------------------------------------------------------------------------
JOINTS = [("body", (0.315, -0.084, 0.054)), ("seg1", (0.346, -0.01, 0.065)), ("seg2", (0.373, 0.131, 0.092)), ("seg3", (0.341, 0.247, 0.151)), ("seg4", (0.289, 0.31, 0.27)),
          ("seg5", (0.236, 0.304, 0.432)), ("seg6", (0.184, 0.247, 0.605)), ("seg7", (0.126, 0.163, 0.761)), ("seg8", (0.063, 0.068, 0.875))]
GIRTH = [0.104, 0.106, 0.11, 0.114, 0.122, 0.126, 0.125, 0.12, 0.107]
COIL = [(0.315, -0.084, 0.085), (0.262, -0.222, 0.084), (0.13, -0.318, 0.083), (-0.04, -0.342, 0.08), (-0.21, -0.29, 0.077), (-0.345, -0.17, 0.073), (-0.415, -0.01, 0.068), (-0.425, 0.145, 0.066), (-0.375, 0.27, 0.082), (-0.29, 0.335, 0.15), (-0.232, 0.335, 0.245)]


def cluster(R, name, p, d, along, size, seed, bone, n=4):
    """Crystals grown out of a joint: one long, the others leaning off it."""
    rs = np.random.RandomState(seed); d, along = unit(*d), unit(*along); s = np.cross(d, along)
    for i in range(n):
        a = (0.0, 0.62, -0.6, 0.35, -0.3)[i]; c = (0.05, 0.25, -0.2, -0.65, 0.7)[i]
        e = unit(*(d + along * a * 0.9 + s * c * 0.8)); L = size * (1.0, 0.72, 0.64, 0.55, 0.5)[i] * rs.uniform(0.9, 1.1)
        R(f"{name}{i}", crystal(np.array(p) + along * a * size * 0.18 + s * c * size * 0.14 - d * size * 0.12, e, L, L * 0.26, seed=seed * 7 + i), (ICE, ICE, ICE2, ICE3), bone, merge=1, wild=0.03, glow=LIGHT)


def add_chain(R):
    P = [np.array(p) for _, p in JOINTS]
    P[0] = P[0] * (1, 1, 0) + (0, 0, 0.1); P[1] = P[1] * (1, 1, 0) + (0, 0, 0.104); P[2] = P[2] * (1, 1, 0) + (0, 0, 0.112)
    Q = P + [np.array((0.0, -0.045, 0.94))]
    n = 0
    for i, (bone, _) in enumerate(JOINTS):
        for h in (0, 1):                                                          # a boulder on every joint and one between, on the lower one's bone
            at = Q[i] * (1 - h / 2) + Q[i + 1] * h / 2
            if h and 0 < i < 8:                                                   # between joints the chain bends: keep to the curve
                at = at + (Q[i] + Q[i + 1] - Q[i - 1] - Q[min(i + 2, 9)]) / 16
            t = Q[i + 1] - Q[i] if h else Q[i + 1] - (Q[i - 1] if i else np.array(COIL[1]))
            gap = np.linalg.norm(Q[i + 1] - Q[i]) / 2; r = GIRTH[i] * (1 - h / 2) + GIRTH[min(i + 1, 8)] * h / 2
            r = r * (1.0 if h == 0 else 0.93)
            col = (BROWN, BROWN2, BROWN, GREY) if n % 2 == 0 else (GREY, GREY2, DARK, BROWN2)
            R(f"boulder{n}", boulder(at, t, r, max(gap * 0.72, r * 0.72), 300 + n), col, bone, merge=9)
            t = unit(*t); back = np.array([0.25, 0.75, 0.15]); back = unit(*(back - t * (back @ t)))
            if i >= 4 and not (i == 8 and h):                                      # dark slabs down the throat
                f = -back; s = np.cross(t, f); w = r * 0.8; l = gap * 0.6
                S = [at + f * r * o + s * w * a + t * l * b for o, a, b in ((0.55, -1, -0.8), (0.55, 1, -0.8), (0.55, -0.95, 0.9), (0.55, 0.95, 0.9), (1.02, -0.6, -0.85), (1.02, 0.6, -0.85), (1.1, -0.5, 0.7), (1.1, 0.5, 0.7), (1.14, 0.0, -0.75), (1.2, 0.0, 0.62), (0.75, -1.02, 0.0), (0.75, 1.02, 0.0))]
                R(f"slab{n}", S, (GREY, DARK, GREY), bone, merge=3)
            # crystals at the seam above it: out of the back, and by turns out of either side
            J = at + t * gap * 0.52; side = np.cross(t, back)
            low = J[2] < 0.2
            for m, (a, z) in enumerate((((-62, 0.135), (74, 0.115)) if n % 2 else ((16, 0.14), (118, 0.105)))):
                q = math.radians(a if n % 4 < 2 else -a); d = back * math.cos(q) + side * math.sin(q)
                if low:
                    d = unit(d[0], d[1], abs(d[2]) + 0.35)
                if i == 8 and h or m and n % 3:                                    # few and broad: every joint bristling is noise at the size of the game
                    continue
                cluster(R, f"cry{n}{m}", J + d * r * 0.86, d, t, z, 40 * n + m, bone, n=3 if m == 0 else 2)
            n += 1


def add_coil(R):
    """The rest of its length: it lies in a wide bow before and to the left of it, and rears its point behind."""
    L = spline(COIL, n=201); cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    T = np.gradient(L, axis=0); s, n = 0.085, 0
    while True:
        u = s / cum[-1]; r = np.interp(u, [0, 0.35, 0.7, 0.88, 1], [0.106, 0.1, 0.08, 0.056, 0.038]); step = r * 1.42
        if s + step * 0.5 > cum[-1]:
            break
        i = int(np.argmin(np.abs(cum - s))); at, t = L[i].copy(), unit(*T[i])
        if at[2] < 0.12:
            at[2] = r * 0.97
        bone = "body"                                                          # the tail's bone turns about the coil's near end and would tear it apart
        R(f"coil{n}", boulder(at, t, r, r * 0.86, 700 + n), (BROWN, BROWN2, BROWN, GREY) if n % 2 else (GREY, GREY2, DARK, BROWN2), bone, merge=9)
        J = at + t * r * 0.72; o = np.cross(t, (0, 0, 1.0)); o = unit(*o)
        for m, w in enumerate(((0.35, 1, 0.108) if n % 2 else (-0.8, 0.75, 0.1), (1.0, 0.35, 0.09) if n % 2 else (0.9, 0.4, 0.09))):
            if m or n % 2:
                continue
            d = unit(*(o * w[0] * (1 if n % 4 < 2 else -1) + np.array([0, 0, w[1]]))); z = w[2] * (0.55 + 0.45 * r / 0.1)
            cluster(R, f"coilcry{n}{m}", J + d * r * 0.84, d, t, z, 900 + 10 * n + m, bone, n=3)
        s += step; n += 1
    # its point: a long split of stone, a shorter one lying on it
    e, d = L[-1], unit(*(T[-1] + np.array([0.1, -0.12, 0.2]) * np.linalg.norm(T[-1]))); a = unit(*np.cross(d, (0.5, -0.8, 0))); b = np.cross(d, a)
    ring = lambda o, w, q0=0.0: [e + d * o + (a * math.cos(q) + b * math.sin(q)) * w for q in np.linspace(0, 2 * math.pi, 7)[:-1] + q0]
    R("point", ring(-0.035, 0.038) + ring(0.018, 0.053, 0.2) + ring(0.075, 0.034) + [e + d * 0.185], (GREY, DARK, GREY2), "body", merge=2)
    R("pointscale", [p + b * 0.018 for p in ring(-0.03, 0.03) + ring(0.02, 0.036)] + [e + d * 0.105 + b * 0.026], (BROWN, BROWN2), "body", merge=2)


# ---- the head: carried level, forward of the neck ---------------------------------------------------------------------------------
O, BIG = np.array([0.0, -0.1, 0.965]), 1.13


def add_head(k, R):
    at = lambda *P: [O + np.array(p) for p in P]
    both = lambda *P: [O + np.array((x * s, y, z)) for x, y, z in P for s in (1, -1)]
    # the skull, the snout, and the plates laid over them
    R("skull", both((0.1, 0.09, -0.045), (0.115, 0.02, -0.05), (0.118, -0.05, -0.04), (0.112, 0.06, 0.05), (0.106, -0.03, 0.052), (0.07, 0.07, 0.095), (0.062, -0.06, 0.088), (0.075, -0.12, 0.04), (0.08, -0.12, -0.045)), (GREY, DARK, GREY), "head", merge=4)
    R("snout", both((0.092, -0.08, -0.05), (0.09, -0.16, -0.052), (0.074, -0.25, -0.05), (0.044, -0.3, -0.046), (0.074, -0.1, 0.05), (0.062, -0.18, 0.03), (0.054, -0.262, 0.014), (0.034, -0.302, -0.004), (0.03, -0.12, 0.066), (0.028, -0.2, 0.05), (0.024, -0.28, 0.026)), (GREY, GREY2, DARK), "head", merge=3)
    R("bridge", both((0.03, -0.05, 0.095), (0.036, -0.12, 0.072), (0.026, -0.21, 0.058), (0.012, -0.25, 0.048)) + at((0, -0.04, 0.112), (0, -0.13, 0.09), (0, -0.215, 0.068)) + both((0.03, -0.1, 0.05)), (GREY2, GREY), "head", merge=2)
    # nostrils: two dark splits on the end of it
    for s in (1, -1):
        R(f"nostril{s}", [O + np.array((x * s, y, z)) for x, y, z in ((0.02, -0.288, 0.012), (0.045, -0.279, 0.012), (0.04, -0.292, -0.006), (0.022, -0.3, 0.0), (0.03, -0.26, 0.012), (0.032, -0.27, 0.0205))], (SOCKET,), "head", merge=1, wild=0.0)
    # the brows: heavy, falling to the bridge, each drawn back into a horn; the cheeks' blocks behind the mouth
    R("brow", [O + np.array(p) for p in ((0.022, -0.165, 0.052), (0.03, -0.17, 0.078), (0.07, -0.142, 0.078), (0.118, -0.082, 0.082), (0.112, -0.09, 0.108), (0.06, -0.115, 0.116), (0.13, -0.01, 0.112), (0.1, 0.0, 0.13), (0.15, 0.062, 0.168), (0.122, -0.02, 0.078))], (GREY2, GREY), "head", merge=3, mirror=True)
    R("cheek", [O + np.array(p) for p in ((0.105, 0.05, -0.095), (0.1, -0.05, -0.085), (0.142, 0.035, -0.075), (0.14, -0.035, -0.06), (0.15, 0.02, 0.012), (0.142, -0.045, 0.008), (0.11, 0.06, 0.03), (0.1, -0.06, 0.022), (0.128, 0.075, -0.04))], (GREY, DARK, GREY2), "head", merge=3, mirror=True)
    R("cheekbone", [O + np.array(p) for p in ((0.1, -0.055, 0.02), (0.128, -0.06, 0.012), (0.12, -0.075, -0.03), (0.098, -0.16, -0.018), (0.1, -0.15, -0.045), (0.085, -0.17, 0.008), (0.08, -0.1, 0.02))], (GREY2, GREY), "head", merge=2, mirror=True)
    # the jaw: broad, its chin in two blunt points
    R("jaw", both((0.112, 0.03, -0.072), (0.11, -0.08, -0.082), (0.1, -0.18, -0.088), (0.078, -0.262, -0.088), (0.03, -0.302, -0.09), (0.1, 0.02, -0.125), (0.092, -0.09, -0.148), (0.078, -0.19, -0.162), (0.056, -0.27, -0.16)), (GREY, DARK, BROWN2), "jaw", merge=3)
    R("chin", [O + np.array(p) for p in ((0.012, -0.29, -0.1), (0.07, -0.262, -0.1), (0.064, -0.2, -0.14), (0.012, -0.23, -0.15), (0.03, -0.316, -0.125), (0.062, -0.28, -0.13), (0.044, -0.284, -0.192))], (BROWN2, GREY), "jaw", merge=2, mirror=True)
    k.add("gum", hull(both((0.094, 0.0, -0.045), (0.1, 0.0, -0.09), (0.08, -0.16, -0.045), (0.088, -0.17, -0.092), (0.06, -0.262, -0.045), (0.062, -0.262, -0.092), (0.026, -0.288, -0.045), (0.026, -0.29, -0.092))), GUM, "head", fuse=False, surface="skin")
    # its teeth: crooked, some above and some below, closing between one another round the whole jaw
    rail = spline([(0.108, -0.05, 0), (0.1, -0.15, 0), (0.082, -0.24, 0), (0.044, -0.297, 0), (0.0, -0.308, 0)], n=41)
    for i, (u, L, w) in enumerate(((0.05, 0.036, 0.0125), (0.22, 0.044, 0.0155), (0.39, 0.05, 0.017), (0.56, 0.044, 0.015), (0.72, 0.058, 0.0175), (0.86, 0.038, 0.0135), (0.965, 0.028, 0.0105))):
        for up in (0, 1):
            j = min(int((u + 0.085 * up) * 40), 40); p = rail[j]; tn = rail[min(j + 1, 40)] - rail[max(j - 1, 0)]; tn = unit(*tn); o = np.array([-tn[1], tn[0], 0]); o = o if o @ p > 0 or o[1] < 0 else -o
            z0, dz = (-0.047, -1) if not up else (-0.092, 1); l = L * (1 if not up else 0.92); b = O + p * (1, 1, 0) + (0, 0, z0) + o * 0.003
            V = [b + tn * w * a + o * w * 0.7 * c - (0, 0, dz * 0.012) for a, c in ((-1, -0.7), (1, -0.7), (-0.8, 0.9), (0.8, 0.9), (0, 1.15))] + [b + tn * w * 0.55 * a + o * w * 0.75 + (0, 0, dz * l * 0.45) for a in (-1, 1)] + [b + o * w * 0.5 + tn * w * 0.15 + (0, 0, dz * l)]
            if up and u > 0.85:
                continue
            R(f"tooth{i}{up}", V, (TOOTH, TOOTH2, TOOTH), "jaw" if up else "head", merge=1, wild=0.06, mirror=True)
    # the sockets, fused, for the eyes to lie on
    k.add("socket", ell(O + (0.066, -0.084, 0.032), (0.05, 0.068, 0.054), rot=(0, 0, 20)), SOCKET, "head", mirror=True)
    # the crown: a fan of great crystals from the brow back, leaning away behind it
    for i, (x, y, z, dx, dy, dz, L, w) in enumerate(((0.0, 0.0, 0.1, 0.03, 0.42, 1, 0.215, 0.036), (0.05, 0.015, 0.098, 0.42, 0.45, 1, 0.215, 0.036), (-0.05, 0.015, 0.098, -0.36, 0.45, 1, 0.19, 0.033), (0.088, 0.04, 0.08, 0.95, 0.55, 0.95, 0.205, 0.032), (-0.088, 0.04, 0.08, -0.85, 0.55, 1, 0.17, 0.029),
                                                 (0.108, 0.055, 0.045, 1.2, 0.75, 0.5, 0.165, 0.027), (-0.108, 0.055, 0.045, -1.2, 0.75, 0.5, 0.14, 0.025), (0.115, 0.065, 0.0, 1.2, 0.8, 0.02, 0.11, 0.021), (-0.115, 0.065, 0.0, -1.2, 0.8, 0.02, 0.1, 0.02),
                                                 (0.026, -0.052, 0.1, 0.12, 0.0, 1, 0.105, 0.0225), (-0.03, -0.045, 0.1, -0.22, 0.05, 1, 0.095, 0.021), (0.064, -0.03, 0.1, 0.5, 0.1, 1, 0.09, 0.02), (0.0, -0.075, 0.095, -0.03, -0.2, 1, 0.062, 0.0165), (-0.068, -0.02, 0.1, -0.55, 0.15, 1, 0.08, 0.018),
                                                 (0.03, 0.07, 0.085, 0.2, 1, 0.75, 0.19, 0.031), (-0.035, 0.07, 0.085, -0.25, 1, 0.7, 0.175, 0.029), (0.0, 0.085, 0.05, 0.0, 1, 0.25, 0.14, 0.025))):
        R(f"crown{i}", crystal(O + (x, y, z), (dx, dy, dz), L, w, seed=5000 + i), (ICE, ICE, ICE2, ICE3), "head", merge=1, wild=0.03, glow=LIGHT)


def look(u, v):
    c = g.ramp(np.clip(np.hypot(u / 0.95, (v + 0.05) / 0.85), 0, 1), [(0, "#FFFFFF"), (0.55, "#F2FCFF"), (1, "#9FD6EA")])
    return c


def ironwyrm(src, out):
    k = Kit(src, coat="shell")
    R = Rocks(k)
    add_chain(R); add_coil(R); add_head(k, R)
    grown = R.b.grow(O, BIG)                                                  # a head this small on so long a neck is lost at the game's size
    R.b.build(voxel=0.006, smooth=3, band=0.006, wband=0.03)
    c = grown(O + (0.066, -0.084, 0.036))
    d = unit(0.6, -0.79, 0.2); p, _ = on_ell(c, np.array((0.054, 0.066, 0.054)) * BIG, d)
    E = [(steady(k, p * (s, 1, 1), d * (s, 1, 1), reach=0.002), d * (s, 1, 1)) for s in (1, -1)]
    A = [(-1.05, -0.7), (-0.5, 0.05), (0.1, 0.5), (0.8, 0.95), (1.08, 0.8), (0.9, 0.0), (0.4, -0.65), (-0.3, -0.95)]
    def lay(st):
        lay_eyes(k, st, E, (0.04, 0.031), A, look, SOCKET, "#0E0F12" if st in ("Open", "Fierce") else "#BFE3F0", rimwide=1.1, shut=1.0, line=0.2, rings=20, segs=60)
        if st == "Open":                                                       # it burns: a glass over the open eye gives its own light
            for s, (q, n) in zip((1, -1), E):
                g.lens(R.b, q, n, s, (0.036, 0.026), "#F4FDFF")
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    ironwyrm(*args())
