# Golbat (No. 42) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/golbat.py -- <the export's Golbat.glb> <out.glb>
# From its two pictures: a mouth that flies. The body is a tall blue bean and seven tenths of its height is one open black
# maw with four fangs, narrow slit eyes and two small ears pressed over it; wings half as wide again as it is tall, drawn as
# the picture draws them (an arm that bends up to the wrist, a long finger, mauve skin in three bays); feet like hammers.
# The body is one surface written round the mouth's rim, so its lip is exact; the wings are traced in the picture's pixels.
# golbat(src, out, fangs=1.0): the fangs' size (the female's are smaller, golbatf.py). Crobat takes Wing from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, inside, smoothstep, unit, spline, outward, srgb, args, sibling

G = sibling("gabite")
g, ramp, claw, share, over, eyes5 = G.g, G.ramp, G.claw, G.share, G.over, G.eyes5
cutout = sibling("totemsight").cutout

BLUE, BLUELT, BLUEDK = "#1398D6", "#3DB6EC", "#0A6CA3"
SKIN, SKINLT, SKINDK = "#AC94DE", "#C2AEF0", "#8469BC"
BLACK, DEEP, INK = "#0A090D", "#191720", "#10131C"
FANG = [(0, "#C9CCD6"), (0.3, "#E8E9EE"), (1, "#F2F2F4")]


class Wing:
    """A bat's wing traced in a picture's pixels: root the pixel its arm leaves the body at and O that place in the model,
    q metres a pixel across and up, back the degrees its plane is swept back, cup how far its tip comes forward again."""

    def __init__(self, b, bone, root, O, q, up=None, back=8.0, cup=0.05, sides=(1, -1)):
        a = math.radians(back); self.b, self.bone, self.root, self.O, self.q, self.up = b, bone, np.array(root, float), np.array(O, float), q, up or q
        self.e, self.n, self.cup, self.sides = np.array([math.cos(a), math.sin(a), 0]), np.array([math.sin(a), -math.cos(a), 0]), cup, sides

    def at(self, X, Y, off=0.0):
        X, Y = np.asarray(X, float), np.asarray(Y, float); u, v = np.abs(X - self.root[0]) * self.q, (self.root[1] - Y) * self.up
        return self.O + u[..., None] * self.e + v[..., None] * np.array([0, 0, 1.0]) + (self.cup * (u / 0.5) ** 2 + 0.0 * v + np.asarray(off))[..., None] * self.n

    def _both(self, name, V, F, C, **kw):
        for s in self.sides:
            self.b.add(name + ("R" if s > 0 else "L"), (V, F) if s > 0 else (V * (-1, 1, 1), [f[::-1] for f in F]), None, self.bone.format(s="R" if s > 0 else "L"), tint=C, fuse=False, **kw)

    def skin(self, name, O, rays, colours, thick=0.008, fine=11.0):
        """The membrane: its whole outline in pixels, and the folds in it (lines from the wrist) that shade it: each bay
        swells between its folds and lies darkest along them."""
        V, F = cutout(lambda X, Y, l: self.at(X, Y, l), O, thick / 2, thick, fine); n = len(V)
        X = (np.abs((V - self.O) @ self.e)) / self.q; Y = self.root[1] - (V[:, 2] - self.O[2]) / self.up; X = self.root[0] + X * self.way(O); d = np.full(n, 1e9); sd = np.zeros(n)
        for A, B in rays:
            A, B = np.array(A, float), np.array(B, float); s = B - A; t = np.clip(((np.stack([X, Y], 1) - A) @ s) / (s @ s), 0, 1); k = np.stack([X, Y], 1) - A - t[:, None] * s; r = np.linalg.norm(k, axis=1); m = r < d; d[m] = r[m]; sd[m] = np.sign(k[m] @ np.array([-s[1], s[0]]))
        w = np.clip(d / 34, 0, 1); V = V + (0.02 * np.sin(np.clip(d / 60, 0, 1) * math.pi / 2))[:, None] * self.n * -1
        self._both(name, V, F, ramp(w * 0.62 + 0.19 * (sd > 0) + 0.0 * w, [(0, colours[0]), (0.3, colours[1]), (0.8, colours[2])]), surface="skin")

    def way(self, O):
        return 1.0 if np.mean([p[0] for p in O]) > self.root[0] else -1.0

    def arm(self, name, P, radii, colours, off=0.0, seg=14, per=5):
        """The arm and its long finger: a round limb along the picture's line."""
        L = self.at(*np.array(P, float).T, np.full(len(P), off)); V, F = outward(tube(L, radii, seg=seg, per=per)); S = spline(L, n=80); j = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); n = V - S[j]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        self._both(name, V, F, ramp(n[:, 2] * 0.5 + 0.5, [(0, colours[0]), (0.45, colours[1]), (1, colours[2])]), surface="skin")


