# Fezantessa (No. 3016 of our own, grown from Fezandipiti) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fezantessa.py -- <the export's Fezantessa.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/3016-Fezantessa.jpg) and its three views: Fezandipiti grown into a
# courtier: an upright slate bird with a poison-green neck, a mask of violet and rose, a crown of green feathers with dark
# points, a great ruff of dark feathers standing open about its throat, wings folded in violet and rose; and behind it the
# long train, layer on layer of feathers with a green eye on each, that runs down to the ground and turns up at its end. It
# is swept to the +X side. The drawing has none of Fezandipiti's pink chain and neither has this.
# px gives a place from the side view's pixels; train(u, t) is the train's own surface.
# To be imported: eye_mark (a peacock's eye on any surface), plumed (a pointed feather with a dark shaft and a tip of its own).
# Joints: body (0, 0, 0.504), wing (0.1, 0, 0.567), tail (0, 0.184, 0.483), neck (0, -0.086, 0.609), head (0, -0.065, 0.882),
# leg (0.07, 0, 0.42).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, tri, unit, smoothstep, spline, outward, sibling, args

g = sibling("glacirune"); Bird, ramp, vane, cast = g.Bird, g.ramp, g.vane, g.cast
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
caster = sibling("cerberhound").caster
brush = sibling("pyropaladin").brush
ex = sibling("excavabbit"); solid, eyes_of = ex.solid, ex.eyes_of
oval = sibling("somnarna").oval
ease = sibling("aurelias").ease

SLATE, SLATEDK, SLATELT = "#2B3237", "#1C2125", "#3C464C"
GREEN, GREENDK, GREENLT = "#54BC5C", "#2F8444", "#86E67E"
CREST, CRESTDK, CRESTLT, CRESTEYE = "#6CC84E", "#3F9A3C", "#A2F07E", "#8CF27C"                   # her crown's green, another than her neck's: gold against white in her shiny
THROAT = "#882C66"
MASK, ROSE, ROSELT, BEAK, BEAKDK = "#35255A", "#9A2E84", "#C04CA8", "#7E6C8A", "#4A3E56"
VIOLET, VIOLETLT, INDIGO, WROSE, WROSEDK = "#5F3690", "#8650B8", "#35206C", "#983C90", "#74285F"
RUFF, RUFFLT, RUFFTIP = "#1E1830", "#352852", "#35594A"
TRAIN, TRAINLT, TRAINDK, EYEGREEN, EYEROSE, EYEDARK = "#241A4C", "#33285E", "#120D24", "#5CE465", "#84306F", "#1A1236"
LEG, LEGLT, CLAW, INK = "#2A2130", "#3C3044", "#17131B", "#120D1C"
GLOW = (0.3, 0.7, 0.32)
K = 0.00159
CAM = unit(0.52, -0.85, 0.12)


def px(X, Y, x=0.0):
    return np.array([x, (X - 625) * K, (712 - Y) * K])


# ==== shared ===================================================================================================================
def plumed(b, name, L, w, face, stops, bone, thick=0.014, tilt=0.0, mirror=False, n=12, shape=(0.35, 0.8, 1.0, 0.86, 0.5, 0.02), dark=0.62):
    """A pointed feather along L: its colours run down it, its shaft and one edge in shade."""
    P = spline(L, n=n); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(shape)), shape) * w / 2; (V, F), t, u, k = vane(P, W, W, face, thick, tilt)
    b.add(name, (V, F), None, bone, tint=ramp(t, stops) * np.where(u < -0.5, dark, np.where(u > 0.5, 1.0, 0.9))[:, None], fuse=False, mirror=mirror, surface="fur"); return P


def eye_mark(b, name, at, a, c, bone, deep=0.0, mirror=False):
    """A peacock's eye: a rose drop, a green ring that shines, a dark heart with a bite out of it. a, c: the green's half sizes."""
    t = np.linspace(0, 2 * math.pi, 16, endpoint=False); drop = [(a * 1.55 * math.cos(q) * (1 - 0.3 * max(math.sin(q), 0) ** 2), c * 1.45 * math.sin(q) + c * 0.55 * max(math.sin(q), 0) ** 3 + c * 0.1) for q in t]
    b.add(f"{name}r", cutout(at, drop, 0.0035 + deep, 0.006, 1.0), EYEROSE, bone, fuse=False, mirror=mirror, surface="fur"); b.add(f"{name}g", cutout(at, [(a * math.cos(q), c * math.sin(q)) for q in t], 0.0062 + deep, 0.005, 1.0), EYEGREEN, bone, fuse=False, mirror=mirror, glow=GLOW, surface="fur")
    b.add(f"{name}d", cutout(at, [(a * 0.55 * math.cos(q), c * 0.55 * math.sin(q) - c * 0.12) for q in np.linspace(-3.6, 0.7, 12)] + [(a * 0.1, -c * 0.02)], 0.0088 + deep, 0.005, 1.0), EYEDARK, bone, fuse=False, mirror=mirror, surface="fur")


