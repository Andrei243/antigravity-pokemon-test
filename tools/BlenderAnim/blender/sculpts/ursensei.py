# Ursensei (No. 2892 of our own, grown from Urshifu) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ursensei.py -- <the export's Ursensei.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2892-Ursensei.jpg) and its three views: Urshifu grown old and heavy, a
# grandmaster: a great dark bear in a pale gi, a black belt knotted twice, its forearms bound in cloth and its fists
# bare, a grey mane swept back to its shoulder blades, white brows over a hard stare, a grey beard to its breast with a
# bead in each moustache; and what a player must see first, the two scrolls of the towers roped across its back, one
# rising over its +X shoulder and one at its +X hip.
# The arms are a mesh of their own; the mane and the beard pass from the head's bone to the body's down their length.
# For others: scroll_case (a rolled scroll with its rods, swirls and ropes), bound (strips of cloth wound aslant
# round a limb), clenched (a fist).
# Joints: body (0, 0, 0.55), arm (0.17, 0, 0.682), head (0, -0.032, 0.77), leg (0.095, 0, 0.352).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, lathe, loop, cord, srgb, inside, smoothstep, unit, axes, frames, spline, outward, boxy, sibling, args

tj = sibling("throjutsu"); Bird, ramp, strap, girdle, sash, ragged, foot = tj.Bird, tj.ramp, tj.strap, tj.girdle, tj.sash, tj.ragged, tj.foot
tress = sibling("majesthound").tress
loft = sibling("gulpereel").loft
fang = sibling("devourmaw").fang
lick = sibling("kirinine").lick
reweigh = sibling("nimbolga").reweigh
so, ex = sibling("somnarna"), sibling("excavabbit")

FUR, FURDK, FURLT, FIST = "#3B3B3A", "#292929", "#5A5955", "#403F3C"
GI, GIDK, GILT, CREASE = "#CCC4B0", "#AAA28D", "#D8D1BF", "#978F79"
WRAP, WRAPDK, WRAPLT = "#C6BEA3", "#A59C80", "#D3CCB4"
BELT, BELTLT, ROPE, ROPELT = "#222224", "#333336", "#241F1C", "#3E3731"
PAPER, PAPERDK, PAPERLT, SCRIPT, ROD = "#8E8568", "#6E664E", "#A79E7F", "#3B372B", "#4C382B"
HAIR = [(0.0, "#6B6964"), (0.35, "#8A8780"), (1.0, "#A5A29A")]
GREY, BROW, NOSE, EYE, INK = "#85827B", "#CDCAC2", "#161617", "#E6DFC8", "#0E0E10"
CLAW = ("#1B1B1C", "#2C2B2B", "#4B4947")


def clenched(b, tag, bone, C, along, face, r, colour, light):
    """A fist: C its middle, along the way the forearm runs into it, its fingers rolled over toward face, the thumb across them."""
    f = unit(*along); n = np.array(face, float); n = unit(*(n - f * (n @ f))); w = np.cross(f, n) * (1 if tag == "R" else -1); C = np.array(C, float); M = np.stack([w, n, f], 1)
    V, F = ell((0, 0, 0), (r * 0.98, r * 0.72, r * 0.86), deform=boxy(2.5)); b.add(f"palm{tag}", outward((V @ M.T + C - n * r * 0.1, F)), colour, bone)
    for i in range(4):
        c = C + w * r * (0.72 - 0.48 * i); g = r * (0.27, 0.285, 0.28, 0.25)[i]
        b.add(f"roll{tag}{i}", outward(tube([c + f * r * 0.62 - n * r * 0.3, c + f * r * 0.96 + n * r * 0.24, c + f * r * 0.62 + n * r * 0.72, c + f * r * 0.05 + n * r * 0.74, c - f * r * 0.24 + n * r * 0.44], [g * 0.9, g * 1.06, g * 1.06, g, g * 0.8], seg=10, per=4)), light if i % 2 else colour, bone, fuse=False, surface="fur")
    b.add(f"thumb{tag}", outward(tube([C + w * r * 0.95 - f * r * 0.35, C + w * r * 0.86 + n * r * 0.62 - f * r * 0.22, C + w * r * 0.3 + n * r * 1.02 - f * r * 0.12, C - w * r * 0.12 + n * r * 1.0 - f * r * 0.1], [r * 0.27, r * 0.29, r * 0.27, r * 0.2], seg=10, per=4)), light, bone, fuse=False, surface="fur")


