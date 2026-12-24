# Blastoise (No. 9) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/blastoise.py -- <the export's Blastoise.glb> <out.glb>
# From its two pictures: a fortress of a turtle. A shell as tall as two thirds of it, brown plates with a raised seam between
# them and a thick white rim that clasps the body like a harness; out of the shell's shoulders two brown gun ports and a
# long white cannon in each, thrown forward and out; a cream breast in plates; pillars of legs and thick arms with white
# claws; and on a short neck a broad calm head with a blunt snout, a cream jaw and small ears, black inside.
# Built with nidoking.py's helpers. blastoisemega.py and blastoisegmax.py read blastoise_first.py, not this.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, blade, boxy, inside, smoothstep, unit, srgb, spline, torus, outward, args, sibling

nk = sibling("nidoking"); rh = nk.rh; ramp = nk.ramp
HIDE, HIDELT, HIDEDK, SEAM = "#6097CB", "#7FB3E0", "#44739C", "#3A5A7A"
CREAM, CREAMDK, CREAMLINE = "#E9D8A2", "#C6B075", "#8D7848"
BROWN, BROWNLT, BROWNDK, BROWNLINE = "#93602F", "#AE7740", "#724621", "#4A2C14"
RIM, STEEL, BORE = "#D5D8DD", [(0, "#A9ADB6"), (0.4, "#D3D6DC"), (1, "#E2E5EA")], "#1D1E22"

HC = np.array([0, -0.135, 0.795])
SC, SR, TILT = np.array([0, 0.055, 0.43]), np.array([0.262, 0.245, 0.31]), math.radians(-10)


def on_shell(x, z, lift=0.0):
    """A place on the shell's back from shares of its half width and half height."""
    y = math.sqrt(max(1 - x * x - z * z, 0.0)); p = SR * (x, y, z); n = unit(x / SR[0], y / SR[1], z / SR[2]); c, s = math.cos(TILT), math.sin(TILT); R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); return SC + R @ (p + n * lift), R @ n


class Turtle(nk.Titan):
    hide = HIDE


def add_body(b):
    A = lambda n, s, bone="body", **kw: b.add(n, s, HIDE, bone, **kw)
    A("belly", ell((0, -0.055, 0.34), (0.19, 0.15, 0.22))); A("chest", ell((0, -0.06, 0.53), (0.18, 0.13, 0.13))); A("hips", ell((0, 0.02, 0.22), (0.18, 0.15, 0.12)))
    A("neck", tube([(0, -0.03, 0.6), (0, -0.075, 0.68), (0, -0.115, 0.76)], [0.13, 0.108, 0.096], seg=24), bone="head")
    A("thigh", ell((0.175, -0.02, 0.205), (0.102, 0.125, 0.14), rot=(4, 0, -14)), bone="leg{s}", mirror=True); A("shin", tube([(0.195, -0.04, 0.15), (0.205, -0.055, 0.1), (0.208, -0.06, 0.092)], [0.094, 0.089, 0.088]), bone="leg{s}", mirror=True)
    A("foot", ell((0.215, -0.1, 0.045), (0.087, 0.105, 0.047), rot=(0, 0, 12), deform=boxy(2.4)), bone="leg{s}", mirror=True); A("shoulder", ell((0.2, -0.07, 0.54), (0.082, 0.082, 0.09)), bone="arm{s}", mirror=True)
    b.each("arm", lambda s: tube([(0.215, -0.075, 0.535), (0.28, -0.1, 0.475), (0.315, -0.155, 0.43), (0.318, -0.215, 0.41)] if s == "R" else [(0.215, -0.08, 0.535), (0.285, -0.125, 0.5), (0.325, -0.19, 0.48), (0.335, -0.25, 0.48)], [0.07, 0.074, 0.076, 0.062], seg=24), HIDE, "arm{s}")