# ==== the body and neck ========================================================================================================
G, RAISE = 1.34, 31                                                                              # her head is made a third larger, and carried so many pixels higher, on a long neck
NT = px(568, 172)
hx = lambda X, Y, x=0.0: NT + (px(X, Y, x) - NT) * G + np.array([0, 0, RAISE * K])
NECK = [(562, 288), (541, 254), (540, 222), (551, 190), (562, 160)]                             # the neck's line up to the head


def root(ob, z0, z1):
    """The neck's foot stays with the breast and gives way to the neck's bone from z0 up to z1, so that nothing of it is torn out of the ruff as it bends."""
    N, B = ob.vertex_groups["neck"], ob.vertex_groups["body"]
    for v in ob.data.vertices:
        for q in list(v.groups):
            if q.group == N.index and q.weight > 0:
                w, t = q.weight, float(smoothstep(z0, z1, v.co.z))
                if t < 1:
                    N.add([v.index], w * t, "REPLACE"); B.add([v.index], w * (1 - t), "ADD")


def add_body(b):
    b.add("trunk", tube([px(552, 300), px(585, 335), px(625, 380), px(660, 430)], [0.098, 0.126, 0.12, 0.072], seg=26), SLATE, "body"); b.add("breast", ell(px(556, 312), (0.1, 0.092, 0.11), rot=(-20, 0, 0)), SLATE, "body"); b.add("rump", ell(px(672, 430), (0.066, 0.07, 0.06)), SLATE, "tail")
    b.add("neck", tube([px(*p) for p in NECK] + [hx(566, 168), hx(566, 152)], [0.078, 0.056, 0.0425, 0.0375, 0.038, 0.043, 0.05], seg=22), GREEN, "neck")
    b.add("skull", ell(hx(556, 145), np.array([0.041, 0.05, 0.043]) * G), GREEN, "head"); b.add("face", ell(hx(538, 151), np.array([0.033, 0.036, 0.03]) * G), GREEN, "head")
    zs = [px(*p)[2] for p in NECK] + [hx(0, 168)[2], hx(0, 150)[2]]; yc = lambda z: np.interp(z, zs, [px(*p)[1] for p in NECK] + [hx(566, 0)[1], hx(552, 0)[1]])
    b.paint(lambda P: 0.6 * smoothstep(-0.02, 0.05, P[:, 1] - yc(P[:, 2])), GREENDK, on=["neck", "skull"]); b.paint(lambda P: inside(P[:, 2] - 0.725 - 0.075 * smoothstep(0.034, 0.056, np.hypot(P[:, 0], np.maximum(P[:, 1] - yc(P[:, 2]), 0))), 0.008), SLATE, on=["neck", "breast"])
    # the rose of its throat, running down the front of the neck to a point; the violet of its brow between the two masks
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [px(0, 178)[2], px(0, 168)[2], hx(0, 172)[2], hx(0, 160)[2]], [-0.008, 0.004, 0.034, 0.06]), 0.006) * inside(P[:, 1] - yc(P[:, 2]) + 0.004, 0.006) * inside(P[:, 2] - hx(0, 152)[2], 0.004), THROAT, on=["neck", "face", "skull"])
    b.paint(lambda P: inside(P[:, 1] - hx(549, 0)[1] - 0.25 * (P[:, 2] - hx(0, 140)[2]), 0.004) * inside(hx(0, 156)[2] - P[:, 2], 0.004), MASK, on=["skull", "face"])
    b.paint(lambda P: inside(hx(0, 137)[2] - P[:, 2], 0.004) * inside(P[:, 1] - hx(566, 0)[1], 0.006), CREST, on=["skull", "face"])
    def bare(P):
        return inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.682, 0.692, 0.727, 0.742], [-0.01, 0.0, 0.044, 0.05]), 0.006) * inside(P[:, 2] - 0.745, 0.004) * inside(P[:, 1] + 0.06, 0.006)
    b.paint(bare, GREEN, on=["neck", "breast", "trunk"])
    b.add("thigh", tube([px(622, 408, 0.066), px(626, 452, 0.076), px(634, 502, 0.078), px(638, 530, 0.078)], [0.072, 0.056, 0.039, 0.031], seg=20), SLATE, "leg{s}", mirror=True); b.paint(lambda P: 0.4 * smoothstep(0.02, 0.1, P[:, 1]), SLATEDK, on=["trunk", "thigh", "rump"])


