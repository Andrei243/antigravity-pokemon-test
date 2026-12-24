# Doduo (No. 84) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/doduo.py -- <the export's Doduo.glb> <out.glb>
# From its two pictures: a ball of quills on two bird's legs with two heads that never agree, one looking down its beak
# to the side and the other up at the sky, on thin bare necks. In the picture's pixels (560) on latias.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
FUR, FURLT, FURDK, BEAK, BEAKDK, NECK, CLAW, INK = "#C07A44", "#DCA06A", "#8A5228", "#E6C6A0", "#BC9468", "#2A272C", "#F4F2EE", "#17131A"
B = L_.Short(325, 546, 0.00175, 0.85); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def quills(b, name, c, r, n, bone, L=0.014, w=0.0115, keep=None):
    """A ball's coat of short quills, laid evenly round it and leaning down; one loose piece. Shared with dodrio.py."""
    V, F, K = [], [], []; ga = math.pi * (3 - math.sqrt(5)); rng = np.random.RandomState(7)
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; h = math.sqrt(1 - z * z); d = np.array([h * math.cos(ga * i), h * math.sin(ga * i), z])
        if keep is not None and not keep(d):
            continue
        p = np.array(c) + d * np.array(r) * 0.985; m = unit(*(d / np.array(r))); s = unit(*np.cross(m, (0.1, 0.05, 1.0))); t = np.cross(m, s); a = 0.6 * rng.rand(); l = L * (0.8 + 0.4 * rng.rand()); T = p + unit(*(m - UP * 0.45 * h)) * l
        R = [p - m * 0.004 + (s * math.cos(a + q) + t * math.sin(a + q)) * w for q in (0, 2.0944, 4.1888)]; col = srgb(FUR) * (0.93 + 0.14 * rng.rand())
        o = (R[0] + R[1] + R[2] + T) / 4
        for A in ((R[0], R[1], T), (R[1], R[2], T), (R[2], R[0], T), (R[2], R[1], R[0])):
            A = A if np.dot(np.cross(A[1] - A[0], A[2] - A[0]), (A[0] + A[1] + A[2]) / 3 - o) > 0 else A[::-1]; j = len(V); V += list(A); F.append((j, j + 1, j + 2)); K += [col * 1.08 if q is T else col for q in A]
    b.add(name, (np.array(V), np.array(F)), None, bone, tint=np.clip(np.array(K), 0, 1), fuse=False, surface="fur")


def many(k, calls):
    """Several pairs of eyes on one body: each call lays its pair, and all are shown state by state together."""
    real = k.eye_states; held = []; k.eye_states = lambda lay, **kw: held.append((lay, kw))
    for c in calls:
        c()
    k.eye_states = real; real(lambda s: [l(s) for l, _ in held], **held[0][1])


def foot(b, A, t, bone, ankle, toes, d, r=9.0):
    for i, ((x, y), e) in enumerate(toes):
        m = ((ankle[0] + x) / 2, (ankle[1] + y) / 2 - 3); A(f"toe{t}{i}", tube([at(*ankle, d), at(*m, (d + e) / 2), at(x, y, e)], [r * Q, r * 0.85 * Q, r * 0.6 * Q], seg=16, per=7), bone, BEAK); v = np.array([x - ankle[0], y - ankle[1]], float); v /= np.hypot(*v); q = 14 * v
        b.add(f"claw{t}{i}", outward(tube([at(x - q[0] * 0.2, y - q[1] * 0.2, e), at(x + q[0] * 0.6, y + q[1] * 0.6, e + (e - d) * 0.15), at(x + q[0] * 1.3, y + q[1] * 1.3 + 2, e + (e - d) * 0.25)], [r * 0.62 * Q, r * 0.5 * Q, 0.6 * Q], seg=12, per=6)), CLAW, bone, fuse=False, surface="shell")


def doduo(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=FUR: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    c0 = at(325, 350, 0.0); A("ball", ell(c0, (68 * Q,) * 3, sub=5)); quills(b, "coat", c0, (68 * Q,) * 3, 520, "body")
    H = (("L", (257, 214), 0.03, 43, [(283, 312), (270, 280), (262, 244)]), ("R", (363, 182), 0.0, 43, [(343, 312), (354, 270), (363, 214)]))
    for t, h, d, r, L in H:
        c = at(*h, d); A("head" + t, ell(c, (r * Q,) * 3, sub=5), "head" + t); quills(b, "crown" + t, c, (r * Q,) * 3, 230, "head" + t, L=0.0115, w=0.0095); J("neck" + t, tube([at(x, y, d * i / 2 + 0.01) for i, (x, y) in enumerate(L)], [10 * Q, 8.5 * Q, 9 * Q], seg=20, per=9), "head" + t, NECK); J("collar" + t, tube([at(L[0][0] - 1, L[0][1] - 3, 0.01), at(L[0][0] - 2, L[0][1] - 11, 0.01)], [17 * Q, 13 * Q], seg=10), "body", FURDK, "fur")
    J("beakL", tube([at(238, 217, 0.04), at(206, 214, 0.05), at(170, 202, 0.055), at(136, 192, 0.056)], [15 * Q, 11 * Q, 8.5 * Q, 3 * Q], seg=22, per=9), "headL", BEAK, "shell"); J("beakR", tube([at(372, 178, 0.055), at(384, 150, 0.075), at(403, 112, 0.085), at(420, 74, 0.088)], [15 * Q, 12 * Q, 9 * Q, 3 * Q], seg=22, per=9), "headR", BEAK, "shell")
    # one foot on the ground, one drawn up
    A("legL", tube([at(318, 400, -0.02), at(338, 440, -0.02), at(338, 480, -0.014), at(334, 512, 0.0)], [16 * Q, 11 * Q, 10 * Q, 11 * Q], seg=18, per=9), "legL", BEAK); foot(b, A, "L", "legL", (334, 514), (((272, 526), 0.03), ((304, 536), 0.07), ((368, 524), 0.05), ((362, 516), -0.05)), 0.0)
    A("legR", tube([at(362, 396, 0.03), at(384, 418, 0.03), at(384, 434, 0.034), at(340, 438, 0.05)], [16 * Q, 11 * Q, 10.5 * Q, 10 * Q], seg=18, per=9), "legR", BEAK); foot(b, A, "R", "legR", (338, 438), (((308, 472), 0.07), ((340, 468), 0.085), ((382, 462), 0.075)), 0.05)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.45 * smoothstep(376, 420, X(P)[:, 1]), FURDK, on=["ball"]); b.paint(lambda P: 0.45 * smoothstep(0.0, -0.05, P @ N), BEAKDK, on=["leg", "toe"])
    b.build(voxel=0.0058, smooth=4, band=0.003, wband=0.03)
    a = np.linspace(0, 2 * math.pi, 21)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot(u + 0.15, v - 0.35) < 0.36] = srgb("#FFFFFF"); return c
    pair = lambda P: (lambda: L_.eyes(b, k, B, P, (0.0165, 0.0185), EYE, look, FUR, rimwide=1.02, cut=(0.12, 0.5), shut=1.1, lw=0.3, lift=0.007)); many(k, [pair([(at(247, 207, 0.03), N * 0.92 - E * 0.3 + UP * 0.1), (at(247, 207, 0.03), -N * 0.92 - E * 0.3 + UP * 0.1)]), pair([(at(386, 168, 0.0), N * 0.72 + E * 0.66 + UP * 0.1), (at(352, 160, 0.0), N * 0.84 - E * 0.3 + UP * 0.42)])]); k.export(out)


if __name__ == "__main__":
    doduo(*args())
