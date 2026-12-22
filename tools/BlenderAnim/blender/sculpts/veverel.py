# Veverel (Carpathia No. 10091), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/veverel.py -- <the export's Veverel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10091-Veverel.jpg) and its brief: a young red squirrel sitting up on
# its haunches, its cheeks stuffed out round and pale, holding a hazelnut nearly as big as its face to its two front
# teeth. Great dark eyes in pale masks; tall ears that end in dark brushes; behind it, higher than its head, a brush of a
# tail that sweeps up in an S and curls over on itself, with spirals carved in its darker fur, which is what it is known by.
#
# The tail lies in a plane of its own that faces both of the game's cameras: sail(p, z, d) is a place of it, p across, z up,
# d away from the front view. The nut goes half with the head and half with the body, and the hands with it, so that it
# stays at the teeth. The line's frame is here; veverar.py takes it through sibling("veverel") with a table of its own:
# Squirrel, sail, plume (a brush swept along a line, with its falls of fur) and spiral (a coil laid on it).
import os, sys, math, copy
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

hz = sibling("hatzlet")
lu, m = hz.lu, hz.m
Frame, Fur, loft, mix, build, tint, Turn, lick = hz.Frame, hz.Fur, hz.loft, hz.mix, hz.build, hz.tint, hz.Turn, hz.lu.lick
dish = sibling("liliacel").dish

COAT, COATD, COATL = "#D9562E", "#A93C22", "#E46D42"
BELLY, BELLYD = "#F6E1B8", "#D9B78C"
TAILC, TAILD, SPIRAL, CURL = "#A33F27", "#8A3221", "#6A2219", "#7A2C1E"
EARIN, TUFT, PAW, PAWD, NOSE, LINE = "#D08A6C", "#33221C", "#C8805F", "#7A4A38", "#7E4C40", "#3A1D16"
NUT, NUTL, NUTD, BITE = "#A85A2C", "#C98A4E", "#74401F", "#D9B07A"
IRIS, IRISD, INK = "#5E3220", "#2A1712", "#1A100E"
R_, B_ = np.array((0.853, 0.522, 0.0)), np.array((-0.522, 0.853, 0.0))


def sail(p, z, d=0.075):
    return R_ * p + B_ * d + np.array((0, 0, z))


class Young:
    """Veverel's measures before the turn, facing -y."""
    YAW, VOXEL, K = -4, 0.0052, 1.0
    TORSO = ((0.048, 0.012, 0.064, 0.06, 0.066), (0.07, 0.006, 0.08, 0.076, 0.076), (0.12, -0.004, 0.072, 0.07, 0.07), (0.17, -0.02, 0.06, 0.058, 0.06), (0.21, -0.035, 0.05, 0.048, 0.052))            # z, y, half width, ahead, behind
    HEAD, SIZE, HYAW, HPITCH = (-0.004, -0.062, 0.264), 0.085, -4, 0
    HAUNCH = ((0.07, 0.0, 0.066), (0.044, 0.062, 0.062))
    HSTEP = dict(R=(0.0, 0.0), L=(-0.004, -0.012))
    FOOT = dict(at=(0.066, -0.048), w=0.019, L=0.027, r=0.0078, h=0.022, long=0.03)
    ARM = (((0.05, -0.03, 0.186), 0.03), ((0.074, -0.05, 0.15), 0.026), ((0.074, -0.095, 0.132), 0.02), ((0.05, -0.14, 0.146), 0.0155))
    EARS = dict(R=((0.045, -0.05, 0.318), (0.092, -0.03, 0.47), (0.5, -1.0, 0.05)), L=((-0.043, -0.066, 0.322), (-0.052, -0.03, 0.47), (-1.0, -0.42, 0.0)))
    EARW, TUFTL = 0.029, 0.09


