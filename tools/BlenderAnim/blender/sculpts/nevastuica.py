# Nevastuica (Carpathia No. 10052) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/nevastuica.py -- <the export's Nevastuica.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10052-Nevastuica.jpg) and its brief (CP-dex-1b-plateau-more.md, 52):
# the weasel folk belief calls the little bride. Nevastel's own long body (sibling("nevastel"): weasel, which it is drawn
# by in Nevastel's measures and made as large as its skeleton at the end), with brown wondering eyes, one paw raised under
# its chin, a wreath of field flowers round its brow, and over its crown a bridal veil that falls behind the ears down its
# back in deep folds, short at the cheeks and long behind, its hem worked in red and black over a pale edge.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import ell, tube, srgb, smoothstep, tri, unit, spline, outward, sibling, args

nv = sibling("nevastel")
mix, tint, lu, ie, PX, Pic = nv.mix, nv.tint, nv.lu, nv.ie, nv.PX, nv.Pic

VEIL, VEILD, VEILS, LINING, RED, BLACK, LACE = "#F3ECDC", "#D3C4AC", "#E4D8C3", "#C9B99F", "#B5302C", "#2C2224", "#EFE6D2"
PETALS = {"r": ("#CF3B34", "#F2C84B"), "y": ("#F2C632", "#D9822B"), "b": ("#4C7FD0", "#F4E9B8"), "w": ("#F4F0E6", "#EBC04A")}
GREEN, GREEN2 = "#5B8F3C", "#3F7032"
SIZE = 1.45


# ==== the raised paw =============================================================================================================
def raise_paw(k):
    at = lambda x, y, o: PX.mid_(1024 - x, y, o)
    A = [at(662, 418, -0.036), at(700, 452, -0.058), at(742, 458, -0.062), at(752, 414, -0.056), at(738, 366, -0.046)]
    k.add("armL", tube(A, [0.029, 0.029, 0.026, 0.0215, 0.0185], seg=18), nv.COAT, "armL")
    f = PX.way(0.62, 0.42, 0.2); nv.toes(k, "aL", A[-1] + (0, 0, 0.013) + f * 0.008, f, PX.way(-0.2, -0.5, 1), 0.0185, nv.PAW, "armL", line=nv.PAWD, bend=0.5)
    nv.tuft(k, "elbowL", A[2] + (0, 0, -0.018), PX.way(-0.3, 0.3, -1), 0.026, 0.013, nv.COAT, "armL", PX.way(-1, 0, 0), f=0.7)



# ==== the veil and the wreath ====================================================================================================
def ring(th, out_=0.0):
    """The wreath's line about the head, in its own measures: th from the brow (0) round by the +X side; out_ clear of it."""
    d = np.array([math.sin(th), -math.cos(th) * 0.86, 0]); return np.array([0, 0.27, 0.62 + 0.27 * math.cos(th)]) + d * (1 + out_)


def hem(a):
    """How low the veil hangs at a round it from straight behind (0) to its front edges (1), as the picture's pixels."""
    return np.interp(np.abs(a), [0, 0.3, 0.55, 0.8, 1.0], [548, 520, 456, 392, 340])


FRONT, FOLDS = math.radians(112), 8.5
KEEP = []


