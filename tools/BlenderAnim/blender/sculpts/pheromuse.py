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

# The white of its head, its antennae, its breast and its knees and the cream of its limbs and its belly are two tones, and
# so are the gold of its shell and that of its caps and bracers: its shiny has each in another colour
IVORY = ("#A5A2A2", "#EAE8E4", "#F8F7F4")                       # shade, coat, light
CREAM = ("#94826A", "#D8C9AE", "#E9DDC6")
SKIN, FLESH = "#EAE8E4", "#D5C6AB"
DOWN = ("#A9A8B8", "#E0E0E8", "#F4F4F8")
GOLD = ("#D8BF72", "#EFE2AA", "#9A7C3C")                        # as tone takes it: coat, light, shade
CAP = ("#F1BB72", "#FFDDA2", "#AC7A46")
EYEGOLD, EYEDEEP, INK, LID = "#F0B63E", "#A8561A", "#2A2024", "#5E4334"


def piece(b, name, pts, radii, bone, tones=IVORY, mirror=False, seg=16, per=5, flat=None, surface="shell"):
    """A plate of a jointed limb: a loose round tube with rounded ends, lit from above; flat: (axis, share) squashes it."""
    V, F = tube(pts, radii, seg=seg, per=per)
    if flat:
        c = unit(*flat[0]); L = spline(pts, per=8); q = L[((V[:, None] - L[None]) ** 2).sum(2).argmin(1)]; V = V - np.outer(((V - q) @ c) * (1 - flat[1]), c)
    V, F = outward((V, F)); b.add(name, (V, F), None, bone, tint=ex.lit(V, F, tones), fuse=False, mirror=mirror, surface=surface)


def gold(b, name, shape, bone, mirror=False, metal=GOLD):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=tone(V, F, metal), fuse=False, mirror=mirror, surface="metal")


# ==== the body: plates over a slender frame ========================================================================================
def add_body(b):
    # a dancer's stand: broad above, a waist like a wasp's, the hip out over the leg that bears it
    V, F = tube([(-0.004, 0.006, 0.585), (-0.006, 0.006, 0.618), (-0.003, 0.004, 0.652), (0, 0.004, 0.684), (0, 0.002, 0.712), (0, 0.002, 0.75)], [0.04, 0.0505, 0.0395, 0.0315, 0.033, 0.034], seg=24)
    b.add("trunk", (V, F), FLESH, "body")
    b.add("crotch", ell((-0.004, 0.004, 0.581), (0.034, 0.035, 0.03)), FLESH, "body")
    b.add("neck", tube([(0, 0.006, 0.76), (0, 0.0, 0.81), (0, -0.006, 0.86)], [0.025, 0.0178, 0.021]), FLESH, "head")
    def lay(name, c, r, mirror=False, rot=(0, 0, 0), sub=3, deform=None):
        V, F = ell(c, r, rot=rot, sub=sub, deform=deform); b.add(name, (V, F), None, "body", tint=ex.lit(V, F, IVORY), fuse=False, mirror=mirror, surface="shell")
    lay("chest", (0, -0.002, 0.752), (0.06, 0.04, 0.045), sub=4, deform=lambda V: V * np.stack([1 + 0.26 * V[:, 2], 1 + 0 * V[:, 2], 1 + 0 * V[:, 2]], 1))
    lay("breast", (0.027, -0.019, 0.75), (0.0325, 0.022, 0.031), True)
    lay("midriff", (0, -0.0125, 0.708), (0.034, 0.0245, 0.026))
    # the gold under the breast at each side, and the thin gold line of its collar
    gold(b, "rib", lick([(0.03, -0.032, 0.716), (0.042, -0.02, 0.706), (0.049, 0.002, 0.712), (0.052, 0.02, 0.74)], [0.002, 0.0115, 0.0165, 0.005], (0.8, -0.5, 0), 0.6), "body", True, CAP)
    gold(b, "collar", tube([(0.076, -0.018, 0.792), (0.045, -0.04, 0.787), (0.0, -0.049, 0.768)], [0.0095, 0.0085, 0.0085], seg=8, per=4), "body", True, CAP)


