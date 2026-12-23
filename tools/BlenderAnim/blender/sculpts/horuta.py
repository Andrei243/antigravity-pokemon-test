# Horuta, the round dance (Carpathia No. 10192), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/horuta.py -- <the export's Horuta.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10192-Horuta.jpg) and its brief (CP-dex-4, "192. Horuta: the round
# dance"): three little round bears dancing the hora round a small glowing point, hand in hand, with air between them. Each
# is one soft egg of cream fur, its head no narrower than its body, in an embroidered folk vest of its own: dark red with
# the white shirt showing, yellow, blue. The one at the back is in the middle of its leap, carried by the others' hands; the
# two before it turn in toward the ring, one foot down and the other kicked up behind with its sole out. All three laugh.
#
# The ring is laid out on the plane of the game's front camera from the picture itself (ursivia's Place: pixels and a depth):
# with a dancer on each joint the third stood exactly behind the first for both of the game's cameras, one lump of three
# heads. So the yellow bear goes with the bone body, the blue with dancer1 and the red with dancer2, each beside its joint.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, polygon, eye_look, EYE_STATES, sibling, args

u_ = sibling("ursivia"); m = u_.m
cloth = sibling("calusel").cloth
TOWARD, RIGHT, UP = u_.TOWARD, u_.RIGHT, u_.UP

FUR, FURDK, FURLT, PAW = "#F2E6C4", "#CDAD8C", "#FAF1D6", "#7C5A4A"
EARIN, NOSE, INK, BLUSH = "#BF9076", "#5A302C", "#3A201C", "#F0A98C"
MOUTH, TONGUE, SOLE = "#74302C", "#E88878", "#9A6E5C"
RED, YELLOW, BLUE = "#96202A", "#F2C21E", "#2A56A6"
GOLD, GREEN, WHITE, SCARLET, PINK = "#F0B63C", "#3E8A46", "#F7F2E6", "#C82A26", "#F07C78"
AT = u_.Place(522, 832, 0.00084); U = AT.U
VOXEL, SMOOTH = 0.0058, 3

mix = lambda C, c, q: u_.mix(C, c, np.broadcast_to(np.asarray(q, float), len(C)))


class Bear:
    """One dancer in its own measures, the picture's pixels: x to its left hand's side (the viewer's right when it looks out), y
    behind it, z up from the ground under it. place: (px, py, depth) of that ground; yaw: how far it is turned from the
    camera toward the picture's right; look: the same for its head; roll: how far it leans to the picture's right."""

    def __init__(self, tag, bone, place, yaw, look, roll=0.0, nod=0.0):
        self.tag, self.bone, self.o = tag, bone, AT(*place)
        self.B, self.H = self.frame(yaw, roll, 0.0), self.frame(look, roll, nod)

    def frame(self, yaw, roll, nod):
        a, r, n = (math.radians(q) for q in (yaw, roll, nod)); f = TOWARD * math.cos(a) + RIGHT * math.sin(a); x = RIGHT * math.cos(a) - TOWARD * math.sin(a)
        M = np.stack([x, -f, UP], 1); N = np.array([[1, 0, 0], [0, math.cos(n), -math.sin(n)], [0, math.sin(n), math.cos(n)]])
        R = lambda v: v * math.cos(r) + np.cross(TOWARD, v) * -math.sin(r) + TOWARD * (TOWARD @ v) * (1 - math.cos(r))
        return np.stack([R(c) for c in M.T], 1) @ N

    def at(self, x, y, z):                                                   # a place on its body
        return self.o + self.B @ (np.array((x, y, z), float) * U)

    NECK = np.array([0, 0, 205.0])

    def on(self, x, y, z):                                                   # a place on its head, which turns about the neck
        return self.o + self.B @ (self.NECK * U) + self.H @ ((np.array((x, y, z), float) - self.NECK) * U)

    def put(self, shape, head=False):
        V, F = shape; f = self.on if head else self.at; M = self.H if head else self.B; n = f(0, 0, 0)
        return (np.asarray(V, float) * U) @ M.T + n, F

    def add(self, k, name, shape, colour, head=False, **kw):
        k.add(self.tag + name, self.put(shape, head), colour, self.bone, **kw)


