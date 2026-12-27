# Squeakshire (No. 2925 of our own, grown from Maushold) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/squeakshire.py -- <the export's Squeakshire.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2925-Squeakshire.jpg) and its three views: Maushold's family grown
# to six. The two parents, plump as pears, each in a scarf of white fur, sit with their arms round two young ones and the
# smallest but one between them, while the sixth, round as a ball, clings to a parent's head behind the ear; their long pink
# tails cross before them. Behind, each parent has its hips and heels as the back view has them, and what that view leaves
# smooth as drawn, a low tuft at the nape and one over the tail (three under the scarf read as leaves in the game).
# Each mouse is a mesh of its own, so that nobody's skin runs into a neighbour's, and each face is laid on its own mouse.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, on_ell, outward, smoothstep, spline, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
ex = sibling("excavabbit")
so = sibling("somnarna")
states = sibling("raitenko").states
tier = sibling("huggrizzle").tier
lick = sibling("kirinine").lick

FUR, FURD = "#D8D1C2", "#B3A69C"
SCARF = ("#9BA1B0", "#CDD0D6", "#E2E4E8")
PINK, PINKD, PINKL = "#E8A399", "#BF7672", "#F2BDB2"
CHEEK, INK = "#EC9C94", "#2B1319"
LIT = "#ECE4CE"


class Mouse:
    """One of the family: its foot on the ground, its size against a parent, how far its face is turned to +X, its bones."""

    def __init__(self, tag, foot, s, yaw, bone, big=1.0, eye=1.0, bend=(0.19, 0.25)):
        a = math.radians(yaw); self.tag, self.o, self.s, self.bone, self.big, self.eye, self.bend, self.yaw = tag, np.array(foot, float), s, bone, big, eye, bend, yaw
        self.R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]]); self.hc, self.hr = np.array([0, -0.016, 0.296]), np.array([0.078, 0.068, 0.065])

    def w(self, p):
        return self.o + (np.asarray(p, float) @ self.R.T) * self.s

    def h(self, p):
        """A place on the head, which is larger about its neck on a little one."""
        n = np.array([0, 0, 0.240]); return self.w(n + (np.asarray(p, float) - n) * self.big)

    def d(self, v):
        return unit(*(self.R @ np.array(v, float)))


def head(b, m, bone):
    """The head and its ears; gives nothing: the face is laid once the skin is known."""
    q = m.s * m.big; r = (0, 0, m.yaw)
    b.add(m.tag + "head", ell(m.h(m.hc), m.hr * q, rot=r), FUR, bone); b.add(m.tag + "snout", ell(m.h((0, -0.064, 0.281)), np.array((0.038, 0.040, 0.031)) * q, rot=r), FUR, bone)
    for s in (1, -1):
        c = m.h((s * 0.068, 0.006, 0.352)); t = 24 * s; n = m.d((0.24 * s, -1, 0.05)); up = m.d((math.sin(math.radians(t)), 0, math.cos(math.radians(t)))); up = unit(*(up - n * (up @ n))); x = np.cross(up, n)
        disc = lambda R, th, o, sub: (lambda V, F: outward((c + n * o * q + (x * V[:, :1] * R[0] + up * V[:, 2:] * R[1] + n * V[:, 1:2] * th) * q, F)))(*ell((0, 0, 0), (1, 1, 1), sub=sub))
        b.add(m.tag + f"ear{s}", disc((0.044, 0.046), 0.0125, 0, 3), FUR, bone, fuse=False, surface="fur")
        V, F = disc((0.0325, 0.0345), 0.0052, 0.0098, 3 if q > 0.8 else 2); u = (V - c) @ up / (0.0345 * q); b.add(m.tag + f"lining{s}", (V, F), None, bone, tint=ramp(u, [(-1, PINKD), (-0.2, PINK), (0.9, PINKL)]), fuse=False, surface="skin")


def face(b, m, tree, bone):
    q = m.s * m.big; V, F = ell(m.h((0, -0.103, 0.287)), np.array((0.0095, 0.0070, 0.0075)) * q * (1.0 if q > 0.8 else 1.2), rot=(0, 0, m.yaw), sub=2); b.add(m.tag + "nose", (V, F), "#D67F7E", bone, fuse=False, surface="skin")
    for s in (1, -1):
        p, n = on_ell(m.hc, m.hr, (s * 0.80, -0.80, -0.27)); f = so.Face(tree, m.h(p), m.d(n), 1); b.add(m.tag + f"cheek{s}", cutout(f.at, so.oval(0.0170 * q, 0.0118 * q), 0.0012, 0.004, 0.006), CHEEK, bone, fuse=False, surface="skin")


