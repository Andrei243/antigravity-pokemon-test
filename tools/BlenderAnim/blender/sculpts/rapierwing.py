# Rapierwing (No. 2227 of our own, grown from Skarmory) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rapierwing.py -- <the export's Rapierwing.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2227-Rapierwing.jpg): Skarmory grown into an eagle in a knight's
# armour: a breastplate of four lames, a gorget of five over a throat of red ones, red thighs under steel plates and
# steel shins; the wings half open and hanging, each feather a long red rapier with a steel edge, the hand's own
# blade of steel along the front; a sword swept back off the crown; and behind it, where Skarmory's tail was a hook, a
# fan of eight steel blades.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, lathe, srgb, inside, unit, frames, spline, on_ell, outward, sibling, args

gl = sibling("glacirune")
Bird, vane, ramp = gl.Bird, gl.vane, gl.ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick

STEEL, PALE, STEEL2, STEEL3 = "#99A5AF", "#B9C3CA", "#76828D", "#5A6570"
DARK, DARK2 = "#46555F", "#34414A"
RED, RED2, RED3 = "#A92B43", "#8A2338", "#C23E55"
BEAK, BEAK2, INK = "#A3A9AA", "#737B80", "#20262C"

H, HR = np.array([0, -0.128, 0.776]), np.array([0.065, 0.081, 0.062])         # the head

# ---- the trunk: one line from the rump up through the neck, its half widths, and its surface ------------------------------
LINE = np.array([(0, 0.105, 0.352), (0, 0.062, 0.412), (0, 0.02, 0.482), (0, -0.02, 0.555), (0, -0.05, 0.62), (0, -0.075, 0.685), (0, -0.095, 0.748)])
RX = [0.062, 0.09, 0.112, 0.108, 0.073, 0.056, 0.05]
RY = [0.06, 0.086, 0.104, 0.1, 0.072, 0.058, 0.05]
FINE = spline(LINE, per=20); IDX = np.linspace(0, 6, len(FINE))
TAN = np.gradient(FINE, axis=0); TAN /= np.linalg.norm(TAN, axis=1, keepdims=True)
SMX, SMY = (np.interp(IDX, np.linspace(0, 6, len(spline([(0, 0, r) for r in q], per=20))), spline([(0, 0, r) for r in q], per=20)[:, 2]) for q in (RX, RY))


def trunk(a, i, lift=0.0):
    """The trunk's surface a degrees round from the front toward +X, i along its line (0 the rump, 6 the head)."""
    a, i, lift = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(i, float), np.asarray(lift, float))
    C = np.stack([np.interp(i, IDX, FINE[:, j]) for j in range(3)], -1)
    ty, tz = np.interp(i, IDX, TAN[:, 1]), np.interp(i, IDX, TAN[:, 2])
    rx, ry = np.interp(i, IDX, SMX) + lift, np.interp(i, IDX, SMY) + lift
    return C + np.stack([rx * np.sin(a), -tz * ry * np.cos(a), ty * ry * np.cos(a)], -1)


def laid(b, name, outline, lift, colour, bone, sunk=0.012, mirror=False, surface="metal"):
    """A plate cut to an outline of (degrees, place along the line), standing lift off the trunk."""
    at = lambda u, v, l: trunk(u / 0.0016, v / 0.066, l)
    b.add(name, cutout(at, [(a * 0.0016, i * 0.066) for a, i in outline], lift, sunk, 0.013), colour, bone, fuse=False, mirror=mirror, surface=surface)