def add_legs(b):
    c = px(638, 512, 0.078)
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.2; o = np.array([math.sin(a), -math.cos(a), 0]); back = max(o[1], 0); L = 0.062 + 0.035 * back; b.add(f"cuff{i}", lick([c + o * 0.026 + (0, 0, 0.03), c + o * 0.036, c + o * (0.046 + 0.02 * back) - (0, 0, L * 0.6), c + o * (0.05 + 0.045 * back) - (0, 0, L)], [0.018, 0.022, 0.016, 0.0014], o, 0.5), SLATE if i % 2 else SLATELT, "leg{s}", fuse=False, mirror=True, surface="fur")
    P = [px(638, 535, 0.078), px(634, 590, 0.079), px(622, 650, 0.082), px(612, 688, 0.084)]; V, F = tube(P, [0.0255, 0.021, 0.0205, 0.0245], seg=14, per=6); b.add("shank", outward((V, F)), None, "leg{s}", tint=ramp((V[:, 2] * 34) % 1.0, [(0, LEG), (0.8, LEGLT), (1, LEG)]), fuse=False, mirror=True, surface="scales")
    an = px(612, 690, 0.084)
    for i, (a, Lg) in enumerate(((-30, 0.105), (4, 0.125), (38, 0.1), (178, 0.07))):
        w = math.radians(a); d = np.array([math.sin(w), -math.cos(w), 0]); q = an * (1, 1, 0); T = [an + (0, 0, 0.002), q + d * Lg * 0.45 + (0, 0, 0.0285), q + d * Lg * 0.8 + (0, 0, 0.021), q + d * Lg + (0, 0, 0.018)]; b.add(f"toe{i}", outward(tube(T, [0.0215, 0.0185, 0.016, 0.0145], seg=10, per=4)), LEGLT if i % 2 else LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
        b.add(f"claw{i}", lick([T[3], T[3] + d * 0.024 + (0, 0, 0.004), T[3] + d * 0.044 - (0, 0, 0.012)], [0.0125, 0.011, 0.0014], np.cross(d, (0, 0, 1.0)), 0.85), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")
    for i, (x, y, L) in enumerate(((0.0, 0.026, 0.105), (0.018, 0.02, 0.085), (-0.016, 0.022, 0.09), (0.006, 0.034, 0.07))):                         # the dark feathers at its heels
        p = an + (x * 0.6, 0.012, 0.004 + 0.008 * i); plumed(b, f"heel{i}", [p, p + (x, y * 1.2, L * 0.45), p + (x * 1.8, y * 2.1, L)], 0.032, (0.9, -0.3, 0.2), [(0, INK), (0.6, LEG), (1, LEGLT)], "leg{s}", mirror=True, n=8, thick=0.012)


# ==== the ruff =================================================================================================================
def add_ruff(b, tree):
    B = px(545, 246); dk, st, ln = [(0, INK), (0.4, RUFF), (0.75, RUFFLT), (0.9, RUFF), (1, INK)], [(0, INK), (0.45, RUFF), (0.66, "#2C2646"), (0.82, RUFFTIP), (1, "#28453B")], [(0, RUFF), (0.5, RUFFLT), (0.72, "#2F3A4A"), (0.86, "#44705A"), (1, RUFFTIP)]
    def ring(tag, count, a0, a1, up, r0, L, w, stops, off, lift=0.0, bow=0.12):
        for s in (1, -1):
            for i in range(count):
                a = math.radians(a0 + (a1 - a0) * (i + off) / max(count - 1, 1)); o = np.array([s * math.sin(a), -math.cos(a), 0]); q = B + o * (r0, r0 * 1.05, 0) + np.array([0, 0, lift - 0.02 * math.cos(a)]); d = unit(*(o * (1, 0.85, 1) + np.array([0, 0, up(a)]))); l = L * (0.88 + 0.16 * math.sin(i * 2.4 + 1) + 0.12 * (a > 1.9)); n = unit(*(np.array([0, 0, 1.0]) * 0.85 - o * up(a))); n = -n if n[1] > 0.2 else n
                plumed(b, f"{tag}{i}{'R' if s > 0 else 'L'}", [q - d * 0.01, q + d * l * 0.4 - n * l * bow * 0.3, q + d * l * 0.75 - n * l * bow * 0.1, q + d * l + n * l * bow * 0.6], w, n, stops[i % len(stops)], "body", tilt=8 * s, n=10, thick=0.013)
    ring("fanback", 8, 76, 178, lambda a: 1.05 + 0.12 * (a > 2.0), 0.052, 0.225, 0.058, (dk, st), 0.0, 0.0)
    ring("fan", 7, 82, 172, lambda a: 0.86, 0.056, 0.2, 0.055, (st, ln, st), 0.3, -0.004)
    ring("low", 7, 62, 176, lambda a: 0.34, 0.06, 0.165, 0.05, (ln, st), 0.1, -0.012, 0.2)
    ring("fall", 7, 36, 170, lambda a: -0.22, 0.066, 0.13, 0.048, (st, ln), 0.0, -0.022, 0.22)
    # the bib: rows laid down the breast to a point
    for r, (z, n, A, L, w) in enumerate(((0.57, 1, 0, 0.115, 0.06), (0.61, 3, 24, 0.118, 0.056), (0.652, 5, 44, 0.12, 0.052), (0.694, 6, 56, 0.115, 0.05), (0.728, 5, 42, 0.105, 0.048))):
        for i in range(n):
            a = -A + 2 * A * i / max(n - 1, 1); p, m = cast(tree, a, z, -0.08)
            if p is None or (r == 4 and abs(a) < 16) or (r == 3 and abs(a) < 14):              # left open: her throat shows down to a point
                continue
            d = np.array([0.22 * math.sin(math.radians(a)) if r < 3 else np.sign(a) * (0, 0, 0, -0.22, -0.5)[r], 0, -1.0]); d = unit(*(d - m * (d @ m))); plumed(b, f"bib{r}{i}", [p - d * 0.03 + m * 0.004, p + d * L * 0.3 + m * 0.013, p + d * L * 0.7 + m * 0.014, p + d * L + m * 0.024], w, m, (st, ln, dk)[(i + r) % 3], "body", n=8, thick=0.012)


# ==== the wings ================================================================================================================
def flank(X, Y, l=0.0):
    a, c = X - 612, Y - 348; q = ((a * 0.74 + c * 0.67) / 118) ** 2 + ((-a * 0.67 + c * 0.74) / 70) ** 2; tail = np.clip((X - 690) / 100, 0, 1)
    return np.array([0.094 + 0.07 * math.sqrt(max(1 - q, 0.0)) - 0.024 * tail - 0.5 * max(600 - X, 0) * K + l, (X - 625) * K, (712 - Y) * K])


def add_wings(b):
    f = lambda P, l: [flank(X, Y, l + 0.003 * i) for i, (X, Y) in enumerate(P)]; face = (1, -0.3, 0.12); kw = dict(mirror=True, thick=0.013, dark=0.72); sh = (0.5, 0.95, 1.0, 0.82, 0.45, 0.02); rd = (0.55, 0.95, 1.0, 1.0, 0.8, 0.1); N = 0
    def put(P, w, l, stops, shape=sh, n=12):
        nonlocal N; plumed(b, f"wf{N}", f(P, l), w * K, face, stops, "wing{s}", shape=shape, n=n, **kw); N += 1
    V, F = ell(flank(622, 344, -0.062), (0.05, 0.085, 0.14), rot=(-46, 0, 0), sub=3); b.add("wingcore", (V, F), "#2E1D58", "wing{s}", fuse=False, mirror=True, surface="fur")
    two = lambda a, c, e=None: [(0, a), (0.55, a), (1, c)]
    for P, w, l, st in (([(570, 350), (590, 385), (620, 412), (652, 430)], 40, -0.012, two(WROSEDK, WROSE)), ([(585, 360), (615, 400), (655, 430), (705, 455)], 40, -0.008, two(INDIGO, "#3E2680")), ([(600, 360), (645, 410), (705, 445), (792, 474)], 42, -0.003, two(WROSE, "#A23C92")), ([(618, 350), (668, 402), (722, 440), (778, 466)], 36, 0.002, two("#6B3EA6", VIOLETLT)),
                        ([(640, 335), (690, 388), (732, 424), (768, 455)], 34, 0.003, two(INDIGO, "#46309A")), ([(645, 318), (690, 362), (722, 398), (745, 428)], 32, 0.002, two(SLATE, "#3A2C5C")), ([(640, 305), (680, 342), (712, 378), (734, 414)], 32, 0.006, two(WROSEDK, WROSE))):
        put(P, w, l, st, n=14)
    for P, w, l, st in (([(580, 335), (600, 365), (630, 388), (655, 396)], 36, 0.004, two(WROSEDK, WROSE)), ([(600, 325), (628, 356), (655, 380), (678, 390)], 36, 0.007, two(WROSE, "#A84C9C")), ([(620, 312), (650, 342), (678, 364), (700, 378)], 34, 0.008, two(WROSE, "#A24494"))):
        put(P, w, l, st, rd)
    for P, w, l, st in (([(556, 318), (566, 342), (580, 362)], 32, 0.004, two(VIOLET, VIOLETLT)), ([(568, 312), (584, 338), (604, 358)], 34, 0.008, two(VIOLET, "#925CC4")), ([(585, 305), (606, 330), (632, 350)], 36, 0.011, two(VIOLET, VIOLETLT)), ([(605, 298), (632, 322), (662, 340)], 34, 0.012, two("#6A3E9C", "#9A60C8")), ([(622, 292), (650, 312), (678, 332)], 32, 0.012, two(VIOLET, VIOLETLT))):
        put(P, w, l, st, rd, 9)
    for P, w, l in (([(553, 298), (560, 314), (570, 328)], 32, 0.009), ([(564, 290), (576, 310), (592, 324)], 34, 0.014), ([(578, 284), (594, 304), (614, 318)], 36, 0.017), ([(596, 280), (616, 298), (638, 312)], 34, 0.017), ([(612, 280), (634, 294), (656, 306)], 30, 0.014)):
        put(P, w, l, [(0, "#54308A"), (0.7, "#6A3E9C"), (1, "#7E4CAE")], rd, 8)
    V, F = ell(flank(580, 293, -0.03), (0.047, 0.055, 0.047), rot=(-35, 0, 24), sub=3); b.add("wingcap", (V, F), None, "wing{s}", tint=ramp((V[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2]), [(0, "#54308A"), (0.7, "#653A98"), (1, "#7A4AAC")]), fuse=False, mirror=True, surface="fur")


# ==== the train ================================================================================================================
TW = unit(0.62, 0.785, 0); TX = np.cross(TW, (0, 0, 1.0))                                         # the way it runs; across it, to the +X side
LINE = spline([(664, 418, 0), (700, 474, 0), (742, 552, 0), (796, 616, 0), (862, 652, 0), (930, 662, 0), (985, 646, 0), (1026, 610, 0)], n=100)[:, :2]
WIDE = [0.045, 0.092, 0.13, 0.16, 0.178, 0.185, 0.18, 0.17]; ARCH = [0.045, 0.075, 0.1, 0.1, 0.07, 0.045, 0.03, 0.02]


def train(u, t, l=0.0):
    """The train's face: u across it (-1 to 1, over 1 past its edge), t down it from the rump, 0 to 1 and a little over; l lifts."""
    u, t, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float), np.asarray(l, float)); q = np.clip(t, 0, 1); i = np.linspace(0, 1, 100); X, Y = np.interp(q, i, LINE[:, 0]), np.interp(q, i, LINE[:, 1]); s = np.linspace(0, 1, 8); more = np.maximum(t - 1, 0)
    w, a = np.interp(q, s, WIDE), np.interp(q, s, ARCH); h = (X - 625) * K; z = (712 - Y) * K; dX, dY = np.interp(q, i, np.gradient(LINE[:, 0])), np.interp(q, i, np.gradient(LINE[:, 1])); n_ = np.hypot(dX, dY); nh, nz = dY / n_, dX / n_
    r = np.abs(u); drop = a * r ** 1.9; h = h + nh * (l - drop * 0.6) + more * 0.5; z = np.maximum(z + nz * l - drop + more * 0.42, 0.024 + np.maximum(l, 0))
    return h[..., None] * TW + (u * w * (1 - 0.08 * r))[..., None] * TX + z[..., None] * np.array([0, 0, 1.0]) + np.array([0.0, 0.0, 0.0])


