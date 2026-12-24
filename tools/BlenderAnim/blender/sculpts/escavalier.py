# Escavalier (No. 589) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/escavalier.py -- <the export's Escavalier.glb> <out.glb>
# From its two pictures: a knight in another creature's house. A visored helm under a crest as wide as it is tall, a snail's
# shell worn for armour, a lance of red and bone on either hand held low for the charge. In the picture's pixels (560)
# on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BONE, BONELT, BONEDK, CREST, CRESTDK, GOLD, GOLDDK, BLUE, DARK, WHITE, INK = "#CFC6BA", "#ECE6DC", "#948A7E", "#D8405A", "#962640", "#F0C050", "#B4862C", "#3A86BE", "#3A3840", "#FAFAF6", "#17131A"
B = L_.Short(290, 534, 0.00175, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def escavalier(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BONE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(312, 268, 0.0), (312, 316, 0.0), (300, 366, 0.0)], [40, 46, 54], 34), c=BLUE); A("breast", T([(302, 300, 0.02), (300, 322, 0.025), (290, 350, 0.03)], [37, 43, 44], 30), c=GOLD); A("face", ell(at(298, 250, 0.012), (56 * Q, 54 * Q, 42 * Q), sub=5), "head", DARK)
    # the helm and its visor, two slots in it
    def dome(V):
        V = V.copy(); f = V @ unit(*(-E * 0.8 + N * 0.45)); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.28, V[:, 2]); return V * (1 + 0.18 * np.clip(f, 0, 1) ** 3)[:, None]
    J("helm", ell(at(306, 236, 0.0), (74 * Q, 66 * Q, 56 * Q), deform=dome, sub=5), "head", BONE, "shell"); J("visor", hull([np.array(at(x, y, d)) for x, y, d in ((226, 252, 0.07), (218, 262, 0.065), (252, 212, 0.095), (304, 198, 0.112), (356, 214, 0.095), (362, 240, 0.09), (304, 246, 0.135), (258, 258, 0.112), (300, 236, 0.02), (240, 236, 0.0), (344, 236, 0.01), (244, 246, 0.115))], merge=6), "head", BONE, "shell")
    for i, (x, y) in enumerate(((262, 238), (290, 230))):
        J(f"slot{i}", T([(x - 6, y + 14, 0.122), (x + 1, y, 0.127), (x + 8, y - 14, 0.120)], [2, 8, 2], 14), "head", INK)
    # the crest: a fan of bone and a plume of red
    pad(b, B, "fan", [(284, 200), (276, 168), (250, 140), (236, 128), (270, 112), (320, 108), (366, 118), (376, 128), (346, 150), (330, 200)], 0.0, BONE, "head", thick=0.05, fields=[([(292, 190), (282, 124), (285, 123), (296, 190)], BONEDK), ([(306, 188), (308, 120), (311, 120), (310, 188)], BONEDK), ([(318, 190), (336, 126), (339, 127), (322, 190)], BONEDK)]); pad(b, B, "plume", soft([(238, 128), (222, 138), (210, 158), (216, 182), (190, 180), (172, 160), (168, 128), (186, 92), (220, 62), (266, 42), (320, 36), (372, 48), (414, 82), (438, 124), (444, 168), (440, 192), (414, 194), (398, 184), (406, 170), (400, 146), (380, 126), (346, 112), (300, 108), (262, 114)]), 0.0, CREST, "head", thick=0.085)
    # its shell: a snail's, wound in upon itself
    def snail(n, x, y, d, r0, bone, s=1, flat=0.62, col=BONE, a0=-0.35, turns=2.1):
        a = np.linspace(a0, a0 + 2 * math.pi * turns, 64) * s; u = np.linspace(0, turns, 64); r = r0 * 0.60 * 0.42 ** u; P = [np.array(at(x + q * math.cos(t), y + q * math.sin(t), d + 0.020 * w)) for q, t, w in zip(r, a, u)]; V, F = outward(tube(P, r0 * 0.44 * Q * 0.50 ** u, seg=24, per=2)); V = np.array(V); S = np.array(P); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; c = S[-1]; ra = S[i] - c; ra = ra / np.maximum(1e-9, np.linalg.norm(ra, axis=1))[:, None]; w = (0.75 * smoothstep(0.5, 1.0, np.abs((o * ra).sum(1)) / np.maximum(1e-9, np.linalg.norm(o, axis=1))))[:, None]; b.add(n, (V, F), None, bone, tint=srgb(col) * (1 - w) + srgb(BONEDK) * w, fuse=False, surface="shell")
    snail("shell", 254, 362, 0.075, 78, "body", 1); J("shellb", ell(at(260, 364, 0.04), (72 * Q, 44 * Q, 60 * Q), sub=5), "body", BONE, "shell"); J("shellc", ell(at(330, 340, -0.09), (76 * Q, 40 * Q, 66 * Q), sub=5), "body", BONE, "shell")
    snail("pauldR", 388, 272, 0.045, 54, "armR", -1, turns=1.4); J("pauldRb", ell(at(388, 272, 0.02), (49 * Q, 26 * Q, 47 * Q), sub=5), "armR", BONE, "shell"); J("pauldL", ell(at(232, 280, -0.10), (46 * Q, 24 * Q, 46 * Q), sub=5), "armL", BONE, "shell")
    # the lances
    def lance(n, p, q, r, bone, bands=6):
        p, q = np.array(at(*p)), np.array(at(*q)); d = q - p; L = np.linalg.norm(d); d = d / L
        for i in range(bands):
            f0, f1 = i / bands, (i + 1) / bands; R0, R1 = r * (1 - f0) ** 0.92, r * (1 - f1) ** 0.92; J(f"{n}{i}", lathe(p + d * L * f0, d, [(0, 0), (R0 * 0.98 * Q, 0), (R0 * Q, 2 * Q), ((R1 + 0.4) * Q, L * (f1 - f0)), (0, L * (f1 - f0) + 0.0005)], seg=30), bone, CREST if i % 2 == 0 else BONELT, "shell")
    J("armR", T([(376, 262, 0.05), (410, 274, 0.07), (436, 304, 0.08)], [15, 15, 18], 20), "armR", DARK); J("hubR", ell(at(436, 318, 0.08), (42 * Q, 40 * Q, 37 * Q), sub=5), "armR", BONE, "shell"); lance("lanceR", (424, 332, 0.082), (290, 524, 0.11), 31, "armR"); J("pommelR", T([(446, 296, 0.078), (454, 274, 0.076), (466, 252, 0.074), (482, 222, 0.07)], [20, 25, 17, 0.9], 24), "armR", BONE, "shell"); J("collarR", lathe(np.array(at(428, 326, 0.081)), unit(*(np.array(at(290, 524, 0.11)) - np.array(at(424, 332, 0.082)))), [(0, 0), (34 * Q, 0), (38 * Q, 8 * Q), (33 * Q, 16 * Q), (0, 16 * Q)], seg=32), "armR", BONELT, "shell")
    J("armL", T([(232, 282, -0.10), (196, 318, -0.10), (178, 346, -0.09)], [14, 14, 16], 20), "armL", DARK); J("hubL", ell(at(172, 352, -0.09), (32 * Q, 30 * Q, 29 * Q), sub=5), "armL", BONE, "shell"); lance("lanceL", (166, 358, -0.09), (62, 436, -0.075), 25, "armL")
    J("tail", T([(302, 394, -0.02), (290, 432, -0.02), (264, 474, -0.01)], [40, 28, 0.9], 28), "body", CREST, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.55 * smoothstep(2.4, 0.8, np.abs((X(P)[:, 1] - 262) % 16 - 8)) * (dep(P) > 0.02), GOLDDK, on=["breast"])
    J("fang", T([(278, 262, 0.098), (276, 272, 0.103), (274, 282, 0.10)], [5, 4, 0.7], 12), "head", WHITE, "shell")
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.028)
    EYE = [(-1.0, -0.2), (0.0, 0.5), (1.0, 0.6), (0.7, -0.5), (0.0, -0.85), (-0.7, -0.6)]
    def look(u, v):
        c = np.tile(srgb(GOLD), (len(u), 1)); c[np.hypot((u + 0.1) / 0.3, (v + 0.05) / 0.6) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(318, 262, 0.0), N * 0.97 + E * 0.05 - UP * 0.15), (at(258, 268, 0.0), N * 0.75 - E * 0.65 - UP * 0.1)], (0.032, 0.024), EYE, look, "#5A5864", rimwide=1.0, cut=(0.2, 0.5), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    escavalier(*args())
