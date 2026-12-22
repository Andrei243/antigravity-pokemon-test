# Zorila, the brother of dawn (Carpathia No. 10248), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py), on its eldest brother's frame (murgila.py, through sibling("murgila")):
#   blender --background --factory-startup --python sculpts/zorila.py -- <the export's Zorila.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10248-Zorila.jpg) and its brief: a stag of the first light, slight
# and quick: a small deep body, legs as thin as reeds with the hocks well back, a long neck carried high and a fine
# head. Its coat is grey at the feet as the ground is before sunrise, rose over the flanks and gold along the back, with
# pale scrolls on haunch and shoulder. From the nape a mane of morning light streams down and away in waving locks, rose
# to coral to gold, each drawn out to a curled point, and the tail is the same light thrown up, over and down behind.
# Antlers of light branch over it, and the morning star hangs by a thread from one of their tines. The dew that falls
# from its hooves is a drawn effect and is left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, slab, srgb, smoothstep, unit, spline, outward, sibling, args

m = sibling("murgila")
inlay = sibling("kirinine").inlay
mix, ramp = m.mix, m.ramp

ROSE, ROSED, GOLD, CREAM, GREY, GREYD = "#DFA79E", "#C48F8C", "#FFCF8E", "#F9DCC0", "#8D878C", "#77757C"
FACE, BROW, MUZZLE, NOSE, EAR, EARIN, HOOF, INK = "#E6B09A", "#F6BC90", "#F2D3C2", "#7A565C", "#A88A8C", "#E6B4B2", "#D09E9A", "#4A2A2E"
SCROLL = "#FFEBD2"
PINK, CORAL, PEACH, SUN = "#F07F9E", "#EE7058", "#FC9C62", "#FFD078"
STARG, STARH = "#FFC640", "#FFF3B8"

ROWS = ((-0.275, 0.615, 0.05, 0.085, 0.085), (-0.24, 0.61, 0.072, 0.116, 0.112), (-0.165, 0.605, 0.085, 0.133, 0.128), (-0.06, 0.605, 0.091, 0.134, 0.124), (0.06, 0.615, 0.09, 0.115, 0.112),
        (0.14, 0.625, 0.088, 0.103, 0.111), (0.21, 0.63, 0.085, 0.105, 0.108), (0.262, 0.635, 0.07, 0.092, 0.088))
SX = 0.06
HEAD = m.Head((-0.014, -0.262, 1.03), 24, 30, 1.12)
FACE_ROWS = ((0.03, 0.036, 0.04, 0.03), (-0.01, 0.051, 0.055, 0.043), (-0.052, 0.052, 0.058, 0.043), (-0.088, 0.043, 0.05, 0.034), (-0.118, 0.034, 0.041, 0.027), (-0.142, 0.031, 0.034, 0.025), (-0.158, 0.028, 0.028, 0.023))
EYE, NRM, HALF = (0.05, -0.05, 0.012), (0.88, -0.42, 0.18), (0.037, 0.032)


def add_body(k):
    m.trunk(k, ROWS)
    fore, hind = m.grown(m.FORE, 0.8, 0.82), m.grown(m.HIND, 0.84, 0.82)
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"blade{b}", ell((s * 0.058, -0.17, 0.6), (0.038, 0.066, 0.13), rot=(-18, s * 5, 0)), ROSE, f"leg{b}")
        k.add(f"haunch{b}", ell((s * 0.056, 0.185, 0.6), (0.046, 0.1, 0.125), rot=(18, s * 4, 0)), ROSE, f"hind{b}")
    # at rest and listening: the forelegs side by side, one hind foot set back
    for s, b, fy, hy in ((1, "R", -0.165, 0.27), (-1, "L", -0.215, 0.15)):
        m.shank(k, f"fore{b}", s, (-0.18, 0.51), (fy, 0.0), 0.236, 0.192, -1, SX, SX * 0.98, fore, f"leg{b}", ROSE, pastern=0.024)
        m.shank(k, f"hind{b}", s, (0.165, 0.52), (hy, 0.0), 0.244, 0.226, 1, SX, SX * 1.04, hind, f"hind{b}", ROSE, pastern=0.024)
        m.cloven(k, f"hoof{b}", s * SX * 0.98, fy, 0.034, 0.045, HOOF, f"leg{b}")
        m.cloven(k, f"hhoof{b}", s * SX * 1.04, hy, 0.034, 0.045, HOOF, f"hind{b}")


