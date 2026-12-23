# Spinarmada (No. 2904 of our own, grown from Overqwil) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/spinarmada.py -- <the export's Spinarmada.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2904-Spinarmada.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Overqwil's ball of spikes grown long and heavy into a deep-sea hunter, black all
# over, its spikes a forest of spears that lean back from the head and turn violet over their outer halves; a wide jaw
# full of long yellow teeth under a scowl and yellow eyes; torn fins at breast, belly and tail; and its new feature, a
# torn violet sail on black rays standing along its back, turned a little to +X so that both cameras see its face.
# For others: spear (a thrown spine in two colours, some 30 vertices), settle (loose pieces shared with a second bone).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

cb = sibling("cobaltarch")
Bird, ramp, cutout, caster, lick, so, Sheet, Limb = cb.Bird, cb.ramp, cb.cutout, cb.caster, cb.lick, cb.so, cb.Sheet, cb.Limb
ex = sibling("excavabbit"); eyes_of, lit = ex.eyes_of, ex.lit
web = sibling("prismaria").web

BLACK, SOOT, RIDGE = "#1A191E", "#121116", "#28262E"
SPEAR = [(0, "#1C1A20"), (0.40, "#221C28"), (0.55, "#4E1E62"), (0.80, "#7A2C98"), (1, "#8E44AC")]
SAIL = [(0, "#2A1430"), (0.18, "#4E2050"), (0.5, "#5E2A66"), (0.8, "#3E2A5C"), (1, "#2C2140")]
FIN = [(0, "#17151A"), (0.35, "#2A1A30"), (0.7, "#4A2450"), (1, "#2E1E38")]
GUM, MAW, TOOTH, EYE, INK = "#5A2C42", "#1E0D16", ("#8E7A48", "#D6C488", "#F0E6BC"), "#F2C638", "#0D0C10"
Q = 0.00155
S = Sheet(650, 656, Q, -1)
TURN = math.radians(24)                                                      # sail and tail fin swing their rear to +X by this much


def swung(X, Y, x=0.0, X0=690.0):
    """A place of the midline's fins, turned about the upright line through X0."""
    d = X - X0; return S(X0 + d * math.cos(TURN) - x * math.sin(TURN), Y, d * math.sin(TURN) + x * math.cos(TURN))


BODY = Limb(S, [(493, 448, 42, 0, 44), (510, 443, 61, 0, 72), (545, 436, 86, 0, 97), (590, 432, 101, 0, 112), (640, 432, 109, 0, 116), (695, 430, 110, 0, 110), (750, 424, 95, 0, 92), (800, 418, 70, 0, 66), (848, 415, 41, 0, 42), (892, 416, 27, 0, 25), (912, 417, 20, 0, 16)], ref=(0, 0, 1), n=2.1)
tail_share = lambda X: float(smoothstep(785, 880, X)) * 0.72


def place(a, X):
    """The body's skin at a degrees round from its back toward +X, above the sheet's column X; and the way out of it."""
    y = (X - 650) * Q; t = float(np.interp(y, BODY.C[:, 1], np.linspace(0, 1, len(BODY.C)))); c, r = BODY.ring(math.radians(a), t); return c + r, unit(*r)


def spear(b, name, p, d, L, r, bone, stops=SPEAR, bow=0.0):
    """A long spine from inside the skin at p along d: six-sided, thickest a little way out, its outer half in colour."""
    d = unit(*d); u = unit(*(np.array([0, 0, 1.0]) - d * d[2] + 1e-6)); P = [p - d * r * 1.6, p + d * L * 0.10, p + d * L * 0.45 + u * bow * L, p + d * L * 0.72 + u * bow * L * 0.8, p + d * L]
    V, F = tube(P, [r * 0.9, r, r * 0.72, r * 0.42, 0.0008], seg=6, per=1); t = np.clip((V - p) @ d / L, 0, 1); side = np.cross(d, u)
    b.add(name, outward((V, F)), None, bone, tint=ramp(t, stops) * (0.82 + 0.34 * np.clip((V - p - np.outer((V - p) @ d, d)) @ unit(*(u + side * 0.2)) / r, -0.6, 1))[:, None], fuse=False, surface="shell")


