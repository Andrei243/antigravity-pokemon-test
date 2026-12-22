# Ciocbit, a woodpecker chick (Carpathia No. 10066), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py), on the frame of the standing birds (cocosel.py, through sibling("cocosel")):
#   blender --background --factory-startup --python sculpts/ciocbit.py -- <the export's Ciocbit.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10066-Ciocbit.jpg) and its brief (CP-dex-2, "66. Ciocbit: a woodpecker
# chick"): a woodpecker leaning back on the prop of its stiff black tail, its head turned almost to profile: a long straight
# chisel of a bill with two dark bands, a scarlet cap that streams back in flames, a white cheek under a dark line through a
# round brown eye, a black stripe from the bill down the side of its neck; dark headphones over the cap; on its white breast
# a round speaker with a sound wave on it; a black shoulder with pale drops, a fall of grey feathers with dark ones, and long
# black quills barred with white; grey spotted thighs and short strong grey legs with great claws. The puffs of rhythm in the
# air are left out (a drawn effect).
#
# Written to be grown from: ciocanor.py takes it through sibling("ciocbit") and builds the same bird, larger, with a style of
# its own (LOOK below) and its own steel.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

C = sibling("cocosel")
av, m, Fur, look, plume, mix = C.av, C.m, C.Fur, C.look, C.plume, C.mix
ROUND, LEAF, FINGER, UP = C.ROUND, C.LEAF, C.FINGER, C.UP

LOOK = dict(
    black="#3A3A3C", blacklt="#56575A", white="#E0E0DD", grey="#A7A8A8", greydk="#7C7D82", mid="#CBCBC8", lilac="#8E8998", red="#EE4218", redlt="#FB8A35", reddk="#A92E16",
    bill="#A89C8A", billlt="#C4B8A4", billdk="#6E6360", band="#38352F", phone="#3C3C3E", phonelt="#8F9092", phonein="#48484A", phonesurf="plastic",
    leg="#A2998B", legdk="#7A7166", claw="#463F3A", rim="#8C857C", rimdk="#3B3A38", disc="#D6D5CF", wave="#38383A", tail="#2F2E36", taillt="#4B4A56", tip="#4B4A56",
    iris=("#8C6C62", "#5E4640", "#2A1E1C"), lid="#9C9D9F", ink="#131214")