def add_claws(b):
    for s, t in ((1, "R"), (-1, "L")):
        for i, q in enumerate((-0.052, 0.004, 0.058)):
            nk.talon(b, f"toe{t}{i}", "leg" + t, ((0.232 + q) * s, -0.192 + 0.5 * abs(q - 0.004), 0.034), ((0.24 + q * 6) * s, -1, -0.08), 0.066, 0.0255)
        e, f = (np.array([0.318, -0.25, 0.4]), unit(0.02, -1, -0.3)) if s > 0 else (np.array([-0.337, -0.288, 0.48]), unit(-0.1, -1, 0.0))
        up = unit(*(np.array([0, 0, 1.0]) - f * f[2])); side = np.cross(f, up)
        for i, (u, v) in enumerate(((0.036, 0.012), (0.0, 0.03), (-0.036, 0.012))):
            nk.talon(b, f"claw{t}{i}", "arm" + t, e + up * v + side * u, f + (up * v + side * u) * 6, 0.055, 0.0205)


HEXA = [(0.0, 0.46), (0.36, 0.24), (0.36, -0.2), (0.0, -0.42), (-0.36, -0.2), (-0.36, 0.24)]


def add_shell(b):
    """The dome in one smooth piece, its seams laid on it, and the white rim that clasps the body in front of it."""
    V, F = ell(SC, SR, sub=5); c, s = math.cos(TILT), math.sin(TILT); R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); Q = (V - SC); Q[:, 1] = np.where(Q[:, 1] < 0, Q[:, 1] * 0.2, Q[:, 1]); P = SC + Q @ R.T
    tone = 0.5 + 0.5 * (Q[:, 2] / SR[2]); r = np.hypot(Q[:, 0] / SR[0], Q[:, 2] / SR[2]); b.add("shell", (P, F), None, "body", tint=ramp(tone, [(0, BROWNDK), (0.35, BROWN), (0.8, BROWN), (1, BROWNLT)]) * (1 - 0.12 * smoothstep(0.75, 1, r))[:, None], fuse=False, surface="shell")
    out = lambda p: tuple(np.array(p) / math.hypot(*p) * 0.975)
    for i, p in enumerate(HEXA):
        for n, (a, d) in enumerate(((p, HEXA[(i + 1) % 6]), (p, out(p)))):
            L = [on_shell(a[0] + (d[0] - a[0]) * t, a[1] + (d[1] - a[1]) * t, 0.0)[0] for t in np.linspace(0, 1, 15)]; b.add(f"plate{i}{n}", outward(tube(L, [0.0052] * 15, seg=8, per=1)), BROWNLINE, "body", fuse=False)
    a = np.linspace(0, 2 * math.pi, 49)[:-1]; L = []
    for t in a:
        q = SR * (1.055 * math.sin(t), -0.04, 1.04 * math.cos(t)); q[1] -= 0.045 * max(math.cos(t), 0) - 0.02 * max(-math.cos(t), 0); L.append(SC + R @ q)
    L = np.array(L + L[:1]); T = np.gradient(np.vstack([L[-2], L, L[1]]), axis=0)[1:-1]; W, H = 0.05, 0.037; seg = 16; V = []
    for p, t in zip(L[:-1], T[:-1]):
        t = unit(*t); o = unit(*((p - SC) - t * ((p - SC) @ t))); u = np.cross(t, o); V += [p + u * W * math.cos(w) * abs(math.cos(w)) ** -0.2 + o * H * math.sin(w) for w in np.linspace(0, 2 * math.pi, seg, endpoint=False) + 0.01]
    n = len(L) - 1; F = [[i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % n) * seg + (j + 1) % seg, ((i + 1) % n) * seg + j] for i in range(n) for j in range(seg)]
    b.add("rim", outward((np.array(V), F)), RIM, "body", fuse=False, surface="shell")


