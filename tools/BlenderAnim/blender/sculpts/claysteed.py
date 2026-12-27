# Claysteed (No. 2750 of our own, grown from Mudsdale) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/claysteed.py -- <the export's Claysteed.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2750-Claysteed.jpg) and the side view of its three-view sheet, whose
# own pixels the places here are written in: Mudsdale grown into a charger, the mud of its back fired into a saddle of
# red clay: three lames over the rump, a deep seat between a cantle and a tall pommel, flaps below it and a collar of
# thick plates that meets in a keel on the breast. Its mane and tail are heavy braids, its feet broad cloven hooves
# under sagging leggings of dried mud.
# Shared with its lot through sibling("claysteed"): `slabbed` (a thick plate with a rounded edge on any surface, whose
# places can be asked for again), `braid` (a plaited lock of any path) and `crack`.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
ca = sibling("cobaltarch")
Sheet, Limb = ca.Sheet, ca.Limb
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
tone = sibling("guillotyne").tone
so = sibling("somnarna")
ex = sibling("excavabbit")
build_worn = sibling("scimitail").build_worn

COAT, COATL, COATD = "#463327", "#58422F", "#30231D"
CLAY = ("#A84A2F", "#C66D4B", "#682D20")
CRACK = "#6E2F1E"
MUD, MUDL, MUDD = "#6E5A47", "#85705A", "#4A3C32"
HOOF = ("#6A5443", "#8A7360", "#43342A")
HAIR = ("#483E30", "#5E523E", "#2B241D")
INK, LID = "#17110F", "#8E5634"
Q = 0.753 / 505
S = Sheet(678, 641, Q)
HC, BIG = np.array([868.0, 222.0]), 1.13                                       # the head is made larger about its nape
hd = lambda X, Y, x=0.0: S(*(HC + (np.array([X, Y], float) - HC) * BIG), x * BIG)


# --- shared with the lot ---------------------------------------------------------------------------------------------
def slabbed(b, name, place, tones, bone, nu=9, nv=6, thick=0.02, bevel=0.35, soft=0.12, mirror=False, surface="shell", way=None):
    """
    A thick plate whose edge is rounded over: place(s, t) with s, t in 0..1 gives the middle of its outer face and the way
    out of it (N x 3 each); its rim falls by bevel of thick over the first soft of its breadth, then goes down by thick.
    """
    a = np.concatenate([[0, soft * 0.35], np.linspace(soft, 1 - soft, nu - 4), [1 - soft * 0.35, 1]])
    c = np.concatenate([[0, soft * 0.35], np.linspace(soft, 1 - soft, nv - 4), [1 - soft * 0.35, 1]]) if nv > 5 else np.concatenate([[0], np.linspace(soft, 1 - soft, nv - 2), [1]])
    s, t = [q.ravel() for q in np.meshgrid(a, c, indexing="ij")]
    P, N = place(s, t)
    e = np.minimum(np.minimum(s, 1 - s), np.minimum(t, 1 - t)) / soft; drop = np.where(e < 1, 1 - np.sqrt(np.clip(1 - (1 - np.clip(e, 0, 1)) ** 2, 0, 1)), 0) * bevel * thick
    top = P - N * drop[:, None]; low = P - N * thick
    g = lambda i, j: i * nv + j; m = nu * nv
    F = [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)] for i in range(nu - 1) for j in range(nv - 1)]; F += [[m + q for q in f[::-1]] for f in F]
    rim = [g(i, 0) for i in range(nu)] + [g(nu - 1, j) for j in range(1, nv)] + [g(i, nv - 1) for i in range(nu - 2, -1, -1)] + [g(0, j) for j in range(nv - 2, 0, -1)]; k = len(rim)
    F += [[2 * m + (i + 1) % k, 2 * m + i, 2 * m + k + i, 2 * m + k + (i + 1) % k] for i in range(k)]
    V, F = outward((np.vstack([top, low, top[rim], low[rim]]), F))
    C = tone(V, F, tones); edge = np.concatenate([0.4 * (e < 0.7), np.zeros(m), np.zeros(2 * k)])[:, None]
    C = C + (srgb(tones[1]) - C) * edge; C[2 * m:] = C[2 * m:] * 0.55 + srgb(tones[2]) * 0.45
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, surface=surface)


