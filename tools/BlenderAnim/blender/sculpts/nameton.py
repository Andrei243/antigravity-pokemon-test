# Nameton, the snowdrift giant (Carpathia No. 10104), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nameton.py -- <the export's Nameton.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10104-Nameton.jpg) and its brief (CP-dex-2-mountains.md, "104.
# Nameton"): an avalanche that got up. A drift heaped over head, back and shoulders, lump on lump, spurs of grey rock broken
# through it; the face low in front and thrust forward under a brow of snow, small angry pale eyes, cheeks red with cold, the
# mouth a wide roar with ice at its lip and icicles for a beard; a body of frozen earth with slabs of rock set in it; arms that
# hang to the ground, rock at the shoulder and a great muff of snow below, long claws of root out of it; short thick legs of
# rock with snow at knee and foot.
#
# The rock is babelith.py's, the icicles and the bark of the claws bradonor.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spread, on_ell, outward, sibling, args

l = sibling("babelith"); b = sibling("bradonor")
w, m, mix, ramp, noise, stone, laid = l.w, l.m, l.mix, l.ramp, l.noise, l.stone, l.laid

SNOW, SNOWSH, SNOWDK = "#DCE9EF", "#A9C6D8", "#7FA6BF"
ROCK, ROCKLT, ROCKDK = "#747E80", "#99A3A3", "#2C3236"
EARTH, EARTHLT = "#63564A", "#857665"
CLAW, MOUTH, COLD, BLUSH = "#3C3630", "#0A1118", "#3E6E86", "#E09AA6"
H = m.Head((0.0, -0.2, 0.655), 5, -6.0, 1.0)


# ==== snow, earth and rock ===========================================================================================================
def snowy(P, F, size=0.006, C=None):
    """Snow: pale where it is heaped, blue under each lump and in the clefts between them."""
    h, N = w.relief(P, F, rounds=18); h = h / size; C = np.tile(srgb(SNOW), (len(P), 1)) if C is None else C
    C = mix(C, SNOWSH, smoothstep(0.05, -0.75, N[:, 2]) * 0.9); C = mix(C, SNOWSH, smoothstep(0.1, -0.5, h) * 0.85)
    return mix(C, SNOWDK, smoothstep(-0.45, -1.3, h) * 0.85)


def lumps(c, r, seed, n=26, size=(0.05, 0.085), low=-1.0, deep=0.45):
    """Snow in heaps all over an ellipsoid: smaller lumps sunk in its surface; low: none under that share of its height."""
    rs = np.random.RandomState(seed); c, r = np.array(c, float), np.array(r, float); S = [ell(c, tuple(r * 0.96), sub=3)]
    for d in spread(n, seed * 0.37):
        if d[2] < low: continue
        q = rs.uniform(*size); S.append(ell(c + d * (r - q * deep), (q * rs.uniform(1.0, 1.35), q * rs.uniform(1.0, 1.3), q * rs.uniform(0.75, 0.95)), sub=2))
    return S


def drift(k, name, S, bone, voxel=0.0115, smooth=2, size=0.006, share=None):
    P, F = w.whole(m.melt(k, S, voxel, smooth)); m.tint(k, name, (P, F), snowy(P, F, size), bone, share=share, surface="leaf"); return P, F


def stony(P, F, C, size=0.005):
    h, N = w.relief(P, F); h = h / size; C = C * (1 + 0.1 * noise(P, 1.1, 0.4))[:, None]
    C = mix(C, ROCKLT, smoothstep(0.3, 1.2, h) * 0.6); return mix(C, ROCKDK, smoothstep(-0.12, -0.8, h) * 0.9)


def flat(s):
    V, F = s; V = np.array(V, float); V[:, 2] = np.maximum(V[:, 2], 0.0); return V, F