def bound(b, tag, bone, pts, radii, strips, seed=0, tones=(WRAPDK, WRAP, WRAPLT)):
    """Strips of cloth wound aslant round a limb: (where along it, how wide, how far it slants, which way), each over the last."""
    L = spline(pts, n=61); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A, B = axes(L[-1] - L[0]); R = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(radii)), radii); long = np.linalg.norm(L[-1] - L[0])
    for j, (t, w, sl, ph) in enumerate(strips):
        def at(u, v):
            a = 2 * math.pi * u + math.radians(ph); s = t + ((v - 0.5) * w + sl * np.cos(a - math.radians(ph) - 0.6)) / long; i = np.clip(s, 0, 1) * 60; i0 = np.minimum(i.astype(int), 59); g = (i - i0)[..., None]
            P = L[i0] * (1 - g) + L[i0 + 1] * g; r = np.interp(np.clip(s, 0, 1), np.linspace(0, 1, 61), R) + 0.0035 + 0.0045 * (u + 0.15 * v) + 0.0012 * j
            return P + (np.cos(a)[..., None] * A + np.sin(a)[..., None] * B) * r[..., None] + T[30] * ((s - np.clip(s, 0, 1)) * long)[..., None]
        V, F = outward(sheet(at, 31, 4, 0.007)); v = np.tile(np.linspace(0, 1, 4), 31 * 2); b.add(f"wrap{tag}{j}", (V, F), None, bone, tint=ramp(v + 0.12 * np.sin(np.repeat(np.tile(np.linspace(0, 1, 31), 2), 4) * 9 + j), [(0, tones[0]), (0.25, tones[1]), (0.8, tones[1]), (1.0, tones[2])]), fuse=False, surface="cloth")


def scroll_case(b, tag, p, q, r, bone, seed=0, ties=(0.3, 0.68)):
    """A rolled scroll from p to q: thick paper with a lip at each end, a dark rod through it, swirls drawn all round, a torn
    edge standing off it and two turns of rope."""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; e1, e2 = axes(d); g = np.random.RandomState(seed)
    def P(a, s, h):
        a, s, h = (np.asarray(x, float)[..., None] for x in (a, s, h)); return p + d * s + (e1 * np.cos(a) + e2 * np.sin(a)) * (r + h)
    V, F = lathe(p, d, [(0, -0.036), (r * 0.44, -0.036), (r * 0.5, -0.03), (r * 0.5, 0.0), (r * 0.98, 0.0), (r * 1.13, 0.006), (r * 1.13, 0.026), (r, 0.03), (r, L - 0.03), (r * 1.13, L - 0.026), (r * 1.13, L - 0.006), (r * 0.98, L), (r * 0.5, L), (r * 0.5, L + 0.03), (r * 0.44, L + 0.036), (0, L + 0.036)], seg=26)
    s = (V - p) @ d; h = np.linalg.norm(V - p - s[:, None] * d, axis=1); C = np.where(((s < -0.0005) | (s > L + 0.0005) | (h < r * 0.6))[:, None], srgb(ROD), np.where(((s < 0.028) | (s > L - 0.028))[:, None], srgb(PAPERLT), srgb(PAPER)))
    b.add(f"roll{tag}", (V, F), None, bone, tint=C, fuse=False, surface="cloth")
    for i, s_ in enumerate((0.036, L - 0.036)):
        a = np.linspace(0, 2 * math.pi, 26, endpoint=False); b.add(f"ring{tag}{i}", loop([P(x, s_, 0.0) for x in a], 0.0042, seg=6, per=1), SCRIPT, bone, fuse=False, surface="cloth")
    # the swirls: spirals of unlike size all round it, each with a tail
    n = 0; rows = max(int(round((L - 0.09) / 0.058)), 1)
    for i in range(rows):
        for j in range(4):
            s0 = 0.052 + (L - 0.104) * (i + 0.5) / rows + 0.012 * (j % 2) * (1 if i % 2 else -1); a0 = 2 * math.pi * (j + 0.5 * (i % 2)) / 4 + g.uniform(-0.12, 0.12); big = 0.029 * g.uniform(0.85, 1.12); h_ = 1 if (i + j) % 2 else -1
            t = np.linspace(0, 1, 15); th = h_ * (t * 1.55 * 2 * math.pi) + g.uniform(0, 6); rr = big * (0.12 + 0.88 * t); X, Y = rr * np.cos(th), rr * np.sin(th); X[-5:] += np.linspace(0, 1, 5) ** 1.5 * big * 0.9 * np.sign(X[-1])
            Q = np.array([P(a0 + x / r, np.clip(s0 + y, 0.04, L - 0.04), 0.0004) for x, y in zip(X, Y)]); b.add(f"swirl{tag}{n}", outward(tube(Q, 0.0046 * np.interp(t, [0, 0.2, 0.85, 1], [0.8, 1, 1, 0.35]), seg=4, per=1)), SCRIPT, bone, fuse=False, surface="cloth"); n += 1
    k = np.linspace(0, 1, 15); wob = 0.006 * np.array([0, 1, 0.2, 0.9, -0.3, 0.7, 1.2, 0, 0.8, -0.2, 1, 0.3, 1.1, 0.2, 0])
    def flap(u, v):
        return P(1.9 + 0.62 * v + np.interp(u, k, wob) * v * 8, 0.01 + (L - 0.02) * u, 0.006 + 0.012 * v ** 2)
    V, F = outward(sheet(flap, 29, 4, 0.006)); b.add(f"flap{tag}", (V, F), PAPERLT, bone, fuse=False, surface="cloth")
    for i, t in enumerate(ties):
        for j in (-1, 1):
            a = np.linspace(0, 2 * math.pi, 22, endpoint=False); b.add(f"tie{tag}{i}{j}", loop([P(x, L * t + 0.0085 * j + 0.012 * math.sin(x + i), 0.007) for x in a], 0.0092, seg=8, per=1), ROPE if j < 0 else ROPELT, bone, fuse=False, surface="cloth")


