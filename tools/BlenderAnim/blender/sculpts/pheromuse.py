# Pheromuse (No. 2795 of our own, grown from Pheromosa) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pheromuse.py -- <the export's Pheromuse.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2795-Pheromuse.jpg) and its three views: Pheromosa's white dancer grown
# taller and jointed like ivory armour, on long legs that end in pointed heeled feet; the wings behind it become what a
# player must see first, a veil of white down that falls from its shoulders to the ground and trails there; over the veil a
# shell of four lapped plates of pale gold, gold on its shoulders and forearms; two long antennae that arch back over it
# all and curl, a frond at the root of each; amber eyes slanted up under a dark lash.
# `piece` (one plate of a jointed limb, lit from above) serves the rest of its lot through sibling("pheromuse").
# Joints: body (0, 0, 0.616), arm (0.03, 0, 0.75), head (0, 0, 0.762), leg (0.025, 0, 0.515).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, srgb, unit, spline, smoothstep, inside, outward, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick, cutout = sibling("kirinine").lick, sibling("totemsight").cutout
tone = sibling("guillotyne").tone
hg, so, ex = sibling("huggrizzle"), sibling("somnarna"), sibling("excavabbit")
tier = hg.tier

IVORY = ("#86837F", "#CFCCC4", "#E6E4DD")                       # shade, coat, light
SKIN = "#D1CEC6"
DOWN = ("#9D9BA9", "#D6D6DD", "#EAE9EC")
GOLD = ("#D9BC74", "#F2E2AE", "#94763A")                        # as tone takes it: coat, light, shade
AMBER, AMBERL, INK = "#D07A1E", "#F2B648", "#2A2024"


def piece(b, name, pts, radii, bone, tones=IVORY, mirror=False, seg=16, per=5, flat=None, surface="shell"):
    """A plate of a jointed limb: a loose round tube with rounded ends, lit from above; flat: (axis, share) squashes it."""
    V, F = tube(pts, radii, seg=seg, per=per)
    if flat:
        c = unit(*flat[0]); L = spline(pts, per=8); q = L[((V[:, None] - L[None]) ** 2).sum(2).argmin(1)]; V = V - np.outer(((V - q) @ c) * (1 - flat[1]), c)
    V, F = outward((V, F)); b.add(name, (V, F), None, bone, tint=ex.lit(V, F, tones), fuse=False, mirror=mirror, surface=surface)


def gold(b, name, shape, bone, mirror=False):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=tone(V, F, GOLD), fuse=False, mirror=mirror, surface="metal")


# ==== the body: plates over a slender frame ========================================================================================
def add_body(b):
    b.add("trunk", tube([(0, 0.002, 0.565), (0, 0.002, 0.6), (0, 0.002, 0.65), (0, 0.002, 0.7), (0, 0.002, 0.75)], [0.05, 0.056, 0.04, 0.042, 0.052], seg=24), SKIN, "body")
    b.add("crotch", ell((0, 0.0, 0.55), (0.036, 0.036, 0.03)), SKIN, "body")
    b.add("neck", tube([(0, 0.006, 0.76), (0, 0.0, 0.81), (0, -0.006, 0.86)], [0.027, 0.0215, 0.024]), SKIN, "head")
    e = lambda c, r, **kw: ell(c, r, sub=4, **kw)
    def lay(name, c, r, mirror=False, rot=(0, 0, 0), sub=3, deform=None):
        V, F = ell(c, r, rot=rot, sub=sub, deform=deform); b.add(name, (V, F), None, "body", tint=ex.lit(V, F, IVORY), fuse=False, mirror=mirror, surface="shell")
    lay("chest", (0, -0.002, 0.745), (0.062, 0.042, 0.05), sub=4, deform=lambda V: V * np.stack([1 + 0.22 * V[:, 2], 1 + 0 * V[:, 2], 1 + 0 * V[:, 2]], 1))
    lay("breast", (0.027, -0.019, 0.744), (0.034, 0.0225, 0.033), True)
    # the gold under the breast at each side, and the thin gold line of its collar
    gold(b, "rib", lick([(0.037, -0.03, 0.706), (0.048, -0.017, 0.7), (0.055, 0.004, 0.71), (0.055, 0.02, 0.738)], [0.002, 0.0125, 0.0175, 0.005], (0.8, -0.5, 0), 0.6), "body", True)
    gold(b, "collar", tube([(0.076, -0.018, 0.792), (0.045, -0.04, 0.787), (0.0, -0.049, 0.768)], [0.0095, 0.0085, 0.0085], seg=8, per=4), "body", True)