def add_seams(b, tree):
    """The lines between the plates of its belly, and the crease of each hip."""
    at = sibling("cerberhound").caster(tree, lambda u, v: (np.array([u * 1.6, -0.5, v]), unit(-u * 1.8, 1, 0)))
    for i, P in enumerate(([(-0.03, 0.665), (0, 0.652), (0.026, 0.665)], [(-0.05, 0.638), (-0.036, 0.612), (-0.014, 0.578)], [(0.044, 0.638), (0.03, 0.612), (0.008, 0.578)])):
        b.add(f"seam{i}", cutout(at, so.stroke(P, 0.0066), 0.0022, 0.007, 0.01), CREAM[0], "body", fuse=False, surface="shell")


# the legs, hip, knee and ankle: on -X the one it stands on, on +X the one it sets out to the side
LEGS = ((1, (0.036, 0.004, 0.603), (0.092, -0.03, 0.372), (0.152, 0.004, 0.066)), (-1, (0.04, 0.004, 0.603), (0.062, -0.026, 0.372), (0.084, 0.012, 0.066)))


def add_legs(b):
    for s, *J in LEGS:
        m = np.array([s, 1, 1.0]); H, K, N = (np.array(q) * m for q in J); bone = "leg" + "LR"[s > 0]; t = "RL"[s < 0]
        def hip(P, nb, bi, bone=bone):
            """The export's joint stands under these hips: over it the thigh is the body's."""
            w = np.zeros((len(P), nb)); g = smoothstep(0.575, 0.485, P[:, 2]); w[:, bi[bone]] = g; w[:, bi["body"]] = 1 - g; return w
        d = K - H; e = N - K; u = unit(*d); v = unit(*e); o = unit(0.5 * s, -1, 0)
        piece(b, "thigh" + t, [H, H + d * 0.22, H + d * 0.55, H + d * 0.86, K - u * 0.012], [0.033, 0.0365, 0.0285, 0.0185, 0.0125], hip, CREAM, per=6)
        # the knee: a ball in a socket, a cap before it, and the shin's own flared cup under it
        V, F = ell(K, (0.0185, 0.0185, 0.0185), sub=3); b.add("ball" + t, (V, F), None, bone, tint=ex.lit(V, F, ("#6E5F4C", "#A08F76", "#B9A88E")), fuse=False, surface="shell")
        piece(b, "kneecap" + t, [K + o * 0.013 + (0, 0, 0.021), K + o * 0.0165, K + o * 0.013 - (0, 0, 0.018)], [0.01, 0.0145, 0.008], bone, IVORY, flat=(o, 0.62), seg=12)
        piece(b, "shin" + t, [K + v * 0.014, K + v * 0.04, K + e * 0.34, K + e * 0.68, N + (0, 0, 0.014)], [0.0175, 0.0255, 0.0215, 0.015, 0.0112], bone, CREAM, per=6)
        piece(b, "ankle" + t, [N + (0, 0, 0.014), N - (0, 0, 0.006)], [0.0165, 0.0145], bone, CREAM)
        # the foot on its point, turned a little out, the heel a spike
        f = unit(0.16 * s, -1, 0); T = [N, N + f * 0.03 - (0, 0, 0.026), N + f * 0.066 - (0, 0, 0.0495), N + f * 0.1 - (0, 0, 0.0605)]
        piece(b, "foot" + t, T, [0.0155, 0.0185, 0.0165, 0.005], bone, CREAM); piece(b, "toe" + t, [T[1] * 0.45 + T[2] * 0.55 + (0, 0, 0.001), T[2] + (0, 0, 0.001), T[3] + f * 0.003], [0.0178, 0.0175, 0.0055], bone, IVORY)
        piece(b, "heel" + t, [N + (0, 0.008, -0.008), N + (0, 0.014, -0.035), N + (0, 0.012, -0.06)], [0.0135, 0.009, 0.0062], bone, CREAM, seg=8)


# the arms, shoulder, elbow and wrist: on -X held away from it, on +X bent
ARMS = ((1, (0.079, 0.0, 0.772), (0.13, 0.006, 0.655), (0.139, -0.056, 0.548)), (-1, (0.079, 0.0, 0.772), (0.122, 0.0, 0.66), (0.186, -0.05, 0.568)))


