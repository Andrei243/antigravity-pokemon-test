# Magmar (No. 126) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/magmar.py -- <the export's Magmar.glb> <out.glb>
# From its two pictures: a fire-breathing duck. Two great red lobes of brow with a flame on each, half-shut eyes under
# them, a yellow bill open on a pink tongue; a black ring at the throat; a barrel of a body, red above and yellow below
# where the two meet in flames; yellow balls for shoulders and thighs, red sleeves torn into scales, long white claws on
# spread hands; black ankles, red feet; red spikes down its back; and a thick yellow tail that sweeps out to its left and
# burns at the end with a flame as tall as its body.
# V(X, Y, D) is a place as the front camera sees it, in the picture's own pixels, D its depth away.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, inside, smoothstep, unit, srgb, spline, outward, args, sibling

el = sibling("electivire"); g = el.g; ramp = el.ramp; eyes5 = el.eyes5; claw = el.claw; ring = el.ring; ease = el.ease; poly = el.poly
Flame = sibling("ponyta").Flame

RED, REDDK, YELLOW, YELLOWDK, BLACK = "#D5302E", "#9E1F24", "#DDB92A", "#B08C1E", "#20272F"
BILL, BILLDK, MOUTH, INK = "#E0A83C", "#B97F26", "#D57A78", "#17131A"
Q = 0.00194
R_, A_ = np.array([0.853, 0.522, 0]), np.array([-0.522, 0.853, 0])
V = lambda X, Y, D=0.0: R_ * (X - 300) * Q + A_ * D + np.array([0, 0, (503 - Y) * Q])


def seen(O, edge=0.003, near=0.0):
    """A field of colour whose outline is the picture's, on what faces the front camera."""
    m = poly(O, lambda X, Y: ((X - 300) * Q, (503 - Y) * Q), edge)
    return lambda P: m(np.stack([P[:, 1], P @ R_, P[:, 2]], 1)) * (P @ A_ < near)


HC = np.array([0, -0.03, 0.592])


def add_body(b):
    A = lambda n, s, c=RED, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("barrel", ell((0, 0.0, 0.32), (0.152, 0.145, 0.145)))
    A("breast", ell((0, 0.008, 0.42), (0.126, 0.112, 0.11)))
    A("neck", tube([(0, 0.0, 0.47), (0, -0.012, 0.55)], [0.07, 0.064]), RED, "head")
    A("rump", ell((0, 0.075, 0.25), (0.1, 0.1, 0.085)), YELLOW)
    for s, tag, y in ((1, "R", 0.022), (-1, "L", -0.03)):
        A("thigh" + tag, ell((0.148 * s, y - 0.004, 0.25), (0.078, 0.083, 0.087)), YELLOW, "leg" + tag, fuse=False, surface="skin")
        A("ankle" + tag, tube([(0.158 * s, y - 0.01, 0.19), (0.166 * s, y - 0.004, 0.13), (0.17 * s, y - 0.006, 0.08)], [0.036, 0.0355, 0.041], seg=18), BLACK, "leg" + tag, fuse=False, surface="leather")
        A("foot" + tag, ell((0.178 * s, y - 0.045, 0.046), (0.058, 0.088, 0.05)), RED, "leg" + tag)
        for i, q in enumerate((-0.028, 0.03)):
            A(f"toe{tag}{i}", ell((0.182 * s + q, y - 0.108, 0.032), (0.03, 0.04, 0.032)), RED, "leg" + tag)
            claw(b, f"toeclaw{tag}{i}", "leg" + tag, (0.182 * s + q * 1.05, y - 0.132, 0.036), (q * 6 + 0.1 * s, -1, -0.02), 0.075, 0.0185, droop=0.32)
        A("shoulder" + tag, ell((0.132 * s, -0.012 if s > 0 else -0.03, 0.452), (0.063, 0.063, 0.063), sub=4), YELLOW, "arm" + tag, fuse=False, surface="skin")
    # yellow below, and the flames where it meets the red: the picture's near side, and a rule for the rest
    O = [(200, 340), (243, 352), (262, 348), (263, 330), (260, 318), (276, 306), (281, 291), (292, 289), (291, 300), (303, 318), (306, 332), (302, 348), (311, 362), (310, 375), (320, 371), (322, 384), (334, 381), (339, 366), (352, 361), (358, 352), (356, 337), (349, 328), (358, 312), (352, 292), (357, 283), (366, 296), (373, 316), (376, 345), (420, 345), (420, 470), (200, 470)]
    b.paint(seen(O, near=0.02), YELLOW, on=["barrel", "breast", "rump"])
    b.paint(lambda P: inside(P[:, 2] - (0.262 + 0.022 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 6)), 0.003) * (P @ A_ > 0.0), YELLOW, on=["barrel", "rump"])
    b.paint(lambda P: 0.5 * inside(P[:, 2] - 0.2, 0.035), YELLOWDK, on=["barrel", "rump"])
    # the spikes down the back
    for i, (y, z, L, r, x) in enumerate(((0.09, 0.535, 0.1, 0.03, 0.045), (0.118, 0.44, 0.125, 0.036, -0.02), (0.14, 0.355, 0.12, 0.036, 0.03))):
        d = unit(0.55, 0.8, 0.22); p = np.array([x, y, z]); W, F = outward(tube([p - d * 0.03, p + d * L * 0.4, p + d * L], [r, r * 0.62, 0.0015], seg=14, per=4))
        b.add(f"spike{i}", (W, F), None, "body", tint=ramp(np.clip((W - p) @ d / L, 0, 1), [(0, REDDK), (1, "#B32A2A")]), fuse=False, surface="shell")


