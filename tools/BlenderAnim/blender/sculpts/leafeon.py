# Leafeon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/leafeon.py -- <the export's Leafeon.glb> <out.glb>
# From its 3D picture: a cream fox half gone to leaf. Its ears are two leaves on cream stalks, brown at the heart, torn at
# their edges; from its crown of soft tufts one shoot rises, turns over and hangs down the brow; its tail is a tall leaf in
# an S with a dark vein; sprigs curl from the breast, the nape, and every ankle; brown socks. A calm face that looks at
# whoever is before it, with large brown eyes. The family's frame, face and eyes are umbreon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, unit, inside, smoothstep, srgb, spline, args, sibling

um = sibling("umbreon"); lx, so, ex, lock, vane = um.lx, um.so, um.ex, um.lock, um.vane
COAT, GREEN, GREENDK, VEIN, BROWN, SOCK, EYE, INK = "#EBD48C", "#5FC493", "#46A578", "#2F6E52", "#B56A1E", "#A3621E", "#A05A1C", "#3A2412"
F = um.Frame(0.24, fore=((0.052, -0.09), (0.052, -0.155)), hind=((0.055, 0.17), (0.055, 0.085)), head=(0, -0.125, 0.195), s=1.06)
ALMOND = [(-0.98, -0.9), (-0.98, -0.05), (-0.62, 0.68), (0.0, 0.98), (0.65, 0.9), (1.12, 0.62), (1.02, -0.3), (0.6, -0.95), (-0.2, -1.02)]
grade = lambda v, a, e: smoothstep(a, e, v)[:, None]


def green(look, root, tip):
    """The colours of a leaf that grows out of the coat: cream below root, green over tip."""
    def f(u, v):
        t = grade(v, root, tip); return srgb(COAT) * (1 - t) + look(u, v) * t
    return f


def line(P, w):
    """A vein as an outline, thick at its root and fine at its end."""
    L = spline([(*p, 0) for p in P], n=15)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * (w * np.linspace(1, 0.4, 15))[:, None]
    return [tuple(q) for q in L + N] + [tuple(q) for q in (L - N)[::-1]]


def add_ears(b, f):
    d, n = unit(0.56, 0.12, 0.8), (0.45, -0.88, 0.0); O = f.at(0.05, 0.012, 0.04); s = 1.06
    E = lambda Q: [(u * s, v * s) for u, v in Q]
    out = E([(0.0, -0.01), (0.033, 0.05), (0.047, 0.098), (0.04, 0.108), (0.05, 0.15), (0.042, 0.157), (0.036, 0.195), (0.018, 0.235), (0, 0.272)]); in_ = E([(0.0, -0.01), (-0.028, 0.05), (-0.044, 0.105), (-0.04, 0.155), (-0.03, 0.185), (-0.03, 0.198), (-0.014, 0.236), (0, 0.272)])
    heart = E([(0, 0.02), (-0.02, 0.07), (-0.024, 0.11), (0, 0.18), (0.022, 0.115), (0.022, 0.07)])
    g = green(um.fields(GREEN, (line(E([(0, 0.17), (0.004, 0.215), (0, 0.262)]), 0.0034), VEIN)), 0.07, 0.105)
    def look(u, v):
        C = g(u, v); m = lx.poly_mask(u, v, heart, edge=0.0014)[:, None]; return C * (1 - m) + srgb(BROWN) * m
    vane(b, "ear", O, d, n, in_, out, look, "head", high=0.008, low=0.014, mirror=True, back=green(um.fields(GREENDK, (line(E([(0, 0.05), (0.004, 0.16), (0, 0.262)]), 0.0026), VEIN)), 0.07, 0.105), bend=lambda v: 0.022 * np.clip(v / 0.28, 0, 1) ** 2)


def add_crown(b, f):
    for i, (x, y, L, r, dx) in enumerate(((0.0, 0.0, 0.088, 0.027, 0.004), (-0.03, -0.012, 0.068, 0.024, -0.012), (0.03, 0.0, 0.066, 0.024, 0.014), (-0.052, 0.01, 0.05, 0.02, -0.02), (0.052, 0.015, 0.05, 0.02, 0.02))):
        lock(b, f"crown{i}", [f.at(x * 0.9, y - 0.055, 0.04), f.at(x, y - 0.045, 0.078), f.at(x + dx * 0.6, y - 0.022, 0.082 + L * 0.5), f.at(x + dx, y + 0.012, 0.075 + L)], np.array([r * 0.7, r, r * 0.66, 0.003]) * f.s, (0.2, 1, 0.3), COAT, "head", f=0.7)
    for m in (1, -1):
        lock(b, f"cheektuft{m}", [f.at(0.07 * m, 0.0, 0.005), f.at(0.1 * m, 0.004, 0.018), f.at(0.128 * m, 0.008, 0.014)], np.array([0.022, 0.015, 0.002]) * f.s, (0, 1, 0), COAT, "head", f=0.7)
    # the shoot: up from the brow, over in one round turn toward its right and down
    P = [f.at(*q) for q in ((-0.006, -0.102, 0.042), (-0.004, -0.108, 0.085), (0.026, -0.1, 0.13), (0.056, -0.088, 0.172), (0.052, -0.076, 0.214), (0.016, -0.07, 0.232), (-0.02, -0.072, 0.218), (-0.044, -0.078, 0.19))][::-1]
    lock(b, "shoot", P, np.array([0.003, 0.0185, 0.026, 0.0275, 0.0265, 0.0245, 0.0205, 0.003]) * f.s, (0.1, -1, 0.1), GREEN, "head", f=0.42, fuse=False, seg=16, surface="leaf")