def add_guns(b):
    """The ports are blocks of the shell; the barrels rise forward steeply, so that the camera sees their length and not two rings."""
    for s, t in ((1, "R"), (-1, "L")):
        S_ = lambda *v: np.array([v[0] * s, v[1], v[2]]); d = unit(0.12 * s, -0.76, 0.7); o = S_(0.2, 0.005, 0.7); x = unit(*np.cross(d, (0, 0, 1.0))); u = np.cross(x, d)
        P = [o + d * 0.035 + x * a * 0.075 + u * c * 0.068 for a in (-1, 1) for c in (-1, 1)] + [o - d * 0.17 + x * a * 0.05 + u * (c * 0.06 - 0.055) for a in (-1, 1) for c in (-1, 1)]; V, F = hull(P)
        C = np.zeros((len(V), 3)); l = unit(0.2, -0.2, 1)
        for f in F:
            n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); C[f] = srgb(BROWNDK) * 0.6 if n @ d > 0.9 else ramp([n @ l], [(-0.6, BROWNDK), (0.2, BROWN), (1, BROWNLT)])[0]
        b.add("port" + t, (V, F), None, "body", tint=C, fuse=False, surface="shell")
        A_ = np.array([(-0.05, 0.036), (0.1, 0.036), (0.104, 0.05), (0.236, 0.053), (0.244, 0.05), (0.245, 0.036), (0.238, 0.033), (0.16, 0.032)]); m = 28; w = np.linspace(0, 2 * math.pi, m, endpoint=False)
        V = np.concatenate([o + d * l_ + r * (np.cos(w)[:, None] * x + np.sin(w)[:, None] * u) for l_, r in A_] + [[o + d * -0.05], [o + d * 0.16]]); n = len(A_)
        F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)] + [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, (n - 1) * m + j, (n - 1) * m + (j + 1) % m] for j in range(m)]
        C = np.concatenate([np.tile(srgb(c), (m, 1)) for c in ("#8D929C", "#8D929C", "#D3D6DC", "#DDE0E5", "#DDE0E5", "#C5C9D0", BORE, BORE)] + [[srgb("#8D929C")], [srgb(BORE)]]); b.add("gun" + t, outward((V, F)), None, "body", tint=C, fuse=False, surface="shell")


def add_head(b):
    A = lambda n, s, c=HIDE, **kw: b.add(n, s, c, "head", **kw)
    b.look((0, -0.1, 0.74), yaw=-6, pitch=0, size=1.14)
    A("skull", ell(HC, (0.105, 0.112, 0.09), deform=boxy(2.2))); A("snout", tube([HC + (0, -0.04, -0.022), HC + (0, -0.11, -0.028), HC + (0, -0.158, -0.03)], [0.092, 0.081, 0.057], seg=24))
    A("jaw", tube([HC + (0, -0.0, -0.066), HC + (0, -0.075, -0.074), HC + (0, -0.125, -0.07)], [0.09, 0.076, 0.05], seg=24)); A("cheek", ell(HC + (0.068, -0.01, -0.035), (0.045, 0.075, 0.055)), mirror=True)
    A("brow", tube([HC + (0.024, -0.112, 0.05), HC + (0.06, -0.095, 0.058), HC + (0.088, -0.045, 0.058)], [0.012, 0.018, 0.012]), mirror=True)
    A("ear", blade([HC + (0.075, 0.03, 0.05), HC + (0.098, 0.055, 0.082), HC + (0.114, 0.082, 0.112)], [0.045, 0.034, 0.004], (0.35, -0.9, 0.1), 0.55), mirror=True)
    V, F = blade([HC + (0.086, 0.01, 0.056), HC + (0.1, 0.03, 0.08), HC + (0.111, 0.055, 0.1)], [0.022, 0.018, 0.002], (0.35, -0.9, 0.1), 0.45); b.add("earin", outward((V, F)), BORE, "head", fuse=False, mirror=True)
    b.paint(lambda P: inside(P[:, 2] - lip(P[:, 0], P[:, 1]), 0.0045) * inside(P[:, 1] - (HC[1] + 0.045), 0.006) * (P[:, 2] > HC[2] - 0.19), CREAM, on=["skull", "snout", "jaw", "cheek", "neck"])
    b.ahead()


