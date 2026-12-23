# Duskenblade (No. 2937 of our own, grown from Ceruledge) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/duskenblade.py -- <the export's Duskenblade.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2937-Duskenblade.jpg): Ceruledge grown into a grave knight: tall and
# lean in violet-black plate that laps like a beetle's, cold fire showing at its joints and between its ribs, a closed helm
# with burning blue eyes, a ring of thorns hung over it, blue flame on its broken shoulders and a torn cloak of the same
# fire; its two blades joined at the hilt into one long glaive, a curved blade of flame on an iron spine at either end,
# held across its body in both hands.
# The glaive lies in a plane of its own (glaive_at), written in the drawing's pixels as the game's front camera sees them.
# The metal, the bands and the tongues of flame are pyropaladin.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, srgb, inside, smoothstep, unit, spline, axes, outward, boxy, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum"); eyes5, cast_on = ph.eyes5, ph.cast_on
py = sibling("pyropaladin"); brush, sheen, metal, shrink, hem, claw = py.brush, py.sheen, py.metal, py.shrink, py.hem, py.claw
ease = sibling("aurelias").ease

IRON = ("#100E22", "#241F3B", "#494276")
IRONLT = ("#191631", "#312C52", "#5D5594")
SUIT, SUITLT, INK = "#100F1B", "#1D1A2E", "#0A0912"
STEEL = ("#25242F", "#4A4956", "#8A8A9A")
CYAN, BLUE, VIOLET, INDIGO, PALE = "#8FE2FA", "#6FA2F2", "#7A72E6", "#4A47A2", "#D8F8FF"
LIT = "#70B8FF"
K = 0.00128


# ==== the body ===============================================================================================================
SHO = np.array([0.158, 0.004, 0.846])
ELR, HAR = np.array([0.262, 0.004, 0.668]), np.array([0.316, -0.064, 0.79])
ELL_, HAL = np.array([-0.232, 0.012, 0.672]), np.array([-0.164, -0.092, 0.534])
LEG = [np.array(p) for p in ((0.076, 0.0, 0.6), (0.122, -0.022, 0.352), (0.142, 0.018, 0.112), (0.148, -0.02, 0.036))]


def add_body(b):
    B = lambda n, c, r, col=SUIT, bone="body", **kw: b.add(n, ell(c, r, **kw), col, bone)
    B("chest", (0, -0.008, 0.79), (0.128, 0.09, 0.1), deform=boxy(2.4)); B("upper", (0, 0.008, 0.852), (0.142, 0.07, 0.048)); B("waist", (0, 0.0, 0.672), (0.08, 0.066, 0.085)); B("pelvis", (0, 0.004, 0.594), (0.1, 0.078, 0.062))
    b.add("neck", tube([(0, 0.004, 0.86), (0, -0.006, 0.93)], [0.054, 0.048]), SUIT, "head")
    b.add("armR", tube([SHO, (SHO + ELR) / 2 + (0.006, 0, 0), ELR], [0.056, 0.05, 0.042]), SUIT, "armR"); b.add("foreR", tube([ELR, HAR], [0.04, 0.032]), SUIT, "armR")
    b.add("armL", tube([SHO * (-1, 1, 1), (SHO * (-1, 1, 1) + ELL_) / 2 - (0.006, 0, 0), ELL_], [0.056, 0.05, 0.042]), SUIT, "armL"); b.add("foreL", tube([ELL_, HAL], [0.04, 0.032]), SUIT, "armL")
    b.add("thigh", tube([LEG[0], (LEG[0] + LEG[1]) / 2 + (0.004, 0.0, 0), LEG[1]], [0.072, 0.066, 0.046]), SUIT, "leg{s}", mirror=True); b.add("shin", tube([LEG[1], LEG[1] * 0.68 + LEG[2] * 0.32 + (0.002, 0.016, 0), LEG[2]], [0.044, 0.053, 0.034]), SUIT, "leg{s}", mirror=True)
    b.add("foot", ell((0.15, -0.034, 0.034), (0.04, 0.074, 0.034), deform=boxy(2.3)), IRON[1], "leg{s}", mirror=True)
    # the cold light within: at the elbows, the knees and the ankles
    for z, h in ((0.352, 0.03), (0.092, 0.02)):
        b.paint(lambda P, z=z, h=h: inside(np.abs(P[:, 2] - z) - h, 0.004) * (np.abs(P[:, 0]) > 0.05), BLUE, on=["thigh", "shin", "foot"]); b.paint(lambda P, z=z, h=h: 0.9 * inside(np.abs(P[:, 2] - z) - h * 0.45, 0.006) * (np.abs(P[:, 0]) > 0.05), CYAN, on=["thigh", "shin", "foot"])


