# Ciocanor, the drummer woodpecker (Carpathia No. 10067), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py), grown from Ciocbit (ciocbit.py, through sibling("ciocbit"): the same bird laid over the same
# places of its picture, larger and in steel):
#   blender --background --factory-startup --python sculpts/ciocanor.py -- <the export's Ciocanor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10067-Ciocanor.jpg) and its brief (CP-dex-2, "67. Ciocanor: the drummer
# woodpecker"): the chick grown and forged: its bill a smith's hammer of polished steel, a waisted shaft with a heavy bevelled
# head, seen in near profile; a riveted plate on its forehead that comes down over the eyes in a scowl; a tall scarlet crest
# blown back in flames with two steel quills in it; steel headphones, a mirror of a speaker strapped to its breast; a black
# shoulder with a torn edge over rows of steel feathers, black quills barred with white, dark bars on its belly and thighs,
# steel legs, and a stiff tail tipped with steel. The rings of its blows in the air are left out (a drawn effect).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, hull, sheet, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

b = sibling("ciocbit")
C, av, m, Fur, look, plume, mix = b.C, b.av, b.m, b.Fur, b.look, b.plume, b.mix
ROUND, LEAF, FINGER, UP = b.ROUND, b.LEAF, b.FINGER, b.UP

STEEL, STEELLT, STEELDK, STEELIN = "#A9B9C1", "#D6E1E6", "#66747F", "#46525B"
LOOK = dict(b.LOOK, redlt="#F67C2A", phone="#50616A", phonelt="#8FA2AB", phonein="#3D4A51", phonesurf="metal", leg="#7F8D95", legdk="#57646C", claw="#343D42", rim="#8B8580", rimdk="#39373B",
            disc="#C2CFD4", tail="#2F2E36", tip=STEELLT, tailbars=((0.72, 0.745, STEELIN), (0.745, 0.98, STEEL)), iris=("#B09A90", "#7C665D", "#3A2D29"), lid="#87888B", bare=True,
            cap=[(560, 236), (520, 258), (470, 270), (440, 330), (380, 340), (380, 40), (720, 40), (720, 200), (640, 236)])
U = 0.0012                                                              # the picture's pixels on the model

CREST = (([(604, 262), (552, 208), (474, 176), (394, 146), (348, 112), (334, 63)], (24, 45, 49, 35, 18, 2)), ([(604, 232), (546, 182), (484, 148), (438, 126), (410, 90)], (14, 25, 21, 12, 2)),
         ([(620, 230), (576, 180), (532, 150), (494, 116)], (14, 20, 12, 2)), ([(560, 280), (500, 262), (430, 238), (366, 208), (325, 166)], (22, 44, 40, 22, 2)), ([(540, 300), (490, 300), (432, 290), (394, 274), (358, 255)], (18, 31, 25, 13, 2)))


def hammer(p, S, c):
    """The bill: a cone of steel drawn in to a shaft, and on it the hammer's head, bevelled, its back notched for the shaft."""
    y = lambda px: (S.cx - px) / S.s
    L, D = (STEEL, STEELDK), (STEELLT, STEELDK)
    b.bill(S, c, [(y(638), -22, 34), (y(660), -23, 40), (y(684), -23, 33), (y(706), -21, 26.5), (y(728), -19, 23.5), (y(760), -18, 23)], [L, D, L, D, L], wide=0.8)
    for s in (1, -1):
        S.add(f"gape{s}", outward(tube([(s * 0.8 * r, a, z - 0.12 * r) for a, z, r in ((y(630), -22, 38), (y(660), -23, 40), (y(684), -23, 33), (y(728), -19, 23.5))], [2.8, 2.8, 2.2, 1.4], seg=6, per=3)), "#323B43", fuse=False, surface="metal")
        S.add(f"slit{s}", outward(tube([(s * 28, y(652), -5), (s * 26, y(670), -6), (s * 21, y(690), -8)], [2.4, 3.6, 1.0], seg=6, per=3)), STEELIN, fuse=False, surface="metal")
    zc, X, Z = -18, 41, 82; a0, a1, a2 = y(748), y(788), y(834)          # the head: its back, where its face plate begins, its face
    box = lambda f, g, x0, z0, x1, z1: [(s * x, a, z) for s in (1, -1) for a, x, z in ((f, x0, z0[0]), (f, x0, z0[1]), (g, x1, z1[0]), (g, x1, z1[1]))]
    face = [(s * x, a, zc + t * z) for s in (1, -1) for t in (1, -1) for a, x, z in ((a1, X, Z), (a1, X - 9, Z + 7), (a2 + 9, X, Z), (a2 + 9, X - 9, Z + 7), (a2, X - 10, Z - 10))]
    S.add("hammerface", hull(face), "#B9C8CF", fuse=False, surface="metal")
    S.add("hammerwaist", hull([(s * x, a, zc + t * z) for s in (1, -1) for t in (1, -1) for a, x, z in ((a1 + 1, X - 6, Z - 14), (a0 + 14, X - 9, Z - 34), (a0 + 2, 27, 34))]), STEELDK, fuse=False, surface="metal")
    for t in (1, -1):                                                   # the two horns of its back
        S.add(f"horn{t}", hull([(s * x, a, zc + t * z) for s in (1, -1) for a, x, z in ((a1, X, Z), (a1, X - 9, Z + 6), (a1, X - 3, 40), (a0 + 4, X - 8, Z - 6), (a0, X - 16, Z - 2), (a0 - 2, X - 10, 52), (a0 + 8, X - 16, 46))]), "#94A6AF", fuse=False, surface="metal")
    for s in (1, -1):                                                   # a glint aslant on each cheek of it
        for z, h in ((26, 5.5), (10, 2.4)):
            S.add(f"glint{s}{h}", hull([(s * (X + d), a1 - 5 + (a2 + 14 - a1) * t, zc + z - 28 + 56 * t + v) for d in (-1.5, 0.9) for t in (0, 1) for v in (-h, h)]), "#E9F1F4", fuse=False, surface="metal")
    S.add("button", outward(lathe((0, a2 + 2, zc), (0, -1, 0), [(0, 0), (17, 0), (17, 4), (13, 7), (0, 7.5)], seg=24)), STEELDK, fuse=False, surface="metal")