# ==== the body ==================================================================================================================
def add_body(b):
    row = lambda z, y, w, h: ((0, y, z), (1, 0, 0), (0, -1, 0), w, h)
    b.add("torso", loft([row(0.3, 0.004, 0.166, 0.15), row(0.37, 0.0, 0.18, 0.164), row(0.45, -0.006, 0.186, 0.17), row(0.55, -0.01, 0.188, 0.172), row(0.65, -0.004, 0.19, 0.156), row(0.73, 0.004, 0.172, 0.134), row(0.785, 0.012, 0.125, 0.105)], seg=34, per=5, n=2.3), GI, "body")
    b.add("yoke", ell((0.142, 0.004, 0.712), (0.09, 0.1, 0.078)), GI, "body", mirror=True)
    b.add("hump", ell((0, 0.055, 0.72), (0.15, 0.09, 0.09)), GI, "body")
    b.add("neck", tube([(0, -0.0, 0.74), (0, -0.03, 0.81), (0, -0.06, 0.86)], [0.108, 0.098, 0.088], seg=22), FUR, "head")
    # the trousers, full, gathered above the ankle
    b.add("thigh", tube([(0.092, 0.004, 0.31), (0.128, -0.012, 0.23), (0.15, -0.006, 0.165)], [0.104, 0.102, 0.09], seg=24), GI, "leg{s}", mirror=True)
    b.add("gather", loft([((0.157, 0.0, z), (1, 0, 0), (0, 1, 0), r, r) for z, r in ((0.075, 0.066), (0.082, 0.082), (0.1, 0.089), (0.135, 0.089), (0.17, 0.08))], seg=24, per=4, n=2.0), GI, "leg{s}", mirror=True)
    b.add("ankle", tube([(0.16, 0.0, 0.1), (0.163, -0.004, 0.072)], [0.058, 0.05], seg=18), WRAP, "leg{s}", mirror=True)
    tj.foot(b, (0.168, -0.014, 0.0), 0.062, 14, FIST, FURDK)
    for i in range(4):
        x = (-0.046, -0.012, 0.022, 0.052)[i]; a = math.radians(14 + x * 200); p = np.array((0.168 + 0.028 + x, -0.108 + 0.5 * max(x, 0) * 0.5, 0.032)); fang(b, f"toeclaw{i}", p, (math.sin(a), -math.cos(a), -0.1), 0.038, 0.0125, "leg{s}", (0, 0, -0.35), CLAW, mirror=True)
    # the dark breast in the gi's neck, greyer toward its point
    vee = lambda P: np.abs(P[:, 0] - 0.004) - np.interp(P[:, 2], [0.592, 0.70, 0.80, 0.85], [0.0, 0.062, 0.098, 0.12])
    b.paint(lambda P: inside(vee(P), 0.004) * inside(P[:, 1] + 0.02 - 0.0 * P[:, 0], 0.01), FUR, on=["torso", "neck", "yoke"])
    b.paint(lambda P: 0.8 * inside(vee(P) + 0.016, 0.006) * inside(P[:, 1] + 0.05, 0.01) * smoothstep(0.7, 0.64, P[:, 2]), GREY, on=["torso"])
    b.paint(lambda P: 0.6 * inside(np.abs(P[:, 2] - 0.132 - 0.008 * np.sin(P[:, 0] * 60 + P[:, 1] * 40)) - 0.005, 0.004), GIDK, on=["thigh", "gather"])
    b.paint(lambda P: 0.5 * inside(np.abs(P[:, 0]) - 0.045, 0.03) * inside(P[:, 2] - 0.29, 0.02), GIDK, on=["thigh", "torso"])