def add_torso(b, tree):
    at = cast_on(tree, (0, -1, 0.0)); both = lambda O: [(-u, v) for u, v in O]
    M = lambda n, O, l=0.005, t=IRON, s=0.012: metal(b, n, cutout(at, O, l, s, 0.032), t, "body"); pair = lambda n, O, l=0.005, t=IRON: (M(n + "r", O, l, t), M(n + "l", both(O), l, t))
    # fire between the ribs, either side of the spine of plates
    for s in (1, -1):
        for j, (O, c, l) in enumerate((([(0.03, 0.745), (0.062, 0.755), (0.088, 0.74), (0.084, 0.7), (0.072, 0.655), (0.05, 0.622), (0.034, 0.612), (0.036, 0.66)], VIOLET, 0.003), ([(0.034, 0.735), (0.05, 0.722), (0.058, 0.742), (0.066, 0.705), (0.056, 0.68), (0.06, 0.65), (0.042, 0.625), (0.037, 0.67)], CYAN, 0.0055))):
            b.add(f"ribfire{s}{j}", cutout(at, [(s * u, v) for u, v in O], l, 0.008, 0.03), c, "body", fuse=False, glow=LIT, surface="skin")
    pair("rib", [(0.03, 0.758), (0.072, 0.738), (0.118, 0.748), (0.124, 0.775), (0.07, 0.768)], 0.008); pair("rib2", [(0.088, 0.728), (0.122, 0.742), (0.118, 0.712), (0.094, 0.7), (0.07, 0.716)], 0.007)
    pair("pec", [(0.0, 0.80), (0.03, 0.836), (0.06, 0.832), (0.11, 0.846), (0.128, 0.81), (0.122, 0.776), (0.085, 0.765), (0.045, 0.776), (0.012, 0.752), (0, 0.757)], 0.0075, IRONLT)
    # the great V over them, its point low on the breast
    M("vee", [(0, 0.752), (0.026, 0.79), (0.052, 0.825), (0.088, 0.846), (0.098, 0.872), (0.062, 0.872), (0.034, 0.862), (0, 0.852), (-0.034, 0.862), (-0.062, 0.872), (-0.098, 0.872), (-0.088, 0.846), (-0.052, 0.825), (-0.026, 0.79)], 0.0135, IRONLT)
    M("veeline", [(0, 0.752), (0.0045, 0.8), (0, 0.852), (-0.0045, 0.8)], 0.0165, ("#4A4378", "#6E66A6", "#9890CC"), 0.008)
    for i, (z, w, h) in enumerate(((0.6, 0.034, 0.075), (0.645, 0.034, 0.07), (0.69, 0.036, 0.07), (0.735, 0.036, 0.065))):          # the spine of plates, each over the one beneath
        M(f"spine{i}", [(0, z - 0.032), (w, z + 0.008), (w * 0.94, z + h * 0.6), (0, z + h * 0.35), (-w * 0.94, z + h * 0.6), (-w, z + 0.008)], 0.007 + 0.002 * i, IRON if i % 2 else IRONLT)
    back = cast_on(tree, (0, 1, 0.1)); metal(b, "nape", cutout(back, [(0, 0.76), (0.045, 0.82), (0.104, 0.852), (0.092, 0.872), (0.04, 0.888), (-0.04, 0.888), (-0.092, 0.872), (-0.104, 0.852), (-0.045, 0.82)], 0.012, 0.016, 0.035), IRONLT, "body")
    # the collar: tall plates that stand about the neck, the outer pair pointed like wings
    ring = lambda a, z, l: np.stack([(0.066 + 0.42 * (np.asarray(z) - 0.86) + np.asarray(l)) * 1.15 * np.sin(np.radians(np.asarray(a) * 1000)), 0.006 - (0.066 + 0.42 * (np.asarray(z) - 0.86) + np.asarray(l)) * np.cos(np.radians(np.asarray(a) * 1000)), np.asarray(z)], -1)
    A = np.concatenate([np.arange(34, 181, 7.0)]); hi = np.interp(A, [34, 60, 100, 180], [0.885, 0.925, 0.95, 0.955])
    for s in (1, -1):
        metal(b, f"collar{s}", hem(ring, s * A / 1000, 0.85, hi, 0.004, 0.01), IRON, "body")
        w = [np.array(p) * (s, 1, 1) for p in ((0.088, -0.074, 0.835), (0.14, -0.062, 0.845), (0.12, 0.045, 0.86), (0.1, -0.02, 0.86), (0.15, -0.02, 0.862), (0.128, -0.05, 0.985), (0.134, 0.0, 0.94))]; V, F = hull(w); metal(b, f"wing{s}", (V, F), IRONLT, "body")
        w = [np.array(p) * (s, 1, 1) for p in ((0.055, -0.083, 0.845), (0.1, -0.082, 0.835), (0.075, -0.06, 0.86), (0.105, -0.05, 0.85), (0.094, -0.058, 0.945), (0.085, -0.03, 0.9))]; V, F = hull(w); metal(b, f"wingin{s}", (V, F), IRON, "body")


# ==== limbs in lapped plate ==================================================================================================
def limb(A, B, r0, r1, swell=0.0, bow=(0, 0, 0)):
    """The skin of a limb from A to B: at(a thousandths of a degree round from its front, s from 0 to 1 along, lift)."""
    A, B, bow = np.array(A, float), np.array(B, float), np.array(bow, float); d = unit(*(B - A)); f = np.array([0, -1.0, 0]) - d * -d[1]
    if np.linalg.norm(f) < 0.3:
        f = np.array([0, 0, 1.0]) - d * d[2]
    f = unit(*f); x = np.cross(d, f) * (1 if np.cross(d, f)[0] > 0 else -1)
    def at(a, s, l):
        a, s, l = np.broadcast_arrays(np.radians(np.asarray(a, float) * 1000), np.asarray(s, float), np.asarray(l, float)); r = r0 + (r1 - r0) * s + swell * np.sin(np.clip(s, 0, 1) * math.pi) + l
        return A + (B - A) * s[..., None] + bow * np.sin(np.clip(s, 0, 1) * math.pi)[..., None] + (f * np.cos(a)[..., None] + x * np.sin(a)[..., None]) * r[..., None]
    return at