def veil(k, F):
    """The cap over the crown, and the fall below the wreath: na by nt places, folds that deepen as they go down."""
    # the cap
    n, m_ = 48, 9; V = []; top = np.array([0, 0.24, 1.2])
    for lift in (0.0, -0.07):
        for j in range(m_):
            for i in range(n):
                th = 2 * math.pi * i / n; e = ring(th); c = math.cos(j / (m_ - 1) * math.pi / 2); s = math.sin(j / (m_ - 1) * math.pi / 2); base = np.array([0, 0.27, 0.62]); q = base + (e - base) * c + (top - base) * s
                V.append(F.at(q + np.array([0, 0, lift]) * (0.3 + 0.7 * s) + (base - q) * (-lift) * c))
    Q = []; o = n * m_; at = lambda j, i: j * n + i % n
    for j in range(m_ - 1):
        for i in range(n):
            Q += [[at(j, i), at(j, i + 1), at(j + 1, i + 1), at(j + 1, i)], [o + at(j, i), o + at(j + 1, i), o + at(j + 1, i + 1), o + at(j, i + 1)]]
    for i in range(n):
        Q.append([at(0, i), o + at(0, i), o + at(0, i + 1), at(0, i + 1)])
    V = np.array(V); C = mix(np.tile(srgb(VEIL), (len(V), 1)), VEILS, np.tile(np.repeat(smoothstep(0.35, 0.0, np.linspace(0, 1, m_)), n), 2)); tint(k, "veilcap", outward((V, Q)), C, "head", surface="cloth")
    # the fall
    na, nt = 121, 40; a = np.linspace(-1, 1, na); t = np.linspace(0, 1, nt); G = np.zeros((na, nt, 3)); groove = np.zeros((na, nt)); down = np.zeros((na, nt)); c0 = F.at((0, 0.3, 0.2)); rear, side = PX.rear, PX.side
    for i, x in enumerate(a):
        phi = x * FRONT; e = F.at(ring(math.pi - phi, 0.02)); w = math.sin(math.pi * FOLDS * x + 0.6); fold = math.copysign(abs(w) ** 0.8, w)
        low = PX.floor - (hem(x) + 13 * fold * (1 - abs(x) ** 3)); z1 = low * PX.u; d = rear * math.cos(phi) + side * math.sin(phi)
        r0 = np.linalg.norm((e - c0) * (1, 1, 0)); r1 = 0.098 + 0.02 * math.cos(phi)
        for j, s in enumerate(t):
            g = 1 - (1 - s) ** 1.6; z = e[2] + (z1 - e[2]) * s; r = r0 + (r1 - r0) * g + 0.0125 * fold * smoothstep(0.02, 0.6, s); p = c0 + d * r; G[i, j] = (p[0], p[1], z); groove[i, j] = -fold * smoothstep(0.02, 0.5, s)
        down[i] = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[i], axis=0), axis=1))]); down[i] = down[i, -1] - down[i]
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True); mid = G.mean((0, 1)); N *= np.sign(((G - mid) * N).sum(2).mean()); H = 0.0042
    front = G + N * H / 2; back = G - N * H / 2; V = np.vstack([front.reshape(-1, 3), back.reshape(-1, 3)]); o = na * nt; at = lambda i, j: i * nt + j; Q = []
    for i in range(na - 1):
        for j in range(nt - 1):
            Q += [[at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)], [o + at(i, j), o + at(i + 1, j), o + at(i + 1, j + 1), o + at(i, j + 1)]]
        Q += [[at(i, nt - 1), o + at(i, nt - 1), o + at(i + 1, nt - 1), at(i + 1, nt - 1)], [at(i, 0), at(i + 1, 0), o + at(i + 1, 0), o + at(i, 0)]]
    for j in range(nt - 1):
        Q += [[at(0, j), o + at(0, j), o + at(0, j + 1), at(0, j + 1)], [at(na - 1, j), at(na - 1, j + 1), o + at(na - 1, j + 1), o + at(na - 1, j)]]
    A = np.repeat(a, nt); D = down.ravel(); g = groove.ravel(); C = np.tile(srgb(VEIL), (o, 1)); C = mix(C, VEILD, smoothstep(0.1, 1.0, g) * 0.85); inn = mix(np.tile(srgb(LINING), (o, 1)), VEILD, smoothstep(0.0, 1.0, -g) * 0.4)
    edge = (1 - np.abs(A)) * FRONT * 0.1; run = np.repeat(np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, -1], axis=0), axis=1))]), nt)
    def work(C):
        C = mix(C, RED, smoothstep(0.0008, -0.0008, np.abs(D - 0.0145) - 0.0068)); C = mix(C, VEIL, smoothstep(0.0009, -0.0009, np.abs(D - 0.0145) - 0.0044 * (1 - np.abs(((run / 0.0165) % 1) * 2 - 1) * 1.15)))      # diamonds left pale in the red
        C = mix(C, BLACK, smoothstep(0.0008, -0.0008, np.abs(D - 0.0265) - 0.0021)); return mix(C, RED, smoothstep(0.0008, -0.0008, np.abs(edge - 0.0045) - 0.0018) * (D > 0.03))
    C, inn = work(C), work(inn)
    held = lambda V: (lambda h: {"head": h, "body": 1 - h})(0.12 + 0.88 * smoothstep(c0[2] - 0.13, c0[2] + 0.0, V[:, 2]))
    tint(k, "veil", outward((V, Q)), np.vstack([C, inn]), "head", share=held, surface="cloth"); KEEP.append(k.parts[-1])




