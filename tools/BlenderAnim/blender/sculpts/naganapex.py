# Naganapex (No. 2804 of our own, grown from Naganadel) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/naganapex.py -- <the export's Naganapex.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2804-Naganapex.jpg) and its three views: Naganadel's round abdomen drawn
# out into a serpent: a dragon hanging in the air in one great S, dark violet scales lapped down its back, plates of magenta
# down its throat and belly, pale spurs along its sides; at its tail's end a lance of white light in a barbed magenta
# socket; two pairs of ribbed wings, the great ones raised and the small ones drooping under them; two thin clawed arms;
# and on a narrow head with burning white eyes the crown of five stingers that Naganadel's crest has become.
# The S stands in a plane turned toward +X, broad to both of the game's cameras. The skeleton has no bone below the
# breast: the tail and its lance are the body's.
# For others: Serpent (a line with its belly told, places on its skin), lap (pointed scales down its back).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

fg = sibling("fangliscor")
Golem, ramp, vane, membrane, fang, steady = fg.Golem, fg.ramp, fg.vane, fg.membrane, fg.fang, fg.steady
cutout = sibling("totemsight").cutout
build_worn = sibling("scimitail").build_worn
tone = sibling("guillotyne").tone
ease = sibling("aurelias").ease
so, states = sibling("somnarna"), sibling("raitenko").states

BACK, BACKLT, BACKDK, CORE = "#3A1D4C", "#5A3068", "#24112F", "#2C1539"
SCALE = ("#42225A", "#6C4086", "#241130")
BELLY, BELLYLT, BELLYDK = "#7F2F60", "#9C4176", "#431A38"
WING, WINGLT, WINGDK, SPAR = "#5F3870", "#7A4C8A", "#402654", "#351A47"
HORN = [(0, "#4C2658"), (0.22, "#6F437B"), (0.6, "#8A5C95"), (1, "#B892BE")]
SPUR, CLAW, TUSK = "#94709E", "#9A7AA4", "#C9AECB"
FACE, FACELT, FACEDK, INK = "#56245E", "#6E3674", "#32143E", "#170A1E"
PLATE = ("#743A7C", "#57255F", "#2E1239")
WHITE, VIOLET, PINK = "#FFFFFF", "#8F56A0", "#E8B8EC"
CAM = unit(0.52, -0.85, 0.17)

# ==== the frame: the drawing's own pixels =====================================================================================
PX = 0.0009
E1, E2 = np.array([0.853, 0.522, 0.0]), np.array([0.522, -0.853, 0.0])          # along the picture, and toward whoever looks
O_ = np.array([0.0, -0.08, 0.535])                                               # the breast, at pixel (490, 395)


def at_px(x, y, d=0.0, squash=0.875):
    dz = (395 - y) * PX
    return O_ + E1 * (x - 490) * PX + E2 * d + np.array([0, 0, dz * (squash if dz < 0 else 1.0)])


HC = np.array([0.0, -0.208, 0.722]); TIP = math.radians(24); BIG = 1.42
TURN = np.array([[1, 0, 0], [0, math.cos(TIP), -math.sin(TIP)], [0, math.sin(TIP), math.cos(TIP)]])


def h(x, y, z):
    return HC + TURN @ (np.array([x, y, z], float) * BIG)


def hd(x, y, z):
    return TURN @ unit(x, y, z)


LINE = [(0, -0.165, 0.726), (0, -0.108, 0.75), (0, -0.05, 0.722), (0, -0.034, 0.652), (0, -0.058, 0.585), (0, -0.074, 0.522),
        at_px(515, 470, 0.005), at_px(518, 560, 0.0), at_px(487, 655, 0.0), at_px(530, 742, -0.004), at_px(625, 742, -0.02), at_px(730, 708, -0.034),
        at_px(815, 745, -0.03), at_px(836, 832, -0.012), at_px(770, 905, 0.012), at_px(660, 912, 0.03), at_px(545, 880, 0.045), at_px(440, 820, 0.055),
        at_px(372, 765, 0.06), at_px(322, 735, 0.062)]