def ease_root(ob, bones, x0, x1):
    """The wing's root goes with the body and gives way to the wing's bone from x0 to x1 aside, so that no corner of the skin
    swings into the body as the wings beat."""
    G_ = {ob.vertex_groups[n].index: ob.vertex_groups[n] for n in bones}; B = ob.vertex_groups["body"]
    for v in ob.data.vertices:
        for q in list(v.groups):
            if q.group in G_:
                w, t = q.weight, float(smoothstep(x0, x1, abs(v.co.x)))
                if t < 1:
                    G_[q.group].add([v.index], w * t, "REPLACE"); B.add([v.index], w * (1 - t), "ADD")


# ---- the body: the bean and its maw as one surface, ring by ring from the back's pole to the rim and on into the throat ----------
C, R = np.array([0, 0.0, 0.452]), np.array([0.174, 0.155, 0.294])
MOUTH = [(0, 0.178), (0.06, 0.178), (0.105, 0.163), (0.128, 0.118), (0.135, 0.045), (0.134, -0.04), (0.122, -0.12), (0.094, -0.18), (0.05, -0.214), (0, -0.224)]


def egg(d):
    """The bean's skin along directions from its middle (N x 3): squarer than an ellipsoid, a little fuller below."""
    d = d / np.linalg.norm(d, axis=-1, keepdims=True); k = 2.7; r = 1 / (np.abs(d / R) ** k).sum(-1) ** (1 / k); P = d * r[..., None]
    return P * np.stack([1 - 0.1 * P[..., 2] / R[2], np.ones_like(r), np.ones_like(r)], -1)