def tuft(a, d, L, r):
    """A blunt point of fur, one with the skin."""
    a, d = np.array(a, float), unit(*d); return tube([a - d * r * 1.2, a + d * L * 0.4, a + d * L], [r, r * 0.62, r * 0.12], seg=8, per=3)


def egg(k, b):
    """Head and body as one soft shape."""
    row = lambda z, w, f, h, y=0.0: ((0, y, z), w, f, h)
    b.add(k, "body", m.loft([row(52, 60, 54, 58), row(70, 96, 88, 94), row(102, 121, 111, 118), row(140, 124, 113, 120), row(178, 112, 102, 104), row(206, 104, 96, 96)], (0, 1, 0), per=5, seg=30), FUR)
    b.add(k, "head", m.loft([row(182, 98, 92, 92), row(214, 109, 104, 100), row(252, 113, 106, 104), row(290, 103, 95, 96), row(318, 80, 73, 76), row(334, 48, 44, 46)], (0, 1, 0), per=5, seg=30), FUR, True)
    b.add(k, "muzzle", ell((0, -84, 222), (54, 40, 46)), FURLT, True)
    for s in (1, -1):
        n = unit(0.3 * s, -1, 0.12); u = unit(*(np.array((0.28 * s, 0, 1.0)) - n * (np.array((0.28 * s, 0, 1.0)) @ n))); M = np.stack([np.cross(u, -n), -n, u], 1); c = np.array((88 * s, 0, 320.0))
        V, F = ell((0, 0, 0), (38, 19, 38)); b.add(k, f"ear{s}", (V @ M.T + c, F), FUR, True)
        V, F = ell((0, 0, 0), (23, 6, 23), sub=3); b.add(k, f"earin{s}", outward((V @ M.T + c + n * 16.5, F)), EARIN, True, fuse=False)
    lock = lambda n, P, r, head=True: b.add(k, n, m.tress(P, r, (0.0, -1.0, 0.25), 0.62, seg=8, per=4)[0], FUR, head, fuse=False)
    for i, (x, L, d) in enumerate(((-26, 26, -14), (0, 66, -24), (26, 34, -10))):
        lock(f"crown{i}", [(x, -10, 322), (x + d * 0.2, -12, 340), (x + d * 0.7, -12, 342 + L * 0.42), (x + d * 1.5, -10, 342 + L * 0.72)], [21, 21, 13, 0.8])
    for s in (1, -1):
        for i, (z, y, L, r) in enumerate(((262, 0, 34, 20), (232, 10, 38, 21))):
            lock(f"cheek{s}{i}", [(92 * s, y, z + 18), (110 * s, y, z), (124 * s, y, z - L * 0.6), (134 * s, y, z - L * 1.0)], [r * 0.8, r, r * 0.62, 0.8])
    b.add(k, "tail", ell((0, 116, 66), (27, 25, 25)), FURLT)


def leg(k, b, n, hip, knee, foot, sole=None, r=(40, 33, 28)):
    """A short thick leg and its paw. sole: the way the bottom of the foot looks, where it shows."""
    hip, knee, foot = (np.array(p, float) for p in (hip, knee, foot)); b.add(k, f"leg{n}", tube([hip, knee, foot], r, seg=16, per=5), FUR)
    if sole is None:
        b.add(k, f"paw{n}", ell(foot + (0, -9, 0), (31, 38, 21)), FUR); return
    d = unit(*sole); u = unit(*(np.array((0, 0, 1.0)) - d * d[2])); x = np.cross(u, d); c = foot + d * 16; M = np.stack([x, u, d], 1)
    V, F = ell((0, 0, 0), (33, 39, 17)); b.add(k, f"paw{n}", (V @ M.T + c, F), FUR)
    pad = lambda x_, y_, r_: b.add(k, f"pad{n}{x_}{y_}", outward((ell((0, 0, 0), (r_[0], r_[1], 5), sub=2)[0] @ M.T + c + x * x_ + u * y_ + d * 13.5, ell((0, 0, 0), (1, 1, 1), sub=2)[1])), SOLE, fuse=False, surface="skin")
    pad(0, -9, (17, 14)); pad(-18, 15, (7.5, 8.5)); pad(0, 22, (7.5, 8.5)); pad(18, 15, (7.5, 8.5))