RADII = [0.039, 0.042, 0.043, 0.0455, 0.056, 0.064, 0.05, 0.049, 0.057, 0.056, 0.052, 0.051, 0.0505, 0.048, 0.0445, 0.04, 0.035, 0.0295, 0.0255, 0.0245]
F_, D_, L_, B_ = np.array([0, -1.0, 0]), np.array([0, 0, -1.0]), -E1, -E2
BEL = [(0, 0, -1), (0, -0.4, -1), (0, -1, -0.4), (0, -1, 0), (0, -1, 0), (0, -1, 0), F_ * 0.7 + L_ * 0.6, L_ + E2 * 0.35, L_ * 0.8 + E2 * 0.8, D_ + E2 * 0.75 + L_ * 0.3, D_ + E2 * 0.6, D_ + E2 * 0.35,
       D_ * 0.6 + L_ + E2 * 0.35, L_ + E2 * 0.1, L_ * 0.4 + B_ + D_ * 0.2, B_ + D_ * 0.7, D_ + E2 * 0.1, D_ + E2 * 0.35, D_ + E2 * 0.4, D_ + E2 * 0.4]


# ==== what others may take ====================================================================================================
class Serpent:
    """A bending round body: its line, its radii and the way its belly looks at each of its points; places on its skin are
    degrees round from the belly (or, off the back, from the spine) and metres along it."""

    def __init__(self, line, radii, belly, n=420):
        m = len(line); self.P = spline(line, n=n); d = np.linalg.norm(np.diff(self.P, axis=0), axis=1)
        self.cum = np.concatenate([[0], np.cumsum(d)]); self.long = self.cum[-1]
        Q = np.array(line, float); q = spline(line, per=40); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        self.knots = c[::40]                                                        # how far along each given point lies
        self.r = np.interp(self.cum, self.knots, radii)
        T = np.gradient(self.P, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True)
        W = np.stack([np.interp(self.cum, self.knots, np.array([unit(*b) for b in belly])[:, i]) for i in range(3)], 1)
        W = np.stack([np.convolve(np.pad(W[:, i], 15, mode="edge"), np.ones(31) / 31, mode="valid") for i in range(3)], 1)
        W -= self.T * (W * self.T).sum(1, keepdims=True); self.B = W / np.linalg.norm(W, axis=1, keepdims=True); self.S = np.cross(self.T, self.B)

    def of(self, A, s):
        return np.stack([np.interp(s, self.cum, A[:, i]) for i in range(3)], -1)

    def at(self, deg, s, lift=0.0, back=False):
        """deg round from the belly (from the spine with back)."""
        deg, s, lift = np.broadcast_arrays(np.asarray(deg, float), np.asarray(s, float), np.asarray(lift, float))
        a = np.radians(deg) + (math.pi if back else 0); r = np.interp(s, self.cum, self.r) + lift
        return self.of(self.P, s) + (self.of(self.B, s) * np.cos(a)[..., None] + self.of(self.S, s) * np.sin(a)[..., None]) * r[..., None]

    def way(self, s):
        i = int(np.interp(s, self.cum, np.arange(len(self.cum)))); return self.T[i]

    def place(self, P):
        """For points on it: how far along, and the cosine of the angle from the belly."""
        j = np.argmin(((P[:, None] - self.P[None, ::3]) ** 2).sum(2), axis=1) * 3; d = P - self.P[j]
        return self.cum[j], (d * self.B[j]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6)


