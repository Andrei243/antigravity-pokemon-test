# Charizard (No. 6) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/charizard.py -- <the export's Charizard.glb> <out.glb>
# From its two pictures: a dragon standing its ground. A deep belly in cream between great bent thighs, a long neck and a proud
# head lifted to one side, horns swept back; two wings as wide as it is tall, a thick arm with a thumb and long bent fingers
# round a blue skin; lean arms with open hands; and a heavy tail that lies in a curve behind it to a flame at its right.
# It is turned at rest to the front camera (Turn), which so has the pictures' own view of it, and the back camera the wings.
# For others: Turn (a Titan that stands turned, its head turned again upon that), web (a wing's skin of two colours), fire.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, boxy, inside, smoothstep, unit, srgb, outward, args, sibling

nk = sibling("nidoking"); gb = sibling("golbat"); rh = nk.rh; ramp = nk.ramp
HIDE, HIDELT, HIDEDK = "#EE8420", "#F9A23C", "#BF5C10"
CREAM, CREAMDK, BLUE, BLUELT, BLUEDK, WINGBACK, INK = "#F6E08C", "#D4B458", "#17707F", "#23889A", "#0E4E5C", "#D2701A", "#1B171C"
CLAW = [(0, "#C9CCD2"), (0.4, "#DFE2E7"), (1, "#EFF1F4")]
Q, X0, Y0 = 0.0021, 262.0, 498.0


class Turn(nk.Titan):
    """Everything is laid in the figure's own frame, front to -Y, and stands turned by about degrees toward the front camera."""
    hide = HIDE; about = 31.5

    def __init__(self, k):
        super().__init__(k); a = math.radians(self.about); self.Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); self.base = (self.Z, np.zeros(3), 1.0, np.zeros(3)); self.M = self.base

    def look(self, pivot, yaw=0.0, pitch=0.0, size=1.0, roll=0.0, move=(0, 0, 0)):
        a, p, r = map(math.radians, (yaw, pitch, roll)); X = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]]); Y = np.array([[math.cos(r), 0, math.sin(r)], [0, 1, 0], [-math.sin(r), 0, math.cos(r)]])
        W = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); c = np.array(pivot, float); self.held = (self.Z @ W @ X @ Y, c, size, self.Z @ (c + np.array(move, float))); self.M = self.held

    def ahead(self):
        self.M = self.base

    def out(self, V):
        R, c, s, o = self.M; return ((np.asarray(V, float) - c) * s) @ R.T + o

    def back(self, P):
        R, c, s, o = self.M; return ((np.asarray(P, float) - o) @ R) / s + c


def px(X, Y, y=0.0):
    return ((X - X0) * Q, y, (Y0 - Y) * Q)


def add_body(b):
    A = lambda n, s, bone="body", **kw: b.add(n, s, HIDE, bone, **kw)
    A("belly", ell((0, -0.03, 0.215), (0.15, 0.14, 0.17))); A("trunk", ell((0, 0.0, 0.31), (0.128, 0.122, 0.15))); A("chest", ell((0, 0.01, 0.405), (0.112, 0.092, 0.085)))
    A("neck", tube([(0, 0.015, 0.42), (0.008, 0.012, 0.52), (0.012, 0.0, 0.62), (0.002, -0.025, 0.71)], [0.088, 0.054, 0.045, 0.047], seg=24), bone="head")
    A("thigh", ell((0.172, -0.02, 0.165), (0.088, 0.115, 0.112), rot=(0, -14, -14)), bone="leg{s}", mirror=True); A("shin", tube([(0.198, -0.04, 0.12), (0.212, -0.045, 0.075), (0.214, -0.055, 0.05)], [0.068, 0.05, 0.046]), bone="leg{s}", mirror=True)
    A("foot", ell((0.217, -0.092, 0.036), (0.058, 0.08, 0.036), rot=(0, 0, 12), deform=boxy(2.4)), bone="leg{s}", mirror=True)
    A("shoulder", ell((0.1, -0.015, 0.435), (0.05, 0.055, 0.05)), bone="arm{s}", mirror=True); A("arm", tube([(0.1, -0.015, 0.44), (0.162, -0.025, 0.442), (0.205, -0.045, 0.425), (0.225, -0.085, 0.375), (0.232, -0.11, 0.345)], [0.042, 0.034, 0.033, 0.028, 0.034], seg=18), bone="arm{s}", mirror=True)
    for i, (x, y, z) in enumerate(((-0.05, -0.02, -0.052), (0.004, -0.04, -0.07), (0.056, -0.012, -0.045))):
        A(f"finger{i}", tube([(0.232, -0.112, 0.34), (0.232 + x * 0.6, -0.112 + y * 0.7, 0.34 + z * 0.55), (0.232 + x, -0.112 + y, 0.34 + z)], [0.0205, 0.0175, 0.0145], seg=12), bone="arm{s}", mirror=True)
    A("tail", tube([(0, 0.05, 0.17), (-0.13, 0.15, 0.135), (-0.255, 0.21, 0.112), (-0.3, 0.29, 0.1), (-0.2, 0.36, 0.085), (-0.02, 0.365, 0.07), (0.17, 0.31, 0.062), (0.295, 0.21, 0.085), (0.36, 0.11, 0.15), (0.38, 0.05, 0.215)], [0.125, 0.112, 0.1, 0.09, 0.078, 0.066, 0.052, 0.038, 0.024, 0.011], seg=24), bone="tail")


