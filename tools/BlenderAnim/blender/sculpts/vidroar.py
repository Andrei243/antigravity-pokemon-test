# Vidroar (Carpathia No. 10148) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/vidroar.py -- <the export's Vidroar.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10148-Vidroar.jpg) and its brief (CP-dex-3b-river-and-caves-more.md,
# 148): the grown otter as a wrestler of the rapids, in his guard: a neck that runs into great sloped shoulders, thick arms
# with both fists up, a cream front from the lips over breast and paunch, thighs like barrels, bent, on broad clawed feet
# set wide, the far one ahead; black eyes cut by a scowl, two fangs; blue fins for ears, and a tail as thick as a thigh
# that sweeps round and up into a fish's fin.
#
# Head, ears, fin and whiskers are Vidrut's (sibling("vidrut")).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

vi = sibling("vidrut")
nv, ly, lu, ie, mu, Pic = vi.nv, vi.ly, vi.lu, vi.ie, vi.mu, vi.Pic
Fur, Frame, loft, lick, mix, tint, build, tuft = nv.Fur, nv.Frame, nv.loft, nv.lick, nv.mix, nv.tint, nv.build, nv.tuft

COAT, COATD, LINE, GLOSS, CREAM, CREAMD, CREAML = vi.COAT, "#4A3831", "#33241F", "#8C786F", "#EFE7C6", "#C9B696", "#A8926F"
FIN, FINL, FIND, CLAW, INK = "#7597B4", "#9DBBD2", "#51718C", "#7C9DB8", "#1A1210"

# Skeleton: body (0, 0, 0.5), arms (+-0.2, -0.02, 0.66), head (0, -0.03, 0.74), legs (+-0.11, 0, 0.32), tail (0, 0.14, 0.32).
VOXEL, SMOOTH, ARM = 0.0086, 3, 0.55
PX = Pic(0.00121, 430, 893, yaw=-2)
m_ = lambda x: 1024 - x                                                                    # the picture faces right: its pixels turned round
at = lambda x, y, o: PX.mid_(m_(x), y, o)