def lap(b, body, s0, s1, step, count, metal, bone, arc=116, lift=0.42, seed=3, name="scale", grow=None):
    """Pointed scales lapped down a body's back from s0 to s1, a row every step (as shares of its radius), count across,
    each row set between the last one's; lift: how far its point stands off, in its own half widths."""
    g = np.random.RandomState(seed); s, row, q = s0, 0, 0
    while s < s1:
        r = float(np.interp(s, body.cum, body.r)); L = r * step; n = count + (row % 2); w = arc * 2 / (count + 1)
        big = grow(s) if grow else 1.0
        for c in range(n):
            a = (c - (n - 1) / 2) * w; k = g.uniform(0.92, 1.1); m = r * math.radians(w) / 2; e = lift * m * big * g.uniform(0.85, 1.2); P = []
            for u, v, f in ((-0.62, -0.35, 0.02), (0.62, -0.35, 0.02), (0, -0.5, 0.05), (-1.06, 0.42, 0.24), (1.06, 0.42, 0.24), (-0.6, 1.0, 0.55), (0.6, 1.0, 0.55), (0, 1.62 + 0.25 * (big - 1), 1.0), (0, 0.5, 0.62), (0, 1.1, 0.9)):
                P.append(body.at(a + u * w / 2, s + v * L * k, 0.0035 + e * f, back=True))
            for u, v in ((-0.6, -0.3), (0.6, -0.3), (-1.0, 0.45), (1.0, 0.45), (0, 1.3)):
                P.append(body.at(a + u * w / 2, s + v * L * k, -0.006 + (e * 0.55 if v > 1 else 0), back=True))
            V, F = hull(P, 6.0); b.add(f"{name}{q}", (V, F), None, bone, tint=np.clip(tone(V, F, metal) * g.uniform(0.86, 1.12), 0, 1), fuse=False, surface="scales"); q += 1
        s += L; row += 1


# ==== the body ================================================================================================================
def add_body(b, body):
    b.add("trunk", tube(LINE, RADII, seg=20, per=8), CORE, "body")
    b.add("breast", ell((0, -0.079, 0.535), (0.066, 0.056, 0.062)), CORE, "body")
    b.add("shoulder", ell((0.05, -0.056, 0.55), (0.034, 0.036, 0.04)), BACK, "body", mirror=True)

    def under(P):
        s, c = body.place(P); return inside(0.52 - c, 0.05) * smoothstep(0.05, 0.07, s) * smoothstep(body.long - 0.02, body.long - 0.04, s)
    b.paint(under, BELLYDK, on=["trunk", "breast"])


