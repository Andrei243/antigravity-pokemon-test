# Calderon (No. 2219 of our own, grown from Magcargo) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calderon.py -- <the export's Calderon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2219-Calderon.jpg) and its three views: Magcargo's round shell grown
# into a small volcano: a cone of dark stone in buttresses, lava standing in the crater at its top and running down the
# cracks between them, on three strata that drape from the neck down round the back. The slug under it is a long
# puddle of bright orange lava with dark crust cooling on it, its head as wide as its neck, with two horns of stone lit
# at their tips, brows of stone over glowing eyes, a wide sullen mouth and a jowl hanging at each side.
# The skeleton: body (0, 0, 0.11), head (0, -0.035, 0.264), shell (0, 0.142, 0.264).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, on_ell, outward, tri, sibling, args

sl = sibling("slugma")                                      # the line's puddle of lava
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

LAVA, BRIGHT, DEEP, SHADE = "#E8592A", "#FB7A30", "#C2401F", "#A8341A"
CRUST, ROCK, ROCK2, ROCK3 = "#4A3630", "#4B4744", "#3A3533", "#5C5753"
SLAB, SLAB2, SLAB3, SLABL, BROW = "#5E4E46", "#4C3E38", "#362B27", "#75635A", "#836A5F"
PIT, ROCKL = "#231E1D", "#716A65"
GLOW, HOT, TIP = "#FF9416", "#FFB43C", "#FF9A34"                # the lava that runs is yellower than the lava it is
INK, IRIS, PALE = "#2E100A", "#FF9A2A", "#FFF0B4"

H, HR = np.array([0.0, -0.185, 0.43]), np.array([0.108, 0.105, 0.1])          # the head
CC = np.array([0.0, 0.15, 0.0])                                               # the volcano's axis


def jag(th, seed):
    return 0.5 * np.sin(3 * th + seed) + 0.3 * np.sin(5 * th + 2.1 * seed) + 0.2 * np.sin(8 * th + 0.7 * seed)