ARMS = {}


def arm(k, a, sa, b, sb, hand, bend=(0, 0)):
    """Two arms that meet: from a's shoulder on its side sa to b's on sb, the hands clasped at hand (the picture's places)."""
    P0, P1, h = a.at(72 * sa, 0, 160), b.at(72 * sb, 0, 160), AT(*hand); q = 0.5
    for c, s, P, o in ((a, sa, P0, bend[0]), (b, sb, P1, bend[1])):
        up_ = hand[1] < 560 and c.tag != "red"; P = c.at(70 * s, 22, 186) if up_ else P; g = c.at(110 * s, 22, 206) if up_ else c.at(120 * s, -6, 172); e = g * (1 - q) + h * q + UP * o * U; k.add(f"{c.tag}arm{s}", tube([P, g, e, h], np.array([33, 34, 31, 24]) * U, seg=16, per=6), FUR, c.bone)
    d = unit(*(P1 - P0)); up = unit(*np.cross(d, TOWARD)); up = up if up[2] > 0 else -up
    for i, x in enumerate((-13, 0, 13)):                                                                  # the fingers of the one laid over the other's
        o = np.cross(d, up); o = o if o @ TOWARD > 0 else -o; k.add(f"{a.tag}{b.tag}finger{i}", tube([h + (d * x + up * 22) * U + o * 8 * U, h + (d * x + up * 8) * U + o * 25 * U, h + (d * x - up * 13) * U + o * 21 * U], np.array([7.5, 8, 6.5]) * U, seg=10, per=3), PAW, a.bone, fuse=False)
        k.parts[-1]["V"], k.parts[-1]["F"] = outward((k.parts[-1]["V"], k.parts[-1]["F"])); k.parts[-1]["share"] = lambda V, A=a.bone, B=b.bone: {A: np.full(len(V), 0.5), B: np.full(len(V), 0.5)}; k.parts[-1]["tint"] = np.tile(srgb(PAW), (len(k.parts[-1]["V"]), 1))
    ARMS[(a.bone, b.bone)] = (a.at(120 * sa, -6, 176), h, b.at(120 * sb, -6, 176))


def weigh(P, W, bi):
    """An arm goes over from its own bear's bone to the other's between the two shoulders, so that the hands never part."""
    W = W.copy()
    for (a, b), (p0, h, p1) in ARMS.items():
        L = spline([p0, h, p1], n=60); s = np.linspace(0, 1, 60); d = np.linalg.norm(P[:, None] - L[None], axis=2); i = d.argmin(1); near = smoothstep(62 * U, 44 * U, d.min(1)) * smoothstep(0.0, 0.16, s[i]) * smoothstep(1.0, 0.84, s[i]); t = smoothstep(0.15, 0.85, s[i])
        W *= (1 - near)[:, None]; W[:, bi[a]] += near * (1 - t); W[:, bi[b]] += near * t
    return W


