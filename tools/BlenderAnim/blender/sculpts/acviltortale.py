# Acviltor's Tale Form (plan 46 · CP12b, the tale of the legion's eagle, the standard the soldiers followed over the
# Danube): Acviltor's own sculpt (acviltor.py, untouched, run through variant()) as the eagle of the legion:
#   blender --background --factory-startup --python sculpts/acviltortale.py -- <the export's Acviltor-Tale.glb> <out.glb>
#
# The brief (CP12b): a crimson horsehair plume, streamers, a cape, bronze armour. So: a bronze ridge from the brow over the
# crown to the nape with a tall crest of crimson horsehair standing out of it and falling back in locks, as on a helmet;
# two crimson streamers that fly from its foot; a bronze breastplate beaten to the shape of the chest, its rim and its
# middle ridge bright, a sun on it, held by straps over the shoulders; and a long crimson cape hung from two bronze
# clasps, falling in folds down the back between the wings and over the root of the tail, its hem gold. The face and the
# eyes are the base's. Everything is laid on the base's own places (HEAD, and the body's surface as it is built); the
# form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, ell, unit, srgb, outward

b = sibling("acviltor")
av, m, gl = b.av, b.m, b.av.gl
lup = sibling("lupling")

CRIMSON, CRIMSONDK, CRIMSONLT = "#A81F2B", "#6E121D", "#CC3B40"
BRONZE, BRONZEDK, BRONZELT, HEM = "#C58A3C", "#8A5A24", "#EDBE6C", "#E0A94A"


def crest(k, H):
    d = av.Dress(k, 0.0); R = b.SKULL * 1.0
    on = lambda a, r=1.0, x=0.0: H.at(x, math.sin(a) * R[1] * r, math.cos(a) * R[2] * r)                 # round the skull's middle line, 0 at the crown
    A = np.radians(np.linspace(-46, 104, 9))
    k.add("tridge", outward(tube([on(a, 1.16) for a in A], [0.012] + [0.021] * 7 + [0.012], seg=10, per=3)), BRONZE, "head", fuse=False, surface="metal")
    k.add("tbead", outward(tube([on(a, 1.3) for a in A], [0.004] + [0.0085] * 7 + [0.004], seg=8, per=3)), BRONZELT, "head", fuse=False, surface="metal")
    L = [av.look([(0, CRIMSONDK), (0.4, c), (0.9, e), (1, e)], heart=[(0, CRIMSON), (1, CRIMSONLT)], shade=0.1) for c, e in ((CRIMSON, CRIMSONLT), ("#8E1824", CRIMSON))]
    n = 0
    for s in (0.35, -0.35, 1.0, -1.0):                                      # locks rooted in the ridge, tallest over the crown
        for i in range(8 if abs(s) > 0.5 else 9):
            t = (i + (0.5 if abs(s) > 0.5 else 0.0)) / 8.5; a = math.radians(-42 + 140 * t)
            tall = (0.1 + 0.075 * math.sin(math.pi * min(1, t * 1.25 + 0.1))) * (1.0 if abs(s) < 0.5 else 0.86)
            up = np.array([s * 0.12, math.sin(a), math.cos(a)]); back = np.array([0, math.cos(a), -math.sin(a)])
            p = np.array([s * 0.012, math.sin(a) * R[1] * 1.2, math.cos(a) * R[2] * 1.2])
            P = [H.at(*(p + up * tall * u + back * tall * w)) for u, w in ((0, 0), (0.42, 0.06), (0.78, 0.3), (0.94, 0.7), (0.86, 1.12))]
            av.plume(d, f"tcrest{n}", "head", P, 0.026, L[(i + (s > 0)) % 2], H.way(1, 0, 0) if s > 0 else H.way(-1, 0, 0), av.LEAF, 0.022, tilt=8, n=6, surface="fur"); n += 1
    for s in (1, -1):                                                       # the streamers, from the crest's foot
        r = np.array([0.03 * s, R[1] * 1.06, -0.02])
        P = [H.at(*(r + np.array([s * (0.05 + 0.14 * f) * f ** 0.5 + 0.012 * math.sin(f * 6 + s), 0.27 * f, -0.13 * f + 0.022 * math.sin(f * 6.5)]))) for f in np.linspace(0, 1, 9)]
        av.plume(d, f"tstreamer{s}", "head", P, 0.026, av.look([(0, CRIMSONDK), (0.5, CRIMSON), (1, CRIMSONLT)], bars=[(0.86, 0.9, HEM)]), H.way(s, 0.2, 0.5), ((0, 0.7), (0.3, 0.85), (0.9, 1), (0.97, 0.7), (1, 0.05)), 0.01, n=9, surface="cloth")
    k.add("tknot", H.put(ell((0, R[1] * 1.07, -0.02), (0.036, 0.018, 0.022))), BRONZELT, "head", fuse=False, surface="metal")