def body(b, m, hands, sides=(1, 1)):
    """The pear of a body on its haunches, the pink feet before it, the arms to where their hands lie."""
    s = m.s; r = (0, 0, m.yaw); pear = lambda V: V * np.stack([1 - 0.24 * np.clip(V[:, 2], 0, 1) + 0.03 * np.clip(-V[:, 2], 0, 1)] * 2 + [np.ones(len(V))], 1); A = lambda n, c, q, **kw: b.add(m.tag + n, ell(m.w(c), np.array(q) * s, rot=r, **kw), FUR, "body")
    A("belly", (0, 0.010, 0.113), (0.104, 0.092, 0.112), deform=pear); A("breast", (0, -0.002, 0.196), (0.070, 0.060, 0.052))
    if m in OLD:
        for i, e in enumerate((1, -1)):
            A(f"hip{i}", (e * 0.056, 0.030, 0.060), (0.051, 0.062, 0.060))
            b.add(m.tag + f"heel{i}", outward(ell(m.w((e * 0.058, 0.076, 0.0115)), np.array((0.0200, 0.0300, 0.0115)) * s, rot=(0, 0, m.yaw + e * 14), sub=2)), PINK, "body", fuse=False, surface="skin")
    for i, (e, hand) in enumerate(zip((1, -1), hands)):
        A(f"haunch{i}", (e * 0.057, -0.032, 0.064), (0.046, 0.058, 0.060))
        b.add(m.tag + f"foot{i}", outward(ell(m.w((e * 0.050, -0.090, 0.0125)), np.array((0.0205, 0.036, 0.0125)) * s, rot=r, sub=3)), PINK, "body", fuse=False, surface="skin")
        for j in (-1, 0, 1):
            b.add(m.tag + f"toe{i}{j}", outward(ell(m.w((e * 0.050 + j * 0.0125, -0.121 + abs(j) * 0.005, 0.0100)), np.array((0.0082, 0.0125, 0.0092)) * s, rot=r, sub=2)), PINKL if j == 0 else PINK, "body", fuse=False, surface="skin")
        a, h = m.w((e * 0.066, -0.026, 0.186)), np.array(hand, float); mid = (a + h) / 2 + m.d((e * 0.9, -0.5, -0.5)) * 0.012 * s
        b.add(m.tag + f"arm{i}", tube([a, mid, a + (h - a) * 0.93], np.array([0.027, 0.0235, 0.0165]) * s), FUR, "body")
        d = unit(*(h - mid)); b.add(m.tag + f"hand{i}", outward(ell(h, np.array((0.0165, 0.0165, 0.0150)) * s, sub=2)), PINK, "body", fuse=False, surface="skin")
        x = unit(*np.cross(d, (0.3, -0.8, 0.5)))
        for j in (-1, 0, 1):
            b.add(m.tag + f"finger{i}{j}", outward(tube([h + x * j * 0.008 * s, h + d * 0.019 * s + x * j * 0.0125 * s + np.array([0, -0.002, -0.003]) * s], np.array([0.0068, 0.0052]) * s, seg=7, per=2)), PINKL if j == 0 else PINK, "body", fuse=False, surface="skin")


def scarf(b, m):
    """A thick scarf of white fur in two falls round the neck, drawn down to a point before the breast."""
    def S(lift, zc, Rc, r):
        def at(u, v):
            a = 2 * math.pi * (u + 0.5); front = np.clip(np.cos(a), 0, 1) ** 4; f = np.radians(-60 + 250 * np.clip(v, 0, 0.75)); more = np.clip(v - 0.62, 0, 1)
            R = Rc + r * np.sin(f) + lift; z = zc + r * np.cos(f) - more * 0.085 - 0.030 * front * v; x, y = R * np.sin(a) * 1.06, -R * np.cos(a) * 0.92 - 0.010 * front
            return m.w(np.stack([x, y, z], -1).reshape(-1, 3)).reshape(*np.shape(x), 3)
        return at
    low = lambda u: 0.80 + 0.24 * np.clip(np.cos(2 * math.pi * (u + 0.5)), 0, 1) ** 3
    tier(b, m.tag + "scarflow", S(0.004, 0.226, 0.064, 0.028), 17, lambda u: 0.30 + 0 * u, low, "body", SCARF, deep=0.20, bump=0.0055, thick=0.014, rise=0.004, per=6, nv=6, seed=3 + int(m.o[0] > 0), closed=True, sway=0.6, mix=0.3, tilt=0)
    tier(b, m.tag + "scarftop", S(0.007, 0.236, 0.058, 0.026), 14, lambda u: 0.02 + 0 * u, lambda u: 0.62 + 0.10 * np.clip(np.cos(2 * math.pi * (u + 0.5)), 0, 1), "body", SCARF, deep=0.24, bump=0.0065, thick=0.014, rise=0.006, per=6, nv=6, seed=9 + int(m.o[0] > 0), closed=True, sway=0.7, mix=0.4, tilt=0)