def add_scales(b, body):
    lap(b, body, 0.045, body.long - 0.035, 0.95, 3, SCALE, "body", grow=lambda s: 1.0 + 1.5 * smoothstep(0.22, 0.08, s))
    # the belly's plates, each a shallow chevron lapping the next
    s, i = 0.075, 0; c0, c1, c2 = (srgb(x) for x in (BELLYDK, BELLY, BELLYLT))
    while s < body.long - 0.05:
        r = float(np.interp(s, body.cum, body.r)); L = r * 0.8; u = np.linspace(-1, 1, 9); wide = 57
        out = lambda a, v, l: body.at(np.degrees(np.ravel(a) / r), np.ravel(v), np.ravel(l) + 0.0045 * np.clip((np.ravel(v) - s) / L, 0, 1.4))
        w = r * math.radians(wide); top = [(w * x, s + L * (0.04 + 0.62 * (1 - abs(x)))) for x in u]; low = [(w * x * 0.98, s + L * (0.86 + 0.62 * (1 - abs(x)))) for x in u[::-1]]
        V, F = cutout(out, top + low, 0.0055 if abs(s - 0.32) > 0.05 else 0.0055, 0.008, r * 0.42)
        j = np.argmin(((V[:, None] - body.P[None, ::2]) ** 2).sum(2), axis=1) * 2; t = np.clip((body.cum[j] - s) / L, 0, 1.4)
        d = V - body.P[j]; q = np.abs((d * body.S[j]).sum(1)) / r
        C = c1[None] * (0.82 + 0.3 * smoothstep(0.2, 1.1, t))[:, None]; e = (smoothstep(0.55, 0.15, q) * 0.5)[:, None]; C = C * (1 - e) + c2[None] * e
        b.add(f"plate{i}", (V, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="scales"); s += L; i += 1
    # pale spurs where the scales meet the plates, down both sides
    g = np.random.RandomState(8); i = 0; s = 0.44
    while s < body.long - 0.07:
        r = float(np.interp(s, body.cum, body.r)); T = body.way(s)
        for sg in (1, -1):
            a = 78 * sg + g.uniform(-6, 6); p = body.at(a, s + g.uniform(-0.01, 0.01), -0.004); c = body.at(a, s, 0.02); n = unit(*(c - body.at(a, s, 0.0)))
            fang(b, f"spur{i}{'R' if sg > 0 else 'L'}", p, n * 0.72 + T * 0.75, r * g.uniform(0.62, 0.95), 0.0115 * r / 0.055 + 0.002, SPUR, "body", side=T, hook=0.22)
        s += 0.098; i += 1
    # longer thorns down the spine where the drawing breaks its outline
    for i, (s, L) in enumerate(((0.36, 0.075), (0.45, 0.08), (0.54, 0.075), (0.63, 0.06), (1.08, 0.055), (1.2, 0.06), (1.32, 0.055))):
        p = body.at(0, s, -0.006, back=True); n = unit(*(p - body.of(body.P, np.array([s]))[0])); T = body.way(s)
        fang(b, f"spine{i}", p, n * 0.7 + T * 0.75, L, 0.0165, "#4A2860", "body", side=T, hook=0.25)


def add_lance(b, body):
    """The lance: a long two-edged blade of white light, violet at its point, held in a barbed magenta socket."""
    e = body.P[-1]; T = unit(*(at_px(40, 590, 0.075) - e)); L = 0.275; face = unit(*(CAM - T * (CAM @ T))); side = np.cross(T, face)
    b.add("socket", tube([e - T * 0.045, e, e + T * 0.045, e + T * 0.07], [0.0265, 0.034, 0.0325, 0.02], seg=16), BELLY, "body")
    n = 25; t = np.linspace(0, 1, n); w = 0.0345 * np.interp(t, [0, 0.12, 0.3, 1], [0.7, 1.0, 1.0, 0.02]); P = e + T * 0.045 + np.outer(t * L, T)
    (V, F), s, u, f = vane(P, w, w, face, 0.034)
    g = (np.abs(u) < 0.62)[:, None]; C = ramp(s, [(0, WHITE), (0.45, "#FBE9FF"), (0.72, PINK), (0.9, "#B97CC8"), (1, VIOLET)]); R = ramp(s, [(0, PINK), (0.4, "#D79ADF"), (0.75, "#A868B8"), (1, VIOLET)])
    b.add("lance", (V, F), None, "body", tint=np.where(g, C, R), fuse=False, glow=(0.9, 0.75, 0.9))
    for i, (a, L_, back, r) in enumerate(((90, 0.115, 0.0, 0.0185), (-90, 0.105, 0.0, 0.0185), (0, 0.075, 0.0, 0.016), (180, 0.075, 0.0, 0.016))):
        q = math.radians(a); o = side * math.sin(q) + face * math.cos(q); p = e + T * 0.008 + o * 0.026
        fang(b, f"barb{i}", p, T + o * 0.42, L_, r, BELLYLT if i > 1 else BELLY, "body", side=-o, hook=0.2)
    for i, (a, L_) in enumerate(((60, 0.075), (-60, 0.07), (125, 0.06), (-125, 0.06))):
        q = math.radians(a); o = side * math.sin(q) + face * math.cos(q); p = e - T * 0.01 + o * 0.024
        fang(b, f"barbback{i}", p, o - T * 0.55, L_, 0.0125, "#6E3A70", "body", side=-T, hook=0.3)


# ==== the wings, in the drawing's pixels: r out from the breast, z up ===========================================================
def wing_ray(P, root, plan, big=1.0, lean=0.12, bow=0.0):
    c, s = math.cos(math.radians(plan)), math.sin(math.radians(plan)); out = []
    for x, y in P:
        r, z = (x - 555) * PX / 0.97 * big, (375 - y) * PX * big; out.append(np.array(root) + (c * r, s * r + lean * z + bow * r * r, z))
    return out


W1 = dict(root=(0.045, -0.058, 0.558), plan=18, lean=0.1, bow=0.12)
W2 = dict(root=(0.045, -0.041, 0.512), plan=27, lean=0.0, bow=0.1)
RAYS1 = [[(655, 200), (760, 140), (880, 108), (992, 100)], [(652, 215), (760, 203), (865, 230)], [(640, 250), (740, 248), (825, 290)], [(622, 295), (700, 303), (765, 355)], [(600, 325), (650, 343), (695, 388)], [(566, 352), (580, 372), (596, 392)]]
RAYS2 = [[(735, 402), (850, 455), (938, 582)], [(722, 408), (790, 465), (806, 552)], [(698, 414), (727, 468), (722, 527)], [(662, 418), (668, 462), (666, 508)], [(585, 392), (590, 425), (596, 455)]]
SPAR1, SPAR2 = [(552, 362), (608, 318), (640, 255), (657, 198)], [(552, 375), (630, 422), (690, 414), (737, 400)]


def add_wings(b):
    a, l, d = (srgb(c) for c in (WING, WINGLT, WINGDK)); fold = lambda x: (0.5 - 0.5 * np.cos(2 * np.pi * x))[:, None]
    def front(u, x):
        streak = (smoothstep(0.72, 0.95, np.sin(9 * x + 7 * u)) * inside(np.abs(u - 0.6) - 0.22, 0.12))[:, None]
        c = (d * (1 - fold(x)) + a * fold(x)) * (0.86 + 0.28 * u)[:, None]; return c * (1 - 0.5 * streak) + l * 0.5 * streak
    back = lambda u, x: (a * (1 - fold(x)) + l * fold(x)) * (0.8 + 0.2 * u)[:, None]
    for tag, bone, rays, spar, W, big, cut in (("a", "wing{s}", RAYS1, SPAR1, W1, 1.0, 0.15), ("b", "wing2{s}", RAYS2, SPAR2, W2, 1.0, 0.17)):
        R = [wing_ray(r, big=big, **W) for r in rays]
        membrane(b, "web" + tag, bone, R, front, back, cut=cut, thick=0.0085, n=8, nu=20, seed=4 + len(R), start=0.0)
        S = wing_ray(spar, big=big, **W)
        b.add("spar" + tag, tube(S, np.array([0.027, 0.021, 0.0175, 0.0165]) * (1.0 if tag == "a" else 0.92), seg=12), SPAR, bone, mirror=True)
        for i, r in enumerate(R[:-1]):
            r = spline(r, n=9); g = 0.0125 if i == 0 else 0.0088
            b.add(f"rib{tag}{i}", outward(tube(r, g * np.interp(np.linspace(0, 1, 9), [0, 0.4, 1], [1.15, 1, 0.3]), seg=8, per=2)), SPAR if i else "#432459", bone, fuse=False, mirror=True, surface="skin")
        w = S[-1]                                                                   # the claws at its wrist
        for i, (dx, dz, L, off) in enumerate(((0.15, 1.0, 0.062, 0.0), (-0.45, 0.9, 0.045, -0.03)) if tag == "a" else ((0.55, 0.75, 0.05, 0.0), (-0.1, 1.0, 0.038, -0.03))):
            q = w + (S[-2] - S[-1]) / np.linalg.norm(S[-2] - S[-1]) * -off * -1 if off else w
            fang(b, f"wclaw{tag}{i}", q, (dx, -0.25, dz), L, 0.0125, CLAW, bone, side=(-1, 0, 0), hook=0.25, mirror=True)
    # the thorns over its shoulders
    for i, (p, d_, L, r) in enumerate((((0.052, -0.066, 0.575), (0.42, 0.15, 1), 0.085, 0.017), ((0.07, -0.046, 0.56), (0.85, 0.25, 0.7), 0.066, 0.0145), ((0.03, -0.041, 0.59), (0.2, 0.55, 0.9), 0.06, 0.014))):
        fang(b, f"shoulderthorn{i}", p, d_, L, r, "#4C2A62", "body", side=(0.3, 1, 0), hook=0.2, mirror=True)


def add_arms(b):
    S, E, W = np.array([0.06, -0.086, 0.53]), np.array([0.094, -0.084, 0.462]), np.array([0.074, -0.17, 0.45])
    b.add("upper", tube([S, (S + E) / 2 + (0.006, 0, 0), E], [0.027, 0.0225, 0.0185], seg=12), BACK, "arm{s}", mirror=True)
    b.add("fore", tube([E, (E + W) / 2 + (0.002, 0.0, 0.002), W], [0.0195, 0.0205, 0.015], seg=12), BACKLT, "arm{s}", mirror=True)
    b.add("palm", ell(W + (-0.002, -0.014, -0.012), (0.0205, 0.021, 0.018)), BACK, "arm{s}", mirror=True)
    for i, (p, d, L) in enumerate(((E + (0.004, 0.006, 0.0), (0.5, 0.75, 0.1), 0.05), ((E + W) / 2 + (0.012, 0, 0.006), (0.75, 0.35, 0.55), 0.042))):
        fang(b, f"elbow{i}", p, d, L, 0.0105, SPUR, "arm{s}", side=(0, 1, 0), hook=0.2, mirror=True)
    for i, (x, y, dx, dy, L) in enumerate(((-0.018, -0.022, -0.32, -0.45, 1.0), (-0.004, -0.03, -0.05, -0.62, 1.08), (0.011, -0.026, 0.25, -0.5, 1.0), (0.017, -0.006, 0.6, -0.05, 0.85))):
        p = W + (x, y, -0.018); m = p + unit(dx, dy, -0.75) * 0.03 * L; e = m + unit(dx * 0.3, dy * 0.2, -1) * 0.018 * L
        b.add(f"finger{i}", outward(tube([p, m, e], [0.0092, 0.0084, 0.0072], seg=8, per=3)), BACKLT, "arm{s}", fuse=False, mirror=True)
        fang(b, f"claw{i}", e, (dx * 0.1, 0.12, -1), 0.036 * L, 0.0074, CLAW, "arm{s}", side=(0, 1, 0), hook=0.35, mirror=True)


# ==== the head ================================================================================================================
def add_head(b):
    B = BIG
    def E(x, y, z, r, rot=0, name=None, colour=FACE, **kw):
        V, F = ell((0, 0, 0), np.array(r) * B, rot=(math.degrees(TIP) + rot, 0, 0)); b.add(name, (V + h(x, y, z), F), colour, "head", **kw)
    T = lambda pts, r: tube([h(*p) for p in pts], np.array(r) * B, seg=14)
    E(0, 0, 0, (0.041, 0.052, 0.036), name="skull")
    b.add("snout", T([(0, -0.028, -0.004), (0, -0.066, -0.015), (0, -0.101, -0.024)], [0.031, 0.0225, 0.0128]), FACE, "head")
    b.add("jaw", T([(0, 0.004, -0.026), (0, -0.048, -0.036), (0, -0.084, -0.0385)], [0.024, 0.0165, 0.0095]), BELLY, "head")
    b.add("cheek", T([(0.03, 0.02, -0.012), (0.034, -0.012, -0.017), (0.024, -0.04, -0.018)], [0.0165, 0.0165, 0.0115]), FACELT, "head", mirror=True)
    # the brow: a hard ridge falling to the nose, over the eye
    b.add("brow", T([(0.041, 0.006, 0.0235), (0.034, -0.03, 0.0185), (0.0135, -0.062, 0.0015)], [0.0085, 0.0098, 0.007]), FACEDK, "head", mirror=True)
    b.add("ridge", T([(0, 0.01, 0.036), (0, -0.035, 0.022), (0, -0.078, -0.002)], [0.0095, 0.0095, 0.0065]), FACELT, "head")
    b.paint(lambda P: (lambda Q: inside(np.abs(Q[:, 2] + 0.0275 * B + 0.12 * (Q[:, 1] + 0.05 * B)) - 0.0032 * B, 0.003) * inside(Q[:, 1] + 0.012 * B, 0.004) * inside(-0.088 * B - Q[:, 1], 0.003))((P - HC) @ TURN), INK, on=["snout", "jaw", "cheek"])
    # plates of horn over the skull: the forehead's, drawn to a point behind, the bridge's, the jaw's, and the brow's two pale horns
    def slate(name, P, tones=PLATE, mirror=False):
        for s, q in ((1, "R"), (-1, "L"))[:2 if mirror else 1]:
            b.stone(name + q, hull([h(x * s, y, z) for x, y, z in P], merge=6), tones, "head", 3)
    slate("forehead", [(0, -0.046, 0.026), (0.017, -0.03, 0.028), (0.03, 0.0, 0.03), (0.016, 0.006, 0.04), (0, -0.018, 0.0385), (0, 0.012, 0.045), (-0.017, -0.03, 0.028), (-0.03, 0.0, 0.03), (-0.016, 0.006, 0.04), (0, 0.0, 0.01)])
    slate("bridge", [(0, -0.05, 0.0215), (0.0165, -0.052, 0.009), (0.013, -0.088, -0.009), (0, -0.1, -0.006), (0, -0.075, 0.0125), (-0.0165, -0.052, 0.009), (-0.013, -0.088, -0.009), (0, -0.06, -0.012)])
    slate("nosehorn", [(0, -0.094, -0.008), (0.009, -0.1, -0.017), (0, -0.114, -0.02), (0, -0.118, 0.006), (-0.009, -0.1, -0.017)])
    slate("jawplate", [(0.036, 0.022, -0.012), (0.041, 0.0, -0.016), (0.034, -0.022, -0.0165), (0.028, 0.012, -0.036), (0.036, 0.034, -0.026), (0.02, 0.0, -0.02)], mirror=True)
    slate("browhorn", [(0.0175, -0.058, 0.0095), (0.026, -0.05, 0.007), (0.029, -0.043, 0.021), (0.0395, -0.022, 0.0165), (0.034, -0.012, 0.03), (0.055, 0.022, 0.041), (0.024, -0.02, 0.012)], ("#8E5C98", "#6E4079", "#40204C"), mirror=True)
    # the crown of five stingers, fanned over the brow
    for i, a in enumerate((-46, -23, 0, 23, 46)):
        q = math.radians(a); L = (0.138, 0.164, 0.174, 0.164, 0.138)[i] * B; p = h(0.03 * math.sin(q), 0.008 - 0.008 * math.cos(q), 0.031 * math.cos(q))
        d = unit(math.sin(q) * 0.82, 0.46, math.cos(q) * 0.92); sd = unit(math.sin(q), -0.35, -0.1 * abs(math.sin(q)))
        P = [p + d * L * t + sd * L * 0.1 * t * t + (0, 0.12 * L * t * (1 - t), 0) for t in (-0.06, 0.16, 0.24, 0.5, 0.78, 1.0)]
        V, F = tube(P, np.array([0.0145, 0.0145, 0.0092, 0.0074, 0.0043, 0.0006]) * B, seg=7, per=3); t = np.clip((V - p) @ d / L, 0, 1)
        b.add(f"stinger{i}", outward((V, F)), None, "head", tint=ramp(t, HORN), fuse=False, surface="shell")
        b.add(f"boss{i}", tube([p - d * 0.006, p + d * 0.02], [0.0165 * B, 0.0125 * B], seg=10), FACELT, "head")
    # its cheeks' spikes, its two tusks and its teeth
    for i, (p, d, L, r) in enumerate((((0.036, 0.012, 0.012), (0.72, 0.85, 0.3), 0.078, 0.0105), ((0.041, 0.012, -0.01), (0.75, 0.85, -0.1), 0.06, 0.0095), ((0.036, 0.004, -0.028), (0.6, 0.8, -0.5), 0.045, 0.008))):
        fang(b, f"cheekspike{i}", h(*p), hd(*d), L * B, r * B, "#7E5088", "head", side=(0, 0, 1), hook=0.18, mirror=True)
    fang(b, "tusk", h(0.0145, -0.083, -0.026), (0.12, -0.12, -1), 0.058 * B, 0.0062 * B, TUSK, "head", side=(0, 1, 0), hook=0.16, mirror=True)
    for i, (x, y, z, L) in enumerate(((0.0195, -0.063, -0.0265, 0.017), (0.0245, -0.045, -0.027, 0.0145), (0.0275, -0.028, -0.0265, 0.0125))):
        fang(b, f"tooth{i}", h(x, y, z), hd(0.1, 0, -1), L * B, 0.0036 * B, TUSK, "head", side=(0, 1, 0), hook=0.1, mirror=True, n=5)
    for s, q in ((1, "R"), (-1, "L")):                                                # the line of its lips
        b.add("lips" + q, outward(T([(0.0315 * s, 0.004, -0.0205), (0.0285 * s, -0.03, -0.0265), (0.0205 * s, -0.066, -0.0305), (0.0085 * s, -0.103, -0.0335)], [0.0012, 0.0027, 0.0027, 0.0022])), INK, "head", fuse=False)
    b.add("nostril", outward(ell(h(0.0095, -0.102, -0.0165), np.array([0.003, 0.0042, 0.0022]) * B, rot=(20, 0, 25), sub=2)), INK, "head", fuse=False, mirror=True)


ALMOND = [(-1.0, -0.62), (-0.55, -0.05), (0.0, 0.36), (0.6, 0.72), (1.0, 0.86), (0.86, 0.2), (0.5, -0.42), (0.0, -0.76), (-0.55, -0.86)]


def naganapex(src, out):
    k = Kit(src, coat="scales"); b = Golem(k); body = Serpent(LINE, RADII, BEL)
    add_body(b, body); add_head(b); add_scales(b, body); add_lance(b, body)
    s1 = body.knots[3]

    def weigh(P, W, bi):                                                              # the neck passes from the head to the body along its length
        s, _ = body.place(P); near = np.linalg.norm(P - body.of(body.P, s), axis=1) < np.interp(s, body.cum, body.r) * 1.25
        t = np.where(near & (P[:, 1] > HC[1] + 0.02), smoothstep(0.06, s1 + 0.03, s), (P[:, 1] > -0.12) | (P[:, 2] < 0.58)); W = W * 0; W[:, bi["head"]] = 1 - t; W[:, bi["body"]] = t; return W
    k.weigh = weigh
    build_worn(b, ("scale", "plate"), voxel=0.0068, smooth=3, band=0.005, wband=0.03)
    n = TURN @ unit(0.86, -0.5, 0.16); p = h(0.031, -0.034, 0.0045); half = (0.0292, 0.0188)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); O = [(u * half[0], v * half[1]) for u, v in ALMOND]; R = [(u * 1.3, v * 1.34) for u, v in O]
    def lay(state):
        for s, q in ((1, "R"), (-1, "L")):
            so.eye(b, so.Face(tree, p, n, s), "eye" + q, state, [(R, INK, None, 0.003), (O, WHITE, (0.95, 0.9, 0.95), 0.0062)], half, INK if state == "Fierce" else "#F0D4F6", brow=(0.12, 0.42), line=0.42, fine=0.007, width=1.0)
    states(b, lay)
    add_arms(b)
    b.build(voxel=0.0062, smooth=3, band=0.005, wband=0.03, name="arms")
    add_wings(b)
    ease(b.build(voxel=0.0068, smooth=3, band=0.005, wband=0.02, name="wings"), {"wing": 0.7})
    k.export(out)


if __name__ == "__main__":
    naganapex(*args())