def crack(b, name, place, line, colour, bone, r=0.0024, mirror=False, lift=0.0006):
    """A crack in a slabbed plate: a thin dark line through places (s, t) of it, fine at both ends."""
    L = np.array(line, float); q = np.linspace(0, len(L) - 1, (len(L) - 1) * 3 + 1); L = np.stack([np.interp(q, np.arange(len(L)), L[:, i]) for i in (0, 1)], 1)
    P, N = place(L[:, 0], L[:, 1])
    b.add(name, outward(tube(P + N * lift, r * np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 0.7, 1], [0.35, 1, 0.9, 0.3]), seg=5, per=1)), colour, bone, fuse=False, mirror=mirror, surface="shell")


def braid(b, name, P, out, r, bone, tones, end=0.7, tuft=1.9, step=1.05, seed=0, surface="hair", fat=0.5):
    """
    A plaited lock along P (N x 3), its broad side turned to out (one way, or one a point): lobes laid over one another
    from the left and the right by turns, a tie, and a tuft of three points. r its half breadth, end its share at the tie.
    """
    P = spline(P, n=60); T = np.gradient(P, axis=0); cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); T /= np.linalg.norm(T, axis=1, keepdims=True)
    out = np.asarray(out, float); O = np.broadcast_to(out, P.shape) if out.ndim == 1 else np.stack([np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(out)), out[:, i]) for i in range(3)], 1)
    O = O - T * (O * T).sum(1, keepdims=True); O /= np.linalg.norm(O, axis=1, keepdims=True); W = np.cross(T, O)
    V0, F0 = ell((0, 0, 0), (1, 1, 1), sub=2); V, F, C, off = [], [], [], 0; rs = np.random.RandomState(seed); at, j = 0.25 * r, 0
    f = lambda M, q: np.array([np.interp(q, cum, M[:, i]) for i in range(3)])
    while at < cum[-1]:
        h = r * (1 - (1 - end) * at / cum[-1]); s = 1 if j % 2 else -1; p, t, o, w = f(P, at), unit(*f(T, at)), unit(*f(O, at)), unit(*f(W, at))
        d = unit(*(t * 0.8 - w * s * 0.6)); n = unit(*np.cross(d, o)); n = n if n @ w * s > 0 else -n
        X = V0.copy(); X[:, 0] *= 1 - 0.34 * X[:, 2]; X[:, 1] = X[:, 1] * (1 - 0.2 * X[:, 2]) - 0.35 * X[:, 2]     # each lobe a drop, its broad end first and over the last
        c = p + w * s * h * 0.24; Y = c + X[:, :1] * n * h * 0.74 + X[:, 1:2] * o * h * fat + X[:, 2:] * d * h * 1.5
        V.append(Y); F += [[i + off for i in q] for q in outward((Y, F0))[1]]; off += len(Y)
        g = (Y - c) @ o / (h * fat) * 0.5 + (Y - c) @ np.array([0, 0, 1.0]) / h * 0.4 - (Y - c) @ d / h * 0.3 - 0.9 * np.clip(np.abs((Y - c) @ n) / (h * 0.7) - 0.45, 0, 1)
        C.append(ramp(g + rs.uniform(-0.08, 0.08), [(-0.75, tones[2]), (-0.15, tones[0]), (0.8, tones[1])])); at += h * step; j += 1
    e, t, o, w = P[-1], T[-1], O[-1], W[-1]; h = r * end; X = tube(P[::6], r * np.linspace(0.3, 0.24, 10), seg=7, per=1); V.append(X[0]); F += [[i + off for i in q] for q in outward(X)[1]]; off += len(X[0]); C.append(np.tile(srgb(tones[2]), (len(X[0]), 1)))
    tie = tube([e - t * h * 0.25, e + t * h * 0.35], [h * 0.62, h * 0.6], seg=10, per=2); V.append(tie[0]); F += [[i + off for i in q] for q in outward(tie)[1]]; off += len(tie[0]); C.append(np.tile(srgb(tones[2]), (len(tie[0]), 1)))
    for k, (a, l) in enumerate(((0, 1.0), (0.42, 0.72), (-0.42, 0.7))):
        d = unit(*(t + w * a)); L = h * tuft * l; X = lick([e + t * h * 0.2, e + d * L * 0.45 + t * h * 0.2, e + d * L * 0.8 + t * h * 0.2, e + d * L * 1.15 + t * h * 0.25], [h * 0.55, h * (0.74 if k == 0 else 0.5), h * 0.45, h * 0.04], o, 0.7)
        V.append(X[0]); F += [[i + off for i in q] for q in X[1]]; off += len(X[0]); C.append(ramp((X[0] - e) @ o / h, [(-0.5, tones[2]), (0.1, tones[0]), (0.5, tones[1])]))
    b.add(name, (np.vstack(V), F), None, bone, tint=np.clip(np.vstack(C), 0, 1), fuse=False, surface=surface)


