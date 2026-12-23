# Pyrovore (No. 2631 of our own, grown from Heatmor) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pyrovore.py -- <the export's Pyrovore.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2631-Pyrovore.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Heatmor grown into a walking furnace. A hunched ant-eater under a black pelt
# banded in rust and orange like embers through soot, its snout a riveted iron pipe with fire down it, its brow plated,
# grates and a stove's window glowing in its shoulders and back, a cracked fire-lit shell on its belly, claws hot from
# the coals, and its tail grown into a chimney of iron, hooped, with a flame standing out of it.
# The frame (Sheet, Limb, metal, rim) is cobaltarch.py's. `ember` (a band with ragged edges round a Limb) and `grate`
# (a framed window of lit slots on any surface) are used through sibling("pyrovore").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, unit, spline, smoothstep, inside, boxy, tri, outward, sibling, args

cb = sibling("cobaltarch")
Bird, ramp, states, cutout, caster, lick, so, Fur, Sheet, Limb, metal = cb.Bird, cb.ramp, cb.states, cb.cutout, cb.caster, cb.lick, cb.so, cb.Fur, cb.Sheet, cb.Limb, cb.metal
la = sibling("lancelier"); la.BOLT = "#77716E"; bolts = la.bolts
fire = sibling("simiscorch").fire
ease = sibling("aurelias").ease

BLACK, BLACKL, GREY, GREYL = "#2C2826", "#46403C", "#57514D", "#6B645F"
ORANGE, RUST = "#C9601C", "#8E422A"
IRON, PIPE, FRAME, SHELL = ("#575150", "#8A827E", "#2F2B2B"), ("#3B3738", "#625C5C", "#1F1C1D"), ("#5A4A42", "#83726A", "#302622"), ("#5B514D", "#85786F", "#332C2A")
HOT, LIT, GLOW, INK = "#FFB640", "#F07A1C", (1.0, 0.55, 0.12), "#120E0D"
Q = 0.74 / 557
S = Sheet(715, 665, Q, -1)
HC, BIG = np.array([625.0, 275.0]), 1.1
hd = lambda X, Y, x=0.0: S(HC[0] + (X - HC[0]) * BIG, HC[1] + (Y - HC[1]) * BIG, x * BIG)
SW = math.radians(30)                                                    # the tail is swung out to its right, where both cameras see it
tl = lambda X, Y, x=0.0: S(800 + (X - 800) * math.cos(SW) - x * math.sin(SW), Y, (X - 800) * math.sin(SW) + x * math.cos(SW))

TORSO = Limb(S, [(745, 535, 66, 0, 80), (737, 470, 84, 0, 101), (727, 400, 90, 0, 108), (708, 332, 94, 0, 113), (672, 282, 86, 0, 99), (634, 266, 66, 0, 71), (602, 266, 46, 0, 47)])
TORSO.S = np.tile(np.array([1.0, 0, 0]), (7, 1)); TORSO.D = np.cross(TORSO.S, TORSO.T)
ARM = Limb(S, [(694, 322, 50, 98, 43), (696, 372, 47, 118, 42), (690, 420, 45, 133, 41), (658, 464, 43, 141, 40), (628, 500, 36, 143, 36)])
LEG = Limb(S, [(735, 500, 60, 60, 48), (712, 555, 55, 76, 52), (732, 604, 39, 82, 39), (742, 634, 34, 83, 36)])
TAIL = Limb(S, [(770, 478, 84, 0, 66), (812, 474, 82, 0, 68), (852, 452, 74, 0, 66), (886, 416, 60, 0, 57), (902, 384, 50, 0, 50)], ref=(0, 0, 1))
for i, (X, Y) in enumerate(((770, 478), (812, 474), (852, 452), (886, 416), (902, 384))):
    TAIL.C[i] = tl(X, Y)
TAIL.T = np.gradient(TAIL.C, axis=0); TAIL.T /= np.linalg.norm(TAIL.T, axis=1, keepdims=True); TAIL.S = np.tile(np.array([math.cos(SW), -math.sin(SW), 0]), (5, 1)); TAIL.D = np.cross(TAIL.S, TAIL.T); TAIL.D *= np.sign(TAIL.D[:, 2:3] + 0.3)