def flower(k, name, p, n, r, kind, turn):
    """A field flower laid flat toward n: five round petals and a heart."""
    a, b = nv_axes(n); petal, heart = PETALS[kind]; S = []
    for i in range(5):
        t = turn + 2 * math.pi * i / 5; d = a * math.cos(t) + b * math.sin(t); s = np.cross(n, d); V, Q = ell((0, 0, 0), (1, 1, 1), sub=2); S.append((p + d * r * 0.56 + n * r * 0.06 + V @ np.stack([d * r * 0.47, s * r * 0.4, n * r * 0.17]), Q))
    k.add(name, outward(nv.ly.f_.joined(S)), petal, "head", fuse=False, surface="leaf"); V, Q = ell((0, 0, 0), (1, 1, 1), sub=2)
    k.add(name + "heart", outward((p + n * r * 0.16 + V @ np.stack([a * r * 0.27, b * r * 0.27, n * r * 0.2]), Q)), heart, "head", fuse=False, surface="leaf")


def nv_axes(n):
    from sculptkit import axes
    return axes(n)


def wreath(k, F):
    L = [F.at(ring(t, 0.03)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; from sculptkit import loop
    k.add("withe", loop(L, 0.0052, seg=8, per=2), GREEN2, "head", fuse=False, surface="leaf")
    rs = np.random.RandomState(3); row = "yrybrbwyrbyrwb"; m = len(row)
    for i, c in enumerate(row):
        t = 2 * math.pi * (i + 0.1) / m; big = 0.33 if c in "yr" else 0.27; big = 0.2 if c == "w" else big; q = ring(t, 0.1); n = unit(*(q - (0, 0.25, 0.3))); flower(k, f"flower{i}", F.at(q), F.way(n), big * F.g, c, rs.uniform(0, 1.2))
        u = t + math.pi / m; q = ring(u, 0.07); n = unit(*(q - (0, 0.25, 0.3)))
        for s in (1, -1):
            tan = unit(math.cos(u), math.sin(u), 0.0); d = unit(*(np.array([0, 0, 1.0]) * s * 0.85 + tan * 0.45 * s + n * 0.3)); P = [F.at(q - n * 0.05), F.at(q + d * 0.17), F.at(q + d * 0.36), F.at(q + d * 0.5)]
            k.add(f"sprig{i}{s}", outward(lu.lick(P, [0.05 * F.g, 0.11 * F.g, 0.09 * F.g, 0.001], F.way(n), 0.35)), GREEN if s > 0 else GREEN2, "head", fuse=False, surface="leaf")


def wear(k, F, tree):
    veil(k, F); wreath(k, F)
    for s in (1, -1):                                                                      # brows drawn up in the middle: shy
        P = [ie.cast(tree, F, x * s, z) for x, z in ((0.28, 0.62), (0.42, 0.66), (0.62, 0.58))]; k.add(f"brow{s}", tube(P, [0.02 * F.g, 0.04 * F.g, 0.015 * F.g], seg=6, per=4), nv.PAWD, "head", fuse=False)


def soft(u, v):
    """Brown and shy, u outward: a great dark iris warm below, two glints, white in the outer corner."""
    c = np.tile(srgb("#2B1B16"), (len(u), 1)); c[np.hypot(u / 0.72, (v + 0.35) / 0.5) < 1] = srgb("#5A3B2C"); c[np.hypot(u, v - 0.02) < 0.5] = srgb("#140C0A")
    c[(u > 0.6 - 0.35 * v * v) & (v < 0.35)] = (0.9, 0.88, 0.84); c[np.hypot((u + 0.24) / 0.3, (v - 0.4) / 0.31) < 1] = (0.97, 0.97, 0.97); c[np.hypot((u - 0.24) / 0.15, (v + 0.42) / 0.15) < 1] = (0.85, 0.8, 0.76)
    return c


def nevastuica(src, out):
    KEEP.clear(); finely = sibling("proteu").finely
    nv.weasel(src, out, dress=dict(arm=raise_paw, wear=wear, eye=soft, after=lambda: [finely(p) for p in KEEP]), size=SIZE)


if __name__ == "__main__":
    nevastuica(*args())