def add_body(b, n=72):
    O = np.array(MOUTH + [(-x, z) for x, z in MOUTH[-2:0:-1]], float); O = spline([(x, z, 0) for x, z in O], closed=True, n=n)[:, :2]
    y = np.array([egg(np.array([x, -0.2, z]))[1] for x, z in O]); rim = np.stack([O[:, 0], np.zeros(n), O[:, 1]], 1)
    lo = np.full(n, 0.3)                                                                          # where the rim's line meets the bean's front
    for i, (x, z) in enumerate(O):
        q = np.clip(1 - np.abs(x / (R[0] * (1 - 0.1 * z / R[2]))) ** 2.7 - np.abs(z / R[2]) ** 2.7, 1e-4, 1); lo[i] = -R[1] * q ** (1 / 2.7)
    rim[:, 1] = lo; mid = np.array([0, -0.055, -0.01]); back = np.array([0, 1.0, 0]); rows, cols = [], []
    d = rim / np.linalg.norm(rim, axis=1, keepdims=True); w0 = np.arccos(np.clip(d @ back, -1, 1)); side = d - np.outer(d @ back, back); side /= np.linalg.norm(side, axis=1, keepdims=True)
    for t in np.linspace(0.02, 1, 40):
        a = (w0 * t)[:, None]; P = egg(back * np.cos(a) + side * np.sin(a)); rows.append(P); up = P[:, 2] / R[2]
        cols.append(ramp(0.5 + 0.42 * up - 0.24 * (P[:, 1] / R[1]), [(0, BLUEDK), (0.45, BLUE), (1, BLUELT)]))
    inn = np.array([0, -0.0, -0.01]) - rim; inn[:, 1] = 0; inn /= np.linalg.norm(inn, axis=1, keepdims=True); f = np.array([0, -1.0, 0]); lip = 0.0135
    for a, col in ((30, BLUELT), (70, BLUELT), (110, BLUE), (150, BLUE), (178, BLUEDK)):                 # the rolled lip
        q = math.radians(a); rows.append(rim + inn * lip * (1 - math.cos(q)) * 0.9 + f * lip * math.sin(q) + (0, 0.0, 0)); cols.append(np.tile(srgb(col), (n, 1)))
    edge = rows[-1]
    for s, dep, col in ((0.995, 0.004, BLACK), (0.985, 0.03, BLACK), (0.93, 0.085, BLACK), (0.8, 0.14, BLACK), (0.66, 0.165, DEEP), (0.4, 0.18, DEEP), (0.02, 0.185, DEEP)):
        P = edge.copy(); c = np.array([0, 0, -0.015]); P[:, 0] *= s; P[:, 2] = c[2] + (P[:, 2] - c[2]) * s; P[:, 1] = np.minimum(np.maximum(edge[:, 1] + dep, -0.13 + dep), 0.1); rows.append(P); cols.append(np.tile(srgb(col), (n, 1)))
    V = np.concatenate(rows) + C; K = np.concatenate(cols); m = len(rows); F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(m - 1) for j in range(n)] + [list(range(n))[::-1], [(m - 1) * n + j for j in range(n)]]
    V, F = outward((V, F)); b.add("bean", (V, F), None, "body", tint=K, fuse=False, surface="fur")
    b.add("core", ell(C + (0, 0.1, 0), (0.03, 0.02, 0.03), sub=2), BLUE, "body")                   # what the kit needs fused, out of sight
    W = np.zeros((len(V), len(b.k.bones))); W[:, b.k.bones.index("body")] = 1; return V, F, W, rim + C


def add_fangs(b, rim, size):
    for s in (1, -1):
        for x, up, L, r in ((0.084, True, 0.088, 0.02), (0.068, False, 0.09, 0.0215)):
            c = rim[np.argmin(np.abs(rim[:, 0] - x * s) + 9 * ((rim[:, 2] > C[2]) != up))]; z = -1 if up else 1; p = c + (0, -0.002, 0.012 * z)
            sh, t = claw([p - (0, 0, z * 0.008), p + (0, -0.004, z * L * size * 0.3), p + (-0.003 * s, 0.0, z * L * size * 0.68), p + (-0.006 * s, 0.01, z * L * size)], r * (0.5 + 0.5 * size), FANG, seg=12); b.add(f"fang{s}{up}", sh, None, "body", tint=t, fuse=False, surface="shell")


def add_ears(b):
    for s in (1, -1):
        p = C + (0.105 * s, 0.022, 0.245); X = [(-0.045, -0.02), (0.05, -0.05), (0.02, 0.062)]; t = 0.017
        P = [p + (x * s, dy, z) for x, z in X[:2] for dy in (-0.022, 0.03)] + [p + (0.022 * s, 0.004, 0.078)]
        V, F = hull(P); e = "ear" + ("R" if s > 0 else "L"); b.add("ear" + e, (V, F), BLUE, e, fuse=False, surface="fur")
        q = p + (0, -0.0245, 0.0); b.add("lining" + e, hull([q + (-0.02 * s, 0.001, 0.0), q + (0.03 * s, 0.001, -0.02), q + (0.017 * s, 0.0145, 0.05), q + (0.008 * s, 0.013, 0.0)]), SKIN, e, fuse=False, surface="skin")


