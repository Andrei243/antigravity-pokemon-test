# Frostruma (No. 5555 of our own, grown from Galarian Darmanitan) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/frostruma.py -- <the export's Frostruma.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/5555-Frostruma.jpg) and its three views: Darmanitan's snowball grown
# into a boulder of packed snow and ice that a great white ape carries over its head in both arms; a fire burns in it, up
# through a break in its top and red in every crack; the same fire stands for its brows over yellow eyes in a dark grey
# face with an underjaw and two teeth; its fur hangs in icicles from the elbows, the chin and the belly; dark grey hands
# and broad bare feet under a fall of fur. The boulder and the arms that hold it go with the body, or the clips would part
# them. Places are read off the sheet's side view: S(X, Y, x).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, facets, spread, srgb, inside, smoothstep, unit, spline, outward, on_ell, args, sibling

g = sibling("glacirune"); ramp = g.ramp
Fur = sibling("dambarel").Fur
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum"); cast_on, eyes5 = ph.cast_on, ph.eyes5
fire = sibling("simiscorch").fire
rock = sibling("klawlossus").rock
ease = sibling("aurelias").ease
du = sibling("darumandala")
tier = sibling("huggrizzle").tier

FUR, FURLT, FURDK = "#B6D0DC", "#C6DBE5", "#86A9BC"
SNOW, SNOWLT, SNOWDK = "#A9C8DA", "#D2E3EC", "#6E94AC"
ICE = ("#9CCBE0", "#C8E6F0", "#6FA6C4")
SKIN, SKINLT, NAIL, INK = "#46525F", "#5E6D7C", "#8C9BA8", "#12161C"
TONES = ("#9DBCCC", FUR, FURLT)
ICICLE, TOOTH = "#B4DDEC", "#EEF2F0"
HOT, FIRE, RED = "#FFD65C", "#F8872A", "#D8401E"
du.SKIN, du.NAIL = SKIN, NAIL

Q = 0.00179
S = lambda X, Y, x=0.0: np.array([x, (700 - X) * Q, (730 - Y) * Q])
H, HR = S(792, 388), np.array([0.112, 0.104, 0.118])
BC, BR = np.array([0.0, 0.02, 0.878]), np.array([0.252, 0.238, 0.232])
CAM = (0.5, -0.85, 0.2)
NAPE, BIG = H + (0, 0.09, -0.04), 1.13                                        # the head is grown from its nape
big = lambda p: NAPE + (np.asarray(p, float) - NAPE) * BIG
SEEN = unit(math.sin(math.radians(27)), -math.cos(math.radians(27)), 0)      # the way the drawing looks at it


def add_body(b):
    b.add("belly", ell(S(702, 556), (0.208, 0.176, 0.192)), FUR, "body")
    b.add("ribs", ell(S(692, 460), (0.182, 0.142, 0.16)), FUR, "body")
    b.add("back", ell(S(676, 415), (0.19, 0.11, 0.115)), FUR, "body")
    b.add("breast", ell(S(748, 440, 0.082), (0.108, 0.075, 0.075), rot=(0, 14, 0)), FUR, "body", mirror=True)
    b.add("rump", ell(S(655, 575), (0.165, 0.105, 0.12)), FUR, "body")
    # bent legs set wide, the fur swelling again at the ankle
    b.add("thigh", ell(S(712, 598, 0.142), (0.105, 0.13, 0.125), rot=(18, 0, 0)), FUR, "hind{s}", mirror=True)
    b.add("shin", tube([S(728, 612, 0.165), S(709, 645, 0.184), S(700, 668, 0.194)], [0.098, 0.084, 0.082]), FUR, "hind{s}", mirror=True)
    b.add("bell", ell(S(694, 690, 0.198), (0.1, 0.108, 0.05)), FUR, "hind{s}", mirror=True)
    b.add("foot", ell(S(716, 716, 0.208), (0.078, 0.122, 0.03)), SKIN, "hind{s}", mirror=True)
    # the pale of the coat and its shade
    b.paint(lambda P: 0.75 * smoothstep(0.27, 0.12, P[:, 2]) * (P[:, 2] > 0.06), FURDK, on=["belly", "rump", "thigh"])
    b.paint(lambda P: 0.7 * inside(np.hypot(P[:, 0] / 0.13, (P[:, 2] - 0.35) / 0.12) - 1, 0.5) * (P[:, 1] < -0.06), FURLT, on=["belly", "ribs"])
    b.paint(lambda P: 0.85 * inside(np.abs(P[:, 2] - (0.452 - 0.02 * np.cos(P[:, 0] * 30))) - 0.011, 0.012) * (P[:, 1] < -0.09) * inside(np.abs(P[:, 0]) - 0.15, 0.03), FURDK, on=["ribs", "belly", "breast"])