def add_seams(b, tree):
    """The lines between the plates of its belly, and the crease of each hip."""
    at = sibling("cerberhound").caster(tree, lambda u, v: (np.array([u * 1.6, -0.5, v]), unit(-u * 1.8, 1, 0)))
    for i, P in enumerate(([(-0.034, 0.676), (0, 0.664), (0.034, 0.676)], [(-0.034, 0.64), (0, 0.625), (0.034, 0.64)], [(-0.05, 0.606), (-0.034, 0.58), (-0.012, 0.545)], [(0.05, 0.606), (0.034, 0.58), (0.012, 0.545)])):
        b.add(f"seam{i}", cutout(at, so.stroke(P, 0.0062), 0.0022, 0.007, 0.01), IVORY[0], "body", fuse=False, surface="shell")


def add_legs(b):
    H, K, N = np.array((0.034, 0.002, 0.572)), np.array((0.064, -0.022, 0.305)), np.array((0.09, 0.004, 0.066))
    d = K - H; piece(b, "thigh", [H, H + d * 0.35, H + d * 0.72, K + (0, 0, 0.022)], [0.034, 0.0385, 0.03, 0.021], "leg{s}", mirror=True)
    piece(b, "knee", [K + (0, -0.003, 0.02), K + (0, -0.005, -0.012)], [0.0225, 0.0215], "leg{s}", mirror=True)
    d = N - K; piece(b, "shin", [K + (0.0, 0.0, -0.02), K + d * 0.3, K + d * 0.65, N + (0, 0, 0.012)], [0.02, 0.0265, 0.0195, 0.0155], "leg{s}", mirror=True)
    piece(b, "ankle", [N + (0, 0, 0.012), N + (0, 0, -0.006)], [0.0185, 0.017], "leg{s}", mirror=True)
    # the foot on its point, the heel a spike
    T = [N + (0, 0.0, 0.0), N + (0.003, -0.03, -0.026), N + (0.006, -0.064, -0.05), N + (0.008, -0.094, -0.0605)]
    piece(b, "foot", T, [0.0165, 0.0195, 0.0165, 0.005], "leg{s}", mirror=True)
    piece(b, "heel", [N + (0, 0.008, -0.008), N + (0, 0.014, -0.035), N + (0, 0.012, -0.06)], [0.0145, 0.0095, 0.0062], "leg{s}", mirror=True, seg=8)


SH, EL, WR = np.array((0.079, 0.0, 0.772)), np.array((0.126, 0.004, 0.655)), np.array((0.137, -0.052, 0.545))