def lip(x, y):
    """The mouth's height: level round the snout, up at the corners in a hard half smile."""
    return HC[2] - 0.056 + 0.03 * smoothstep(HC[1] - 0.095, HC[1] - 0.03, y)


def add_mouth(b, tree):
    L = []
    for a in np.linspace(-1.75, 1.75, 41):
        d = np.array([math.sin(a), -math.cos(a), 0]); c = np.array([0, HC[1] - 0.075, 0]); z = lip(0, HC[1] - 0.2)
        for _ in range(3):
            p, n = nk.hit(tree, c + d * 0.4 + (0, 0, z), -d); z = lip(p[0], p[1])
        L.append(p)
    b.add("mouth", outward(tube(L, [0.0032 * min(1, 0.3 + min(i, 40 - i) / 5) for i in range(41)], seg=8, per=1)), "#2B3E55", "head", fuse=False)
    for s in (1, -1):
        p, n = nk.hit(tree, HC + (0.02 * s, -0.5, -0.004), (0, 1, 0)); b.add(f"nostril{s}", ell(p, (0.0075, 0.005, 0.005), rot=(0, 20 * s, 0), sub=2), "#1E2E40", "head", fuse=False)


EYE = [(-1.0, -0.45), (-0.55, 0.1), (0.15, 0.5), (0.95, 0.85), (1.0, 0.0), (0.65, -0.65), (0.0, -0.9), (-0.65, -0.82)]


def blastoise(src, out):
    k = Kit(src, coat="skin"); b = Turtle(k); add_body(b); add_claws(b); add_head(b); add_shell(b); add_guns(b)
    trunk = ["belly", "chest", "hips"]
    b.paint(lambda P: 0.5 * smoothstep(0.2, 0.02, P[:, 2]), HIDEDK); b.paint(lambda P: 0.4 * smoothstep(0.6, 0.86, P[:, 2]), HIDELT, on=["skull", "snout", "cheek"])
    b.paint(lambda P: 1.0 * (P[:, 1] < 0.2), CREAM, on=trunk); b.paint(lambda P: 0.6 * smoothstep(0.3, 0.1, P[:, 2]), CREAMDK, on=trunk)
    b.coats = tuple(c for c in b.coats if c[1] != CREAMDK and not (c[1] == CREAM and c[2] is None))
    tree = rh.only(b, tuple(trunk))
    nk.seam(b, tree, "seamv", [(0, 0, z) for z in (0.6, 0.45, 0.3, 0.16)], "body", r=0.0036, colour=CREAMLINE)
    for i, z in enumerate((0.5, 0.385, 0.27)):
        nk.seam(b, tree, f"seamh{i}", [(x, 0, z + 0.7 * x * x) for x in (-0.17, -0.085, 0, 0.085, 0.17)], "body", r=0.0036, colour=CREAMLINE)
    b.add("tail", outward(tube([(0, 0.13, 0.19), (0.06, 0.27, 0.145), (0.13, 0.36, 0.14), (0.2, 0.41, 0.19)], [0.095, 0.085, 0.058, 0.006], seg=24)), HIDE, "tail", fuse=False)
    b.again(); add_mouth(b, nk.head_tree(b)); b.ahead()
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.035)
    b.again(); b.eyes(HC + (0.076, -0.094, 0.018), unit(0.75, -0.85, 0.08), (0.033, 0.0245), EYE, nk.fierce("#6E4424", r=(0.38, 0.66), at=(-0.15, -0.1), core=0.55), "#6AA0D2", cut=(0.12, 0.45), shut=1.0, lw=0.22, rimwide=1.17)
    k.export(out)


if __name__ == "__main__":
    blastoise(*args())