def add_feet(b):
    for i, (x, r) in enumerate(((-0.052, 0.031), (-0.004, 0.0255), (0.036, 0.0235), (0.068, 0.02))):
        d = unit(0.12 + x * 2.2, -1, 0); p = np.array([0.208 + x, -0.118 + 0.022 * i, 0.027])
        b.add(f"toe{i}", outward(tube([p - d * 0.03, p + d * 0.018, p + d * 0.042 - (0, 0, 0.004)], [r, r, r * 0.9], seg=10, per=3)), SKIN, "hind{s}", fuse=False, mirror=True, surface="skin")
        V, F = ell((0, 0, 0), (r * 0.62, r * 0.8, r * 0.3), sub=2); b.add(f"nail{i}", (V + p + d * 0.052 + (0, 0, r * 0.62), F), NAIL, "hind{s}", fuse=False, mirror=True, surface="shell")


def add_head(b):
    b.add("neck", ell(S(740, 415), (0.13, 0.1, 0.1)), FUR, "head")
    b.add("head", ell(H, HR), FUR, "head")
    b.add("cheek", ell(H + (0.052, -0.035, -0.055), (0.066, 0.07, 0.072)), FUR, "head", mirror=True)
    b.add("beard", ell(H + (0, -0.055, -0.108), (0.078, 0.056, 0.056)), FUR, "head")
    b.add("browridge", ell(H + (0.036, -0.084, 0.012), (0.044, 0.026, 0.026)), SKIN, "head", mirror=True)
    b.add("muzzle", ell(H + (0, -0.1, -0.03), (0.06, 0.05, 0.043)), SKIN, "head")
    b.add("nose", ell(H + (0, -0.14, -0.012), (0.034, 0.018, 0.02)), SKIN, "head")
    b.add("jaw", ell(H + (0, -0.105, -0.07), (0.074, 0.05, 0.021)), SKINLT, "head")
    b.add("ear", ell(H + (0.114, 0.012, 0.012), (0.017, 0.026, 0.034), sub=3), SKIN, "head", fuse=False, mirror=True, surface="skin")
    q = lambda P: NAPE + (P - NAPE) / BIG - H
    b.paint(lambda P: inside(np.hypot(q(P)[:, 0] / 0.09, (q(P)[:, 2] - 0.006) / 0.036) - 1, 0.1) * (q(P)[:, 1] < -0.05), SKIN, on=["head", "browridge", "cheek", "muzzle"])
    b.paint(lambda P: inside(np.hypot(q(P)[:, 0] / 0.064, (q(P)[:, 2] + 0.03) / 0.04) - 1, 0.1) * (q(P)[:, 1] < -0.06), SKIN, on=["head", "cheek", "muzzle"])


def add_face(b):
    """The mouth's down-turned line, the two teeth of the underjaw, the nostrils."""
    tree = b.skin(0.0098, 3); at = cast_on(tree, (0, -1, 0), o=H)
    U = np.linspace(-0.072, 0.072, 21); P = at(U, -0.053 - 0.022 * np.abs(U / 0.072) ** 2.2, np.full(21, 0.001))
    b.add("mouth", outward(tube(P, [0.003] + [0.0068] * 19 + [0.003], seg=6, per=1)), INK, "head", fuse=False)
    for s in (1, -1):
        for j, (x, L, r) in enumerate(((0.05, 0.03, 0.0098), (0.026, 0.015, 0.0068))):
            p = at([x * s], [-0.06 - 0.008 * (j == 0)], [0.004])[0]
            b.add(f"tooth{j}{'RL'[s < 0]}", outward(tube([p - (0, 0, 0.006), p + (0.003 * s, -0.004, L * 0.45), p + (0.002 * s, 0, L)], [r, r * 0.8, 0.001], seg=8, per=3)), TOOTH, "head", fuse=False, surface="shell")
        b.k.decal(big(H + (0.0155 * s, -0.15, -0.012)), unit(0.25 * s, -1, -0.1), (0.0115, 0.0095), INK, eps=0.0025, rings=6, segs=28)
        V, F = ell((0, 0, 0), (0.006, 0.014, 0.02), sub=2); b.add(f"earhole{'RL'[s < 0]}", (V + H + ((0.127) * s, 0.006, 0.012), F), "#2A323A", "head", fuse=False, surface="skin")


