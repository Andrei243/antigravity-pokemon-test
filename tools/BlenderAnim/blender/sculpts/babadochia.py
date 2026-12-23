# Babadochia (Carpathia No. 10206) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/babadochia.py -- <the export's Babadochia.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10206-Babadochia.jpg) and its brief (CP-dex-4-folk-and-legends.md,
# 206): Baba Dochia of the legend, who shed her nine coats as the March sun warmed her. Dochita grown tall and old: the
# same bundle of sheepskins, its middle coat gone grey and crusted with snow, the outermost white one slipping off her
# shoulder and round her back; out of the hood a stern, kind sheep's face of blue, white brows over it, ears held level, her
# beard gathered under the chin in one long braid with a tie; blue cloven hands, and a tall crooked staff heavy with snow
# and ice. Snowdrops open where she stands. The coats, the shawl, the rolls, the ice and the staff are dochita.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

d = sibling("dochita")
la, ie, lu, mix, tint, tress = d.la, d.ie, d.lu, d.mix, d.tint, d.tress

GREY = ("#C3BFBB", "#ABA7A7", "#8A878D", "#65636E")
SKIN, SKIN2, EAR, EARIN, NOSE, HAND = "#A3C2E8", "#BDD5F0", "#95B5DF", "#6E8FC2", "#4A72B4", "#5F84B8"
HAIR = ("#F1F3F2", "#DDE4E9", "#B3C1D0", "#8496AE")
TIE, INK, LID = "#5F7391", "#1C2A40", "#4F6D9C"
S, VOXEL, SMOOTH = 1.87, 0.0082, 3
STAFF = [(0.236, 0.003), (0.244, 0.11), (0.262, 0.235), (0.268, 0.318), (0.25, 0.4), (0.23, 0.476), (0.246, 0.53), (0.285, 0.553), (0.324, 0.52), (0.32, 0.478), (0.292, 0.458)]


def staff_line():
    """The staff's places: the picture's own, across the front camera's view, beside the +X hand."""
    return [((0.279 + 0.853 * (u - 0.262)) * S, (-0.058 + 0.522 * (u - 0.262)) * S, max(z, 0.006) * S) for u, z in STAFF]


def head_frame(k):
    return lu.Frame(k, np.array((0.004, -0.142, 0.384)) * S, 0.059 * S, yaw=5, pitch=-4)