def add_gi(b, tree):
    # the skirt of the gi under the belt, its hem a little torn
    def skirt(u, v):
        q = 2 * math.pi * u; z = 0.418 - 0.182 * v; e = (np.abs(np.sin(q)) ** 2.3 + np.abs(np.cos(q)) ** 2.3) ** (1 / 2.3); f = 1 + 0.012 * np.sin(q * 9) * v
        return np.stack([np.sin(q) / e * (0.187 + 0.03 * v) * f, -0.002 + np.cos(q) / e * (0.171 + 0.024 * v) * f, z], -1)
    ragged(b, "skirt", skirt, 11, 0.1, [(0, GIDK), (0.18, GI), (0.85, GI), (1, GIDK)], "body", seed=4, nu=133, nv=7, thick=0.012)
    k = dict(per=6, trim=CREASE, cloth=GILT, lift=0.012, edge=0.07)
    strap(b, "lapelL", tree, [(0.05, 0.085, 0.815), (0.098, 0.03, 0.82), (0.105, -0.07, 0.775), (0.066, -0.16, 0.69), (0.012, -0.185, 0.6), (-0.045, -0.19, 0.51), (-0.075, -0.185, 0.445)], 0.052, **k)
    k["lift"] = 0.02
    strap(b, "lapelR", tree, [(-0.05, 0.085, 0.815), (-0.098, 0.03, 0.82), (-0.103, -0.07, 0.775), (-0.06, -0.16, 0.69), (0.004, -0.185, 0.592), (0.062, -0.19, 0.51), (0.095, -0.18, 0.445)], 0.052, **k)
    for s, nm, P in ((1, "a", [(0.105, -0.07, 0.775), (0.066, -0.16, 0.69), (0.022, -0.185, 0.612)]), (-1, "b", [(-0.103, -0.07, 0.775), (-0.06, -0.16, 0.69), (0.004, -0.185, 0.592), (0.062, -0.19, 0.51), (0.09, -0.18, 0.455)])):
        for i, o in enumerate((-0.009, 0.009)):
            L = []
            for q in spline([np.array(p) + (o * s, 0, o * 0.7) for p in P], n=17):
                h = tree.find_nearest(Vector(q)); L.append(np.array(h[0]) + np.array(h[1]) * (0.0125 if s > 0 else 0.0205))
            b.add(f"stitch{nm}{i}", outward(tube(L, [0.0018] * len(L), seg=5, per=1)), CREASE, "body", fuse=False, surface="cloth")
    sash(b, "panel", [(-0.03, -0.182, 0.42), (-0.034, -0.192, 0.33), (-0.036, -0.2, 0.225)], 0.066, CREASE, GILT, thick=0.012, edge=0.07, torn=0.06)
    # creases drawn in the cloth
    for i, (P, s) in enumerate((([(0.16, -0.12, 0.66), (0.13, -0.15, 0.6), (0.12, -0.16, 0.55)], 1), ([(-0.14, -0.13, 0.62), (-0.15, -0.12, 0.55)], 1), ([(0.15, -0.12, 0.5), (0.11, -0.16, 0.475), (0.07, -0.17, 0.468)], 1), ([(-0.17, -0.06, 0.5), (-0.13, -0.14, 0.475)], 1), ([(0.02, 0.16, 0.6), (0.03, 0.165, 0.52)], 1), ([(-0.13, 0.12, 0.6), (-0.1, 0.15, 0.5)], 1), ([(0.13, 0.13, 0.52), (0.08, 0.16, 0.48)], 1))):
        L = []
        for q in spline(P, n=11):
            h = tree.find_nearest(Vector(q)); L.append(np.array(h[0]) + np.array(h[1]) * 0.0004)
        b.add(f"crease{i}", outward(tube(L, 0.0027 * np.interp(np.linspace(0, 1, 11), [0, 0.4, 1], [0.3, 1, 0.3]), seg=5, per=1)), CREASE, "body", fuse=False, surface="cloth")
    # the black belt, two knots, its four ends
    girdle(b, "belt", tree, (0, -0.002), 0.432, 0.062, BELT, BELTLT, lift=0.02, edge=0.12)
    for i, (x, y, z, r) in enumerate(((-0.062, -0.205, 0.436, 1.0), (-0.048, -0.226, 0.43, 0.8))):
        b.add(f"knot{i}", outward(ell((x, y, z), (0.036 * r, 0.026, 0.034 * r), deform=boxy(2.6), rot=(0, 24 - 50 * i, 0), sub=3)), BELT if i else BELTLT, "body", fuse=False, surface="cloth")
    for i, (P, w) in enumerate((([(-0.076, -0.208, 0.425), (-0.094, -0.222, 0.34), (-0.1, -0.226, 0.26), (-0.094, -0.222, 0.195)], 0.044), ([(-0.045, -0.215, 0.42), (-0.022, -0.232, 0.33), (-0.004, -0.238, 0.23), (0.004, -0.232, 0.15)], 0.046))):
        sash(b, f"end{i}", P, w, BELT, BELTLT, thick=0.015, edge=0.1, torn=0.3)


