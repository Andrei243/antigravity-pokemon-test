# Typhonarch (No. 2130 of our own, grown from Gyarados; the male) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/typhonarch.py -- <the export's Typhonarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2130-Typhonarch.jpg): Gyarados drawn out into a dragon of the storm:
# its blue sunk to the teal of deep water, its cream belly to sea-foam in chevrons, the gaping head grown lean and
# horned. Where the body rears up it has put out two forelegs with clawed hands; the three-pointed crest has become a
# great pair of fans, half as long as the neck, that open behind the head; ragged fins run the whole length of its back
# to a tail like a plume of kelp, and its barbels are two long pale whiskers that float as if under water.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

e = sibling("ekans")
lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

BACK, NAVY, TEAL, LIGHT = "#255B75", "#213F63", "#2E7084", "#3B8793"
FOAM, FOAM2, FOAM3, LINE = "#7CC6BA", "#CDEEE7", "#4F9F9B", "#33777F"
FINS = ("#24466A", "#3C8890", "#66BAAC", "#B4E2D8")
RIB, GOLD, WHISKER, CLAW = "#22496B", "#C2A65A", "#BFE2E6", "#BFD8CE"
MAW, TOOTH, INK = "#544A66", "#F4F7F2", "#121A26"

# the line from the root of the tail's plume round the coil and up the neck, near the export's joints
LINEP = [(0.375, 0.45, 0.53), (0.42, 0.465, 0.38), (0.385, 0.465, 0.22), (0.24, 0.43, 0.105), (0.02, 0.35, 0.1), (-0.255, 0.215, 0.1), (-0.305, -0.055, 0.098),
         (-0.17, -0.265, 0.1), (0.075, -0.285, 0.112), (0.215, -0.15, 0.205), (0.18, -0.055, 0.36), (0.105, -0.025, 0.52), (0.04, -0.005, 0.66), (0.004, -0.02, 0.78), (0.0, -0.075, 0.875)]
RADS = [0.017, 0.03, 0.045, 0.062, 0.078, 0.089, 0.094, 0.096, 0.097, 0.097, 0.099, 0.098, 0.087, 0.076, 0.072]
BONES = ["tailFin", "tailFin", "tail", "tail", "body", "seg1", "seg1", "seg2", "seg3", "seg3", "seg4", "seg4", "seg5", "seg6"]


# ---- fins -----------------------------------------------------------------------------------------------------------------
def fin(k, name, bone, rays, cut=0.32, tones=FINS, thick=0.011, rib=0.0085, tips=(), mirror=False, n=6):
    """A fin: rays, each a line from its root to its spike, and the web hung between them, bitten back from spike to
    spike, in four tones from its root to its edge; tips: the rays whose ends are gold."""
    R = [spline(r, n=17) for r in rays]; m = len(R)
    def at(u, v):
        x = np.clip(v, 0, 1) * (m - 1); i = np.minimum(x.astype(int), m - 2); g = x - i
        q = np.clip(u * (0.94 - cut * np.sin(np.pi * g) ** 0.8), 0, 1) * 16
        A = np.stack([np.stack([np.interp(q, np.arange(17), r[:, c]) for c in range(3)], -1) for r in R])
        a = np.take_along_axis(A, i[None, ..., None], 0)[0]; b = np.take_along_axis(A, i[None, ..., None] + 1, 0)[0]
        return a + (b - a) * g[..., None]
    nv = n * (m - 1) + 1
    U = (0.0, 0.34, 0.6, 0.82, 1.0)
    for c in range(4):
        V, F = outward(sheet(lambda u, v: at(U[c] + (U[c + 1] - U[c]) * u, 0.002 + 0.996 * v), 3, nv, thick * (1 - 0.1 * c)))
        V, ends = list(V), 2 * (nv - 1)                              # points of their own for the bands' ends, so the light runs on
        for i in range(len(F) - ends, len(F)):
            V += [V[g] for g in F[i]]; F[i] = list(range(len(V) - 4, len(V)))
        k.add(f"{name}web{c}", (np.array(V), F), tones[c], bone, fuse=False, mirror=mirror, surface="skin")
    for j, r in enumerate(R):
        gold = j in tips
        w = np.interp(np.linspace(0, 1, 9), [0, 0.7, 1], [rib, rib * 0.8, 0.0016])
        P = r[::2]
        if gold:
            k.add(f"{name}tip{j}", outward(tube(P[6:], w[6:], seg=6, per=2)), GOLD, bone, fuse=False, mirror=mirror, surface="shell")
            P, w = P[:7], w[:7]
        k.add(f"{name}rib{j}", outward(tube(P, w, seg=6, per=1)), RIB, bone, fuse=False, mirror=mirror, surface="skin")