def tufts(b, m, tag, rows, back, bone):
    """Broad tufts of fur laid like tiles in a wedge that ends in one, each risen out of the coat, lit to its point and in
    shade beneath it: back(a, z) is the skin's place at an angle round from the middle of the back and a height; a row is
    an angle, a height, a length and a half width."""
    for i, (a, z, L, r) in enumerate(rows):
        t = math.radians(a); n = m.d((math.sin(t), math.cos(t), 0.15)); at = lambda g, h: back(np.array([t * g]), np.array([h]))[0]
        P = [at(0.9, z + 0.35 * L) - n * r * 0.45, at(0.96, z) - n * r * 0.08, at(1.04, z - 0.5 * L) + n * r * 0.22, at(1.12, z - L) + n * r * 0.36]
        V, F = tube(P, [r * 0.6, r, r * 0.8, 0.0010], seg=10, per=3); line = spline(P, per=16); near = line[np.argmin(((V[:, None] - line[None]) ** 2).sum(2), axis=1)]; V, F = outward((V - np.outer(((V - near) @ n) * 0.58, n), F))
        q = np.clip((P[1][2] - V[:, 2]) / (P[1][2] - P[3][2]), 0, 1); b.add(f"{m.tag}{tag}{i}", (V, F), None, bone, tint=ramp(q, [(0, FUR), (0.25, FUR), (0.9, LIT), (1, LIT)]), fuse=False, surface="fur")
        c, k = at(1.1, z - 0.92 * L), np.array([1.25, 1.25, 0.85]) * r; b.paint(lambda P, c=c, k=k: 0.45 * inside(np.linalg.norm((P - c) / k, axis=1) - 0.8, 0.45), FURD)


def nape(m):
    """The head's own egg, seen from behind."""
    def back(a, z):
        g = np.sqrt(1 - np.clip((z - m.hc[2]) / m.hr[2], -0.99, 0.99) ** 2); return m.w(np.stack([m.hr[0] * g * np.sin(a), m.hc[1] + m.hr[1] * g * np.cos(a), z], -1).reshape(-1, 3)).reshape(*np.shape(a), 3)
    return back


def rump(m):
    """The belly's own egg (body), seen from behind: its skin at an angle and a height."""
    def back(a, z):
        t = np.clip((z - 0.113) / 0.112, -0.99, 0.99); q = np.sqrt(1 - t ** 2) * (1 - 0.24 * np.clip(t, 0, 1) + 0.03 * np.clip(-t, 0, 1)) + 0.012
        return m.w(np.stack([0.104 * q * np.sin(a), 0.010 + 0.092 * q * np.cos(a), z], -1).reshape(-1, 3)).reshape(*np.shape(a), 3)
    return back


def tail(b, name, P, r0, bone="body"):
    P = np.array(P, float); V, F = outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.6, 1], [r0, r0 * 0.82, 0.0022]), seg=12, per=8)); z = np.interp(np.arange(len(V)), [0, len(V)], [0, 1])
    b.add(name, (V, F), None, bone, tint=ex.lit(V, F, (PINKD, PINK, PINKL)), fuse=False, surface="skin")


def done(b, m, tree, voxel, name=None):
    """The mouse made: shaded beneath, its head handed over from the body up its neck."""
    k = b.k; lo, hi = m.o[2] + m.s * m.bend[0], m.o[2] + m.s * m.bend[1]
    b.paint(lambda P: 0.55 * inside(P[:, 2] - m.o[2] - m.s * 0.055, m.s * 0.045), FURD)
    b.paint(lambda P: 0.45 * inside(np.linalg.norm((P - m.w((0, -0.050, 0.225))) / (m.s * np.array([0.06, 0.05, 0.022])), axis=1) - 1, 0.35), FURD)
    if m is OLD[1]:
        b.paint(lambda P: 0.6 * inside(np.linalg.norm((P - m.w((0.042, 0.058, 0.346))) / (0.060, 0.060, 0.064), axis=1) - 1, 0.25), FURD)
    def weigh(P, W, bi):
        t = smoothstep(lo, hi, P[:, 2]); W = np.zeros_like(W); W[:, bi[m.bone]] = t; W[:, bi["body"]] = 1 - t; return W
    k.weigh = weigh; b.build(voxel=voxel, smooth=4, band=0.004, wband=0.02, name=name)