# --- the hunter ----------------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("body", BODY.shape(36, 5), BLACK, "body")
    h = lambda n, X, Y, x, r, c=BLACK, m=False, rot=(0, 0, 0): b.add(n, ell(S(X, Y, x), np.array(r) * Q, rot=rot), c, "body", mirror=m)
    h("nose", 508, 398, 0, (32, 26, 17)); h("chin", 512, 486, 0, (58, 34, 22)); h("jowl", 590, 470, 88, (34, 44, 46), m=True)
    b.add("brow", tube([S(502, 399, 24), S(518, 390, 46), S(544, 370, 72), S(574, 360, 88)], np.array([8, 13, 13.5, 6]) * Q), BLACK, "body", mirror=True)
    for i, (X, w) in enumerate(((632, 0), (652, 4))):                                    # two folds of skin behind the jaw
        P = [place(a, X - 12 * math.sin(math.radians((a - 45) * 1.6)) + 8)[0] for a in (52, 72, 92, 112, 130)]; b.add(f"gill{i}", tube(P, np.array([3, 7.5, 8.5, 7.5, 3]) * Q, seg=12), RIDGE, "body", mirror=True)
    for s in (1, -1):
        b.add(f"nostril{s}", outward(ell(S(484, 400, 13 * s), np.array((5, 4, 4)) * Q, sub=2)), INK, "body", fuse=False)


# the mouth, by the angle round an upright line inside the head (0 straight ahead, + toward +X) and the sheet's height
AX = 566.0
UP = lambda a: np.interp(abs(a), [0, 25, 50, 75, 92, 104], [432, 429, 434, 433, 443, 460])
LOW = lambda a: np.interp(abs(a), [0, 25, 50, 75, 92, 104], [485, 490, 488, 475, 468, 472])


def add_mouth(b, tree):
    at = caster(tree, lambda a, Y: (S(AX, Y) + np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]) * 0.32, np.array([-math.sin(math.radians(a)), math.cos(math.radians(a)), 0])))
    A = np.linspace(-102, 102, 35); O = [(a, UP(a)) for a in A] + [(a, LOW(a)) for a in A[::-1]]
    V, F = cutout(at, O, 0.0035, 0.012, 9.0); z = V[:, 2]; ang = np.degrees(np.arctan2(V[:, 0], -(V[:, 1] - S(AX, 0)[1]))); u, l = S(0, 0)[2] - UP_v(ang) * Q, S(0, 0)[2] - LOW_v(ang) * Q; m = np.clip(np.minimum(u - z, z - l) / (13 * Q), 0, 1)
    b.add("maw", (V, F), None, "body", tint=ramp(m, [(0, GUM), (0.4, "#43202F"), (1, MAW)]), fuse=False, surface="skin")
    P = [at(np.array([a]), np.array([UP(a) - 2]), np.array([0.004]))[0] for a in np.linspace(-104, 104, 25)] + [at(np.array([a]), np.array([LOW(a) + 2]), np.array([0.004]))[0] for a in np.linspace(100, -100, 24)]
    from sculptkit import loop
    b.add("lips", loop(P, 8.0 * Q, seg=8, per=2), "#211D25", "body", fuse=False, surface="skin")
    # teeth: long uneven fangs, an upper row and a lower one between them, the greatest in front
    up = [(-88, 15, 6), (-72, 21, 7.5), (-55, 26, 8), (-37, 31, 8.5), (-20, 38, 9), (-4, 30, 8), (13, 36, 9), (30, 32, 8.5), (47, 29, 8.5), (64, 24, 8), (80, 18, 7)]
    lo = [(-80, 15, 6.5), (-63, 21, 7.5), (-46, 27, 8), (-28, 36, 9), (-12, 30, 8), (5, 30, 8), (22, 40, 9.5), (39, 29, 8.5), (56, 24, 8), (72, 19, 7), (87, 13, 6)]
    for j, (row, line, g) in enumerate(((up, UP, 1), (lo, LOW, -1))):
        for i, (a, L, r) in enumerate(row):
            y = line(a); f = lambda e, k: at(np.array([a]), np.array([y + g * e]), np.array([k]))[0]; o = unit(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); p = f(3, 0.001); up_ = np.array([0, 0, -g * 1.0])
            P = [p - up_ * 3 * Q - o * 7 * Q, p + up_ * L * 0.40 * Q + o * 4.0 * Q, p + up_ * L * 0.84 * Q + o * 5.5 * Q, p + up_ * L * 1.17 * Q + o * (3.0 + j * 3) * Q]
            V, F = outward(tube(P, np.array([r * 0.8, r * 0.95, r * 0.6, 0.6]) * Q, seg=8, per=2)); b.add(f"tooth{j}_{i}", (V, F), None, "body", tint=ramp(np.clip((V - p) @ up_ / (L * Q), 0, 1), [(0, TOOTH[0]), (0.3, TOOTH[1]), (1, TOOTH[2])]), fuse=False, surface="shell")