def add_trunk(b):
    m, n = 33, 28
    A, I = np.meshgrid(np.arange(n) * 360 / n, np.linspace(0, 6, m))
    V = trunk(A, I).reshape(-1, 3)
    F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(m - 1) for j in range(n)]
    F += [[m * n - n + j for j in range(n)], list(range(n))[::-1]]
    b.add("trunk", outward((V, F)), DARK, "body")
    b.add("rump", ell((0, 0.1, 0.362), (0.066, 0.07, 0.056)), RED, "body")
    c, t = np.array([0, 0.045, 0.44]), unit(0, -0.5, 0.86)
    b.paint(lambda P: inside((P - c) @ t + 0.012 * np.cos(np.arctan2(P[:, 0], P[:, 1])) , 0.003), RED, on=["trunk", "rump"])
    b.paint(lambda P: inside(P[:, 1] - np.interp(P[:, 2], [0.55, 0.62, 0.69, 0.75], [-0.05, -0.085, -0.11, -0.125]), 0.004) * (P[:, 2] > 0.57) * (P[:, 2] < 0.742), RED, on=["trunk"])
    for j, (i0, i1) in enumerate(((1.75, 1.95), (2.2, 2.4), (2.65, 2.85))):                       # the dark plates' edges on flank and back
        laid(b, f"seam{j}", [(58, i0 - 0.25), (58, i1 - 0.25), (110, i1), (179.4, i1), (179.4, i0), (110, i0)], 0.004, DARK2, "body", mirror=True)
    # the breastplate: four lames, each over the one below it
    laid(b, "lame3", [(-34, 1.35), (34, 1.35), (40, 0.95), (18, 0.5), (0, 0.16), (-18, 0.5), (-40, 0.95)], 0.005, STEEL2, "body")
    laid(b, "lame2", [(-54, 1.95), (54, 1.95), (58, 1.5), (27, 1.02), (0, 0.66), (-27, 1.02), (-58, 1.5)], 0.0085, STEEL, "body")
    laid(b, "lame1", [(-66, 2.55), (66, 2.55), (68, 2.1), (32, 1.58), (0, 1.2), (-32, 1.58), (-68, 2.1)], 0.0125, STEEL2, "body")
    laid(b, "breast", [(-60, 3.5), (-24, 3.72), (0, 3.42), (24, 3.72), (60, 3.5), (74, 2.8), (34, 2.2), (0, 1.8), (-34, 2.2), (-74, 2.8)], 0.0185, PALE, "body")
    laid(b, "breastkeel", [(-3.2, 3.36), (3.2, 3.36), (2, 1.95), (-2, 1.95)], 0.0225, STEEL, "body")
    # the throat's red lames, their points down, and the gorget's steel ones round the sides and the nape
    for j in range(4):
        i = 5.45 - 0.56 * j; w = 46 - 2 * j
        laid(b, f"throat{j}", [(-w, i + 0.42), (w, i + 0.42), (w, i - 0.1), (0, i - 0.62), (-w, i - 0.1)], 0.005 + 0.0045 * (3 - j) + 0.002, (RED, RED3, RED, RED)[j], "head" if j < 3 else "body", surface="shell")
    for j in range(5):
        i = 5.55 - 0.5 * j
        def at(u, v, i=i):
            a = 44 + 272 * u
            dip = 0.16 * np.abs(np.cos(np.radians(a))) ** 2
            return trunk(a, i - 0.56 * v - dip, 0.0045 + 0.0125 * v)
        b.add(f"gorget{j}", outward(sheet(at, 33, 4, 0.009)), (STEEL, PALE)[j % 2], "head" if j < 4 else "body", fuse=False, surface="metal")
        for s in (1, -1):
            p = trunk(s * 52, i - 0.38, 0.0135); q = trunk(s * 52, i - 0.38, 0.03)
            b.add(f"rivet{j}{s}", ell(p, (0.0052,) * 3, sub=1), STEEL3, "head" if j < 4 else "body", fuse=False, surface="metal")


# ---- the wings ---------------------------------------------------------------------------------------------------------------
EX, EZ = unit(0.80, 0.60, 0), np.array([0, 0, 1.0])
WN = np.cross(EX, EZ)
ROOT = np.array([0.105, 0.0, 0.572])
ELBOW, WRIST = np.array([0.1, 0.012]), np.array([0.168, 0.232])
RAPIER = ((0, 0.6, 0.6), (0.1, 0.9, 0.9), (0.5, 1, 1), (0.8, 0.92, 0.9), (0.92, 0.6, 0.62), (1, 0.03, 0.03))