def add_slug(k):
    sl.puddle(k, "puddle", (0, 0.04, 0.032), 0.235, 0.33, 0.047, "body", colour=LAVA, n=6, amp=0.1)
    k.add("mound", ell((0, 0.09, 0.1), (0.2, 0.27, 0.105)), LAVA, "body")
    k.add("flank", ell((0, -0.005, 0.2), (0.166, 0.16, 0.2)), LAVA, "body")
    k.add("tail", tube([(0.02, 0.3, 0.06), (0.05, 0.38, 0.035), (0.085, 0.445, 0.02)], [0.07, 0.042, 0.017]), LAVA, "body")
    for i, (x, y, r) in enumerate(((0.19, -0.13, 0.045), (-0.19, -0.12, 0.045), (0.215, 0.12, 0.045), (-0.21, 0.16, 0.045), (0.13, 0.32, 0.045), (-0.1, 0.34, 0.05))):
        k.add(f"lump{i}", ell((x * 0.96, y * 0.97, 0.022), (r * 1.7, r * 1.7, r * 0.55)), LAVA, "body")
    # the column, as wide as the head, its breast full
    k.add("breast", ell((0, -0.185, 0.175), (0.128, 0.115, 0.155)), LAVA, "body")
    k.add("neck", tube([(0, -0.1, 0.18), (0, -0.135, 0.3), (0, -0.16, 0.4)], [0.135, 0.112, 0.1], seg=20), LAVA, "head")
    k.add("head", ell(H, HR), LAVA, "head")
    k.add("cheek", ell(H + (0.062, -0.035, -0.045), (0.056, 0.062, 0.05)), LAVA, "head", mirror=True)
    k.add("snout", ell(H + (0, -0.08, -0.022), (0.056, 0.048, 0.038)), LAVA, "head")
    # the jowls: thick drips at the corners of the mouth
    k.add("jowl", tube([H + (0.088, -0.035, -0.055), H + (0.1, -0.05, -0.1), H + (0.1, -0.058, -0.158)], [0.042, 0.038, 0.031]), LAVA, "head", mirror=True)
    # the great lip bowed down at its ends, the lower lip and chin under it
    lip = [H + np.array(p) for p in ((-0.084, -0.082, -0.096), (-0.055, -0.111, -0.07), (0, -0.129, -0.058), (0.055, -0.111, -0.07), (0.084, -0.082, -0.096))]
    k.add("lip", tube(lip, [0.017, 0.0215, 0.0235, 0.0215, 0.017], seg=14), LAVA, "head")
    k.add("chin", ell(H + (0, -0.075, -0.102), (0.066, 0.042, 0.032)), DEEP, "head")
    k.add("mouth", tube([p + np.array([0, -0.0035, -0.021]) for p in lip], [0.0045, 0.0085, 0.0095, 0.0085, 0.0045], seg=10), INK, "head", fuse=False)

    # its colours: the breast and the lip's light bright, the foot of the puddle deep
    k.paint(lambda P: 0.95 * inside(np.hypot(P[:, 0] / 0.085, (P[:, 2] - 0.18) / 0.125) - 1, 0.22) * inside(P[:, 1] + 0.17, 0.02), BRIGHT, on=["breast", "neck"])
    k.paint(lambda P: 0.9 * inside(P[:, 2] - 0.022 - 0.008 * np.sin(11 * np.arctan2(P[:, 0], P[:, 1] - 0.05)), 0.008), DEEP, on=["puddle", "lump", "tail"])
    k.paint(lambda P: 0.8 * inside(np.abs(np.sin(7 * P[:, 0] + 9 * P[:, 1] + 1.2) + 0.7 * np.sin(17 * P[:, 1] - 11 * P[:, 0])) - 0.25, 0.12) * inside(P[:, 2] - 0.13, 0.02) * inside(0.03 - P[:, 2], 0.01), BRIGHT, on=["puddle", "mound", "tail"])
    k.paint(lambda P: 0.75 * inside(np.linalg.norm((P - H - (0, -0.03, 0.085)) / (0.075, 0.06, 0.03), axis=1) - 1, 0.25), BRIGHT, on=["head"])
    for s in (1, -1):                                       # the light on a jowl
        k.paint(lambda P, s=s: 0.8 * inside(np.linalg.norm((P - H - (0.1 * s, -0.085, -0.1)) / (0.02, 0.04, 0.05), axis=1) - 1, 0.3), BRIGHT, on=["jowl"])

    # the crust that cools on it: a ragged skirt under the strata, islands on the flanks and the puddle, spots on the nape
    def skirt(P):
        th = np.arctan2(P[:, 0], P[:, 1] - 0.13)
        low = 0.085 + 0.18 * neck(th - math.pi, 2.7) + 0.05 * jag(th, 1.0) + 0.016 * np.sin(11 * th)
        near = inside(-0.115 + 0.018 * np.sin(32 * P[:, 2]) - P[:, 1], 0.0065)
        return inside(low - P[:, 2], 0.0065) * near
    k.paint(skirt, CRUST, on=["mound", "flank", "neck", "breast", "puddle", "tail"])
    isle = [((0.19, -0.13, 0.085), 0.05, 0.6), ((-0.19, -0.1, 0.085), 0.05, 0.6), ((0.12, -0.08, 0.25), 0.03, 1.7), ((-0.12, -0.08, 0.25), 0.03, 1.7), ((0.125, -0.13, 0.17), 0.022, 2.0), ((-0.125, -0.13, 0.17), 0.022, 2.0),
            ((0.22, 0.07, 0.055), 0.045, 0.6), ((-0.22, 0.12, 0.055), 0.045, 0.6), ((0.06, 0.38, 0.06), 0.035, 0.7), ((0.1, -0.13, 0.36), 0.016, 1.5), ((-0.1, -0.13, 0.36), 0.016, 1.5), ((0.105, -0.15, 0.41), 0.0125, 1.4),
            ((-0.105, -0.15, 0.41), 0.0125, 1.4), ((0.1, -0.115, 0.455), 0.02, 1.3), ((-0.1, -0.115, 0.455), 0.02, 1.3), ((0.012, -0.215, 0.528), 0.0145, 0.8), ((0.04, -0.205, 0.522), 0.011, 0.8), ((-0.022, -0.185, 0.532), 0.0115, 0.8)]
    def islands(P):
        m = np.zeros(len(P))
        for i, (c, r, tall) in enumerate(isle):
            q = P - np.array(c); a = np.arctan2(q[:, 2] / tall, q[:, 1] + q[:, 0])
            m = np.maximum(m, inside(np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2 + (q[:, 2] / tall) ** 2) - r * (1 + 0.22 * np.sin(3 * a + i) + 0.12 * np.sin(5 * a + 2 * i)), 0.003))
        return m
    k.paint(islands, CRUST, on=["mound", "flank", "neck", "breast", "puddle", "lump", "tail", "head"])