def spiral(cy, cz, r0, r1, a0, turns, hand, n=30):
    q = np.linspace(0, 1, n); th = math.radians(a0) + hand * q * turns * 2 * math.pi; r = r0 + (r1 - r0) * q
    return np.stack([cy + r * np.cos(th), cz + r * np.sin(th)], 1)


def add_scrolls(k, tree):
    line = lambda pts, n=26: spline([(*p, 0) for p in pts], n=n)[:, :2]
    fat = lambda n, w: np.maximum(w * np.sin(np.pi * np.linspace(0.06, 1, n)) ** 0.6, 0.0008)
    for i, (L, w, b) in enumerate(((spiral(0.2, 0.635, 0.006, 0.05, 200, 1.35, -1), 0.0068, "hind{s}"), (spiral(0.155, 0.555, 0.005, 0.034, 20, 1.2, 1), 0.0058, "hind{s}"),
                                   (line(((0.225, 0.58), (0.24, 0.54), (0.225, 0.495), (0.19, 0.47))), 0.0058, "hind{s}"),
                                   (line(((0.16, 0.7), (0.09, 0.7), (0.03, 0.665), (-0.03, 0.655), (-0.07, 0.685), (-0.1, 0.705))), 0.0068, "body"), (line(((0.08, 0.67), (0.03, 0.64), (-0.03, 0.63), (-0.075, 0.655))), 0.0052, "body"),
                                   (spiral(-0.165, 0.6, 0.006, 0.043, 330, 1.3, 1), 0.0066, "leg{s}"), (line(((-0.115, 0.635), (-0.105, 0.58), (-0.13, 0.525), (-0.165, 0.505))), 0.006, "leg{s}"))):
        inlay(k, tree, f"scroll{i}", L, fat(len(L), w), SCROLL, b, thick=0.006)