# --- the horse -------------------------------------------------------------------------------------------------------
TRUNK = Limb(S, [(511, 372, 40, 0, 40), (528, 374, 66, 0, 66), (562, 378, 78, 0, 80), (610, 383, 82, 0, 88), (670, 386, 86, 0, 92), (730, 385, 86, 0, 91), (785, 380, 80, 0, 82), (825, 383, 64, 0, 66), (848, 385, 38, 0, 42)], ref=(0, 0, 1))
XS = [511, 528, 562, 610, 670, 730, 785, 825, 848]
NECK = Limb(S, [(790, 350, 64, 0, 64), (810, 305, 58, 0, 52), (832, 260, 52, 0, 42), (858, 220, 45, 0, 36), (880, 200, 34, 0, 30)])
FORE = Limb(S, [(790, 400, 48, 50, 42), (790, 445, 38, 58, 36), (787, 485, 29, 61, 29), (787, 520, 30, 62, 30), (786, 560, 36, 63, 36), (790, 600, 42, 64, 42), (794, 606, 42, 64, 42)])
HIND = Limb(S, [(552, 385, 60, 44, 46), (550, 430, 54, 54, 42), (538, 470, 40, 59, 34), (528, 505, 33, 61, 30), (526, 545, 36, 62, 34), (531, 595, 42, 63, 42), (535, 604, 42, 63, 42)])


def add_body(b):
    b.add("trunk", TRUNK.shape(28), COAT, "body")
    b.add("breast", ell(S(816, 402, 28), np.array((36, 36, 42)) * Q), COAT, "body", mirror=True)
    b.add("neck", NECK.shape(26), COAT, "head")
    b.add("fore", FORE.shape(22), COAT, "leg{s}", mirror=True); b.add("hind", HIND.shape(22), COAT, "hind{s}", mirror=True)
    skull = [(884, 184, 23, 0, 24), (899, 208, 33, 0, 31), (912, 236, 34, 0, 30), (928, 262, 26, 0, 24), (943, 284, 22, 0, 22), (953, 299, 16, 0, 18)]
    R = np.array(skull, float); L = Limb(S, [(*(HC + (r[:2] - HC) * BIG), r[2] * BIG, 0, r[4] * BIG) for r in R]); b.add("skull", L.shape(26), COAT, "head")
    b.add("jaw", ell(hd(903, 243, 13), np.array((17, 25, 27)) * Q * BIG), COAT, "head", mirror=True)
    b.add("lips", ell(hd(947, 300), np.array((18, 17, 12)) * Q * BIG, rot=(38, 0, 0)), COAT, "head")
    b.add("ear", ell(hd(894, 163, 21), np.array((10, 7.5, 29)) * Q * BIG, rot=(6, 14, 0), deform=lambda V: V * np.stack([np.where(V[:, 2] > 0, 1 - 0.75 * np.clip(V[:, 2], 0, 1) ** 1.4, 1)] * 2 + [np.ones(len(V))], 1)), COAT, "ear{s}", mirror=True)
    # the light on the back and the face, the shade under the belly and between the legs
    b.paint(lambda P: 0.6 * smoothstep(0.31, 0.24, P[:, 2]) * inside(0.17 - P[:, 2], 0.02), COATD, on=["trunk", "breast"])
    b.paint(lambda P: 0.55 * smoothstep(0.045, 0.02, np.abs(P[:, 0])) * (P[:, 2] < 0.3), COATD, on=["fore", "hind"])
    b.paint(lambda P: 0.5 * smoothstep(0.42, 0.5, P[:, 2]) * inside(P[:, 1] - (-0.36), 0.03), COATL, on=["skull", "lips", "jaw"])
    e = hd(917, 214, 32); b.paint(lambda P: 0.5 * smoothstep(0.054, 0.03, np.linalg.norm((np.abs(P * (1, 0, 0)) + P * (0, 1, 1)) - e, axis=1)), LID, on=["skull", "jaw"])      # paler, redder skin round the dark eye, no tone of the mud's


