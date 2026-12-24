# Scizor (No. 212) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/scizor.py -- <the export's Scizor.glb> <out.glb>
# From its two pictures: Scyther recast in red steel (scyther.py lends its helpers). A head like a crown of three points that
# narrows to the chin, yellow eyes hard in its lower edge; pauldrons, a tight waist, a pointed abdomen with a grey chevron
# breastplate; rods for thighs and shins like spindles on one white claw; and two pincers, each larger than the head, with a
# ragged jaw, a dark throat and a false yellow eye on its cheeks: the right one held up and open, the left one shut and low.
# scizor(src, out, belly=1.0): the abdomen's size (the female's is larger, scizorf.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, inside, smoothstep, unit, spline, outward, srgb, args, sibling

S_ = sibling("scyther")
g, ramp, claw, share, over, eyes5, fin, ringed, Place, follow = S_.g, S_.ramp, S_.claw, S_.share, S_.over, S_.eyes5, S_.fin, S_.ringed, S_.Place, S_.follow

RED, REDLT, REDDK, SEAM = "#CF2B35", "#EC4650", "#95202A", "#5E121B"
STEEL, STEELLT, STEELDK, INK = "#4A5056", "#666D74", "#2F3338", "#17161B"
WHITE = [(0, "#BFC3C9"), (0.3, "#E4E6E9"), (1, "#F1F2F3")]
GLASS = ["#93A9B1", "#B3C6CC", "#CBDADE"]
YELLOW = "#F2BE16"

HC, YAW, PITCH = np.array([0.0, -0.075, 0.625]), -13, -6
#            hip, the pad's middle, knee, foot
LEGS = {1: [(0.055, 0.02, 0.36), (0.104, 0.0, 0.352), (0.172, -0.02, 0.232), (0.262, -0.01, 0.045)], -1: [(-0.055, 0.015, 0.36), (-0.104, -0.02, 0.355), (-0.176, -0.085, 0.245), (-0.228, -0.12, 0.045)]}


def add_body(b, belly):
    A = lambda n, s, c=RED, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("thorax", ell((0, 0.0, 0.485), (0.07, 0.062, 0.062))); A("yoke", ell((0, 0.004, 0.53), (0.078, 0.055, 0.042)))
    A("neck", tube([(0, -0.012, 0.53), (0, -0.045, 0.6)], [0.036, 0.036]), STEEL, bone="head"); A("waist", tube([(0, 0.008, 0.45), (0, 0.006, 0.405)], [0.042, 0.042]))
    A("pad", ell((0.102, -0.004, 0.532), (0.05, 0.056, 0.06), rot=(0, 18, 0)), mirror=True)
    a = math.radians(17); ax = np.array([0, math.sin(a), -math.cos(a)]); top = np.array([0, 0.0, 0.425]); L = 0.13 * belly; c = top + ax * L; w = 1 + 0.75 * (belly - 1)
    def egg(V):
        V = V.copy(); z = V[:, 2]; k = 1 - 0.1 * z - 0.42 * np.clip(-z - 0.1, 0, 1) ** 1.6; V[:, 0] *= k; V[:, 1] *= k; return V
    A("abdomen", ell(c, (0.092 * w, 0.082 * w, L), rot=(17, 0, 0), deform=egg))
    b.paint(lambda P: 0.55 * smoothstep(0.02, 0.08, P[:, 1] + 0.25 * (P[:, 2] - 0.4)), REDDK, on=["thorax", "abdomen", "yoke", "waist"]); b.paint(lambda P: 0.5 * inside(P[:, 2] - c[2] + 0.03, 0.06), REDDK, on=["abdomen"]); b.paint(lambda P: 0.45 * smoothstep(0.54, 0.585, P[:, 2]), REDLT, on=["pad"])
    # the grey: a wedge down the breast and the plate over the abdomen, a point down its middle
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.462, 0.52, 0.56, 0.6], [0.0, 0.026, 0.034, 0.036]), 0.005) * (P[:, 1] < -0.02), STEEL, on=["thorax", "yoke", "neck", "pad"])
    low = lambda x: c[2] - 0.028 * belly + 0.82 * np.abs(x)
    b.paint(lambda P: inside(low(P[:, 0]) - P[:, 2], 0.005) * inside(P[:, 2] - 0.415 - 0.1 * np.abs(P[:, 0]), 0.005) * (P[:, 1] < 0.03), STEEL, on=["abdomen", "waist"])
    return c, low