def ember(b, name, at, a0, a1, line, w, colour, bone, mirror=False, teeth=15.0, lift=0.0042, sunk=0.012, seed=0, both=0.5, fine=14.0):
    """A band of coloured fur round a limb from a0 to a1 degrees, along line(a), w wide; its lower edge in shallow uneven
    points (0.4 of its width at most, or it is a torn hem), its upper one (by both) shallower still."""
    rs = np.random.RandomState(seed); n = max(int(abs(a1 - a0) / teeth), 2); A = np.linspace(a0, a1, 2 * n + 1); A[1:-1] += rs.uniform(-0.62, 0.62, 2 * n - 1) * (A[1] - A[0]); end = np.interp(A, [a0, a0 + (a1 - a0) * 0.12, a1 - (a1 - a0) * 0.12, a1], [0.45, 1, 1, 0.45])
    low = [(a, line(a) + w * 0.5 * e + (w * (0.1 + 0.3 * rs.rand()) if i % 2 else -w * 0.05)) for i, (a, e) in enumerate(zip(A, end))]; up = [(a, line(a) - w * 0.5 * e + (w * (0.1 + 0.3 * rs.rand()) * both if i % 2 else -w * 0.05)) for i, (a, e) in enumerate(zip(A, end))]
    b.add(name, cutout(at, up + low[::-1], lift, sunk, fine), colour, bone, fuse=False, mirror=mirror, surface="fur")


def grate(b, name, at, frame, slots, bone, mirror=False, lift=0.0, fine=9.0):
    """A window of a stove: an iron frame, soot within, and the slots the fire shows through."""
    c = np.mean(frame, 0); metal(b, name, cutout(at, frame, 0.012 + lift, 0.026, fine), FRAME, bone, mirror); b.add(name + "soot", cutout(at, [tuple(c + (np.array(p) - c) * 0.8) for p in frame], 0.0142 + lift, 0.01, fine), "#241C19", bone, fuse=False, mirror=mirror)
    for i, O in enumerate(slots):
        V, F = cutout(at, O, 0.0165 + lift, 0.01, fine); z = V[:, 2]; b.add(f"{name}slot{i}", (V, F), None, bone, tint=ramp((z - z.min()) / max(np.ptp(z), 1e-6), [(0, "#FFC64A"), (0.45, "#F58A20"), (1, "#C9421A")]), fuse=False, mirror=mirror, glow=GLOW)


# --- the beast ---------------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("torso", TORSO.shape(30), BLACK, "body"); b.add("tail", TAIL.shape(26), BLACK, "tail"); b.add("leg", LEG.shape(24), GREY, "leg{s}", mirror=True)
    b.add("belly", ell(S(690, 480, 0), np.array((84, 52, 66)) * Q), GREY, "body")
    b.add("skull", ell(hd(590, 264), np.array((41, 46, 42)) * Q * BIG), GREY, "head"); b.add("cheek", ell(hd(594, 280, 16), np.array((28, 34, 28)) * Q * BIG), GREY, "head", mirror=True)
    b.add("brow", tube([hd(556, 262, 12), hd(562, 249, 26), hd(578, 242, 35), hd(594, 246, 38)], np.array([8, 11, 10, 6]) * Q * BIG), GREYL, "head", mirror=True)
    b.add("foot", ell(S(712, 647, 84), np.array((41, 50, 18)) * Q), GREY, "leg{s}", mirror=True)
    for i, (dx, X) in enumerate(((-22, 672), (2, 664), (26, 674))):
        b.add(f"toe{i}", ell(S(X, 650, 84 + dx * 1.1), np.array((13, 18, 13)) * Q), GREY, "leg{s}", mirror=True)
        p = S(X - 14, 648, 85 + dx * 1.19); metal(b, f"toeclaw{i}", lick([p + (0, 0.014, 0.002), p + (0, -0.006, 0.004), p + (0, -0.026, -0.006), p + (0, -0.036, -0.0165)], [0.0135, 0.0135, 0.009, 0.001], (1, 0, 0), 0.85), ("#3A3130", "#6B5E5A", "#1C1716"), "leg{s}", True, "shell")
    # the pelt ends in ragged points over a grey belly, haunch and rump
    def low(P):
        a = np.arctan2(P[:, 0], -(P[:, 1] - S(735, 0)[1])); line = np.interp(np.abs(a), [0, 0.5, 1.1, 2.0, 3.2], [418, 398, 410, 470, 492]); return inside(P[:, 2] - S(0, 0)[2] + line * Q + 0.011 * tri(a * 4.5), 0.004)
    b.paint(low, GREY, on=["torso"])