def add_ropes(b, tree):
    def down(P, h=0.016, closed=False, n=None):
        L = spline(P, per=8, closed=closed); Q = []
        for q in L:
            t = tree.find_nearest(Vector(q)); Q.append(np.array(t[0]) + np.array(t[1]) * h)
        Q = np.array(Q)
        for _ in range(3):
            Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        return Q
    def lay(tag, Q, r=0.0125, turns=14):
        """One twisted rope: a tube of two strands, light and dark by turns."""
        n, m = 64, 8; L = spline(Q[::3], n=n); T, A, B = frames(L); a = np.linspace(0, 2 * math.pi, m, endpoint=False); ph = 2 * (a[None] + math.pi * turns * np.linspace(0, 1, n)[:, None]); g = r * (0.86 + 0.24 * np.cos(ph))[..., None]
        V, F = ex.solid(L[:, None] + A[:, None] * np.cos(a)[None, :, None] * g + B[:, None] * np.sin(a)[None, :, None] * g); C = ramp(0.5 + 0.5 * np.cos(ph.ravel()), [(0, "#15110F"), (0.5, ROPE), (1, "#4A423B")])
        b.add(f"rope{tag}", (V, F), None, "body", tint=np.vstack([C, C[:1], C[-1:]]), fuse=False, surface="cloth")
    lay("chest", down([(-0.112, 0.02, 0.83), (-0.116, -0.06, 0.8), (-0.072, -0.15, 0.7), (0.0, -0.19, 0.61), (0.08, -0.18, 0.53), (0.155, -0.12, 0.475), (0.195, -0.02, 0.42), (0.19, 0.07, 0.385)], 0.03), turns=17)
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); lay(f"arm{s}", down([np.array(p) * m for p in ((0.115, 0.03, 0.825), (0.128, -0.07, 0.785), (0.145, -0.13, 0.7), (0.165, -0.12, 0.6), (0.19, -0.02, 0.54), (0.17, 0.09, 0.58), (0.13, 0.135, 0.68), (0.115, 0.1, 0.79), (0.115, 0.03, 0.825))], 0.013), turns=20)
    b.add("ropeknot", outward(ell((-0.12, -0.075, 0.808), (0.022, 0.02, 0.025), sub=3)), ROPELT, "body", fuse=False, surface="cloth")


# ==== the head ====================================================================================================================
H, Q = np.array([0.0, -0.1, 0.893]), 0.112
W = lambda x, y, z: H + np.array([x, y, z]) * Q


def add_head(b):
    b.add("skull", ell(H, (Q, Q * 1.04, Q * 0.98)), FUR, "head")
    b.add("jowl", ell(W(0.42, -0.42, -0.42), (0.5 * Q, 0.55 * Q, 0.46 * Q)), GREY, "head", mirror=True)
    b.add("muzzle", tube([W(0, -0.7, -0.2), W(0, -1.08, -0.26), W(0, -1.3, -0.3)], [0.5 * Q, 0.4 * Q, 0.3 * Q], seg=20), GREY, "head")
    b.add("bridge", tube([W(0, -0.8, 0.22), W(0, -1.1, 0.06), W(0, -1.32, -0.06)], [0.2 * Q, 0.21 * Q, 0.19 * Q], seg=16), GREY, "head")
    b.add("chin", ell(W(0, -0.9, -0.66), (0.4 * Q, 0.38 * Q, 0.3 * Q)), GREY, "head")
    b.add("ridge", tube([W(0.1, -1.0, 0.2), W(0.42, -0.94, 0.36), W(0.74, -0.68, 0.42)], [0.16 * Q, 0.18 * Q, 0.14 * Q], seg=14), FUR, "head", mirror=True)
    b.add("ear", ell(W(0.74, 0.06, 0.84), (0.3 * Q, 0.17 * Q, 0.32 * Q), rot=(0, 16, 0)), FUR, "head", mirror=True)
    l = lambda P: (P - H) / Q
    # the mane's roots over crown and nape, down before the ears; the dark mask about the eyes
    b.paint(lambda P: inside(1.36 + 0.82 * l(P)[:, 1] - l(P)[:, 2] - 0.03 * np.cos(l(P)[:, 0] * 9), 0.05), HAIR[1][1], on=["skull"])
    b.paint(lambda P: inside(l(P)[:, 2] + 0.62 - 0.9 * np.clip(np.abs(l(P)[:, 0]) - 0.35, 0, 1), 0.04) * (l(P)[:, 1] < 0), GREY, on=["skull"])