# ---- the volcano on its back -------------------------------------------------------------------------------------
FRONT, BACK = 0.55, 0.55 - math.pi                           # where the game's two cameras stand, round from the front
RT, RX, RY, TOP, POOL = 0.108, 0.222, 0.23, 0.61, 0.58      # the crater's radius, the foot's, the rim and the lake
# the creases between the folds of the cone, in degrees round from the front toward +X
CREASE = np.radians([-20, 12, 62, 96, 150, 182, 238, 272, 340])
HIGH = np.array([0.95, 1.08, 0.95, 1.1, 0.95, 1.1, 0.95, 1.08])
TONE = np.array([0.0, 0.25, -0.12, 0.2, -0.1, 0.25, -0.1, 0.15])
SPLIT = np.array([0.5, 0.36, 0.55, 0.66, 0.5, 0.35, 0.5, 0.6])
LEDGE, HANG = np.array([0.5, 0.3, 0.6, 0.42, 0.36, 0.52, 0.3, 0.5]), np.array([0, 0, 1.0, 0, 0.8, 0, 0, 1.0])       # where the upper tongue of a fold ends, and whether it has one
LOBE = np.array([0.012, -0.018, 0.02, -0.008, 0.016, -0.02, 0.014, -0.012])       # how much shorter or longer each fold is than the next
# the rolls of folded lava under it: radii of its line, its height behind and at the neck, how it falls between, its thickness behind and there
ROLLS = ((0.186, 0.2, 0.3, 0.45, 1.6, 0.038, 0.024), (0.196, 0.214, 0.24, 0.425, 2.1, 0.043, 0.025), (0.196, 0.218, 0.172, 0.392, 2.7, 0.05, 0.027))


def wrap(d):
    return (np.asarray(d, float) + math.pi) % (2 * math.pi) - math.pi


def neck(a, e=1.0):
    """1 at the neck, 0 behind: what the shell's beds climb by on their way round."""
    return (0.5 + 0.5 * np.cos(a)) ** e


def wander(v):
    return 0.075 * np.sin(4.2 * v + 0.6) + 0.03 * np.sin(9 * v)


def fold(a, v):
    """How proud the cone stands at the angle a, v down from its rim: buttresses of rock, two broad faces to each that meet on a crest which
    goes to and fro on its way down, a sharp crease between one and the next; whose fold it is, and how far across it (under a half: before its crest)."""
    a = (np.asarray(a, float) + wander(v) - CREASE[0]) % (2 * math.pi) + CREASE[0]; i = np.clip(np.searchsorted(CREASE, a, side="right") - 1, 0, len(HIGH) - 1)
    t = np.clip((a - CREASE[i]) / (CREASE[i + 1] - CREASE[i]), 0, 1)
    crest = SPLIT[i] + 0.1 * tri(1.5 * v + 0.37 * i) + 0.05 * tri(3.6 * v + 0.6 * i)
    s = np.where(t < crest, t / crest, (1 - t) / (1 - crest)); f = HIGH[i] * np.interp(s, [0, 0.1, 0.22, 0.9, 1.0], [0, 0.42, 0.6, 0.98, 1.0])
    return f, i, np.where(t < crest, 0.5 * s, 1 - 0.5 * s)