class Squirrel:
    def __init__(self, k, S):
        self.k, self.S, self.T = k, S, Turn(S.YAW); self.F = Frame(k, self.T(*S.HEAD), S.SIZE, yaw=S.HYAW + S.YAW, pitch=S.HPITCH)

    def body(self):
        k, S, T = self.k, self.S, self.T; X, back = tuple(T.way(1, 0, 0)), T.way(0, 1, 0)
        k.add("torso", loft([(T(0, y, z), w, a, b) for z, y, w, a, b in S.TORSO], back, side=X, seg=28), COAT, "body")
        for s, b in ((1, "R"), (-1, "L")):
            dx, dy = S.HSTEP[b]; c, r = S.HAUNCH; k.add(f"haunch{b}", T.put(ell(((c[0] + dx) * s, c[1] + dy, c[2]), r, rot=(16, 0, -8 * s))), COAT, f"leg{b}")
            f = S.FOOT; q = T((f["at"][0] + dx) * s, f["at"][1] + dy, 0); w = T.way((0.12, 0.7)[s < 0] * s, -1, 0)
            k.add(f"heel{b}", ell(q - w * f["long"] * 0.35 + (0, 0, f["h"] * 0.5), (f["w"] * 0.95, f["long"], f["h"] * 0.52), rot=(0, 0, math.degrees(math.atan2(w[0], -w[1])))), PAW, f"leg{b}")
            hz.hand(k, f"foot{b}", q + w * f["long"] * 0.35, w, f["w"], f["L"], f["r"], f["h"], PAW, PAWD, f"leg{b}", splay=[a * s for a in (-33, -11, 11, 33)], clawl=0.5)

    def head(self):
        F = self.F
        F.add("skull", ell((0, 0.02, 0.1), (0.93, 0.94, 0.92)), COAT); F.add("jaw", ell((0, -0.2, -0.4), (0.66, 0.7, 0.5)), COAT)

    def ear(self, b, tufts=6):
        """A tall ear, lined, and the brush of dark hair at its end."""
        k, S, T, F = self.k, self.S, self.T, self.F; r, e, fc = S.EARS[b]; r, e, fc = T(*r), T(*e), T.way(*fc); L = np.linalg.norm(e - r); d = unit(*(e - r)); w = S.EARW; s = 1 if b == "R" else -1
        share = lambda P: {"head": np.full(len(P), 0.65), f"ear{b}": np.full(len(P), 0.35)}
        dish(k, f"ear{b}", "head", r, d, L, w, fc, (0.86, 1.0, 1.02, 0.94, 0.78, 0.6, 0.46), (COAT, COATL), lambda u, v: mix(np.tile(srgb(EARIN), (len(u), 1)), COATD, 0.5 * smoothstep(0.35, 0.05, np.abs(v)) * smoothstep(0.7, 0.2, u)), None, share=share, cup=0.8, rim=0.7, foot=0.12, top=0.9, thick=0.3, blunt=0.9, nu=20, nv=13)
        ac = np.cross(d, fc); up = e - d * L * 0.16; rs = np.random.RandomState(7)
        for i, (x, l, c) in enumerate(((0.0, 1.0, TUFT), (0.5, 0.84, TUFT), (-0.5, 0.8, TUFT), (0.92, 0.6, COATD), (-0.92, 0.56, COATD), (0.25, 0.7, "#4A2A20"))[:tufts]):
            o = up + ac * x * w * 0.5 + fc * (0.1 if i < 5 else 0.5) * w * 0.4; g = unit(*(d + ac * x * 0.32)); l = S.TUFTL * l * 1.25; bend = R_ * 0.3 * l
            V, Q = lick([o, o + g * l * 0.33, o + g * l * 0.66 + bend * 0.3, o + g * l + bend], [w * 0.42, w * 0.5, w * 0.34, 0.0008], fc, 0.6); h = (V - o) @ g / l
            tint(k, f"tuft{b}{i}", (V, Q), mix(np.tile(srgb(COATD if i < 5 else COAT), (len(V), 1)), c, smoothstep(0.12, 0.45, h)), "head", share=share, surface="hair")
        for j, x in enumerate((0.8, -0.8)):
            o = r + ac * x * w * 0.9 - d * 0.004 * S.K; k.add(f"earfoot{b}{j}", lick([o, o + d * 0.012 * S.K, o + (d + ac * x * 0.7) * 0.022 * S.K, o + (d + ac * x) * 0.032 * S.K], [0.007 * S.K, 0.0085 * S.K, 0.005 * S.K, 0.0008], fc, 0.5), (COAT, COATD)[j], "head", fuse=False)

    def eyes(self, place, normal, half, look, outline=None):
        lu.eyes(self.k, self.F, place, normal, half, outline or sibling("iepurel").ROUND, look, BELLY, INK, rim=INK, rimwide=1.16, line=0.17, lift=0.004 * self.S.K, shut=1.08)