def add_legs(b):
    """Leggings of dried mud that sag in two folds to a torn hem over a broad cloven hoof."""
    m = 40; A = np.linspace(0, 2 * math.pi, m, endpoint=False)
    for tag, L, Y0, y0, bone, seed in (("fore", FORE, 508, 794, "leg{s}", 3), ("hind", HIND, 498, 536, "hind{s}", 8)):
        rs = np.random.RandomState(seed); ph = rs.uniform(0, 6.28, 8); n = 26; R, C = [], []
        for i in range(n):
            t = i / (n - 1); row, col = [], []
            hem = 612 + 5 * np.sin(3 * A + ph[0]) + 5 * np.sin(7 * A + ph[1]) + 3.5 * np.sin(13 * A + ph[2]); head = Y0 + 7 * np.sin(2 * A + ph[3]) + 4 * np.sin(9 * A + ph[4])
            Y = head + (hem - head) * t
            f1 = 565 + 9 * np.sin(A + ph[5]) + 5 * np.sin(3 * A + ph[6]); f2 = 595 + 7 * np.sin(A + ph[7] + 1) + 4 * np.sin(4 * A + ph[0])         # the two folds' lower edges
            sag = lambda e, w: np.where(Y < e, np.clip(1 - (e - Y) / w, 0, 1) ** 1.6, np.clip(1 - (Y - e) / 5, 0, 1))
            r = 1.2 + 4 * smoothstep(0, 0.35, t) + 9 * sag(f1, 34) + 8 * sag(f2, 26) + 7 * sag(hem, 18) * (t < 1)
            for a, yy, q in zip(A, Y, r):
                k = np.interp(yy, L_Y(L), np.linspace(0, 1, len(L.C))); c, d = L.ring(a, k); c = np.array([c[0], c[1], (641 - yy) * Q]); d = d * (1, 1, 0); l = np.linalg.norm(d); row.append(c + d * (1 + q * Q / l))
            g = 0.5 * sag(f1, 34) + 0.45 * sag(f2, 26) + 0.3 * sag(hem, 18); dark = np.maximum(np.clip(1 - np.abs(Y - f1 - 6) / 6, 0, 1), np.clip(1 - np.abs(Y - f2 - 6) / 6, 0, 1))
            col = ramp(g, [(0, MUD), (0.55, MUDL)]); col = col + (srgb(MUDD) - col) * (0.75 * dark)[:, None]; w = (1 - smoothstep(0.0, 0.22, t + 0.05 * np.sin(11 * A + 3 * i)))[:, None]
            R.append(row); C.append(col * (1 - w) + srgb(COAT) * w)
        R = np.array(R); c = R.mean(1, keepdims=True); inner = c + (R - c) * 0.86; G = np.concatenate([R, inner[::-1]]); C = np.concatenate([C, [np.tile(srgb(MUDD), (m, 1))] * n])
        N = 2 * n; F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % N) * m + (j + 1) % m, ((i + 1) % N) * m + j] for i in range(N) for j in range(m)]
        b.add(tag + "mud", outward((G.reshape(-1, 3), F)), None, bone, tint=np.clip(C.reshape(-1, 3), 0, 1), fuse=False, mirror=True, surface="skin")
        # the hoof: a drum that widens to the ground and stands forward, cleft in front
        th = np.linspace(0, 2 * math.pi, 36, endpoint=False); G = []
        for Y, rx, ry, fw in ((588, 28, 28, 0), (604, 34, 34, 3), (622, 40, 42, 7), (636, 44, 47, 10), (641, 43.5, 46, 10)):
            s_, c_ = np.sin(th), np.cos(th); e = (np.abs(s_) ** 2.4 + np.abs(c_) ** 2.4) ** (1 / 2.4); cl = 1 - 0.2 * np.exp(-(np.minimum(th, 2 * math.pi - th) / 0.16) ** 2)
            G.append(np.array([S(y0 + fw + ry * c * q / k, Y, 64 + rx * s * q / k) for s, c, q, k in zip(s_, c_, cl, e)]))
        V, F = ex.solid(np.array(G)); T = tone(V, F, HOOF); near = np.concatenate([np.tile(np.exp(-(np.minimum(th, 2 * math.pi - th) / 0.13) ** 2), 5), [0, 0]])[:, None]
        b.add(tag + "hoof", (V, F), None, bone, tint=T + (srgb("#2A1F19") - T) * near, fuse=False, mirror=True, surface="shell")


