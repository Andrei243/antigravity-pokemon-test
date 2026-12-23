# Turcanica (Carpathia No. 10024) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/turcanica.py -- <the export's Turcanica.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10024-Turcanica.jpg) and its brief (CP-dex-1-plateau.md, 24): the tall
# mountain ewe of the turcana breed. Its wool parts along the spine and falls in long waved strands, to the belly on its
# flanks, to the ground from neck and rump, where the ends curl away; curls on its crown over a long, proud, dark face with
# calm eyes; ears held out level, and over them long screw horns that rise, sink and flick out. Three woven bands of red
# and black lie over its back and end in tassels; a woven collar carries the bronze bell between two hanging ends.
# Lanita grown: the fleece, the legs, the bell and the horns' grooves are lanita.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, tri, unit, spline, outward, sibling, args

la = sibling("lanita")
ie, lu, Fleece, Lock, fall, tint, mix, tress, loft = la.ie, la.lu, la.Fleece, la.Lock, la.fall, la.tint, la.mix, la.tress, la.loft

RED, REDD, BLACK, CREAM = "#A8323A", "#7C2029", "#241A1D", "#EFE3CC"
VOXEL, SMOOTH, YAW = 0.0084, 3, -6


# ==== weaving ====================================================================================================================
def woven(u, s, w, period):
    """The turcana's own weave: a red ground between two dark selvedges, black lozenges with a pale heart, a pale fleck between
    them. u across (-1 to 1), s how far along in metres, w half the band's width."""
    x, c = np.abs(u), np.tile(srgb(RED), (len(u), 1)); y = np.abs(((s / period) % 1.0) - 0.5) * 2                       # y 0 at a lozenge's middle, 1 between two
    d = x / 0.74 + y / 0.72; c = mix(c, BLACK, smoothstep(0.04, -0.04, d - 1)); c = mix(c, RED, smoothstep(0.04, -0.04, d - 0.62)); c = mix(c, CREAM, smoothstep(0.05, -0.05, d - 0.34))
    e = x / 0.3 + (1 - y) / 0.17; c = mix(c, CREAM, smoothstep(0.08, -0.08, e - 1)); return mix(c, BLACK, smoothstep(0.82, 0.88, x))