def plume(k, name, core, radii, deep, bone, colour, nu=90, nv=36):
    """A brush swept along core (places of the sail), radii across and deep (a share of them) through it. Gives its shape, a
    tree to lay things on and on(t, a): the place on its face at t along it, a across (-1 to 1), side 1 toward the front view."""
    P = spline(core, n=nu); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); R = np.maximum(np.interp(np.linspace(0, len(radii) - 1, nu), np.arange(len(radii)), radii), 0.0015)
    th = np.linspace(0, 2 * math.pi, nv, endpoint=False); A = np.cross(D, B_); A /= np.linalg.norm(A, axis=1, keepdims=True)
    V = (P[:, None] + (R[:, None] * np.cos(th))[..., None] * A[:, None] + (R[:, None] * deep * np.sin(th))[..., None] * -B_[None, None]).reshape(-1, 3); V = np.vstack([V, P[0] - D[0] * R[0] * 0.5, P[-1] + D[-1] * R[-1] * 0.6])
    F = [[i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j] for i in range(nu - 1) for j in range(nv)] + [[nu * nv, (j + 1) % nv, j] for j in range(nv)] + [[nu * nv + 1, (nu - 1) * nv + j, (nu - 1) * nv + (j + 1) % nv] for j in range(nv)]
    shp = outward((V, F)); t = np.concatenate([np.repeat(np.linspace(0, 1, nu), nv), [0, 1]]); c = np.concatenate([np.tile(np.cos(th), nu), [0, 0]])
    tint(k, name, shp, colour(t, c), bone, surface="hair")
    def on(q, a, side=1, off=0.0):
        i = q * (nu - 1); j = int(min(i, nu - 2)); f = i - j; p, x, r = (Y[j] * (1 - f) + Y[j + 1] * f for Y in (P, A, R)); return p + x * r * a - B_ * side * (r * deep * math.sqrt(max(1 - a * a, 0)) + off)
    return shp, m.tree_of(shp), on, P, D, A, R


def point(k, name, P, D, A, R, t, s, L, w, colour, bone="tail", out=0.3):
    """A pointed lock that breaks a brush's outline on side s: its root within, along the flow, its end parting from it."""
    n = len(P) - 1; j = int(t * n); a, d, r = A[j] * s, D[j], R[j]; e = min(j + 4, n)
    pts = [P[j] + a * (r - w * 1.5), P[j] + a * (r - w * 0.75) + d * L * 0.35, P[j] + a * (r - w * 0.35 + L * out * 0.4) + d * L * 0.7, P[j] + a * (r - w * 0.4 + L * out) + d * L]
    k.add(name, lick(pts, [w * 0.8, w, w * 0.62, 0.0008], B_, 1.1), colour, bone, fuse=False, surface="hair")


def spiral(k, name, tree, c, r, turns, w, colour, bone, side=1, start=0.0, hand=1, tail=0.0, tailway=(0, 0, -1), lift=0.0002):
    """A coil laid on a brush's face about c: r its outer radius, w its half width at its fattest, running out at its end along
    tailway for tail."""
    n = int(26 * turns) + 8; a = np.linspace(0, turns * 2 * math.pi, n); q = r * (1 - 0.86 * a / a[-1]); u, v = R_, np.array((0, 0, 1.0))
    P = [np.array(c) + u * math.cos(start + hand * x) * y + v * math.sin(start + hand * x) * y for x, y in zip(a, q)]
    if tail:
        t0 = P[0]; tw = unit(*tailway); T0 = unit(*(P[0] - P[1])); P = [t0 + T0 * tail * f * (1 - 0.5 * f) + tw * tail * 0.5 * f * f for f in np.linspace(1, 0.12, 9)] + P
    L = []
    for p in P:
        h = tree.ray_cast(Vector(p - B_ * side * 0.6), Vector(B_ * side))
        if h[0] is not None:
            L.append(np.array(h[0]) + np.array(h[1]) * (np.sign(np.array(h[1]) @ (-B_ * side)) or 1) * lift)
    s = np.linspace(0, 1, len(L)); W = w * np.interp(s, [0, 0.18, 0.45, 0.85, 1], [0.05, 0.9, 1.0, 0.75, 0.5])
    V, Q, _ = (lambda o: (o[0][0], o[0][1], 0))(m.tress(L, W, -B_ * side, f=0.14, seg=8, per=1)); tint(k, name, (V, Q), np.tile(srgb(colour), (len(V), 1)), bone, surface="hair")