L_Y = lambda L: 641 - L.C[:, 2] / Q


def add_saddle(b, tree):
    T = TRUNK.at(tree, 0.1); vx = lambda X: np.interp(X, XS, np.linspace(0, 100, len(XS)))
    def on(a, X, h):
        """Places over the back: a degrees round the trunk, X along it, h pixels off the skin, and the way out."""
        a, X, h = [np.ravel(np.asarray(q, float)) for q in np.broadcast_arrays(a, X, h)]; P = T(a, vx(X), h * Q); N = P - T(a, vx(X), h * Q - 0.01); return P, N / np.linalg.norm(N, axis=1, keepdims=True)
    # the lames of the rump, each under the one before it; their free edges behind stand proud
    for i, (X0, X1, X2, half, h) in enumerate(((519, 575, 14, 52, 11), (546, 610, 18, 55, 20), (574, 645, 22, 57, 29))):
        def place(s, t, X0=X0, X1=X1, X2=X2, half=half, h=h):
            u = 2 * s - 1; d = np.cos(u * 1.45) ** 0.8; return on(u * half, X0 + X2 * u * u * 1.5 + (X1 - X0) * t, 7 + (h - 7) * d * (1 - 0.45 * t))
        slabbed(b, f"lame{i}", place, CLAY, "body", nu=17, nv=7, thick=0.024, soft=0.13)
        crack(b, f"lamecrack{i}", place, [(0.72, 0.1), (0.75, 0.3), (0.8, 0.36), (0.83, 0.55)], CRACK, "body"); crack(b, f"lamecrackb{i}", place, [(0.3, 0.12), (0.26, 0.3), (0.22, 0.42)], CRACK, "body")
    # the flaps under the seat, three a side in a fan
    for s in (1, -1):
        for i, (X0, X1, W0, W1, a1) in enumerate(((641, 669, 648, 672, 74), (671, 709, 675, 705, 84), (711, 746, 708, 732, 80))):
            def place(p, t, s=s, X0=X0, X1=X1, W0=W0, W1=W1, a1=a1):
                a = 38 + (a1 - 38) * t; return on(a * s, (W0 + (W1 - W0) * p) * (1 - t) + (X0 + (X1 - X0) * p) * t, 8 + 3 * t)
            slabbed(b, f"flap{i}{s}", place, CLAY, "body", nu=8, nv=8, thick=0.02, soft=0.16)
    # the seat: a cantle behind, a deep hollow, a tall pommel in front, all one shell with a rolled edge
    lo = lambda a: np.interp(np.abs(a), [0, 20, 36, 47, 56], [614, 620, 634, 652, 676]); hi = lambda a: np.interp(np.abs(a), [0, 20, 36, 47, 56], [752, 750, 741, 727, 702])
    def seat(s, t):
        a = (2 * s - 1) * 56; X = lo(a) + (hi(a) - lo(a)) * t; w = np.clip(np.cos(np.clip(np.abs(a) / 54, 0, 1) * math.pi / 2), 0, 1) ** 0.9
        top = np.interp(t, [0, 0.07, 0.2, 0.42, 0.66, 0.84, 0.94, 1], [50, 52, 40, 27, 29, 48, 74, 78]); roll = 5 * np.maximum(np.exp(-(t / 0.07) ** 2), np.exp(-((1 - t) / 0.07) ** 2)) + 4 * np.exp(-((1 - np.abs(2 * s - 1)) / 0.1) ** 2)
        P, N = on(a, X, 11 + roll); return P + np.array([0, 0, 1.0]) * ((top - 11) * w * Q)[:, None], N       # it rises straight up, narrower than the back
    slabbed(b, "seat", seat, CLAY, "body", nu=27, nv=20, thick=0.034, soft=0.07)
    for i, L in enumerate(([(0.72, 0.3), (0.76, 0.42), (0.86, 0.46), (0.93, 0.5)], [(0.76, 0.42), (0.7, 0.55), (0.72, 0.68)], [(0.25, 0.35), (0.2, 0.5), (0.1, 0.52)], [(0.5, 0.2), (0.55, 0.34), (0.5, 0.5)])):
        crack(b, f"seatcrack{i}", seat, L, CRACK, "body", r=0.0028)