def add_claws(b):
    for s, t in ((1, "R"), (-1, "L")):
        for i, q in enumerate((-0.036, 0.002, 0.04)):
            nk.talon(b, f"toe{t}{i}", "leg" + t, ((0.228 + q) * s, -0.158 + 0.4 * abs(q), 0.027), ((0.2 + q * 7) * s, -1, -0.1), 0.05, 0.0165, stops=CLAW)
        for i, (x, y, z) in enumerate(((-0.05, -0.02, -0.052), (0.004, -0.04, -0.07), (0.056, -0.012, -0.045))):
            nk.talon(b, f"claw{t}{i}", "arm" + t, ((0.232 + x) * s, -0.112 + y, 0.34 + z), (x * s, y - 0.01, z), 0.024, 0.0095, stops=CLAW)


# ---- the wings, traced on the picture's right one --------------------------------------------------------------------------
SKIN = [(300, 286), (322, 264), (350, 249), (376, 214), (396, 186), (420, 187), (472, 215), (505, 279), (493, 353), (481, 318), (462, 294), (440, 287), (420, 298), (408, 314), (399, 332), (385, 316), (362, 310), (342, 315), (322, 334), (310, 318)]
RAYS = [((394, 182), (400, 330)), ((394, 182), (489, 344)), ((394, 182), (322, 332)), ((394, 182), (300, 284))]


def web(b, W, name, O, rays, front, back, thick=0.01, fine=10.0):
    """A wing's skin in one closed sheet: front its three tones from fold to bay on the face to the viewer, back those behind."""
    V, F = gb.cutout(lambda X, Y, l: W.at(X, Y, l), O, thick / 2, thick, fine); n = len(V); u = (V - W.O) @ W.e; side = (V - W.O) @ W.n - W.cup * (u / 0.5) ** 2 > 0
    P = np.stack([W.root[0] + u / W.q * W.way(O), W.root[1] - (V[:, 2] - W.O[2]) / W.up], 1); d = np.full(n, 1e9)
    for A, E in rays:
        A, E = np.array(A, float), np.array(E, float); s = E - A; t = np.clip(((P - A) @ s) / (s @ s), 0, 1); d = np.minimum(d, np.linalg.norm(P - A - t[:, None] * s, axis=1))
    w = np.clip(d / 30, 0, 1); V = V - (0.022 * np.sin(np.clip(d / 55, 0, 1) * math.pi / 2))[:, None] * W.n; T = [(0, 0), (0.35, 1), (1, 2)]
    C = np.where(side[:, None], ramp(w, [(a, front[i]) for a, i in T]), ramp(w, [(a, back[i]) for a, i in T])); W._both(name, V, F, C, surface="skin")