def add_face(b, tree):
    b.add("nose", outward(ell(W(0, -1.55, -0.1), (0.235 * Q, 0.17 * Q, 0.165 * Q), deform=boxy(2.3), sub=3)), NOSE, "head", fuse=False, surface="skin")
    b.add("earhole", outward(ell(W(0.75, -0.08, 0.84), (0.17 * Q, 0.07 * Q, 0.19 * Q), rot=(0, 16, 0), sub=3)), FURDK, "head", fuse=False, mirror=True, surface="fur")
    # the mouth, a hard line under the moustache
    at = sibling("cerberhound").caster(tree, lambda u, v: (np.array([u, -0.6, v]), np.array([0, 1.0, 0])))
    b.add("mouth", so.cutout(at, so.stroke([(-0.3 * Q, H[2] - 0.66 * Q), (0, H[2] - 0.56 * Q), (0.3 * Q, H[2] - 0.66 * Q)], 0.085 * Q), 0.003, 0.006, 0.02), INK, "head", fuse=False, surface="skin")
    # the brows: three white tufts a side, down to the nose
    for i, (P, w) in enumerate((((( 0.1, -1.17, 0.2), (0.36, -1.13, 0.36), (0.64, -0.94, 0.5), (0.84, -0.74, 0.48)), (0.05, 0.135, 0.12, 0.0)), (((0.3, -1.15, 0.36), (0.56, -1.02, 0.55), (0.74, -0.86, 0.66)), (0.04, 0.11, 0.0)), (((0.5, -1.06, 0.4), (0.7, -0.92, 0.46), (0.84, -0.76, 0.36)), (0.05, 0.08, 0.0)))):
        L = [W(*p) for p in P]; V, F = lick(L, np.maximum(np.array(w) * Q, 0.0008), (0.3, -1, 0.1), 0.6); b.add(f"brow{i}", (V, F), None, "head", tint=ex.lit(V, F, ("#8E8B84", "#B5B2AA", "#CBC8C0")), fuse=False, mirror=True, surface="hair")


def add_hair(b):
    dark, mid = [(0, "#5E5C58"), (0.4, "#7C7973"), (1, "#96938B")], HAIR
    lite = [(0, "#77746E"), (0.4, "#98958D"), (1, "#B4B1A9")]
    # the mane: over the crown and back, an under layer to the shoulder blades and an upper one, wild at the ends
    for i, x in enumerate(np.linspace(-1, 1, 9)):
        P = [W(x * 0.62, -0.1, 0.86 - 0.22 * abs(x)), W(x * 1.0, 0.65, 0.88 - 0.4 * abs(x)), (x * 0.145, 0.095, 0.83 - 0.015 * abs(x)), (x * 0.155, 0.165, 0.72), (x * 0.16 + 0.01, 0.182 - 0.02 * abs(x), 0.60 + 0.035 * (i % 2))]
        tress(b, f"mane{i}", P, [0.02, 0.031, 0.036, 0.031, 0.0], [0.011, 0.015, 0.017, 0.013, 0.0], "head", stops=dark if i % 2 else mid, ridges=5, face=(x * 0.5, 1, 0.5), n=20, m=16, seed=i)
    for i, (x, y0, z0, e, w) in enumerate(((-0.4, -0.5, 0.86, (-0.115, 0.2, 0.66), 0.03), (0.35, -0.5, 0.88, (0.1, 0.2, 0.68), 0.03), (0.0, -0.56, 0.9, (0.02, 0.212, 0.62), 0.034), (-0.72, -0.35, 0.68, (-0.2, 0.15, 0.72), 0.026), (0.7, -0.35, 0.68, (0.175, 0.155, 0.7), 0.026), (-0.2, -0.52, 0.92, (-0.06, 0.215, 0.7), 0.028), (0.2, -0.5, 0.93, (0.075, 0.212, 0.64), 0.028))):
        e = np.array(e); P = [W(x * 0.8, y0, z0), W(x * 0.95, -0.15, 1.06 - 0.25 * abs(x)), W(x * 1.15, 0.72, 0.98 - 0.35 * abs(x)), e * 0.5 + np.array(W(x * 1.3, 1.2, 0.5)) * 0.5, e]
        tress(b, f"manetop{i}", P, [0.008, w * 0.8, w, w * 0.85, 0.0], [0.006, 0.013, 0.015, 0.012, 0.0], "head", stops=lite if i % 2 else mid, ridges=5, face=(x * 0.6, 0.5, 1), n=22, m=16, seed=i + 20)
    for i, (P, w) in enumerate((((W(-0.5, 0.3, 0.98), W(-0.95, 0.85, 0.95), W(-1.55, 1.2, 0.7), W(-1.95, 1.3, 0.75)), 0.019), ((W(-0.7, 0.5, 0.6), W(-1.35, 1.1, 0.35), W(-1.95, 1.3, 0.0), W(-2.35, 1.3, 0.05)), 0.021), ((W(0.05, -0.3, 1.02), W(-0.12, 0.1, 1.17), W(-0.35, 0.45, 1.2)), 0.013), ((W(0.3, -0.45, 0.98), W(0.3, -0.05, 1.13), W(0.2, 0.3, 1.18)), 0.011), ((W(0.6, 0.6, 0.65), W(1.2, 1.2, 0.35), W(1.6, 1.3, 0.05)), 0.018))):
        tress(b, f"wisp{i}", list(P), [w * 0.7, w, w * 0.7, 0.0] if len(P) == 4 else [w * 0.8, w, 0.0], [w * 0.4, w * 0.5, w * 0.35, 0.0] if len(P) == 4 else [w * 0.4, w * 0.5, 0.0], "head", stops=mid, ridges=3, face=(0.3, -0.6, 0.8), n=14, m=12, seed=i + 40)
    # the whiskers down its cheeks, the beard to its breast, a moustache with a bead at each end
    n = 0
    for s in (1, -1):
        for i, (P, w) in enumerate((((( 0.78, -0.3, 0.34), (0.95, -0.42, -0.2), (0.94, -0.5, -0.95), (0.84, -0.52, -1.55)), 0.022), (((0.74, -0.55, 0.05), (0.86, -0.68, -0.5), (0.78, -0.76, -1.3), (0.72, -0.72, -2.0)), 0.025), (((0.56, -0.75, -0.38), (0.66, -0.9, -0.95), (0.56, -0.95, -1.7), (0.44, -0.86, -2.3)), 0.027), (((0.3, -0.98, -0.72), (0.38, -1.1, -1.25), (0.32, -1.08, -1.95), (0.2, -0.95, -2.55)), 0.028), (((0.92, -0.1, 0.4), (1.06, -0.15, 0.0), (1.06, -0.2, -0.55), (1.12, -0.25, -0.95)), 0.018))):
            P = [np.array(W(p[0] * s, p[1], p[2])) for p in P]; tress(b, f"beard{n}", P, [w * 0.62, w, w * 0.92, 0.0], [w * 0.4, w * 0.62, w * 0.5, 0.0], "head", stops=(mid, lite, dark)[(i + (s > 0)) % 3], ridges=4, face=(0.45 * s, -1, 0.1), n=18, m=16, seed=n * 1.7); n += 1
    for i, (P, w) in enumerate((((W(0.0, -1.04, -0.78), W(0.05, -1.22, -1.35), W(0.02, -1.18, -2.1), W(0.06, -1.0, -2.8)), 0.032), ((W(-0.16, -1.02, -0.76), W(-0.2, -1.18, -1.3), W(-0.17, -1.14, -2.0), W(-0.06, -1.0, -2.6)), 0.026))):
        tress(b, f"beard{n + i}", list(P), [w * 0.6, w, w * 0.92, 0.0], [w * 0.4, w * 0.6, w * 0.5, 0.0], "head", stops=lite if i == 0 else mid, ridges=5, face=(0, -1, 0.1), n=26, m=24, seed=i + 9)
    for s in (1, -1):
        P = [np.array(W(*p)) for p in ((0.04 * s, -1.4, -0.36), (0.3 * s, -1.34, -0.5), (0.52 * s, -1.2, -0.86), (0.58 * s, -1.12, -1.3))]; tress(b, f"moustache{s}", P, [0.012, 0.019, 0.015, 0.0075], [0.009, 0.013, 0.011, 0.007], "head", stops=lite, ridges=3, face=(0.4 * s, -1, 0.3), n=20, m=16, seed=s + 3.0)
        p, d = P[-1], unit(0.05 * s, 0.1, -1); b.add(f"beadring{s}", outward(lathe(p - d * 0.004, d, [(0, 0), (0.0105, 0.001), (0.012, 0.006), (0.0105, 0.013), (0, 0.014)], seg=12)), "#2B2724", "head", fuse=False, surface="metal")
        tress(b, f"beardtail{s}", [p + d * 0.006, p + d * 0.025, p + d * 0.052], [0.008, 0.0125, 0.0], [0.007, 0.0095, 0.0], "head", stops=lite, ridges=3, n=12, m=12)