UP_v = lambda a: np.array([UP(x) for x in a])
LOW_v = lambda a: np.array([LOW(x) for x in a])


def add_spears(b):
    rs = np.random.RandomState(2904); n = 0; up = np.array([0, 0, 1.0]); back = np.array([0, 1.0, 0]); side = np.array([1.0, 0, 0])
    # (column, degrees round, length, thickness, how far it leans back)
    rows = [(556, 16, 88, 7.5, -0.30), (572, 34, 108, 8.5, -0.22), (598, 46, 100, 8.5, 0.05), (548, 44, 52, 6.5, -0.1), (628, 40, 92, 8.5, 0.35), (660, 36, 112, 9, 0.6), (700, 34, 126, 9.5, 0.8), (740, 32, 138, 9.5, 0.95), (778, 26, 142, 9.5, 1.05), (812, 24, 132, 9, 1.15), (842, 20, 104, 8, 1.3),
            (640, 62, 80, 8, 0.5), (680, 58, 112, 9, 0.75), (724, 56, 126, 9, 0.95), (766, 54, 130, 9, 1.1), (806, 52, 112, 8.5, 1.3), (840, 50, 82, 7.5, 1.5), (664, 80, 88, 8, 0.7), (704, 78, 112, 9, 0.95), (748, 76, 118, 9, 1.15), (790, 74, 104, 8.5, 1.35), (832, 76, 80, 7.5, 1.6),
            (650, 100, 66, 8, 0.7), (692, 100, 92, 8.5, 0.95), (736, 100, 100, 8.5, 1.15), (780, 101, 88, 8, 1.4), (824, 105, 62, 7, 1.6), (716, 122, 66, 7.5, 1.0), (760, 124, 68, 7.5, 1.2), (802, 126, 54, 7, 1.4)]
    for X, a, L, r, lean in rows:
        for s in (1, -1):
            a_, X_ = a + rs.uniform(-4, 4), X + rs.uniform(-6, 6); p, o = place(a_, X_); o = unit(o[0] * 0.75, o[1] * 0.3, o[2] + 0.12); d = (o + back * lean) * (s, 1, 1); g = rs.uniform(0.9, 1.1)
            spear(b, f"spear{n}", p * (s, 1, 1), d, L * g * Q * 1.18, r * Q * 1.08, "body"); n += 1
    for X, a, L, r, lean in ((586, 24, 92, 7, -0.12), (612, 24, 96, 7, 0.1), (642, 24, 100, 7.5, 0.35), (720, 44, 128, 8, 0.85), (680, 46, 116, 8, 0.6), (758, 42, 134, 8, 1.0), (796, 38, 128, 8, 1.15), (828, 34, 112, 7.5, 1.3), (744, 66, 118, 8, 1.05), (704, 68, 108, 8, 0.8), (786, 64, 112, 8, 1.25),
                             (724, 90, 98, 7.5, 1.0), (766, 90, 98, 7.5, 1.25), (806, 90, 84, 7, 1.5), (672, 92, 84, 7.5, 0.8), (740, 112, 78, 7, 1.1), (784, 114, 68, 7, 1.35), (698, 112, 70, 7, 0.95)):          # and a second growth between them, slimmer
        for s in (1, -1):
            a_, X_ = a + rs.uniform(-3, 3), X + rs.uniform(-5, 5); p, o = place(a_, X_); o = unit(o[0] * 0.85, o[1] * 0.3, o[2] + 0.12); spear(b, f"spear{n}", p * (s, 1, 1), (o + back * lean) * (s, 1, 1), L * rs.uniform(0.9, 1.1) * Q, r * Q, "body"); n += 1
    for X, a, L, r in ((536, 20, 26, 6), (566, 62, 22, 5.5), (520, 6, 26, 6), (600, 74, 26, 6), (616, 60, 34, 7), (596, 60, 22, 5.5)):       # the short ones over the brow and cheek
        for s in (1, -1):
            p, o = place(a, X); spear(b, f"thorn{n}", p * (s, 1, 1), (o + back * 0.55) * (s, 1, 1), L * Q, r * Q, "body"); n += 1
    for X, x, L in ((560, 20, 22), (600, 34, 26), (640, 14, 30), (676, 40, 34), (712, 12, 32), (748, 34, 30), (786, 10, 26), (620, 62, 24), (700, 66, 28)):    # under the belly
        for s in (1, -1):
            p, o = place(180 - x, X); spear(b, f"keel{n}", p * (s, 1, 1), (o + back * 0.8) * (s, 1, 1), L * Q, 6.5 * Q, "body"); n += 1