# ---- the vests ----------------------------------------------------------------------------------------------------------------
def vest_tone(ground, line, motif, leafy, shirt):
    """Its cloth, worked in few bold bands: a line of gold round neck and hem, over the hem a row of flowers; one large flower
    on each side of the breast and one on the back. shirt: how wide it stands open in front, in turns."""
    def f(u, t):
        C = np.tile(srgb(ground), (len(u), 1)); s = np.abs(t)
        C = mix(C, line, (np.abs(u - 0.065) < 0.026) | (np.abs(u - 0.945) < 0.026)); C = mix(C, SCARLET if ground == YELLOW else line, (u < 0.03) | (u > 0.978))
        c = (t * 18) % 1 - 0.5; v = (u - 0.8) / 0.085                                                                          # a row of tulips on their leaves
        C = mix(C, leafy, (v > 0.15) & (np.abs(np.abs(c) - (0.36 - 0.22 * (v - 0.15))) < 0.12) & (v < 1.0)); C = mix(C, motif, (np.abs(c) * 3.4 + np.abs(v + 0.25) * 1.05 < 1.0))
        x, y = np.where(s > 0.36, s - 0.5, s - 0.18) * 25, (u - 0.41) * 4.1; r, a = np.hypot(x, y), np.arctan2(y, x)                                      # the great flower
        C = mix(C, motif, r < 1.0 * (0.42 + 0.58 * np.abs(np.cos(2 * a)))); C = mix(C, leafy, (r < 0.92) & (np.abs(np.sin(2 * a)) > 0.9) & (r > 0.3)); C = mix(C, line, r < 0.27)
        if shirt:
            w = shirt * (0.75 + 0.35 * np.abs(u - 0.5)); C = mix(C, line, (s < w + 0.024) & (s > w)); q = s < w; C = mix(C, WHITE, q)
            z = (u * 4) % 1 - 0.5; C = mix(C, SCARLET, q & (np.abs(s / w - 0.5) * 2.2 + np.abs(z) * 2.6 < 0.9)); C = mix(C, GREEN, q & (s / w < 0.13)); C = mix(C, FURDK, s < w * 0.55 * smoothstep(0.24, 0.0, u))
        return C
    return f


def vest(k, b, ground, line, motif, leafy, shirt=0.0):
    Z = np.array([200, 192, 172, 144, 118, 100, 88]); w = np.array([108, 111, 119, 130, 132, 131, 134]); f = np.array([106, 110, 119, 125, 127, 126, 130])
    pts = [b.at(0, 0, z) for z in Z]; fold = lambda u, t: 1 + 0.018 * smoothstep(0.45, 1, u) * np.cos(2 * math.pi * t * 9)
    cloth(k, b.tag + "vest", pts, w * U, f * U, vest_tone(ground, line, motif, leafy, shirt), b.bone, front=tuple(-b.B[:, 1]), folds=fold, nu=36, nv=132, within="#6A3A30" if ground == RED else "#8A6A2A" if ground == YELLOW else "#1E3A70", tuck=0.006, dense=((0.0, 0.1), (0.72, 0.99)))
    skin = m.tree_of(m.join([(p["V"], p["F"]) for p in k.parts if p["name"] in (b.tag + "body", b.tag + "head")])); n = len(k.parts[-1]["V"])
    V = k.parts[-1]["V"]; q = (V - b.o) @ b.B / U; V += b.B[:, 2] * U * ((-29 * smoothstep(20, -100, q[:, 1]) + 14 * smoothstep(20, 100, q[:, 1])) * smoothstep(110, 196, q[:, 2]))[:, None]          # its neck dips under the chin and stands up behind
    for i, v in enumerate(V):                                                                          # and it lies on the bear everywhere
        z = float((v - b.o) @ b.B[:, 2]); c = b.o + b.B[:, 2] * z; d = v - c; r = np.linalg.norm(d); d = d / max(r, 1e-9); h = skin.ray_cast(u_.Vector(c + d * 200 * U), u_.Vector(-d))
        if h[0] is not None and r > 60 * U:
            V[i] = c + d * max(r, 200 * U - h[3] + 6 * U)