def add_back_fins(k, line):
    """The ragged fins of the back, in lengths, each leaning toward the tail."""
    def ray(s, h, lean=0.75):
        c, t, r = line.at(s); i = int(np.argmin(np.abs(line.S - s))); up = -line.bel[i]
        up = unit(*(up + (0.62 * smoothstep(0.2, 0.36, c[2]), 0, 0)))                       # up the neck turned to its right, or it is an edge from behind
        a = c + up * r * 0.8
        return [a, a + up * (h * 0.5 + r * 0.2) - t * h * lean * 0.32, a + up * (h + r * 0.2) - t * h * lean]
    for n, (bone, a, b, m, h, tips) in enumerate((("tail", 2.0, 3.55, 5, 0.075, ()), ("body", 3.9, 5.1, 5, 0.095, (1,)), ("seg1", 5.35, 6.6, 5, 0.105, ()), ("seg2", 6.9, 8.0, 5, 0.105, (1, 3)),
                                                  ("seg4", 9.9, 10.9, 4, 0.1, ()), ("seg5", 11.2, 12.2, 5, 0.125, (3,)))):
        S = np.linspace(a, b, m)
        H = h * (0.72 + 0.4 * np.sin(np.pi * (np.arange(m) + 0.7) / m)) * np.array([1, 1.12, 0.9, 1.1, 0.85])[:m]
        fin(k, f"back{n}", bone, [ray(s, x) for s, x in zip(S, H)], cut=0.34, tips=tips)
    # under the tail a lower one
    def low(s, h):
        c, t, r = line.at(s); o = unit(0.75, 0.6, -0.35)
        return [c + o * r * 0.7, c + o * (r + h * 0.5) - t * h * 0.25, c + o * (r + h) - t * h * 0.7]
    fin(k, "keel", "tailFin", [low(s, h) for s, h in ((0.75, 0.05), (1.2, 0.075), (1.7, 0.09), (2.2, 0.08))], cut=0.3)
    # a broad one on each flank where the neck leaves the coil
    c, t, r = line.at(9.35)                                                            # (seg3, where it begins to rise)
    for s, o in ((1, unit(0.8, 0.45, 0.1)), (-1, unit(-0.62, -0.6, 0.12))):
        a = c + o * r * 0.75
        fin(k, f"flank{s}", "seg3", [[a - t * 0.02 + (0, 0, z), a + o * L * 0.5 + (0, 0, z + q * 0.45), a + o * L + (0, 0.03, z + q)] for z, q, L in ((0.03, 0.045, 0.15), (0.0, -0.005, 0.175), (-0.03, -0.05, 0.14))], cut=0.3)


def add_plume(k, line):
    """The tail: a leaf of kelp, its spine curling at the top, turned broad to both cameras."""
    o, up, x = np.array(LINEP[0]), np.array([0, 0, 1.0]), unit(0.85, 0.52, 0)
    P = lambda a, b, d=0.0: o + x * a + up * b + unit(0.52, -0.85, 0) * d
    fin(k, "plumeL", "tailFin", [[P(-0.004, -0.04), P(-0.085, 0.03, 0.01), P(-0.15, 0.035, 0.0)], [P(-0.004, -0.015), P(-0.1, 0.095, 0.015), P(-0.175, 0.145, 0.0)], [P(-0.004, 0.0), P(-0.09, 0.17, 0.015), P(-0.145, 0.265, 0.0)],
                                 [P(-0.004, 0.015), P(-0.06, 0.2, 0.01), P(-0.075, 0.33, 0.0)], [P(0, 0.03), P(0.0, 0.2, 0.0), P(0.045, 0.35, 0.0), P(0.105, 0.41, 0.0), P(0.12, 0.475, 0)]], cut=0.24, thick=0.013, rib=0.011)
    fin(k, "plumeR", "tailFin", [[P(0, 0.03), P(0.0, 0.2, 0.0), P(0.045, 0.35, 0.0), P(0.105, 0.41, 0.0), P(0.12, 0.475, 0)], [P(0.004, 0.01), P(0.05, 0.17, -0.012), P(0.115, 0.255, 0.0), P(0.165, 0.275, 0.0)],
                                 [P(0.004, -0.01), P(0.065, 0.1, -0.012), P(0.13, 0.15, 0.0), P(0.17, 0.145, 0)], [P(0.004, -0.04), P(0.06, 0.025, -0.01), P(0.13, 0.035, 0.0)]], cut=0.26, thick=0.013, rib=0.011)