def add_tail(b):
    P = [(0.0, 0.08, 0.2), (0.06, 0.18, 0.125), (0.14, 0.25, 0.098), (0.225, 0.278, 0.118), (0.283, 0.27, 0.178), (0.312, 0.255, 0.25)]
    b.add("tail", tube(P, [0.085, 0.076, 0.062, 0.049, 0.036, 0.022], seg=20), YELLOW, "tail")
    d = unit(0.55, 0.12, 0.85); c = np.array([0.268, 0.275, 0.158]); b.paint(lambda P: inside(-((P - c) @ d) + 0.02 * np.abs(((P[:, 0] - P[:, 1]) * 22) % 2 - 1), 0.003) * (P[:, 0] > 0.2), RED, on=["tail"])


def add_head(b):
    A = lambda n, s, c=RED, **kw: b.add(n, s, c, "head", **kw)
    A("skull", ell(HC, (0.099, 0.1, 0.09)))
    A("jowl", ell(HC + (0, -0.01, -0.045), (0.085, 0.085, 0.055)))
    for s, tag in ((1, "R"), (-1, "L")):
        A("lobe" + tag, ell(HC + (0.0545 * s, -0.046, 0.072), (0.0715, 0.073, 0.066), rot=(0, -10 * s, 0), sub=4), fuse=False, surface="skin")
        A("crestspike" + tag, tube([HC + (0.075 * s, 0.05, 0.0), HC + (0.108 * s, 0.092, 0.022), HC + (0.128 * s, 0.12, 0.05)], [0.03, 0.018, 0.002], seg=12), fuse=False, surface="skin")
    b.add("collar", outward(tube([(0.07 * math.cos(t), -0.012 + 0.068 * math.sin(t), 0.512) for t in np.linspace(0, 2 * math.pi, 41)], [0.0165] * 41, seg=12, per=1)), BLACK, "head", fuse=False, surface="leather")
    # the bill: a broad upper half with its ridge run up between the eyes, the lower half dropped open
    def bill(name, c, r, tilt, col, up, wave):
        W, F = ell((0, 0, 0), (1, 1, 1), sub=4); t = np.clip(-W[:, 1], 0, 1); x = W[:, 0] * (1 - 0.42 * t ** 1.5) * r[0]; y = W[:, 1] * r[1]; z = W[:, 2] * r[2] * np.where(W[:, 2] * up > 0, 1.0, 0.35)
        z = z + wave * (np.abs(W[:, 0]) ** 2) * (1 - t) - 0.012 * t ** 2 * up; q = math.radians(tilt); P = np.stack([x, y * math.cos(q) - z * math.sin(q), y * math.sin(q) + z * math.cos(q)], 1) + HC + c
        b.add(name, outward((P, F)), None, "head", tint=ramp(np.clip(0.55 + 0.5 * W[:, 2] * up, 0, 1), [(0, BILLDK), (0.55, col), (1, "#EBC062")]), fuse=False, surface="shell")
    bill("billup", (0, -0.112, -0.036), (0.079, 0.079, 0.034), 7, BILL, 1, -0.018)
    bill("billlow", (0, -0.1, -0.084), (0.057, 0.066, 0.022), 24, BILL, -1, 0.012)
    A("tongue", ell(HC + (0, -0.104, -0.063), (0.043, 0.052, 0.016), rot=(16, 0, 0), sub=3), MOUTH, fuse=False, surface="skin")