RING = np.concatenate([np.arange(-180, -45, 22.5), np.arange(-45, 46, 9.0), np.arange(67.5, 181, 22.5)])


def lames(b, name, at, rows, bone, tones=(IRON, IRONLT), point=0.06, mirror=False, up=False):
    """Plates that lap down a limb, each drawn to a point in front: rows is [(from, to, lift)...]."""
    p = point * np.clip(1 - np.abs(RING) / 50, 0, 1) ** 1.1
    for i, (s0, s1, l) in enumerate(rows):
        lean = lambda a, s, h, s0=s0, s1=s1: at(a, s, h - 0.004 + 0.0125 * np.clip((s - s0) / (s1 - s0) if not up else (s1 - s) / (s1 - s0), 0, 1.2))      # each tucked in above and standing off below
        metal(b, f"{name}{i}", hem(lean, RING / 1000, (s0 - p) if up else np.full(len(RING), s0) + p * 0.55, (s1 + p) if not up else s1 - p * 0.55, l, 0.0085), tones[i % 2], bone, mirror=mirror)


def add_legs(b):
    th = limb(LEG[0] + (0.006, 0, 0), LEG[1], 0.074, 0.05, 0.003); sh = limb(LEG[1], LEG[2], 0.045, 0.036, 0.013, (0.001, 0.012, 0)); pair = lambda n, s, t: metal(b, n, s, t, "leg{s}", mirror=True)
    lames(b, "cuisse", th, [(0.12, 0.42, 0.003), (0.34, 0.6, 0.006), (0.54, 0.8, 0.0085)], "leg{s}", mirror=True); lames(b, "greave", sh, [(0.18, 0.46, 0.0075), (0.4, 0.68, 0.0055), (0.62, 0.92, 0.0055)], "leg{s}", point=0.09, mirror=True)
    # the knee: a pointed plate, two that wing it
    k_ = LEG[1] + (0.004, -0.05, 0.012); pair("knee", hull([k_ + p for p in ((0, -0.012, 0.075), (0.034, 0.012, 0.03), (-0.034, 0.012, 0.03), (0.026, 0.004, -0.03), (-0.026, 0.004, -0.03), (0, -0.026, 0.01), (0, 0.0, -0.052), (0.03, 0.03, 0.0), (-0.03, 0.03, 0.0))]), IRONLT)
    for s in (1, -1):
        pair(f"kneewing{s}", hull([k_ + np.array(p) * (s, 1, 1) for p in ((0.03, 0.016, 0.02), (0.03, 0.024, -0.032), (0.056, 0.05, -0.02), (0.054, 0.05, 0.02), (0.052, 0.018, 0.0), (0.05, 0.036, 0.075))]), IRON)
        pair(f"shinlight{s}", cutout(sh, [(s * 0.030, 0.58), (s * 0.050, 0.5), (s * 0.056, 0.47), (s * 0.046, 0.57)], 0.0185, 0.008, 0.03), (BLUE, CYAN, PALE)); pair(f"shinlightb{s}", cutout(sh, [(s * 0.034, 0.76), (s * 0.052, 0.68), (s * 0.058, 0.65), (s * 0.05, 0.75)], 0.0165, 0.008, 0.03), (BLUE, CYAN, PALE))
    pair("instep", hull([(0.112, -0.05, 0.03), (0.19, -0.05, 0.03), (0.118, 0.0, 0.074), (0.182, 0.0, 0.074), (0.15, -0.045, 0.075), (0.15, -0.095, 0.052), (0.12, -0.08, 0.02), (0.182, -0.08, 0.02)]), IRONLT)
    for i, (x, y, L, tw) in enumerate(((0.117, -0.088, 0.088, -0.16), (0.15, -0.1, 0.104, 0.03), (0.184, -0.086, 0.088, 0.24))):
        d = unit(tw, -1, 0); p = np.array([x, y, 0.026]); pair(f"claw{i}", hull([p + d * -0.012 + q for q in ((0.0155, 0, 0.012), (-0.0155, 0, 0.012), (0.0165, 0, -0.022), (-0.0165, 0, -0.022), (0, 0, 0.024))] + [p + d * L * 0.5 + q for q in ((0.0115, 0, 0.004), (-0.0115, 0, 0.004), (0, 0, 0.018), (0.01, 0, -0.022), (-0.01, 0, -0.022))] + [p + d * L + (0, 0, -0.024)]), IRON if i % 2 else IRONLT)
    pair("heel", claw([(0.148, 0.03, 0.032), (0.15, 0.058, 0.032), (0.152, 0.08, 0.044), (0.153, 0.092, 0.066)], 0.0125), IRON)