def add_body(k):
    rows = [(at(596, 768, 0), 0.115, 0.105, 0.12), (at(602, 715, 0), 0.16, 0.146, 0.145), (at(612, 650, 0), 0.168, 0.152, 0.135), (at(618, 585, 0), 0.158, 0.136, 0.128), (at(622, 520, 0), 0.158, 0.118, 0.13),
            (at(626, 455, 0), 0.18, 0.125, 0.14), (at(628, 395, 0), 0.178, 0.12, 0.14), (at(634, 340, 0), 0.135, 0.105, 0.13), (at(648, 290, 0), 0.105, 0.1, 0.115)]
    nv.body(k, "trunk", PX, rows, COAT, sq=2.15, seg=34)
    k.add("neck", loft([(at(636, 335, 0), 0.15, 0.108, 0.135), (at(652, 280, 0), 0.128, 0.105, 0.13), (at(668, 225, 0), 0.122, 0.105, 0.12)], tuple(PX.rear), side=tuple(PX.side)), COAT, "head")
    for s, side in ((1, "R"), (-1, "L")):                                                  # the slope from the skull to the shoulder
        k.add(f"slope{side}", tube([at(x, y, 0) + PX.side * o * s + PX.rear * 0.03 for x, y, o in ((664, 212, 0.05), (640, 268, 0.085), (628, 318, 0.13), (624, 362, 0.175))], [0.085, 0.084, 0.08, 0.066], seg=22), COAT, "body")
    # breast: two broad plates
    c = at(626, 425, 0); k.add("pec", ell(np.array([0.07, c[1] - 0.088, c[2]]), (0.105, 0.05, 0.075), rot=(-10, 0, 8)), COAT, "body", mirror=True)
    # arms: one swelling form each, shoulder to wrist, then the fist
    for s, side, P in ((1, "R", [(512, 318, 0.155), (466, 372, 0.212), (412, 455, 0.25), (398, 520, 0.265), (446, 524, 0.25), (510, 500, 0.215), (560, 470, 0.18)]),
                       (-1, "L", [(728, 330, -0.155), (764, 380, -0.208), (812, 462, -0.248), (846, 520, -0.268), (868, 520, -0.266), (884, 480, -0.255), (888, 446, -0.248)])):
        Q = [at(*p) for p in P]; fw = tuple(PX.fore)
        k.add(f"upper{side}", tube(Q[:4], [0.092, 0.105, 0.084, 0.068], seg=24, per=8), COAT, f"arm{side}")
        k.add(f"lower{side}", tube(Q[3:], [0.066, 0.079, 0.07, 0.049], seg=24, per=8), COAT, f"arm{side}")
        f = unit(*(Q[-1] - Q[-2])); f = unit(*(f + (0, 0, 0.35)))
        ie.fist(k, side, Q[-1] + f * 0.055, f, PX.way(-0.75 * s, 0.4, 0.15), 0.074, COAT, LINE, f"arm{side}", thumb=-s)

    # legs: thighs like barrels, bent; broad feet with claws, the far one ahead
    for s, side, T, a in ((1, "R", [(530, 690, 0.09), (462, 700, 0.17), (425, 752, 0.208), (412, 815, 0.215), (398, 862, 0.225)], (0.232, 0.05, 6)), (-1, "L", [(676, 690, -0.09), (738, 700, -0.16), (764, 752, -0.196), (750, 806, -0.2), (764, 846, -0.206)], (-0.215, -0.155, -8))):
        Q = [at(*p) for p in T]; k.add(f"leg{side}", loft([(Q[0], 0.105, 0.115, 0.12), (Q[1], 0.108, 0.125, 0.125), (Q[2], 0.093, 0.103, 0.1), (Q[3], 0.068, 0.07, 0.074), (np.array([Q[4][0], Q[4][1], 0.055]), 0.062, 0.06, 0.06)], tuple(PX.rear), side=tuple(PX.side), seg=26), COAT, f"leg{side}")
        foot(k, side, np.array([a[0], a[1] - 0.03, 0]), a[2])
    # the tail
    P, R = tail(); k.add("tail", tube(P, R, seg=26, per=9), COAT, "tail")


def tail():
    L = [(455, 712, 0.11, 88), (380, 752, 0.17, 84), (290, 778, 0.2, 80), (196, 768, 0.2, 76), (128, 700, 0.19, 62), (118, 612, 0.17, 47), (148, 530, 0.155, 30), (184, 462, 0.145, 10)]
    return [PX.flat(m_(x), y, a) for x, y, a, _ in L], [r * PX.u for *_, r in L]


def foot(k, side, c, yaw, w=0.155, l=0.185, h=0.09):
    """An otter's broad foot: a deep instep, three great toes in an arch with a blunt blue claw to each."""
    a = math.radians(yaw); fw, sd, up = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0]), np.array([0, 0, 1.0])
    k.add(f"instep{side}", loft([(c - fw * l * 0.32 + up * h * 0.42, w * 0.36, h * 0.42, h * 0.5), (c + fw * l * 0.05 + up * h * 0.48, w * 0.44, h * 0.48, h * 0.56), (c + fw * l * 0.32 + up * h * 0.4, w * 0.47, h * 0.4, h * 0.4)], (0, 0, 1), side=tuple(sd)), COAT, f"leg{side}")
    for i, t in enumerate((-0.35, 0.0, 0.35)):
        q = c + sd * t * w + fw * l * (0.47 - 0.7 * t * t) + up * h * 0.4
        k.add(f"toe{side}{i}", ell(q, (w * 0.185, l * 0.21, h * 0.42), rot=(0, 0, yaw - 26 * t)), COAT, f"leg{side}")
        d = unit(*(fw + sd * t * 0.8)); b = q + d * l * 0.17 - up * h * 0.02
        k.add(f"claw{side}{i}", outward(ell(b, (1, 1, 1), sub=3, deform=lambda V: V @ np.stack([np.cross(d, up) * w * 0.075, d * l * 0.1, up * h * 0.2 + d * 0.002]))), CLAW, f"leg{side}", fuse=False, surface="shell")
    for i, t in enumerate((-0.175, 0.175)):
        P = [c + sd * t * w * 1.0 + fw * l * e + up * h * z for e, z in ((0.3, 0.86), (0.46, 0.74), (0.56, 0.5), (0.57, 0.28))]
        k.add(f"crease{side}{i}", tube(P, [w * 0.01, w * 0.026, w * 0.026, w * 0.014], seg=6, per=4), LINE, f"leg{side}", fuse=False)