def add_collar(b, tree):
    """The collar: thick plates round the root of the neck, two a side and a keel that ridges the breast."""
    up, dn = S(752, 262), S(866, 392); C = (up + dn) / 2; d = unit(*(dn - up)); n = unit(*np.cross(d, (1.0, 0, 0))); n = n if n[2] > 0 else -n; X = np.array([1.0, 0, 0])
    def on(a, v, h):
        a, v, h = [np.ravel(np.asarray(q, float)) for q in np.broadcast_arrays(a, v, h)]; P, N = [], []
        for q, w, l in zip(np.radians(a), v, h):
            o = unit(*(d * math.cos(q) + X * math.sin(q))); c = C + n * w * Q; t = tree.ray_cast(Vector(c + o * 0.5), Vector(-o)); p = np.array(t[0]) if t[0] is not None else c + o * 0.1; P.append(p + o * l * Q); N.append(o)
        return np.array(P), np.array(N)
    def keel(s, t):
        u = np.ravel(2 * np.asarray(s, float) - 1); t = np.ravel(np.asarray(t, float)); g = 1 - np.abs(u)                      # two flat faces that meet in a ridge
        (A, NA), (B, NB), (M, NM) = on(np.full(len(u), -33.0), 38 - 64 * t, 11), on(np.full(len(u), 33.0), 38 - 64 * t, 11), on(np.zeros(len(u)), 24 - 84 * t, 24)
        E_, NE = np.where((u < 0)[:, None], A, B), np.where((u < 0)[:, None], NA, NB); return E_ + (M - E_) * g[:, None], np.array([unit(*q) for q in NE + (NM - NE) * (0.35 + 0.65 * g)[:, None]])
    flat = keel
    def keel(s, t):
        P, N = flat(s, t); K, _ = on(np.degrees(np.arctan2((P - C) @ X, (P - C) @ d)), (P - C) @ n / Q, 14); q = np.maximum(np.linalg.norm(np.stack([(K - C) @ X, (K - C) @ d]), axis=0) - np.linalg.norm(np.stack([(P - C) @ X, (P - C) @ d]), axis=0), 0); return P + N * q[:, None], N
    slabbed(b, "keel", keel, CLAY, "body", nu=13, nv=9, thick=0.032, soft=0.12)
    crack(b, "keelcrack", keel, [(0.62, 0.95), (0.66, 0.7), (0.72, 0.62), (0.7, 0.45)], CRACK, "body", r=0.003)
    P, N = keel(np.full(9, 0.5), np.linspace(0.06, 0.95, 9)); b.add("ridge", outward(tube(P - N * 0.002, np.full(9, 0.0036), seg=6, per=1)), CLAY[1], "body", fuse=False, surface="shell")
    for s in (1, -1):
        for i, (a0, a1, w0, w1) in enumerate(((37, 76, 33, -30), (80, 121, 32, -30))):
            def place(p, t, s=s, a0=a0, a1=a1, w0=w0, w1=w1):
                return on((a0 + (a1 - a0) * p) * s, w0 + (w1 - w0) * t, 11 + 3 * np.sin(p * math.pi))
            slabbed(b, f"collar{i}{s}", place, CLAY, "body", nu=10, nv=8, thick=0.028, soft=0.12)
            crack(b, f"collarcrack{i}{s}", place, [(0.75, 0.15), (0.62, 0.35), (0.66, 0.5), (0.5, 0.72)], CRACK, "body", r=0.0026)