def add_arms(b):
    piece(b, "upper", [SH, SH * 0.5 + EL * 0.5, EL], [0.0235, 0.022, 0.0175], "arm{s}", mirror=True)
    piece(b, "elbow", [EL + (0, 0, 0.007), EL - (0, 0, 0.007)], [0.02, 0.02], "arm{s}", mirror=True)
    d = WR - EL; piece(b, "fore", [EL + d * 0.05, EL + d * 0.35, WR], [0.0175, 0.0235, 0.0145], "arm{s}", mirror=True)
    # the gold bracer down its outer side, its upper end a point past the elbow
    o = unit(0.95, -0.3, 0.12); P = [EL + d * -0.24 + o * 0.03, EL + d * 0.06 + o * 0.0165, EL + d * 0.42 + o * 0.0125, EL + d * 0.88 + o * 0.0075]
    gold(b, "bracer", lick(P, [0.002, 0.021, 0.0255, 0.015], o, 0.62), "arm{s}", True)
    # the hand: a palm and four long fingers, relaxed
    piece(b, "palm", [WR, WR + (0.0, -0.012, -0.03)], [0.0165, 0.0185], "arm{s}", mirror=True, flat=((1, 0, 0), 0.75))
    q = WR + (0.0, -0.014, -0.036)
    for i, (y, L, c) in enumerate(((-0.019, 0.058, 0.02), (-0.007, 0.066, 0.012), (0.006, 0.06, 0.004))):
        p = q + (0, y, -0.004); piece(b, f"finger{i}", [p + (0, 0, 0.01), p + (0.003, -0.006, -L * 0.5), p + (-0.008, -0.004 - c * 0.3, -L)], [0.0088, 0.0082, 0.0028], "arm{s}", mirror=True, seg=8, per=3)
    p = WR + (-0.01, -0.022, -0.012); piece(b, "thumb", [p, p + (-0.008, -0.016, -0.018), p + (-0.01, -0.018, -0.042)], [0.0088, 0.0082, 0.0028], "arm{s}", mirror=True, seg=8, per=3)
    # the gold cap of the shoulder
    V, F = ell((0.082, -0.004, 0.795), (0.041, 0.041, 0.03), rot=(0, 26, 0), sub=3); gold(b, "cap", (V, F), "body", True)


# ==== the veil of down ==============================================================================================================
VY = [(0.026, 0.8), (0.1, 0.735), (0.158, 0.61), (0.186, 0.465), (0.198, 0.32), (0.218, 0.19), (0.262, 0.095), (0.322, 0.044)]        # its middle line down the back
VX = [0.0, 0.0, 0.003, 0.01, 0.022, 0.038, 0.056, 0.076]
VW = [0.098, 0.136, 0.158, 0.168, 0.17, 0.164, 0.15, 0.13]                                                                             # half its width
VD = [0.066, 0.12, 0.152, 0.156, 0.142, 0.115, 0.075, 0.035]                                                                             # how far its two sides come forward


def veil_at(u, s, out=0.0):
    """Places on the veil: u across it from its +X edge to its -X one, s down it, 0 the shoulders and 1 the ground."""
    u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); q = np.clip(s, -0.05, 1.25); t = np.linspace(0, 1, len(VY)); f = lambda v: np.interp(q, t, v) + np.where(q > 1, (q - 1) * (v[-1] - v[-2]) * 7, 0)
    y, z, x, w, d = f([p[0] for p in VY]), f([p[1] for p in VY]), f(VX), f(VW), f(VD); z = np.maximum(z, 0.03 + 0.05 * np.clip(q - 1.02, 0, 1) * 6)
    a = (0.5 - u) * 2; g = a * math.radians(98); wave = 0.007 * np.sin(u * 23 + s * 5) * smoothstep(0.1, 0.6, s)
    return np.stack([x + (w + out) * np.sin(g) / math.sin(math.radians(98)) * (1 + 0.0 * a), y + out * np.cos(g) + wave - d * (1 - np.cos(g)), z], -1)


