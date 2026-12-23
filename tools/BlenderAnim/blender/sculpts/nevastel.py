# Nevastel (Carpathia No. 10051) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/nevastel.py -- <the export's Nevastel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10051-Nevastel.jpg) and its brief (CP-dex-1b-plateau-more.md, 51): a
# young weasel up on its hind legs to look: one long supple S from round haunches through a drawn-in waist and a breast
# pushed forward to a neck as thick as the head it carries; a small neat head with round ears, a tuft on the crown and
# bright black eyes; white from the lips down the breast and belly, its edge ragged; short arms folded, the dark paws let
# fall before the belly; a tail that dips, turns up and ends in a dark brush.
#
# weasel() draws both weasels in this one's measures; nevastuica.py takes it through sibling("nevastel") with its own arm
# and dress and makes it as large as its skeleton at the end. Pic (a picture's own pixels laid over the skeleton, for a
# body turned a little aside) is here too; the otters and the beavers of this lot use it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

ly = sibling("lynkit")
lu, ie, mu = ly.lu, ly.ie, ly.mu
Fur, Frame, loft, lick, mix, tint, build, tuft = ly.Fur, ly.Frame, ly.loft, ly.lick, ly.mix, ly.tint, ly.build, ly.tuft

COAT, SHADE, PAW, PAWD, BRUSH, BRUSHD = "#B4592B", "#92411F", "#6E3826", "#4A2218", "#5A3121", "#3E1F16"
BIB, BIBD, EARIN, NOSE, INK = "#F3EEE2", "#D8C6B4", "#8A5040", "#5E3022", "#20100A"


# ==== a picture's own pixels =====================================================================================================
class Pic:
    """
    A picture that faces left laid over the skeleton as the game's front camera sees it. u: a pixel's size; mid, floor: the
    pixel over the model's middle and the one on the ground under it; yaw: how far the body is turned aside (toward -X
    below nought). flat(px, py, away): the place seen there, so far from the camera's own plane through the middle;
    mid_(px, py, x): the place seen there that lies x out from the middle plane of the turned body.
    """
    R, A = np.array([math.cos(math.radians(31.5)), math.sin(math.radians(31.5)), 0]), np.array([-math.sin(math.radians(31.5)), math.cos(math.radians(31.5)), 0])

    def __init__(self, u, mid, floor, yaw=0.0):
        a = math.radians(yaw); self.u, self.mid, self.floor, self.yaw = u, mid, floor, yaw
        self.side, self.rear = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); self.fore = -self.rear
        self.T = ie.Turn(yaw)

    def flat(self, px, py, away=0.0):
        p = self.R * (px - self.mid) * self.u + self.A * away; p[2] = ((self.floor - py) * self.u - 0.1736 * away) / 0.9848
        return p

    def mid_(self, px, py, x=0.0):
        s = (px - self.mid) * self.u; y = (s - x * (self.side @ self.R)) / (self.rear @ self.R); p = self.side * x + self.rear * y
        p[2] = ((self.floor - py) * self.u - 0.1736 * (p @ self.A)) / 0.9848
        return p

    def ahead(self, px, py, y):
        """The place seen there that lies y behind the body's own middle (below nought: before it)."""
        x = ((px - self.mid) * self.u - y * (self.rear @ self.R)) / (self.side @ self.R); p = self.side * x + self.rear * y
        p[2] = ((self.floor - py) * self.u - 0.1736 * (p @ self.A)) / 0.9848
        return p

    def seen(self, P):
        """The pixels at which places are seen."""
        return P @ self.R / self.u + self.mid, self.floor - (P[:, 2] * 0.9848 + 0.1736 * (P @ self.A)) / self.u

    def own(self, P):
        """Places in the body's own frame, facing front."""
        return self.T.back(P)

    def way(self, x, y, z):
        return self.T.way(x, y, z)


def body(k, name, pic, rows, colour, bone="body", sq=2.0, seg=28, per=6):
    """An upright form through rows of (place, half width, how far ahead, how far behind) of a body turned aside."""
    k.add(name, loft(rows, tuple(pic.rear), side=tuple(pic.side), sq=sq, seg=seg, per=per), colour, bone)