def add_wings(b):
    W = gb.Wing(b, "wing{s}", (300, 286), (0.05, 0.075, 0.425), Q * 0.955, back=6.0, cup=0.045); tone = (HIDEDK, HIDE, HIDELT)
    web(b, W, "web", SKIN, RAYS, (BLUEDK, BLUE, BLUELT), ("#A95410", WINGBACK, "#E08A34"))
    W.arm("limb", [(292, 296), (322, 262), (350, 247), (376, 212), (394, 180)], [0.034, 0.027, 0.023, 0.022, 0.024], tone); W.arm("thumb", [(394, 184), (396, 168), (389, 153)], [0.022, 0.014, 0.0095], tone)
    W.arm("finger", [(392, 182), (420, 185), (465, 219), (497, 279), (489, 350)], [0.021, 0.018, 0.0165, 0.014, 0.002], tone, seg=14, per=7)
    W.arm("strut", [(394, 184), (405, 255), (400, 334)], [0.015, 0.011, 0.002], tone, off=0.0)


# ---- the head --------------------------------------------------------------------------------------------------------------
HC = np.array([0.0, -0.075, 0.735])


def lip(x, y):
    """The mouth's line: up over the snout's tip, down at the fang, up again to its corner."""
    t = y - HC[1]; return HC[2] - 0.028 + np.interp(t, [-0.17, -0.13, -0.09, -0.03, 0.02], [0.006, 0.004, -0.005, -0.006, 0.012])


def add_head(b):
    A = lambda n, s, c=HIDE, **kw: b.add(n, s, c, "head", **kw)
    b.look((0, -0.03, 0.7), yaw=-34, pitch=-9, size=1.34, move=(0, 0, 0.012))
    A("skull", ell(HC + (0, 0.0, 0.006), (0.062, 0.074, 0.055), deform=boxy(2.2))); A("snout", tube([HC + (0, -0.03, -0.004), HC + (0, -0.09, -0.008), HC + (0, -0.14, -0.006)], [0.052, 0.043, 0.033], seg=22)); A("tip", ell(HC + (0, -0.15, -0.002), (0.034, 0.024, 0.026)))
    A("jaw", tube([HC + (0, 0.015, -0.045), HC + (0, -0.055, -0.05), HC + (0, -0.12, -0.034)], [0.052, 0.042, 0.027], seg=22)); A("cheek", ell(HC + (0.038, 0.0, -0.028), (0.03, 0.05, 0.036)), mirror=True)
    A("nose", ell(HC + (0.015, -0.152, 0.018), (0.013, 0.016, 0.011)), mirror=True); A("brow", tube([HC + (0.02, -0.082, 0.03), HC + (0.044, -0.05, 0.044), HC + (0.057, 0.0, 0.044)], [0.009, 0.0145, 0.012]), mirror=True)
    A("horn", tube([HC + (0.036, 0.03, 0.03), HC + (0.05, 0.085, 0.036), HC + (0.058, 0.145, 0.018)], [0.027, 0.019, 0.0085], seg=14), mirror=True)
    b.ahead()


def add_mouth(b, tree):
    L = []
    for a in np.linspace(-1.9, 1.9, 45):
        d = np.array([math.sin(a), -math.cos(a), 0]); c = np.array([0, HC[1] - 0.06, 0]); z = lip(0, HC[1] - 0.15)
        for _ in range(4):
            p, n = nk.hit(tree, c + d * 0.4 + (0, 0, z), -d); z = float(lip(p[0], p[1]))
        L.append(p)
    b.add("mouth", outward(tube(L, [0.0026 * min(1, 0.3 + min(i, 44 - i) / 5) for i in range(45)], seg=8, per=1)), "#6A2F0C", "head", fuse=False)
    for s in (1, -1):
        p, n = nk.hit(tree, HC + (0.4 * s, -0.112, -0.034), (-s, 0, 0)); o = np.array([s, -0.15, 0]); b.add(f"fang{s}", outward(tube([p + (0, 0, 0.004), p + o * 0.004 - (0, 0, 0.008), p + o * 0.003 - (0, 0, 0.022)], [0.0085, 0.007, 0.0008], seg=10, per=3)), "#EFF0F2", "head", fuse=False, surface="shell")
        p, n = nk.hit(tree, HC + (0.016 * s, -0.5, 0.02), (0, 1, 0)); b.add(f"nostril{s}", ell(p, (0.0055, 0.0045, 0.004), sub=2), "#4A2008", "head", fuse=False)