def add_sail(b):
    # the new feature: a torn sail on eight black rays
    R = [((594, 350), (586, 306), (582, 262), (590, 222)), ((616, 345), (618, 270), (628, 200), (654, 140)), ((646, 342), (658, 262), (684, 180), (738, 108)), ((682, 342), (702, 262), (734, 194), (786, 146)), ((716, 345), (742, 280), (776, 226), (820, 192)), ((746, 350), (776, 302), (804, 264), (838, 240)), ((774, 356), (802, 324), (828, 300), (852, 286))]
    rays = [spline([swung(*p) for p in r], n=8) for r in R]
    web(b, "sail", rays, "body", SAIL, cut=0.24, n=6, nu=16, thick=0.011, ribs=False)
    for i, r in enumerate(rays):
        e = r[-1] + (r[-1] - r[-2]) * 0.35; V, F = tube([r[0], r[2], r[4], r[6], r[7], e], np.array([10, 9, 7, 5, 4.4, 0.6]) * Q, seg=8, per=3); b.add(f"ray{i}", outward((V, F)), None, "body", tint=lit(V, F, ("#100F13", "#1D1B21", "#34313A")), fuse=False, surface="shell")


def fin(b, name, rays, bone, mirror=False, cut=0.3, stops=FIN, r=6.5):
    R = [spline(q, n=6) for q in rays]; web(b, name, R, bone, stops, cut=cut, n=4, nu=10, thick=0.011, ribs=False, mirror=mirror)
    for i, q in enumerate(R):
        V, F = tube([q[0], q[2], q[4], q[5], q[5] + (q[5] - q[4]) * 0.6], np.array([r, r * 0.88, r * 0.72, r * 0.6, 0.5]) * Q, seg=7, per=3); b.add(f"{name}ray{i}", outward((V, F)), None, bone, tint=lit(V, F, ("#100F13", "#1D1B21", "#302D36")), fuse=False, mirror=mirror, surface="shell")