def add_feet(b):
    """Each a short shank out of the flank and across its end a long foot."""
    for s, t, a in ((1, "R", 30), (-1, "L", -10)):
        h = C + (0.09 * s, -0.02, -0.225); k = C + (0.176 * s, -0.045, -0.232); q = math.radians(a); d = np.array([math.sin(q) * 0.9, -0.25, math.cos(q)]); d = unit(d[0] * 1.0, d[1], d[2])
        b.add("shank" + t, outward(tube([h, (h + k) / 2 + (0, 0, 0.012), k], [0.026, 0.021, 0.02], seg=12, per=4)), BLUE, "leg" + t, fuse=False, surface="fur")
        V, F = outward(tube([k - d * 0.09, k - d * 0.03 + (0.004 * s, 0, 0), k + d * 0.03 + (0.004 * s, 0, 0), k + d * 0.095], [0.019, 0.0205, 0.0205, 0.018], seg=14, per=4)); b.add("foot" + t, (V, F), None, "leg" + t, tint=ramp((V[:, 2] - k[2]) / 0.2 + 0.5, [(0, BLUEDK), (0.5, BLUE), (1, BLUELT)]), fuse=False, surface="fur")


def add_wings(b):
    w = Wing(b, "wing{s}", (250, 303), C + (0.155, 0.03, 0.075), 0.00192, up=0.0022, back=10, cup=0.055)
    O = [(296, 188), (350, 146), (400, 116), (450, 95), (500, 83), (474, 113), (452, 142), (440, 168), (436, 195), (438, 222), (446, 252), (457, 281), (420, 306), (396, 330), (374, 357), (350, 395), (335, 377), (318, 366), (300, 360), (280, 362), (262, 368), (240, 378), (246, 340), (250, 306), (276, 298), (296, 272), (299, 235)]
    w.skin("web", O, [((296, 188), (457, 281)), ((296, 188), (350, 395)), ((296, 188), (250, 306))], (SKINDK, SKIN, SKINLT))
    w.arm("arm", [(236, 303), (262, 302), (284, 290), (297, 268), (299, 235), (295, 205), (296, 187)], [0.0235, 0.0225, 0.0215, 0.0205, 0.0195, 0.0195, 0.021], (BLUEDK, BLUE, BLUELT)); w.arm("finger", [(294, 190), (320, 166), (350, 143), (400, 112), (450, 92), (500, 82)], [0.021, 0.0195, 0.0175, 0.014, 0.0105, 0.004], (BLUEDK, BLUE, BLUELT))


EYE = [(-1.0, -0.28), (-0.4, 0.22), (0.2, 0.55), (0.72, 0.88), (1.0, 1.0), (0.96, 0.3), (0.72, -0.38), (0.2, -0.86), (-0.3, -0.9), (-0.72, -0.68)]


def look(u, v):
    c = np.tile(srgb("#F3F3F1"), (len(u), 1)); m = inside(np.abs(u - 0.02) / 0.1 - 1, 0.25)[:, None]; return c * (1 - m) + srgb(INK) * m


def golbat(src, out, fangs=1.0):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    V, F, W, rim = add_body(b); add_fangs(b, rim, fangs); add_ears(b); add_feet(b); add_wings(b)
    ob = b.build(voxel=0.008, smooth=2); ease_root(ob, ("wingR", "wingL"), 0.15, 0.3); k.surfaces["bean"] = (V, F, W)
    P = [C + (0.079 * s, -0.12, 0.2325) for s in (1, -1)]; N = [unit(0.3 * s, -1, 0.42) for s in (1, -1)]
    eyes5(b, "bean", list(zip(P, N)), (0.05, 0.027), EYE, look, "#2BA9E2", INK, rim=INK, rimwide=1.17, cut=(0.16, 0.42), shut=0.92, lw=0.24, bone="body")
    k.export(out)


if __name__ == "__main__":
    golbat(*args())