# ---- the head -------------------------------------------------------------------------------------------------------------
HC = np.array([0, -0.125, 0.93])


def spike(k, name, p, d, L, r, colour, bone="head", bend=(0, 0, 0), mirror=True, f=0.75):
    p, d, b = np.array(p, float), unit(*d), np.array(bend, float)
    k.add(name, lick([p - d * r, p + d * L * 0.4, p + d * L * 0.75 + b * 0.4, p + d * L + b], [r, r * 0.95, r * 0.55, 0.002], np.cross(d, (0.3, 1, 0.2)), f), colour, bone, fuse=False, mirror=mirror, surface="shell")


def add_head(k):
    def wedge(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.2 * t; V[:, 2] *= 1 - 0.15 * t
        return V
    k.add("skull", ell(HC, (0.1, 0.115, 0.078), rot=(-4, 0, 0), deform=wedge), TEAL, "head")
    k.add("nape", tube([LINEP[-2], LINEP[-1], HC + (0, 0.04, -0.01)], [0.074, 0.076, 0.072]), BACK, "head")
    k.add("snout", tube([HC + p for p in ((0, -0.05, 0.004), (0, -0.13, -0.008), (0, -0.19, -0.014))], [0.076, 0.057, 0.0445]), TEAL, "head")
    k.add("cheek", ell(HC + (0.062, -0.01, -0.036), (0.045, 0.075, 0.046)), TEAL, "head", mirror=True)
    k.add("nostril", ell(HC + (0.024, -0.208, 0.016), (0.0205, 0.024, 0.0195)), TEAL, "head", mirror=True)
    k.add("jaw", tube([HC + p for p in ((0, -0.015, -0.07), (0, -0.09, -0.108), (0, -0.168, -0.127))], [0.06, 0.044, 0.031]), TEAL, "jaw")
    # the open mouth: a dark mass set back between the jaws, a tongue in it
    k.add("maw", ell(HC + (0, -0.092, -0.066), (0.046, 0.082, 0.034), rot=(13, 0, 0)), MAW, "head", fuse=False, surface="skin")
    k.add("tongue", ell(HC + (0, -0.12, -0.086), (0.022, 0.055, 0.0095), rot=(14, 0, 0)), "#8D6A83", "jaw", fuse=False, surface="skin")
    k.paint(lambda P: 0.8 * inside(np.abs(P[:, 0]) - 0.03, 0.012) * (P[:, 1] < HC[1] - 0.02), FOAM3, on=["jaw"])
    # teeth: few and bold, the fangs before
    for s in (1, -1):
        for i, (y, x, L) in enumerate(((-0.212, 0.025, 0.042), (-0.176, 0.039, 0.026), (-0.142, 0.047, 0.03), (-0.106, 0.054, 0.024))):
            a = HC + (x * s, y, -0.043 - 0.05 * (y + 0.2))
            k.add(f"tooth{i}{s}", outward(tube([a + (0, 0, 0.012), a - (0, 0, L * 0.25), a + (0, 0.005, -L)], [0.0125, 0.0085, 0.0008], seg=8, per=2)), TOOTH, "head", fuse=False, surface="shell")
        for i, (y, x, z, L) in enumerate(((-0.183, 0.018, -0.107, 0.036), (-0.147, 0.029, -0.093, 0.026), (-0.108, 0.037, -0.081, 0.022))):
            a = HC + (x * s, y, z)
            k.add(f"lowtooth{i}{s}", outward(tube([a - (0, 0, 0.012), a + (0, 0, L * 0.25), a + (0, 0.004, L)], [0.0115, 0.0078, 0.0008], seg=8, per=2)), TOOTH, "jaw", fuse=False, surface="shell")
    # brows: a heavy plate over each eye, its hinder edge drawn out in two points
    B = [HC + p for p in ((0.022, -0.142, 0.036), (0.05, -0.125, 0.057), (0.083, -0.075, 0.074), (0.115, -0.005, 0.098), (0.13, 0.045, 0.128))]
    k.add("brow", lick(B, [0.013, 0.0205, 0.0215, 0.014, 0.002], (0.3, -0.4, 1), 0.75), LIGHT, "head", fuse=False, mirror=True, surface="shell")
    for i, (p, d, L, r, c) in enumerate((((0.088, -0.004, 0.036), (0.7, 0.85, 0.3), 0.095, 0.0195, LIGHT), ((0.088, -0.02, -0.012), (0.8, 0.8, -0.12), 0.1, 0.022, TEAL), ((0.08, -0.02, -0.052), (0.7, 0.75, -0.45), 0.09, 0.021, TEAL),
                                         ((0.05, -0.05, 0.075), (0.2, 0.75, 0.7), 0.1, 0.02, TEAL), ((0.018, -0.095, 0.068), (0.05, 0.45, 1), 0.075, 0.016, LIGHT), ((0.026, -0.03, 0.082), (0.1, 0.35, 1), 0.095, 0.02, TEAL))):
        spike(k, f"spine{i}", HC + p, d, L, r, c, bend=(0, 0.004, 0.012))
    # barbs under the chin
    for i, (p, d, L) in enumerate((((0.016, -0.165, -0.142), (0.15, 0.1, -1), 0.06), ((0.03, -0.11, -0.138), (0.3, 0.35, -1), 0.062), ((0.045, -0.055, -0.115), (0.45, 0.6, -0.8), 0.06))):
        spike(k, f"barb{i}", HC + p, d, L, 0.0165, TEAL, bone="jaw", bend=(0, 0.012, 0))
    # two slender horns at the front of the crest, gold at their points
    H = [HC + p for p in ((0.036, -0.055, 0.066), (0.05, -0.06, 0.12), (0.058, -0.085, 0.165), (0.055, -0.115, 0.2))]
    k.add("horn", outward(tube(H[:3], [0.0175, 0.0135, 0.0095], seg=10)), TEAL, "head", fuse=False, mirror=True, surface="shell")
    k.add("horntip", outward(tube([H[2] * 1.0, (H[2] + H[3]) / 2 + (0.002, 0.002, 0.0), H[3]], [0.0098, 0.0065, 0.0015], seg=10)), GOLD, "head", fuse=False, mirror=True, surface="shell")
    # the whiskers, from the lip, out and back on a slow current
    W = [HC + p for p in ((0.036, -0.19, -0.01), (0.088, -0.208, -0.004), (0.155, -0.192, -0.02), (0.238, -0.143, -0.105), (0.315, -0.1, -0.188), (0.385, -0.06, -0.165), (0.42, -0.045, -0.075), (0.468, -0.04, -0.035), (0.505, -0.05, -0.07), (0.508, -0.055, -0.105))]
    k.add("whisker", outward(tube(W, [0.0175, 0.0185, 0.0185, 0.018, 0.0175, 0.017, 0.016, 0.014, 0.011, 0.003], seg=8, per=4)), WHISKER, "head", fuse=False, mirror=True, surface="skin")


def add_crest(k):
    """The crest: a pair of great fans, back to back from the crown to the nape, each opened outward."""
    out_ = unit(0.62, 0.78, 0)                                                            # the way its plane runs back
    up = np.array([0, 0, 1.0])
    R = []
    for a, L, (x, y, z) in ((-14, 0.24, (0.026, -0.03, 0.06)), (6, 0.325, (0.032, -0.012, 0.064)), (24, 0.385, (0.036, 0.008, 0.062)), (42, 0.42, (0.04, 0.028, 0.055)), (60, 0.42, (0.044, 0.046, 0.04)),
                            (79, 0.385, (0.046, 0.06, 0.02)), (99, 0.33, (0.047, 0.066, -0.005)), (121, 0.25, (0.045, 0.066, -0.035))):
        q = math.radians(a); d = up * math.cos(q) + out_ * math.sin(q); n = np.array([out_[1], -out_[0], 0])
        b = HC + (x, y, z); g = up * -math.sin(q) + out_ * math.cos(q)
        R.append([b - d * 0.02, b + d * L * 0.35 + n * 0.018 - g * L * 0.02, b + d * L * 0.7 + n * 0.022, b + d * L + g * L * 0.07])
    fin(k, "crest", "head", R, cut=0.24, thick=0.013, rib=0.0125, mirror=True, n=6, tips=())
    # and a lesser one behind each cheek, paler, its points gold
    R = []
    for dx, dy, dz, L, (y, z) in ((0.62, 0.75, 0.62, 0.17, (0.0, 0.012)), (0.75, 0.8, 0.2, 0.185, (0.004, -0.006)), (0.78, 0.8, -0.18, 0.165, (0.004, -0.024)), (0.7, 0.7, -0.55, 0.13, (0.0, -0.042))):
        d = unit(dx, dy, dz); b = HC + (0.074, y, z)
        R.append([b, b + d * L * 0.5 + (0.006, -0.006, 0), b + d * L])
    fin(k, "cheekfin", "head", R, cut=0.3, tones=("#3C8890", "#66BAAC", "#97D3C7", "#CDEEE4"), rib=0.0095, mirror=True, tips=(0, 1, 2, 3))


# ---- the forelegs ----------------------------------------------------------------------------------------------------------
def add_arms(k):
    for s, bone in ((1, "armR"), (-1, "armL")):
        c = np.array([0.108, 0, 0]); m = np.array([s, 1, 1.0])
        P = lambda *p: c + np.array(p) * m
        g = 0.05 * (s > 0)                                                             # the neck leans to +X lower down: that arm is held clear of it
        S, E, W = P(0.082, -0.045, 0.55), P(0.18 + g, -0.005, 0.456 + g * 0.3), P(0.172 + g * 1.3, -0.125 - g * 0.6, 0.388 + g * 0.5)
        k.add(f"shoulder{bone}", ell(S, (0.057, 0.062, 0.072), rot=(0, 28 * s, 0)), BACK, bone)
        k.add(f"upper{bone}", tube([S, (S + E) / 2 + P(0.01, -0.01, 0) - c, E], [0.053, 0.048, 0.039]), BACK, bone)
        k.add(f"fore{bone}", tube([E, (E + W) / 2 + (0.006 * s, 0.0, -0.012), W], [0.041, 0.044, 0.032]), BACK, bone)
        H = W + (0, -0.036, -0.014)
        k.add(f"hand{bone}", ell(H, (0.046, 0.046, 0.032), rot=(18, 0, 0)), TEAL, bone)
        for i, (a, L) in enumerate(((-38, 0.07), (-8, 0.082), (22, 0.076))):
            q = math.radians(a * s if s > 0 else a * s); d = unit(math.sin(q), -math.cos(q), -0.42)
            b = H + d * 0.028; t = b + d * L * 0.6 - (0, 0, 0.004)
            k.add(f"finger{bone}{i}", tube([b, t], [0.0205, 0.0185]), TEAL, bone)
            k.add(f"claw{bone}{i}", outward(tube([t + d * 0.006, t + d * 0.03 - (0, 0, 0.004), t + d * 0.056 - (0, 0, 0.03)], [0.0145, 0.01, 0.0015], seg=8, per=3)), CLAW, bone, fuse=False, surface="shell")
        d = unit(-0.75 * s, -0.55, -0.6); b = H + d * 0.026
        k.add(f"thumb{bone}", tube([b, b + d * 0.032], [0.019, 0.017]), TEAL, bone)
        k.add(f"thumbclaw{bone}", outward(tube([b + d * 0.038, b + d * 0.058, b + d * 0.08 - (0, 0, 0.012)], [0.014, 0.0095, 0.0015], seg=8, per=3)), CLAW, bone, fuse=False, surface="shell")
        # a fin off the elbow
        fin(k, f"elbow{bone}", bone, [[E + (0, 0.02, z), E + np.array([0.1 * s, 0.3, 0.0]) * L * 1.5 + (0, 0, z + g * 0.5), E + np.array([0.26 * s, 0.9, 0]) * L + (0, 0, z + g)] for z, g, L in ((0.03, 0.06, 0.13), (0.004, 0.005, 0.15), (-0.024, -0.05, 0.115))], cut=0.28, rib=0.0075)


# ---- its paint --------------------------------------------------------------------------------------------------------------
def paint_body(k, line):
    side = np.cross(line.T, line.bel)
    segs = [f"seg{i}" for i in range(len(BONES))] + ["nape"]
    def of(P):
        j, s, d = line.place(P)
        q = P - line.C[j]
        return j, s, d, (q * side[j]).sum(1)
    th = lambda j: 0.36 - 0.3 * smoothstep(0.16, 0.4, line.C[j, 2])
    span = lambda j: (line.S[j] > 2.6) * (line.S[j] < 13.75)
    # the back: darker along its ridge, and laid with great scales
    k.paint(lambda P: (lambda q: 0.75 * smoothstep(-0.35, -0.85, q[2]))(of(P)), NAVY, on=segs)
    def scales(P):
        j, s, d, l = of(P)
        r = np.interp(line.S[j], np.arange(len(line.R)), line.R); a = np.arctan2(l, -(d * r)) * 1.75
        row = s / 0.078; i = np.floor(row); f = row - i
        u = a + 0.5 * (i % 2); u = u - np.floor(u) - 0.5
        return 0.6 * smoothstep(0.42, 0.95, np.hypot(u * 1.5, f)) * inside(d - th(j) + 0.12, 0.08) * (line.S[j] > 1.2) * (line.S[j] < 13.6)
    k.paint(scales, NAVY, on=segs)
    k.paint(lambda P: 0.75 * smoothstep(HC[1] - 0.02, HC[1] + 0.07, P[:, 1]) * smoothstep(-0.07, 0.0, P[:, 2] - HC[2]), NAVY, on=["skull", "nape"])
    # the belly: foam, palest up the breast, in plates whose edges are chevrons
    def belly(P):
        j, s, d, l = of(P)
        return inside(th(j) - d, 0.1) * span(j)
    k.paint(belly, FOAM, on=segs)
    k.paint(lambda P: 0.85 * belly(P) * smoothstep(0.34, 0.5, P[:, 2]) * smoothstep(0.76, 0.6, P[:, 2]), FOAM2, on=segs)
    k.paint(lambda P: 0.8 * belly(P) * smoothstep(0.26, 0.16, P[:, 2]), FOAM3, on=segs)
    def plates(P):
        j, s, d, l = of(P)
        f = ((s - 0.55 * np.abs(l)) / 0.068) % 1.0; g = np.minimum(f, 1 - f) * 0.068
        return belly(P) * inside(g - 0.0052, 0.0055)
    k.paint(plates, LINE, on=segs)


ALMOND = [(-1.0, -0.5), (-0.45, 0.02), (0.1, 0.38), (0.65, 0.72), (1.0, 0.8), (0.95, 0.05), (0.55, -0.55), (0.0, -0.85), (-0.6, -0.8)]


def eye(u, v):
    """Pale as ice, a slit in it."""
    c = np.tile(srgb("#F1F8F6"), (len(u), 1))
    c[np.hypot(u / 0.95, (v + 0.05) / 0.8) > 0.8] = srgb("#A9D3DC")
    c[np.hypot((u + 0.08) / 0.24, (v + 0.06) / 0.72) < 1] = srgb(INK)
    return c


def typhonarch(src, out):
    k = Kit(src, coat="scales")
    line = e.Line(LINEP, RADS, rise=(0.18, 0.4))
    line.tubes(k, BONES, BACK)
    add_head(k)
    add_arms(k)
    paint_body(k, line)
    add_back_fins(k, line)
    add_plume(k, line)
    add_crest(k)
    k.build(voxel=0.0105, smooth=4, band=0.006, wband=0.022)
    n = unit(0.68, -0.72, 0.16)
    p = HC + np.array([0.071, -0.088, 0.024])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0025), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0425, 0.0325), ALMOND, eye, TEAL, INK, rimwide=1.18, shut=1.0, line=0.2, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    typhonarch(*args())