def add_pelt(b, bare):
    T, L, G = TORSO.at(bare, 0.06), LEG.at(bare), TAIL.at(bare, 0.06); dip = lambda v0, d, w=48.0: (lambda a: v0 - d * math.exp(-(a / w) ** 2) - 3.0 * math.cos(math.radians(a)))
    # bands round neck and shoulders, coming to a point on the breast; two more across the back
    ember(b, "band0", T, -172, 172, dip(82, 7), 5.5, RUST, "body", seed=1); ember(b, "band1", T, -172, 172, dip(70, 13), 5.5, ORANGE, "body", seed=2)
    ember(b, "band2", T, 74, 286, lambda a: 52 + 5 * math.cos(math.radians(a)) + 3, 6.5, ORANGE, "body", seed=3); ember(b, "band3", T, 88, 272, lambda a: 36.5 + 5 * math.cos(math.radians(a)), 6.0, RUST, "body", seed=4)
    ember(b, "tailband", G, -178, 178, lambda a: 43 - 7 * math.cos(math.radians(a)), 11.0, ORANGE, "tail", seed=5, teeth=17)
    for i, (v, w, a0, a1) in enumerate(((20, 9, 10, 190), (50, 9, -60, 200), (77, 8, -120, 170))):              # soot on the grey legs
        ember(b, f"soot{i}", L, a0, a1, lambda a, v=v: v + 4 * math.sin(math.radians(a)), w, BLACK, "leg{s}", True, seed=8 + i, teeth=17)
    f = Fur(b, bare); rs = np.random.RandomState(2631); st = [(0, BLACK), (0.6, "#312C2A"), (1, "#3B3633")]
    for i, (X, Y) in enumerate(((775, 330), (768, 300), (756, 272), (740, 250), (720, 232), (698, 216), (674, 206), (650, 206), (628, 212))):       # the crest of the hump, lying back
        for x in ((-15, 15) if i % 2 else (-28, 0, 28)):
            f.tuft("crest", S(X, Y + abs(x) * 0.12, x + rs.uniform(-5, 5)), (0.12 * np.sign(x), 1, -0.4), 0.075 * rs.uniform(0.85, 1.2), 0.036, st, "body", flick=0.009, thick=0.3)


def add_belly(b, bare):
    at = caster(bare, lambda x, Y: (S(560, Y, x), np.array([0, 1.0, 0]))); V, F = cutout(at, [(x, Y) for x, Y in so.oval(64, 53, (0, 486), n=26)], 0.004, 0.012, 13.0); d = np.minimum(np.abs(V[:, 0]) / Q, np.abs(V[:, 2] - S(0, 486)[2]) / Q)
    b.add("furnace", (V, F), None, "body", tint=ramp(d / 10, [(0, "#FFCE5A"), (0.5, "#F58A22"), (1, "#C04A1A")]), fuse=False, glow=GLOW)
    for s in (1, -1):                                                                     # four plates of shell with the fire between them, two narrow ones under
        for i, O in enumerate(([(5, 481), (2.5, 456), (4, 436), (38, 438), (62, 456), (68, 484), (32, 483)], [(5, 491), (32, 489), (68, 487), (61, 510), (42, 529), (5, 535), (2.5, 514)])):
            metal(b, f"shell{i}{s}", cutout(at, [(x * s, Y) for x, Y in O], 0.0135, 0.022, 14.0), SHELL, "body", surface="shell")
        metal(b, f"shell2{s}", cutout(at, [(x * s, Y) for x, Y in [(3, 541), (14, 540), (40, 533), (34, 548), (4, 554)]], 0.011, 0.02, 14.0), SHELL, "body", surface="shell")


def add_windows(b, bare):
    T = TORSO.at(bare, 0.06)
    for s in (1, -1):
        grate(b, f"stove{s}", T, [(s * a, v) for a, v in [(118, 55), (140, 55.5), (141, 63.5), (117, 63.5)]], [[(s * a, v) for a, v in [(121.5, 56.5), (137, 57), (137.5, 62), (120.5, 62)]]], "body", fine=8.0)
        grate(b, f"vent{s}", T, [(s * a, v) for a, v in [(152, 40.5), (171, 40.5), (171, 47.5), (152, 47.5)]], [[(s * (155 + 5 * i), 41.8), (s * (158 + 5 * i), 41.8), (s * (158 + 5 * i), 46.2), (s * (155 + 5 * i), 46.2)] for i in range(3)], "body", fine=8.0)


