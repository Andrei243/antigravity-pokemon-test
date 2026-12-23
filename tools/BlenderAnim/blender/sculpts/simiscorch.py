# Simiscorch (No. 2514 of our own, grown from Simisear) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/simiscorch.py -- <the export's Simiscorch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2514-Simiscorch.jpg) and its three views, on the apes' frame
# (simisylvan.py): Simisear stooped on bent legs with its arms to the ground, its crest a crown of three flames, a soot
# mask with two points over tan skin and burning eyes, a tan breast marked with licks of flame, forearms and shins of
# charred fur with embers alight in the arms; the tail a stem of black rock, back and up on its +X side, that opens in a
# broken cup with the troop's fire in it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, polygon, srgb, inside, unit, tri, spline, outward, hull, sibling, args

a_ = sibling("simisylvan")
Bird, ramp, cutout, caster, tress, line, lay_eyes, CAM = a_.Bird, a_.ramp, a_.cutout, a_.caster, a_.tress, a_.line, a_.lay_eyes, a_.CAM
iw = sibling("ironwyrm")

RED, RED2, RED3 = "#B83C1E", "#97301A", "#CE5228"
SOOT, SOOT2, SOOT3, SKIN, SKIN2, SKINDK, TAN, TAN2 = "#3E3A38", "#2E2A29", "#524C48", "#C5763F", "#A65A30", "#7E3E22", "#D0803F", "#A83C1C"
HAND, ROCK, ROCK2, ROCK3 = "#4A3A36", "#3B3431", "#4A413D", "#5A4E48"
EMBER, YELLOW, GOLD, FIRE, FLAME, INK = "#FF7A18", "#FFE25A", "#FFB92A", "#FF8420", "#E6401A", "#1C100D"
GLOW = (0.6, 0.2, 0.05)
SCALE = 0.78
SCORCH = dict(a_.SYLVAN, hips=((0, 0.032, 0.268), (0.084, 0.073, 0.07)), leg_r=[0.066, 0.052, 0.044, 0.034], waist_r=[0.082, 0.068, 0.09], chest=((0, -0.008, 0.475), (0.128, 0.09, 0.094)), arm_r=[0.057, 0.05, 0.049, 0.056, 0.05],
              S=(0.15, 0.0, 0.492), E=(0.212, 0.02, 0.325), W=(0.232, -0.055, 0.155), hand_size=0.045)
H, HR = np.array([0, -0.085, 0.622]), np.array([0.096, 0.098, 0.096])


def fire(b, name, pts, radii, bone, face=CAM, flat=0.62, hot=0.0, heart=0.55, mirror=False):
    """A tongue of flame that gives its own light: yellow at its root and heart, orange, then red at its rim and point; a
    second, hotter tongue stands through both its faces."""
    face = unit(*face)
    for m, (g, k_) in enumerate(((1.0, 0.0), (heart, 0.34))):
        L = spline(pts, n=26); L = L[:len(L) if m == 0 else 19]; n = len(L); t = np.linspace(0, 1, n)
        R = np.interp(t, np.linspace(0, 1, len(radii)), radii) * (1 if m == 0 else heart) * (1 if m == 0 else np.sqrt(np.clip(1.02 - t ** 2.4, 0, 1)))
        V, F = tube(L, np.maximum(R, 0.0015), seg=12, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
        T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, face); S /= np.linalg.norm(S, axis=1, keepdims=True)
        q = V - L[j]; u = np.abs((q * S[j]).sum(1)) / np.maximum(R[j], 1e-3); f = flat if m == 0 else flat * 2.05
        V = V - np.outer((q @ face) * (1 - f), face)
        c = np.clip(t[j] * 0.78 + 0.3 * u ** 2 - hot, 0, 1) if m == 0 else np.clip(t[j] * 0.5 + 0.12 * u ** 2 - hot, 0, 1)
        b.add(f"{name}{m}", outward((V, F)), None, bone, tint=ramp(c, [(0, YELLOW), (0.16, GOLD), (0.42, FIRE), (0.72, FLAME), (1, "#C92A14")]), fuse=False, glow=GLOW, mirror=mirror)