def head_frame(k):
    return Frame(k, at(692, 212, 0.0) + PX.fore * 0.0, 0.157, yaw=-7, pitch=4, roll=-2)


def add_fins(k, F):
    for s in (1, -1):
        vi.ear_fin(k, F, s, "head", (0.7, 0.16, 0.56), (1.12, 0.1, 1.14), (1.24, 0.02, 0.2), (0.68, 0.0, 0.5), (COAT, FIN, FINL, FIND), n=(0.45, -1, 0.1), horn=0.2)
    E = [(160, 562), (138, 540), (118, 500), (92, 430), (78, 378), (92, 348), (140, 343), (186, 360), (222, 398), (252, 420), (288, 424), (306, 452), (298, 500), (252, 532), (208, 552), (178, 562)]
    edge = spline([PX.flat(m_(x), y, 0.15 + 0.05 * math.sin((x - 80) / 50)) for x, y in E], per=5); veins = np.array([0.16, 0.3, 0.42, 0.56, 0.7, 0.84])
    def look(u, v):
        C = np.tile(srgb(FIN), (len(u), 1)); C = mix(C, FINL, smoothstep(0.8, 0.97, v)); C = mix(C, FIND, smoothstep(0.013, 0.006, np.abs(u[:, None] - veins[None]).min(1)) * smoothstep(0.2, 0.3, v) * smoothstep(0.9, 0.8, v)); return mix(C, FIND, smoothstep(0.4, 0.1, v) * 0.6)
    vi.fan(k, "fin", PX.flat(m_(172), 500, 0.145), edge, -Pic.A, look, "tail", 0.045, bulge=0.02, m=13)


def marks(k, F, tree):
    z0 = lambda y: (893 - y) * PX.u
    L = [(at(612, y, 0)[1], z0(y)) for y in (768, 715, 650, 585, 520, 455, 395, 340, 290)]
    def front(P):
        z = P[:, 2]; w = np.interp(z, [0.17, 0.2, 0.26, 0.34, 0.42, 0.48, 0.55, 0.62, 0.68, 0.74, 0.8], [0.05, 0.108, 0.146, 0.154, 0.142, 0.126, 0.14, 0.142, 0.112, 0.095, 0.105])
        y0 = np.interp(z, [l[1] for l in L[::1]], [l[0] for l in L]); return smoothstep(0.006, -0.006, np.abs(P[:, 0]) - w) * smoothstep(0.0, -0.02, P[:, 1] - y0 + 0.012 + 0.05 * smoothstep(0.7, 0.76, z)) * smoothstep(0.158, 0.17, z)
    k.paint(front, CREAM, on=("trunk", "neck", "pec"))
    for n, pts, r in (("breast", [(668, 396), (672, 430), (668, 470), (664, 492)], 0.0042), ("peca", [(664, 494), (636, 506), (604, 505)], 0.005), ("pecb", [(666, 494), (694, 506), (722, 498), (738, 476)], 0.005), ("throat", [(606, 368), (636, 385), (666, 404), (698, 388), (726, 362)], 0.0045), ("paunch", [(640, 616), (636, 646), (646, 680), (626, 694), (600, 690)], 0.0045)):
        nv.drawn(k, tree, PX, n, [(m_(x), y) for x, y in pts], [r * 0.3, r, r, r * 0.3], CREAMD, "body")
    swing = lambda V: {"armR": np.full(len(V), ARM), "body": np.full(len(V), 1 - ARM)}
    for n, pts in (("deltoid", [(392, 408), (446, 414), (506, 406), (532, 376), (536, 334)]), ("biceps", [(394, 468), (432, 446), (500, 440)])):
        nv.drawn(k, tree, PX, n, [(m_(x), y) for x, y in pts], [0.001, 0.0045, 0.0045, 0.001], LINE, "armR", share=swing)
    vi.gloss(k, tree, [(m_(430), 318, 26, 7, -28, PX), (m_(392), 690, 32, 7, -74, PX), (m_(690), 128, 34, 7, 0, PX), (m_(250), 712, 30, 6, 6, PX)])