def band(k, name, P, N, w, bone="body", period=0.074, thick=0.007, across=13, share=None, look=woven, step=0.0085, s0=0.0):
    """A woven band along places P with its face turned to N, w half its width, its pattern worked into its points."""
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(int(L[-1] / step), 6); s = np.linspace(0, L[-1], n)
    P = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1); N = np.stack([np.interp(s, L, N[:, i]) for i in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = np.cross(T, N); A /= np.linalg.norm(A, axis=1, keepdims=True); N = np.cross(A, T); u = np.linspace(-1, 1, across); G = P[:, None] + A[:, None] * (u * w)[None, :, None] + N[:, None] * (thick * (1 - 0.35 * u ** 4))[None, :, None]
    B = P[:, None] + A[:, None] * (np.array([-1.0, 0, 1]) * w)[None, :, None] - N[:, None] * thick * 0.3; V = np.concatenate([G.reshape(-1, 3), B.reshape(-1, 3)]); o = n * across; F = []
    for i in range(n - 1):
        F += [[i * across + j, i * across + j + 1, (i + 1) * across + j + 1, (i + 1) * across + j] for j in range(across - 1)] + [[o + i * 3 + j, o + (i + 1) * 3 + j, o + (i + 1) * 3 + j + 1, o + i * 3 + j + 1] for j in range(2)]
        F += [[i * across, (i + 1) * across, o + (i + 1) * 3, o + i * 3], [i * across + across - 1, o + i * 3 + 2, o + (i + 1) * 3 + 2, (i + 1) * across + across - 1]]
    for i, t in ((0, 1), (n - 1, -1)):
        r = [i * across + j for j in range(across)]; b = [o + i * 3 + j for j in range(3)]; F.extend([f[::t] for f in ([r[j + 1], r[j], b[0 if j < across // 2 else 2]] for j in range(across - 1))] + [[r[across // 2], b[0], b[1]][::t], [r[across // 2], b[1], b[2]][::t]])
    C = np.concatenate([look(np.tile(u, n), np.repeat(s + s0, across), w, period), np.tile(srgb(REDD), (n * 3, 1))]); tint(k, name, outward((V, F)), C, bone, share=share, surface="cloth"); return P, T, A, N


def tassel(k, name, p, d, a, w, L, bone="body", share=None, n=4):
    """A band's fringe: n thick red strands from its end p along d, spread across a, each under a dark knot."""
    d, a = unit(*d), unit(*a); f = np.cross(d, a); S, C = [], []
    for i in range(n):
        x = (i / (n - 1) * 2 - 1); q = np.array(p, float) + a * x * w * 0.72; g = w * 0.95 / n
        for shp, c in ((ell(q, (g * 1.25,) * 3, sub=2), BLACK), (tress([q, q + d * L * 0.4 + a * x * w * 0.1, q + d * L * (0.94 + 0.06 * (i % 2)) + a * x * w * 0.26], [g * 0.9, g * 1.25, g * 1.05], f, 0.8, seg=8, per=3)[0], RED if i % 2 else "#96293A")):
            S.append(outward(shp)); C.append(np.tile(srgb(c), (len(shp[0]), 1)))
    tint(k, name, lu.mu.join(S), np.concatenate(C), bone, share=share, surface="cloth")


# ==== the ewe ====================================================================================================================
# Skeleton: body (0, 0.02, 0.5), head (0, -0.27, 0.6), ears (+-0.06, -0.35, 0.75), legs (+-0.11, -0.18 and 0.2, 0.32).
T = ie.Turn(YAW)
low = lambda P: smoothstep(0.3, 0.02, P[:, 2])
SHARE = lambda P: {"body": 1 - 0.8 * low(P), "root": 0.8 * low(P)}


def head_frame(k):
    return lu.Frame(k, T(0.0, -0.335, 0.775), 0.077, yaw=-17, pitch=-6)


CAP = (0, 0.1, 0.72)                                 # the topknot's middle in the head's own measures (the Tale Form's crown stands on it)


def add_wool(k, tones):
    put = lambda V: T.put((V, 0))[0]
    rows = [(0, 0.06, 0.655, 0.012, 0.21, 0.22), (0, 0.06, 0.648, 0.07, 0.255, 0.26), (0, 0.06, 0.6, 0.135, 0.29, 0.29), (0, 0.055, 0.52, 0.176, 0.305, 0.31), (0, 0.05, 0.4, 0.196, 0.31, 0.325), (0, 0.05, 0.26, 0.207, 0.31, 0.342),
            (0, 0.05, 0.14, 0.222, 0.31, 0.378), (0, 0.05, 0.05, 0.255, 0.32, 0.45), (0, 0.05, 0.022, 0.31, 0.33, 0.54)]
    def hem(a):
        c = math.cos(math.radians(a)); return 0.985 if c < -0.55 else 0.86 if c < -0.3 else 0.76
    j = np.random.RandomState(4)
    L = fall(30, 0.0, lambda a: min(hem(a) + j.uniform(-0.06, 0.04), 1.0), 0.05, 0.025, 3, wave=(0.009, 0.015), long=(0.15, 0.2), tip=0.12, end=0.8, curl=(-0.05, 0.05))
    L += fall(18, 0.0, lambda a: hem(a) * j.uniform(0.6, 0.82), 0.045, 0.022, 5, a0=6, a1=366, over=0.013, wave=(0.011, 0.018), long=(0.14, 0.19), tip=0.12, end=0.85, lean=(-0.03, 0.03), curl=(-0.05, 0.05))
    L += fall(11, 0.0, (0.34, 0.5), 0.045, 0.021, 8, a0=15, a1=375, over=0.025, wave=(0.01, 0.017), long=(0.14, 0.19), tip=0.12, end=0.85, lean=(-0.04, 0.04))
    coat = Fleece(rows, L, nu=204, nv=64, qmin=0.62, put=put, tones=tones, occ=0.026, low=0.3).lay(k, "fleece", "body", share=SHARE)
    # from the neck: long strands down over the shoulders to the ground, shorter before the breast, shortest on the back
    rows = [(0, -0.265, 0.8, 0.03, 0.03, 0.03, 0), (0, -0.268, 0.775, 0.09, 0.07, 0.085, 10), (0, -0.272, 0.7, 0.13, 0.108, 0.13, 14), (0, -0.265, 0.6, 0.164, 0.128, 0.15, 12), (0, -0.25, 0.46, 0.196, 0.142, 0.165, 8), (0, -0.235, 0.3, 0.216, 0.15, 0.17, 4),
            (0, -0.23, 0.15, 0.235, 0.155, 0.175, 0), (0, -0.23, 0.05, 0.28, 0.17, 0.18, 0), (0, -0.23, 0.024, 0.35, 0.2, 0.19, 0)]
    def end(a):
        c = math.cos(math.radians(a)); return 0.7 if c > 0.72 else 0.8 if c > 0.5 else 0.985 if c > -0.12 else 0.74 if c > -0.5 else 0.42
    L = fall(22, 0.0, lambda a: end(a) + j.uniform(-0.04, 0.012), 0.051, 0.026, 11, wave=(0.011, 0.018), long=(0.15, 0.2), tip=0.13, end=0.85, curl=lambda a: 0.07 * (1 if math.sin(math.radians(a)) > 0 else -1) * (1 if math.cos(math.radians(a)) > 0.2 else -1))
    L += fall(13, 0.0, lambda a: end(a) * j.uniform(0.56, 0.8), 0.045, 0.022, 13, a0=10, a1=370, over=0.014, wave=(0.012, 0.019), long=(0.15, 0.19), tip=0.12, end=0.85, lean=(-0.03, 0.03), curl=(-0.05, 0.05))
    # the curls at the throat, short and round
    L += [Lock(a, 0.0, q, 0.036, 0.024, over=0.03, wave=0.004, long=0.1, tip=0.035, end=0.5, tone=t) for a, q, t in ((-62, 0.24, 0.3), (-40, 0.27, -0.4), (-20, 0.31, 0.5), (0, 0.33, 0.0), (20, 0.31, -0.5), (40, 0.27, 0.4), (62, 0.24, -0.2))]
    nod = lambda P: 0.6 * smoothstep(0.5, 0.74, P[:, 2])
    neck = Fleece(rows, L, nu=154, nv=68, qmin=0.36, put=put, tones=tones, occ=0.026, low=0.25)
    neck.lay(k, "mane", "body", share=lambda P: {"head": nod(P), "body": (1 - nod(P)) * (1 - 0.8 * low(P)), "root": 0.8 * low(P)})
    return coat, neck


def add_bands(k, coat, neck):
    for i, (a, q, w) in enumerate(((66, 0.66, 0.03), (96, 0.62, 0.031), (128, 0.68, 0.029))):
        for_ = lambda s, z, l: coat.at(a if s > 0 else 360 - a, z, l, soft=6)
        z = np.linspace(q, 0.02, 40); P = np.concatenate([for_(1, z, 0.006), for_(-1, z[::-1], 0.006)])
        for _ in range(6):
            P[1:-1] = (P[:-2] + P[1:-1] * 2 + P[2:]) / 4
        M = T(0, 0.05, 0.42); N = P - M; N[:, :2] -= np.outer((N[:, :2] @ T.way(0, 1, 0)[:2]), T.way(0, 1, 0)[:2]) * 0.8; N /= np.linalg.norm(N, axis=1, keepdims=True)
        P = P + N * 0.004; p, t, A, n = band(k, f"band{i}", P, N, w, share=SHARE)
        for e, s in ((0, -1), (-1, 1)):
            tassel(k, f"band{i}tassel{s}", p[e] + t[e] * s * 0.008 + n[e] * 0.004, t[e] * s + (0, 0, -0.6), A[e], w, 0.07, share=SHARE)
    # the collar, its two hanging ends, the bell between them
    a = np.linspace(-66, 66, 34); P = neck.at(a, 0.335 - 0.1 * np.abs(a / 66) ** 1.7, 0.004, soft=5) ; N = P - T(0, -0.24, 0.58); N /= np.linalg.norm(N, axis=1, keepdims=True)
    P -= N * (0.03 * np.abs(a / 66) ** 4)[:, None]; hang = lambda V: {"head": np.full(len(V), 0.35), "body": np.full(len(V), 0.65)}
    band(k, "collar", P, N, 0.021, period=0.052, share=hang); m = P[17]; f = T.way(0, -1, 0.0); x = T.way(1, 0, 0)
    for s in (1, -1):
        q = m + x * s * 0.044 + f * 0.012; Q = np.array([q + (0, 0, 0.004), q + x * s * 0.012 + f * 0.012 - (0, 0, 0.05), q + x * s * 0.02 + f * 0.008 - (0, 0, 0.115)]); Q = spline(Q, per=8)
        p, t, A, n = band(k, f"end{s}", Q, np.tile(unit(*(f + x * s * 0.15)), (len(Q), 1)), 0.023, period=0.056, share=hang); tassel(k, f"end{s}tassel", p[-1] + t[-1] * 0.006, t[-1], A[-1], 0.023, 0.05, share=hang)
    c = m + f * 0.034 + (0, 0, -0.012); la.bell(k, "bell", c, unit(*(f * 0.1 + (0, 0, -1))), 0.1, 0.043, "body", share=hang)
    R = [c + unit(*(f * 0.1 + (0, 0, -1))) * 0.052 + (x * math.sin(t) + f * math.cos(t)) * 0.0335 for t in np.linspace(0, 2 * math.pi, 40)]
    band(k, "bellband", np.array(R), np.array([p - c + (0, 0, 0.052) for p in R]), 0.013, period=0.034, thick=0.004, across=11, share=hang)


def add_head(k, F, tones):
    F.add("skull", ell((0, 0.05, 0.05), (0.9, 1.0, 1.0)), la.FACE)
    F.add("neck", tube([(0, 0.4, -0.3), (0, 1.0, -1.4)], [0.8, 1.0]), la.FACE)
    F.add("face", loft([((0, -0.3, 0.12), 0.82, 0.95, 0.55), ((0, -0.72, -0.18), 0.66, 0.78, 0.46), ((0, -1.12, -0.55), 0.53, 0.58, 0.4), ((0, -1.42, -0.88), 0.49, 0.46, 0.36), ((0, -1.58, -1.08), 0.42, 0.36, 0.28)], (0, -0.55, 0.8)), la.FACE)
    F.add("jaw", ell((0.36, -0.36, -0.55), (0.38, 0.5, 0.5), rot=(35, 0, 0)), la.FACE, both=True)
    F.add("brow", ell((0.52, -0.62, 0.36), (0.3, 0.26, 0.14), rot=(0, 14, 0)), la.FACE, both=True)
    F.add("lip", ell((0.19, -1.52, -1.24), (0.26, 0.25, 0.19)), la.FACE2, both=True)
    F.add("chin", ell((0, -1.36, -1.38), (0.25, 0.24, 0.15)), la.FACE2)
    fur = lu.Fur(k, VOXEL, SMOOTH, 1)
    F.add("nose", outward(ell((0, -1.8, -1.02), (0.24, 0.1, 0.13), sub=3, deform=lambda V: V * np.stack([1 + 0.5 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), la.NOSE, fuse=False, surface="skin")
    la.lips(k, F, fur.tree, split=(-1.18, -1.27, -1.36), line=((0.0, -1.36), (0.14, -1.42), (0.3, -1.4), (0.44, -1.28)))
    for s in (1, -1):
        b = "earR" if s > 0 else "earL"; n = F.way((s * 0.05, -0.85, 0.45))
        A = [(s * x, y, z) for x, y, z in ((0.8, 0.12, 0.2), (1.25, 0.02, 0.16), (1.75, -0.08, -0.02), (2.2, -0.12, -0.3))]
        k.add(f"ear{s}", tress([F.at(p) for p in A], [q * F.g for q in (0.2, 0.36, 0.38, 0.03)], n, 0.4, seg=14)[0], la.FACE, b, fuse=False)
        k.add(f"earin{s}", tress([F.at(p) + n * 0.075 * F.g for p in A], [q * F.g for q in (0.1, 0.22, 0.23, 0.01)], n, 0.42, seg=12)[0], la.EARIN, b, fuse=False)
        P = [(s * x, y, z) for x, y, z in ((0.45, 0.1, 0.9), (0.9, 0.22, 1.46), (1.65, 0.34, 1.78), (2.42, 0.32, 1.5), (2.88, 0.08, 0.86), (3.28, -0.18, 0.36), (3.95, -0.3, 0.24), (4.6, -0.26, 0.42), (5.0, -0.2, 0.62))]
        la.ram(k, f"horn{s}", [F.at(p) for p in P], [q * F.g for q in (0.44, 0.48, 0.47, 0.43, 0.37, 0.3, 0.21, 0.12, 0.03)], "head", rings=17, upto=0.82)
    # curls on the crown, three falls of them, the lowest over the brow
    x, y, z = CAP; rows = [(0, y, 1.5, 0.08, 0.08, 0.08), (0, y, 1.46, 0.4, 0.42, 0.42), (0, y, 1.26, 0.76, 0.82, 0.8), (0, y, 0.92, 0.92, 1.0, 0.98), (0, y, 0.52, 0.94, 1.02, 1.05), (0, y, 0.1, 0.9, 0.95, 1.05)]
    L = [Lock(a + d, q0, q, 0.31, 0.3, over=o, tip=0.3, end=0.5, tone=t, wave=0.05, long=0.9) for n, q0, q, o, d in ((9, 0, 0.78, 0.0, 0), (8, 0, 0.53, 0.14, 22), (5, 0, 0.27, 0.26, 10)) for a, t in ((360 * i / n, (i * 0.7) % 1.6 - 0.8) for i in range(n))]
    Fleece(rows, L, nu=108, nv=40, qmin=0.6, put=lambda V: V * F.g @ F.M.T + F.c, tones=tones, occ=0.2, low=0.1, line=0.8).lay(k, "curls", "head")


def turcanica(src, out, tones=la.WOOL, own=None):
    """The ewe, her fleece in tones; own(k, F) adds a form's own things (F the head's frame)."""
    k = Kit(src, coat="fur")
    for s, b, fy, hy in ((1, "R", 0.03, -0.02), (-1, "L", -0.035, 0.03)):
        for tag, y, d in (("leg", -0.235, fy), ("hind", 0.19, hy)):
            la.leg(k, T, f"{tag}{b}", s, [(0.105, y, 0.36, 0.05, 0.06, 0.06), (0.106, y + d * 0.4, 0.26, 0.042, 0.047, 0.05), (0.107, y + d * 0.7, 0.19, 0.036, 0.041, 0.04), (0.108, y + d * 0.9, 0.12, 0.031, 0.034, 0.035), (0.108, y + d, 0.068, 0.034, 0.036, 0.037)], 0.044, (0.108, y + d), f"{tag}{b}", h=0.056, tufts=False)
    F = head_frame(k)
    add_head(k, F, tones)
    coat, neck = add_wool(k, tones)
    add_bands(k, coat, neck)
    if own:
        own(k, F)
    la.build(k, None, voxel=VOXEL, smooth=SMOOTH, band=0.004, wband=0.03)
    lu.eyes(k, F, (0.56, -0.76, 0.06), (0.72, -0.68, 0.16), (0.33, 0.29), ie.ALMOND, la.black_eye("#C6988A", "#8A6052"), la.FACE, la.LINE, up=(0, 0, 1), line=0.18, lift=0.0042)
    k.export(out)


if __name__ == "__main__":
    turcanica(*args())
