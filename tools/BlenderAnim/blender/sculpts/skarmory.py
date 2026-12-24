# Skarmory (No. 227) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/skarmory.py -- <the export's Skarmory.glb> <out.glb>
# From its two pictures: a bird of steel. A helmet of a head that runs into a long hooked beak, open on small teeth, yellow
# eyes under its brow, a horn on the crown and a fan of blades behind it; a neck of dark rings; a smooth plated body on small
# dark clawed feet; on each side a wing of one long steel blade over three red ones; and a dark hooked tail.
# Laid out in the picture's own pixels (lugia.py's Board), its blades are hooh.py's plumes drawn to points.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, slab, smoothstep, unit, spline, outward, srgb, inside, args, sibling

U = sibling("lugia"); D = U.D; C = U.C; g = D.g
STEEL, STEELLT, STEELDK, DARK, DARKLT, DARKDK = "#B4C0D4", "#D5DEEB", "#8593AE", "#5F6D8D", "#7D8BAA", "#414D69"
RED, REDLT, REDDK, MOUTH, TONGUE, INK = "#B8383F", "#D0555A", "#822329", "#A83C46", "#DD7F86", "#1B1D26"
B = U.Board(214, 398, 0.0024, 0.0); Q = B.q


def blade(b, name, L, wide, stops, bone, d=0.0, thick=0.011, peak=0.5, surface="metal", n=30, m=7, edge=None):
    """A long blade on the picture's plane through the pixels L, its broadest half width in pixels at peak, both ends drawn
    in, the far one to a point; a ridge down both faces; edge: the colour of its rim."""
    if bone.startswith("wing"):                                                        # the span drawn in, to stand in the cell
        L = [(190 + (p[0] - 190) * 0.72, *p[1:]) for p in L]
    P = np.array([B.at(p[0], p[1], (p[2] if len(p) > 2 else 0.0) + d) for p in L]); S = np.array(spline([tuple(p) for p in P], per=12)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]); s /= s[-1]; t = np.linspace(0, 1, n); S = np.stack([np.interp(t, s, S[:, i]) for i in range(3)], 1)
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; W = np.cross(T, B.N); W /= np.linalg.norm(W, axis=1)[:, None]; w = wide * Q * np.where(t < peak, 0.3 + 0.7 * np.sin(t / peak * math.pi / 2), np.cos((t - peak) / (1 - peak) * math.pi / 2) ** 0.8); w[-1] = 0.0004; v = np.linspace(-1, 1, m); V, K = [], []; col = D.ramp(t, stops)
    for side in (1, -1):
        for i in range(n):
            V.append(S[i] + np.outer(v * w[i], W[i]) + np.outer(side * thick * (1 - np.abs(v)) ** 0.8 * min(1, (1 - t[i]) * 5 + 0.05), B.N)); c = np.tile(col[i], (m, 1)) * (1.05 - 0.13 * (v[:, None] > 0.05)); K.append(np.clip(c, 0, 1))
    V, K = np.concatenate(V), np.concatenate(K); I = lambda k, i, j: k * n * m + i * m + j; F = [[I(k, i, j), I(k, i, j + 1), I(k, i + 1, j + 1), I(k, i + 1, j)][::1 if k else -1] for k in (0, 1) for i in range(n - 1) for j in range(m - 1)]
    for i in range(n - 1):
        for j in (0, m - 1):
            F.append([I(0, i, j), I(0, i + 1, j), I(1, i + 1, j), I(1, i, j)][::1 if j else -1])
    for i in (0, n - 1):
        for j in range(m - 1):
            F.append([I(0, i, j), I(0, i, j + 1), I(1, i, j + 1), I(1, i, j)][::-1 if i else 1])
    b.add(name, outward((V, F)), None, bone, tint=K, fuse=False, surface=surface)


def hd(X, Y, d=0.0):
    """A place on the head, drawn 1.2 times its size about the neck's upper end."""
    return B.at(128 + (X - 128) * 1.2, 190 + (Y - 190) * 1.2, 0.05 + d)