# ==== the arms =====================================================================================================================
ARM = {1: dict(E=(0.325, 0.006, 0.525), W=(0.35, -0.125, 0.6), C=(0.347, -0.166, 0.662), face=(-0.35, -0.8, 0.0)), -1: dict(E=(0.31, 0.022, 0.52), W=(0.342, -0.07, 0.392), C=(0.342, -0.098, 0.318), face=(-0.25, -0.9, 0.0))}


def add_arms(b):
    for s, J in ARM.items():
        m = np.array([s, 1, 1.0]); sd = "R" if s > 0 else "L"; bone = "arm" + sd; E, Wr, C = (np.array(J[q]) * m for q in "EWC"); S_ = np.array((0.19, 0.004, 0.695)) * m
        b.add("sleeve" + sd, tube([S_, S_ * 0.5 + E * 0.5 + (0.018 * s, 0, 0.012), S_ * 0.12 + E * 0.88], [0.096, 0.1, 0.094], seg=24), GI, bone)
        b.add("elbow" + sd, tube([S_ * 0.2 + E * 0.8, E, E * 0.62 + Wr * 0.38], [0.084, 0.086, 0.078], seg=22), FUR, bone)
        b.add("fore" + sd, tube([E * 0.55 + Wr * 0.45, Wr], [0.076, 0.066], seg=22), WRAP, bone)
        d = unit(*(C - Wr)); clenched(b, sd, bone, C, d, np.array(J["face"]) * m, 0.064, FIST, "#4A4844")
        # the sleeve's mouth, a fold of cloth, and the fur that shows under it in points
        a = unit(*(E - S_)); e1, e2 = axes(a); p = S_ * 0.16 + E * 0.84
        def cuff(u, v, p=p, a=a, e1=e1, e2=e2):
            q = 2 * math.pi * u + 0.7; r = 0.0985 + 0.005 * np.sin(q * 4) * v + 0.004 * v; return p + a * (0.04 * v - 0.015)[..., None] + (np.cos(q)[..., None] * e1 + np.sin(q)[..., None] * e2) * r[..., None]
        ragged(b, "cuff" + sd, cuff, 8, 0.14, [(0, GI), (0.7, GI), (1, GIDK)], bone, seed=3 + s, nu=81, nv=4, thick=0.012)
        g = unit(*(Wr - E)); f1, f2 = axes(g); c = E * 0.72 + Wr * 0.28
        def tufts(u, v, c=c, g=g, f1=f1, f2=f2):
            q = 2 * math.pi * u; r = 0.081 + 0.007 * v; return c + g * (0.052 * v - 0.02)[..., None] + (np.cos(q)[..., None] * f1 + np.sin(q)[..., None] * f2) * r[..., None]
        ragged(b, "tuft" + sd, tufts, 9, 0.4, [(0, FUR), (0.6, FURDK), (1, FURLT)], bone, seed=7 + s, nu=73, nv=4, thick=0.012, surface="fur")
        P = [E * 0.52 + Wr * 0.48, E * 0.2 + Wr * 0.8, Wr + d * 0.03]; bound(b, sd, bone, P, [0.077, 0.071, 0.062], ((0.12, 0.038, 0.007, 20), (0.36, 0.04, -0.012, 160), (0.34, 0.03, 0.02, 250), (0.62, 0.04, 0.013, 60), (0.66, 0.03, -0.02, 300), (0.9, 0.038, -0.008, 120)))
        for i, (t, a_, l) in enumerate(((0.35, 0.8, 0.06), (0.5, 2.2, 0.05), (0.62, -0.6, 0.055))):       # creases of the sleeve
            q0 = S_ * (1 - t) + E * t; w = e1 * math.cos(a_) + e2 * math.sin(a_); w2 = e1 * math.cos(a_ + 0.6) + e2 * math.sin(a_ + 0.6)