def ledge(i, t, v):
    """How far a fold's upper tongue hangs out over the rest of it, and the shade right under its end."""
    at = LEDGE[i] + 0.075 * (1 - (2 * t - 1) ** 2) + 0.03 * np.sin(9 * t + 2.3 * i); d = v - at; on = smoothstep(0.02, 0.16, np.minimum(t, 1 - t)) * HANG[i]
    return on * smoothstep(0.0, 1.0, v / at) * (1 - smoothstep(0.0, 0.035, d)), on * smoothstep(0.0, 0.03, d) * (1 - smoothstep(0.03, 0.16, d))


def rim(a):
    a = np.asarray(a, float); z = np.full(a.shape, TOP)
    for q, w, d in ((-0.35, 0.3, 0.012), (1.5, 0.34, 0.014), (2.25, 0.22, -0.004), (3.4, 0.3, 0.006), (4.55, 0.34, 0.014), (5.35, 0.2, 0.002)):   # blocks of stone standing in it
        z = z + d * np.clip((w - np.abs(wrap(a - q))) / 0.05, 0, 1)
    for q, w, d in ((FRONT, 0.42, 0.026), (BACK, 0.4, 0.024), (2.55, 0.12, 0.014), (-1.35, 0.12, 0.014)):                                        # and where it has fallen in
        z = z - d * np.clip((w - np.abs(wrap(a - q))) / 0.09, 0, 1)
    return z


def flank(a, v, off=0.0):
    """The place on the cone's side."""
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); f, i, t = fold(a, v); out = 0.012 * ledge(i, t, v)[0]; g, i, _ = fold(a, np.ones_like(v))
    q = v ** 1.2; k = 1 + (0.06 + 0.12 * v) * (f - 0.76)
    foot = 0.312 + 0.14 * neck(a, 1.5) + LOBE[i] * np.clip(g, 0, 1) + 0.055 * (0.95 - np.clip(g, 0, 0.95)); top = rim(a)
    return np.stack([CC[0] + np.sin(a) * ((RT + (RX - RT) * q) * k + out + off), CC[1] - np.cos(a) * ((RT + (RY - RT) * q) * k + out + off), top + (foot - top) * v], -1)


def add_cone(k):
    """One solid cone of dark stone in fat folds that end in lobes over the rolls under it, its torn rim about the lake."""
    n, m = 208, 36; a = 2 * math.pi * np.arange(n) / n; V, C = [], []; c = lambda h: np.tile(srgb(h), (n, 1))
    for r, dz, h in ((0.66, None, "#8E3A1A"), (0.78, -0.018, "#B24A20"), (0.85, -0.001, "#6E4A3C"), (0.97, 0.0, "#5E514B")):
        z = np.full(n, POOL - 0.02) if dz is None else rim(a) + dz
        V.append(np.stack([CC[0] + np.sin(a) * RT * r, CC[1] - np.cos(a) * RT * r, z], -1)); C.append(c(h))
    for v in np.linspace(0.02, 1, m):
        f, i, t = fold(a, np.full(n, v)); hang, dark = ledge(i, t, np.full(n, v)); t = np.clip(f + TONE[i] * 0.5 + 0.2 * np.where(t < 0.5, 1, -1) * smoothstep(0.35, 0.65, f) + 0.1 * hang - 0.3 * dark, 0, 1.4)[:, None]
        col = np.stack([np.interp(t[:, 0], [0.1, 0.42, 0.75, 1.0, 1.3], [srgb(h)[j] for h in (PIT, ROCK2, ROCK, ROCK3, ROCKL)]) for j in range(3)], 1)
        V.append(flank(a, np.full(n, v))); C.append(col * (1 - 0.12 * v))
    P = V[-1]; D = P - (CC + (0, 0, 0)); D[:, 2] = 0
    V.append(P - D * 0.045 - (0, 0, 0.0075)); C.append(c(PIT)); V.append(P - D * 0.3 + (0, 0, 0.006)); C.append(c(PIT))
    r = len(V); V = np.concatenate(V + [[CC + (0, 0, POOL - 0.03)], [CC + (0, 0, 0.36)]]); C = np.concatenate(C + [srgb("#8E3A1A")[None], srgb(PIT)[None]])
    F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(r - 1) for j in range(n)]
    F += [[r * n, (j + 1) % n, j] for j in range(n)] + [[r * n + 1, r * n - n + j, r * n - n + (j + 1) % n] for j in range(n)]
    k.add("cone", outward((V, F)), C, "shell", fuse=False, surface="shell")
    V, F = outward(ell(CC + (0, 0, POOL), (0.084, 0.084, 0.0125), sub=4)); q = np.hypot(V[:, 0] - CC[0], V[:, 1] - CC[1]) / 0.084
    k.add("pool", (V, F), np.stack([np.interp(q, [0, 0.55, 1], [srgb(h)[j] for h in ("#FFC34A", HOT, GLOW)]) for j in range(3)], 1), "shell", fuse=False, glow=HOT)