def wings(b):
    st, rd = [(0, STEELDK), (0.25, STEEL), (1, STEELLT)], [(0, REDDK), (0.3, RED), (1, REDLT)]
    # the near one (+X): a great steel blade over three red ones, all from one root on the shoulder
    for i, (m, e, w) in enumerate((((300, 192), (446, 176), 13), ((306, 212), (446, 212), 13), ((300, 230), (424, 246), 12))):
        blade(b, f"redR{i}", [(196, 254), ((196 + m[0]) / 2, (254 + m[1]) / 2 + 2), m, e], w, rd, "wingR", d=0.105 - 0.008 * i, peak=0.55)
    blade(b, "steelR", [(182, 246), (232, 178), (308, 132), (434, 110)], 24, st, "wingR", d=0.122, thick=0.016, peak=0.42)
    # the far one, swept back beside it and lifted higher
    for i, (m, e, w) in enumerate((((262, 148), (372, 116), 11), ((272, 172), (384, 150), 11), ((268, 198), (368, 186), 10.5))):
        blade(b, f"redL{i}", [(180, 246), ((180 + m[0]) / 2, (246 + m[1]) / 2 + 2), m, e], w, rd, "wingL", d=-0.135 - 0.008 * i, peak=0.55)
    blade(b, "steelL", [(178, 244), (206, 158), (262, 98), (366, 62)], 21, st, "wingL", d=-0.125, thick=0.015, peak=0.42)