def add_train(b):
    # its dark body, closed below: what is seen of it from in front is a curtain
    for i, x in enumerate((-0.075, -0.045, -0.01, 0.025, 0.06)):                                   # dark feathers that hang before it
        plumed(b, f"hang{i}", [(x * 0.7, 0.085, 0.42), (x, 0.1 + 0.01 * (i % 2), 0.28), (x * 1.15, 0.115, 0.14), (x * 1.3 + 0.01, 0.13, 0.05 + 0.03 * (i % 2))], 0.055, (0.3, -1, 0.1), [(0, SLATEDK), (0.5, TRAINDK), (1, "#241A46")], "tail", n=12, thick=0.012)
    T = np.linspace(0, 0.95, 22); U = np.linspace(-1, 1, 13); R = []
    for t in T:
        top = train(U, t, -0.012); low = top * (1, 1, 1); low = low - TW * 0.05 * math.sin(math.pi * min(t * 1.3, 1)) - np.array([0, 0, 1.0]) * np.minimum(0.11 * (1 - float(smoothstep(0.45, 0.85, t))) + 0.008, np.maximum(top[:, 2:3] - 0.012, 0.004)); R.append(np.vstack([top, low[::-1]]))
    V, F = solid(np.array(R)); b.add("traincore", (V, F), None, "tail", tint=ramp(np.clip(V[:, 2] / 0.4, 0, 1), [(0, "#1B1438"), (1, TRAINDK)]), fuse=False, surface="fur"); n = 0
    def quill(u0, u1, t0, t1, w, lift, mark=0.8, size=1.0, stops=None, tip=1.0):
        nonlocal n; m = 16; q = np.linspace(0, 1, m); uu = u0 + (u1 - u0) * q ** 0.8; tt = t0 + (t1 - t0) * q; P = train(uu, tt, lift + 0.012 * q ** 2 * tip); e = 0.01; tn = np.maximum(tt, 0.02); N_ = np.cross(train(uu + e, tn, lift) - train(uu - e, tn, lift), train(uu, tn + e, lift) - train(uu, tn - e, lift)); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); N_ *= np.sign((N_ @ np.array([0, 0.3, 1.0])).mean()); f = N_[m // 2]
        W = np.interp(q, [0, 0.15, 0.5, 0.74, 0.88, 0.96, 1], [0.45, 0.75, 1.0, 1.0, 0.74, 0.34, 0.02]) * w / 2; (V, F), t, u, k = vane(P, W, W, f, 0.013); st = stops or [(0, TRAINDK), (0.4, TRAIN), (0.75, TRAINLT), (0.92, "#2B2358"), (1, "#1D3A38")]
        b.add(f"quill{n}", (V, F), None, "tail", tint=ramp(t, st) * np.where(np.abs(u) > 0.5, 0.72, 1.0)[:, None], fuse=False, surface="fur")
        if mark:
            j = mark * (m - 1); at_ = lambda M: np.array([np.interp(j, np.arange(m), M[:, i]) for i in range(3)]); c, d = at_(P), unit(*(P[int(j) + 1] - P[int(j)])); nn = at_(N_); nn = unit(*(nn - d * (nn @ d))); x = np.cross(d, nn); eye_mark(b, f"eye{n}_", lambda uu, v, l: c + np.asarray(uu)[:, None] * x + np.asarray(v)[:, None] * d + np.asarray(l)[:, None] * nn, 0.0195 * size, 0.031 * size, "tail", deep=0.0055)
        n += 1
    D = [(0, TRAINDK), (0.6, "#1B1338"), (1, "#2A2050")]
    for u, t1, w in ((-1.12, 0.62, 0.07), (-1.16, 0.8, 0.08), (-1.12, 0.98, 0.08), (1.12, 0.62, 0.07), (1.16, 0.8, 0.08), (1.12, 0.98, 0.08), (-1.06, 0.46, 0.06), (1.06, 0.46, 0.06)):                                 # torn dark edges
        quill(u * 0.62, u, t1 - 0.42, t1, w, -0.006, 0, stops=D, tip=-0.5)
    for i, (u, t1) in enumerate(((-0.92, 1.04), (-0.46, 1.12), (0.0, 1.17), (0.46, 1.13), (0.92, 1.03))):
        quill(u * 0.8, u * 1.06, 0.45, t1, 0.105, 0.0 + 0.004 * (i % 2), 0.78, 1.15)
    for i, u in enumerate((-0.78, -0.26, 0.26, 0.78)):
        quill(u * 0.8, u, 0.32, 0.84 - 0.03 * abs(u), 0.105, 0.012 + 0.004 * (i % 2), 0.8, 1.15)
    for i, u in enumerate((-0.98, -0.5, 0.0, 0.5, 0.98)):
        quill(u * 0.7, u, 0.18, 0.66 - 0.04 * abs(u), 0.1, 0.022 + 0.004 * (i % 2), 0.8, 1.15)
    for i, u in enumerate((-0.76, -0.25, 0.25, 0.76)):
        quill(u * 0.7, u, 0.08, 0.485, 0.088, 0.033 + 0.004 * (i % 2), 0.78, 0.98)
    for i, u in enumerate((-0.9, -0.3, 0.3, 0.9)):
        quill(u * 0.6, u, 0.0, 0.33 - 0.03 * abs(u), 0.07, 0.043 + 0.003 * (i % 2), 0.78, 0.82)
    for i, u in enumerate((-0.7, 0.0, 0.7)):
        quill(u * 0.6, u, 0.0, 0.2, 0.062, 0.05, 0, stops=[(0, SLATE), (0.6, "#242840"), (1, TRAINLT)])


# ==== the head =================================================================================================================
def add_face(b, tree):
    kw = dict(fuse=False, surface="skin"); q = hx(548, 146)
    for s in (1, -1):
        d = unit(-0.93 * s, 0.36, 0.0)
        def at(u, v, l, d=d, s=s):                                                                 # cast from beside and a little ahead; a corner past the head goes to the skin nearest it
            P = []
            for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                q = tree.ray_cast(Vector((0.12 * s, a - 0.04, c)), Vector(d))
                if q[0] is None or q[0][0] * s < 0.004:
                    q = tree.find_nearest(Vector((0.03 * s, a, c)))
                P.append(np.array(q[0]) + np.array(q[1]) * h)
            return np.array(P)
        O = lambda P: [(hx(X, Y)[1], hx(X, Y)[2]) for X, Y in P]
        b.add(f"mask{s}", cutout(at, O([(515, 150), (517, 138), (523, 128), (533, 122), (548, 120), (564, 122), (560, 133), (568, 137), (560, 152), (548, 162), (530, 165), (519, 161)]), 0.0026, 0.008, 0.014), MASK, "head", **kw)
        b.add(f"rose{s}", cutout(at, O([(519, 152), (522, 141), (531, 132), (546, 127), (560, 126), (555, 137), (547, 147), (532, 152)]), 0.0046, 0.008, 0.014), ROSE, "head", **kw)

        b.add(f"band{s}", cutout(at, O([(520, 154), (532, 155), (547, 151), (557, 142), (570, 137), (563, 153), (549, 163), (530, 166), (521, 162)]), 0.0048, 0.008, 0.014), MASK, "head", **kw)
    P = [hx(527, 146), hx(514, 149), hx(503, 160), hx(498, 180)]; V, F = tube(P, np.array([0.0275, 0.0205, 0.0128, 0.0012]) * G, seg=16, per=6); t = np.clip((P[0][1] - V[:, 1]) / (P[0][1] - P[-1][1]), 0, 1); b.add("bill", outward((V * (0.82, 1, 1), F)), None, "head", tint=ramp(t, [(0, "#8E7C9A"), (0.6, BEAK), (1, BEAKDK)]), fuse=False, surface="shell")
    b.add("lowbill", outward(tube([hx(530, 161), hx(516, 163), hx(505, 168)], np.array([0.0165, 0.0105, 0.003]) * G, seg=12, per=4)), BEAKDK, "head", fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(hx(513, 150, 0.0125 * s), np.array([0.0026, 0.006, 0.0022]) * G, rot=(35, 0, 0), sub=2), INK, "head", fuse=False)


def add_crest(b):
    """A crown of green feathers, a dark point with a green spot to each, broad to the front camera; dark ones at its foot."""
    c = hx(560, 123); ex_ = unit(0.88, 0.48, 0); up = unit(0.0, 0.1, 1); f = unit(0.45, -0.88, 0.12); st = [(0, CRESTDK), (0.25, CREST), (0.5, CRESTLT), (0.62, CREST), (0.68, "#25382F"), (0.8, SLATE), (1, SLATEDK)]
    for i, (a, L, back) in enumerate(((-62, 0.09, 0.0), (-38, 0.115, 0.006), (-14, 0.138, -0.004), (8, 0.165, 0.006), (32, 0.135, -0.004), (54, 0.12, 0.006), (78, 0.1, 0.0))):
        w = math.radians(a); d = unit(*(ex_ * math.sin(w) * 1.05 + up * math.cos(w))); o = c + ex_ * 0.028 * math.sin(w) - f * back; P = plumed(b, f"crest{i}", [o, o + d * L * 0.4, o + d * L * 0.75 + ex_ * 0.004, o + d * L + ex_ * 0.012 * (1 if a >= 0 else -1)], 0.034 + 0.008 * (L > 0.13), f, st, "head", n=16, thick=0.014, shape=(0.3, 0.7, 0.95, 1.0, 0.6, 0.02), dark=0.8)
        p = o + d * L * 0.74 + ex_ * 0.004; x = unit(*np.cross(d, f)); m = unit(*np.cross(x, d)); m = m if m @ f > 0 else -m
        for sg in (1, -1):
            at = lambda u, v, l, p=p, x=x, d=d, m=m, sg=sg: p + np.asarray(u)[:, None] * x + np.asarray(v)[:, None] * d + np.asarray(l)[:, None] * m * sg; b.add(f"spot{i}{sg}", cutout(at, [(0.0075 * math.cos(q), 0.0135 * math.sin(q)) for q in np.linspace(0, 6.283, 12, endpoint=False)], 0.0095, 0.006, 1.0), CRESTEYE, "head", fuse=False, glow=GLOW, surface="fur")
    for i, a in enumerate((-80, -50, -22, 4, 28, 52, 80, 105)):
        w = math.radians(a); d = unit(*(ex_ * math.sin(w) * 1.1 + up * math.cos(w) + f * 0.22)); o = c + ex_ * 0.024 * math.sin(w) + f * 0.012 - up * 0.004; plumed(b, f"foot{i}", [o - d * 0.01, o + d * 0.03, o + d * 0.068], 0.034, f, [(0, SLATEDK), (0.7, SLATE), (1, "#2E4A40")], "head", n=7, thick=0.013)


EYE = [(-1.05, -0.42), (-0.5, 0.22), (0.1, 0.62), (0.65, 0.78), (1.15, 0.9), (0.95, 0.1), (0.5, -0.5), (-0.1, -0.75), (-0.65, -0.72)]


def fezantessa(src, out):
    k = Kit(src, coat="fur"); b = Bird(k); add_body(b); head = sibling("abyssaurus").only(b, ("skull", "face", "neck"), 0.0055); trunk = sibling("abyssaurus").only(b, ("trunk", "breast", "neck"), 0.0085)
    add_face(b, head); add_crest(b); add_legs(b); add_ruff(b, trunk); add_wings(b); add_train(b)
    ob = b.build(voxel=0.0076, smooth=5, band=0.006, wband=0.06); ease(ob, {"wing": 0.3, "tail": 0.55}); root(ob, 0.70, 0.86)
    p = hx(535, 139.5, 0.0) + np.array([0.036 * G, 0, 0]); iris = lambda u, v: ramp(0.5 - 0.5 * v, [(0, "#22143E"), (0.45, "#4A2A8A"), (1, "#A87CF0")])
    eyes_of(b, head, p, (0.9, -0.42, 0.08), (0.0285 * G, 0.0165 * G), EYE, [(None, "#CFBCEC", None), (oval(0.6, 0.98, (0.08, 0.02), n=20), iris, None), (oval(0.24, 0.5, (0.08, 0.04), n=12), "#150C28", None), (oval(0.17, 0.26, (-0.14, 0.24), n=12), "#FFFFFF", None)], INK, brow=(0.12, 0.5), line=0.36, fine=0.011, rim=1.24, base=0.0045)
    k.export(out)


if __name__ == "__main__":
    fezantessa(*args())