def skin(F):
    def colour(P, C):
        q = F.back(P)
        C = mix(C, COATD, 0.35 * smoothstep(0.2, 0.0, P[:, 2]) * smoothstep(0.02, 0.1, np.linalg.norm(C - srgb(CREAM), axis=1)))
        return mix(C, CREAM, vi.cheeks(q, top=((0, 0.24), (0.14, 0.23), (0.28, 0.06), (0.45, -0.08), (0.7, -0.1), (0.95, 0.02), (1.08, -0.1))))
    return colour


EYE = [(-1.0, -0.35), (-0.95, 0.05), (-0.3, 0.42), (0.5, 0.86), (0.95, 0.72), (1.02, 0.1), (0.75, -0.6), (0.15, -0.92), (-0.55, -0.85)]


def glare(u, v):
    c = np.tile(srgb("#0D0908"), (len(u), 1)); c[np.hypot((u + 0.12) / 0.27, (v - 0.08) / 0.29) < 1] = (0.97, 0.97, 0.97)
    c[np.hypot((u - 0.15) / 0.5, (v + 0.62) / 0.2) < 1] = srgb("#4A342A"); return c


def add_face(k, F, tree):
    ie.mouth(F, tree, INK, r=0.03, split=0.1, line=((0.0, -0.42), (0.14, -0.52), (0.36, -0.5), (0.58, -0.34)))
    vi.whiskers(F, tree, [(0.52, -0.2, (1, -0.25, 0.16), 0.62), (0.56, -0.3, (1, -0.2, -0.1), 0.7), (0.52, -0.4, (0.9, -0.2, -0.45), 0.6)], r=0.024)
    for s in (1, -1):
        p = F.back(ie.cast(tree, F, 0.36 * s, -0.5)[None])[0]; F.add(f"fang{s}", lu.spike(p + (0, 0.02, 0.03), (0.03 * s, -0.12, -1), 0.2, 0.075, 0.06), "#F7F3E8", fuse=False, surface="shell")
        # the scowl: a ridge that comes down over the eye to the nose
        P = [F.back(ie.cast(tree, F, x * s, z)[None])[0] for x, z in ((0.16, 0.24), (0.3, 0.36), (0.52, 0.52), (0.76, 0.56))]
        F.add(f"brow{s}", tube([p + (0, 0.01, 0) for p in P], [0.05, 0.075, 0.085, 0.045], seg=10, per=5), LINE, fuse=False)


def hold(P, W, bi):
    """Part of each arm's swing goes to the body, or the fists would cross the face."""
    W = W.copy(); b = bi["body"]
    for s in "RL":
        a = bi[f"arm{s}"]; W[:, b] += W[:, a] * (1 - ARM); W[:, a] *= ARM
    return W


def vidroar(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k); vi.otter(F, long=1.02)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    add_fins(k, F); add_face(k, F, tree); marks(k, F, tree)
    for p in k.parts:                                                                      # the fists' creases swing as the fists do
        if p["name"].startswith("knuckle"):
            s = p["bone"]; p["share"] = lambda V, s=s: {s: np.full(len(V), ARM), "body": np.full(len(V), 1 - ARM)}
    k.weigh = hold
    build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.045)
    lu.eyes(k, F, (0.44, -0.84, 0.22), (0.4, -0.9, 0.08), (0.2, 0.21), EYE, glare, COAT, INK, rim=GLOSS, rimwide=1.18, line=0.2, lift=0.006)
    k.export(out)


if __name__ == "__main__":
    vidroar(*args())