def skarmory(src, out):
    k = Kit(src, coat="metal"); b = g.Bird(k)
    b.add("trunk", tube([B.at(158, 236), B.at(184, 262), B.at(220, 290), B.at(262, 306)], [34 * Q, 47 * Q, 52 * Q, 26 * Q], seg=34, per=8), STEEL, "body"); b.add("breast", ell(B.at(176, 262, 0.015), (0.1, 0.1, 0.112)), STEEL, "body")
    for t, c, r in (("R", (236, 316, 0.06), 0.085), ("L", (190, 312, -0.03), 0.075)):
        b.add("thigh" + t, ell(B.at(*c), (r, r, r * 0.86)), STEEL, "leg" + t)
    # the neck: dark rings, each a little wider than the one over it
    N = [(158, 238, 0.0), (143, 218, 0.018), (131, 200, 0.034), (124, 184, 0.045)]; b.add("neck", tube([B.at(*p) for p in N], [30 * Q, 22 * Q, 17 * Q, 16 * Q], seg=26, per=8), DARK, "body")
    S = np.array(spline([tuple(B.at(*p)) for p in N], per=10))
    for i, f in enumerate((0.2, 0.42, 0.64, 0.86)):
        j = int(f * (len(S) - 1)); d = unit(*(S[j + 1] - S[j - 1])); r = np.interp(f, [0, 0.33, 0.66, 1], [30, 22, 17, 16]) * Q; b.add(f"ring{i}", U.sibling("arceus").torus(S[j], d, r * 1.0, 0.0068, seg=44, rseg=8), DARKDK if i % 2 else DARKLT, "body", fuse=False, surface="metal")
    # feet: a dark shank, three toes forward and one back, pale claws
    for t, L, dp in (("R", [(240, 338), (246, 356), (242, 374)], 0.065), ("L", [(190, 336), (186, 350), (180, 364)], -0.01)):
        P = [B.at(x, y, dp) for x, y in L]; b.add("shank" + t, tube(P, [0.042, 0.021, 0.0185], seg=16), DARK, "leg" + t); e = P[-1]
        for i, (u, v) in enumerate(((-1, -0.25), (-0.72, 0.7), (-0.2, 1.0), (0.9, 0.15))):
            q = unit(*(B.E * u + B.N * v)); V, F = outward(tube([e, e + q * 0.04 + np.array([0, 0, -0.004]), e + q * 0.07 + np.array([0, 0, -0.014]), e + q * 0.092 + np.array([0, 0, -0.036])], [0.0165, 0.015, 0.012, 0.0015], seg=12, per=6)); h = (V - e) @ q / 0.092; b.add(f"toe{t}{i}", (V, F), None, "leg" + t, tint=np.where((h > 0.68)[:, None], srgb("#E6EBF2")[None], srgb(DARK)[None]), fuse=False, surface="metal")
    wings(b)
    # the tail: a dark blade with a hook
    b.add("tailroot", tube([B.at(256, 304, -0.02), B.at(286, 290, -0.04)], [0.05, 0.034], seg=18), STEEL, "tail")
    O = [(-0.035, -0.04), (0.02, -0.035), (0.045, -0.055), (0.07, -0.05), (0.05, -0.022), (0.058, 0.01), (0.09, 0.05), (0.135, 0.13), (0.085, 0.105), (0.03, 0.062), (-0.02, 0.03)]; b.add("tail", slab(O, B.at(296, 292, -0.045), B.E, (0, 0, 1), 0.026), DARK, "tail", fuse=False, surface="metal")
    # the head: a helmet that runs into the upper beak, the lower beak open, a horn and the fan behind
    b.add("skull", tube([hd(134, 166), hd(108, 146), hd(80, 148), hd(52, 168), hd(37, 187)], [0.062, 0.066, 0.05, 0.028, 0.003], seg=30, per=8), STEEL, "head"); b.add("jaw", tube([hd(118, 184), hd(106, 202), hd(92, 216), hd(75, 229)], [0.04, 0.032, 0.023, 0.003], seg=20, per=7), STEEL, "head")
    b.add("cheek", ell(hd(118, 172), (0.05, 0.05, 0.05)), STEEL, "head"); M = [(-0.036, 0.006), (0.0, 0.036), (0.02, 0.04), (0.05, 0.0), (0.014, -0.06), (-0.016, -0.09), (-0.022, -0.05)]; b.add("maw", slab(M, hd(92, 184), B.E, (0, 0, 1), 0.04), MOUTH, "head", fuse=False)
    b.add("tongue", outward(U.B.flat(tube([hd(106, 188), hd(96, 196), hd(84, 206)], [0.013, 0.0125, 0.003], seg=12), 0.05, 1.9)), TONGUE, "head", fuse=False)
    for i, (x, y) in enumerate(((97, 201), (88, 210), (79, 219))):
        for s in (1, -1):
            p = hd(x, y, 0.0225 * s); b.add(f"tooth{i}{s}", outward(tube([p - (0, 0, 0.012), p + (0, 0, 0.004), p + (0, 0, 0.022)], [0.009, 0.007, 0.001], seg=8)), "#F0F3F7", "head", fuse=False, surface="metal")
    blade(b, "horn", [tuple(q) for q in ((112, 148, 0.06), (112, 116, 0.06), (120, 82, 0.06))], 13, [(0, STEEL), (1, STEELLT)], "head", thick=0.026, peak=0.25)
    for i, (m, e, w) in enumerate((((146, 104), (138, 64), 12), ((166, 116), (170, 78), 11), ((178, 138), (192, 108), 9.5))):
        blade(b, f"fan{i}", [(136, 172, 0.03), m, e], w, [(0, STEELDK), (0.35, STEEL), (1, STEELLT)], "head", d=0.0 - 0.011 * i, thick=0.012, peak=0.5)
    b.paint(lambda P: 0.55 * smoothstep(0.3, 0.12, P[:, 2]) + 0.35 * smoothstep(0.02, -0.12, P @ B.N), STEELDK, on=["trunk", "breast", "thigh"]); b.paint(lambda P: 0.6 * np.exp(-((B.back(P)[0] - np.array([190, 246])) ** 2).sum(1) / 900) * (P @ B.N > 0), STEELLT, on=["trunk", "breast"])
    # the seams of the plates: round each thigh, down the breast
    for c, r in (((236, 314), (46, 30)), ):
        def seam(P, c=c, r=r):
            x, d = B.back(P); return inside(np.abs(np.hypot((x[:, 0] - c[0]) / r[0], (x[:, 1] - c[1]) / r[1]) - 1) - 0.022, 0.035) * (d > 0) * (x[:, 1] < c[1] + 12)
        b.paint(seam, DARKLT, on=["trunk", "thigh", "breast"])
    b.build(voxel=0.0072, smooth=9, band=0.005, wband=0.035)
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); EYE = [(-1.0, -0.55), (-0.3, 0.05), (0.45, 0.6), (1.0, 0.8), (0.9, -0.1), (0.4, -0.7), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F2CB2E"), (len(u), 1)); c[np.hypot((u + 0.02) / 0.3, (v + 0.15) / 0.44) < 1] = srgb(INK); return c
    E = []
    for s in (1, -1):
        n = unit(*(B.N * s - B.E * 0.34 + np.array([0, 0, 0.05]))); E.append((np.array(tree.ray_cast(Vector(hd(91, 158) + n * 0.3), Vector(-n))[0]), n))
    D.eyes5(b, k.name, E, (0.029, 0.021), EYE, look, STEEL, INK, rim=INK, rimwide=1.2, cut=(0.12, 0.5), shut=1.0, lw=0.22)
    k.export(out)


if __name__ == "__main__":
    skarmory(*args())