# ==== the body =======================================================================================================================
def add_body(k):
    n = [0]
    def lay(S, colour, bone="body"):
        for s in S:
            k.add(f"p{n[0]}", s, colour, bone, surface="shell"); n[0] += 1
    lay([ell((0, 0.02, 0.5), (0.265, 0.2, 0.17)), ell((0, 0.01, 0.36), (0.225, 0.175, 0.15)), ell((0, 0.02, 0.26), (0.16, 0.13, 0.08))], EARTH)
    # slabs of rock set in the frozen earth: (the way out, height, half width, half height, seed)
    for a, z, wd, hg, sd in ((40, 0.475, 0.115, 0.075, 1), (-38, 0.47, 0.1, 0.075, 2), (16, 0.37, 0.085, 0.055, 3), (-24, 0.36, 0.075, 0.055, 4), (66, 0.35, 0.08, 0.07, 5), (-68, 0.36, 0.08, 0.075, 6), (2, 0.265, 0.1, 0.045, 7), (44, 0.26, 0.075, 0.045, 8), (-46, 0.26, 0.075, 0.045, 9),
                              (150, 0.36, 0.1, 0.07, 10), (200, 0.33, 0.1, 0.075, 11), (108, 0.43, 0.09, 0.08, 12), (-112, 0.43, 0.09, 0.08, 13), (175, 0.45, 0.09, 0.06, 14), (180, 0.245, 0.09, 0.045, 15)):
        a = math.radians(a); o = np.array([math.sin(a), -math.cos(a), 0]); rz = 0.98 - 1.35 * max(0.0, 0.42 - z)
        lay([stone((0, 0.02, z) + o * (0.225 * rz, 0.165 * rz, 0) , (wd, 0.045, hg), 400 + sd, laid((0, 0, 1) - o * (0.3 if z < 0.4 else -0.1), o), n=26, rough=0.08, square=3.6)], ROCK)
    for s, nm in ((1, "R"), (-1, "L")):
        fwd = 0.02 if s > 0 else -0.06; o = unit(0.22 * s, -1, 0); x = unit(-o[1], o[0], 0); h, q, f = np.array((0.155 * s, 0.01, 0.27)), np.array((0.195 * s, 0.0 + fwd * 0.6, 0.155)), np.array((0.205 * s, 0.02 + fwd, 0.055))
        lay([ell(h * 0.65 + q * 0.35, (0.105, 0.11, 0.1))], EARTH, f"leg{nm}")
        lay([stone(q * 0.4 + f * 0.6, (0.108, 0.105, 0.085), 30 + s, laid((0, 0, 1), o), taper=0.88), stone(q + o * 0.085 + (0, 0, 0.005), (0.058, 0.035, 0.048), 33 + s, laid((0, 0.15, 1), o), square=5), flat(stone(f + o * 0.05 + (0, 0, -0.01), (0.112, 0.125, 0.05), 36 + s, laid((0, 0.1, 1), o), taper=0.8))], ROCK, f"leg{nm}")
        for i in (-1, 0, 1):
            c = f + o * (0.155 - 0.02 * abs(i)) + x * i * 0.066 + (0, 0, -0.024); V, F = flat(hull([c + x * u * 0.034 + o * v + (0, 0, z) for u, v, z in ((-1, -0.05, 0.03), (1, -0.05, 0.03), (-0.8, 0.02, 0.026), (0.8, 0.02, 0.026), (-1, -0.05, -0.03), (1, -0.05, -0.03), (-0.9, 0.03, -0.03), (0.9, 0.03, -0.03), (0, 0.075, -0.026), (0, 0.04, 0.012))], merge=4))
            m.tint(k, f"toe{i}{nm}", (V, F), np.tile(srgb(CLAW), (len(V), 1)), f"leg{nm}", surface="shell")
        rs = np.random.RandomState(70 + s)
        for j, (c, r, cnt) in enumerate(((q + o * 0.06 + (0, 0, 0.058), 0.038, 6), (f + o * 0.09 + (0, 0, 0.038), 0.036, 7))):          # snow on knee and foot
            S = [ell(c + x * (i / (cnt - 1) * 2 - 1) * 0.082 + o * (0.035 - 0.055 * (i / (cnt - 1) * 2 - 1) ** 2) + (0, 0, rs.uniform(-0.008, 0.006)), (r * 1.05, r * 1.25, r * 0.68), sub=2) for i in range(cnt)]
            drift(k, f"cuff{j}{nm}", S, f"leg{nm}", voxel=0.0095)