def antlers(k):
    H = HEAD; O = H.at(0, 0.004, 0.036); x = H.way(1, 0, 0); x = unit(x[0], x[1], 0); f = np.cross((0, 0, 1.0), x)           # f runs back
    at = lambda s, a, z, b: O + x * s * a + np.array([0, 0, z]) + f * b
    for s, b in ((1, "R"), (-1, "L")):
        BR = (([(0.022, -0.012, 0), (0.034, 0.03, 0.01), (0.068, 0.078, 0.02), (0.118, 0.112, 0.022), (0.152, 0.158, 0.012), (0.152, 0.212, 0.0), (0.128, 0.262, -0.008)], [0.02, 0.018, 0.0165, 0.0155, 0.014, 0.0115, 0.004]),
              ([(0.036, 0.035, 0.01), (0.03, 0.075, 0.0), (0.034, 0.112, -0.012)], [0.014, 0.0115, 0.004]),
              ([(0.075, 0.084, 0.02), (0.082, 0.128, 0.01), (0.066, 0.17, 0.0), (0.042, 0.2, -0.006)], [0.0145, 0.013, 0.011, 0.004]),
              ([(0.126, 0.12, 0.022), (0.168, 0.138, 0.026), (0.192, 0.176, 0.022)], [0.0135, 0.0115, 0.004]),
              ([(0.152, 0.185, 0.006), (0.18, 0.212, 0.008), (0.186, 0.242, 0.006)], [0.012, 0.01, 0.004]))
        S, T = [], []
        for P, r in BR:
            shp, t, _ = m.tress([at(s, *p) for p in P], r, None, 1.0, seg=12, per=6)
            S.append(shp); T.append((shp[0][:, 2] - O[2]) / 0.262)
        T = np.concatenate(T)
        m.tint(k, f"antler{b}", m.join(S), ramp(T, [(-0.05, "#E9A58A"), (0.2, "#FBC08E"), (0.45, "#F79BB4"), (0.75, "#F5A3C6"), (1, "#FFD9E6")]), "head", glow="#F79BB4", surface="shell")
    # the morning star on its thread
    hook, c = at(-1, 0.042, 0.196, -0.008), at(0, 0.0, 0.128, -0.03)
    c[2] = O[2] + 0.128
    k.add("thread", m.tress([hook, hook * 0.5 + c * 0.5 + (0, 0, 0.012), c + (0, 0, 0.05)], [0.0032, 0.0032, 0.0032], None, 1.0, seg=6, per=3)[0], STARG, "head", fuse=False, glow=STARG)
    ex = unit(0.85, 0.52, 0); n = np.cross(ex, (0, 0, 1.0))
    ray = [(math.sin(a) * r, math.cos(a) * r) for a, r in zip(np.linspace(0, 2 * math.pi, 16, endpoint=False), [0.058, 0.0165, 0.034, 0.0165, 0.046, 0.0165, 0.034, 0.0165] * 2)]
    k.add("star", slab(ray, c, ex, (0, 0, 1), 0.016), STARG, "head", fuse=False, glow=STARG)
    for g in (1, -1):
        k.add(f"starheart{g}", slab([(a * 0.52, b * 0.52) for a, b in ray], c + n * 0.0095 * g, ex, (0, 0, 1), 0.006), STARH, "head", fuse=False, glow=STARH)


def light(k, name, pts, radii, stops, bone, axis, f=0.5, share=None):
    """One lock of the dawn: its colours run along it, paler down its middle."""
    shp, t, a = m.tress(pts, radii, axis, f, seg=10, per=6)
    C = ramp(t, stops)
    C = mix(C, C * 0.55 + 0.45 * srgb("#FFE3A2"), smoothstep(0.55, 0.1, np.abs(a + 0.15)) * 0.6 * smoothstep(0, 0.15, t) * smoothstep(1.0, 0.75, t))
    C = mix(C, C * srgb("#E88A96") * 1.25, smoothstep(0.7, 1.0, np.abs(a)) * 0.5)
    m.tint(k, name, shp, C, bone, share=share, surface="hair")


FAT = (0.45, 0.8, 1.0, 1.0, 0.9, 0.74, 0.52, 0.28, 0.04)
DAWN = ([(0, PINK), (0.35, CORAL), (0.7, PEACH), (1, SUN)], [(0, CORAL), (0.4, PEACH), (0.75, SUN), (1, "#FFE0A0")], [(0, "#E8688C"), (0.5, PINK), (0.85, "#F9A0A0"), (1, "#FFC6A8")], [(0, PEACH), (0.45, SUN), (0.8, PEACH), (1, CORAL)])


