# Lapinova (No. 2428 of our own, grown from Lopunny) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lapinova.py -- <the export's Lapinova.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2428-Lapinova.jpg): Lopunny grown tall and quiet: a brown rabbit
# with cream round its eyes, on its muzzle and in a ragged panel from its throat down its front, crossed by a brown
# chevron; great shaggy cream leg-warmers from the knee to the foot; cream forearms; and its ears, which rise, fold over
# and fall as long ribbons, brown with a cream band down the middle, one length sweeping in behind its hips, the other
# waving down beside its legs to a dark forked end.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, frames, boxy, outward, on_ell, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady = sibling("tripluma").steady
lick = sibling("kirinine").lick
lay_eyes = sibling("pincerex").lay_eyes
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
share = sibling("carillone").share

BROWN, DARK, LIGHT, CREAM, CREAM2, CREAM3 = "#8E583C", "#673A25", "#A26A49", "#F4DFB2", "#ECD5A3", "#F8E7C0"
LINING, INK, IRIS, NOSE, WHITE = "#D9B49A", "#2A1610", "#7A4E3E", "#8C5448", "#FCF8F2"

H, HR = np.array([0, -0.012, 0.965]), np.array([0.106, 0.104, 0.1])


def jaw(V):
    V = boxy(2.2)(V).copy()
    V[:, 0] *= 1 - 0.3 * np.clip(-V[:, 2], 0, 1) ** 1.2
    return V


def add_body(b):
    b.add("head", ell(H, HR, deform=jaw), BROWN, "head")
    b.add("snout", ell(H + (0, -0.076, -0.042), (0.052, 0.05, 0.04)), BROWN, "head")
    b.add("chinpad", ell(H + (0, -0.09, -0.066), (0.03, 0.03, 0.022)), CREAM, "head")
    b.add("pad", ell(H + (0.02, -0.108, -0.045), (0.027, 0.026, 0.022)), CREAM, "head", mirror=True)
    b.add("neck", tube([(0, 0.008, 0.79), (0, 0.0, 0.9)], [0.047, 0.043]), BROWN, "head")
    # a dancer's trunk: a light chest, a drawn waist, round hips
    b.add("chest", ell((0, 0.0, 0.755), (0.089, 0.068, 0.08)), BROWN, "body")
    b.add("breast", ell((0, -0.026, 0.735), (0.074, 0.052, 0.05)), BROWN, "body")
    b.add("waist", ell((0, 0.003, 0.655), (0.064, 0.053, 0.08)), BROWN, "body")
    b.add("hips", ell((0, 0.012, 0.555), (0.104, 0.08, 0.075)), BROWN, "body")
    b.add("shoulder", ell((0.082, 0.0, 0.79), (0.037, 0.037, 0.036)), BROWN, "arm{s}", mirror=True)
    # strong thighs into the leg-warmers
    b.add("thigh", tube([(0.057, 0.012, 0.54), (0.07, 0.004, 0.45), (0.079, -0.002, 0.35), (0.082, 0.002, 0.28)], [0.072, 0.07, 0.054, 0.046]), BROWN, "leg{s}", mirror=True)
    b.add("warmer", tube([(0.083, 0.004, 0.3), (0.089, 0.004, 0.2), (0.094, 0.0, 0.1), (0.095, -0.004, 0.075)], [0.054, 0.069, 0.08, 0.072]), CREAM, "leg{s}", mirror=True)
    b.add("foot", ell((0.1, -0.068, 0.03), (0.045, 0.062, 0.031)), DARK, "leg{s}", mirror=True)
    for i, x in enumerate((-0.026, 0.0, 0.026)):
        b.add(f"toe{i}", ell((0.101 + x, -0.115 + 8 * x * x, 0.021), (0.0165, 0.024, 0.0185), sub=3), CREAM2, "leg{s}", mirror=True)
    # a scut standing up behind, its tip cream
    b.add("scut", ell((0, 0.108, 0.57), (0.037, 0.04, 0.046), rot=(-28, 0, 0)), BROWN, "tail")
    b.add("scuttip", ell((0, 0.142, 0.608), (0.031, 0.03, 0.036), rot=(-28, 0, 0)), CREAM, "tail")