def within(px, py, poly):
    """How far each place is outside a polygon of the picture (below nought inside it)."""
    Q = np.array(poly, float); P = np.stack([px, py], 1); d = np.full(len(P), 1e9); ins = np.zeros(len(P), bool)
    for a, b in zip(Q, np.roll(Q, -1, 0)):
        e = b - a; t = np.clip(((P - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * e, axis=1))
        ins ^= ((a[1] > P[:, 1]) != (b[1] > P[:, 1])) & (P[:, 0] < (b[0] - a[0]) * (P[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(ins, -d, d)


class Skull:
    """The head in the picture's pixels: at(px, py, x) is the place of the head seen there from the game's front camera, x out
    from its midline; put and way take (x, back, up) from its middle. seen gives a place's picture, the far cheek as the near."""

    def __init__(self, p, cx, cy, yaw, pitch=0, size=1.0):
        self.H = m.Head(p.d.out(p.at(cx, cy)), pitch, yaw, p.u * size); v = math.radians(yaw + 31.5)
        self.cx, self.cy, self.c, self.s, self.k = cx, cy, math.cos(v), math.sin(v), p.k

    def own(self, px, py, x=0.0):
        return np.array([x, (self.cx - px - x * self.c) / self.s, self.cy - py])

    def seen(self, P):
        q = (P - self.H.o) @ self.H.M / self.H.s
        return q, self.cx - q[:, 1] * self.s - np.abs(q[:, 0]) * self.c, self.cy - q[:, 2]

    def add(self, name, shape, colour, bone="head", **kw):
        self.k.add(name, self.H.put(shape), colour, bone, **kw)


# ==== the body =================================================================================================================
def trunk(p, c):
    p.ball("body", 556, 590, (90, 166, 100), c["white"], "body", rot=(-42, 0, 0))
    p.ball("breast", 634, 498, (90, 88, 104), c["white"], "body", rot=(-10, 0, 0))
    p.ball("rump", 444, 696, (52, 66, 44), c["greydk"], "tail", rot=(-34, 0, 0))
    a = [p.at(*q) for q in ((620, 474), (596, 418), (584, 362), (586, 312))]
    p.d.add("neck", tube(a, [r * p.u for r in (92, 78, 68, 62)]), c["white"], "head"); p.d.add("neckroot", tube(a[:2], [94 * p.u, 80 * p.u]), c["white"], "body")
    for s, b, px in ((1, "R", 508), (-1, "L", 548)):
        o = np.array([54 * s, 0, 0]) * p.u
        p.d.add(f"thigh{b}", tube([p.at(px + 14, 650) + o * 0.9, p.at(px - 2, 706) + o, p.at(px - 14, 762) + o], [r * p.u for r in (62, 47, 25)]), c["grey"], f"leg{b}")


def legs(p, c, r=1.0):
    for side, s, px, turn in (("R", 1, 508, 2), ("L", -1, 548, -4)):
        o = lambda q, x: q + np.array([x * s, 0, 0]) * p.u
        hip, knee, foot = o(p.at(px - 20, 740), 54), o(p.at(px - 24, 786), 55), o(p.at(px + 26, p.g - 16), 58)
        C.shank(p, "shin", side, hip, knee, foot, [q * r for q in (15, 17, 13.5, 15)], c["leg"], c["claw"], 3, c["legdk"], 92, 13 * r, 44, toes=(-32, 0, 32, 178), turn=turn, scutes=3, scute=c["legdk"])


def thigh_falls(p, F, c):
    for s, b, px in ((1, "R", 508), (-1, "L", 548)):
        for r, (py, R, dx, n, L, col) in enumerate(((764, 23, -14, 7, 36, c["grey"]),)):
            line = [p.d.out(p.at(px + dx, py) + np.array([54 * s + s * math.cos(a) * R, math.sin(a) * R, 0]) * p.u) for a in np.radians(np.linspace(-170, 175, 15))]
            p.fall(F, f"cuff{b}{r}", line, (0.05 * s, 0.05, -1), n, L, 22, col, f"leg{b}", lift=2 * p.u, ridge=0.14)


def falls(p, F, c):
    """The coat: the pale belly's torn falls, the vent, and the black of the back with its lighter edges."""
    thigh_falls(p, F, c)

    back = lambda px, py, w: [p.d.out(p.at(px, py) + np.array([x * w, 0, -abs(x) ** 2 * w * 0.5]) * p.u) for x in np.linspace(-1, 1, 11)]
    for r, (px, py, w, n, col) in enumerate(((388, 690, 40, 5, c["greydk"]), (420, 640, 52, 5, c["black"]), (450, 588, 60, 6, c["blacklt"]), (478, 536, 66, 6, c["black"]), (502, 486, 70, 7, c["blacklt"]), (512, 440, 66, 7, c["black"]))):
        p.fall(F, f"mantle{r}", back(px, py, w), (0, 1, -1.1), n, 36, 34, col, "tail" if r == 0 else "body")
    p.fall(F, "ventfall", p.ring(440, 716, 706, 52, 62, -30, 210), (0, 0.8, -0.8), 9, 34, 24, c["lilac"], "tail")


def drop(p, w, name, px, py, r, colour, off, long=1.0, turn=0.0):
    """A round mark that lies on the folded wing, r pixels across its half."""
    q = math.radians(turn); V, G = ell((0, 0, 0), (1, 1, 1), sub=2); V = np.asarray(V); P = []
    for x, y, z in V:
        a, b = y * r * math.cos(q) - z * r * long * math.sin(q), y * r * math.sin(q) + z * r * long * math.cos(q)
        P.append(w.at(px + a, py + b, off + 2.6 * x))
    p.d.add(name, outward((np.array(P), G)), colour, "wing{s}", mirror=True, fuse=False)


def wing(p, c, own=None):
    """The folded wing from its black shoulder to the point past the rump."""
    w = C.Fold(p, (552, 452), (250, 740), (82, 98, 100, 84, 58, 26), 92, sag=(8, 44))
    w.pad("wingmass", (468, 546), (13, 124, 50), c["black"], off=-10)
    Q = [lambda bars, a=a: look([(0, a), (0.8, a), (0.9, c["lilac"]), (1, c["greydk"])], bars=bars, shade=0.14) for a in (c["black"], "#2E2E30")]
    w.row("quill", 8, [(536, 610), (452, 548)], [(452, 694), (400, 712), (340, 726), (280, 740), (248, 742), (254, 716), (278, 678), (312, 628)], 19, Q, 3, step=1.5, bars=((0.5, 0.555, c["white"]), (0.635, 0.69, c["white"]), (0.77, 0.82, c["white"])), shape=FINGER, thick=8)
    if own:
        own(p, w)
        return w
    R2 = [look([(0, "#242426"), (0.5, a), (0.9, b), (1, c["greydk"])], shade=0.2) for a, b in ((c["black"], c["blacklt"]), ("#313133", "#4A4B4E"))]
    w.row("second", 7, [(566, 540), (446, 500)], [(562, 622), (530, 644), (492, 652), (450, 644), (408, 630), (374, 606), (358, 574)], 26, R2, 13, step=1.0)
    R1 = [look([(0, c["greydk"]), (0.4, a), (0.88, a), (1, b)], shade=0.12) for a, b in ((c["grey"], "#D2D3D2"), ("#9A9B9C", "#C4C5C5"))]
    w.row("covert", 7, [(568, 506), (462, 456)], [(566, 572), (534, 594), (498, 606), (458, 608), (418, 598), (388, 574), (376, 540)], 27, R1, 20, step=1.0)
    for i, (x, y, r, l) in enumerate(((410, 560, 12, 1.2), (452, 576, 12.5, 1.1), (496, 574, 12, 1.1), (536, 560, 11, 1.1), (428, 520, 12, 1.0), (392, 532, 9, 1.2))):
        drop(p, w, f"spot{i}", x, y, r, c["black"], 30, l, 12)
    shoulder(p, w, c)
    return w


def shoulder(p, w, c):
    w.row("lesser", 7, [(560, 486), (478, 440)], [(576, 530), (552, 552), (520, 560), (488, 554), (460, 534), (446, 508), (450, 484)], 24, [look([(0, "#2A2A2C"), (0.7, a), (1, c["blacklt"])], shade=0.12) for a in (c["black"], "#333335")], 27, step=0.7, thick=6, tilt=-3)
    w.pad("shoulder", (518, 484), (12, 68, 58), c["black"], off=24, turn=-8)
    for i, (x, y, r, l, t) in enumerate(((486, 452, 7.5, 1.5, 34), (520, 446, 6, 1.5, 22), (552, 470, 5.5, 1.5, 8), (512, 480, 7.5, 1.4, 20), (538, 508, 6.5, 1.4, 12), (478, 494, 7.5, 1.4, 34), (504, 520, 6.5, 1.4, 22), (462, 470, 5, 1.4, 36))):
        drop(p, w, f"drop{i}", x, y, r, "#C6C7C7", 35.5, l, t)


def tail(p, c):
    """Two pairs of stiff feathers and the prop between them, from under the rump back and down to the ground, turned so that
    both of the game's cameras see their faces."""
    T = [look([(0, "#232229"), (0.6, a), (0.94, a), (1, c["tip"])], bars=c.get("tailbars", ()), heart=[(0, "#232229"), (0.5, c["taillt"]), (0.7, c["taillt"]), (0.71, c["tip"]), (1, c["tip"])] if "tailbars" in c else [(0, "#232229"), (0.5, c["taillt"]), (1, c["taillt"])], shade=0.2) for a in (c["tail"], "#26252C")]
    for i, (tip, h, x, z) in enumerate((((106, 886), 25, 0, 0), ((150, 884), 23, 24, -4), ((160, 866), 23, -24, 4), ((232, 858), 22, 38, -8), ((244, 838), 22, -38, 8))):
        P = [p.at(430 + (tip[0] - 430) * t, 706 + z + (tip[1] - 706 - z) * t ** 1.08, x * (0.35 + 0.65 * t)) for t in (0, 0.35, 0.7, 1)]
        plume(p.d, f"tail{i}", "tail", P, h * p.u, T[i % 2], (0.72, 0, 0.69), PROP, 13 * p.u, tilt=4, n=6)


PROP = ((0, 0.6), (0.2, 0.86), (0.6, 1), (0.8, 0.86), (0.92, 0.46), (1, 0.04))


# ==== the speaker ==============================================================================================================
def speaker(p, c, R=70, turn=24, surf="plastic"):
    """A round speaker in the middle of the breast, turned toward the game's front camera. The breast swells to hold it."""
    a = math.radians(turn); n = unit(math.sin(a), -math.cos(a), 0.06); b = p.at(634, 530) + n * 68 * p.u; u = p.u
    x = unit(*np.cross(n, (0, 0, 1.0))); y = np.cross(x, n)
    p.d.add("seat", ell(b - n * 6 * u, (R * 1.12 * u, 30 * u, R * 1.12 * u), rot=(0, 0, math.degrees(a))), c["white"], "body")
    p.d.add("speaker", lathe(b, n, [(r * u, h * u) for r, h in ((0, 0), (R, 0), (R + 3, 20), (R + 1, 29), (R - 3, 33), (R - 17, 33.5), (R - 20, 28), (0, 28))], seg=48), c["rim"], "body", fuse=False, surface=surf)
    p.d.add("disc", lathe(b, n, [(r * u, h * u) for r, h in ((0, 20), (R - 20, 20), (R - 20, 31), (R - 25, 34), (0, 36))], seg=40), c["disc"], "body", fuse=False, surface="metal" if surf == "metal" else "plastic")
    for i in range(12):                                                  # the dark scallops round its rim
        t = math.radians(30 * i + 15); q = b + (x * math.cos(t) + y * math.sin(t)) * (R - 9) * u + n * 33.5 * u
        V, G = ell((0, 0, 0), (1, 1, 1), sub=2); V = np.asarray(V)
        p.d.add(f"rimspot{i}", outward((q + (V[:, :1] * x * 9.5 + V[:, 1:2] * y * 9.5 + V[:, 2:] * n * 2.6) * u, G)), c["rimdk"], "body", fuse=False, surface=surf)
    p.d.add("ring", lathe(b, n, [(r * u, h * u) for r, h in ((R - 24, 20), (R - 16, 20), (R - 16, 37), (R - 20, 39), (R - 24, 37))] + [((R - 24) * u, 20 * u)], seg=40), c["rimdk"], "body", fuse=False, surface=surf)
    for i, h in enumerate((4, 12, 20, 31, 24, 14, 5)):
        q = b + x * (i - 3) * 10.5 * u + n * 36 * u; e = 4.0 * u
        p.d.add(f"wave{i}", tube([q - y * h * u, q, q + y * h * u], [e * 0.7, e, e * 0.7], seg=8, per=3), c["wave"], "body", fuse=False, surface="plastic")


# ==== the head =================================================================================================================
CREST = (([(600, 262), (546, 220), (478, 196), (420, 168), (391, 124)], (24, 42, 42, 27, 2)), ([(600, 232), (556, 200), (500, 172), (468, 155), (451, 133)], (14, 25, 21, 11, 2)), ([(560, 270), (520, 252), (454, 240), (398, 222), (360, 190)], (22, 40, 36, 20, 2)),
         ([(540, 292), (500, 290), (456, 288), (424, 280), (398, 262)], (18, 32, 26, 13, 2)))
CAP = [(700, 300), (642, 294), (622, 270), (600, 254), (574, 247), (552, 246), (556, 262), (520, 264), (470, 270), (440, 330), (380, 340), (380, 60), (720, 60)]
CHEEK = [(640, 316), (618, 300), (596, 312), (560, 302), (530, 298), (500, 300), (504, 336), (520, 354), (545, 362), (572, 356), (596, 340), (622, 334)]
LINE = [(660, 306), (626, 292), (606, 272), (580, 268), (552, 276), (500, 282), (500, 296), (556, 298), (600, 316), (636, 322)]
# the edge of the white of its throat and breast, down the picture: the black stripe from the bill runs along it to a hook
EDGE = ((318, 664), (332, 648), (344, 624), (360, 602), (378, 586), (392, 578), (404, 584), (426, 602), (444, 612), (460, 620), (464, 588), (472, 574), (520, 572), (580, 552), (640, 500), (700, 440))
PATCH = [(528, 350), (556, 366), (550, 386), (548, 402), (562, 414), (540, 412), (528, 396), (532, 376)]


def skull(p, c):
    S = Skull(p, 585, 275, 34)
    S.add("skull", ell((0, 6, 4), (69, 98, 88)), c["white"]); S.add("brows", ell((0, -46, -6), (56, 52, 56)), c["white"])
    S.add("muzzle", ell((0, -76, -26), (38, 34, 42)), c["white"])
    return S


def crest(p, S, c, C_=CREST, top=((360, 110), (440, 138), (560, 156)), voxel=5.0):
    """The cap's flames, streaming back off the crown: run into one skin, their points laid on whole; top: the picture's line
    along their upper edge, where they catch the light."""
    X = (1.0, 0, 0); T = [m.tress([S.own(*q) for q in L], R, X, 0.72, seg=12) for L, R in C_]
    V, G = m.melt(p.k, [S.H.put(t[0]) for t in T], voxel * p.u, 3); V, G = m.join([(V, G)] + [S.H.put(t[0]) for t in T])
    q, px, py = S.seen(V); px = S.cx - q[:, 1] * S.s
    t = np.clip((py - np.interp(px, *zip(*top))) / 130, 0, 1)
    D = m.ramp(t, [(0, c["redlt"]), (0.22, "#F4601F"), (0.42, c["red"]), (0.72, "#D83A16"), (1, c["reddk"])])
    m.tint(p.k, "crest", (V, G), D, "head")
    if c.get("bare"):
        return
    lick = m.tress([(0, -62, 58), (0, -46, 81), (0, -24, 94), (0, 0, 102)], (8, 11, 8, 1.2), X, 0.8, seg=10)
    p.k.add("cowlick", S.H.put(lick[0]), "#F4601F", "head", fuse=False)


def bill(S, c, stations, colours, bone="head", seg=22, wide=0.74, name="bill"):
    """A long straight bill in one piece, ridged above: stations (back, up, half height) along it, colours one (upper, lower)
    for each stretch between two, crisp at their borders."""
    A = np.linspace(0, math.tau, seg, endpoint=False); V, D = [], []
    for i in range(len(stations) - 1):
        for (y, z, r) in stations[i:i + 2]:
            for a in A:
                s, k = math.sin(a), math.cos(a); V.append((s * r * wide * (1 - 0.22 * max(k, 0) ** 2), y, z + k * r)); D.append(srgb(colours[i][0 if k > -0.12 else 1]))
    m_ = len(V) // seg; G = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m_ - 1) for j in range(seg)]
    G += [list(range(seg))[::-1], [(m_ - 1) * seg + j for j in range(seg)]]
    m.tint(S.k, name, S.H.put(outward((np.array(V), G))), np.array(D), bone, surface="shell")


def beak(p, S, c):
    y = lambda px: (S.cx - px) / S.s
    B, L, D = c["billlt"], c["bill"], c["billdk"]; b = (c["band"], "#2A2723")
    st = [(y(640), -24, 34), (y(662), -25, 40.5), (y(690), -26, 39), (y(718), -26, 34.5), (y(735), -26, 31), (y(757), -25.5, 26), (y(774), -25, 22), (y(806), -23.5, 14), (y(832), -22, 7), (y(851), -21, 0.8)]
    bill(S, c, st, [(L, D), (L, D), (B, D), b, (B, D), b, (B, D), (L, D), (L, D)])
    for s in (1, -1):                                                   # the line of the mouth and a slit for its breath
        S.add(f"gape{s}", outward(tube([(s * 0.76 * r * 0.99, a, z - 0.12 * r) for a, z, r in ((y(630), -24, 40), (y(662), -25, 40.5), (y(700), -26, 37.5), (y(757), -25.5, 26), (y(832), -22, 7))], [2.6, 2.6, 2.2, 1.8, 0.8], seg=6, per=3)), "#2E2A28", fuse=False, surface="shell")
        S.add(f"slit{s}", outward(tube([(s * 27, y(652), -8), (s * 25.5, y(670), -9), (s * 24, y(684), -10)], [2.4, 3.4, 1.0], seg=6, per=3)), "#4A423C", fuse=False, surface="shell")


def phones(p, S, c):
    """Headphones: a padded band from ear to ear over the cap, and a round cup on each."""
    a = np.radians(np.linspace(-92, 92, 13)); w = c["phonesurf"]
    P = [(math.sin(t) * 65, 40 + 30 * (1 - math.cos(t)), -14 + 104 * math.cos(t)) for t in a]
    S.add("band", outward(tube(P, [11.5] * 13, seg=12, per=3)), c["phone"], fuse=False, surface=w)
    S.add("bandpad", outward(tube([(x * 0.955, y - 7, z - 4) for x, y, z in P[2:-2]], [10] * 9, seg=10, per=3)), c["phonein"], fuse=False, surface=w)
    for s in (1, -1):
        o = np.array([48 * s, 69, -27]); d = (s, 0, 0)
        S.add(f"cup{s}", outward(lathe(o, d, [(0, 0), (37, 0), (41, 7), (41, 17), (35, 25), (28, 26), (26, 22), (0, 22)], seg=36)), c["phone"], fuse=False, surface=w)
        S.add(f"cupring{s}", outward(lathe(o, d, [(0, 20), (28.5, 20), (28.5, 28), (24, 31), (18, 30), (18, 24), (0, 24)], seg=32)), c["phonelt"], fuse=False, surface="metal")
        S.add(f"cupeye{s}", outward(lathe(o, d, [(0, 20), (17, 20), (17, 29), (12, 32), (0, 33)], seg=28)), c["phonein"], fuse=False, surface=w)
        S.add(f"stem{s}", outward(tube([o + (s * 21, 0, 22), o + (s * 21, -4, 40), o + (s * 17, -8, 54)], [8, 6.5, 5], seg=8, per=3)), c["phonelt"], fuse=False, surface="metal")


SPOTS = ((484, 700, 10, 1.1), (506, 724, 9, 0.9), (534, 712, 8, 0.8), (528, 738, 9, 0.8), (560, 692, 6, 0.9), (470, 734, 9, 1.0), (460, 700, 8, 1.2))
BANDS = ((596, 618, 70), (606, 612, 98))


def skin(p, S, c, own=None):
    """The fused body's colours, drawn on the picture (both sides as the near one is seen)."""
    def f(P, D):
        x, pm, py = p.seen(P); pn = pm - np.abs(x) * p.c; q, hx, hy = S.seen(P)
        hd = (np.linalg.norm(q / (90, 130, 100), axis=1) < 1.0) & (py < 372); e = 4.5
        D = np.tile(srgb(c["white"]), (len(P), 1)); body = ~hd
        # the body: white in front, black behind the wing's edge, grey on its thighs and under it
        near = np.where(hd, hx, pn); low = np.where(hd, hy, py)
        D = mix(D, c["grey"], body * inside(628 + 22 * tri(pn / 26) - 0.3 * (pn - 560) - py, 5))
        for a, b, r, l in SPOTS:
            D = mix(D, c["black"], body * inside(np.hypot((pn - a) / r, (py - b) / (r * l)) - 1, 0.22))
        for a, b, r in BANDS:                                            # curved bars on its flank
            t = np.arctan2(py - b, pn - a); D = mix(D, c["black"], body * inside(np.abs(np.hypot(pn - a, py - b) - r) - 6.5 * np.cos(np.clip((t - 2.3) / 0.75, -1.57, 1.57)), 3))
        D = mix(D, c["greydk"], body * smoothstep(690, 720, py) * inside(pn - 470, 20) * 0.7)
        D = mix(D, "#B9B4C2", body * np.exp(-(((pm - 646) / 26) ** 2 + ((py - 384) / 30) ** 2)) * (np.abs(x) < 60) * 0.75)       # the bill's shade on the throat
        if own:
            D = own(D, x, pm, pn, py, body)
        edge = np.interp(low, *zip(*EDGE)); D = mix(D, c["black"], (low > 318) * inside(near - edge, e) * inside(py - 700, 10))
        D = mix(D, c["grey"], inside(within(near, low, PATCH), e) * inside(q[:, 1] - 34, 10))
        # the head
        D = mix(D, c["grey"], hd * inside(hy - 304, e))
        D = mix(D, c["black"], hd * inside(within(hx, hy, LINE), e)); D = mix(D, c["white"], hd * inside(within(hx, hy, CHEEK), e))
        D = mix(D, c["black"], hd * inside(52 - q[:, 1], e))
        return mix(D, c["red"], hd * inside(within(hx, hy, c.get("cap", CAP)), e))
    return f


def eyes(p, S, c, half=(23, 23), outline=None, at=(588, 291, 60), way=(0.93, -0.36, 0.02), eye=None):
    k, H = p.k, S.H; E = av.eye_places(k, H, S.own(*at), way); h = (half[0] * H.s, half[1] * H.s)
    eye = eye or av.round_eye([(0, c["iris"][0]), (0.5, c["iris"][1]), (1, c["iris"][2])], c["ink"], c["ink"], at=(-0.08, 0.0), size=0.5, glint=((-0.3, 0.36, 0.25), (0.28, -0.4, 0.12)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, h, outline or C.OVAL, eye, c["lid"], c["ink"], rimwide=1.16, shut=1.0, line=0.18, rings=24, segs=72))


U = 0.0007                                                              # the picture's pixels on the model


def ciocbit(src, out_path):
    c = LOOK; k = Kit(src, coat="fur"); p = C.Picture(k, U, 530, 893, 21.5)
    trunk(p, c); S = skull(p, c); speaker(p, c)
    F = Fur(k, 0.0045, 4, seed=66)
    falls(p, F, c); wing(p, c); tail(p, c); legs(p, c)
    crest(p, S, c); beak(p, S, c); phones(p, S, c)
    m.build(k, skin(p, S, c), voxel=0.0036, smooth=4, band=0.004, wband=0.025)
    eyes(p, S, c)
    k.export(out_path)


if __name__ == "__main__":
    ciocbit(*args())