def add_runs(k):
    """Lava that comes over the rim and down the creases, forking on its way: a low ribbon that lies on the stone point by point."""
    def lay(name, A, Q, W, over=False, high=0.0042):
        R = []
        if over:                                             # out of the lake and across the rim
            for r, z, w in ((0.55, POOL + 0.011, 1.5), (0.8, max(float(rim(A[0])) + 0.004, POOL + 0.008), 1.45), (0.99, float(rim(A[0])) + 0.004, 1.35)):
                o = np.array([math.sin(A[0]), -math.cos(A[0]), 0]); s = np.array([math.cos(A[0]), math.sin(A[0]), 0]); p = CC + o * RT * r + (0, 0, z)
                R.append([p + s * u * W[0] * w + (0, 0, h) for u, h in ((-1, -0.006), (-0.6, 0), (0, 0.0012), (0.6, 0), (1, -0.006), (0, -0.01))])
        for a, q, w in zip(A, Q, W):
            e = w / (RT + (RX - RT) * q ** 1.2); R.append([flank(a + e * u, q, o) for u, o in ((-1, -0.003), (-0.6, high), (0, high * 1.3), (0.6, high), (1, -0.003), (0, -0.008))])
        R = np.array(R); n, m = R.shape[:2]; V = np.vstack([R.reshape(-1, 3), R[0].mean(0)[None], R[-1].mean(0)[None]])
        F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, (n - 1) * m + j, (n - 1) * m + (j + 1) % m] for j in range(m)]
        t = np.concatenate([np.repeat(np.linspace(0, 1, n), m), [0, 1]]); k.add(name, outward((V, F)), np.stack([np.interp(t, [0, 0.18, 1], [srgb(h)[j] for h in ("#FFA82E", GLOW, "#FF7A00")]) for j in range(3)], 1), "shell", fuse=False, glow=GLOW)
    for i, (c, q, w, s) in enumerate(((1, 0.6, 0.0125, 1), (2, 0.5, 0.0105, 1), (3, 0.36, 0.009, -1), (5, 0.48, 0.0105, -1), (6, 0.62, 0.0125, -1), (4, 0.4, 0.009, 1), (8, 0.4, 0.009, 1))):
        t = np.linspace(0, 1, 16); Q = 0.02 + (q - 0.02) * t; A = CREASE[c] - wander(Q)
        lay(f"run{i}", A, Q, w * np.interp(t, [0, 0.15, 0.5, 0.85, 1], [1.25, 0.9, 0.72, 0.5, 0.12]), over=abs(wrap(CREASE[c] - FRONT)) < 0.5 or abs(wrap(CREASE[c] - BACK)) < 0.5)
        if q > 0.45:
            u = np.linspace(0, 1, 8); lay(f"fork{i}", np.interp(0.45, t, A) + s * 0.3 * u, q * (0.45 + 0.42 * u), w * np.interp(u, [0, 0.5, 1], [0.6, 0.45, 0.1]))


def roll(i, a, t, off=0.0):
    """The place on a roll of folded lava at the angle a round the shell, t round its own line (0 out, a quarter turn up)."""
    rx, ry, z0, z1, e, r0, r1 = ROLLS[i]; a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); up = neck(a, e)
    r = (r0 + (r1 - r0) * neck(a, 0.8)) * (1 + 0.13 * np.sin(3 * a + 1.9 * i) + 0.07 * np.sin(7 * a + 2.6 * i + 1)); w = 1 + 0.02 * np.sin(4 * a + 2.2 * i) + 0.012 * np.sin(9 * a + i)
    x = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.72; x = np.where(x > 0, x, 3.0 * x) * r + off * np.cos(t)          # its face is blunt, so that it is a bed of stone and no hose
    return np.stack([CC[0] + np.sin(a) * (rx * w + x), CC[1] - np.cos(a) * (ry * w + x), z0 + (z1 - z0) * up + 0.006 * np.sin(5 * a + 2 * i) + (r * 0.98 + off) * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.8], -1)