def add_arms(b):
    b.add("arm", ARM.shape(24), GREY, "arm{s}", mirror=True); b.add("hand", ell(S(612, 512, 143), np.array((40, 34, 28)) * Q, deform=boxy(2.6)), "#5E4B43", "arm{s}", mirror=True)
    tree = b.skin(0.0085); A = ARM.at(tree); sl = lambda k: (lambda a: k + 3 * math.cos(math.radians(a)))
    ember(b, "sleeve0", A, -178, 178, sl(31), 7, ORANGE, "arm{s}", True, seed=20, teeth=20, fine=21.0)
    dv = ARM.C[-1] - ARM.C[2]; b.paint(lambda P: inside(-(((P * (np.sign(P[:, :1]) * (1, 0, 0) + (0, 1, 1))) - ARM.C[2]) @ dv / (dv @ dv)) + 0.06, 0.05) * inside(((P * (np.sign(P[:, :1]) * (1, 0, 0) + (0, 1, 1))) - ARM.C[2]) @ dv / (dv @ dv) - 0.97, 0.04), BLACK, on=["arm"])
    for i, (v, w, c) in enumerate(((65, 8, RUST), (81, 9, ORANGE))):
        ember(b, f"cuff{i}", A, -178, 178, sl(v), w, c, "arm{s}", True, seed=23 + i, teeth=20, lift=0.0042 + 0.0011 * i, fine=21.0)
    arch = [(38, 22), (38, 13), (52, 6), (75, 2.5), (98, 3), (120, 8), (132, 15), (132, 22), (85, 23.5)]
    grate(b, "grate", A, arch, [[(48 + 21 * i, 20.5), (48 + 21 * i, (12, 8, 8, 12)[i]), (59 + 21 * i, (10, 7, 9, 13)[i]), (59 + 21 * i, 20.5)] for i in range(4)], "arm{s}", True)
    for i, (x, X, Y, L, r) in enumerate(((-21, 594, 520, 74, 11.5), (2, 586, 524, 82, 12.5), (25, 594, 522, 70, 11.5), (-32, 616, 522, 48, 10.5))):        # claws, hot from the coals
        p = S(X, Y, 143 + x * 1.08); l = L * Q; r = r * Q; V, F = lick([p + (0, 0.012, 0.012), p + (0, -0.012, -l * 0.25), p + (0, -0.011, -l * 0.62), p + (0, 0.008, -l)], [r * 1.05, r * 1.1, r * 0.72, 0.001], (1, 0, 0), 0.85); k = np.clip((p[2] - V[:, 2]) / l, 0, 1)
        front = np.clip(0.5 - (V[:, 1] - p[1] + 0.006) / 0.02, 0, 1)[:, None]; b.add(f"claw{i}", outward((V, F)), None, "arm{s}", tint=ramp(k, [(0, "#2C2220"), (0.4, "#7A3A22"), (0.6, "#B05A2C"), (0.8, "#5A2C20"), (1, "#241A19")]) * (0.55 + 0.45 * front), fuse=False, mirror=True, surface="shell")


# --- the iron ------------------------------------------------------------------------------------------------------------
def hoop(b, name, c, d, r, h, bone, n=9, tones=FRAME, e=0.009):
    """An iron band round a pipe, with rivets."""
    d = unit(*d); metal(b, name, lathe(c, d, [(r - 0.004, -h), (r + e, -h), (r + e * 1.3, -h * 0.6), (r + e * 1.3, h * 0.6), (r + e, h), (r - 0.004, h), (r - 0.004, -h)], seg=30), tones, bone)
    from sculptkit import axes
    a0, a1 = axes(d); bolts(b, name + "bolts", [(np.array(c) + (a0 * math.cos(t) + a1 * math.sin(t)) * (r + e * 1.3), a0 * math.cos(t) + a1 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)], bone, 0.0062)