def add_hair(b, tree):
    near = lambda p, r: (lambda q: (np.array(q[0]) + np.array(q[1]) * r, np.array(q[1])))(tree.find_nearest(Vector(p)))
    b.add("crest", tube([hd(884, 168), S(846, 172), S(806, 194), S(772, 226), S(752, 256)], np.array([14, 21, 23, 21, 13]) * Q), HAIR[2], "head", surface="hair")
    r0 = 12.3 * Q
    for s in (1, -1):
        for i, (X, Y, X1, Y1, k) in enumerate(((852, 160, 850, 272, 1.05), (820, 173, 824, 300, 1.15), (784, 200, 792, 304, 1.12))):
            P, O = [], []
            for t in np.linspace(0, 1, 7):
                Yq, Xq = Y + (Y1 - Y) * t, X + (X1 - X) * t
                if t == 0:
                    P.append(S(Xq, Yq - 5, 5 * s)); O.append(unit(0.5 * s, 0, 1)); continue
                h = tree.ray_cast(Vector(S(Xq, Yq, 200 * s)), Vector((-s, 0, 0))); x = max(abs(h[0][0]) if h[0] is not None else 0, (16 + 26 * t) * Q) + r0 * 0.75; P.append(np.array([x * s, *S(Xq, Yq)[1:]])); O.append(unit(s, -0.15, 0.55 * (1 - t)))
            braid(b, f"mane{i}{s}", P, np.array(O), r0 * k, "head", HAIR, end=0.72, seed=i)
    # the forelock: two short braids down the middle of the brow and its far side, so that the eye and the cheek stand bare
    for i, (L, r) in enumerate((([(884, 158, -3), (903, 170, -3), (918, 188, -5), (928, 206, -7)], 9.5), ([(884, 160, -10), (902, 174, -21), (915, 194, -25), (923, 212, -25)], 9))):
        P, O = zip(*[near(hd(*p), r * Q * 0.25) for p in L]); braid(b, f"lock{i}", np.array(P), np.array(O), r * Q * BIG, "head", HAIR, end=0.6, seed=20 + i, tuft=1.7)
    # the tail: one great braid and a second beside it, carried out to the side the game's camera sees
    for i, (L, r) in enumerate((([(522, 318, 4), (494, 322, 10), (474, 352, 20), (468, 400, 30), (468, 450, 38), (458, 500, 46)], 21), ([(520, 326, -6), (498, 336, -12), (486, 372, -18), (484, 420, -22), (482, 468, -22)], 17))):
        braid(b, f"tail{i}", [S(*p) for p in L], (0.75, 0.55, 0.2) if i == 0 else (-0.6, 0.8, 0.1), r * Q, "tail", HAIR, end=0.7, seed=30 + i, tuft=2.4)