def add_rolls(k):
    """The strata, as ropes of lava that have folded and gone cold: gathered at the nape, fanning out and down round the back."""
    n, m = 132, 18; A, T = np.meshgrid(2 * math.pi * np.arange(n) / n, 2 * math.pi * np.arange(m) / m, indexing="ij")
    F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]
    for i in range(3):
        s = np.sin(T); C = np.stack([np.interp(s, [-1, -0.35, 0.25, 0.95], [srgb(h)[j] for h in (SLAB3, SLAB2, SLAB, SLABL)]) for j in range(3)], -1)
        g = 0.42 + 0.3 * np.sin(2 * A + 1.7 * i + 0.8)       # a strand folded in along it
        C = C * (1 - 0.42 * np.exp(-((T - g) / 0.2) ** 2) * (0.35 + 0.65 * (np.sin(1.5 * A + 2 * i) > -0.5)))[..., None]
        k.add(f"roll{i}", outward((roll(i, A, T).reshape(-1, 3), F)), C.reshape(-1, 3), "shell", fuse=False, surface="shell")
    # it has cracked in two places, and is still alight inside
    for j, (i, a, s) in enumerate(((2, 1.9, 1), (1, 1.05, -1), (2, 4.0, -1), (0, 3.45, 1))):
        T = np.linspace(-0.75, 1.25, 11); L = a + s * np.array([0, 0.018, 0.03, 0.012, -0.012, -0.022, -0.006, 0.02, 0.034, 0.02, 0.01]); w = 0.021 * np.sin(np.linspace(0.12, 0.94, 11) * np.pi) ** 0.8
        R = np.array([[roll(i, q + u * ww, t, o) for u, o in ((-1, -0.003), (-0.5, 0.0032), (0.5, 0.0032), (1, -0.003), (0, -0.008))] for q, t, ww in zip(L, T, w)]); p, m_ = R.shape[:2]
        F = [[x * m_ + y, x * m_ + (y + 1) % m_, x * m_ + m_ + (y + 1) % m_, x * m_ + m_ + y] for x in range(p - 1) for y in range(m_)] + [list(range(m_))[::-1], [(p - 1) * m_ + y for y in range(m_)]]
        k.add(f"ember{j}", outward((R.reshape(-1, 3), F)), GLOW, "shell", fuse=False, glow=GLOW)


def add_smoke(k):
    """One curl of smoke off the crater, thick where it leaves the lake and drawn out to a point."""
    P = spline([CC + p for p in ((0.0, 0.02, 0.585), (-0.022, 0.03, 0.622), (0.02, 0.045, 0.655), (-0.004, 0.07, 0.69), (0.045, 0.09, 0.712))], n=17)
    k.add("smoke", tube(P, np.interp(np.linspace(0, 1, 17), [0, 0.25, 0.5, 0.75, 1], [0.036, 0.034, 0.027, 0.019, 0.01]), seg=14, per=2), "#8B7A74", "shell")
    for i, (j, dx, dz, r) in enumerate(((2, -0.024, 0.0, 0.033), (4, 0.012, -0.012, 0.032), (7, 0.02, 0.002, 0.031), (11, -0.012, 0.0, 0.025), (15, 0.004, 0.004, 0.0185))):
        k.add(f"puff{i}", ell(P[j] + (dx, 0, dz), (r, r, r * 0.9), sub=3), ("#8B7A74", "#9C8D87")[i % 2], "shell")
    k.build(voxel=0.0052, smooth=4, name="smoke")