def add_seams(b, tree, low):
    for i, up in enumerate((0.036, 0.07)):
        P = []
        for x in np.linspace(-0.062, 0.062, 21):
            h = tree.ray_cast(S_.Vector((x, -0.4, low(x) + up)), S_.Vector((0, 1, 0)))
            if h[0] is not None:
                P.append(np.array(h[0]))
        b.add(f"chevron{i}", outward(tube(P, np.r_[0.0008, np.full(len(P) - 2, 0.0032), 0.0008], seg=6, per=1)), STEELDK, "body", fuse=False)


def add_legs(b):
    for s, (H, T, K, F) in LEGS.items():
        t = "R" if s > 0 else "L"; H, T, K, F = [np.array(p) for p in (H, T, K, F)]; A = lambda n, sh, c=RED, **kw: b.add(n + t, sh, c, "leg" + t, **kw)
        A("hip", tube([H, T], [0.038, 0.04])); A("cap", ell(T + (0.008 * s, 0, 0.004), (0.054, 0.05, 0.043), rot=(0, 14 * s, 0))); A("rod", tube([T, (T + K) / 2, K, K + (F - K) * 0.12], [0.028, 0.0195, 0.0175, 0.02], seg=18))
        d = F - K; n = np.array([0.012 * s, 0.022, 0]); A("shin", tube([K + d * 0.02, K + d * 0.25 + n, K + d * 0.55 + n * 1.2, K + d * 0.82 + n * 0.5, F + (0, 0, 0.004)], [0.017, 0.043, 0.056, 0.047, 0.026], seg=24))
        e = unit(0.5 * s, -0.7, -0.35); p = F + e * 0.012; sh, c = claw([p - e * 0.02, p + e * 0.014, p + e * 0.042 - (0, 0, 0.004), F + (0.034 * s, -0.052, -0.042)], 0.0215, WHITE); b.add("claw" + t, sh, None, "leg" + t, tint=c, fuse=False, surface="shell")
        e = unit(-0.1 * s, 0.9, -0.3); p = F + e * 0.02; sh, c = claw([p - e * 0.01, p + e * 0.018, F + (0, 0.058, -0.036)], 0.0135, WHITE); b.add("spur" + t, sh, None, "leg" + t, tint=c, fuse=False, surface="shell")
    b.paint(lambda P: 0.55 * inside(P[:, 2] - 0.08, 0.05), REDDK, on=["shin"]); b.paint(lambda P: 0.4 * np.exp(-((P[:, 2] - 0.17) / 0.05) ** 2) * (P[:, 1] < -0.0), REDLT, on=["shin"])


def add_head(b):
    h = Place(b, HC, g=1.12, yaw=YAW, pitch=PITCH); loc = lambda P: (P - h.c) @ h.M / h.g
    h.add("skull", ell((0, 0.0, 0.022), (0.072, 0.06, 0.06)), RED); h.add("face", ell((0, -0.022, -0.018), (0.062, 0.05, 0.048)), RED)
    h.add("beak", tube([(0, -0.03, -0.024), (0, -0.056, -0.05), (0, -0.066, -0.07)], [0.044, 0.028, 0.0095], seg=18), RED)
    h.add("crest", blade([(0, -0.028, 0.02), (0, -0.018, 0.07), (0, -0.004, 0.12), (0, 0.012, 0.182)], [0.05, 0.042, 0.027, 0.0075], (0.0, 1, 0.1), 0.8), RED)
    h.add("point", blade([(0.022, -0.02, 0.026), (0.062, -0.012, 0.062), (0.09, 0.0, 0.098), (0.115, 0.014, 0.134)], [0.046, 0.038, 0.0245, 0.0075], (0.1, 1, 0.1), 0.78), RED, both=True)
    h.add("ridge", tube([(0, -0.076, -0.03), (0.026, -0.072, -0.006), (0.06, -0.046, 0.026)], [0.008, 0.012, 0.011]), RED, both=True)
    b.paint(lambda P: 0.55 * smoothstep(0.05, 0.13, loc(P)[:, 2]), REDLT, on=["skull", "point", "crest"]); b.paint(lambda P: 0.45 * smoothstep(0.01, 0.05, loc(P)[:, 1]), REDDK, on=["skull", "crest", "point", "face"])
    return h