def add_mane(k):
    # the crest it all falls from
    c = m.Cloud(2).lock([(-0.012, -0.272, 1.085), (-0.012, -0.225, 1.075), (-0.004, -0.19, 1.0), (0.0, -0.155, 0.9), (0.0, -0.105, 0.8), (0.0, -0.05, 0.745)], [0.022, 0.04, 0.043, 0.045, 0.042, 0.02])
    V, F = c.shape(k)
    m.tint(k, "crest", (V, F), ramp((1.1 - V[:, 2]) / 0.36, [(0, PEACH), (0.3, CORAL), (0.7, PEACH), (1, SUN)]), "head", surface="hair")
    #  where it leaves the nape (y, z); how far it runs out, back and down; how it waves; how broad; its colours
    L = ((1, (-0.235, 1.07), (0.12, 0.27, -0.07), 0.028, 0.5, 0.034, 2, 1), (1, (-0.215, 1.03), (0.15, 0.36, -0.2), 0.036, 0.1, 0.041, 0, 1), (1, (-0.225, 0.98), (0.09, 0.13, -0.43), 0.034, 0.6, 0.042, 1, 1), (1, (-0.195, 0.955), (0.17, 0.36, -0.33), 0.04, 0.0, 0.044, 2, 1),
         (1, (-0.195, 0.9), (0.12, 0.2, -0.47), 0.036, 0.45, 0.044, 0, -1), (1, (-0.16, 0.88), (0.17, 0.38, -0.25), 0.036, 0.8, 0.042, 3, 1), (1, (-0.13, 0.81), (0.15, 0.33, -0.15), 0.026, 0.3, 0.036, 0, -1),
         (-1, (-0.23, 1.06), (0.1, 0.2, -0.17), 0.03, 0.4, 0.036, 0, 1), (-1, (-0.225, 1.0), (0.08, 0.06, -0.4), 0.034, 0.0, 0.042, 3, 1), (-1, (-0.2, 0.965), (0.12, 0.26, -0.34), 0.036, 0.55, 0.043, 1, -1), (-1, (-0.2, 0.91), (0.08, 0.1, -0.44), 0.034, 0.15, 0.043, 2, 1),
         (-1, (-0.165, 0.89), (0.12, 0.3, -0.3), 0.034, 0.7, 0.042, 0, 1), (-1, (-0.13, 0.81), (0.09, 0.27, -0.22), 0.028, 0.35, 0.037, 3, -1),
         (0.12, (-0.175, 1.06), (0.05, 0.2, -0.15), 0.024, 0.6, 0.038, 1, -1), (-0.15, (-0.155, 0.99), (-0.05, 0.19, -0.22), 0.024, 0.1, 0.04, 2, -1), (0.15, (-0.13, 0.91), (0.05, 0.2, -0.2), 0.022, 0.5, 0.04, 3, -1), (-0.1, (-0.095, 0.83), (-0.03, 0.2, -0.1), 0.016, 0.0, 0.034, 0, -1))
    Q = np.array([0, 0.1, 0.22, 0.36, 0.5, 0.64, 0.77, 0.89, 1.0])
    for i, (s, (y, z), go, amp, ph, r, c, curl) in enumerate(L):
        g = np.sign(s); go = np.array(go) * ((s, 1, 1) if abs(s) == 1 else (1, 1, 1))
        d = unit(*go); up = np.array([g * 0.3, 0.5, 1.0]) if abs(s) == 1 else np.array([0, 0.8, 0.6]); up = unit(*(up - d * (d @ up)))
        P = []
        for q in Q:
            o = np.array([s * (0.03 + 0.03 * min(q / 0.2, 1)), 0, 0]) + go * q
            P.append(np.array([0, y, z]) + o + up * (amp * math.sin(2 * math.pi * (1.2 * q + ph)) * min(q / 0.25, 1) + curl * (0.075 if curl > 0 else 0.03) * (max(q - 0.64, 0) / 0.36) ** 1.5))
        P[-1] = P[-1] - d * 0.02 + up * 0.014 * curl
        light(k, f"mane{i}", P, [r * g for g in FAT], DAWN[c], "head", (1, 0.15 * g, 0.25 * g) if abs(s) == 1 else (0, 1, 0.5), 0.55)
    # the forelock, blown back between the antlers
    for i, (P, r, c) in enumerate((([(-0.03, -0.318, 1.075), (-0.028, -0.3, 1.1), (-0.018, -0.262, 1.122), (0.0, -0.215, 1.118), (0.02, -0.18, 1.135)], 0.022, 1), ([(-0.018, -0.312, 1.075), (-0.008, -0.285, 1.1), (0.012, -0.245, 1.105), (0.035, -0.205, 1.09), (0.055, -0.175, 1.1)], 0.02, 0))):
        light(k, f"fore{i}", P, [r * g for g in (0.6, 1, 0.9, 0.55, 0.06)], DAWN[c], "head", (0.2, 0.2, 1), 0.55)