def add_head(b):
    b.add("head", ell(H, HR), RED, "head")
    b.add("jowl", ell(H + (0, -0.026, -0.042), (0.088, 0.076, 0.06)), RED, "head")
    b.add("brow", ell(H + (0, -0.061, 0.05), (0.066, 0.036, 0.02)), RED, "head")
    b.add("muzzle", ell(H + (0, -0.093, -0.048), (0.05, 0.046, 0.041)), SKIN, "head")
    b.add("nose", tube([H + (0, -0.095, 0.012), H + (0, -0.12, -0.016), H + (0, -0.127, -0.026)], [0.013, 0.0155, 0.0185], seg=12), SKIN, "head")
    b.add("ear", ell((0.12, -0.042, H[2] + 0.012), (0.0165, 0.043, 0.052), rot=(0, 10, -42)), SKIN, "ear{s}", mirror=True)


def add_face(b, tree):
    at = a_.front_of(tree, H[1] + 0.01, 0.1); z = H[2]; st = dict(fuse=False)
    soot = [(0.0, 0.036), (0.022, 0.05), (0.045, 0.058), (0.066, 0.068), (0.09, 0.088), (0.092, 0.066), (0.106, 0.044), (0.106, 0.016), (0.096, -0.004), (0.092, -0.03), (0.08, -0.022), (0.072, -0.046), (0.056, -0.034), (0.066, -0.008), (0.07, 0.01), (0.056, 0.02), (0.03, 0.02), (0.014, 0.006), (0.0, -0.004)]
    b.add("soot", cutout(at, [(x, z + v) for x, v in soot] + [(-x, z + v) for x, v in soot[-2:0:-1]], 0.0026, 0.01, 0.018), SOOT, "head", **st)
    half = [(0.0, 0.006), (0.016, 0.026), (0.042, 0.034), (0.068, 0.027), (0.08, 0.004), (0.068, -0.02), (0.05, -0.028), (0.052, -0.054), (0.046, -0.078), (0.024, -0.094), (0.0, -0.096)]
    O = spline([(x, z + v, 0) for x, v in half], per=4)[:, :2].tolist()
    b.add("skin", cutout(at, O + [(-x, v) for x, v in O[-2:0:-1]], 0.0056, 0.013, 0.014), SKIN, "head", **st)
    line(b, at, "mouth", [(-0.046, z - 0.05), (-0.026, z - 0.062), (0.0, z - 0.0645), (0.026, z - 0.061), (0.046, z - 0.047)], 0.0037, INK, "head", 0.0085)
    for s in (1, -1):
        b.add(f"nostril{s}", cutout(at, [(s * u, z + v) for u, v in ((0.004, -0.036), (0.011, -0.03), (0.0175, -0.034), (0.011, -0.0395))], 0.009, 0.01, 0.01), INK, "head", **st)
        line(b, at, f"crease{s}", [(s * 0.026, z - 0.016), (s * 0.04, z - 0.03), (s * 0.05, z - 0.05)], 0.0024, SKINDK, "head", 0.008)
        n = np.array([s * 0.74, -0.67, 0.0]); side = np.array([0.67 * s, 0.74, 0]); c = np.array([s * 0.122, -0.042, z + 0.012])
        ear = caster(tree, lambda u, v, n=unit(*n), side=unit(*side), c=c: (c + side * u + np.array([0, 0, v]) + n * 0.07, -n))
        b.add(f"earin{s}", cutout(ear, [(0.0255 * math.cos(t) + 0.004, 0.034 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.003, 0.008, 0.014), SKIN2, "ear" + ("R" if s > 0 else "L"), **st)
    # the breast, torn along its upper edge and at the belly, and the licks of flame on it
    at = a_.front_of(tree, 0.0, 0.1, 0.12)
    tan = [(0.0, 0.512), (0.018, 0.532), (0.024, 0.518), (0.046, 0.55), (0.05, 0.53), (0.08, 0.558), (0.082, 0.536), (0.112, 0.542), (0.106, 0.505), (0.098, 0.468), (0.078, 0.448), (0.092, 0.432), (0.07, 0.43), (0.078, 0.41), (0.056, 0.402), (0.05, 0.37), (0.052, 0.33), (0.036, 0.344), (0.03, 0.302), (0.014, 0.318), (0.0, 0.284)]
    b.add("breast", cutout(at, tan + [(-x, v) for x, v in tan[-2:0:-1]], 0.004, 0.012, 0.02), TAN, "body", **st)
    behind = caster(tree, lambda u, v: (np.array([u, 0.5, v]), np.array([0, -1.0, 0])))
    for s in (1, -1):
        for i, (P, w) in enumerate((([(0.026, 0.468), (0.048, 0.478), (0.076, 0.47), (0.098, 0.494)], 0.0105), ([(0.046, 0.503), (0.06, 0.51), (0.076, 0.535)], 0.008), ([(0.08, 0.507), (0.092, 0.516), (0.102, 0.536)], 0.006), ([(0.018, 0.49), (0.026, 0.505), (0.024, 0.525)], 0.006), ([(0.048, 0.42), (0.062, 0.422), (0.08, 0.436)], 0.0055), ([(0.036, 0.385), (0.046, 0.388), (0.056, 0.4)], 0.0045))):
            line(b, at, f"lick{i}{s}", [(s * x, v) for x, v in P], w, TAN2, "body", 0.0072)
        line(b, at, f"rib{s}", [(s * 0.012, 0.446), (s * 0.045, 0.438), (s * 0.075, 0.452)], 0.0028, SKIN2, "body", 0.0068)
        for i, (P, w, c) in enumerate((([(0.046, 0.425), (0.068, 0.45), (0.064, 0.48), (0.08, 0.508)], 0.014, RED2), ([(0.026, 0.37), (0.044, 0.41), (0.036, 0.45), (0.046, 0.49)], 0.0125, RED2), ([(0.058, 0.448), (0.068, 0.466), (0.067, 0.486)], 0.0065, "#E8743A"))):          # the marks between its shoulder blades
            line(b, behind, f"back{i}{s}", [(s * x, v) for x, v in P], w, c, "body", 0.0045 + 0.002 * (i == 2), 0.018)


def add_hair(b):
    """The red fur: spikes out of the cheeks, a short nape, points on the shoulders."""
    n = 0
    for s in (1, -1):
        for a, z, L, d in ((68, 0.006, 0.06, (0.8, 0.35, -0.35)), (62, -0.022, 0.07, (0.85, 0.1, -0.5)), (57, -0.045, 0.078, (0.7, 0.0, -0.75)), (52, -0.066, 0.066, (0.6, 0.0, -0.8)), (44, -0.084, 0.046, (0.45, 0.05, -0.85)), (92, -0.05, 0.078, (0.55, 0.5, -0.8)), (112, -0.05, 0.075, (0.4, 0.75, -0.75))):
            q = math.radians(a); p = H + np.array([s * 0.084 * math.sin(q), 0.01 - 0.088 * math.cos(q), z]); up = np.array([s * math.sin(q), -math.cos(q), 0.1])
            for m, (w, o, g) in enumerate(((0.038, 0.0, 1.0), (0.026, 0.012, 0.8))):
                tress(b, f"cheek{n}", p - up * 0.018 + np.array([0, 0, o]), np.array(d) * (s, 1, 1) + up * (0.1 + 0.1 * m), L * g + 0.012, w, up, "head", tones=(RED, RED, RED3) if m else (RED2, RED, RED), bend=0.4, flick=0.03, thick=0.62); n += 1
    for r, (z, count, L) in enumerate(((0.02, 7, 0.08), (-0.02, 7, 0.085), (-0.055, 6, 0.09))):
        for i in range(count):
            a = math.radians(-75 + 150 * (i + 0.5) / count); up = np.array([math.sin(a), math.cos(a), 0.1]); p = H + np.array([0.086 * math.sin(a), 0.086 * math.cos(a) + 0.004, z])
            tress(b, f"nape{r}_{i}", p - up * 0.008, (0.25 * math.sin(a), 0.35, -1), L, 0.045, up, "head", tones=(RED2, RED, RED), bend=0.6, flick=0.05, thick=0.5)


def add_crown(b):
    """The crown of three flames, broad to both cameras, with small tongues between them; the soot's band behind."""
    z = H[2]; C = np.array([0, -0.045, z + 0.05]); w = unit(0.93, 0.36, 0); zz = np.array([0, 0, 1.0])
    at = lambda s, h, o=0.0: C + w * s + zz * h + CAM * o
    fire(b, "mid", [at(0.0, -0.03), at(-0.01, 0.05), at(0.014, 0.125), at(-0.01, 0.195), at(0.034, 0.262)], [0.06, 0.074, 0.056, 0.03, 0.0015], "head", flat=0.95)
    fire(b, "right", [at(0.035, -0.045), at(0.088, 0.012), at(0.128, 0.068), at(0.122, 0.122), at(0.156, 0.18)], [0.042, 0.054, 0.043, 0.023, 0.0015], "head", flat=1.0)
    fire(b, "left", [at(-0.035, -0.045), at(-0.088, 0.012), at(-0.124, 0.068), at(-0.112, 0.122), at(-0.138, 0.182)], [0.042, 0.054, 0.043, 0.023, 0.0015], "head", flat=1.0)
    for i, (s, h, L, o) in enumerate(((-0.062, 0.05, 0.095, 0.0), (0.062, 0.05, 0.1, 0.0), (0.148, 0.03, 0.075, 0.0), (-0.146, 0.03, 0.07, 0.0), (0.05, 0.0, 0.095, 0.045), (-0.05, 0.0, 0.095, 0.045), (0.05, 0.0, 0.11, -0.055), (-0.05, 0.0, 0.11, -0.055), (0.0, 0.0, 0.12, -0.066), (0.0, 0.0, 0.115, 0.058))):
        g = 0.012 if s > 0 else -0.012; k_ = 1.0 if i < 4 else 1.35
        fire(b, f"small{i}", [at(s, h - 0.03, o), at(s + g, h + L * 0.3, o), at(s - g * 0.4, h + L * 0.65, o * 0.9), at(s + g * 1.4, h + L, o * 0.8)], [0.024 * k_ if i not in (2, 3) else 0.004, 0.028 * k_, 0.017 * k_, 0.0012], "head", flat=0.8, hot=0.0 if i < 4 else 0.26)


# ---- the torch ----------------------------------------------------------------------------------------------------------------
TAIL = [(0.0, 0.07, 0.262), (0.05, 0.16, 0.2), (0.14, 0.262, 0.18), (0.228, 0.33, 0.236), (0.26, 0.35, 0.335), (0.25, 0.342, 0.43), (0.246, 0.338, 0.51)]


def add_torch(b):
    R = iw.Rocks(b.k); R.b = b; L = spline(TAIL, n=101); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for i, t in enumerate(np.linspace(0.05, 0.99, 13)):
        j = int(t * 100); r = np.interp(t, [0, 0.3, 0.7, 1], [0.034, 0.04, 0.043, 0.042])
        R(f"rock{i}", iw.boulder(L[j], T[j] + 0.12 * np.array([math.sin(i * 2.1), 0, math.cos(i * 1.7)]), r * (1.08 if i % 2 else 0.96), 0.056, 60 + i, n=13), (ROCK, ROCK2, ROCK, ROCK3), "tail", merge=7, wild=0.1)
    c = L[-1] + (0, 0, 0.0); rs = np.random.RandomState(2)
    for i in range(7):                                                   # the cup: staves of rock, each broken off at its own height
        a = 2 * math.pi * (i + 0.1) / 7; hw = math.pi / 7 * 1.12; top = 0.098 + (0.028, -0.012, 0.012, -0.018, 0.026, 0.004, -0.02)[i]; P = []
        for h, r0, r1, g in ((-0.03, 0.0, 0.036, 1.0), (0.03, 0.03, 0.07, 1.0), (top, 0.066, 0.096, 0.94)):
            for s in (-1, 1):
                for r in (r0, r1):
                    q = a + s * hw * g; P.append(c + np.array([math.cos(q) * r, math.sin(q) * r, h + (rs.uniform(-0.012, 0.012) if h == top else 0)]))
        P.append(c + np.array([math.cos(a) * 0.1, math.sin(a) * 0.1, top * 0.72])); R(f"stave{i}", np.array(P), (ROCK, ROCK2, ROCK3, ROCK), "tail", merge=5, wild=0.12)
    w = unit(0.853, 0.522, 0); z = np.array([0, 0, 1.0]); at = lambda s, h, o=0.0: c + w * s + z * (0.05 + h) + CAM * o
    b.add("bowl", ell(c + (0, 0, 0.012), (0.05, 0.05, 0.05), sub=3), ROCK, "tail", fuse=False, surface="shell")
    b.add("coals", ell(c + (0, 0, 0.055), (0.052, 0.052, 0.026), sub=3), GOLD, "tail", fuse=False, glow=GLOW)
    fire(b, "torch", [at(0, -0.01), at(-0.016, 0.075), at(0.012, 0.15), at(-0.01, 0.215), at(0.018, 0.275)], [0.058, 0.076, 0.052, 0.024, 0.0015], "tail", flat=0.8)
    fire(b, "torchR", [at(0.036, -0.01), at(0.062, 0.05), at(0.056, 0.1), at(0.078, 0.158)], [0.036, 0.042, 0.026, 0.0012], "tail", flat=0.85)
    fire(b, "torchL", [at(-0.036, -0.01), at(-0.066, 0.045), at(-0.056, 0.09), at(-0.076, 0.135)], [0.034, 0.038, 0.024, 0.0012], "tail", flat=0.85)
    for g in (1, -1):
        fire(b, f"torchlow{g}", [at(0.012 * g, -0.01, 0.04 * g), at(0.022 * g, 0.045, 0.045 * g), at(0.006 * g, 0.085, 0.04 * g), at(0.02 * g, 0.13, 0.032 * g)], [0.034, 0.036, 0.022, 0.0012], "tail", flat=0.6, hot=0.22)


# ---- the arms ---------------------------------------------------------------------------------------------------------------------
def add_char(b, P):
    S, E, W = (np.array(P[q], float) for q in "SEW"); d = unit(*(W - E)); e = unit(*np.cross(d, (0, 1.0, 0.1))); g = np.cross(d, e)
    b.paint(lambda Q: inside(-a_.ragged(Q, E, W, 0.0, 7, 0.026), 0.004), SOOT, on=["arm"])
    tree = b.skin(0.0085); n = 0
    for r, (t, count, L, w, up_) in enumerate(((0.06, 12, 0.082, 0.032, -1), (0.8, 13, 0.08, 0.032, 1))):           # points up over the elbow, points down over the hand
        for i in range(count):
            a = 2 * math.pi * (i + 0.3 * r) / count; o = e * math.cos(a) + g * math.sin(a); c = E * (1 - t) + W * t; rad = 0.046 if r == 0 else 0.047
            tress(b, f"char{n}", c + o * rad, d * up_ + o * (0.1 if r else 0.08), L * (1.15 if i % 2 else 0.85), w, o, "arm{s}", tones=(SOOT, SOOT, SOOT3 if i % 3 else SOOT), mirror=True, bend=0.4, flick=0.03, thick=0.5); n += 1
    for i, (t, d_) in enumerate(((0.35, (0.4, 0.5, -0.9)), (0.62, (0.5, 0.6, -0.8)))):
        tress(b, f"armfur{i}", S * (1 - t) + E * t + (0.026, 0.026, 0), d_, 0.062, 0.042, (0.7, 0.7, 0.1), "arm{s}", tones=(RED, RED, RED), mirror=True, thick=0.5)
    for i, (dx, dy, dz) in enumerate(((0.02, 0.0, 0.052), (0.034, 0.03, 0.036), (0.012, 0.042, 0.044), (0.04, -0.02, 0.03))):
        tress(b, f"epaulet{i}", S + (dx * 1.2, dy, dz - 0.006), (0.6, dy * 6, -0.8), 0.066, 0.05, (dx, dy, 0.04), "arm{s}", tones=(RED, RED, RED), mirror=True, thick=0.4, flick=0.03, bend=0.5)
    at = a_.round_limb(tree, E, W, (0.85, -0.52, 0))
    for i, (u, v, hu, hv) in enumerate(((8, 0.24, 17, 0.11), (-32, 0.36, 15, 0.1), (30, 0.42, 14, 0.09), (-4, 0.55, 16, 0.1), (-40, 0.66, 12, 0.075), (26, 0.72, 11, 0.065), (-72, 0.45, 13, 0.08), (62, 0.3, 11, 0.065))):
        O = [(math.cos(t) * hu * (1 - 0.25 * math.sin(t)), math.sin(t) * hv) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
        f = lambda U, V_, l, u=u, v=v: at(np.asarray(U) + u, np.asarray(V_) + v, l)
        uv = lambda k_: [(x * k_, y * k_) for x, y in O]
        b.add(f"ash{i}", cutout(f, uv(1.3), 0.0016, 0.01, 9.0), "#7A2414", "arm{s}", fuse=False, mirror=True)
        b.add(f"ember{i}", cutout(f, uv(1.0), 0.0042, 0.01, 9.0), EMBER, "arm{s}", fuse=False, glow=EMBER, mirror=True)
        b.add(f"emberin{i}", cutout(lambda U, V_, l, f=f, hv=hv: f(U, np.asarray(V_) - hv * 0.2, l), uv(0.5), 0.0062, 0.008, 9.0), GOLD, "arm{s}", fuse=False, glow=EMBER, mirror=True)


EYE = [(-1.0, -0.38), (-0.75, 0.04), (-0.2, 0.42), (0.4, 0.72), (0.9, 0.72), (1.0, 0.3), (0.8, -0.34), (0.25, -0.76), (-0.4, -0.78)]


def look(u, v):
    r = np.hypot(u, v / 0.86); c = ramp(np.clip(r, 0, 1), [(0.0, "#FFD84A"), (0.45, "#FFB02A"), (0.9, "#E8641C")])
    c[np.hypot((u + 0.02) / 0.19, v / 0.62) < 1] = srgb("#2A0E08")
    c[np.hypot((u + 0.3) / 0.15, (v - 0.12) / 0.17) < 1] = srgb("#FFF6D8")
    return c


def simiscorch(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, SCALE); P = SCORCH
    a_.add_trunk(b, P, RED); a_.add_legs(b, P, RED, HAND); add_head(b)
    n, a = np.array(P["knee"]), np.array(P["ankle"])
    b.paint(lambda Q: inside(-a_.ragged(Q, n, a, 0.38, 7, 0.014), 0.012) * (Q[:, 2] < 0.17), SOOT, on=["shin"])
    b.paint(lambda Q: inside(-a_.ragged(Q, n, a, 0.98, 7, 0.01), 0.004) * (Q[:, 2] < 0.1), HAND, on=["shin", "heel", "sole"])
    tree = b.skin(0.0085)
    add_face(b, tree); add_hair(b); add_crown(b); add_torch(b)
    for i, (p, d) in enumerate(((n + (0.014, 0.024, 0.01), (0.25, 0.45, -0.9)), (n + (0.022, 0.008, 0.0), (0.35, 0.1, -0.9)))):
        tress(b, f"legfur{i}", p, d, 0.055, 0.05, (0.7, 0.6, 0.2), "leg{s}", tones=(RED, RED, RED), mirror=True, thick=0.5)
    big = a_.enlarge(b, (0, -0.05, 0.55), 1.05)
    b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.024)
    E = a_.eyes_at(b, 0.0445, big((0, 0, H[2] + 0.004))[2], 20)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.031 * SCALE, 0.026 * SCALE), EYE, look, SKIN, INK, rimwide=1.24, line=0.24, lift=0.0052, rings=26, segs=80))
    a_.add_arms(b, P, RED, HAND)
    add_char(b, P)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.024, name="arms")
    k.export(out)


if __name__ == "__main__":
    simiscorch(*args())