class Pincer:
    """One claw in its own measures: x to its side, y back from the way it opens, z up; two jaws on one hinge behind."""
    R = np.array([0.094, 0.124, 0.104])

    def __init__(self, b, t, c, d, up, gape, size=1.0):
        d = unit(*d); u = np.array(up, float); u = unit(*(u - d * (u @ d))); self.M = np.stack([np.cross(u, -d) * -1, -d, u]); self.M[0] = np.cross(self.M[1], self.M[2]); self.b, self.t, self.c, self.g = b, t, np.array(c, float), size
        self.jaw("upper", gape * 0.42, 1, (0.5, 0.36)); self.jaw("lower", gape * 0.58, -1, (0.86, 0.3)); self.eyes(gape * 0.42)

    def put(self, P):
        return np.asarray(P, float) * self.g @ self.M + self.c

    def swing(self, P, a):
        """A jaw turned about the hinge, a degrees up."""
        a = math.radians(-a); h = np.array([0, 0.075, 0]); q = P - h; y, z = q[..., 1], q[..., 2]; return np.stack([q[..., 0], y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)], -1) + h

    def jaw(self, name, a, s, k, n=84):
        """A cap of the ball down to a ragged rim, its inside dark: s 1 the upper, -1 the lower jaw, which lies within the other."""
        th = np.linspace(0, 2 * math.pi, n, endpoint=False); front = np.clip(-np.sin(th), -0.2, 1)                  # -y is the mouth
        R = self.R * ((1, 1, 1) if s > 0 else (0.9, 0.93, 0.92)); w = ((th / (2 * math.pi)) * 9 + 0.75) % 1.0; saw = np.abs(w - 0.5) * 2
        low = (-0.06 - 0.42 * saw * np.clip(front * 1.6, 0, 1) if s > 0 else -0.04 + 0.05 * front) * np.ones(n); e = np.concatenate([[0]]); rows, cols = [], []
        D = np.stack([np.cos(th), np.sin(th)], 1)
        for q in np.linspace(0.02, 1, 18):
            el = math.pi / 2 - (math.pi / 2 - np.arcsin(np.clip(low, -0.9, 0.9))) * q; P = np.stack([D[:, 0] * np.cos(el), D[:, 1] * np.cos(el), np.sin(el)], 1); rows.append(P * R)
            cols.append(ramp(P[:, 2] * 0.5 * s + 0.5 - 0.12 * P[:, 1] * 0, [(0, REDDK), (0.45, RED), (1, REDLT)]))
        rim = rows[-1]
        for f, up, c in ((0.965, -0.004, RED), (0.9, 0.0, REDDK), (0.885, 0.004, STEELDK), (0.7, 0.03, STEEL), (0.35, 0.046, STEEL), (0.02, 0.05, STEEL)):
            P = rim * (f, f, 1); P[:, 2] = rim[:, 2] * max(f, 0.0) ** (1 if f > 0.8 else 3) + up; rows.append(P); cols.append(np.tile(srgb(c), (n, 1)))
        V = np.concatenate(rows) * (1, 1, s); V = self.swing(V, a * s); m = len(rows); F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(m - 1) for j in range(n)] + [list(range(n))[::-1], [(m - 1) * n + j for j in range(n)]]
        self.b.add(name + self.t, outward((self.put(V), F)), None, "arm" + self.t, tint=np.concatenate(cols), fuse=False, surface="metal")

    def eyes(self, a):
        """The false eye on each cheek: a yellow oval in a grey one, bedded in the ball."""
        for sx in (1, -1):
            for n, r, l, c in (("ring", (0.036, 0.044), 0.0022, STEEL), ("spot", (0.0205, 0.029), 0.0052, YELLOW)):
                q = np.linspace(0, 1, 6); th = np.linspace(0, 2 * math.pi, 30, endpoint=False); G_ = [np.array([0.03 + r[0] * f * np.cos(th), 0.026 + r[1] * f * np.sin(th)]) for f in (0.02, 0.4, 0.75, 0.97, 1.0)]; rows = []
                for j, (y, z) in enumerate(G_):
                    x = self.R[0] * np.sqrt(np.clip(1 - (y / self.R[1]) ** 2 - (z / self.R[2]) ** 2, 0, 1)) + (l if j < 4 else -0.006); rows.append(np.stack([x * sx, y, z], 1))
                V = self.put(self.swing(np.concatenate(rows), a)); F = [[i * 30 + j, i * 30 + (j + 1) % 30, i * 30 + 30 + (j + 1) % 30, i * 30 + 30 + j] for i in range(4) for j in range(30)] + [list(range(30))[::-1], [120 + j for j in range(30)]]
                self.b.add(f"{n}{self.t}{sx}", outward((V, F)), c, "arm" + self.t, fuse=False, surface="metal")