def plate(k, tree):
    n, r = 17, 11; G = np.zeros((n, r, 3)); N = np.zeros((n, r, 3))
    for i, u in enumerate(np.linspace(-1, 1, n)):
        for j, v in enumerate(np.linspace(0, 1, r)):                        # v down from the collar to the waist's point
            z = 0.74 - 0.035 * (1 - u * u) + (0.505 - 0.74 + 0.03 * abs(u) ** 1.5) * v
            p, q = gl.cast(tree, u * (74 - 4 * v), z, -0.02)
            pec = 0.022 * math.exp(-((abs(u) - 0.36) / 0.24) ** 2 - ((v - 0.36) / 0.24) ** 2) - 0.008 * math.exp(-((v - 0.78) / 0.07) ** 2)
            G[i, j] = p + q * (0.03 + pec); N[i, j] = q
    for _ in range(3):                                                      # beaten smooth
        G[1:-1, 1:-1] = 0.5 * G[1:-1, 1:-1] + 0.125 * (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:])
    k.add("tplate", outward(lup.sheet(lambda u, v: G, n, r, 0.012)), BRONZE, "body", fuse=False, surface="metal")
    edge = [G[i, 0] for i in range(n)] + [G[-1, j] for j in range(1, r)] + [G[i, -1] for i in range(n - 2, -1, -1)] + [G[0, j] for j in range(r - 2, 0, -1)]
    edge = [p for i, p in enumerate(edge) if i % 2 == 0]; k.add("trim", outward(tube(edge + edge[:1], [0.0105] * (len(edge) + 1), seg=8, per=2)), BRONZELT, "body", fuse=False, surface="metal")
    k.add("tkeel", outward(tube([G[n // 2, j] + N[n // 2, j] * 0.006 for j in range(r)], [0.006, 0.009, 0.011, 0.012, 0.012, 0.012, 0.012, 0.011, 0.01, 0.008, 0.005], seg=8, per=2)), BRONZEDK, "body", fuse=False, surface="metal")
    for i in range(9):                                                      # the strips of leather under it, bronze at their ends
        f = 1 + i * (n - 3) / 8; a = int(f); p = G[a, -1] + (G[a + 1, -1] - G[a, -1]) * (f - a); q = N[a, -1]; o = unit(q[0], q[1], 0)
        av.plume(av.Dress(k, 0.0), f"tstrip{i}", "body", [p - o * 0.01, p + o * 0.012 - (0, 0, 0.045), p + o * 0.012 - (0, 0, 0.088)], 0.022, av.look([(0, CRIMSONDK), (1, CRIMSON)], bars=[(0.72, 1.01, BRONZELT)]), o, ((0, 1), (0.8, 1), (0.92, 0.8), (1, 0.4)), 0.012, surface="cloth")
    c, q = G[n // 2, 3], N[n // 2, 3]; e1 = unit(*np.cross((0, 0, 1.0), q)); e2 = np.cross(q, e1)            # the sun on it
    k.add("tsun", outward(tube([c + q * 0.004, c + q * 0.021], [0.03, 0.024], seg=16)), BRONZELT, "body", fuse=False, surface="metal")
    for i in range(10):
        a = math.tau * i / 10; w = e1 * math.cos(a) + e2 * math.sin(a)
        k.add(f"tray{i}", outward(tube([c + q * 0.014 + w * 0.026, c + q * 0.013 + w * 0.058], [0.0085, 0.0015], seg=6)), BRONZELT, "body", fuse=False, surface="metal")
    for s, i in ((1, n - 2), (-1, 1)):                                      # straps over the shoulders to the clasps
        P = [G[i, 0]]
        for x, y, z in ((0.125, -0.07, 0.79), (0.115, 0.02, 0.79), (0.105, 0.09, 0.745)):
            p, _, _, _ = tree.find_nearest((x * s, y, z)); p = np.array(p); P.append(p + unit(*(p - (0, 0, 0.66))) * 0.03)
        k.add(f"tstrap{s}", outward(tube(P, [0.014, 0.017, 0.017, 0.014], seg=8, per=4)), BRONZEDK, "body", fuse=False, surface="metal")
        k.add(f"tclasp{s}", ell(P[-1] + (0.008 * s, 0.014, 0), (0.034, 0.02, 0.034)), BRONZELT, "body", fuse=False, surface="metal")


def cape(k, tree):
    n, r = 29, 12; G = np.zeros((n, r, 3))
    for i, u in enumerate(np.linspace(-1, 1, n)):                           # each fold falls clear of the back and swings out over the tail
        a = 180 - 64 * u; e = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); R = 0.0
        for j, v in enumerate(np.linspace(0, 1, r)):
            z = 0.735 - 0.02 * u * u - (0.3 + 0.1 * u * u + 0.012 * math.sin(u * 13.5 + 2)) * v
            p, _ = gl.cast(tree, a, max(z, 0.45), 0.0); R = max(R + 0.004, float(p @ e) + 0.026)
            G[i, j] = e * (R + math.sin(u * 13.5 + 0.6) * (0.004 + 0.02 * v) + (0.09 - 0.05 * u * u) * v ** 2.2) + (0, 0, z)
    V, F = lup.sheet(lambda u, v: G, n, r, 0.012); V = np.array(V)
    gv = np.tile(np.tile(np.linspace(0, 1, r), n), len(V) // (n * r)); gu = np.tile(np.repeat(np.linspace(-1, 1, n), r), len(V) // (n * r))
    C = av.ramp(gv, [(0, CRIMSON), (0.5, CRIMSON), (0.88, CRIMSONLT), (0.89, HEM), (1, HEM)])
    C = av.mix(C, "#7A1620", 0.55 * np.clip(-np.sin(gu * 13.5 + 0.6), 0, 1) * np.clip(gv * 2, 0, 1) * (gv < 0.9))
    m.tint(k, "tcape", outward((V, F)), C, "body", surface="cloth")


def own(k):
    tree = lup.Fur(k, 0.0125, 4).tree
    crest(k, b.HEAD); plate(k, tree); cape(k, tree)


if __name__ == "__main__":
    src, out = args()
    variant("acviltor", "acviltor", src, out, skip=("cape0", "cape1", "back0", "back1", "back2", "breast2", "breast3", "breast4", "bib0"), own=own)