def at_wing(a, z, off=0.0):
    return ROOT + EX * a + EZ * z + WN * off


def blade(b, name, root, ang, L, w, off, red, bow=0.05, edge=STEEL, thick=0.0125):
    """A feather: a steel rapier with a red field on both its faces, ang degrees out from straight down."""
    q = math.radians(ang); d, s = np.array([math.sin(q), -math.cos(q)]), np.array([math.cos(q), math.sin(q)])
    root = np.array(root, float); t = np.array([p[0] for p in RAPIER])
    curve = lambda f, g: root + d * L * f + s * (L * bow * (f - f * f * 1.4) + g)
    for nm, lo, hi, ww, gg, th, col in (("e", 0.0, 1.0, w, 0.0, thick, edge), ("f", 0.02, 0.975, w * 0.68, -w * 0.1, thick * 1.55, red)):
        P = [at_wing(*curve(lo + (hi - lo) * f, gg), off) for f in t]
        shp, f, g, side = vane(P, np.array([p[1] for p in RAPIER]) * ww / 2, np.array([p[2] for p in RAPIER]) * ww / 2, WN, th)
        C = np.tile(srgb(col), (len(f), 1)) * (1 - 0.12 * (g > 0.5) + 0.1 * f)[:, None]
        b.add(f"{name}{nm}", shp, None, "wing{s}", tint=C, fuse=False, mirror=True, surface="metal" if nm == "e" else "shell")


def add_wings(b):
    st = dict(fuse=False, mirror=True, surface="metal")
    # the hand's long feathers
    n = 9
    for i in range(n):
        t = i / (n - 1)
        r = WRIST + np.array([-0.012 + 0.05 * t, -0.03 - 0.014 * t])
        L = 0.645 * (0.8 + 0.2 * math.sin(math.pi * (0.1 + 0.66 * t))) * (1, 0.93, 1.02, 0.95)[i % 4]
        blade(b, f"long{i}", r, -2 + 23.5 * t, L, 0.042, 0.0028 * (i - 4), (RED, RED2)[i % 2])
    # the arm's, shorter toward the body
    for i in range(6):
        t = i / 5
        r = ELBOW * (1 - t) + (WRIST - (0.012, 0.09)) * t if i > 1 else np.array([0.015 + 0.05 * i, -0.02])
        blade(b, f"arm{i}", r, -7 + 7 * t, (0.24 + 0.17 * t) * (1, 0.9)[i % 2], 0.045, -0.012 + 0.002 * i, (RED2, RED)[i % 2])
    # short ones over their roots, on both faces
    for g in (1, -1):
        for i in range(8):
            t = i / 7
            r = (np.array([0.03, 0.0]) * (1 - t * 2.4) + ELBOW * t * 2.4 if t < 0.42 else ELBOW + (WRIST + (0.012, -0.02) - ELBOW) * (t - 0.42) / 0.58) + np.array([0.012, -0.008])
            blade(b, f"short{g}{i}", r, -6 + 20 * t, 0.15 + 0.075 * t, 0.046, 0.0175 * g, (RED, RED3)[i % 2], edge=RED2, thick=0.0095)
    # the arm in its two tubes, a joint, and a pauldron
    p = lambda q, o=0.0: at_wing(q[0], q[1], o)
    b.add("upper", outward(tube([p((-0.03, -0.012)), p(ELBOW * 0.6), p(ELBOW)], [0.036, 0.031, 0.029], seg=14, per=4)), STEEL2, "wing{s}", **st)
    b.add("elbow", ell(p(ELBOW), (0.034, 0.034, 0.034), sub=3), DARK, "wing{s}", **st)
    b.add("fore", outward(tube([p(ELBOW + (0.004, 0.018)), p((0.142, 0.12)), p(WRIST + (-0.004, -0.02))], [0.028, 0.029, 0.026], seg=14, per=5)), STEEL2, "wing{s}", **st)
    V, F = ell((0, 0, 0), (0.064, 0.066, 0.058), sub=3)
    V[:, 2] = np.where(V[:, 2] < -0.012, -0.012 + (V[:, 2] + 0.012) * 0.2, V[:, 2])
    b.add("pauldron", (V + np.array([0.104, 0.0, 0.592]), F), PALE, "wing{s}", **st)
    # the hand's own steel: a long blade down the front of the outer feathers and a shorter point down the arm
    for nm, P, w in (("lead", [WRIST + (-0.028, -0.02), WRIST + (0.0, 0.022), WRIST + (0.045, 0.0), WRIST + (0.115, -0.11), WRIST + (0.178, -0.255)], [0.03, 0.05, 0.05, 0.034, 0.002]),
                     ("inner", [WRIST + (0.004, 0.012), WRIST + (0.004, -0.05), WRIST + (0.0, -0.14), WRIST + (-0.012, -0.235)], [0.046, 0.05, 0.036, 0.002])):
        L = spline([(*q, 0) for q in P], n=17)[:, :2]; ww = np.interp(np.linspace(0, 1, 17), np.linspace(0, 1, len(w)), w) / 2
        shp, f, g, side = vane([p(q) for q in L], ww, ww, WN, 0.036)
        b.add(nm, shp, None, "wing{s}", tint=np.tile(srgb(PALE), (len(f), 1)) * (1 - 0.35 * (g > 0.5))[:, None], **st)