def fire(b, bone, at, q, O, core, mid, tones, name="flame", up=(0, 0, 1.0), glow=(0.5, 0.18, 0.04), thick=0.036):
    """A flame from its outline in pixels: one thick pad with a paler heart, broad to the front and to the back camera."""
    at = np.array(at, float); O = np.array(O, float); c = O[np.argmax(O[:, 1])]
    for i, x in enumerate(((1.0, 0, 0),)):
        x = np.array(x); n = np.cross(x, up); f = lambda u, v, l, x=x, n=n: at + np.outer((np.ravel(u) - c[0]) * q * (1 if x[0] else 0.75), x) - np.outer((np.ravel(v) - c[1]) * q, up) + np.outer(np.broadcast_to(l, np.shape(u)).ravel(), n)
        (V, F), C = nk.fr.cushion(f, O, tones[0], fields=[(mid, tones[1]), (core, tones[2])], thick=thick, edge=0.0, round_=22.0, step=6.0); b.add(f"{name}{i}", outward((V, F)), None, bone, tint=C, fuse=False, glow=glow, surface="skin")


FLAME = [(444, 396), (430, 388), (427, 368), (434, 346), (433, 322), (440, 334), (444, 292), (456, 318), (466, 336), (472, 326), (482, 352), (478, 376), (466, 394), (454, 402)]
FLAMEMID = [(445, 394), (433, 386), (431, 370), (438, 352), (446, 340), (452, 330), (461, 346), (472, 360), (473, 376), (463, 391), (454, 400)]
FLAMECORE = [(446, 392), (437, 384), (436, 374), (444, 366), (452, 356), (460, 368), (467, 376), (461, 388), (454, 397)]
EYE = [(-1.0, -0.4), (-0.55, 0.1), (0.1, 0.42), (0.95, 0.72), (1.0, 0.0), (0.7, -0.6), (0.0, -0.85), (-0.65, -0.78)]


def look(u, v):
    c = np.tile(srgb("#F1F2F4"), (len(u), 1)); d = np.hypot((u + 0.18) / 0.42, (v + 0.12) / 0.66); c[d < 1] = srgb("#2E7DA6"); c[d < 0.58] = srgb(INK); c[np.hypot((u - 0.02) / 0.14, (v - 0.16) / 0.17) < 1] = 1.0
    return c


def charizard(src, out):
    k = Kit(src, coat="skin"); b = Turn(k); add_body(b); add_claws(b); add_wings(b); add_head(b)
    b.paint(lambda P: 0.55 * smoothstep(0.16, 0.0, P[:, 2]), HIDEDK); b.paint(lambda P: 0.5 * smoothstep(0.4, 0.75, P[:, 2]), HIDELT)
    pale = lambda P: inside(np.hypot(P[:, 0] / 0.128, (P[:, 2] - 0.215) / np.where(P[:, 2] > 0.215, 0.158, 0.15)) - 1, 0.045) * (P[:, 1] < 0)
    on = ["belly", "trunk", "chest"]; b.paint(pale, CREAM, on=on); b.paint(lambda P: 0.55 * pale(P) * smoothstep(0.2, 0.06, P[:, 2]), CREAMDK, on=on)
    b.paint(lambda P: 0.95 * inside(P[:, 2] - np.interp(P[:, 0], [-0.3, 0, 0.2, 0.3, 0.38, 0.41], [0.062, 0.04, 0.04, 0.075, 0.155, 0.235]), 0.006) * (P[:, 1] > 0.1), CREAMDK, on=["tail"])
    fire(b, "flame", (0.382, 0.045, 0.202), Q * 1.05, FLAME, FLAMECORE, FLAMEMID, ("#E8401C", "#F5921E", "#FBD93A"))
    b.again(); add_mouth(b, nk.head_tree(b)); b.ahead(); ob = b.form(voxel=0.0078, smooth=4, band=0.006, wband=0.035)
    b.again(); b.eyes(HC + (0.053, -0.052, 0.014), unit(0.85, -0.6, 0.12), (0.024, 0.0185), EYE, look, "#F39230", cut=(0.12, 0.5), shut=1.0, lw=0.24, rimwide=1.2)
    k.export(out)


if __name__ == "__main__":
    charizard(*args())