def add_tassets(b):
    """The hips' long pointed plates and the short one before the loins."""
    def cone(a, z, l):
        a, z, l = np.radians(np.asarray(a, float) * 1000), np.asarray(z, float), np.asarray(l, float); r = 0.092 + 0.34 * np.clip(0.655 - z, 0, 1) + l; return np.stack([r * 1.12 * np.sin(a), 0.004 - r * np.cos(a), z], -1)
    q = lambda P, s: [(s * a / 1000, z) for a, z in P]
    for s in (1, -1):
        metal(b, f"tasset{s}", cutout(cone, q([(30, 0.66), (40, 0.585), (52, 0.51), (66, 0.448), (78, 0.4), (92, 0.47), (104, 0.56), (108, 0.655)], s), 0.012, 0.013, 0.03), IRON, "body"); metal(b, f"tassetin{s}", cutout(cone, q([(35, 0.655), (50, 0.555), (66, 0.475), (76, 0.44), (72, 0.53), (60, 0.6), (56, 0.655)], s), 0.0175, 0.012, 0.03), IRONLT, "body")
        metal(b, f"rear{s}", cutout(cone, q([(112, 0.655), (118, 0.58), (138, 0.53), (160, 0.56), (178, 0.61), (178, 0.655)], s), 0.008, 0.013, 0.03), IRON, "body")
    metal(b, "loin", cutout(cone, [(-0.026, 0.65), (0.026, 0.65), (0.03, 0.6), (0.016, 0.555), (0, 0.51), (-0.016, 0.555), (-0.03, 0.6)], 0.01, 0.013, 0.03), IRON, "body")


def add_arms(b):
    for sd, s, E, H in (("R", 1, ELR, HAR), ("L", -1, ELL_, HAL)):
        S = SHO * (s, 1, 1); bone = f"arm{sd}"; up = limb(S, E, 0.06, 0.046, 0.004); fo = limb(E, H, 0.042, 0.034, 0.008); C = np.array([0.168 * s, 0.004, 0.856])
        # the broken pauldron, black and torn, over lames whose hind points stand out
        V, F = ell(C, (0.071, 0.077, 0.066), deform=lambda V: V * (1 + 0.07 * np.sin(V[:, 0] * 9 + V[:, 1] * 7) * np.sin(V[:, 2] * 8))[:, None], sub=3); b.add(f"broken{sd}", (V, F), SUITLT, "body", fuse=False, surface="metal")
        O = lambda a, t, l: C + np.stack([np.cos(np.radians(np.asarray(t) * 1000)) * np.cos(np.radians(np.asarray(a) * 1000)) * s, -np.cos(np.radians(np.asarray(t) * 1000)) * np.sin(np.radians(np.asarray(a) * 1000)), np.sin(np.radians(np.asarray(t) * 1000))], -1) * (np.array([0.076, 0.083, 0.07]) + np.asarray(l)[..., None])
        Q = np.arange(-120, 121, 10.0); metal(b, f"pauldron{sd}", hem(O, Q / 1000, (-26 - 12 * np.clip(1 - np.abs(Q - 10) / 45, 0, 1)) / 1000, (6 + 16 * np.abs(np.sin(np.radians(Q * 2.1)))) / 1000, 0.006 + 0.012 * 0, 0.014), IRONLT, "body")
        for i, (t, r) in enumerate(((0.2, 0.082), (0.38, 0.075), (0.56, 0.067))):
            p = S + (E - S) * t; d = unit(*(E - S)); out_ = unit(s, 0.0, 0.0) - d * (unit(s, 0, 0) @ d); out_ = unit(*out_); f = np.cross(d, out_); pts = []
            for a in np.linspace(-100, 100, 9):
                q = math.radians(a); e = out_ * math.cos(q) + f * math.sin(q); far = 0.018 * max(math.cos(q), 0) ** 3; pts += [p + e * r - d * 0.018, p + e * (r + 0.008 + far) + d * (0.022 + far * 0.9), p + e * (r - 0.016) + d * 0.014]
            V, F = hull(pts); metal(b, f"lame{sd}{i}", (V, F), (IRON, IRONLT)[i % 2], bone)
        b.add(f"elbow{sd}", ell(E, (0.046, 0.046, 0.046), sub=3), None, bone, tint=ramp((ell(E, (0.046, 0.046, 0.046), sub=3)[0][:, 2] - E[2]) / 0.046, [(-1, VIOLET), (0.2, BLUE), (1, CYAN)]), fuse=False, glow=LIT, surface="skin")
        # the gauntlet, three blades down its outer side
        lames(b, f"gaunt{sd}", fo, [(0.1, 0.5, 0.0085), (0.44, 0.82, 0.006)], bone, point=0.1); d = unit(*(H - E)); L = np.linalg.norm(H - E); o_ = np.array([s * 1.0, 0.35, 0.1]); o_ = unit(*(o_ - d * (o_ @ d))); f = np.cross(d, o_)
        for i, (t, h) in enumerate(((0.12, 0.09), (0.42, 0.072), (0.68, 0.05))):
            p = E + d * L * t + o_ * 0.04; metal(b, f"fin{sd}{i}", hull([p + d * 0.03 + f * 0.011, p + d * 0.03 - f * 0.011, p - d * 0.03 + f * 0.012, p - d * 0.03 - f * 0.012, p + o_ * 0.018 + d * 0.012, p - o_ * 0.02 + d * 0.03, p - o_ * 0.02 - d * 0.03, p + o_ * 0.03 - d * h]), IRONLT if i % 2 else IRON, bone)
        metal(b, f"wrist{sd}", lathe(E + d * L * 0.86, d, [(0, -0.008), (0.036, -0.008), (0.041, 0), (0.036, 0.008), (0, 0.008)], seg=20), (VIOLET, BLUE, CYAN), bone)
        # the fist closed round the shaft
        b.add(f"palm{sd}", ell(H + d * 0.012, (0.035, 0.035, 0.035), deform=boxy(2.6), sub=3), IRON[1], bone, fuse=False, surface="metal"); x = unit(*(SHAFT[1] - SHAFT[0])); n_ = unit(*np.cross(x, d))
        for i in range(4):
            c = H + d * 0.014 + x * 0.0185 * (i - 1.5); P = [c + (d * math.cos(q) * 0.036 + n_ * math.sin(q) * 0.036) for q in np.radians([-115, -60, 0, 60, 115])]; V, F = tube(P, [0.0095, 0.0115, 0.012, 0.011, 0.007], seg=7, per=2); metal(b, f"finger{sd}{i}", (V, F), IRONLT if i % 2 else IRON, bone)