def add_heap(k):
    S = lumps((0, 0.075, 0.765), (0.285, 0.225, 0.22), 3, 21, (0.055, 0.135), low=-0.6)
    S += lumps((0.03, 0.05, 0.905), (0.165, 0.16, 0.115), 5, 9, (0.045, 0.095), low=0.0) + lumps((0, 0.17, 0.56), (0.24, 0.12, 0.15), 6, 12, (0.045, 0.105))
    for s in (1, -1):
        S += lumps((0.285 * s, 0.03, 0.645), (0.145, 0.165, 0.13), 8 + s, 20, (0.05, 0.075), low=-0.8) + lumps((0.2 * s, -0.12, 0.6), (0.1, 0.075, 0.085), 11 + s, 12, (0.04, 0.06))
    drift(k, "heap", S, "body", voxel=0.0135)
    spurs = [((0.285, 0.03, 0.87), (0.085, 0.08, 0.135), (0.18, 0.05, 1), 1), ((0.185, -0.075, 0.835), (0.07, 0.06, 0.075), (-0.1, -0.1, 1), 2), ((0.3, -0.09, 0.725), (0.028, 0.026, 0.026), (0.3, -0.4, 1), 3), ((-0.27, 0.04, 0.865), (0.065, 0.065, 0.115), (-0.3, 0.05, 1), 4), ((-0.33, 0.03, 0.755), (0.034, 0.034, 0.05), (-0.5, -0.1, 1), 5),
             ((0.1, 0.27, 0.78), (0.07, 0.05, 0.09), (0.1, 0.55, 1), 6), ((-0.12, 0.28, 0.67), (0.06, 0.045, 0.065), (-0.2, 0.8, 1), 7), ((0.2, 0.25, 0.62), (0.036, 0.032, 0.04), (0.3, 1, 0.6), 8)]
    for i, (c, r, d, sd) in enumerate(spurs):
        V, F = stone(c, r, 500 + sd, laid(d, (0.3, -1, 0)), taper=0.55, n=16, rough=0.1, square=3.2, merge=12); u = (V - np.array(c)) @ unit(*d) / r[2]
        m.tint(k, f"spur{i}", (V, F), mix(np.tile(srgb(ROCK), (len(V), 1)), ROCKLT, smoothstep(0.0, 0.9, u) * 0.6), "body", surface="shell")


def add_arms(k):
    for s, nm in ((1, "R"), (-1, "L")):
        fwd = 0.0 if s > 0 else -0.045; a, e, h = np.array((0.31 * s, 0.0, 0.59)), np.array((0.405 * s, -0.005 + fwd * 0.4, 0.47)), np.array((0.445 * s, -0.045 + fwd, 0.215)); bn = f"arm{nm}"; d = unit(*(e - a)); n = [0]
        T = [(ell(a * 0.6 + e * 0.4, (0.1, 0.11, 0.11)), EARTH), (ell(e, (0.085, 0.09, 0.09)), EARTH), (stone(e + (-0.02 * s, -0.085, 0.01), (0.062, 0.035, 0.06), 80 + s, laid((0.3 * s, 0, 1), (0, -1, 0)), n=20), ROCK), (stone(e + (0.07 * s, -0.03, 0.055), (0.035, 0.05, 0.05), 83 + s, laid((-0.5 * s, 0, 1), (s, -0.6, 0)), n=20), ROCK), (stone(a * 0.5 + e * 0.5 + (0, -0.095, 0.03), (0.036, 0.028, 0.038), 86 + s, laid((0.2 * s, 0, 1), (0, -1, 0)), n=20), ROCK), (stone(e + (0.02 * s, 0.08, 0.0), (0.06, 0.035, 0.065), 89 + s, laid((0.3 * s, 0, 1), (0, 1, 0)), n=20), ROCK)]
        P, F = w.whole(m.melt(k, [t[0] for t in T], 0.0098, 1)); C = np.tile(srgb(EARTH), (len(P), 1))
        for (V, G), c in T:
            if c is ROCK:
                q = np.array(V).mean(0); r = np.array(V) - q; C = mix(C, ROCK, smoothstep(1.3, 1.1, np.linalg.norm((P - q) / (np.abs(r).max(0) + 1e-6), axis=1)))
        m.tint(k, f"armrock{nm}", (P, F), stony(P, F, C), bn, surface="shell")
        # the muff of snow: longer than the arm that is in it, heavier toward the hand
        S = lumps(e * 0.42 + h * 0.58, (0.112, 0.118, 0.175), 20 + s, 13, (0.055, 0.092), deep=0.62) + lumps(h + (0.004 * s, 0, 0.0), (0.122, 0.122, 0.082), 23 + s, 9, (0.05, 0.078), deep=0.62) + lumps(e + (0.012 * s, 0, -0.035), (0.088, 0.092, 0.07), 26 + s, 6, (0.045, 0.062), deep=0.62)
        drift(k, f"muff{nm}", S, bn, voxel=0.0122)
        # four claws of root and a thumb, side by side across a hand whose back looks out and forward
        bk = unit(0.55 * s, -0.83, 0); sp = np.array((0.83 * s, 0.55, 0)); up = np.array((0, 0, 1.0)); B = []
        for y, L, r in ((-0.066, 0.135, 0.029), (-0.012, 0.158, 0.032), (0.045, 0.15, 0.031), (0.095, 0.12, 0.027)):
            c = h + sp * y + bk * 0.045 - up * 0.03; B.append(tube([c, c - up * L * 0.42 + bk * 0.035 + sp * y * 0.35, c - up * L * 0.8 + bk * 0.018 + sp * y * 0.4, c - up * L * 1.08 - bk * 0.03 + sp * y * 0.25], [r * 0.95, r, r * 0.72, 0.004], seg=8, per=4))
            B.append(tube([c + sp * r * 0.5 + bk * r * 0.6, c - up * L * 0.45 + bk * (0.035 + r * 0.75) + sp * (y * 0.35 + r * 0.25), c - up * L * 0.85 + bk * 0.02 + sp * y * 0.4], [r * 0.42, r * 0.42, r * 0.2], seg=6, per=4))
        c = h - sp * 0.105 - bk * 0.0 - up * 0.02; B.append(tube([c, c - up * 0.06 - sp * 0.03 + bk * 0.01, c - up * 0.105 - sp * 0.022, c - up * 0.138 + sp * 0.004 - bk * 0.02], [0.026, 0.026, 0.018, 0.004], seg=8, per=4))
        P, F = m.melt(k, B, 0.0062, 1); m.tint(k, f"claws{nm}", (P, F), b.bark(P, F, np.tile(srgb(CLAW), (len(P), 1)), size=0.0028, ridge="#675B4E", groove="#1E1712"), bn, surface="shell")


