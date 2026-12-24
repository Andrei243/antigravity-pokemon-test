# Pachirisu sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pachirisu.py -- <the export's Pachirisu.glb> <out.glb>
# From its 3D picture, whose pixels the tail is traced in: a squirrel that is a head and a tail. The head is a broad egg,
# wider than the body is tall, with two blue horns of ears, a blue flash between them, eyes like beads, round yellow
# cheeks and an open laughing mouth; the body under it a small pear with its hands at its chest; and behind it the tail,
# as thick as the body and taller than the head, rolls up and over in one full curl, a blue stripe along its outer side
# with three great spikes. It rolls in a plane that runs back and to the right, broad to both of the game's cameras.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, inside, unit, spline, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout = lx.lock, lx.so, lx.ex, lx.cutout
WHITE, BLUE, YELLOW, INK = "#CCD5DC", "#3ABBDF", "#EBC92E", "#121216"
MAW, TONGUE, TOOTH = "#74232A", "#D8706E", "#EEF1F4"

Q = 0.002
T, N = unit(0.6, 0.8, 0), unit(0.8, -0.6, 0); O = np.array([0, 0.085, 0])
H, HR = np.array([0, -0.02, 0.335]), np.array([0.153, 0.133, 0.13])


def tp(X, Y, d=0.0):
    """A pixel of the picture in the tail's own plane."""
    s = ((X - 160) * Q - 0.522 * O[1]) / 0.929; return O + T * s + N * d + np.array([0, 0, (500 - Y) * Q - 0.1 * s])


def add_body(b):
    def pear(V):
        V = V.copy(); V[:, :2] *= (1 - 0.16 * V[:, 2])[:, None]; return V
    b.add("body", ell((0, -0.004, 0.128), (0.085, 0.077, 0.105), deform=pear), WHITE, "body")
    b.add("neck", ell((0, -0.01, 0.215), (0.066, 0.06, 0.05)), WHITE, "head")
    b.add("arm", tube([(0.066, -0.02, 0.19), (0.073, -0.052, 0.168), (0.05, -0.086, 0.178)], [0.025, 0.0245, 0.0245]), WHITE, "body", mirror=True)
    b.add("thigh", ell((0.05, -0.018, 0.058), (0.042, 0.052, 0.046)), WHITE, "leg{s}", mirror=True)
    lx.paw(b, "foot", {"R": (0.06, -0.066, 0), "L": (0.06, -0.066, 0)}, (0.033, 0.045, 0.021), WHITE, "leg{s}", toes=3)


def add_tail(b):
    P = [(212, 452), (240, 402), (262, 335), (283, 275), (325, 234), (372, 246), (386, 288), (366, 316), (342, 318)]; r = np.array([24, 44, 54, 55, 50, 43, 35, 27, 19]) * Q
    C = np.array([tp(*q) for q in P]); L = spline(C, per=16); w = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, len(r)), r)
    V, F = tube(C, r, seg=24, per=7); b.add("tail", (V - np.outer((V - O) @ N * 0.1, N), F), WHITE, "tail")
    for i, (p, q, h) in enumerate((((318, 205), (339, 110), 27), ((362, 206), (437, 121), 30), ((388, 240), (446, 199), 21))):
        a, c = tp(*p), tp(*q); lock(b, f"spike{i}", [a, a * 0.55 + c * 0.45, c], np.array([h, h * 0.62, 1.2]) * Q, N, BLUE, "tail", f=0.8)
    G = np.gradient(L, axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True); out = np.cross(G, N); out *= np.sign(out[60] @ (-T))                  # the curl's outer side
    def stripe(Q_):
        res = np.zeros(len(Q_))
        for i in range(0, len(Q_), 4000):
            q = Q_[i:i + 4000]; D = ((q[:, None] - L[None]) ** 2).sum(2) / w[None] ** 2; j = D.argmin(1); o = ((q - L[j]) * out[j]).sum(1) / w[j]; end = np.clip((j / len(L) - 0.6) / 0.16, 0, 1); res[i:i + 4000] = inside(0.56 + 0.5 * end ** 2 - o, 0.05)
        return res
    b.paint(stripe, BLUE, on=["tail", "spike"])