def sprig(b, name, p, d, L, w, face, bone, curl=0.25):
    """A small leaf that curls up at its end."""
    p, d = np.array(p, float), unit(*d); u = np.array([0, 0, 1.0])
    lock(b, name, [p - d * L * 0.15, p + d * L * 0.3, p + d * L * 0.7 + u * L * curl * 0.25, p + d * L * 0.95 + u * L * curl], [w * 0.5, w, w * 0.72, 0.0022], face, GREEN, bone, f=0.42, fuse=False, seg=12, surface="leaf")


def add_tail(b):
    """The leaf, traced in the picture, in a plane that runs back and to its right."""
    q = 0.00142; M = lambda *P: [((x - 325) * q * 1.2, (312 - y) * q) for x, y in P]
    L = M((325, 314), (352, 288), (376, 262), (366, 236), (380, 226), (357, 215), (336, 180), (322, 142), (338, 100), (364, 71), (400, 65), (436, 60)); R = M((325, 316), (356, 319), (400, 300), (436, 272), (428, 262), (448, 240), (440, 186), (408, 157), (400, 138), (408, 97), (424, 78), (436, 60))
    vein = line(M((330, 312), (375, 292), (408, 256), (396, 215), (378, 184), (360, 160), (360, 145), (372, 100), (386, 82), (428, 63)), 0.0046); side = [line(M(*S), 0.004) for S in (((378, 184), (392, 170), (405, 157)), ((360, 145), (352, 125), (342, 102)))]
    g = lambda c: green(um.fields(c, (vein, VEIN), *[(s, VEIN) for s in side], edge=0.0032), 0.045, 0.085)
    vane(b, "tail", (0.012, 0.17, 0.285), (0, 0, 1), (0.8, -0.6, 0), L, R, g(GREEN), "tail", high=0.012, low=0.012, back=g(GREENDK), bend=lambda v: 0.018 * np.sin(v / 0.36 * 2 * math.pi), n=158, m=60, surface="leaf")


def leafeon(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); f = F
    um.trunk(b, f, COAT); add_tail(b)
    b.paint(lambda P: inside(P[:, 2] - 0.066 - 0.1 * (np.abs(P[:, 0]) - 0.052), 0.002), SOCK)
    for s, m in (("R", 1), ("L", -1)):
        x, y, _ = f.fore[s]; xh, yh, _ = f.hind[s]
        sprig(b, "wrist" + s, (x * m, y + 0.03, 0.095), (0.45 * m, 0.8, -0.35), 0.06, 0.0135, (1, -0.4, 0.3), "leg" + s); sprig(b, "wristb" + s, ((x + 0.012) * m, y - 0.004, 0.1), (0.9 * m, -0.35, -0.12), 0.055, 0.0125, (0.2, 0.3, 1), "leg" + s, curl=0.35)
        sprig(b, "ankle" + s, (xh * m, yh + 0.045, 0.105), (0.55 * m, 0.85, -0.12), 0.064, 0.0145, (0.5, -0.6, 0.6), "hind" + s, curl=0.3)
    sprig(b, "breast", (-0.012, -0.135, 0.27), (-0.86, -0.5, -0.3), 0.115, 0.034, (0.5, -0.85, 0.15), "body", curl=0.42); sprig(b, "breast2", (-0.022, -0.128, 0.315), (-0.88, -0.42, 0.05), 0.066, 0.017, (0.5, -0.85, 0.15), "body", curl=0.3)
    sprig(b, "nape", (0.028, -0.055, 0.37), (0.75, 0.65, -0.05), 0.095, 0.0215, (0.5, -0.7, 0.4), "head", curl=0.75)
    b.look((0, -0.105, 0.37), yaw=6)
    um.head(b, f, COAT, snout=0.75); add_ears(b, f); add_crown(b, f)
    tree = b.skin(0.0058); um.face(b, tree, f, "#7A5A2A", nose="#A5682A", y=-0.102, z=-0.03, wide=0.018, smile=0.25, size=0.85); b.ahead()
    b.build(voxel=0.0065, smooth=5, band=0.004, wband=0.04)
    b.again(); gl = [(None, EYE, None), (so.oval(0.5, 0.62, (-0.05, -0.2)), "#7C3F10", None), (so.oval(0.24, 0.4, (-0.28, 0.18)), "#FFFFFF", None)]
    um.gaze(b, tree, f, (0.05, -0.078, -0.012), (0.6, -0.8, 0.02), (0.03, 0.028), ALMOND, gl, INK, rim=1.1, line=0.24, brow=(0.1, 0.5)); b.ahead()
    k.export(out)


if __name__ == "__main__":
    leafeon(*args())