def horn(k, s):
    P = [H + np.array(p) * (s, 1, 1) for p in ((0.055, 0.02, 0.07), (0.082, 0.025, 0.12), (0.104, 0.022, 0.17), (0.124, 0.012, 0.232))]
    R = (0.038, 0.034, 0.025, 0.0045)
    def ring(p, r, turn, m=7):
        return [p + np.array([math.cos(a), math.sin(a) * 0.8, 0.25 * math.sin(2 * a)]) * r for a in np.linspace(0, 2 * math.pi, m, endpoint=False) + turn]
    k.add(f"horn{s}a", hull(np.array(ring(P[0], R[0] * 1.1, 0.2) + ring(P[1] - (0, 0, 0.012), R[1], 0.7) + ring(P[1] + (0.004 * s, 0, 0.02), R[1] * 0.7, 0.1)), merge=8), ROCK3, "head", fuse=False, surface="shell")
    k.add(f"horn{s}b", hull(np.array(ring(P[0] + (0.01 * s, 0, 0.02), R[1] * 1.02, 0.5) + ring((P[1] + P[2]) / 2 + (0, 0, 0.0), R[2] * 1.16, 0.9) + ring(P[2] - (0, 0, 0.003), R[2] * 0.85, 0.2)), merge=8), ROCK, "head", fuse=False, surface="shell")
    k.add(f"horntip{s}", hull(np.array(ring(P[1] + (0, 0, 0.02), R[2] * 0.9, 0.5) + ring(P[2] + (0, 0, 0.012), R[2] * 0.8, 1.0) + ring(P[3], R[3], 0.0)), merge=8), TIP, "head", fuse=False, glow=TIP)
    # a splinter of stone that runs up into the light
    k.add(f"splint{s}", hull(np.array(ring(P[1] + (0.012 * s, 0.002, 0.01), 0.021, 0.0) + [P[2] + (0.016 * s, 0.004, 0.02)]), merge=5), ROCK3, "head", fuse=False, surface="shell")


def add_face(k):
    for s in (1, -1):
        horn(k, s)
        m = np.array([s, 1, 1.0])
        # the brow: one heavy stone, low at the nose
        q = [(0.017, -0.117, 0.024), (0.02, -0.112, 0.052), (0.05, -0.1, 0.076), (0.092, -0.07, 0.077), (0.114, -0.034, 0.058), (0.1, -0.058, 0.034), (0.055, -0.1, 0.027),
             (0.022, -0.128, 0.036), (0.055, -0.118, 0.052), (0.092, -0.084, 0.055), (0.05, -0.06, 0.06), (0.09, -0.03, 0.055), (0.03, -0.07, 0.04)]
        k.add(f"brow{s}", hull(np.array([H + np.array(p) * m for p in q]), merge=7), BROW, "head", fuse=False, surface="shell")
        k.add(f"nostril{s}", ell(H + np.array([0.017, -0.1265, -0.018]) * m, (0.0065, 0.004, 0.0042), sub=2), SHADE, "head", fuse=False)


EYE = [(-1.0, -0.2), (-0.62, 0.3), (0.0, 0.72), (0.6, 0.95), (1.0, 0.6), (0.95, -0.1), (0.55, -0.72), (0.0, -0.92), (-0.6, -0.75)]


def eye(u, v):
    c = np.tile(srgb(IRIS), (len(u), 1))
    c[(u + 0.05) ** 2 + (v + 0.05) ** 2 < 0.42 ** 2] = srgb("#FFD060")
    c[(u + 0.05) ** 2 + (v + 0.05) ** 2 < 0.24 ** 2] = srgb(PALE)
    return c


def add_eyes(k):
    n = unit(0.42, -0.9, 0.04)
    p = np.array([0.055, H[1] - 0.09, H[2] + 0.004])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.032, 0.027), EYE, eye, LAVA, INK, rimwide=1.36, rings=24, segs=72))


def calderon(src, out):
    k = Kit(src, coat="scales")
    add_slug(k)
    add_cone(k)
    add_runs(k)
    add_rolls(k)
    add_face(k)
    k.build(voxel=0.0074, smooth=3, wband=0.05)
    add_eyes(k)
    add_smoke(k)
    k.export(out)


if __name__ == "__main__":
    calderon(*args())