def add_veil(b):
    c = lambda v: (lambda u: v + 0 * u); edge = lambda mid, side: (lambda u: mid + (side - mid) * np.abs(2 * u - 1) ** 1.6)
    tier(b, "veil", veil_at, 9, c(0.0), edge(1.1, 0.9), "body", DOWN, deep=0.16, bump=0.013, thick=0.022, per=10, nv=17, seed=4, sway=0.35, mix=0.4, sharp=1.1, jitter=0.4, tilt=-1)
    for i, (n, top, mid, side, seed) in enumerate(((8, 0.44, 0.93, 0.76, 9), (8, 0.26, 0.74, 0.58, 21), (8, 0.1, 0.55, 0.4, 33), (7, 0.0, 0.36, 0.24, 15))):
        tier(b, f"row{i}", lambda u, s, o=0.008 + 0.003 * i: veil_at(u, s, o), n, c(top), edge(mid, side), "body", DOWN, deep=0.42, bump=0.012, rise=0.012, thick=0.017, per=8, nv=8, seed=seed, sway=0.9, mix=0.45, jitter=0.45, tilt=-1)
    # locks that break its two edges, and the train's own curled ends
    for i, (s, side, L) in enumerate(((0.3, 1, 0.1), (0.46, 1, 0.11), (0.62, 1, 0.11), (0.78, 1, 0.1), (0.36, -1, 0.09), (0.54, -1, 0.1), (0.72, -1, 0.1))):
        u = 0.02 if side > 0 else 0.98; p = veil_at(u, s); d = unit(0.42 * side, -0.05, -1)
        b.add(f"edge{i}", lick([p + (0, 0.012, 0.03), p + d * L * 0.4, p + d * L * 0.78 + (0.004 * side, 0, 0), p + d * L * 0.9 + (0.022 * side, 0, 0.004)], [0.016, 0.021, 0.013, 0.0015], (0.3 * side, -1, 0), 0.5), DOWN[1], "body", fuse=False, surface="fur")
    for i, (u, L, c_) in enumerate(((0.24, 0.115, 2), (0.42, 0.13, 1), (0.6, 0.12, 2), (0.78, 0.1, 1))):
        p = veil_at(u, 0.95); d = unit((0.5 - u) * 0.9 + 0.12, 1, 0)
        b.add(f"train{i}", lick([p + (0, -0.03, 0.012), p + d * L * 0.45 + (0, 0, -0.008), p + d * L * 0.85 + (0, 0, 0.008), p + d * L * 0.98 + (0, 0, 0.05)], [0.022, 0.027, 0.018, 0.0015], (0, 0.1, 1), 0.7), DOWN[c_], "body", fuse=False, surface="fur")
    # the down that hangs over each upper arm
    for i, (x, y, L, w) in enumerate(((0.088, -0.026, 0.085, 0.017), (0.108, -0.012, 0.1, 0.0195), (0.118, 0.012, 0.105, 0.02), (0.108, 0.034, 0.1, 0.02))):
        p = np.array([x, y, 0.785]); d = unit(0.32, y * 3, -1)
        b.add(f"sleeve{i}", lick([p + (-0.012, 0, 0.008), p + d * L * 0.4 + (0.008, 0, 0), p + d * L * 0.8, p + d * L + (0.012, 0, 0)], [w * 0.7, w, w * 0.62, 0.0015], (1, y * 6, 0.2), 0.55), DOWN[1 + i % 2], "body", fuse=False, mirror=True, surface="fur")


# ==== the shell over it ==============================================================================================================
SY = [(0.032, 0.842), (0.088, 0.826), (0.146, 0.782), (0.192, 0.712), (0.216, 0.63), (0.222, 0.55), (0.212, 0.47)]
SW = [0.062, 0.102, 0.121, 0.12, 0.103, 0.068, 0.006]