def toes(k, tag, c, f, up, r, colour, bone, n=4, spread=0.62, long=1.0, line=None, bend=0.6, fat=1.0):
    """A small paw off the ground about c: f the way it runs on from the wrist, its toes bent away from up."""
    c, f = np.array(c, float), unit(*f); up = np.array(up, float); up = unit(*(up - f * (up @ f))); w = np.cross(f, up); X = np.linspace(-spread, spread, n)
    k.add(f"palm{tag}", ell(c, (r * 0.92,) * 3, deform=lambda V: V @ np.stack([f * 1.0, up * 0.72, w * 1.02])), colour, bone)
    for i, x in enumerate(X):
        q = long * (1 - 0.16 * abs(x)); P = [c + w * r * x * 0.95 + f * r * 0.3, c + w * r * x * 1.05 + f * r * 1.0 * q + up * r * 0.06, c + w * r * x * 1.0 + f * r * 1.5 * q - up * r * bend]
        k.add(f"toe{tag}{i}", tube(P, [r * 0.31 * fat, r * 0.33 * fat, r * 0.27 * fat], seg=12, per=4), colour, bone)
        if line and i < n - 1:
            y = (x + X[i + 1]) / 2; P = [c + w * r * y + f * r * 0.62 + up * r * 0.5, c + w * r * y * 1.04 + f * r * 1.1 * q + up * r * 0.34, c + w * r * y + f * r * 1.62 * q - up * r * bend * 0.6]
            k.add(f"crease{tag}{i}", tube(P, [r * 0.03, r * 0.075, r * 0.05], seg=6, per=4), line, bone, fuse=False)


def drawn(k, tree, pic, name, pts, r, colour, bone, lift=0.0, share=None, per=6, surface=None, behind=False):
    """A line drawn on the skin where the picture has it: pts are pixels, r its half thickness along it."""
    d = Pic.A * 0.9848 - np.array([0, 0, 0.1736]); d = -d if behind else d; Q = spline([(x, 0, y) for x, y in pts], per=per); L = []
    for x, _, y in Q:
        o = pic.flat(x, y); h = tree.ray_cast(Vector(o - d * 2), Vector(d))
        if h[0] is not None:
            L.append(np.array(h[0]) - d * lift)
    if len(L) < 3:
        print("NV: a line missed", name); return
    keep = [L[0]]
    for q in L[1:]:
        if np.linalg.norm(q - keep[-1]) > 1e-4:
            keep.append(q)
    R = np.interp(np.linspace(0, 1, len(keep)), np.linspace(0, 1, len(r)), r); k.add(name, tube(keep, R, seg=6, per=1), colour, bone, fuse=False, surface=surface)
    if share:
        k.parts[-1]["share"] = share


# ==== the weasels ================================================================================================================
# Skeleton (Nevastel's; Nevastuica's is the same 1.45 times as large): body (0, 0, 0.22), head (0, -0.04, 0.42), ears (+-0.037,
# -0.05, 0.505), arms (+-0.035, -0.05, 0.33), legs (+-0.035, 0, 0.09), tail (0, 0.05, 0.1).
VOXEL, SMOOTH = 0.0042, 3
PX = Pic(0.00065, 430, 897, yaw=-12)
m_ = lambda x: 1024 - x                                                                    # the picture faces right: its pixels turned round
SPINE = [(556, 838, 60, 0.052), (552, 800, 92, 0.063), (556, 740, 104, 0.066), (572, 670, 100, 0.061), (598, 600, 90, 0.054), (622, 540, 83, 0.05), (640, 480, 83, 0.052), (642, 425, 80, 0.05), (628, 365, 72, 0.045), (612, 310, 68, 0.042), (606, 262, 66, 0.041)]
TAILP = [(478, 800, 0.03, 30), (430, 822, 0.045, 27), (372, 826, 0.05, 27), (312, 800, 0.05, 29), (276, 744, 0.045, 32), (278, 680, 0.04, 34), (302, 622, 0.035, 38), (306, 566, 0.03, 44), (262, 532, 0.028, 41), (212, 545, 0.026, 27), (168, 574, 0.026, 7)]