def add_tail(k):
    B, Z = unit(0.62, 0.785, 0), np.array([0, 0, 1.0]); N = np.cross(B, Z); O = np.array([0, 0.245, 0])
    S = spline([(b, z, 0) for b, z in ((0.0, 0.69), (0.075, 0.765), (0.165, 0.775), (0.24, 0.705), (0.262, 0.6), (0.255, 0.49), (0.3, 0.385), (0.4, 0.33))], n=61)[:, :2]
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); M = np.stack([T[:, 1], -T[:, 0]], 1)            # M points to the outside of the arch
    W = np.interp(np.linspace(0, 1, 61), [0, 0.15, 0.4, 0.7, 1], [0.012, 0.044, 0.08, 0.085, 0.06])
    at = lambda p, o=0.0: O + B * p[0] + Z * p[1] + N * o
    # (across: -1 within the arch, 1 without; nearer one camera or the other; where it ends; how its point curls; breadth; colours)
    for i, (o, l, e, curl, r, c) in enumerate(((0.95, 0.0, 22, 0.55, 0.034, 2), (0.6, 0.02, 34, 0.5, 0.04, 0), (-0.75, 0.012, 36, -0.5, 0.036, 1), (0.1, -0.026, 46, 0.4, 0.046, 3), (0.55, -0.02, 50, 0.55, 0.044, 2), (-0.45, -0.012, 52, -0.4, 0.042, 0),
                                               (0.0, 0.03, 54, 0.5, 0.047, 1), (0.8, 0.012, 57, 0.6, 0.04, 2), (-0.1, 0.0, 59, 0.45, 0.046, 0), (-0.85, -0.022, 45, -0.55, 0.034, 3), (0.3, 0.026, 26, -0.3, 0.034, 1))):
        J = np.linspace(0, e, 6).astype(int)
        P = [S[j] + M[j] * W[j] * o + M[j] * 0.012 * math.sin(j * 0.33 + i) for j in J]
        d, u = T[e] + M[e] * 0.35 * np.sign(o + 0.01), M[e] * np.sign(curl)
        d = d / np.linalg.norm(d); q = P[-1]
        P += [q + d * 0.055 + u * 0.004, q + d * 0.1 + u * 0.026 * abs(curl) * 2, q + d * 0.115 + u * 0.06 * abs(curl) * 2]
        light(k, f"tail{i}", [at(p, l * min(n / 2, 1)) for n, p in enumerate(P)], [r * g for g in (0.4, 0.8, 1, 1.0, 0.95, 0.82, 0.58, 0.32, 0.04)], DAWN[c], "tail", N, 0.55)


def skin(P, C):
    x, y, z = P.T
    C = np.tile(srgb(ROSE), (len(P), 1))
    C = mix(C, GOLD, smoothstep(0.58, 0.72, z + 0.2 * np.abs(x)) * smoothstep(-0.28, -0.16, y))
    C = mix(C, ROSED, smoothstep(0.53, 0.485, z) * smoothstep(0.075, 0.04, np.abs(x)) * 0.8)
    C = mix(C, GREY, smoothstep(0.42, 0.25, z)); C = mix(C, GREYD, smoothstep(0.24, 0.12, z)); C = mix(C, "#B08C8E", smoothstep(0.1, 0.05, z))
    neck = smoothstep(0.68, 0.76, z) * smoothstep(-0.1, -0.16, y)
    C = mix(C, "#F3BE92", neck)
    front = smoothstep(-0.2, -0.235, y + 0.22 * (z - 0.66) + 0.5 * np.abs(x)) * smoothstep(0.56, 0.66, z)
    C = mix(C, CREAM, front * smoothstep(1.02, 0.98, z))
    q = (P - HEAD.o) @ HEAD.M / HEAD.s
    f = smoothstep(0.03, 0.0, q[:, 1]) * (q[:, 2] > -0.075) * (z > 0.9)
    C = mix(C, FACE, f); C = mix(C, BROW, f * smoothstep(0.012, 0.036, q[:, 2]))
    C = mix(C, MUZZLE, f * smoothstep(-0.018, -0.032, q[:, 2] - 0.18 * np.clip(-q[:, 1] - 0.09, 0, 0.1)))
    return C