# ---- the fan of the tail ------------------------------------------------------------------------------------------------------
def add_tail(b):
    # its plane looks at the front camera and, from behind, at the back one: out to the right and back
    side = unit(0.84, 0.54, 0); O = np.array([0.015, 0.135, 0.36]); N = unit(0.54, -0.84, 0.12)
    ramp_ = [(0, STEEL3), (0.25, STEEL2), (0.7, STEEL), (1, PALE)]
    n = 8
    for i in range(n):
        t = i / (n - 1); q = math.radians(-15 + 84 * t)
        d = unit(*(side * math.sin(q) + np.array([0, 0.12, -1.0]) * math.cos(q)))
        L = (0.2 + 0.03 * i) if i < 6 else 0.35 - 0.02 * (i - 5)
        P = [O + d * L * f + np.array([0, 0.02, 0]) * f + N * (0.0035 * (-1) ** i) for f in (0, 0.12, 0.35, 0.62, 0.82, 0.93, 1)]
        w = np.array([0.42, 0.55, 0.8, 1, 0.94, 0.6, 0.03]) * 0.0195
        shp, f, g, s = vane(P, w, w, N, 0.021)
        b.add(f"tail{i}", shp, None, "tail", tint=ramp(f, ramp_) * (1 - 0.3 * (g > 0.5) - 0.0 * s)[:, None], fuse=False, surface="metal")
    for g in (1, -1):                                                                     # the red coverts over its root, on both faces
        for i in range(4):
            q = math.radians(-6 + 74 * i / 3); d = unit(*(side * math.sin(q) + np.array([0, 0.12, -1.0]) * math.cos(q)))
            P = [O + N * 0.014 * g + d * 0.125 * f for f in (-0.1, 0.2, 0.6, 0.85, 1)]
            w = np.array([0.7, 1, 0.9, 0.5, 0.03]) * 0.022
            shp, f, gg, s = vane(P, w, w, N, 0.014)
            b.add(f"tailred{g}{i}", shp, (RED, RED2)[i % 2], "tail", fuse=False, surface="shell")
    b.add("tailroot", ell(O + (-0.008, -0.018, 0.004), (0.045, 0.04, 0.04)), RED, "tail")