def add_face(k, W, F):
    F.add("skull", ell((0, 0.05, 0.1), (1.02, 0.95, 1.05)), SKIN)
    F.add("face", la.loft([((0, -0.35, 0.05), 0.78, 0.9, 0.6), ((0, -0.75, -0.2), 0.62, 0.66, 0.46), ((0, -1.12, -0.48), 0.52, 0.5, 0.38), ((0, -1.36, -0.72), 0.46, 0.36, 0.3)], (0, -0.45, 0.85)), SKIN)
    F.add("cheek", ell((0.42, -0.5, -0.28), (0.4, 0.4, 0.4)), SKIN, both=True)
    F.add("lip", ell((0.19, -1.38, -0.9), (0.25, 0.22, 0.17)), SKIN2, both=True)
    F.add("chin", ell((0, -1.24, -1.06), (0.26, 0.22, 0.15)), SKIN2)
    fur = lu.Fur(k, VOXEL, SMOOTH, 1)
    F.add("nose", outward(ell((0, -1.61, -0.68), (0.27, 0.11, 0.15), sub=3, deform=lambda V: V * np.stack([1 + 0.6 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    la.lips(k, F, fur.tree, r=0.034, split=(-0.82, -0.9, -0.98), line=((0.0, -0.98), (0.14, -0.99), (0.28, -1.05), (0.4, -1.15)), ink="#3F5E94")
    # white brows, low toward the nose, and the ears held level before the hood
    for s in (1, -1):
        P = [(s * x, y, z) for x, y, z in ((0.2, -0.98, 0.5), (0.42, -1.02, 0.6), (0.72, -0.92, 0.66), (1.0, -0.64, 0.56))]
        V, t, u = tress([F.at(p) for p in P], [q * F.g for q in (0.13, 0.2, 0.2, 0.06)], F.way((s * 0.4, -1, 0.2)), 0.8, seg=12); tint(k, f"brow{s}", V, mix(np.tile(srgb(HAIR[0]), (len(t), 1)), HAIR[2], smoothstep(0.4, 0.95, u) * 0.8), "body", share=W.head, surface="fur")
        b = "earR" if s > 0 else "earL"; n = F.way((s * 0.1, -0.95, 0.25)); A = [F.at((s * x, y, z)) for x, y, z in ((0.92, -0.5, 0.42), (1.4, -0.72, 0.5), (1.95, -0.8, 0.42), (2.35, -0.8, 0.22))]
        sh = lambda P, b=b: {b: np.full(len(P), W.nod), "body": np.full(len(P), 1 - W.nod)}
        for tag, c, rr, off, f in (("ear", EAR, (0.2, 0.36, 0.34, 0.03), 0.0, 0.42), ("earin", EARIN, (0.08, 0.21, 0.2, 0.01), 0.085, 0.4)):
            V, t, u = tress([p + n * off * F.g for p in A], [q * F.g for q in rr], n, f, seg=14); tint(k, f"{tag}{s}", V, np.tile(srgb(c), (len(t), 1)), b, share=sh, surface="skin")


def add_beard(k, W, cream=None):
    """The beard from both cheeks to the chin, and its braid: three strands plaited, a tie, the loose end."""
    for s in (1, -1):
        W.roll(f"beard{s}", [(s * 0.084, -0.12, 0.385), (s * 0.09, -0.148, 0.345), (s * 0.066, -0.198, 0.305), (s * 0.02 + 0.008, -0.238, 0.281)], (0.02, 0.026, 0.028, 0.022), (0.022, 0.024, 0.026, 0.024), (cream or d.CREAM), seed=51 + s, nv=44, nu=26, share=W.head, r=0.024, amp=0.013)
    top, low = np.array((0.008, -0.258, 0.292)), np.array((0.022, -0.268, 0.152)); n = 64; t = np.linspace(0, 1, n); mid = top + (low - top) * t[:, None] + np.outer(np.sin(t * math.pi), (0, -0.012, 0))
    sh = lambda P: (lambda w: {"head": w, "body": 1 - w})(0.3 * smoothstep(0.1, 0.3, P[:, 2] / S))
    for j in range(3):
        a = 2 * math.pi * (t * 1.25 + j / 3); A = np.interp(t, [0, 0.1, 1], [0.014, 0.022, 0.017]); L = mid + np.stack([A * np.sin(a), -0.0105 * np.sin(2 * a), np.zeros(n)], 1)
        R = np.interp(t, [0, 0.15, 1], [0.019, 0.0225, 0.0165]) * S; V, q, u = tress(L * S, R, (0, -1, 0), 0.72, seg=12, per=1); z = np.interp(q, t, np.sin(2 * a))
        tint(k, f"braid{j}", V, mix(mix(np.tile(srgb(HAIR[0]), (len(q), 1)), HAIR[2], smoothstep(0.55, 0.95, np.abs(u)) * 0.85), HAIR[3], smoothstep(0.1, -0.9, z) * 0.75), "body", share=sh, surface="fur")
    k.add("tie", outward(ell(low * S + (0, 0, -0.004 * S), (0.022 * S, 0.019 * S, 0.0105 * S), sub=3)), TIE, "body", fuse=False, surface="cloth")
    for j, (x, L) in enumerate(((-0.016, 0.052), (0.016, 0.05), (0.0, 0.066))):
        V, q, u = tress([(low + p) * S for p in ((0, 0, 0), (x * 0.9, -0.004, -0.02), (x * 1.3, -0.002, -0.038), (x * 0.8 + 0.004, 0.0, -L))], [0.012 * S, 0.0155 * S, 0.013 * S, 0.001], (0, -1, 0), 0.7, seg=10); tint(k, f"end{j}", V, mix(np.tile(srgb(HAIR[0]), (len(q), 1)), HAIR[2], smoothstep(0.5, 1.0, np.abs(u)) * 0.8), "body", surface="fur")


def snowdrops(k):
    """Two clumps of snowdrops at her feet."""
    for c, (x, y, turn) in enumerate(((-0.16, -0.17, 0.4), (0.222, -0.13, 2.4))):
        for i, (a, h) in enumerate(((turn, 0.078), (turn + 2.6, 0.058))):
            o = np.array((x, y, 0.006)); w = np.array([math.cos(a), math.sin(a) * 0.5, 0]); P = [o, o + w * 0.006 + (0, 0, h * 0.6), o + w * 0.02 + (0, 0, h), o + w * 0.036 + (0, 0, h * 0.9)]
            k.add(f"stem{c}{i}", tress([p * S for p in P], [0.0048 * S] * 3 + [0.0036 * S], None, 1.0, seg=7)[0], "#5E8C62", "root", fuse=False, surface="leaf"); b = P[-1]
            for j in range(3):
                g = 2 * math.pi * j / 3; e = np.array([math.cos(g), math.sin(g), 0]); k.add(f"petal{c}{i}{j}", tress([p * S for p in (b, b + e * 0.009 - (0, 0, 0.012), b + e * 0.012 - (0, 0, 0.026), b + e * 0.007 - (0, 0, 0.036))], [0.004 * S, 0.0095 * S, 0.009 * S, 0.001], e, 0.5, seg=8)[0], "#F0F5F7", "root", fuse=False, surface="leaf")
        k.add(f"blade{c}", tress([np.array(p) * S for p in ((x, y + 0.006, 0.006), (x - 0.012, y, 0.03), (x - 0.03, y - 0.004, 0.046))], [0.006 * S, 0.007 * S, 0.001], (0, -1, 0.3), 0.4, seg=8)[0], "#4F7E58", "root", fuse=False, surface="leaf")


def babadochia(src, out, snow=d.SNOW, cream=d.CREAM, grey=GREY, pale=d.DEEP, own=None):
    k = Kit(src, coat="fur"); W = d.Woman(k, S, nod=0.3); W.name = "babadochia"
    W.coats((grey, cream, pale)); W.hood(snow); W.shawl(snow); W.fringe(cream, low=0.02); W.feet(); d.add_ice(W)
    # the muffler lies lower than Dochita's: the whole face looks out over it
    W.roll("muffler", [(-0.128, -0.06, 0.37), (-0.12, -0.13, 0.322), (-0.07, -0.178, 0.286), (0.01, -0.196, 0.27), (0.085, -0.17, 0.288), (0.12, -0.11, 0.33)], (0.034, 0.042, 0.04, 0.036, 0.04, 0.034), 0.034, cream, seed=31, nv=70, share=W.head)
    # the outermost coat, slipped off the -X shoulder and lying round her back, ice along its hem
    W.roll("slipped", [(-0.205, -0.06, 0.3), (-0.226, 0.0, 0.345), (-0.196, 0.105, 0.345), (-0.1, 0.19, 0.312), (0.03, 0.21, 0.275), (0.14, 0.165, 0.25), (0.198, 0.085, 0.24)], (0.05, 0.075, 0.09, 0.095, 0.085, 0.07, 0.045), (0.03, 0.04, 0.04, 0.04, 0.04, 0.036, 0.03), snow, seed=57, nu=40, nv=100, o=(0, 0.0, 0.3), r=0.038, amp=0.02)
    for i, (x, y, z, L) in enumerate(((-0.232, -0.02, 0.262, 0.07), (-0.226, 0.012, 0.262, 0.045), (-0.16, 0.18, 0.236, 0.06), (-0.05, 0.236, 0.206, 0.07), (-0.03, 0.238, 0.205, 0.045), (0.1, 0.222, 0.186, 0.06))):
        d.ice(k, f"slipice{i}", [((x * S, y * S, z * S), L * S, 0.0095 * S)])
    W.sleeve(-1, [(-0.17, -0.02, 0.265), (-0.186, -0.08, 0.235), (-0.178, -0.135, 0.19), (-0.158, -0.162, 0.15)], (0.045, 0.056, 0.062, 0.056), cream, HAND, 37)
    W.sleeve(1, [(0.17, -0.03, 0.262), (0.212, -0.062, 0.246), (0.25, -0.078, 0.236)], (0.045, 0.054, 0.05), cream, HAND, 39)
    for i, x in enumerate((-0.014, 0.012)):
        k.add(f"finger{i}", outward(ell(np.array((-0.152 + x, -0.176 + 0.004 * i, 0.11)) * S, np.array((0.016, 0.017, 0.028)) * S, sub=3)), HAND, "armL", fuse=False, surface="skin")
        k.add(f"grip{i}", outward(ell(np.array((0.268, -0.076, 0.23 + 0.024 * i)) * S, np.array((0.026, 0.026, 0.0155)) * S, rot=(0, 10, 28), sub=3)), HAND, "armR", fuse=False, surface="skin")
    d.crook(k, staff_line(), 0.0138 * S, d.HELD, (0.7, 0.9), ((0.66, 0.062), (0.64, 0.036), (0.985, 0.075), (0.965, 0.045), (0.82, 0.03), (0.5, 0.05)), S=S)
    F = head_frame(k); add_face(k, W, F); add_beard(k, W, cream); snowdrops(k)
    if own:
        own(k, W, F)
    k.weigh = lambda P, w, b: d.nodding(P, w, b, W.nod)
    def skin(P, C):
        q = F.back(P); return mix(C, "#7F9FD0", smoothstep(0.62, 0.9, np.abs(q[:, 0])) * smoothstep(0.2, -0.3, q[:, 2]) * 0.6)
    la.build(k, skin, voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.04)
    lu.eyes(k, F, (0.54, -0.82, 0.12), (0.62, -0.78, 0.1), (0.3, 0.26), d.ROUND, d.frost_eye, SKIN, INK, rim="#5377AE", up=(0, 0, 1), line=0.18, rimwide=1.18, lift=0.0055)
    k.export(out)


if __name__ == "__main__":
    babadochia(*args())