# ==== the glaive =============================================================================================================
RIGHT, NEAR = np.array([math.cos(0.55), math.sin(0.55), 0]), np.array([math.sin(0.55), -math.cos(0.55), 0])      # as the front camera sees the ground
SLOPE, AHEAD = 0.52, 0.097; ACROSS = unit(*(NEAR - RIGHT * SLOPE))


def glaive_at(u, v, l):
    """A place of the drawing (its pixels a thousandth each) in the glaive's plane, lifted toward the camera."""
    r, z = (np.asarray(u, float) * 1000 - 550) * K, (965 - np.asarray(v, float) * 1000) * K; return RIGHT * r[..., None] + NEAR * (AHEAD + SLOPE * r)[..., None] + np.array([0, 0, 1.0]) * z[..., None] + ACROSS * np.asarray(l, float)[..., None]


SHAFT = [glaive_at(np.array(x / 1000), np.array(y / 1000), np.array(0.0)) for x, y in ((338, 598), (780, 304))]
FLAME = [(170, 765), (198, 690), (190, 620), (240, 550), (230, 600), (255, 632), (280, 590), (280, 500), (310, 440), (382, 388), (362, 440), (375, 485), (410, 490), (432, 440), (452, 392), (462, 430), (500, 370), (492, 300), (465, 275), (490, 200), (538, 138), (518, 200), (530, 258), (548, 265), (558, 350), (590, 310), (600, 232), (625, 318), (670, 220), (687, 65),
         (715, 150), (732, 270), (722, 370), (690, 480), (620, 565), (655, 560), (590, 650), (480, 740), (395, 800), (385, 835), (330, 880), (220, 985), (270, 920), (280, 850), (240, 810)]
HEART = [(235, 660), (265, 655), (305, 600), (338, 465), (360, 560), (430, 500), (470, 470), (515, 330), (540, 440), (590, 400), (604, 335), (640, 350), (684, 250), (680, 360), (640, 470), (560, 590), (430, 700), (380, 740), (300, 890), (320, 800), (262, 780)]
SPINE = [(105, 768), (205, 760), (240, 685), (320, 660), (345, 612), (440, 580), (585, 440), (560, 530), (430, 672), (425, 655), (390, 660), (325, 775), (240, 828), (190, 830), (170, 875), (125, 890)]


def add_glaive(b):
    a, n = np.array([0.766, -0.643]), np.array([-0.643, -0.766]); al, nl = unit(-0.77, 0.638, 0)[:2], unit(-0.638, -0.77, 0)[:2]
    def low(P):                                                                              # the lower blade is the upper one turned about, its flames upward too
        P = np.array(P, float) - (120, 830); s, w = P @ a / 3, P @ n / 3; return [tuple((np.array([338, 600]) + al * x + nl * y) / 1000) for x, y in zip(s, w)]
    high = lambda P: [((740 + x / 3) / 1000, (30 + y / 3) / 1000) for x, y in P]
    for i, f in enumerate((high, low)):
        tip = np.array(f([(687, 65)])[0]); root = np.array(f([(140, 830)])[0]); L = np.linalg.norm(tip - root); d = (tip - root) / L
        def put(name, P, l, thick, stops, glow=LIT, **kw):
            V, F = cutout(glaive_at, f(P), l, thick, 0.04); r = (V @ RIGHT) / K / 1000 + 0.55; z = 0.965 - V[:, 2] / K / 1000; s = (np.stack([r, z], 1) - root) @ d / L; b.add(f"{name}{i}", (V, F), None, "body", tint=ramp(s, stops), fuse=False, glow=glow, surface="skin")
        put("blade", FLAME, 0.007, 0.014, [(0, INDIGO), (0.4, "#6A62DA"), (0.8, VIOLET), (1, "#8F86F0")]); put("bladeheart", HEART, 0.0105, 0.021, [(0, CYAN), (0.45, "#7FC4F8"), (1, "#86A4F6")])
        metal(b, f"iron{i}", cutout(glaive_at, f(SPINE), 0.017, 0.034, 0.04), STEEL, "body"); b.add(f"gem{i}", cutout(glaive_at, f([(240, 742), (270, 705), (322, 700), (300, 740), (255, 765)]), 0.0195, 0.039, 0.05), VIOLET, "body", fuse=False, glow=LIT)
        metal(b, f"ironedge{i}", cutout(glaive_at, f([(345, 625), (445, 592), (572, 462), (540, 530), (440, 630), (380, 640)]), 0.0185, 0.037, 0.05), ("#14131C", "#2C2B38", "#5A5968"), "body")
    A, B = np.array(SHAFT[0]), np.array(SHAFT[1]); d = unit(*(B - A)); L = np.linalg.norm(B - A)
    metal(b, "shaft", lathe(A - d * 0.03, d, [(0, 0), (0.0125, 0), (0.0125, L + 0.06), (0, L + 0.06)], seg=12), STEEL, "body")
    for i, (t, q) in enumerate(((0.0, 1), (1.0, -1))):
        c = A + (B - A) * t; metal(b, f"collarring{i}", lathe(c - d * 0.02, d, [(0, 0), (0.017, 0), (0.021, 0.006), (0.0175, 0.012), (0.0175, 0.026), (0.0225, 0.032), (0.0225, 0.038), (0.016, 0.042), (0, 0.042)], seg=14), STEEL, "body")
    for i, t in enumerate((0.27, 0.3, 0.33, 0.68, 0.71, 0.74)):
        metal(b, f"wrap{i}", lathe(A + (B - A) * t, d + ACROSS * 0.25, [(0, -0.004), (0.0148, -0.004), (0.0148, 0.004), (0, 0.004)], seg=12), ("#15131C", "#26242F", "#4A4858"), "body")