# ==== the face =======================================================================================================================
MZ = -0.11                                   # the middle of its mouth


def add_head(k):
    n = [0]
    def lay(S, tag="f", carve=False):
        for s in S:
            k.add(f"{tag}{n[0]}", H.put(s), SNOW, "head", surface="leaf", carve=carve); n[0] += 1
    lay([ell((0, 0.03, 0.03), (0.165, 0.13, 0.16)), ell((0, -0.06, 0.095), (0.17, 0.095, 0.085))])
    for x, y, z, r in ((0.0, -0.135, 0.1, 0.066), (0.085, -0.115, 0.115, 0.066), (-0.085, -0.115, 0.115, 0.066), (0.05, -0.09, 0.165, 0.06), (-0.05, -0.09, 0.165, 0.06), (0.15, -0.055, 0.095, 0.05), (-0.15, -0.055, 0.095, 0.05), (0, -0.03, 0.18, 0.07)):
        lay([ell((x, y, z), (r * 1.15, r, r * 0.72), sub=2)])
    for s in (1, -1):                                                                               # the brow's two drooping lobes, low toward the nose
        lay([tube([(0.012 * s, -0.17, 0.058), (0.07 * s, -0.174, 0.084), (0.13 * s, -0.147, 0.111), (0.168 * s, -0.09, 0.105)], [0.034, 0.036, 0.034, 0.03], seg=10, per=4)])
        lay([ell((0.118 * s, -0.085, -0.045), (0.05, 0.06, 0.065)), ell((0.135 * s, -0.05, -0.11), (0.045, 0.06, 0.06)), ell((0.085 * s, -0.105, -0.2), (0.05, 0.05, 0.034)), ell((0.116 * s, -0.092, -0.168), (0.044, 0.05, 0.046)), ell((0.084 * s, -0.098, 0.03), (0.062, 0.052, 0.045))])
    lay([ell((0, -0.1, -0.015), (0.115, 0.075, 0.05)), ell((0.035, -0.15, -0.035), (0.045, 0.03, 0.024)), ell((-0.035, -0.15, -0.035), (0.045, 0.03, 0.024)), ell((0, -0.09, -0.205), (0.115, 0.095, 0.042)), ell((0, -0.13, -0.181), (0.1, 0.045, 0.028)), ell((0, -0.02, -0.11), (0.12, 0.08, 0.115))])
    lay([outward(m.loft([((0, -0.03, MZ), 0.08, 0.038, 0.034), ((0, -0.12, MZ), 0.104, 0.048, 0.043), ((0, -0.26, MZ + 0.004), 0.13, 0.055, 0.042)], (0, 0, 1), seg=20, sq=2.6))], "maw", carve=True)