def add_arms(b):
    for t, S, E, W, C, d, up, gape in (("R", (0.105, -0.01, 0.53), (0.18, 0.0, 0.535), (0.25, -0.02, 0.6), (0.335, -0.075, 0.665), (0.62, -0.74, -0.16), (-0.1, 0.1, 1), 50),
                                       ("L", (-0.105, -0.01, 0.53), (-0.17, 0.0, 0.485), (-0.2, -0.05, 0.47), (-0.265, -0.135, 0.485), (-0.66, -0.6, -0.42), (-0.45, 0.2, 1), 7)):
        S, E, W, C = [np.array(p) for p in (S, E, W, C)]; b.add("arm" + t, tube([S * (0.7, 1, 1), E, W, W + (C - W) * (0.0 if t == "R" else 0.3)], [0.03, 0.0245, 0.024, 0.026], seg=18), RED, "arm" + t); Pincer(b, t, C, d, up, gape, 1.0 if t == "R" else 0.98)


def add_wings(b):
    for s in (1, -1):
        t = "R" if s > 0 else "L"
        for n, o, d, L, w, dn in (("up", (0.03, 0.05, 0.535), (0.55, 0.55, 0.62), 0.31, 0.1, (0.4, 0.2, -1)), ("low", (0.034, 0.05, 0.5), (0.78, 0.56, -0.22), 0.25, 0.125, (0, 0, -1))):
            o, d, dn = over(o, s), over(unit(*d), s), over(dn, s); dn = unit(*(dn - d * (dn @ d))); q = np.linspace(0, 1, 9); lead = o + d * (q * L)[:, None] - dn * (0.022 * np.sin(q * math.pi))[:, None]; f = np.interp(q, [0, 0.15, 0.5, 0.82, 0.94, 1], [0.12, 0.35, 0.8, 1, 0.82, 0.3]); trail = lead + dn * (w * f)[:, None] + d * (0.03 * np.sin(q * math.pi / 2) * (q < 1))[:, None] * 0
            (V, F), u, x = fin(lead.tolist(), trail.tolist(), 0.0105, per=3, across=9); v = np.minimum(np.abs(x - 0.36), np.abs(x - 0.7)); b.add(f"wing{n}{t}", (V, F), None, "wing" + t, tint=ramp(np.clip(v / 0.1, 0, 1), [(0, GLASS[0]), (0.5, GLASS[1]), (1, GLASS[2])]), fuse=False, surface="skin")
        # the red case that stands over each shoulder
        o = over((0.066, 0.04, 0.54), s); d = over(unit(0.5, 0.22, 0.84), s); V, F = outward(blade([o - d * 0.02, o + d * 0.06, o + d * 0.125, o + d * 0.19], [0.03, 0.037, 0.03, 0.004], over(unit(0.55, -0.8, 0.0), s), 0.42)); b.add("case" + t, (V, F), None, "body", tint=ramp((V[:, 2] - o[2]) / 0.16, [(0, REDDK), (0.5, RED), (1, REDLT)]), fuse=False, surface="metal")


EYE = [(-1.0, -0.86), (-0.5, -0.24), (0.05, 0.3), (0.55, 0.84), (0.86, 1.0), (1.0, 0.5), (0.92, -0.1), (0.6, -0.62), (0.1, -0.92), (-0.5, -1.0)]


def look(u, v):
    mix = lambda c, d, col, e: c * (1 - inside(d - 1, e)[:, None]) + srgb(col)[None] * inside(d - 1, e)[:, None]
    c = mix(np.tile(srgb("#EFEFEE"), (len(u), 1)), np.hypot((u + 0.02) / 0.56, (v + 0.12) / 0.62), YELLOW, 0.1); return mix(c, np.hypot((u + 0.08) / 0.26, (v + 0.06) / 0.34), "#15120E", 0.12)


def scizor(src, out, belly=1.0):
    k = Kit(src, coat="metal"); b = g.Bird(k)
    c, low = add_body(b, belly); add_legs(b); h = add_head(b); add_seams(b, sibling("abyssaurus").only(b, ("abdomen", "waist"), 0.0072), low); add_wings(b)
    b.build(voxel=0.0072, smooth=4, band=0.005, wband=0.026)
    P = [h.at((0.0465 * s, -0.064, -0.012)) for s in (1, -1)]; N = [h.way((0.62 * s, -1, 0.05)) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.0325, 0.0285), EYE, look, RED, INK, rim=INK, rimwide=1.16, cut=(0.12, 0.6), shut=0.92, lw=0.2)
    add_arms(b); ob = b.build(voxel=0.0072, smooth=4, band=0.005, wband=0.026, name="arms"); share(ob, "armR", "body", 0.55); share(ob, "armL", "body", 0.6)
    k.export(out)


if __name__ == "__main__":
    scizor(*args())