# ---- the faces ----------------------------------------------------------------------------------------------------------------
class Skin:
    """The place where a face is drawn: patches and strokes in the head's own x and z, cast on its skin from before it."""

    def __init__(self, k, b, tree):
        self.k, self.b, self.tree = k, b, tree

    def cast(self, Q, lift):
        P = []
        for x, z in Q:
            a, d = self.b.on(x, -260, z), self.b.H[:, 1]; p = u_.cast(self.tree, a, d); P.append((a + d * 160 * U if p is None else p) - d * lift * U)
        return np.array(P)

    def patch(self, name, outline, colour, lift=1.6, c=None, rings=5, smooth=True):
        o = np.array(outline, float); o = spline([(a, z, 0) for a, z in o], per=4, closed=True)[:, :2] if smooth else o; c = o.mean(0) if c is None else np.array(c, float); L = len(o)
        Q = np.vstack([c[None]] + [c + (o - c) * r for r in np.linspace(0, 1, rings + 1)[1:]]); P = self.cast(Q, lift); d = self.b.H[:, 1]
        F = [[0, 1 + j, 1 + (j + 1) % L] for j in range(L)] + [[1 + r * L + j, 1 + (r + 1) * L + j, 1 + (r + 1) * L + (j + 1) % L, 1 + r * L + (j + 1) % L] for r in range(rings - 1) for j in range(L)]
        F = [f[::-1] for f in F] if sum(float(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ -d) for f in F) < 0 else F
        C = colour(Q) if callable(colour) else np.tile(srgb(colour), (len(P), 1)); m.tint(self.k, self.b.tag + name, (P, F), C, self.b.bone, surface="skin")

    def stroke(self, name, pts, r, colour, lift=2.4):
        """A stroke of ink, flat on the skin, r its half breadth."""
        Q = spline([(x, z, 0) for x, z in pts], per=6)[:, :2]; n = len(Q); d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.stack([-d[:, 1], d[:, 0]], 1); w = r * np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 4 + 0.5, 0, 1)
        P = self.cast(np.vstack([Q + o * w[:, None], Q, Q - o * w[:, None]]), lift); f = -self.b.H[:, 1]; F = []
        for a in (0, n):
            for i in range(n - 1):
                q = [a + i, a + n + i, a + n + i + 1, a + i + 1]; F.append(q if np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]) @ f > 0 else q[::-1])
        m.tint(self.k, self.b.tag + name, (P, F), np.tile(srgb(colour), (3 * n, 1)), self.b.bone, surface="skin")


def face(S, k, b):
    """What stays whatever the eyes do: an open laugh with its tongue, a nose, rosy cheeks."""
    laugh = [(-37, 226), (-18, 233), (0, 227), (18, 233), (37, 226), (32, 203), (16, 184), (-3, 178), (-21, 186), (-33, 205)]
    S.patch("lip", [(x * 1.13, 208 + (z - 208) * 1.13) for x, z in laugh], INK, 1.2, (0, 208)); S.patch("mouth", laugh, MOUTH, 2.2, (0, 208)); S.patch("tongue", [(-21, 192), (-9, 203), (6, 203), (20, 194), (13, 185), (-3, 181), (-14, 186)], TONGUE, 3.2, (0, 193))
    b.add(k, "nose", outward(ell((0, -120, 249), (16, 10, 11), sub=3)), NOSE, True, fuse=False, surface="skin")
    for s in (1, -1):
        S.patch(f"blush{s}", [(68 * s + math.cos(a) * 21, 226 + math.sin(a) * 14) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], BLUSH, 1.6, smooth=False)



EYEX, EYEZ = 50, 271
ARC = [(-23, -7), (-13, 8), (0, 13), (13, 8), (23, -7)]