def add_shell(b):
    L = spline([(0, *p) for p in SY], n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = np.cross(T, (1.0, 0, 0)); O *= np.sign(O[30] @ (0, 1, 0.3)); t = np.linspace(0, 1, 60); W = np.interp(t, np.linspace(0, 1, 7), SW)
    W[:] = spline([(q, i, 0) for i, q in enumerate(SW)], n=60)[:, 0]
    def at(u, s, lift):
        g = lambda M: np.stack([np.interp(s, t, M[:, i]) for i in range(3)], -1); a = (2 * u - 1); w = np.maximum(np.interp(s, t, W), 0.004)
        return g(L) + np.array([1.0, 0, 0]) * (a * w)[..., None] + g(O) * (lift - w * 0.62 * np.abs(a) ** 2.2)[..., None]
    cut = [0.0, 0.27, 0.51, 0.74, 1.0]
    for i in range(4):
        def f(u, v, i=i):
            a = np.abs(2 * u - 1); end = cut[i + 1] + (0.05 * (1 - a ** 2) if i < 3 else 0.0); st = max(cut[i] - 0.03, 0); s = st + (end - st) * v
            return at(u, s, 0.004 + 0.017 * v * (i < 3) + 0.004 * (i == 3))
        gold(b, f"plate{i}", sheet(f, 25, 9, 0.014), "body"); U = np.linspace(0.01, 0.99, 21)
        if i < 3:
            gold(b, f"lip{i}", tube(f(U, np.ones(21)), [0.0078] * 21, seg=8, per=1), "body")
    gold(b, "yoke", tube([(0.085, 0.02, 0.82), (0.052, 0.036, 0.846), (0, 0.044, 0.85), (-0.052, 0.036, 0.846), (-0.085, 0.02, 0.82)], [0.012, 0.014, 0.014, 0.014, 0.012], seg=10, per=4), "body")


# ==== the head =======================================================================================================================
H, HR = np.array([0, -0.02, 0.902]), np.array([0.07, 0.066, 0.064])


def skull(V):
    """Wide and full above, drawn down and forward to a small chin."""
    d = np.clip(-V[:, 2], 0, 1); V = V.copy(); V[:, 0] *= 1 - 0.5 * d ** 1.25; V[:, 1] = V[:, 1] * (1 - 0.34 * d ** 1.3) - 0.24 * d ** 1.2; V[:, 0] *= 1 + 0.07 * np.clip(V[:, 2], 0, 1); return V


def add_head(b):
    b.add("skull", ell(H, HR, deform=skull), SKIN, "head"); b.paint(lambda P: 0.35 * smoothstep(0.93, 0.97, P[:, 2]), IVORY[2], on=["skull"])
    for s in (1,):
        P = np.array([(0.022, -0.052, 0.955), (0.034, -0.044, 0.996), (0.058, 0.0, 1.036), (0.084, 0.062, 1.044), (0.104, 0.118, 1.012), (0.112, 0.152, 0.955), (0.114, 0.184, 0.905), (0.12, 0.228, 0.89), (0.126, 0.262, 0.91), (0.122, 0.262, 0.94)])
        piece(b, "antenna", P, [0.0115, 0.0125, 0.0135, 0.014, 0.014, 0.0135, 0.013, 0.0125, 0.011, 0.004], "head", mirror=True, seg=10, per=4)
        # the frond at its root: three leaflets that turn outward
        for i, (t, L) in enumerate(((0.35, 0.05), (0.75, 0.058), (1.15, 0.055))):
            p = spline(P, per=20)[int(t * 20)]; d = unit(0.8, -0.15, 0.75)
            b.add(f"frond{i}", lick([p, p + d * L * 0.4 + (0.004, 0, -0.004), p + d * L * 0.8, p + d * L + (0.008, 0, -0.01)], [0.007, 0.0095, 0.0085, 0.002], (0.3, -1, 0.1), 0.7), IVORY[1], "head", fuse=False, mirror=True, surface="shell")


EYE = [(-1.0, -0.36), (-0.6, 0.36), (0.0, 0.8), (0.55, 0.8), (1.04, 0.44), (0.84, -0.2), (0.4, -0.7), (-0.15, -0.88), (-0.7, -0.74)]


def pheromuse(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b); add_legs(b); add_arms(b); add_head(b); tree = b.skin(0.0052)
    add_seams(b, tree); add_veil(b); add_shell(b)
    b.build(voxel=0.0052, smooth=4, band=0.005, wband=0.03)
    iris = lambda u, v: ramp(np.hypot(u + 0.05, v * 1.05 + 0.1), [(0.0, "#8A4210"), (0.35, AMBER), (0.85, AMBERL)])
    ex.eyes_of(b, tree, H + (0.036, -0.054, -0.004), (0.5, -0.86, 0.02), (0.03, 0.0215), EYE,
               [(None, "#F6EBD6", None), (so.oval(0.62, 0.84, (0.04, -0.06), n=20), iris, None), (so.oval(0.17, 0.52, (0.04, -0.08), n=12), "#1A0E0A", None), (so.oval(0.15, 0.18, (0.24, 0.22), n=10), "#FFFFFF", None)], INK,
               brow=(0.3, 0.5), line=0.3, fine=0.007, rim=1.14, lashes=([(-1.1, -0.36), (-0.62, 0.44), (0.0, 0.9), (0.62, 0.9), (1.32, 0.76)], 0.0068))
    k.export(out)


if __name__ == "__main__":
    pheromuse(*args())