OLD = [Mouse("a", (-0.122, 0.000, 0), 1.0, 12, "head"), Mouse("b", (0.122, 0.022, 0), 1.0, 4, "head2")]
YOUNG = [Mouse("c", (-0.050, -0.086, 0), 0.60, 14, "head3", 1.06, 1.12, (0.12, 0.24)), Mouse("d", (0.070, -0.094, 0), 0.545, 8, "head4", 1.08, 1.24, (0.12, 0.24)), Mouse("e", (0.003, -0.150, 0), 0.335, 12, "head5", 1.28, 1.68, (0.14, 0.24))]


def rider(b):
    """The sixth, clinging to its parent's head: chin on the brow, hands before it, its round body behind the outer ear.
    The body goes with the parent's head (head2) and only the head and the hands nod of themselves (head6)."""
    p = OLD[1]; m = Mouse("f", (0, 0, 0), 0.36, 10, "head6", 1.18, 1.70); at = p.w((0.000, -0.012, 0.3965)); m.o = at - m.h(m.hc) + m.o
    head(b, m, "head6")
    b.add("fneck", tube([p.w((0, 0.004, 0.390)), p.w((0.018, 0.026, 0.376)), p.w((0.034, 0.046, 0.362))], [0.028, 0.030, 0.036]), FUR, "head2")
    b.add("fbody", ell(p.w((0.037, 0.051, 0.357)), (0.045, 0.044, 0.046)), FUR, "head2"); b.add("frump", ell(p.w((0.046, 0.066, 0.334)), (0.045, 0.043, 0.041)), FUR, "head2")
    for i, e in enumerate((1, -1)):
        b.add(f"farm{i}", tube([p.w((e * 0.026, 0.004, 0.374)), p.w((e * 0.033, -0.032, 0.366))], [0.013, 0.0105]), FUR, "head6")
        h = p.w((e * 0.034, -0.047, 0.3625)); b.add(f"fhand{i}", outward(ell(h, (0.0098, 0.0110, 0.0080), sub=2)), PINK, "head6", fuse=False, surface="skin")
        q = np.array((0.044 + e * 0.025, 0.076, 0.313)); b.add(f"fleg{i}", ell(p.w(q), (0.019, 0.023, 0.023)), FUR, "head2")
        b.add(f"ffoot{i}", outward(tube([p.w(q + (0, 0.008, -0.012)), p.w(q + (e * 0.001, 0.013, -0.030)), p.w(q + (e * 0.002, 0.018, -0.045))], [0.0100, 0.0105, 0.0085], seg=9, per=3)), PINK, "head2", fuse=False, surface="skin")
    tail(b, "ftail", [p.w(q) for q in ((0.050, 0.096, 0.326), (0.061, 0.098, 0.300), (0.072, 0.086, 0.262), (0.082, 0.069, 0.222), (0.082, 0.066, 0.184), (0.074, 0.074, 0.150))], 0.0092, "head2")
    def back(a, z):
        t = np.clip((z - 0.347) / 0.054, -0.99, 0.99); g = np.sqrt(1 - t ** 2); return p.w(np.stack([0.043 - 0.006 * t + 0.045 * g * np.sin(a), 0.060 - 0.010 * t + 0.044 * g * np.cos(a), z], -1).reshape(-1, 3)).reshape(*np.shape(a), 3)
    tufts(b, m, "back", ((0, 0.350, 0.034, 0.0130),), back, "head2")
    b.paint(lambda P: 0.45 * inside(P[:, 2] - p.w((0, 0, 0.312))[2], 0.018), FURD); b.paint(lambda P: 0.6 * inside(np.linalg.norm(P - p.w((0.013, 0.024, 0.390)), axis=1) - 0.021, 0.013), FURD)
    tree = b.skin(0.0040); face(b, m, tree, "head6"); k = b.k
    lo, d = p.w((0.034, 0.046, 0.362)), m.h(m.hc) - p.w((0.034, 0.046, 0.362))
    def weigh(P, W, bi):
        t = smoothstep(0.30, 0.80, ((P - lo) @ d) / (d @ d)); W = np.zeros_like(W); W[:, bi["head6"]] = t; W[:, bi["head2"]] = 1 - t; return W
    k.weigh = weigh; b.build(voxel=0.0042, smooth=4, band=0.004, wband=0.02, name="rider")
    return m, tree