def tail_line():
    return [PX.flat(m_(x), y, a) for x, y, a, _ in TAILP], [r * PX.u for *_, r in TAILP]


def add_body(k, bride):
    rows = []
    for x, y, h, w in SPINE:
        d = h * PX.u; rows.append((PX.mid_(m_(x), y), w, d, d))
    body(k, "trunk", PX, rows, COAT, seg=30)
    k.add("neck", loft([(PX.mid_(m_(610), 300), 0.042, 0.043, 0.044), (PX.mid_(m_(606), 255), 0.043, 0.043, 0.044), (PX.mid_(m_(612), 215), 0.044, 0.044, 0.046)], tuple(PX.rear), side=tuple(PX.side)), COAT, "head")
    at = lambda x, y, o: PX.mid_(m_(x), y, o)
    # arms: a round shoulder, the elbow at the flank, the forearm level, the paw let fall
    for s, side, up in ((1, "R", False), (-1, "L", bride)):
        if up:
            continue
        q = 0.052 * s; A = [at(628, 425, 0.04 * s) if s > 0 else at(650, 428, 0.04 * s), at(612, 470, q) if s > 0 else at(640, 470, q), at(612, 502, 0.056 * s) if s > 0 else at(650, 505, 0.056 * s), at(652, 508, 0.05 * s) if s > 0 else at(700, 500, 0.05 * s), at(692, 526, 0.036 * s) if s > 0 else at(735, 512, 0.04 * s)]
        k.add(f"arm{side}", tube(A, [0.029, 0.029, 0.0265, 0.0215, 0.0185], seg=18), COAT, f"arm{side}")
        f = PX.way(-0.05 * s, -0.12, -1); toes(k, f"a{side}", A[-1] + f * 0.017 + PX.fore * 0.004, f, PX.fore, 0.0185, PAW, f"arm{side}", line=PAWD, bend=0.45)
        tuft(k, f"elbow{side}", A[2] + (0, 0, -0.018), PX.way(0.1 * s, 0.75, -1), 0.026, 0.013, COAT, f"arm{side}", PX.way(0, 1, 0), f=0.7)
    # haunches: great ovals that swallow the thigh, a dark ankle, the long foot flat; the near one ahead and out
    for s, side, x, y, dy in ((1, "R", 516, 770, 0.0), (-1, "L", 636, 772, 0.0)):
        c = at(x, y, 0.047 * s); k.add(f"haunch{side}", ell(c, (0.041, 0.054, 0.066), rot=(-10, 0, PX.yaw + 4 * s)), COAT, f"leg{side}")
        a = at(528, 862, 0.058 * s) if s > 0 else at(628, 832, -0.058); a[2] = 0.036
        k.add(f"shin{side}", tube([c + (0, 0, -0.03), (c + a) / 2 + PX.fore * 0.006 + (0, 0, -0.012), a, a * (1, 1, 0) + (0, 0, 0.018)], [0.034, 0.029, 0.0205, 0.0185], seg=18), COAT, f"leg{side}")
        g = PX.T.back(a[None])[0]; heel, toe = (g[0], g[1] + 0.02), (g[0] + 0.012 * s, g[1] - 0.078)
        ie.foot(k, side, heel, toe, 0.045, 0.03, PAW, PAWD, f"leg{side}", toes=4, T=PX.T)
    P, R = tail_line()
    k.add("tail", tube(P, R, seg=22, per=8), COAT, "tail")
    for i, (x, y, a, d, L, w, c) in enumerate(((228, 512, 0.028, (-1, 0.12, 0), 0.062, 0.021, BRUSH), (274, 500, 0.028, (-0.95, 0.42, 0), 0.05, 0.021, BRUSH), (196, 536, 0.026, (-0.9, -0.5, 0), 0.056, 0.019, BRUSH), (236, 566, 0.026, (-0.9, -0.7, 0), 0.042, 0.019, BRUSH))):
        d = unit(*(Pic.R * -d[0] + np.array([0, 0, 1.0]) * d[1])); tuft(k, f"tailpoint{i}", PX.flat(m_(x), y, a), d, L, w, c, "tail", -Pic.A, f=0.7)
    # the bib's points on the breast
    for i, (x, y, L) in enumerate(((716, 372, 0.028), (724, 410, 0.028))):
        tuft(k, f"bib{i}", PX.flat(m_(x - 14), y, -0.03), unit(*(Pic.R * -0.42 + (0, 0, -1))), L, 0.013, BIB, "body", PX.fore, f=0.8)