def add_legs(b):
    st = dict(fuse=False, mirror=True, surface="metal")
    HC, TR = np.array([0.082, 0.035, 0.345]), np.array([0.058, 0.07, 0.092])
    b.add("thigh", ell(HC, TR, rot=(10, -6, 0)), RED, "leg{s}", mirror=True)
    KNEE, ANK = np.array([0.094, 0.012, 0.248]), np.array([0.098, 0.036, 0.138])
    at = lambda u, v, l: HC + (0.004, -0.004, 0) + np.stack([np.cos(v / 0.08) * np.sin(u / 0.06), -np.cos(v / 0.08) * np.cos(u / 0.06), np.sin(v / 0.08)], -1) * (TR + np.asarray(l)[..., None] + 0.002)
    big = [(-1, 0.45), (-0.45, 1), (0.5, 1), (1, 0.4), (0.8, -0.65), (0.15, -1), (-0.7, -0.7)]
    b.add("tasset", cutout(at, [(0.058 + 0.034 * x, 0.006 + 0.052 * y) for x, y in big], 0.008, 0.016, 0.02), STEEL, "leg{s}", **st)
    b.add("tassetin", cutout(at, [(0.058 + 0.022 * x, 0.006 + 0.036 * y) for x, y in big], 0.0125, 0.01, 0.02), STEEL2, "leg{s}", **st)
    b.add("hipband", cutout(at, [(-0.03, 0.078), (0.03, 0.098), (0.13, 0.092), (0.17, 0.07), (0.17, 0.055), (0.125, 0.076), (0.03, 0.08), (-0.03, 0.06)], 0.007, 0.014, 0.02), STEEL2, "leg{s}", **st)
    b.add("kneecap", ell(KNEE + (0.002, -0.014, 0.006), (0.031, 0.029, 0.037), sub=3), STEEL, "leg{s}", **st)
    b.add("kneejoint", ell(KNEE + (0, 0.012, -0.018), (0.03, 0.03, 0.028), sub=3), DARK, "leg{s}", **st)
    d = unit(*(ANK - KNEE)); L = np.linalg.norm(ANK - KNEE)
    prof = [(0, 0.012), (0.024, 0.012)]
    for j in range(3):
        z = 0.018 + (L - 0.02) * j / 3
        prof += [(0.029 - 0.0015 * j, z), (0.0245 - 0.001 * j, z + L * 0.27)]
    prof += [(0.031, L - 0.008), (0.031, L + 0.008), (0, L + 0.008)]
    b.add("shin", lathe(KNEE, d, prof, seg=20), STEEL, "leg{s}", **st)
    b.add("spur", hull([KNEE + q for q in ((0.012, 0.018, -0.01), (-0.012, 0.018, -0.01), (0, 0.03, -0.045), (0, 0.014, -0.05), (0, 0.054, 0.024))]), DARK, "leg{s}", **st)
    F0 = ANK + (0, -0.004, -0.018)
    b.add("foot", ell(F0, (0.03, 0.032, 0.022), sub=3), STEEL2, "leg{s}", **st)
    for i, a in enumerate((-34, 2, 36, 176)):
        q = math.radians(a); e = np.array([math.sin(q), -math.cos(q), 0]); T = 0.07 if a != 176 else 0.048
        P = [F0, F0 + e * T * 0.5 + (0, 0, 0.004), F0 + e * T - (0, 0, 0.008)]
        b.add(f"toe{i}", outward(tube(P, [0.0185, 0.0165, 0.015], seg=10, per=3)), STEEL, "leg{s}", **st)
        b.add(f"claw{i}", lick([P[2] - e * 0.004, P[2] + e * 0.018 + (0, 0, 0.0), P[2] + e * 0.03 - (0, 0, 0.0235)], [0.0125, 0.0105, 0.0015], (0, 0, 1), 0.95), PALE, "leg{s}", fuse=False, mirror=True, surface="shell")