def add_eyes(b, E):
    ring = lambda x, y, r, q, n=20: [(x + r * math.cos(t), y + q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    F = []
    for m, tree in E:
        for s in (1, -1):
            p, n = on_ell(m.hc, m.hr, (s * 0.66, -0.90, 0.10)); f = so.Face(tree, m.h(p), m.d((n[0], n[1], n[2] * 0.6)), 1); f.x = f.x * s; F.append((m, s, f))
    def lay(state):
        for m, s, f in F:
            q = m.s * m.big * m.eye; a, h = 0.0122 * q, 0.0142 * q
            L = [(ring(0, 0, a, h, 26), INK, None, 0.0016), (ring(0.26 * a * s, 0.36 * h, 0.32 * a, 0.30 * h, 12), "#FFFFFF", None, 0.0028), (ring(-0.30 * a * s, -0.40 * h, 0.17 * a, 0.15 * h, 9), "#C9A6A6", None, 0.0028)]
            so.eye(b, f, "eye" + m.tag + "LR"[s > 0], state, L, (a * 1.12, h), INK, brow=(0.25, 0.45), bone=m.bone, line=0.36, fine=0.005)
    states(b, lay)


def squeakshire(src, out):
    k = Kit(src, coat="fur"); b = Bird(k); E = []; A, B = OLD; C, D, S = YOUNG
    H = {"a": (C.w((-0.030, -0.020, 0.196)) + (0, -0.012, 0), A.w((-0.074, -0.082, 0.128))), "b": (B.w((0.076, -0.080, 0.128)), D.w((0.066, -0.010, 0.196)) + (0.004, -0.010, 0)),
         "c": (C.w((0.052, -0.082, 0.132)), C.w((-0.046, -0.092, 0.128))), "d": (D.w((0.030, -0.094, 0.138)), D.w((-0.030, -0.094, 0.138))), "e": (S.w((0.050, -0.088, 0.135)), S.w((-0.050, -0.088, 0.135)))}
    H["b"] = (H["b"][0], D.w((0.075, -0.012, 0.190)))
    for m, v, nm in ((A, 0.0069, None), (B, 0.0069, "second"), (C, 0.0050, "third"), (D, 0.0046, "fourth"), (S, 0.0036, "fifth")):
        body(b, m, H[m.tag]); head(b, m, m.bone); tree = b.skin(v); face(b, m, tree, m.bone); E.append((m, tree))
        if m in OLD:
            scarf(b, m); tufts(b, m, "back", ((0, 0.092, 0.054, 0.0130),), rump(m), "body")
            tufts(b, m, "nape", ((0, 0.318, 0.044, 0.0130),), nape(m), m.bone)
            for i, (x, l) in enumerate(((-0.010, 0.022), (0.003, 0.030), (0.015, 0.020))):
                l *= 1.35 if m is A else 1.0; p = m.h((x, -0.028, 0.356)); b.add(m.tag + f"crown{i}", lick([p, p + m.d((x * 14, 0.1, 1)) * l * 0.5, p + m.d((x * 34, 0.6, 0.8)) * l], [0.0085, 0.0062, 0.0008], (0, 1, 0), 0.7), FUR, m.bone, fuse=False, surface="fur")
        if m is A:
            tail(b, "atail", [A.w((-0.010, 0.080, 0.032)), (-0.186, 0.092, 0.022), (-0.232, 0.044, 0.0155), (-0.224, -0.052, 0.0130), (-0.158, -0.148, 0.0120), (-0.030, -0.1980, 0.0115), (0.050, -0.2150, 0.0090), (0.100, -0.2170, 0.0060)], 0.0132)
        if m is B:
            tail(b, "btail", [B.w((0.010, 0.080, 0.032)), (0.176, 0.100, 0.022), (0.226, 0.050, 0.0155), (0.228, -0.046, 0.0130), (0.160, -0.138, 0.0130), (0.050, -0.1920, 0.0250), (-0.020, -0.2110, 0.0230), (-0.080, -0.2230, 0.0060)], 0.0132)
        if m is C:
            tail(b, "ctail", [C.w((-0.04, 0.02, 0.03)), (-0.118, -0.082, 0.011), (-0.128, -0.128, 0.008), (-0.082, -0.166, 0.007), (-0.036, -0.186, 0.005)], 0.0084)
        if m is D:
            tail(b, "dtail", [D.w((0.05, 0.02, 0.03)), (0.140, -0.080, 0.011), (0.150, -0.126, 0.008), (0.108, -0.166, 0.007), (0.062, -0.182, 0.005)], 0.0084)
        done(b, m, tree, v, nm)
    E.append(rider(b))
    add_eyes(b, E)
    k.export(out)


if __name__ == "__main__":
    squeakshire(*args())