def eyes(faces, k):
    """The red and the yellow bear laugh with their eyes shut, as in the picture; the blue one's are open."""
    def ball(S, s, w=17, h=23, lid=None):
        c = np.array((EYEX * s, EYEZ)); o = [(math.cos(a) * w, math.sin(a) * h) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
        if lid is not None:
            o = [(x, min(z, lid[0] + lid[1] * x * s)) for x, z in o]
        S.patch(f"eye{s}", [c + p for p in o], INK, 2.4, c - (0, 4 if lid else 0), smooth=False); S.patch(f"glint{s}", [c + (-5 + math.cos(a) * 5.6, 8 - (7 if lid else 0) + math.sin(a) * 6.4) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], "#FFFFFF", 3.4, rings=2, smooth=False)
    for state in EYE_STATES:
        for S in faces:
            for s in (1, -1):
                c = np.array((EYEX * s, EYEZ)); L = lambda P, r=5.4, n="": S.stroke(f"arc{n}{s}", [c + (x * s, z) for x, z in P], r, INK)
                if state == "Fierce":
                    ball(S, s, 18, 21, (6, 0.5)); L([(-24, -4), (0, 9), (25, 20)], 5.6)
                elif state == "Squeeze":
                    L([(20, 14), (-14, 0)], 5.2); L([(-14, 0), (20, -14)], 5.2, "_")
                elif state == "Shut" and S.b.tag == "blue":
                    L([(x, 4 - z) for x, z in ARC])
                elif state == "Open" and S.b.tag == "blue":
                    ball(S, s)
                else:
                    L(ARC)
        k.build(name=f"eyes.{state}") if False else u_.build(k, None, name=f"eyes.{state}")


def point(k):
    """The small light they dance round."""
    c = AT(525, 596, -20); k.add("light", outward(ell(c, (17 * U,) * 3, sub=3)), "#FFF0A8", "root", fuse=False, glow="#FFF0A8")
    V, s, b = m.tress([c + UP * 6 * U, c + (UP * 26 + RIGHT * 5) * U, c + (UP * 44 - RIGHT * 5) * U, c + (UP * 62 + RIGHT * 3) * U], np.array([18, 16, 9, 1]) * U, None, 1.0, seg=9, per=4); m.tint(k, "flick", V, np.tile(srgb("#FFB52E"), (len(V[0]), 1)), "root", glow="#FFB52E")


def horuta(src, out):
    k = Kit(src, coat="fur")
    yellow = Bear("yellow", "body", (312, 832, 78), 50, 30, roll=5, nod=0)
    blue = Bear("blue", "dancer1", (734, 832, 66), -44, -26, roll=-6, nod=0)
    red = Bear("red", "dancer2", (520, 560, -128), 6, 2, roll=-5, nod=6)
    for b in (yellow, blue, red):
        egg(k, b)
    leg(k, yellow, 0, (40, 0, 80), (50, -10, 48), (50, -8, 24), r=(40, 31, 26)); leg(k, yellow, 1, (-50, 26, 84), (-72, 62, 62), (-86, 100, 76), (-0.5, 1, 0.2))
    leg(k, blue, 0, (-40, 0, 80), (-50, -10, 48), (-50, -8, 24), r=(40, 31, 26)); leg(k, blue, 1, (50, 26, 84), (72, 62, 62), (86, 100, 76), (0.5, 1, 0.2))
    leg(k, red, 0, (-46, 0, 78), (-56, -6, 40), (-58, -8, 12)); leg(k, red, 1, (50, -20, 78), (88, -52, 62), (112, -80, 72), (0.45, -1, 0.1))
    arm(k, yellow, 1, blue, -1, (524, 652, 176), (-6, -6)); arm(k, yellow, -1, red, -1, (286, 440, -40), (8, 0)); arm(k, blue, 1, red, 1, (752, 430, -44), (8, 0))
    k.add("fill", ell((-0.03, -0.08, 0.17), (0.022, 0.022, 0.022), sub=2), FUR, "body")                      # a hollow left where the arm goes in
    k.weigh = weigh
    vest(k, yellow, YELLOW, SCARLET, SCARLET, GREEN); vest(k, blue, BLUE, GOLD, PINK, "#7CC05A"); vest(k, red, RED, GOLD, GOLD, "#6FAE4C", shirt=0.07)
    P, F = k._fuse(VOXEL, SMOOTH); tree = m.tree_of((P, F)); faces = [Skin(k, b, tree) for b in (yellow, blue, red)]
    for S in faces:
        face(S, k, S.b)
    point(k)

    def skin(P, C):
        d = np.array([np.linalg.norm((P - b.o) * (1, 1, 0.4), axis=1) for b in (yellow, blue, red)]); i = d.argmin(0)
        for j, b in enumerate((yellow, blue, red)):
            q = (P - b.o) @ b.B / U; C = mix(C, FURDK, smoothstep(74, 24, q[:, 2]) * 0.75 * (q[:, 2] > -12) * smoothstep(150, 128, np.hypot(q[:, 0], q[:, 1])))
        return C
    u_.build(k, skin, voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.02)
    eyes(faces, k)
    k.export(out)


if __name__ == "__main__":
    horuta(*args())