def add_chimney(b):
    P = [tl(884, 420), tl(903, 386), tl(913, 345), tl(916, 306), tl(916, 292)]; R = np.array([58, 52, 47, 43, 41]) * Q
    V, F = tube(P, R, seg=30, per=4); metal(b, "pipe", (V, F), PIPE, "tail")
    top = tl(916, 247); u = np.array([0, 0, 1.0]); metal(b, "mouth", lathe(top, u, [(33 * Q, -0.065), (41.5 * Q, -0.065), (38 * Q, -0.012), (38.5 * Q, 0.0), (45 * Q, 0.022), (46 * Q, 0.028), (39 * Q, 0.028), (33 * Q, 0.006), (33 * Q, -0.065)], seg=30), PIPE, "tail")
    b.add("coals", ell(top + (0, 0, 0.012), (36 * Q, 36 * Q, 0.012), sub=3), "#FF9A2C", "tail", fuse=False, glow=GLOW)
    d = unit(*(P[1] - P[0])); hoop(b, "hoop0", (P[0] + P[1]) / 2 + d * 0.0, d, 55 * Q, 0.019, "tail", 12); hoop(b, "hoop1", tl(916, 306), unit(*(P[3] - P[2])), 44 * Q, 0.0135, "tail", 10)
    sd, n = np.array([math.cos(SW), -math.sin(SW), 0]), unit(0.52, -0.85, 0.17); x = unit(0.85, 0.52, 0); o = top + (0, 0, 0.016)
    fl = lambda nm, L, r, hot=0.0: fire(b, nm, [o + x * a * Q + np.array([0, 0, c * Q]) + n * e * Q for a, c, e in L], np.array(r) * Q, "tail", hot=hot)
    fl("flame0", [(0, -8, 0), (-6, 30, 0), (8, 62, 0), (-2, 92, 0), (10, 118, 0)], [26, 33, 24, 12, 0.6]); fl("flame1", [(18, -8, 6), (28, 22, 6), (24, 46, 6), (36, 72, 6)], [15, 15, 9, 0.6]); fl("flame2", [(-20, -8, 5), (-30, 20, 5), (-24, 44, 5), (-33, 66, 5)], [14, 14, 8, 0.6]); fl("flame3", [(4, -6, -10), (14, 26, -10), (2, 56, -10), (12, 84, -10)], [20, 19, 11, 0.6])


def add_snout(b):
    P = [hd(588, 268), hd(556, 276), hd(520, 299), hd(482, 326), hd(446, 352)]; R = np.array([36, 32.5, 28.5, 26, 25.5]) * Q * BIG; V, F = tube(P, R, seg=28, per=5); L = spline(P, per=5); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1)
    C = cb.tone(V, F, IRON); k = np.clip((j - 0.55) / 0.4, 0, 1)[:, None] * 0.75 + 0.12 * (np.sin(V[:, 0] * 160 + V[:, 2] * 90) > 0.4)[:, None]; b.add("snout", outward((V, F)), None, "head", tint=C * (1 - k) + srgb("#6A3524") * k * (0.6 + 0.9 * C.mean(1, keepdims=True) / C.mean()), fuse=False, surface="metal")
    d = unit(*(P[-1] - P[-2])); e = P[-1] + d * 24 * Q * BIG; r = 25.5 * Q * BIG
    metal(b, "lips", lathe(e, d, [(r * 0.98, -0.03), (r * 1.06, -0.024), (r * 1.1, 0.0), (r * 0.98, 0.006), (r * 0.8, 0.002), (r * 0.74, -0.012), (r * 0.74, -0.03), (r * 0.98, -0.03)], seg=28), ("#4A3530", "#7A5A4C", "#2A1C19"), "head"); b.add("throat", ell(e - d * 0.006, (r * 0.78,) * 3, deform=None, sub=3) if False else lathe(e - d * 0.012, d, [(0, -0.004), (r * 0.78, -0.004), (r * 0.78, 0.003), (r * 0.5, 0.005), (0, 0.007)], seg=24), "#FF9426", "head", fuse=False, glow=GLOW)
    from sculptkit import axes
    for i, (t, rr) in enumerate(((0.33, 31), (0.62, 27.5))):                                 # its seams, riveted
        c = L[int(t * (len(L) - 1))]; g = unit(*(L[int(t * (len(L) - 1)) + 1] - L[int(t * (len(L) - 1)) - 1])); hoop(b, f"seam{i}", c, g, rr * Q * BIG - 0.001, 0.006, "head", 9, IRON, 0.003)
    a0, a1 = axes(d); rs = np.random.RandomState(7)
    for i in range(12):                                                                      # sparks burnt through near its end
        t = rs.uniform(0.74, 0.96); a = rs.uniform(-1.2, 1.2) + (math.pi / 2 if i % 2 else 0); c = P[-2] + (P[-1] - P[-2]) * ((t - 0.75) / 0.25 * 1.1); o = unit(*(np.array([math.sin(a), -0.15, math.cos(a)]))); o = unit(*(o - d * (o @ d))); q = c + o * 26.2 * Q * BIG; b.add(f"spark{i}", ell(q, (0.0052 * rs.uniform(0.7, 1.2),) * 3, sub=1), "#FF9A30", "head", fuse=False, glow=GLOW)