def add_arms(b):
    for s, *J in ARMS:
        m = np.array([s, 1, 1.0]); SH, EL, WR = (np.array(q) for q in J); bone = "arm" + "LR"[s > 0]; t = "RL"[s < 0]
        Q = lambda *P: [np.array(p) * m for p in P]
        piece(b, "upper" + t, Q(SH, SH * 0.5 + EL * 0.5, EL), [0.022, 0.0195, 0.0145], bone, CREAM)
        V, F = ell(EL * m, (0.0165,) * 3, sub=3); b.add("elbow" + t, (V, F), None, bone, tint=ex.lit(V, F, ("#6E5F4C", "#A08F76", "#B9A88E")), fuse=False, surface="shell")
        d = WR - EL; piece(b, "fore" + t, Q(EL + d * 0.12, EL + d * 0.35, WR), [0.0165, 0.0222, 0.0135], bone, CREAM)
        # the gold bracer down its outer side, its upper end a point past the elbow
        o = unit(0.95, -0.3, 0.12); P = Q(EL + d * -0.24 + o * 0.03, EL + d * 0.06 + o * 0.0165, EL + d * 0.42 + o * 0.0125, EL + d * 0.88 + o * 0.0075)
        gold(b, "bracer" + t, lick(P, [0.002, 0.021, 0.0255, 0.015], o * m, 0.62), bone, False, CAP)
        # the hand: a palm and four long fingers, relaxed
        l = unit(*d) * (1, 0.6, 1); piece(b, "palm" + t, Q(WR, WR + l * 0.032), [0.0155, 0.0178], bone, CREAM, flat=((1, 0, 0), 0.75))
        q = WR + l * 0.038
        for i, (y, L, c) in enumerate(((-0.019, 0.058, 0.02), (-0.007, 0.066, 0.012), (0.006, 0.06, 0.004))):
            p = q + (0, y, -0.004); piece(b, f"finger{i}" + t, Q(p - l * 0.01, p + l * L * 0.5 + (0.003, -0.006, 0), p + l * L + (-0.008, -0.004 - c * 0.3, 0)), [0.0088, 0.0082, 0.0028], bone, CREAM, seg=8, per=3)
        p = WR + (-0.01, -0.022, -0.012); piece(b, "thumb" + t, Q(p, p + (-0.008, -0.016, -0.018), p + (-0.01, -0.018, -0.042)), [0.0088, 0.0082, 0.0028], bone, CREAM, seg=8, per=3)
    # the gold cap of the shoulder
    V, F = ell((0.082, -0.004, 0.795), (0.041, 0.041, 0.03), rot=(0, 26, 0), sub=3); gold(b, "cap", (V, F), "body", True, CAP)


# ==== the veil of down ==============================================================================================================
VY = [(0.026, 0.8), (0.1, 0.735), (0.158, 0.61), (0.186, 0.465), (0.198, 0.32), (0.218, 0.19), (0.262, 0.095), (0.322, 0.044)]        # its middle line down the back
VX = [0.0, 0.002, 0.01, 0.024, 0.044, 0.07, 0.106, 0.152]
VW = [0.098, 0.138, 0.164, 0.18, 0.187, 0.182, 0.164, 0.138]                                                                            # half its width
VD = [0.066, 0.12, 0.152, 0.156, 0.142, 0.115, 0.075, 0.035]                                                                             # how far its two sides come forward


def veil_at(u, s, out=0.0):
    """Places on the veil: u across it from its +X edge to its -X one, s down it, 0 the shoulders and 1 the ground."""
    u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); q = np.clip(s, -0.05, 1.25); t = np.linspace(0, 1, len(VY)); f = lambda v: np.interp(q, t, v) + np.where(q > 1, (q - 1) * (v[-1] - v[-2]) * 7, 0)
    y, z, x, w, d = f([p[0] for p in VY]), f([p[1] for p in VY]), f(VX), f(VW), f(VD); z = np.maximum(z, 0.03 + 0.05 * np.clip(q - 1.02, 0, 1) * 6)
    a = (0.5 - u) * 2; g = a * math.radians(98); wave = 0.007 * np.sin(u * 23 + s * 5) * smoothstep(0.1, 0.6, s)
    return np.stack([x + (w + out) * np.sin(g) / math.sin(math.radians(98)) * (1 + 0.0 * a), y + out * np.cos(g) + wave - d * (1 - np.cos(g)), z], -1)