def plate(p, S, c):
    """The riveted plate over the forehead: a shell on the skull whose lower edge comes down to the bill over both eyes."""
    def at(f, t, lift):
        q, w = math.radians(f), math.radians(t); r = np.array([69, 98, 88]) + lift
        return np.array([math.sin(q) * math.cos(w) * r[0], 6 - math.cos(q) * math.cos(w) * r[1], 4 + math.sin(w) * r[2]])
    low = lambda f: -16 + 28 * min(1.0, abs(f) / 60); high = lambda f: 62 - 10 * (abs(f) / 74) ** 2
    G = np.array([[at(f, low(f) + (high(f) - low(f)) * v, 7 + 2.5 * math.sin(math.pi * v)) for v in np.linspace(0, 1, 11)] for f in np.linspace(-74, 74, 25)])
    S.add("plate", outward(sheet(lambda u, v: G, 25, 11, 8)), "#61727A", fuse=False, surface="metal")
    rim = lambda L, n: S.add(n, outward(tube(L, [4.2] * len(L), seg=8, per=2)), "#85969E", fuse=False, surface="metal")
    F = np.linspace(-74, 74, 17); rim([at(f, low(f), 7) for f in F], "platerim"); rim([at(f, high(f), 7) for f in F], "platetop")
    for s in (1, -1):
        rim([at(74 * s, low(74) + (high(74) - low(74)) * v, 7) for v in np.linspace(0, 1, 5)], f"plateside{s}")
        for i, (f, v) in enumerate(((26, 0.2), (60, 0.24), (18, 0.55), (48, 0.6), (30, 0.86), (62, 0.84))):
            S.add(f"rivet{s}{i}", ell(at(f * s, low(f) + (high(f) - low(f)) * v, 13), (6.5, 6.5, 6.5), sub=2), STEEL, fuse=False, surface="metal")
        strap = [at(q * s, z, 5) for q, z in ((70, 24), (88, 14), (106, 4))]
        S.add(f"strap{s}", outward(m.tress(strap, (15, 14, 12), (1, 0, 0), 0.4, seg=12)[0]), "#5A6A72", fuse=False, surface="metal")
        S.add(f"straprivet{s}", ell(at(86 * s, 15, 12), (5.5, 5.5, 5.5), sub=2), STEEL, fuse=False, surface="metal")


def steel_rows(p, w):
    """Rows of steel feathers, cut to points, under a black shoulder with a torn pale edge."""
    pale = look([(0, STEELIN), (0.4, STEEL), (0.86, STEELLT), (1, "#EDF4F6")], heart=[(0, STEELIN), (0.6, STEELLT), (1, "#F2F7F8")], shade=0.24); dark = look([(0, STEELIN), (0.45, "#8494A0"), (1, STEELLT)], heart=[(0, STEELIN), (0.6, "#B4C2C9"), (1, STEELLT)], shade=0.24)
    kw = dict(shape=BLADE, thick=11, surface="metal")
    w.row("second", 7, [(566, 540), (446, 500)], [(560, 630), (522, 656), (478, 658), (432, 650), (392, 630), (364, 602), (350, 566)], 24, [dark, pale], 13, step=1.0, **kw)
    w.row("covert", 7, [(568, 506), (462, 456)], [(572, 580), (536, 602), (498, 612), (454, 612), (412, 598), (382, 568), (374, 532)], 25, [pale, dark], 20, step=1.0, **kw)
    edge = [look([(0, "#2A2A2C"), (0.62, a), (0.64, a), (1, a)], bars=((0.74, 1.0, "#B9C3C8"),), shade=0.14) for a in (LOOK["black"], "#333335")]
    w.row("lesser", 7, [(560, 486), (478, 440)], [(580, 538), (554, 562), (520, 572), (486, 566), (454, 544), (436, 514), (438, 482)], 25, edge, 27, step=0.7, thick=7, tilt=-3, shape=BLADE)
    w.pad("shoulder", (518, 484), (12, 64, 54), LOOK["black"], off=24, turn=-8)
    for i, (x, y, r, l, t) in enumerate(((486, 454, 7.5, 1.5, 34), (522, 446, 6, 1.5, 22), (554, 470, 5.5, 1.5, 8), (514, 482, 7.5, 1.4, 20), (540, 510, 6.5, 1.4, 12), (478, 496, 7.5, 1.4, 34), (506, 522, 6.5, 1.4, 22), (460, 472, 5, 1.4, 36))):
        b.drop(p, w, f"drop{i}", x, y, r, "#C6C7C7", 35.5, l, t)