def doe_eye():
    W, I, D, U, L = (srgb(c) for c in ("#FFF6EC", "#8A5236", "#54301F", "#24120F", INK))
    top, low = lambda u: 0.62 - 0.1 * u - 0.42 * u * u, lambda u: -0.7 + 0.5 * u * u
    def look(u, v):
        c = np.tile(L, (len(u), 1)); i = (v < top(u)) & (v > low(u)) & (np.abs(u) < 0.93)
        c[i] = W; e = np.hypot((u + 0.06) / 0.64, (v + 0.02) / 0.68)
        c[i & (e < 1)] = D; c[i & (e < 0.78) & (v < 0.12)] = I
        c[i & (np.hypot((u + 0.06) / 0.27, (v - 0.02) / 0.38) < 1)] = U
        c[i & (np.hypot((u + 0.3) / 0.19, (v - 0.26) / 0.2) < 1)] = (1, 1, 1)
        c[i & (np.hypot((u - 0.2) / 0.1, (v + 0.32) / 0.11) < 1)] = srgb("#F0C8A8")
        return c
    return look


ALMOND = [(-1.0, -0.3), (-0.75, 0.25), (-0.3, 0.74), (0.25, 0.84), (0.75, 0.52), (1.0, 0.2), (0.85, -0.25), (0.4, -0.74), (-0.2, -0.86), (-0.7, -0.66)]


def zorila(src, out):
    k = Kit(src, coat="fur")
    H = HEAD
    add_body(k)
    k.add("neck", m.loft([((0, -0.155, 0.645), 0.072, 0.13, 0.1), ((0, -0.205, 0.765), 0.054, 0.092, 0.066), ((-0.004, -0.236, 0.89), 0.043, 0.056, 0.05), ((-0.012, -0.254, 1.0), 0.04, 0.048, 0.04)], (0, 1, 0.3)), ROSE, "head")
    k.add("skull", H.put(m.loft([((0, y, 0), w, lo, hi) for y, w, lo, hi in FACE_ROWS], (0, 0, 1), sq=2.15)), FACE, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"cheek{b}", H.put(ell((s * 0.032, -0.03, -0.026), (0.024, 0.044, 0.034))), FACE, "head")
        k.decal(H.at(s * 0.03, -0.14, -0.014), H.way(1.0 * s, -0.4, -0.15), (0.03, 0.0042), "#7E5550", up=H.way(0, -0.16, 1), eps=0.003, rings=5, segs=36)
    k.add("nose", H.put(ell((0, -0.168, 0.008), (0.022, 0.0155, 0.018))), NOSE, "head", fuse=False, surface="skin")
    m.horse_ear(k, H, (0.04, 0.012, 0.024), (0.115, 0.012, 0.075), 0.036, EAR, EARIN, out=0.25)
    tree = m.tree_of(k._fuse(0.0078, 4))
    add_scrolls(k, tree)
    m.brow(k, H, tree, EYE, NRM, ((0.72, 0.78), (1.02, 0.72), (1.35, 0.98)), HALF, [0.004, 0.0045, 0.001], INK, name="lash")
    antlers(k)
    add_mane(k)
    add_tail(k)
    m.build(k, skin=skin, voxel=0.0078, smooth=4, band=0.01, wband=0.045)
    HEAD.eyes(k, EYE, NRM, HALF, doe_eye(), srgb(FACE), srgb(INK), outline=ALMOND)
    k.export(out)


if __name__ == "__main__":
    zorila(*args())