def add_arms(b):
    b.add("arm", tube([(0.086, 0.0, 0.795), (0.122, 0.012, 0.715), (0.146, 0.008, 0.64)], [0.033, 0.0285, 0.026]), BROWN, "arm{s}", mirror=True)
    b.add("fore", tube([(0.146, 0.008, 0.64), (0.163, -0.022, 0.58), (0.179, -0.05, 0.53)], [0.0265, 0.0265, 0.023]), CREAM, "arm{s}", mirror=True)
    p = np.array([0.187, -0.062, 0.502])
    b.add("palm", ell(p, (0.021, 0.025, 0.031), rot=(20, 0, -10)), CREAM, "arm{s}", mirror=True)
    for i, (x, y, L) in enumerate(((0.003, -0.02, 0.048), (0.008, -0.006, 0.054), (0.008, 0.009, 0.048))):
        q = p + (x, y, -0.016); b.add(f"digit{i}", outward(tube([q, q + (0.004, -0.008, -L * 0.55), q + (0.004, -0.022, -L)], [0.0105, 0.0095, 0.007], seg=8, per=3)), CREAM, "arm{s}", fuse=False, mirror=True)
    q = p + (-0.012, -0.018, 0.004); b.add("thumb", outward(tube([q, q + (-0.012, -0.012, -0.018), q + (-0.014, -0.02, -0.036)], [0.0105, 0.0095, 0.007], seg=8, per=3)), CREAM, "arm{s}", fuse=False, mirror=True)
    # the glove's ragged top: tongues of cream up the brown arm, and a tuft that hangs from the wrist
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.4; o = np.array([math.cos(a), math.sin(a), 0]); c = np.array([0.15, 0.002, 0.625])
        d = unit(-0.28, 0.12, 1.0)
        b.add(f"cuff{i}", lick([c + o * 0.021 - d * 0.03, c + o * 0.0285, c + o * 0.029 + d * 0.028, c + o * 0.027 + d * (0.05 + 0.014 * (i % 2))], [0.011, 0.014, 0.0105, 0.0015], o, 0.5), CREAM, "arm{s}", fuse=False, mirror=True)
    for i, (dx, dy, L) in enumerate(((0.012, 0.024, 0.075), (0.026, 0.012, 0.062), (-0.004, 0.028, 0.06))):
        c = np.array([0.17, -0.03, 0.555]) + (dx, dy, 0)
        b.add(f"wristtuft{i}", lick([c - (dx * 0.6, dy * 0.6, -0.012), c + (0.004, 0.004, -L * 0.3), c + (0.008, 0.008, -L * 0.7), c + (0.02, 0.012, -L)], [0.012, 0.0165, 0.012, 0.0015], (dx, dy, 0), 0.6), (CREAM, CREAM2)[i % 2], "arm{s}", fuse=False, mirror=True)


def add_warmers(b):
    """The leg-warmers' coat: four rings of locks lying down the shin, each over the next, the lowest over the foot."""
    n = 0
    axis = lambda z: np.array([np.interp(z, [0.075, 0.1, 0.2, 0.3], [0.095, 0.094, 0.089, 0.083]), 0.002, z])
    rad = lambda z: np.interp(z, [0.0, 0.1, 0.2, 0.3], [0.079, 0.08, 0.069, 0.054])
    for r, (z, count, L, w) in enumerate(((0.128, 13, 0.112, 0.0265), (0.19, 12, 0.115, 0.026), (0.25, 11, 0.11, 0.024), (0.305, 10, 0.105, 0.0225))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / count + 0.1 * math.sin(i * 3 + r); o = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-o[1], o[0], 0])
            zz = z + 0.012 * math.sin(i * 2.4 + r); l = L * (1 + 0.16 * math.sin(i * 1.7 + 2 * r)); k = 0.012 * math.sin(i * 2.9 + r)
            at = lambda f, out_, sw=0.0: axis(max(zz - l * f, 0.02)) + o * (rad(max(zz - l * f, 0.02)) + out_) + s * sw
            top = [at(-0.18, -0.02), at(0.2, 0.002, k * 0.4), at(0.6, 0.006, -k * 0.5), at(1.0, 0.012, k)]
            tone = (CREAM, CREAM3, CREAM2, CREAM)[(i * 3 + r) % 4]
            b.add(f"fur{n}", lick(top, [w * 0.8, w, w * 0.72, 0.0015], o, 0.42), tone, "leg{s}", fuse=False, mirror=True, surface="fur"); n += 1
    for i in range(8):                                    # the ragged top, tongues of it standing up over the brown knee
        a = 2 * math.pi * i / 8 + 0.3; o = np.array([math.cos(a), math.sin(a), 0]); c = axis(0.3)
        b.add(f"knee{i}", lick([c + o * 0.042 - (0, 0, 0.02), c + o * 0.0535 + (0, 0, 0.012), c + o * (0.058) + (0, 0, 0.034 + 0.012 * (i % 2)), c + o * 0.068 + (0, 0, 0.05 + 0.014 * (i % 2))], [0.016, 0.019, 0.012, 0.0015], o, 0.5), CREAM, "leg{s}", fuse=False, mirror=True)