def add_face(b, tree):
    for s in (1, -1):
        f = so.Face(tree, hd(956, 278, 17), (0.72, -0.68, 0.12), s); g = 7.5 * Q
        b.add(f"nostril{s}", cutout(f.at, [(x * g, y * g) for x, y in ((-0.9, -0.7), (-0.8, 0.5), (-0.1, 1.25), (0.75, 1.1), (0.35, 0.4), (0.75, -0.4), (0.1, -1.2))], 0.0012, 0.006, 0.01), INK, "head", fuse=False, surface="skin")
        L = [np.array(tree.find_nearest(Vector(hd(*p) * (s, 1, 1)))[0]) for p in ((968, 296, 2), (962, 301, 12), (948, 299, 20), (934, 290, 24), (928, 280, 25))]; b.add(f"mouth{s}", outward(tube(spline(L, n=14), np.interp(np.linspace(0, 1, 14), [0, 0.6, 1], [0.004, 0.0042, 0.002]), seg=6, per=1)), "#241915", "head", fuse=False)
        e = so.Face(tree, hd(898, 164, 21) , (0.35, -0.93, 0.0), s, up=(0.22, 0, 1)); b.add(f"earin{s}", cutout(e.at, [(x * Q * BIG, y * Q * BIG) for x, y in ((0, 14), (3.6, 3), (4.2, -9), (0, -15), (-4.2, -9), (-3.6, 3))], 0.0014, 0.005, 0.012), "#2E211C", "ear" + "RL"[s < 0], fuse=False)
        # a brow over the eye, in the coat's lighter tone
        P = [near(tree, hd(*p) * (s, 1, 1), 0.004) for p in ((902, 196, 32), (912, 197, 33), (922, 203, 30), (929, 213, 26))]; b.add(f"brow{s}", outward(tube(spline(P, n=12), np.interp(np.linspace(0, 1, 12), [0, 0.4, 1], [0.004, 0.0105, 0.005]), seg=8, per=1)), COATL, "head", fuse=False)


near = lambda tree, p, r: (lambda q: np.array(q[0]) + np.array(q[1]) * r)(tree.find_nearest(Vector(p)))


def claysteed(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0085)
    add_face(b, tree); add_hair(b, tree); add_saddle(b, tree); add_collar(b, tree); add_legs(b)
    def weigh(P, W, bi):                                                         # the neck follows the head more and more on its way up, so that the collar lies still
        a, c = S(790, 350), S(870, 205); h = W[:, bi["head"]] * (1 - smoothstep(0.2, 0.62, (P - a) @ (c - a) / ((c - a) @ (c - a)))); W[:, bi["head"]] -= h; W[:, bi["body"]] += h; return W
    k.weigh = weigh
    build_worn(b, ["mane"], voxel=0.0085, smooth=4, band=0.006, wband=0.05)
    almond = [(-1.0, -0.42), (-0.5, 0.2), (0.1, 0.55), (0.65, 0.52), (1.0, 0.1), (0.6, -0.62), (-0.1, -0.86), (-0.7, -0.74)]
    ex.eyes_of(b, tree, hd(917, 213, 32), (0.86, -0.5, 0.06), (0.0295, 0.0245), almond,
               [(None, lambda u, v: ramp(v, [(-0.9, "#5C3826"), (-0.2, "#33190F"), (0.3, "#1E0E09")]), None), (so.oval(0.42, 0.56, (-0.05, 0.0), n=20), "#120807", None), (so.oval(0.2, 0.25, (0.12, 0.2), n=12), "#FFFFFF", None)], INK, brow=(0.12, 0.5), line=0.34, rim=1.18, shut="#120C0A")
    k.export(out)


if __name__ == "__main__":
    claysteed(*args())