ALMOND = [(-1.0, -0.42), (-0.5, 0.12), (0.1, 0.44), (0.7, 0.72), (1.02, 0.55), (0.86, -0.12), (0.4, -0.66), (-0.15, -0.86), (-0.7, -0.78)]


def ursensei(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); trunk = b.skin(0.009, 3); add_gi(b, trunk); add_ropes(b, trunk)
    # the two scrolls: over the +X shoulder and at the +X hip
    scroll_case(b, "a", (0.262, 0.205, 0.93), (-0.035, 0.236, 0.51), 0.056, "body", 3)
    scroll_case(b, "b", (-0.1, 0.238, 0.42), (0.335, 0.115, 0.325), 0.054, "body", 8, ties=(0.34, 0.66))
    for p in k.parts:
        if p["name"].startswith(("torso", "yoke", "hump", "thigh", "gather", "ankle")):
            p["surface"] = "cloth"
    add_head(b); keep = k.parts; k.parts = [p for p in keep if p["name"].startswith(("skull", "jowl", "muzzle", "bridge", "chin", "ridge"))]; face = b.skin(0.0065, 3); k.parts = keep
    add_face(b, face); add_hair(b); parts = list(k.parts)
    ob = b.build(voxel=0.0115, smooth=3, band=0.006, wband=0.04)
    down = lambda P: (lambda h: {"head": h, "body": 1 - h})(np.where(P[:, 1] > 0.03, smoothstep(0.66, 0.86, P[:, 2]), smoothstep(0.55, 0.84, P[:, 2])))
    reweigh(b, ob, parts, ("mane", "beard", "wisp", "moustache"), down)
    add_arms(b)
    for p in k.parts:
        if p["name"].startswith(("sleeve", "fore")):
            p["surface"] = "cloth"
    b.build(name="arms", voxel=0.0115, smooth=3, band=0.005, wband=0.03)
    P, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(P.tolist(), F); disc = lambda r, c=(0, 0), n=16: so.oval(r, r, c, n=n)
    ex.eyes_of(b, skin, W(0.42, -1.0, 0.06), (0.4, -0.91, 0.05), (0.033, 0.0215), ALMOND, [(None, EYE, None), (so.oval(0.42, 0.62, (-0.1, -0.12), n=14), INK, None), (so.oval(0.1, 0.16, (-0.22, 0.1), n=8), "#FFFFFF", None)], INK, brow=(0.05, 0.5), line=0.36, rim=1.24, fine=0.013, shut="#A19E97")
    k.export(out)


if __name__ == "__main__":
    ursensei(*args())