def add_plates(b, tree):
    top = caster(tree, lambda u, v: (hd(590, 264) + np.array([math.sin(math.radians(u)) * 0.2, -math.sin(math.radians(v)) * 0.2 * math.cos(math.radians(u)), math.cos(math.radians(v)) * math.cos(math.radians(u)) * 0.2]), -np.array([math.sin(math.radians(u)), -math.sin(math.radians(v)) * math.cos(math.radians(u)), math.cos(math.radians(v)) * math.cos(math.radians(u))])))
    n = 0; P = []
    for r in range(5):                                                                       # six-sided plates over the forehead
        for i in range(4 + r % 2):
            u, v = (i - (3 + r % 2) / 2) * 21, -8 + 17.5 * r
            if abs(u) > (34, 44, 44, 36, 24)[r]:
                continue
            O = [(u + 10.6 * math.sin(a), v + 10.6 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]; metal(b, f"scute{n}", cutout(top, O, 0.0075 + 0.001 * (n % 3), 0.016, 12.0), IRON, "head"); P.append((top(np.array([u]), np.array([v]), np.array([0.008]))[0], top(np.array([u]), np.array([v]), np.array([1.0]))[0] - top(np.array([u]), np.array([v]), np.array([0.0]))[0])) if n % 2 == 0 else None; n += 1
    bolts(b, "scutebolts", P, "head", 0.0058)
    side = caster(tree, lambda X, Y: (hd(X, Y, 80) + (0, -0.03, 0), unit(-1, 0.3, 0)))
    metal(b, "jawplate", cutout(side, [(580, 290), (593, 281), (598, 269), (610, 262), (612, 276), (605, 293), (594, 300), (582, 299)], 0.007, 0.018, 9.0), IRON, "head", True)
    bolts(b, "jawbolts", [(side(np.array([X]), np.array([Y]), np.array([0.007]))[0], np.array([1.0, -0.3, 0])) for X, Y in ((585, 294), (598, 281), (608, 268), (601, 293))], "head", 0.0056, True)
    V, F = sibling("muralist").flap([hd(606, 252, 34), hd(611, 240, 42), hd(613, 228, 45)], [0.012, 0.0205, 0.013], 0.009, (0.25, 0.9, 0.2)); b.add("ear", (V, F), GREY, "head", fuse=False, mirror=True)
    V, F = sibling("muralist").flap([hd(605, 250, 37.5), hd(609, 240, 46.5), hd(611, 231, 48.5)], [0.007, 0.0135, 0.007], 0.0055, (0.25, 0.9, 0.2)); b.add("earin", (V, F), "#6E3A2A", "head", fuse=False, mirror=True)


def pyrovore(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); bare = b.skin(0.0085)
    add_pelt(b, bare); add_belly(b, bare); add_windows(b, bare); add_chimney(b); add_snout(b); add_plates(b, bare)
    b.build(voxel=0.0093, smooth=4, band=0.005, wband=0.04)
    add_arms(b); ob = b.build(voxel=0.0093, smooth=4, band=0.005, wband=0.03, name="arms")
    a, h = 0.026, 0.0165; E = [so.Face(bare, hd(567, 263, 28), (0.7, -0.7, 0.08), s) for s in (1, -1)]
    coal = lambda g: [(x * a * g, y * h * g) for x, y in [(-1.1, -0.5), (-0.6, 0.15), (0.0, 0.5), (0.6, 0.85), (1.05, 0.9), (1.0, 0.0), (0.5, -0.7), (-0.1, -0.95), (-0.7, -0.85)]]
    lit = lambda u, v: ramp(np.clip(np.hypot((u + 0.05 * a) / a, (v + 0.1 * h) / h), 0, 1), [(0, "#FFF0A0"), (0.35, "#FFC040"), (1, "#F0641C")])
    def lay(state):
        for f, sd in zip(E, "RL"):
            if state in ("Open", "Fierce"):
                b.add("socket" + sd, cutout(f.at, coal(1.45), 0.0018, 0.008, 0.016), INK, "head", fuse=False)
            so.eye(b, f, "eye" + sd, state, [(coal(1.0), lit, (1.0, 0.6, 0.15), 0.006)], (a, h), INK, brow=(0.1, 0.62), line=0.4, fine=0.014)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    pyrovore(*args())