def head_frame(k):
    return Frame(k, PX.mid_(m_(620), 192), 0.0515, yaw=-13, pitch=9, roll=-2)


def add_head(k, F, bride):
    F.add("skull", ell((0, 0.1, 0.1), (1.04, 1.12, 0.92)), COAT)
    F.add("cheek", ell((0.46, -0.1, -0.28), (0.5, 0.72, 0.5)), COAT, both=True)
    F.add("muzzle", loft([((0, -0.5, -0.14), 0.74, 0.48, 0.52), ((0, -0.88, -0.22), 0.55, 0.37, 0.36), ((0, -1.12, -0.26), 0.4, 0.29, 0.25)], (0, 0, 1), sq=2.2), COAT)
    F.add("lip", ell((0.18, -1.06, -0.4), (0.27, 0.27, 0.22)), BIB, both=True)
    F.add("chin", ell((0, -0.86, -0.55), (0.38, 0.4, 0.2)), BIB)
    F.add("nose", outward(ell((0, -1.38, -0.12), (0.22, 0.13, 0.155), sub=3, deform=lambda V: V * np.stack([1 + 0.4 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    # round ears, their hollow to the front
    for s, side in ((1, "R"), (-1, "L")):
        c = F.at((0.94 * s, 0.24, 0.62)); n = F.way((0.34 * s, -1, 0.12)); o = F.way((s, 0.1, 0.7)); o = unit(*(o - n * (o @ n))); w = np.cross(n, o); M = np.stack([w, n, o])
        k.add(f"ear{side}", ell(c + o * 0.004, (1, 1, 1), deform=lambda V: V * (0.0245, 0.0105, 0.0255) @ M), COAT, f"ear{side}")
    if not bride:
        for i, (x, y, z, d, L, w) in enumerate(((0.16, 0.05, 0.88, (0.15, 0.0, 1), 0.74, 0.29), (-0.1, -0.12, 0.88, (-0.6, -0.25, 0.75), 0.7, 0.28), (-0.34, -0.24, 0.76, (-1, -0.35, 0.3), 0.52, 0.24))):
            tuft(k, f"crown{i}", F.at((x, y, z)), F.way(d), L * F.g, w * F.g, COAT, "head", F.way((0.2, -1, 0.3)), f=0.75)


def ear_lining(k, F, tree):
    for s, side in ((1, "R"), (-1, "L")):
        n = F.way((0.34 * s, -1, 0.12)); c = F.at((0.96 * s, 0.12, 0.7))
        k.decal(c, n, (0.0155, 0.017), EARIN, up=F.way((0.5 * s, 0, 1)), eps=0.0014, rings=5, segs=28)


def bib_angle(z):
    return np.radians(np.interp(z, [0.03, 0.045, 0.07, 0.1, 0.15, 0.2, 0.26, 0.31, 0.36, 0.42], [-9, 14, 34, 46, 56, 52, 54, 62, 66, 72]))


def marks(k, F):
    L = np.array([PX.T.back(PX.mid_(m_(x), y)[None])[0] for x, y, *_ in SPINE])[::1]; o = np.argsort(L[:, 2]); L = L[o]
    def bib(P):
        q = PX.own(P); y0 = np.interp(q[:, 2], L[:, 2], L[:, 1]); a = np.arctan2(np.abs(q[:, 0]), -(q[:, 1] - y0)); z = q[:, 2]
        f = (z * 21 + (q[:, 0] > 0) * 0.4) % 1; jag = 0.17 * np.where(f < 0.72, f / 0.72, (1 - f) / 0.28) - 0.08
        return smoothstep(0.03, -0.03, a - bib_angle(z) - jag) * (z > 0.028)
    k.paint(bib, BIB, on=("trunk", "neck"))
    P, R = tail_line(); S = spline(P, n=121); T = np.linspace(0, 1, 121)
    def brush(X):
        d = np.linalg.norm(X[:, None] - S[None], axis=2); j = d.argmin(1); e = X - S[j]; a = np.arctan2(e @ Pic.A, e[:, 2]); return smoothstep(-0.008, 0.008, T[j] - 0.665 + 0.05 * tri(a * 1.1 + 0.2)) * (d.min(1) < 0.06)
    k.paint(brush, BRUSH, on=("tail",))


def skin(F):
    def colour(P, C):
        q = F.back(P); a = np.abs(q[:, 0]); hd = inside(np.linalg.norm(q * (0.8, 0.62, 0.9), axis=1) - 1.12, 0.04)
        # white lips that run back along the jaw to under the ear, and the throat
        top = np.interp(q[:, 1], [-1.5, -1.2, -1.0, -0.8, -0.5, -0.15, 0.1, 0.3, 0.42], [-0.2, -0.18, -0.18, -0.27, -0.38, -0.38, -0.44, -0.62, -0.95])
        C = mix(C, BIBD, 0.75 * smoothstep(0.02, 0.0, np.abs(P[:, 2] - F.at((0, 0, -0.86))[2] + 0.006) - 0.012) * (1 - hd) * (np.linalg.norm(C - srgb(BIB), axis=1) < 0.05))
        return mix(C, BIB, smoothstep(0.035, -0.035, q[:, 2] - top) * hd * (q[:, 1] < 0.45))
    return colour


def eye(u, v):
    """Black and bright, u outward: a wide glint high toward the nose, a small one below, white in the outer corner."""
    c = np.tile(srgb("#0E0B0A"), (len(u), 1)); c[np.hypot((u + 0.02) / 0.62, (v + 0.52) / 0.3) < 1] = srgb("#3A2A22")
    c[np.hypot(u, v + 0.02) < 0.52] = srgb("#0B0908")
    c[(u > 0.6 - 0.35 * v * v) & (v < 0.35)] = (0.9, 0.88, 0.84)
    c[np.hypot((u + 0.24) / 0.28, (v - 0.4) / 0.3) < 1] = (0.97, 0.97, 0.97)
    return c


def face(k, F, tree):
    ie.mouth(F, tree, INK, r=0.034, line=((0.0, -0.46), (0.12, -0.57), (0.3, -0.55), (0.46, -0.44)))


def hold_arms(k, share):
    """Folded arms lie on the breast: only a share of their own swing, or they would pull it out with them."""
    def weigh(P, W, bi):
        W = W.copy()
        for s in "RL":
            a = bi[f"arm{s}"]; W[:, bi["body"]] += W[:, a] * (1 - share[s]); W[:, a] *= share[s]
        return W
    k.weigh = weigh
    for p in k.parts:                                                                      # the toes' creases go where the toes go
        if p["name"].startswith("creasea"):
            b = p["bone"]; p["share"] = lambda V, b=b: {b: np.full(len(V), share[b[-1]]), "body": np.full(len(V), 1 - share[b[-1]])}


def weasel(src, out, dress=None, size=None):
    k = Kit(src, coat="fur")
    add_body(k, dress is not None)
    F = head_frame(k); add_head(k, F, dress is not None)
    if dress:
        dress["arm"](k)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    ie.toelines(k, tree); ear_lining(k, F, tree); face(k, F, tree); marks(k, F)
    if dress:
        dress["wear"](k, F, tree)
    hold_arms(k, {"R": 0.4, "L": 0.4})
    build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.0035, wband=0.024)
    lu.eyes(k, F, (0.58, -0.78, 0.2), (0.54, -0.82, 0.14), (0.275, 0.3), ie.ROUND, dress["eye"] if dress else eye, COAT, INK, rim=INK, rimwide=1.16, line=0.17, lift=0.0032)
    if dress:
        dress["after"]()
    if size:
        sibling("speleurs").at_size(k, size)
    k.export(out)


if __name__ == "__main__":
    weasel(*args())