def add_head(b, flash=30.0):
    """flash: how high over the brow, in degrees, the blue flash comes to its point."""
    b.look((0, -0.01, 0.24), yaw=3)
    b.add("head", ell(H, HR, deform=lambda V: V * np.stack([1 - 0.07 * V[:, 2], np.ones(len(V)), np.where(V[:, 2] > 0, 0.98, 1.0)], 1)), WHITE, "head")
    lock(b, "ear", [H + (0.076, 0.005, 0.075), H + (0.095, 0.008, 0.145), H + (0.107, 0.012, 0.2), H + (0.111, 0.014, 0.243)], [0.056, 0.044, 0.025, 0.004], (0, 1, 0), BLUE, "head", f=0.75, fuse=False, mirror=True, seg=18)
    def mask(P):
        d = P - H; a = np.degrees(np.arctan2(d[:, 2], -d[:, 1])) % 360; w = 0.05 * np.clip((a - flash) / (85 - flash), 0, 1) ** 0.85
        w = w * np.sqrt(np.clip((208 - a) / 45, 0, 1))                              # and to a round end on the nape
        return inside(np.abs(P[:, 0]) - w, 0.003) * (a > flash - 3) * (a < 208)
    b.paint(mask, BLUE, on=["head"])
    b.ahead()


def add_face(b, tree):
    F = lambda p, n, s=1, **kw: so.Face(tree, H + p, n, s, **kw)
    f = F((0, -0.14, -0.012), (0, -1, 0)); b.add("nose", cutout(f.at, so.oval(0.0075, 0.0048), 0.0045, 0.008, 0.01), INK, "head", fuse=False, surface="skin")
    f = F((0, -0.13, -0.061), (0, -1, -0.12))
    M = spline([(-0.044, 0.026, 0), (-0.02, 0.02, 0), (0, 0.0235, 0), (0.02, 0.02, 0), (0.044, 0.026, 0), (0.037, -0.012, 0), (0.017, -0.036, 0), (-0.017, -0.036, 0), (-0.037, -0.012, 0)], per=3, closed=True)[:, :2]
    c = M.mean(0); lay = lambda n, O_, col, l: b.add(n, cutout(f.at, [tuple(q) for q in O_], l, 0.007, 0.012), col, "head", fuse=False, surface="skin")
    lay("lips", c + (M - c) * 1.1, INK, 0.003); lay("maw", M, MAW, 0.0046)
    lay("tongue", ex.within(so.oval(0.026, 0.02, (0.0, -0.03)), [tuple(q) for q in c + (M - c) * 0.97]), TONGUE, 0.0062)
    lay("tooth", [(-0.014, 0.0205), (0.0, 0.0215), (0.014, 0.0205), (0.011, 0.009), (0, 0.0075), (-0.011, 0.009)], TOOTH, 0.0062)
    for s in (1, -1):
        q = F((0.116, -0.082, -0.062), (0.76, -0.62, -0.3), s, up=(-0.35, 0, 1)); b.add(f"cheek{s}", cutout(q.at, so.oval(0.04, 0.035), 0.0035, 0.008, 0.014), YELLOW, "head", fuse=False, surface="fur")


def add_eyes(b, tree):
    ex.eyes_of(b, tree, H + (0.082, -0.11, 0.006), unit(0.5, -0.86, 0.03), (0.026, 0.0365), so.oval(1, 1, n=40), [(None, INK, None), (so.oval(0.46, 0.38, (0.0, 0.42)), "#FFFFFF", None)], INK, brow=(0.25, 0.7), rim=1.02, line=0.22, fine=0.013, base=0.006)


def pachirisu(src, out, flash=30.0):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_head(b, flash); add_tail(b)
    b.again(); tree = b.skin(0.0066); add_face(b, tree); b.ahead()
    b.build(voxel=0.0066, smooth=5, band=0.003, wband=0.03)
    b.again(); add_eyes(b, tree); b.ahead()
    k.export(out)


if __name__ == "__main__":
    pachirisu(*args())