BLADE = ((0, 0.5), (0.2, 0.84), (0.46, 1), (0.66, 0.86), (0.82, 0.54), (0.93, 0.22), (1, 0.02))


def quills(p, S):
    """Two steel quills in the crest, on both its sides."""
    Q = look([(0, STEELDK), (0.4, STEEL), (1, STEELLT)], heart=[(0, STEEL), (1, "#EDF4F6")], shade=0.26); w = C.Dress(p.k, 0.0)
    for s in (1, -1):
        for i, (L, h) in enumerate((([(482, 262), (438, 236), (404, 202), (384, 168)], 9), ([(480, 286), (440, 274), (410, 258), (390, 236)], 7))):
            P = [S.H.put((np.array([(s * x, 0, 0)]) + S.own(*q) * (0, 1, 1), []))[0][0] for q, x in zip(L, (34, 39, 31, 20))]
            plume(w, f"steelquill{s}{i}", "head", P, h * p.u, Q, S.H.way(s, 0, 0.1), LEAF, 7 * p.u, surface="metal")


def strap(p, F, c):
    """The strap that holds the speaker, round the breast and under the wings."""
    L = p.ring(620, 556, 540, 96, 100, 20, 340, 25); P = []
    for q in L:
        a, n = F.near(q); P.append(a + n * 1.5 * p.u)
    V, G = tube(P, [12.5 * p.u] * len(P), seg=12, per=2)
    p.k.add("strap", outward((V, G)), "#56666E", "body", fuse=False, surface="metal")


def bars(D, x, pm, pn, py, body):
    """Dark bars across the belly, sagging in the middle, and round the thighs."""
    c = srgb(LOOK["black"])
    for z, lo, hi, w in ((640, 548, 690, 6.5), (668, 520, 680, 7.5), (700, 520, 660, 7)):
        sag = z + 16 * np.cos(np.clip((pm - 606) / 95, -1.5, 1.5)) - 0.12 * (pm - 606)
        D = mix(D, c, body * inside(np.abs(py - sag + 3 * tri(pn / 17)) - w, 3) * inside(lo - pm, 8) * inside(pm - hi, 8) * inside(494 - pn, 6))
    return D


CUT = [(-1.0, -0.12), (-0.5, 0.26), (0.0, 0.54), (0.5, 0.74), (0.92, 0.76), (1.04, 0.1), (0.86, -0.5), (0.46, -0.88), (0.0, -1.0), (-0.5, -0.92), (-0.86, -0.68)]


def ciocanor(src, out_path):
    c = LOOK; k = Kit(src, coat="fur"); p = C.Picture(k, U, 530, 893, 21.5)
    b.trunk(p, c); S = b.skull(p, c); b.speaker(p, c, R=72, surf="metal")
    F = Fur(k, 0.0075, 4, seed=67)
    b.falls(p, F, c); b.wing(p, c, own=steel_rows); b.tail(p, c); b.legs(p, c, r=1.05); strap(p, F, c)
    b.crest(p, S, c, CREST, ((330, 60), (362, 90), (400, 106), (480, 118), (560, 138))); quills(p, S); hammer(p, S, c); b.phones(p, S, c); plate(p, S, c)
    m.brow(k, S.H, F.tree, S.own(588, 296, 60), (0.93, -0.36, 0.02), [(-1.25, -0.04), (-0.45, 0.46), (0.4, 0.86), (1.2, 0.98)], (27 * p.u, 27 * p.u), [3 * p.u, 6 * p.u, 5.5 * p.u, 2 * p.u], "#2C2B2D", f=0.7)
    m.build(k, b.skin(p, S, c, own=bars), voxel=0.0062, smooth=4, band=0.007, wband=0.04)
    eye = av.round_eye([(0, c["iris"][0]), (0.5, c["iris"][1]), (1, c["iris"][2])], c["ink"], c["ink"], at=(-0.1, -0.02), size=0.44, glint=((-0.3, 0.24, 0.2), (0.24, -0.42, 0.11)))
    b.eyes(p, S, c, half=(27, 27), outline=CUT, at=(588, 296, 60), eye=eye)
    k.export(out_path)


if __name__ == "__main__":
    ciocanor(*args())