# ---- the head -----------------------------------------------------------------------------------------------------------------
def add_head(b):
    b.add("head", ell(H, HR), STEEL, "head")
    b.add("cheek", ell(H + (0.03, -0.03, -0.022), (0.036, 0.045, 0.036)), STEEL, "head", mirror=True)
    b.add("chin", ell(H + (0, -0.03, -0.036), (0.038, 0.055, 0.03)), DARK, "head")
    gl.beak(b, H + (0, 0.0, -0.004), lambda t: ramp(t, [(0, BEAK), (0.6, BEAK), (1, "#D9DDDE")]), BEAK2, size=0.86)
    # the helm's brow: a ridge from the beak's root out over each eye, and the plate of the forehead between
    P = [H + np.array(p) for p in ((0.012, -0.088, 0.018), (0.04, -0.072, 0.029), (0.062, -0.038, 0.041), (0.068, 0.004, 0.047), (0.062, 0.036, 0.05))]
    b.add("brow", lick(P, [0.011, 0.0165, 0.018, 0.014, 0.002], (0, 0, 1), 0.75), PALE, "head", fuse=False, mirror=True, surface="metal")
    b.add("forehead", lick([H + (0, -0.088, 0.02), H + (0, -0.055, 0.048), H + (0, 0.0, 0.062), H + (0, 0.05, 0.05)], [0.017, 0.027, 0.034, 0.02], (0, 0, 1), 0.55), STEEL, "head", fuse=False, surface="metal")
    # the red points behind the eye
    for i, (dz, d, L) in enumerate(((0.008, (0.5, 1, 0.22), 0.075), (-0.016, (0.42, 1, -0.12), 0.062))):
        d = unit(*d); o = H + np.array([0.05, 0.02, dz])
        b.add(f"tuft{i}", lick([o, o + d * L * 0.45, o + d * L], [0.015, 0.0145, 0.0012], (1, -0.4, 0), 0.6), (RED, RED2)[i], "head", fuse=False, mirror=True, surface="shell")
    # the sword: a solid of four long faces off the crown, back and up, turned toward the front camera
    yaw = math.radians(24)
    f = np.array([math.sin(yaw), math.cos(yaw), 0]); s = np.array([math.cos(yaw), -math.sin(yaw), 0]); z = np.array([0, 0, 1.0])
    S0 = H + (0, 0.0, 0.05)
    ST = [(-0.04, -0.006, 0.02, 0.018), (0.045, 0.014, 0.019, 0.015), (0.072, 0.029, 0.026, 0.0145), (0.21, 0.092, 0.0195, 0.011), (0.315, 0.128, 0.0, 0.0)]
    for i, (p, q) in enumerate(zip(ST, ST[1:])):
        pts = []
        for (y, h, w, t) in (p, q):
            c = S0 + f * y + z * h; u = unit(*(z - f * 0.42))
            pts += [c + u * w, c - u * w, c + s * t, c - s * t] if w else [c]
        b.add(f"sword{i}", hull(pts, merge=1), PALE if i > 1 else STEEL, "head", fuse=False, surface="metal")


def look(u, v):
    C = np.tile(srgb("#EDF1F2"), (len(u), 1)); r = np.hypot((u + 0.1) / 0.6, (v + 0.1) / 0.8)
    C[r < 1] = srgb("#7F8F9A"); C[r < 0.56] = srgb(INK)
    C[np.hypot((u + 0.3) / 0.13, (v - 0.12) / 0.15) < 1] = (1, 1, 1)
    return C


def rapierwing(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_trunk(b); add_legs(b); add_head(b); add_wings(b); add_tail(b)
    b.build(voxel=0.0075, smooth=4, band=0.006, wband=0.04)
    gl.eyes(b, H, HR, look, STEEL, INK, de=(0.66, -0.74, 0.06), half=(0.03, 0.0235), shut=1.0)
    k.export(out)


if __name__ == "__main__":
    rapierwing(*args())