def face_skin(k):
    def skin(P, C):
        F = k.surfaces["face"][1]; C = snowy(P, F, 0.0048); Q = (P - H.o) @ H.M; a = np.abs(Q[:, 0])
        C = mix(C, BLUSH, smoothstep(1.0, 0.45, np.hypot((a - 0.118) / 0.036, (Q[:, 2] + 0.03) / 0.021)) * (Q[:, 1] < -0.08) * 0.85)
        C = mix(C, "#8FB0C2", smoothstep(1.25, 0.85, np.hypot((a - 0.084) / 0.062, (Q[:, 2] - 0.03) / 0.036)) * (Q[:, 1] < -0.08) * 0.85)
        g = np.interp(-Q[:, 1], [0.03, 0.12, 0.26], [0.79, 1.0, 1.2]); r = ((a / (0.104 * g)) ** 2.6 + (np.abs(Q[:, 2] - MZ) / (0.0455 * g)) ** 2.6) ** (1 / 2.6)
        lo = 0.24 * (Q[:, 2] < MZ - 0.02) * (Q[:, 2] > -0.19); inn, lip = smoothstep(1.2 + lo, 1.08 + lo, r), Q[:, 1] + 0.165 - 3.6 * a * a                          # the dark begins behind the lips, which curve back to its corners
        C = mix(C, COLD, inn * smoothstep(-0.012, -0.004, lip)); return mix(C, MOUTH, inn * smoothstep(0.0, 0.01, lip))
    return skin


def add_ice(k):
    P, F, _ = k.surfaces["face"]; T = BVHTree.FromPolygons(P.tolist(), F); S, C = [], []
    def hang(x, z, y, L, r, up=False):
        h = T.ray_cast(Vector(H.at(x, -0.5, z)), Vector(H.way(0, 1, 0)))
        if h[0] is None: return
        (V, F2), c = b.icicles(np.array(h[0]) + H.way(0, 1, 0) * y, L, r, int(1000 + x * 900 + z * 700), n=1)
        if up: V = V.copy(); V[:, 2] = 2 * h[0][2] - V[:, 2]; V, F2 = outward((V, F2))
        S.append((V, F2)); C.append(c)
    for x, L in ((-0.125, 0.06), (-0.098, 0.1), (-0.068, 0.07), (-0.036, 0.085), (0.0, 0.135), (0.032, 0.085), (0.062, 0.115), (0.094, 0.07), (0.122, 0.085)): hang(x, -0.215, 0.014, L, 0.0125)
    for s in (1, -1):
        for x, L in ((0.152, 0.075), (0.17, 0.1)): hang(x * s, 0.09, 0.012, L, 0.0115)
    for x, L in ((-0.078, 0.036), (-0.042, 0.027), (0.012, 0.04), (0.07, 0.032)): hang(x, -0.17, 0.012, L, 0.0125, True)
    for x, L in ((-0.06, 0.03), (0.0, 0.022), (0.048, 0.034)): hang(x, -0.05, 0.014, L, 0.0125)
    V, F = m.join(S); C = np.vstack(C); d = [(V, F)]
    m.tint(k, "ice", (V, F), C, "head", surface="metal")


def nameton(src, out):
    k = Kit(src, coat="shell")
    add_body(k); add_heap(k); add_arms(k)
    m.build(k, lambda P, C: stony(P, k.surfaces[k.name][1], C, 0.006), voxel=0.0118, smooth=1, band=0.008, wband=0.03)
    add_head(k); k2 = k.parts; P, F = k._fuse(0.0092, 2); k.surfaces["face"] = (P, F, None); add_ice(k)
    m.build(k, face_skin(k), voxel=0.0092, smooth=2, band=0.006, wband=0.03, name="face")
    l.stone_eyes(k, [(s, H.at(0.084 * s, -0.15, 0.033), H.way(0.3 * s, -1, 0.0)) for s in (1, -1)], (0.05, 0.029), [(-1.0, -0.35), (-0.4, -0.8), (0.3, -0.85), (0.9, -0.35), (1.0, 0.25), (0.55, 0.75), (-0.1, 0.55), (-0.7, 0.1)], "#C4ECF8", "#7FB9D2", "#B9D0DB", "#12222E", surface="face", lift=0.0045, fierce=(-0.1, 0.62), pupil=(-0.12, -0.12, 0.36, "#F4FDFF", "#4E9CBB"), rim=1.24)
    k.export(out)


if __name__ == "__main__":
    nameton(*args())