def veverel(src, out):
    k = Kit(src, coat="fur"); b = Squirrel(k, Young); T, F, S = b.T, b.F, b.S; g = F.g
    b.body(); b.head()
    F.add("cheek", ell((0.74, -0.44, -0.5), (0.58, 0.54, 0.42), rot=(0, 14, 0)), BELLY, both=True); F.add("snout", ell((0, -0.84, -0.26), (0.36, 0.3, 0.24)), BELLY); F.add("lip", ell((0.17, -1.02, -0.34), (0.2, 0.16, 0.14)), BELLY, both=True); F.add("bridge", ell((0, -0.86, -0.02), (0.22, 0.24, 0.2)), COAT)
    # the arms, folded to the nut
    half = lambda P: {"body": np.full(len(P), 0.5), "head": np.full(len(P), 0.5)}
    NC = np.array((0.0, -0.178, 0.163)); nr = 0.047
    for s, B in ((1, "R"), (-1, "L")):
        k.add(f"arm{B}", loft([(T(x * s, y, z), r, r, r * 1.05) for (x, y, z), r in S.ARM], T.way(0, 1, 0), side=tuple(T.way(1, 0, 0)), seg=16), COAT, "body")
        q = T(0.046 * s, -0.146, 0.15); V, Q = ell(q, (0.0135, 0.0165, 0.0145), sub=3); tint(k, f"palm{B}", (V, Q), np.tile(srgb(PAW), (len(V), 1)), "body", share=half)
        for i, (a, l) in enumerate(((34, 1.0), (6, 1.06), (-20, 0.98), (-46, 0.8))):
            e = math.radians(a); L = [T(*(NC + np.array((s * math.sin(t) * 1.05, -math.cos(t), 0)) * (nr + 0.003) * math.cos(e * 0.6) + (0, 0, math.sin(e) * nr * 0.72 - 0.006))) for t in np.linspace(1.6, 1.6 - 0.82 * l, 6)]
            V, Q = outward(tube([q] + L, [0.0062, 0.0062, 0.006, 0.0058, 0.0055, 0.0052, 0.0046], seg=9, per=2)); tint(k, f"finger{B}{i}", (V, Q), np.tile(srgb(PAW), (len(V), 1)), "body", share=half)
            V, Q = ell(L[-1] + T.way(0, -1, 0) * 0.002, (0.0036, 0.0036, 0.0036), sub=2); tint(k, f"nail{B}{i}", (V, Q), np.tile(srgb(PAWD), (len(V), 1)), "body", share=half)
    V, Q = outward(loft([(T(*(NC + (0, y, z))), r, r, r) for z, y, r in ((0.034, 0.002, 0.034), (0.024, 0.001, 0.0425), (0.006, 0, 0.0475), (-0.018, 0, 0.042), (-0.038, 0, 0.026), (-0.051, 0, 0.007))], (0, 1, 0), seg=40, per=6)); t = T.back(V) - NC; a = np.arctan2(t[:, 0], -t[:, 1])
    c = mix(np.tile(srgb(NUT), (len(V), 1)), NUTL, 0.7 * inside(np.abs(np.sin(a * 3 + 0.4)) - 0.25, 0.2) * smoothstep(-0.04, 0.0, t[:, 2])); c = mix(c, NUTD, 0.9 * smoothstep(-0.028, -0.036, t[:, 2] + 0.004 * np.sin(a * 11))); c = mix(c, NUTD, 0.7 * inside(np.abs(np.sin(a * 5)) - 0.04, 0.05)); c = mix(c, BITE, smoothstep(0.0285, 0.0315, t[:, 2] + 0.003 * np.sin(a * 4)))
    tint(k, "nut", (V, Q), c, "body", share=half, surface="shell")
    fur = Fur(k, Young.VOXEL, 4, 3)
    b.ear("R"); b.ear("L")

    # the tail: one great brush, up in an S and over; its end curled in on itself before it
    U = 0.00064; pl = lambda px, py, d=0.078: sail((px - 465) * U, (930 - py) * U, d)
    CORE = [pl(520, 850, 0.06), pl(610, 820, 0.07), pl(695, 755), pl(715, 650), pl(680, 540), pl(655, 430), pl(690, 345), pl(770, 312), pl(845, 350), pl(872, 430)]; RAD = [0.03, 0.054, 0.077, 0.081, 0.077, 0.075, 0.07, 0.064, 0.055, 0.03]
    def coat(t, c):
        A = mix(np.tile(srgb(TAILC), (len(t), 1)), TAILD, 0.8 * smoothstep(0.45, 0.95, c) + 0.5 * smoothstep(0.25, 0.0, t)); return mix(A, "#B84C2F", 0.5 * smoothstep(-0.2, -0.95, c))
    shp, tree, on, P, D, A, R = plume(k, "tail", CORE, RAD, 0.62, "tail", coat, nu=70, nv=32)
    CUR = [pl(852, 360), pl(874, 430, 0.076), pl(866, 510, 0.072), pl(822, 548, 0.064), pl(778, 520, 0.054), pl(778, 472, 0.046), pl(812, 452, 0.041), pl(834, 478, 0.039)]
    plume(k, "tailcurl", CUR, [0.046, 0.0545, 0.047, 0.038, 0.03, 0.023, 0.016, 0.007], 0.7, "tail", lambda t, c: mix(mix(np.tile(srgb(TAILC), (len(t), 1)), CURL, smoothstep(0.3, 0.6, t)), SPIRAL, 0.65 * smoothstep(0.3, 1.0, -c) * smoothstep(0.35, 0.55, t)), nu=50, nv=22)
    brush = copy.copy(fur); brush.tree = tree
    # its fur: falls round it one over the next, and points that break its outline
    for s, F_ in ((1, [(t, 0.052) for t in np.arange(0.1, 0.99, 0.068)]), (-1, [(t, 0.05) for t in np.arange(0.08, 0.62, 0.068)])):
        for i, (t, L) in enumerate(F_):
            point(k, f"point{s}{i}", P, D, A, R, t, s, L * (1.35, 1.1, 1.5)[i % 3], 0.018, (TAILC, TAILD)[i % 2], out=(0.18, 0.1, 0.24)[i % 3]); point(k, f"pointb{s}{i}", P, D, A, R, min(t + 0.045, 0.99), s, L * (0.8, 1.05, 0.9)[i % 3], 0.014, (TAILD, TAILC)[i % 2], out=(0.12, 0.2)[i % 2])
    k.add("curlheart", ell(pl(822, 494, 0.07), (0.034, 0.02, 0.034)), SPIRAL, "tail", fuse=False)
    # its spirals, on both faces
    for f in (1, -1):
        for i, (px, py, r, tr, w, st, hd, tl, tw) in enumerate(((680, 432, 0.041, 1.6, 0.012, 2.4, -1, 0.06, (0.2, 0, -1)), (668, 585, 0.043, 1.6, 0.0125, 0.4, 1, 0.09, (0.5, 0, -1)), (770, 306, 0.037, 1.5, 0.0115, 3.4, 1, 0.075, (-1, 0, -0.1)), (722, 716, 0.033, 1.5, 0.0105, 0.8, 1, 0.055, (-0.3, 0, -1)), )):
            spiral(k, f"spiral{f}{i}", tree, pl(px, py), r, tr, w, SPIRAL, "tail", side=f, start=st, hand=hd, tail=tl, tailway=tw)

    # fur at the cheeks, the crown, the breast, the elbows, the haunches
    for s in (1, -1):
        fur.tier(f"cheekf{s}", [F.at((0.95 * s, 0.05, 0.1)), F.at((0.98 * s, 0.12, -0.25)), F.at((0.82 * s, 0.14, -0.6))], F.way((0.6 * s, 0.75, -0.25)), 5, 0.3 * g, 0.08 * g, COAT, "head", lift=0.0015, flick=0.28, wild=0.4, thick=0.002)
        for j, (p, d, L) in enumerate((((0.086, -0.05, 0.142), (0.35, 0.75, -0.6), 0.034), ((0.08, -0.03, 0.155), (0.4, 0.9, -0.2), 0.03))):
            fur.lay(f"wisp{s}{j}", T(p[0] * s, p[1], p[2]), T.way(d[0] * s, d[1], d[2]), L, 0.009, (COATD, COAT)[j], "body", flick=0.1, free=0.75)
    for i, (x, d) in enumerate(((-0.1, (-0.4, 0.1, 1)), (0.06, (-0.1, 0.15, 1)), (0.2, (0.3, 0.2, 1)))):
        fur.lay(f"crown{i}", F.at((x, -0.25, 1.0)), F.way(d), 0.36 * g, 0.09 * g, COAT if i != 1 else COATD, "head", flick=0.0, free=0.75)

    # the nose, the teeth, the mouth's line, the brows
    V, Q = outward(loft([(F.at((0, -1.16, -0.1)), 0.17 * g, 0.07 * g, 0.07 * g), (F.at((0, -1.2, -0.17)), 0.13 * g, 0.075 * g, 0.075 * g), (F.at((0, -1.18, -0.25)), 0.03 * g, 0.03 * g, 0.03 * g)], F.way((0, 1, 0)), side=tuple(F.way((1, 0, 0))), seg=16)); k.add("nose", (V, Q), NOSE, "head", fuse=False)
    for s in (1, -1):
        F.add(f"tooth{s}", ell((0.066 * s, -1.08, -0.53), (0.062, 0.05, 0.12)), "#FBF6EA", fuse=False, surface="shell")
        lu_ = lambda L, r, c, nm: k.add(f"{nm}{s}", tube([np.array(h[0]) + np.array(h[1]) * 0.003 * g for h in (fur.tree.ray_cast(Vector(F.at((x * s, -2.2, z))), Vector(F.way((0, 1, 0)))) for x, z in spline([(p, q, 0) for p, q in L], n=11)[:, :2]) if h[0] is not None], np.sin(np.linspace(0.3, math.pi - 0.3, 11)) ** 0.6 * r * g, seg=6, per=1), c, "head", fuse=False)
        lu_(((0.0, -0.26), (0.05, -0.4), (0.2, -0.47), (0.36, -0.4)), 0.026, LINE, "mouth"); lu_(((0.32, 0.7), (0.46, 0.79), (0.64, 0.74)), 0.045, "#7A2A1A", "brow")

    def skin(P_, C):
        q, t = F.back(P_), T.back(P_); A_ = np.array(C); hd = smoothstep(1.62, 1.55, np.linalg.norm(q - (0, 0, -0.05), axis=1)) * (t[:, 2] > 0.19); x = np.abs(q[:, 0])
        for s in (1, -1):
            d = np.linalg.norm((q - (0.55 * s, -0.78, 0.2)) / (0.4, 0.62, 0.5), axis=1); A_ = mix(A_, BELLY, hd * inside(d - 1, 0.07) * (q[:, 1] < -0.2))
        A_ = mix(A_, BELLY, hd * smoothstep(-0.52, -0.6, q[:, 2] + 0.18 * x) * smoothstep(0.02, -0.1, q[:, 1])); A_ = mix(A_, BELLYD, hd * 0.55 * smoothstep(-0.68, -0.86, q[:, 2]) * smoothstep(0.3, 0.1, q[:, 1]))
        body = 1 - hd; arm = smoothstep(0.052, 0.06, np.abs(t[:, 0])) * (t[:, 2] > 0.105)
        cy = np.interp(t[:, 2], [z for z, *_ in S.TORSO], [y for _, y, *_ in S.TORSO]); front = smoothstep(0.052, 0.045, np.abs(t[:, 0]) + 0.004 * np.sin(t[:, 2] * 260)) * smoothstep(-0.03, -0.045, t[:, 1] - cy)
        A_ = mix(A_, BELLY, body * front * (1 - arm) * smoothstep(0.022, 0.028, t[:, 2])); A_ = mix(A_, BELLYD, body * front * (1 - arm) * 0.5 * smoothstep(0.06, 0.035, t[:, 2]))
        A_ = mix(A_, COATD, body * (1 - front) * 0.45 * smoothstep(0.06, 0.025, t[:, 2]) * smoothstep(0.018, 0.026, t[:, 2])); return A_
    build(k, skin, voxel=Young.VOXEL, smooth=4, band=0.0045, wband=0.025)
    W_, K_ = srgb("#FFFFFF"), srgb(INK)
    def look(u, v):
        r = np.hypot(u, v * 0.98); c = np.tile(srgb("#FBF5E8"), (len(u), 1)); e = np.hypot((u + 0.05) / 0.9, (v - 0.0) / 0.93); c[e < 1] = K_; i = e < 0.86; c[i] = mix(np.tile(srgb(IRISD), (len(u), 1)), IRIS, smoothstep(0.35, -0.7, v))[i]; c[np.hypot(u + 0.05, v - 0.06) < 0.5] = K_
        c[np.hypot((u + 0.28) / 0.25, (v - 0.42) / 0.25) < 1] = W_; c[np.hypot((u + 0.34) / 0.11, (v + 0.1) / 0.12) < 1] = W_; c[r > 0.985] = K_; return c
    b.eyes((0.55, -0.8, 0.2), (0.56, -0.83, 0.02), (0.265, 0.33), look)
    k.export(out)


if __name__ == "__main__":
    veverel(*args())