# ==== the cloak and the flames ===============================================================================================
def spread(v):
    """The cloak's half width: it swells out from the shoulders and draws in again at its hem."""
    return 0.135 + 0.265 * np.sin(np.clip(v, 0, 1.15) * 1.62) ** 1.15


def cloak(u, v, l):
    """The torn cloak: u from its -X edge (-1) to its +X edge (1), v from the shoulders (0) down."""
    u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); w = spread(v); w = w * np.where(u > 0, 1 + 0.2 * v, 1.0); fold = np.sin(u * 8.5 + 0.8 * np.sin(v * 3)) * (0.006 + 0.02 * v)
    x = u * w + 0.045 * v ** 1.6 + 0.02 * np.sin(v * 5.5 + u * 3) * v; y = 0.088 + 0.13 * v ** 1.1 + 0.05 * v * u ** 2 * np.where(u > 0, 1.2, 0.2) - 0.03 * (1 - v) * np.abs(u) ** 3 + fold + l; return np.stack([x, y, 0.905 - 0.79 * v], -1)


def add_cloak(b):
    H = [(-1, 0.0), (-1, 0.4), (-1.0, 0.8), (-0.93, 1.02), (-0.9, 0.86), (-0.84, 0.76), (-0.74, 0.93), (-0.7, 0.78), (-0.63, 0.66), (-0.55, 0.84), (-0.47, 0.98), (-0.45, 0.8), (-0.4, 0.7), (-0.3, 0.9), (-0.25, 0.76), (-0.2, 0.52), (-0.15, 0.78), (-0.03, 0.97), (-0.02, 0.8), (0.06, 0.68), (0.16, 0.9), (0.2, 0.72), (0.245, 0.48), (0.28, 0.74), (0.4, 0.99), (0.41, 0.82), (0.45, 0.66), (0.52, 0.82), (0.55, 0.56),
         (0.6, 0.8), (0.7, 1.03), (0.71, 0.84), (0.73, 0.62), (0.79, 0.78), (0.86, 0.9), (0.85, 0.7), (0.88, 0.58), (0.94, 0.8), (0.985, 0.98), (1.03, 0.8), (1.0, 0.4), (1, 0.0)]
    sc = 0.4; at = lambda u, v, l: cloak(np.asarray(u) / sc, v, l); V, F = cutout(at, [(u * sc, v) for u, v in H], 0.005, 0.01, 0.05); v = (0.905 - V[:, 2]) / 0.79
    w = np.clip((V[:, 0] - 0.045 * np.clip(v, 0, 2) ** 1.6) / spread(v), -1.3, 1.3); f = np.sin(w * 8.5 + 0.8 * np.sin(v * 3)); C = ramp(v + 0.05 * f, [(0, "#34327E"), (0.25, "#4644A0"), (0.5, "#5562C4"), (0.75, "#6A92E8"), (1, "#8CD0F8")]); e = smoothstep(0.8, 1.0, np.abs(w))[:, None]; C = C * (0.9 - 0.12 * f)[:, None]; C = C + (srgb("#4B4CA8") - C) * e * 0.8
    b.add("cloak", (V, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, glow=LIT, surface="skin")
    # streaks of paler fire down it, seen from both sides
    for i, (P, s) in enumerate((([(-0.72, 0.42), (-0.66, 0.55), (-0.72, 0.68), (-0.68, 0.8)], 0.02), ([(-0.36, 0.25), (-0.3, 0.42), (-0.37, 0.58), (-0.32, 0.78)], 0.022), ([(-0.52, 0.5), (-0.5, 0.62), (-0.55, 0.76), (-0.5, 0.88)], 0.018), ([(0.02, 0.3), (0.0, 0.45), (0.06, 0.58), (0.0, 0.74)], 0.02), ([(0.36, 0.28), (0.34, 0.45), (0.4, 0.6), (0.36, 0.82)], 0.022), ([(0.64, 0.3), (0.62, 0.48), (0.68, 0.66), (0.66, 0.88)], 0.024), ([(0.8, 0.36), (0.79, 0.48), (0.83, 0.58), (0.82, 0.72)], 0.016), ([(0.13, 0.42), (0.12, 0.55), (0.16, 0.7), (0.14, 0.82)], 0.016))):
        L = np.array(P) * (sc, 1); V, F = cutout(at, brush(L, s, (0.05, 0.8, 1, 0.1), 13), 0.0085, 0.017, 0.05); b.add(f"streak{i}", (V, F), None, "body", tint=ramp((0.905 - V[:, 2]) / 0.79, [(0.25, "#5E6CD4"), (0.6, "#7CB4F6"), (0.9, "#A8ECFC")]), fuse=False, glow=LIT, surface="skin")


COLD = dict(stops=((0, PALE), (0.22, CYAN), (0.5, BLUE), (0.8, VIOLET), (1, "#6A5EDC")), edges=("#6FA6F4", "#6E74E8", "#6458D6"), glow=LIT)


def add_flames(b):
    tongue = lambda n, P, w, bone="body", face=(0.4, -0.9, 0.15): py.fire(b, n, P, w, bone, face, **COLD)
    for s in (1, -1):
        for j, (P, w) in enumerate((([(0.165, -0.01, 0.885), (0.172, 0.0, 0.945), (0.196, 0.006, 0.985), (0.186, 0.01, 1.03), (0.205, 0.014, 1.075)], 0.034), ([(0.2, 0.0, 0.88), (0.226, 0.008, 0.92), (0.232, 0.01, 0.955), (0.25, 0.012, 0.99)], 0.027), ([(0.14, 0.0, 0.89), (0.14, 0.01, 0.935), (0.155, 0.014, 0.965), (0.148, 0.018, 1.0)], 0.022),
                                    ([(0.222, 0.004, 0.855), (0.25, 0.01, 0.885), (0.258, 0.012, 0.92)], 0.02), ([(0.17, 0.03, 0.88), (0.185, 0.05, 0.94), (0.2, 0.055, 0.985), (0.195, 0.06, 1.02)], 0.028), ([(0.165, -0.052, 0.872), (0.176, -0.058, 0.9), (0.186, -0.05, 0.94), (0.182, -0.045, 0.965)], 0.022))):
            tongue(f"shoulder{s}{j}", [(s * x, y, z) for x, y, z in P], w)
        py.fire(b, f"gaze{s}", [(0.04 * s, -0.066, 0.988), (0.0665 * s, -0.056, 0.995), (0.09 * s, -0.044, 1.007), (0.0905 * s, -0.036, 1.03), (0.11 * s, -0.028, 1.05)], 0.0105, "head", (0.4, -0.9, 0.15), stops=((0, CYAN), (0.35, BLUE), (0.75, VIOLET), (1, "#6A5EDC")), edges=("#6FA6F4", "#6E74E8", "#6458D6"), glow=LIT, prof=(0.35, 0.8, 1.0, 0.6, 0.02))
    for i, (P, w) in enumerate((([(0.0, 0.02, 1.05), (0.006, 0.034, 1.085), (0.022, 0.04, 1.11), (0.016, 0.044, 1.145)], 0.024), ([(0.012, 0.03, 1.045), (0.034, 0.044, 1.075), (0.046, 0.05, 1.105)], 0.018), ([(-0.012, 0.03, 1.045), (-0.03, 0.044, 1.072), (-0.032, 0.05, 1.1)], 0.018), ([(0.0, 0.05, 1.02), (0.004, 0.075, 1.06), (0.012, 0.085, 1.1)], 0.024))):
        tongue(f"plume{i}", P, w, "flame")


# ==== the helm ===============================================================================================================
HC, HR = np.array([0, -0.018, 0.988]), np.array([0.067, 0.08, 0.082])


def add_helm(b):
    def egg(V):
        V = V.copy(); lo, hi = np.clip(-V[:, 2], 0, 1), np.clip(V[:, 2], 0, 1); V[:, 0] *= 1 - 0.34 * lo ** 1.5 - 0.08 * hi ** 2; V[:, 1] *= 1 - 0.12 * lo ** 1.6; V[:, 1] -= 0.2 * lo ** 2; return V
    b.add("helm", ell(HC, HR, deform=egg), IRON[1], "head"); b.paint(lambda P: 0.55 * inside(np.hypot((P[:, 0] - 0.028) / 0.026, (P[:, 2] - 1.045) / 0.022) - 1, 0.5) * (P[:, 1] < 0.02), "#4E4880", on=["helm"]); b.paint(lambda P: 0.6 * smoothstep(0.0, 0.05, P[:, 1]) * (P[:, 2] > 0.9), IRON[0], on=["helm"])


def add_face(b, tree):
    at = cast_on(tree, (0, -1, 0.0)); both = lambda O: [(-u, v) for u, v in O]
    M = lambda n, O, l=0.005, t=IRON: metal(b, n, cutout(at, O, l, 0.009, 0.02), t, "head"); pair = lambda n, O, l=0.005, t=IRON: (M(n + "r", O, l, t), M(n + "l", both(O), l, t))
    b.add("visor", cutout(at, [(-0.012, 0.976), (-0.05, 0.992), (-0.0605, 1.004), (-0.0605, 0.98), (-0.046, 0.966), (-0.019, 0.956), (-0.0165, 0.93), (-0.0135, 0.898), (0.0135, 0.898), (0.0165, 0.93), (0.019, 0.956), (0.046, 0.966), (0.0605, 0.98), (0.0605, 1.004), (0.05, 0.992), (0.012, 0.976)], 0.0022, 0.006, 0.02), INK, "head", fuse=False, surface="metal")
    pair("cheek", [(0.0615, 0.975), (0.047, 0.962), (0.0195, 0.952), (0.017, 0.928), (0.0145, 0.888), (0.03, 0.892), (0.046, 0.905), (0.055, 0.93)], 0.0085, IRONLT)
    # the brow: a pointed plate down the middle, the long feathers of the crest over it
    M("brow", [(0, 0.965), (0.014, 0.988), (0.05, 1.004), (0.063, 1.016), (0.058, 1.034), (0.026, 1.026), (0.012, 1.05), (0, 1.068), (-0.012, 1.05), (-0.026, 1.026), (-0.058, 1.034), (-0.063, 1.016), (-0.05, 1.004), (-0.014, 0.988)], 0.0095, IRONLT)
    pair("plate", [(0.016, 1.03), (0.03, 1.012), (0.042, 1.034), (0.036, 1.062), (0.022, 1.07)], 0.0115); pair("plateb", [(0.042, 1.028), (0.055, 1.015), (0.0625, 1.032), (0.056, 1.058), (0.046, 1.062)], 0.0085, IRONLT)
    p = at([0], [1.018], [0.009])[0]; V, F = hull([p + q for q in ((0, 0, 0.019), (0.0085, 0, 0), (0, 0, -0.018), (-0.0085, 0, 0), (0, -0.008, 0.001))]); b.add("jewel", (V, F), CYAN, "head", fuse=False, glow=LIT)
    for s in (1, -1):
        p = HC + (0.06 * s, 0.018, -0.005); V, F = hull([p + np.array(q) * (s, 1, 1) for q in ((0, -0.022, 0.018), (0, 0.022, 0.012), (0.012, 0, 0), (0, -0.014, -0.035), (0, 0.016, -0.03), (0.014, 0.0, 0.03), (0.006, 0.026, 0.088))]); metal(b, f"ear{s}", (V, F), IRON, "head")


def add_crown(b):
    """The ring of thorns that hangs level over the helm."""
    c, d, R = np.array([0, -0.012, 1.094]), unit(0.05, -0.085, 1), 0.106; x, y = axes(d); e = lambda a: x * math.cos(a) + y * math.sin(a)
    V, F = lathe(c, d, [(R - 0.011, -0.002), (R, -0.0085), (R + 0.0095, 0.0), (R, 0.0095), (R - 0.011, 0.004), (R - 0.011, -0.002)], seg=40); metal(b, "crown", (V, F), IRONLT, "head")
    front = math.atan2(-y @ np.array([-0.52, 0.853, 0]) * -1, x @ np.array([0.52, -0.853, 0]))
    for i in range(9):
        a = front + 2 * math.pi * i / 9; o, t = e(a), np.cross(d, e(a)); p = c + o * R; h = 0.074 if i % 2 == 0 else 0.054; k_ = 0.0135
        metal(b, f"thorn{i}", hull([p + t * k_, p - t * k_, p + o * k_ * 0.8, p - o * k_ * 0.8, p + d * h * 0.3 + t * k_ * 0.55 + o * 0.006, p + d * h * 0.3 - t * k_ * 0.55 + o * 0.006, p + d * h + o * 0.026]), IRONLT, "head"); metal(b, f"thornlow{i}", hull([p + t * 0.009, p - t * 0.009, p + o * 0.008, p - o * 0.008, p - d * 0.03 + o * 0.003]), IRON, "head")


SLIT = [(-1.0, -0.6), (-0.45, 0.05), (0.3, 0.45), (1.0, 0.9), (0.98, 0.2), (0.55, -0.45), (0.0, -0.85), (-0.6, -0.95)]


def duskenblade(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_body(b); torso = b.skin(0.01); add_torso(b, torso); add_helm(b); tree = b.skin(0.0075)
    add_face(b, tree); add_crown(b); add_arms(b); add_legs(b); add_tassets(b); add_glaive(b); add_cloak(b); add_flames(b)
    b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.045)
    ease(k.ob, {"arm": 0.12})
    n = unit(0.42, -0.9, 0.0); p = np.array(cast_on(tree, n, o=(0.0285, -0.09, 0.977))([0.0], [0.0], [0.0])[0])
    look = lambda u, v: ramp(np.hypot(u * 0.8, v), [(0, "#F2FFFF"), (0.4, "#9FEBFF"), (0.8, "#4FB4F6"), (1, "#2C7CE0")])
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.025, 0.0135), SLIT, look, INK, "#7FDCFF", rim=INK, rimwide=1.3, glass=look, glow=LIT, cut=(0.1, 0.5), lw=0.17, shut=1.0)
    k.export(out)


if __name__ == "__main__":
    duskenblade(*args())