# ---- the ears --------------------------------------------------------------------------------------------------------------
def band(b, name, pts, wide, cream, bone, face, twist=None, n=64, thick=0.013, ragged=0.09, flip=1.0):
    """A ribbon with a cream band down its middle whose edges are its own: cream gives the band's half width at each point
    as a share of the ribbon's; its ends run out in points."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); g = lambda q: np.interp(t, np.linspace(0, 1, len(q)), q)
    W = np.maximum(g(wide) / 2, 7e-4); T, A, B = frames(L, face=face)
    if twist is not None:
        w = np.radians(g(twist))[:, None]; A, B = A * np.cos(w) + B * np.sin(w), B * np.cos(w) - A * np.sin(w)
    c = np.clip(g(cream), 0.0, 0.9); c = np.where(c > 0.02, np.clip(c + ragged * np.sin(t * 47) * (c < 0.5), 0.012, 0.9), 0.004)
    m = 9; V, C = [], []
    for side in (1, -1):
        for i in range(n):
            q = c[i]; mid = 0.1 * flip
            for j, u in enumerate((-1, -0.9, mid - q - 0.012, mid - q, mid, mid + q, mid + q + 0.012, 0.9, 1)):
                u = float(np.clip(u, -1, 1)); V.append(L[i] + A[i] * W[i] * u + B[i] * (W[i] * 0.2 * (1 - u * u) + side * thick / 2 * (1 - 0.45 * abs(u) ** 4)))
                C.append(srgb(CREAM) if j in (3, 4, 5) and q > 0.01 else srgb(DARK) if j in (0, 8) else srgb(BROWN if side > 0 else DARK) * (1.0 if j < 5 else 0.82))
    o = n * m; F = []
    for i in range(n - 1):
        for j in range(m - 1):
            a = i * m + j; F += [[a, a + 1, a + m + 1, a + m], [o + a, o + a + m, o + a + m + 1, o + a + 1]]
        a = i * m; F += [[a, a + m, o + a + m, o + a], [a + m - 1, o + a + m - 1, o + a + 2 * m - 1, a + 2 * m - 1]]
    e = (n - 1) * m
    F += [[j, o + j, o + j + 1, j + 1] for j in range(m - 1)] + [[e + j, e + j + 1, o + e + j + 1, o + e + j] for j in range(m - 1)]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.array(C), fuse=False, surface="fur")
    return L, A


def add_ears(b):
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1]); bone = "ear" + sd; Q = lambda P: [np.array(p, float) * m for p in P]
        # the ear itself: broad, standing a little out, folding over at its top
        P = Q([(0.05, 0.016, 1.03), (0.074, 0.014, 1.1), (0.1, 0.02, 1.18), (0.13, 0.036, 1.222), (0.158, 0.05, 1.2), (0.172, 0.06, 1.165)])
        L = spline(P, n=30); W = np.interp(np.linspace(0, 1, 30), np.linspace(0, 1, 6), [0.03, 0.042, 0.043, 0.04, 0.036, 0.024])
        V, F = tube(L, W, seg=16, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); ax = unit(0.15 * s, -1, 0.3)
        V = V - np.outer(((V - L[j]) @ ax) * 0.55, ax)
        T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(ax, T); u = ((V - L[j]) * S[j]).sum(1) / W[j] * s
        front = (V - L[j]) @ ax > 0.0
        C = np.where((u[:, None] > 0.55) | (u[:, None] < -0.62), srgb(DARK), srgb(BROWN)); C = np.where(((front) & (np.abs(u) < 0.6) & (j > 2) & (j < 15))[:, None], srgb(LINING), C); C = np.where(((front) & (np.abs(u + 0.05) < 0.3) & (j > 3) & (j < 14))[:, None], srgb(CREAM), C)
        b.add("ear" + sd, outward((V, F)), None, bone, tint=C, fuse=False)
        # its first length: falls broad beside the body, sweeps in under itself and away behind the hips
        band(b, "sweep" + sd, Q([(0.118, 0.026, 1.216), (0.155, 0.05, 1.205), (0.198, 0.076, 1.08), (0.243, 0.1, 0.93), (0.292, 0.11, 0.77), (0.305, 0.118, 0.62), (0.255, 0.128, 0.505), (0.165, 0.15, 0.47), (0.085, 0.17, 0.52), (0.04, 0.17, 0.61)]),
             [0.06, 0.088, 0.116, 0.142, 0.16, 0.144, 0.112, 0.092, 0.072, 0.02], [0.0, 0.0, 0.3, 0.42, 0.4, 0.36, 0.44, 0.4, 0.3, 0.0], bone, (0.0, -1, 0.12), flip=s)
        # its second: parts from it at the chest and waves down past the knee to a forked end
        E = Q([(0.245, 0.09, 0.9), (0.305, 0.07, 0.78), (0.348, 0.045, 0.66), (0.345, 0.022, 0.54), (0.285, 0.006, 0.45), (0.25, -0.006, 0.36), (0.285, -0.014, 0.27), (0.335, -0.01, 0.2)])
        L, A = band(b, "wave" + sd, E, [0.03, 0.068, 0.084, 0.086, 0.08, 0.076, 0.08, 0.072], [0.0, 0.3, 0.44, 0.5, 0.36, 0.5, 0.3, 0.0], bone, (0.0, -1, 0.05), flip=s)
        d = unit(*(L[-1] - L[-4])); a = A[-1] * (1 if A[-1][0] * s > 0 else -1); p = L[-1]
        for i, (off, q, l) in enumerate(((0.015, 0.55, 0.12), (-0.015, -0.25, 0.1))):
            e = unit(*(d + a * q)); r = p + a * off
            b.add(f"fork{sd}{i}", lick([r - d * 0.05, r + d * 0.006, r + e * l * 0.55, r + e * l + a * 0.03 * q / abs(q)], [0.012, 0.0215, 0.0155, 0.0015], (0, 1, 0), 0.42), DARK, bone, fuse=False)
        for i in range(3):                                # fur where the ear leaves the head
            c = np.array([0.062 * s, -0.012 + 0.018 * i, 1.03]); d = unit(0.9 * s, 0.1 * (i - 1), 0.25)
            b.add(f"eartuft{sd}{i}", lick([c - d * 0.02, c + d * 0.015, c + d * 0.045 + (0, 0, 0.006)], [0.013, 0.014, 0.0015], (0, 1, 0), 0.55), BROWN, "head", fuse=False)


def add_marks(b, tree):
    """The cream panel down the front, its edges in points, and the brown chevron over it."""
    ray = lambda u, v: (np.array([math.sin(u / 0.08), -math.cos(u / 0.08), 0]) * 0.17 + np.array([0, 0.005, v]), -np.array([math.sin(u / 0.08), -math.cos(u / 0.08), 0]))
    at = caster(tree, ray); st = dict(fuse=False)
    half = [(0.02, 0.9), (0.028, 0.86), (0.036, 0.828), (0.056, 0.812), (0.05, 0.8), (0.07, 0.785), (0.062, 0.772), (0.08, 0.752), (0.077, 0.725), (0.06, 0.7), (0.05, 0.675), (0.055, 0.66), (0.044, 0.645), (0.044, 0.61), (0.054, 0.585), (0.046, 0.574), (0.05, 0.552), (0.036, 0.535), (0.028, 0.512), (0.012, 0.5)]
    b.add("panel", cutout(at, half + [(-u, v) for u, v in half[::-1]], 0.005, 0.012, 0.014), CREAM, "body", **st)
    che = [(0.0, 0.735), (0.022, 0.755), (0.045, 0.768), (0.066, 0.771), (0.084, 0.763), (0.078, 0.752), (0.056, 0.748), (0.066, 0.737), (0.04, 0.725), (0.02, 0.703), (0.0, 0.672)]
    b.add("chevron", cutout(at, che + [(-u, v) for u, v in che[-2:0:-1]], 0.0085, 0.012, 0.014), BROWN, "body", **st)


def add_face(b, tree):
    st = dict(fuse=False)
    for s in (1, -1):
        n = unit(0.5 * s, -0.86, 0.06); side = np.array([0.86 * s, 0.5, 0]); c = H + np.array([0.056 * s, -0.082, 0.014])
        at = caster(tree, lambda u, v, n=n, side=side, c=c: (c + side * u + np.array([0, 0, v]) + n * 0.1, -n))
        O = spline([(u, v, 0) for u, v in ((-0.037, -0.036), (-0.041, -0.004), (-0.03, 0.03), (0.0, 0.047), (0.034, 0.04), (0.05, 0.016), (0.043, -0.008), (0.012, -0.03))], per=4, closed=True)[:, :2]
        b.add(f"eyepatch{s}", cutout(at, [tuple(q) for q in O], 0.003, 0.009, 0.014), CREAM, "head", **st)
        b.add(f"browmark{s}", cutout(at, [(-0.026, 0.041), (-0.02, 0.05), (0.004, 0.0565), (0.028, 0.0535), (0.05, 0.039), (0.026, 0.047), (0.004, 0.0485)], 0.0055, 0.009, 0.012), "#4E2A1E", "head", **st)
    b.add("nose", outward(ell(H + (0, -0.128, -0.022), (0.0165, 0.011, 0.0105), sub=3)), NOSE, "head", **st)
    front = caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    for s in (1, -1):
        P = [(0.0, H[2] - 0.036), (0.002, H[2] - 0.052), (0.016, H[2] - 0.0635), (0.034, H[2] - 0.059), (0.046, H[2] - 0.048)]
        L = spline([(u * s, v, 0) for u, v in P], per=4)[:, :2]; Q = front(L[:, 0], L[:, 1], np.zeros(len(L)))
        b.add(f"smile{s}", outward(tube(Q, [0.0032] * len(Q), seg=6, per=1)), "#5A3024", "head", **st)
    for i, (y, z, L) in enumerate(((0.0, -0.03, 0.045), (0.02, -0.05, 0.04), (-0.012, -0.055, 0.032))):          # the cheek's fur
        c = H + np.array([0.086, 0.02 + y, z]); d = unit(0.7, 0.25, -0.55)
        b.add(f"cheekfur{i}", lick([c - d * 0.02, c + d * 0.01, c + d * L], [0.014, 0.015, 0.0015], (0, 1, 0.2), 0.6), BROWN, "head", fuse=False, mirror=True)
    for i, (dx, dz) in enumerate(((0.03, 0.022), (0.036, 0.006))):                                   # lashes at the outer corner
        c = H + np.array([0.0945, -0.058, 0.03 - 0.008 * i])
        b.add(f"lash{i}", lick([c - (0.012, -0.002, 0.004), c + (0.007, 0.002, dz * 0.4), c + (dx * 0.7, 0.012, dz)], [0.005, 0.0055, 0.001], (0, 1, 0), 0.7), INK, "head", fuse=False, mirror=True)


EYE = [(-1.0, -0.72), (-0.75, -0.1), (-0.3, 0.42), (0.25, 0.7), (0.72, 0.74), (1.0, 0.56), (0.86, -0.05), (0.5, -0.58), (0.0, -0.82), (-0.5, -0.9)]


def look(u, v):
    c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u - 0.06) / 0.52, (v + 0.08) / 0.74)
    c[q < 1] = srgb(IRIS); c[(q < 1) & (v < -0.3)] = srgb("#A8755A"); c[q < 0.52] = srgb(INK)
    c[np.hypot((u + 0.12) / 0.14, (v - 0.12) / 0.17) < 1] = 1
    lid = np.interp(u, [-1, -0.75, -0.3, 0.25, 0.72, 1], [-0.72, -0.1, 0.42, 0.7, 0.74, 0.56]); c[v > lid - 0.13] = srgb(INK)
    return c


def lapinova(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0085)
    add_marks(b, tree); add_face(b, tree)
    add_arms(b); add_warmers(b); add_ears(b)
    parts = [dict(q) for q in k.parts if not q["fuse"]]
    ob = b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.026)
    up = lambda P: np.clip((P[:, 2] - 0.42) / 0.6, 0, 1)
    for sd in "RL":                                       # the ribbons hang from the ear and follow the body lower down
        share(b, ob, parts, ("sweep" + sd, "wave" + sd, "fork" + sd), {"ear" + sd: up, "body": lambda P: 1 - up(P)})
    share(b, ob, parts, ("panel",), {"head": lambda P: np.clip((P[:, 2] - 0.8) / 0.06, 0, 1), "body": lambda P: 1 - np.clip((P[:, 2] - 0.8) / 0.06, 0, 1)})
    E = []
    for s in (1, -1):
        n = unit(0.5 * s, -0.86, 0.05); h = tree.ray_cast(Vector(H + np.array([0.058 * s, -0.082, 0.004]) + n * 0.1), Vector(-n))[0]
        E.append((steady(k, np.array(h), n, reach=0.0028), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0405, 0.0315), EYE, look, CREAM, INK, rimwide=1.14, line=0.24, lift=0.004))
    k.export(out)


if __name__ == "__main__":
    lapinova(*args())