ARM = [(0.15, 0.0, 0.545), (0.265, 0.0, 0.515), (0.345, -0.004, 0.545), (0.344, -0.004, 0.66), (0.318, -0.004, 0.75), (0.296, -0.004, 0.83)]
ARMR = [0.105, 0.096, 0.096, 0.098, 0.084, 0.06]


def add_arms(b):
    """Thick arms bent up at the elbow, the hands flat against the boulder; the fur of the forearm hangs toward the elbow."""
    b.add("arm", tube(ARM, ARMR, seg=22), FUR, "leg{s}", mirror=True)
    b.paint(lambda P: 0.7 * smoothstep(0.52, 0.42, P[:, 2]), FURDK)
    L = spline(ARM, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); tt = np.linspace(0, 1, 80); X = np.array([np.cross(t, (0, 1.0, 0)) for t in T]); X /= np.linalg.norm(X, axis=1, keepdims=True)

    def sleeve(t0, t1, r0, r1):
        def at(u, v):
            u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); t = t0 + (t1 - t0) * v; a = 2 * math.pi * u; f = lambda M: np.stack([np.interp(t, tt, M[:, c]) for c in range(3)], -1)
            rr = np.interp(t, np.linspace(0, 1, len(ARMR)), ARMR) + r0 + (r1 - r0) * v; return f(L) + (f(X) * np.cos(a)[..., None] + np.array([0, 1.0, 0]) * np.sin(a)[..., None]) * rr[..., None]
        return at

    def elbow(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a = 2 * math.pi * u; w = np.sin(np.clip(0.35 + v, 0, 1) * math.pi / 2); return np.stack([0.325 + 0.112 * w * np.cos(a), -0.002 + 0.106 * w * np.sin(a), 0.6 - 0.19 * v], -1)
    zero, one = (lambda u: np.zeros_like(u)), (lambda u: np.ones_like(u))
    tier(b, "elbow", elbow, 8, zero, one, "leg{s}", TONES, closed=True, seed=3, deep=0.42, rise=0.012, mirror=True, tilt=-1, bump=0.009)
    tier(b, "fore", sleeve(0.86, 0.5, 0.004, 0.012), 8, zero, one, "leg{s}", TONES, closed=True, seed=5, deep=0.42, rise=0.014, mirror=True, bump=0.009)
    tier(b, "wrist", sleeve(1.0, 0.7, 0.006, 0.014), 9, zero, one, "leg{s}", TONES, closed=True, seed=8, deep=0.42, rise=0.014, mirror=True, bump=0.009)
    for i, (x, y, ln, r) in enumerate(((0.37, -0.03, 0.12, 0.016), (0.315, -0.055, 0.095, 0.014), (0.255, -0.02, 0.085, 0.013), (0.345, 0.045, 0.1, 0.014))):
        b.add(f"icicle{i}", outward(lick([(x, y, 0.455), (x, y, 0.43 - ln * 0.35), (x + 0.004, y, 0.43 - ln)], [r, r * 0.72, 0.0012], (1, 0, 0), 1.0)), ICICLE, "leg{s}", fuse=False, mirror=True, surface="shell")
    for s in (1, -1):
        n = unit(s, -0.05, 0.12); du.hand(b, f"hand{'RL'[s < 0]}", (0.292 * s, -0.008, 0.872), unit(-0.22 * s, 0.0, 1), n, "leg" + "LR"[s > 0], r=0.074, thumb=-s)


def add_coat(b):
    """Falls of fur that lie on the coat: a mantle over the back, the belly's lower edge, a fall over each foot, the beard."""
    tree = b.skin(0.0098, 3); f = Fur(b, tree); A = [(0, FUR), (0.55, FUR), (1, FURLT)]; B = [(0, FUR), (0.5, "#C4DAE4"), (1, "#DCEAF0")]; n = [0]
    zero, one = (lambda u: np.zeros_like(u)), (lambda u: np.ones_like(u))

    def lay(p, d, L, w, bone, st=None, flick=0.018, thick=0.09, both=True):
        for s in ((1, -1) if both else (1,)):
            f.tuft("fur", np.array(p) * (s, 1, 1), np.array(d, float) * (s, 1, 1), L, w, st or (A, B)[n[0] % 2], bone.format(s="LR"[s > 0]), flick=flick, thick=thick, stem=0.6, sink=0.004, bend=0.25 * s * math.sin(n[0] * 1.9)); n[0] += 1

    def coat_at(a0, a1, z0, z1, y0=0.02, lift=0.004):
        def at(u, v):
            u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a = np.radians(a0 + (a1 - a0) * u); z = z0 + (z1 - z0) * v; P = np.zeros(u.shape + (3,))
            for i in np.ndindex(u.shape):
                d = np.array([math.sin(a[i]), -math.cos(a[i]), 0]); h = tree.ray_cast(Vector(np.array([0, y0, z[i]]) + d * 0.6), Vector(-d)); P[i] = (np.array(h[0]) if h[0] is not None else np.array([0, y0, z[i]]) + d * 0.15) + d * lift
            return P
        return at
    def ring(c, r, z0, z1, a0=0.0, a1=360.0):
        def at(u, v):
            u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a = np.radians(a0 + (a1 - a0) * u); w = np.sin(np.clip(0.45 + 0.55 * v, 0, 1) * math.pi / 2); return np.stack([c[0] + r[0] * w * np.sin(a), c[1] - r[1] * w * np.cos(a), z0 + (z1 - z0) * v], -1)
        return at
    tier(b, "mantle", coat_at(105, 255, 0.6, 0.43), 9, zero, lambda u: 0.78 + 0.22 * np.sin(np.pi * u), "body", TONES, seed=2, tilt=-1, deep=0.45, rise=0.012, bump=0.008)
    tier(b, "saddle", coat_at(112, 248, 0.47, 0.31), 8, zero, lambda u: 0.75 + 0.25 * np.sin(np.pi * u), "body", TONES, seed=6, tilt=-1, deep=0.5, rise=0.01, bump=0.008)
    tier(b, "apron", ring((0, -0.005), (0.185, 0.16), 0.28, 0.12, -80, 80), 8, zero, lambda u: 0.62 + 0.38 * np.sin(np.pi * u), "body", ("#8FB0C2", "#A9C6D4", FURLT), seed=4, tilt=-1, deep=0.5, rise=0.006, bump=0.008)
    tier(b, "ankle", ring((0.194, 0.0), (0.116, 0.128), 0.165, 0.035), 10, zero, one, "hind{s}", TONES, closed=True, seed=9, tilt=-1, deep=0.4, rise=0.012, mirror=True, bump=0.009)
    c = H + (0, -0.018, 0); tier(b, "beard", ring((c[0], c[1]), (0.118, 0.122), H[2] - 0.045, H[2] - 0.195, -100, 100), 9, lambda u: 0.3 - 0.3 * np.abs(2 * u - 1) ** 2, lambda u: 0.55 + 0.45 * np.sin(np.pi * u), "head", TONES, seed=1, tilt=-1, deep=0.42, rise=0.004, bump=0.008)
    for p, d, L, w in (((0.045, -0.02, 0.112), (0.35, 0.5, 0.7), 0.09, 0.046), ((0.0, -0.06, 0.1), (0.0, 0.4, 1), 0.1, 0.05), ((0.09, 0.0, 0.07), (0.8, 0.7, 0.2), 0.08, 0.044), ((0.1, 0.0, -0.01), (0.5, 0.6, -0.8), 0.09, 0.05)):
        lay(H + np.array(p), d, L, w, "head", both=p[0] > 0, flick=0.014)
    lay(S(596, 548), (0, 1, 0.1), 0.08, 0.075, "body", both=False, thick=0.45, flick=0.06)      # the stub of a tail
    c = H + (0, -0.092, -0.165)
    b.add("chinice", outward(lick([c, c + (0, -0.002, -0.05), c + (0, 0.002, -0.095)], [0.0175, 0.0115, 0.0012], (1, 0, 0), 1.0)), ICICLE, "head", fuse=False, surface="shell")
    for i, (x, L) in enumerate(((-0.075, 0.07), (-0.02, 0.105), (0.035, 0.075), (0.085, 0.06))):
        c = np.array([x, -0.075, 0.175 + abs(x) * 0.15]); b.add(f"bellyice{i}", outward(lick([c, c - (0, 0, L * 0.45), c - (0, 0, L)], [0.0165, 0.0115, 0.0012], (1, 0, 0), 1.0)), ICICLE, "body", fuse=False, surface="shell")


# ---- the boulder and its fire -------------------------------------------------------------------------------------------------
def lumps(V):
    """Clods of packed snow, unlike in size: how far a place stands out, and how near it is to a cleft."""
    rs = np.random.RandomState(12); D = spread(64) + rs.normal(size=(64, 3)) * 0.16; D /= np.linalg.norm(D, axis=1, keepdims=True); w = rs.uniform(0.0, 0.16, 64)
    d = np.sort(np.linalg.norm(V[:, None] - D[None], axis=2) - w, axis=1); fine = np.sin(V[:, 0] * 15 + 2 * np.sin(V[:, 2] * 7)) * np.sin(V[:, 1] * 14 + V[:, 2] * 11)
    return 1 - smoothstep(0.0, 0.42, d[:, 0]) + 0.12 * fine, smoothstep(0.0, 0.1, d[:, 1] - d[:, 0])


def add_ball(b):
    V, F = ell((0, 0, 0), (1, 1, 1), sub=5); n, cleft = lumps(V)
    V = facets(26, 0.6, 7, depth=(0.9, 0.99))(V); W = V * (0.985 + 0.062 * n)[:, None] * BR + BC
    N = np.zeros_like(W); A = np.array(F); c = np.cross(W[A[:, 1]] - W[A[:, 0]], W[A[:, 2]] - W[A[:, 0]])
    for i in range(3):
        np.add.at(N, A[:, i], c)
    N /= np.linalg.norm(N, axis=1, keepdims=True); t = np.clip(0.42 + 0.36 * N[:, 2] + 0.16 * (N @ np.array(CAM)) + 0.1 * (n - 0.5) - 0.2 * (1 - cleft), 0, 1)
    b.add("boulder", (W, F), None, "body", tint=ramp(t, [(0, SNOWDK), (0.42, SNOW), (0.8, SNOWLT), (1, "#DCE8EF")]), fuse=False, surface="shell")
    tree = BVHTree.FromPolygons(W.tolist(), F); q = 0.00127 / 1.0
    front = cast_on(tree, SEEN, o=BC); px = lambda P: [((x - 535) * q, (245 - y) * q) for x, y in P]
    back = cast_on(tree, -SEEN, o=BC); side = cast_on(tree, (0.93, 0.36, 0), o=BC)

    def crack(name, at, O, heart=0.58):
        O = [np.array(p) for p in O]; m = np.mean(O, 0)
        for j, (k_, c, l) in enumerate(((1.12, "#5E3A44", 0.001), (1.0, RED, 0.003), (0.84, FIRE, 0.005), (heart * 0.8, HOT, 0.007))):
            b.add(f"{name}{j}", cutout(at, [m + (p - m) * k_ for p in O], l, 0.008, 0.03), c, "body", fuse=False, glow=c if j else None)
    crack("crackA", front, px([(384, 330), (420, 356), (440, 350), (446, 382), (486, 416), (440, 408), (424, 388), (404, 384)]))
    crack("crackB", front, px([(402, 186), (416, 152), (448, 134), (444, 166), (424, 196)]))
    crack("crackC", front, px([(658, 212), (678, 232), (676, 274), (660, 250)]))
    crack("crackD", front, px([(640, 402), (668, 380), (704, 380), (686, 404), (660, 416)]))
    crack("crackE", front, px([(540, 250), (566, 214), (596, 200), (606, 168), (622, 200), (600, 228), (572, 238)]))
    crack("crackF", back, [(-0.17, -0.02), (-0.13, -0.05), (-0.07, -0.06), (0.0, -0.13), (0.06, -0.15), (0.0, -0.155), (-0.05, -0.12), (-0.08, -0.15), (-0.09, -0.1), (-0.13, -0.08)])
    crack("crackG", back, [(0.17, 0.06), (0.145, 0.03), (0.15, -0.02), (0.13, -0.05), (0.165, -0.03), (0.178, 0.02)])
    crack("crackI", side, [(0.0, -0.05), (0.04, -0.09), (0.03, -0.15), (-0.01, -0.12), (-0.03, -0.09)])
    for i, (d, r) in enumerate((((-0.45, -0.88, 0.05), 0.036), ((0.35, 0.9, -0.05), 0.042), ((-0.55, 0.8, 0.35), 0.034), ((0.62, -0.72, -0.12), 0.032))):
        p, n_ = on_ell(BC, BR, d); rock(b, f"ice{i}", p - n_ * r * 0.35, (r, r, r * 1.05), ICE, "body", 3 + i, n=16)
    # the break in its top: broken snow standing round the fire
    o, n_ = on_ell(BC, BR, (0.4, -0.6, 0.7)); x = unit(*np.cross(n_, (0, 1.0, 0.2))); y = np.cross(n_, x)
    at = cast_on(tree, n_, o=o); O = [(0.105 * math.cos(a) * w, 0.105 * math.sin(a) * w) for a, w in zip(np.linspace(0, 2 * math.pi, 13)[:-1], (1, 0.75, 1.1, 0.7, 1, 0.8, 1.1, 0.72, 1.05, 0.7, 1.1, 0.8))]
    b.add("pit", cutout(at, O, 0.005, 0.01, 0.03), "#F98C2C", "body", fuse=False, glow="#F98C2C")
    for i, (a, L, r) in enumerate(((-150, 0.075, 0.042), (-105, 0.06, 0.038), (-62, 0.085, 0.045), (-20, 0.06, 0.036), (28, 0.05, 0.034), (150, 0.06, 0.036), (195, 0.07, 0.04))):
        q_ = math.radians(a); e = np.array([math.cos(q_), 0, math.sin(q_)]); w = x * math.cos(q_) + y * math.sin(q_); p = o + w * 0.108 - n_ * 0.012
        rs = np.random.RandomState(40 + i); u = unit(*(n_ * 0.55 + np.array([0, 0, 0.75]) + w * 0.25)); s1 = unit(*np.cross(u, w)); s2 = np.cross(s1, u); P = []
        for f_, k_ in ((-0.3, 1.0), (0.25, 0.92), (0.7, 0.5), (1.0, 0.1)):
            P += [p + u * L * f_ + (s1 * math.cos(h) + s2 * math.sin(h) * 0.7) * r * k_ * rs.uniform(0.8, 1.15) for h in np.linspace(0, 2 * math.pi, 6)[:-1]]
        sibling_tone(b, f"shard{i}", hull(P, merge=9.0))
    # the fire itself
    U = np.array([0, 0, 1.0]); R = unit(0.86, 0.5, 0); o = o - U * 0.045 + unit(*(n_ * (1, 1, 0))) * 0.022
    for i, (r0, h0, r1, h1, w, lean) in enumerate(((0.0, 0.0, 0.03, 0.225, 0.064, 0.03), (-0.06, 0.0, -0.085, 0.145, 0.047, -0.02), (0.065, 0.0, 0.095, 0.155, 0.048, 0.022), (-0.025, -0.01, -0.03, 0.18, 0.046, -0.02), (0.035, -0.015, 0.06, 0.11, 0.038, 0.015))):
        p, e = o + R * r0 + U * h0, o + R * r1 + U * h1; m = np.array(CAM) * 0.006 * (i % 3)
        fire(b, f"fire{i}", [p + m, p * 0.67 + e * 0.33 + R * lean * 1.1 + m, p * 0.34 + e * 0.66 - R * lean * 0.8 + m, e + R * lean * 0.4 + m], [w * 0.7, w, w * 0.56, 0.002], "body", face=CAM, flat=0.5, hot=0.0)


def sibling_tone(b, name, shape):
    V, F = shape; C = np.zeros((len(V), 3))
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n /= np.linalg.norm(n) + 1e-9; C[f] = ramp([np.clip(0.45 + 0.4 * n[2] + 0.25 * (n @ np.array(CAM)), 0, 1)], [(0, SNOWDK), (0.5, SNOW), (1, "#DCE8EF")])[0]
    b.add(name, shape, None, "body", tint=C, fuse=False, surface="shell")


def add_brows(b):
    """The brows are flames: each lies along the top of an eye and licks up and out."""
    for s in (1, -1):
        t = "RL"[s < 0]; at = lambda x, y, z: H + np.array([x * s, y, z]); f = unit(0.5 * s, -0.85, 0.1)
        fire(b, f"brow{t}", [at(0.012, -0.124, 0.008), at(0.042, -0.123, 0.034), at(0.076, -0.1, 0.05), at(0.1, -0.072, 0.09), at(0.102, -0.05, 0.135)], [0.012, 0.022, 0.024, 0.015, 0.001], "head", face=f, flat=0.55, hot=-0.1)
        fire(b, f"browb{t}", [at(0.05, -0.12, 0.04), at(0.058, -0.112, 0.07), at(0.06, -0.095, 0.11)], [0.017, 0.013, 0.001], "head", face=f, flat=0.55, hot=-0.2)
        fire(b, f"browc{t}", [at(0.082, -0.095, 0.05), at(0.106, -0.075, 0.062), at(0.13, -0.05, 0.1)], [0.016, 0.0125, 0.001], "head", face=f, flat=0.55, hot=-0.2)


EYE = [(-1.0, -0.42), (-0.5, 0.02), (0.1, 0.42), (0.65, 0.72), (1.0, 0.7), (0.95, 0.05), (0.55, -0.55), (0.0, -0.78), (-0.6, -0.72)]


def look(u, v):
    r = np.hypot(u / 0.9, (v + 0.04) / 0.85); C = ramp(np.clip(r, 0, 1), [(0, "#FFE680"), (0.5, "#FFC23A"), (1, "#F08A1E")])
    return C


class Pupil(g.Bird):
    """Lays a dark pupil over each glass of the eyes, a piece of its own so that its edge is clean."""
    def add(self, name, shape, colour, bone, **kw):
        super().add(name, shape, colour, bone, **kw)
        if name.startswith("glass"):
            p, n = self.eye[name[5:]]; V = shape[0]; q = V[((V - p) ** 2).sum(1).argmin()] + n * 0.0062; x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
            self.k.add("pupil" + name[5:], hull([q + (x * math.cos(t) * 0.0105 + y * math.sin(t) * 0.0125) * r + n * h for r, h in ((1, 0), (0.6, 0.0035)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], merge=0), "#3A1408", bone, fuse=False)


def frostruma(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    add_body(b); add_head(b); add_face(b); add_coat(b); add_feet(b); add_ball(b); add_brows(b); b.grow(NAPE, BIG)
    ob = b.build(voxel=0.0112, smooth=3, band=0.005, wband=0.035); ease(ob, {"head": 0.7})
    n = unit(0.42, -0.9, 0.0); p = big(H + np.array([0.0455, -0.11, -0.003])); e = Pupil(k); e.eye = {t: (p * (s, 1, 1), n * (s, 1, 1)) for s, t in ((1, "R"), (-1, "L"))}
    eyes5(e, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.039, 0.033), EYE, look, SKIN, "#F0A030", rim=INK, rimwide=1.2, glass=look, glow=(0.46, 0.25, 0.03), cut=(0.12, 0.45), shut=1.0, gfine=0.28, lw=0.18)
    for o in bpy.data.objects:
        if o.name.startswith("eyes."):
            ease(o, {"head": 0.7})
    add_arms(b); ob = b.build(voxel=0.0135, smooth=3, name="arms"); ease(ob, {"leg": 0.1})
    k.export(out)


if __name__ == "__main__":
    frostruma(*args())