def add_veil(b):
    c = lambda v: (lambda u: v + 0 * u); edge = lambda mid, side: (lambda u: mid + (side - mid) * np.abs(2 * u - 1) ** 1.6)
    tier(b, "veil", veil_at, 7, c(0.0), edge(1.1, 0.92), "body", DOWN, deep=0.14, bump=0.014, thick=0.022, per=12, nv=17, seed=4, sway=0.35, mix=0.5, sharp=1.0, jitter=0.35, tilt=-1)
    # over it two falls of the same down, broad and few, their hems alone in locks
    for i, (n, top, mid, side, seed) in enumerate(((6, 0.26, 0.86, 0.7, 9), (6, 0.0, 0.58, 0.42, 21))):
        tier(b, f"row{i}", lambda u, s, o=0.009 + 0.005 * i: veil_at(u, s, o), n, c(top), edge(mid, side), "body", DOWN, deep=0.3, bump=0.012, rise=0.014, thick=0.018, per=10, nv=9, seed=seed, sway=0.8, mix=0.5, jitter=0.4, tilt=-1)
    def down(name, P, R, axis, f):
        V, F = lick(P, R, axis, f); b.add(name, (V, F), None, "body", tint=ex.lit(V, F, DOWN), fuse=False, surface="fur")
    # the fur of its two edges, clump over clump
    for i, (s, side, L, r) in enumerate(((0.86, 1, 0.12, 0.026), (0.7, 1, 0.15, 0.031), (0.54, 1, 0.16, 0.033), (0.38, 1, 0.155, 0.032), (0.22, 1, 0.14, 0.029), (0.74, -1, 0.13, 0.028), (0.55, -1, 0.15, 0.031), (0.36, -1, 0.14, 0.03), (0.2, -1, 0.12, 0.027))):
        u = 0.03 if side > 0 else 0.97; p = veil_at(u, s); q = veil_at(u, s + 0.12); d = unit(*(q - p)); o = np.array([side, 0, 0.0])
        down(f"edge{i}", [p - d * 0.035 - o * 0.006, p + d * L * 0.3 + o * 0.006, p + d * L * 0.68 + o * 0.01, p + d * L + o * 0.034], [r * 0.18, r, r * 0.7, 0.0015], (0.75 * side, -0.65, 0), 0.62)
    # the train: long blades that sweep away to +X and turn up at their ends
    for i, (u, L, r, x, h) in enumerate(((0.12, 0.2, 0.034, 0.95, 0.06), (0.3, 0.2, 0.036, 0.72, 0.05), (0.48, 0.18, 0.034, 0.5, 0.055), (0.66, 0.16, 0.031, 0.28, 0.045), (0.84, 0.13, 0.027, 0.0, 0.04))):
        p = veil_at(u, 0.93); d = unit(x, 1, 0)
        down(f"train{i}", [p + d * 0.004 + (0, 0, 0.004), p + d * L * 0.4 + (0, 0, -0.006), p + d * L * 0.8 + (0, 0, 0.004), p + d * L + (0, 0, h)], [r * 0.3, r, r * 0.72, 0.0015], (0, 0.1, 1), 0.7)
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


EYE = [(-1.0, -0.26), (-0.62, 0.42), (-0.05, 0.76), (0.52, 0.78), (1.04, 0.42), (0.84, -0.22), (0.4, -0.7), (-0.15, -0.86), (-0.7, -0.68)]


def pheromuse(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b); add_legs(b); add_arms(b); add_head(b); tree = b.skin(0.0052)
    add_seams(b, tree); add_veil(b); add_shell(b)
    b.build(voxel=0.0052, smooth=4, band=0.005, wband=0.03)
    iris = lambda u, v: ramp(np.hypot((u + 0.02) * 0.8, v * 1.0 + 0.1), [(0.0, EYEDEEP), (0.3, "#C97A22"), (0.62, EYEGOLD), (1.0, "#F6CB62")])
    ex.eyes_of(b, tree, H + (0.036, -0.054, -0.002), (0.5, -0.86, 0.02), (0.0315, 0.0245), EYE,
               [(None, iris, None), (so.oval(0.15, 0.56, (0.0, -0.06), n=12), "#3A1C0E", None), (so.oval(0.15, 0.2, (0.26, 0.26), n=10), "#FFFFFF", None)], LID,
               brow=(0.3, 0.5), line=0.24, fine=0.007, rim=1.1, lashes=([(-0.72, 0.4), (-0.36, 0.68), (0.1, 0.87), (0.62, 0.84), (1.24, 0.6)], 0.0042))
    k.export(out)


if __name__ == "__main__":
    pheromuse(*args())