def add_fins(b):
    G = lambda *P: [S(*p) for p in P]
    b.add("shoulder", ell(S(676, 498, 92), np.array((26, 34, 24)) * Q, rot=(-35, 0, 0)), BLACK, "body", mirror=True)
    fin(b, "breast", [G((672, 512, 100), (712, 560, 132), (782, 604, 152)), G((680, 506, 104), (724, 545, 142), (780, 574, 166)), G((688, 500, 104), (728, 528, 146), (768, 546, 172)), G((694, 492, 102), (726, 510, 142), (752, 520, 168))], "body", True)
    fin(b, "belly", [G((800, 474, 34), (822, 500, 48), (858, 528, 56)), G((808, 470, 38), (832, 490, 56), (858, 505, 68)), G((814, 464, 38), (834, 476, 56), (850, 484, 68))], "body", True, r=5)
    fin(b, "throat", [G((578, 520, 44), (580, 545, 58), (586, 580, 64)), G((590, 522, 48), (600, 542, 64), (612, 562, 74)), G((602, 522, 50), (618, 534, 66), (634, 544, 76))], "body", True, r=5)
    T = lambda *P: [swung(X, Y, x, 860) for X, Y, x in P]
    fin(b, "tail", [T((880, 404, 0), (930, 382, 0), (984, 368, 0)), T((890, 408, 0), (926, 398, 0), (958, 394, 0)), T((896, 416, 0), (924, 422, 0), (944, 428, 0)), T((892, 426, 0), (914, 458, 0), (930, 496, 0)), T((884, 432, 0), (900, 486, 0), (934, 562, 0))], "tail", cut=0.34, r=7.5)
    for i, (P, D, L) in enumerate((((898, 400), (1, 0.10), 74), ((900, 410), (1, -0.04), 84), ((900, 424), (1, -0.42), 78), ((894, 434), (0.8, -0.75), 82), ((886, 440), (0.45, -1), 70), ((884, 396), (0.9, 0.62), 58))):
        for s in (1, -1):
            a = swung(*P, 6.0 * s, 860); e = swung(P[0] + D[0] * 10, P[1] - D[1] * 10, 6.0 * s + 3.4 * s, 860); spear(b, f"tspear{i}{s}", a, e - a, L * Q * (1 if s > 0 else 0.86), 7 * Q, "tail")


def settle(ob, start, parts, share, a="body", c="tail"):
    """Weights by place along the body: the fused skin by its own points, each loose piece whole by its root (share(y))."""
    A, B = ob.vertex_groups[a], ob.vertex_groups[c]
    def put(i, h):
        for g in ob.vertex_groups:
            g.remove([i])
        A.add([i], 1 - h, "REPLACE"); B.add([i], h, "REPLACE")
    for v in ob.data.vertices[:start]:
        put(v.index, share(v.co[1]))
    at = start
    for p in parts:
        n = len(p["V"]); h = share(float(p["V"][:7, 1].mean())) if p["bone"] == a else share(9.0)
        for i in range(at, at + n):
            put(i, h)
        at += n


def spinarmada(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); H = b.skin(0.0085); add_mouth(b, H); add_fins(b); add_sail(b); add_spears(b)
    loose = [dict(p) for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0085, smooth=4, band=0.008); settle(ob, len(k.surfaces[k.name][0]), loose, lambda y: tail_share(650 + y / Q))
    O = [(-1.08, -0.62), (-0.5, -0.02), (0.15, 0.42), (0.75, 0.78), (1.05, 0.80), (1.0, 0.05), (0.6, -0.62), (0.0, -0.95), (-0.65, -0.98)]
    look = lambda u, v: ramp(np.hypot(u, v + 0.1), [(0, "#FFE67A"), (0.6, EYE), (1, "#B98A1C")])
    n = unit(0.62, -0.74, 0.16); p = np.array(H.ray_cast(tuple(S(531, 405, 66) + n * 0.15), tuple(-n))[0])
    eyes_of(b, H, p, n, (0.0310, 0.0205), O, [(None, look, (0.5, 0.45, 0.05)), (so.oval(0.15, 0.62, (-0.02, -0.12), n=12), INK, None)], INK, brow=(0.0, 0.6), line=0.30, fine=0.010, rim=1.22, shut="#B9912A", head="body")
    k.export(out)


if __name__ == "__main__":
    spinarmada(*args())