def add_arms(b):
    """Sleeves of torn red scales out of the yellow shoulders, the hands spread wide."""
    for tag, P in (("L", [(-0.13, -0.03, 0.452), (-0.208, -0.064, 0.44), (-0.262, -0.112, 0.44), (-0.298, -0.166, 0.45)]), ("R", [(0.13, -0.012, 0.452), (0.205, -0.03, 0.435), (0.268, -0.072, 0.435), (0.315, -0.125, 0.45)])):
        s = 1 if tag == "R" else -1; bone = "arm" + tag; P = [np.array(p) for p in P]
        b.add("arm" + tag, tube(P, [0.042, 0.044, 0.041, 0.034], seg=18), RED, bone); d = unit(*(P[-1] - P[-2])); H = P[-1] + d * 0.018
        b.add("hand" + tag, ell(H, (0.045, 0.045, 0.036)), RED, bone)
        L = spline(P, n=30); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        for r, (i, m) in enumerate(((9, 8), (14, 8), (19, 8))):
            p, t = L[i], T[i]; a = unit(*np.cross(t, (0, 0, 1.0))); c = np.cross(a, t)
            for j in range(m):
                w = 2 * math.pi * (j + 0.5 * (r % 2)) / m; o = a * math.cos(w) + c * math.sin(w); q = p + o * 0.034
                b.add(f"scale{tag}{r}{j}", tube([q - t * 0.012, q + o * 0.013 - t * 0.008, q + o * 0.03 - t * 0.03], [0.0185, 0.0145, 0.003], seg=8), RED if j % 2 else "#C22A2B", bone)
        a = unit(*np.cross(d, (0, 0, 1.0))); c = np.cross(a, d)
        for i, (x, z, L_) in enumerate(((-0.9, 0.35, 0.088), (-0.3, 0.95, 0.095), (0.4, 0.9, 0.095), (0.95, 0.25, 0.088), (0.1, -1.0, 0.074))):
            o = unit(*(a * x + c * z)); claw(b, f"claw{tag}{i}", bone, H + o * 0.026 + d * 0.022, d * (0.9 if i < 4 else 0.4) + o * 0.62, L_, 0.0145, droop=0.04)


def add_fires(b):
    """Each a mesh of its own, so they are laid when the body is built."""
    # its flame: a mass that swells, leans and tears, orange at the root and yellow at its points
    f = Flame(b, "tailfire", (0.45, -0.86, 0.15), 0.6); B = np.array([0.312, 0.25, 0.235]); u = lambda a, z, o=0.0: B + R_ * a + A_ * o + np.array([0, 0, z])
    f.lick([u(0, 0), u(0.014, 0.055), u(0.02, 0.12), u(-0.008, 0.185), u(-0.034, 0.24), u(-0.02, 0.29), u(-0.05, 0.36)], [0.022, 0.058, 0.066, 0.05, 0.032, 0.019, 0.0015], "tail", (0.9, -0.05))
    for p, r, h in (([u(0.04, 0.06), u(0.075, 0.12), u(0.07, 0.18), u(0.102, 0.24)], [0.034, 0.033, 0.021, 0.0015], (0.75, 0.05)), ([u(-0.03, 0.05), u(-0.062, 0.1), u(-0.07, 0.15), u(-0.108, 0.205)], [0.034, 0.029, 0.018, 0.0015], (0.75, 0.05)), ([u(0.02, 0.17), u(0.04, 0.225), u(0.03, 0.268), u(0.058, 0.318)], [0.034, 0.025, 0.014, 0.0015], (0.45, 0.0))):
        f.lick(p, r, "tail", h)
    f.build(voxel=0.0085)
    # a small flame stands on each brow
    f = Flame(b, "browfire", (0.5, -0.86, 0.1), 0.62)
    for s in (1, -1):
        B = HC + np.array([0.068 * s, -0.012, 0.115]); u = lambda a, z: B + R_ * a + np.array([0, 0, z])
        f.lick([u(0.0, -0.01), u(-0.014, 0.03), u(-0.004, 0.062), u(0.017, 0.092), u(0.004, 0.142)], [0.028, 0.034, 0.024, 0.0155, 0.0015], "head", (0.6, -0.1))
        f.lick([u(-0.01, 0.02), u(-0.034, 0.045), u(-0.034, 0.066), u(-0.05, 0.094)], [0.022, 0.017, 0.0105, 0.0015], "head", (0.5, 0.0))
    f.build(voxel=0.0068)


EYE = [tuple(p[:2]) for p in spline(np.array([(-1.0, 0.5, 0), (-0.4, 0.62, 0), (0.3, 0.7, 0), (1.0, 0.78, 0), (0.95, 0.1, 0), (0.6, -0.55, 0), (0.0, -0.85, 0), (-0.55, -0.6, 0), (-0.9, -0.05, 0)], float), per=4, closed=True)]


def look(u, v):
    c = np.tile(srgb("#E9EAEE"), (len(u), 1)); c[np.hypot((u + 0.28) / 0.23, (v - 0.12) / 0.5) < 1] = srgb("#17131A"); c[v > 0.42 + 0.12 * u] = srgb("#17131A")
    return c


def magmar(src, out):
    k = Kit(src, coat="skin"); b = g.Bird(k)
    add_body(b); add_head(b); add_tail(b)
    b.build(voxel=0.0072, smooth=4, band=0.005, wband=0.03)
    p, n = HC + (0.051, -0.09, 0.004), unit(0.45, -1, -0.1)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.037, 0.0265), EYE, look, RED, INK, rim=INK, rimwide=1.13, cut=(0.14, 0.5), shut=0.9, lw=0.2)
    add_arms(b); arms = b.build(voxel=0.0078, smooth=2, band=0.005, wband=0.025, name="arms"); ease(arms, {"arm": 0.75})
    add_fires(b)
    k.export(out)


if __name__ == "__main__":
    magmar(*args())
