# Tantarel (Carpathia No. 10125), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tantarel.py -- <the export's Tantarel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10125-Tantarel.jpg) and its brief: a mosquito of the marshes on the
# wing. A small round head that is mostly two great angry eyes, yellow-green with slit pupils under heavy brows; a long
# needle curving down from it to a violet point; two feathered feelers; a furred thorax in grey bands; a big drop of a
# belly, banded grey, violet and green, with a marsh light squirming in its end; clear veined wings raised and swept back;
# six legs as thin as wire, bent high and trailing, ringed dark and pale.
#
# It is laid out on its picture: at(px, py, d) is a place of it, d how far behind the picture's own plane, which faces the
# game's front view, so that both cameras see it from the side. tantaroi.py builds on the same through sibling("tantarel"):
# Gnat, on a skeleton 2.2 times as large.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

hz = sibling("hatzlet")
va = sibling("veverar")
lu, m = hz.lu, hz.m
Frame, Fur, loft, mix, build, tint, lick = hz.Frame, hz.Fur, hz.loft, hz.mix, hz.build, hz.tint, hz.lu.lick
R_, B_ = np.array((0.853, 0.522, 0.0)), np.array((-0.522, 0.853, 0.0))

LOOK = dict(grey="#9A9EA3", greyd="#4A4B53", ink="#26252D", head="#6F7378", headd="#45474E", violet="#8E62B4", violetd="#5B3E7C", green="#8FCB7C", lamp="#A6F07C", lampglow="#7CD848", tip="#B98BE8", tipglow="#8A50D0",
            wing="#C9D2E2", vein="#2A2833", legd="#2B2A32", legl="#B4B6B9", eye="#C6DE62", eyed="#7FA345", brow="#54575D", feeler="#2C2B33")


class Gnat:
    U = 0.0006

    def __init__(self, k, S, look, voxel=0.0036):
        self.k, self.S, self.C, self.V = k, S, look, voxel * S; k.SCALE = S
        self.F = Frame(k, self.at(396, 428, -0.004), 0.0418 * S, yaw=2, pitch=6)

    def at(self, px, py, d=0.0):
        return (R_ * (px - 520) * self.U + B_ * d + np.array((0, 0, (968 - py) * self.U))) * self.S

    def head(self, low=0.0):
        F, C = self.F, self.C
        F.add("skull", ell((0, 0.05, 0.05), (0.92, 0.92, 0.88)), C["head"]); F.add("ball", ell((0.68, -0.48, 0.02), (0.64, 0.62, 0.66)), C["headd"], both=True); F.add("snout", ell((0, -0.78, -0.42), (0.34, 0.46, 0.34)), C["headd"])
        F.add("brow", ell((0.54, -0.86, 0.55 - low), (0.58, 0.42, 0.16), rot=(18, -20, 0)), C["brow"], both=True)

    def needle(self):
        k, C, at = self.k, self.C, self.at; P = [at(385, 455, -0.018), at(345, 478, -0.03), at(285, 540, -0.036), at(228, 612, -0.036), at(183, 682, -0.034)]
        V, Q = outward(tube(P, np.array([0.0115, 0.0098, 0.0072, 0.0046, 0.0009]) * self.S, seg=14, per=8)); t = np.clip(((V - P[0]) @ (P[-1] - P[0])) / ((P[-1] - P[0]) @ (P[-1] - P[0])), 0, 1)
        c = mix(np.tile(srgb("#3B3946"), (len(V), 1)), "#5E5A6C", 0.6 * inside(np.abs(V[:, 2] - np.interp(t, np.linspace(0, 1, 5), [p[2] for p in P]) - 0.004 * self.S) - 0.0015 * self.S, 0.002 * self.S)); c = mix(c, C["violet"], smoothstep(0.5, 0.82, t)); tint(k, "needle", (V, Q), mix(c, C["tip"], smoothstep(0.8, 0.98, t)), "head", surface="shell")
        q = spline(P, n=41)[36:]; k.add("needletip", outward(tube(q, np.array([0.0026, 0.0024, 0.0021, 0.0017, 0.001]) * self.S, seg=8, per=2)), C["tip"], "head", fuse=False, glow=C["tipglow"], surface="shell")

    def feelers(self, L=0.017, count=8, w=0.0009):
        k, at = self.k, self.at; rs = np.random.RandomState(3); V, Q, C, o = [], [], [], 0; va.FIR = va.FIRD = va.FIRL = self.C["feeler"]; va.STEM = self.C["feeler"]
        for P in ([at(413, 372, -0.012), at(414, 330, -0.016), at(404, 292, -0.018), at(384, 260, -0.018)], [at(374, 374, 0.008), at(350, 335, 0.006), at(322, 313, 0.004), at(286, 304, 0.002)]):
            v, q, c = va.bough(rs, P, L * self.S, w * self.S * 1.3, count, off=-B_, lean=0.5); V.append(v); Q += [[i + o for i in f] for f in q]; C.append(c); o += len(v); r = tube(P, np.array([0.0026, 0.0021, 0.0017, 0.0009]) * self.S, seg=7, per=4)
            V.append(r[0]); Q += [[i + o for i in f] for f in r[1]]; C.append(np.tile(srgb(self.C["feeler"]), (len(r[0]), 1))); o += len(r[0])
        tint(k, "feelers", va.rewind((np.vstack(V), Q)), np.tile(srgb(self.C["feeler"]), (o, 1)), "head", surface="hair")

    def thorax(self):
        at, S = self.at, self.S; self.k.add("thorax", loft([(at(462, 424), 0.026 * S, 0.027 * S, 0.027 * S), (at(490, 418), 0.036 * S, 0.037 * S, 0.037 * S), (at(525, 420), 0.038 * S, 0.0385 * S, 0.039 * S), (at(560, 424), 0.034 * S, 0.035 * S, 0.034 * S), (at(585, 430), 0.02 * S, 0.022 * S, 0.022 * S)], (0, 0, 1), side=tuple(B_), seg=24), self.C["grey"], "body")

    def belly(self, tones, bands=11, nu=96):
        """The drop: bands along it, a colour to each in turn, iridescent over its back."""
        k, at, S, C = self.k, self.at, self.S, self.C; rows = ((578, 397, 574, 464), (628, 390, 592, 512), (684, 391, 626, 557), (736, 412, 672, 586), (776, 452, 716, 597), (799, 500, 754, 598), (810, 553, 782, 599), (807, 611, 803, 609))
        q = np.array(rows, float); i = np.linspace(0, len(q) - 1, nu); j = np.minimum(i.astype(int), len(q) - 2); f = (i - j)[:, None]; w = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])     # its back and its underside, read off the picture
        q = 0.5 * (2 * w[j + 1] + (w[j + 2] - w[j]) * f + (2 * w[j] - 5 * w[j + 1] + 4 * w[j + 2] - w[j + 3]) * f ** 2 + (3 * w[j + 1] - w[j] - 3 * w[j + 2] + w[j + 3]) * f ** 3)
        a, b = np.array([at(x, y) for x, y in q[:, :2]]), np.array([at(x, y) for x, y in q[:, 2:]]); P, A = (a + b) / 2, a - b; R = np.maximum(np.linalg.norm(A, axis=1) / 2, 0.0008 * S); A /= np.linalg.norm(A, axis=1, keepdims=True); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True)
        self.drop = (P, R, A); nv = 30; th = np.linspace(0, 2 * math.pi, nv, endpoint=False); t = np.linspace(0, 1, nu); x = (t * bands) % 1; G = R * (1 + 0.018 * np.sin(np.pi * x) - 0.012)
        V = (P[:, None] + (G[:, None] * np.cos(th))[..., None] * A[:, None] + (G[:, None] * 0.94 * np.sin(th))[..., None] * -B_[None, None]).reshape(-1, 3); V = np.vstack([V, P[0] - D[0] * 0.004 * S, P[-1] + D[-1] * 0.002 * S])
        F = [[i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j] for i in range(nu - 1) for j in range(nv)] + [[nu * nv, (j + 1) % nv, j] for j in range(nv)] + [[nu * nv + 1, (nu - 1) * nv + j, (nu - 1) * nv + (j + 1) % nv] for j in range(nv)]
        tt, up = np.repeat(t, nv), np.tile(np.cos(th), nu); i = np.minimum((tt * bands).astype(int), bands - 1); T = np.stack([srgb(q) for q in tones]); c = T[i % len(tones)]; xx = np.repeat(x, nv)
        c = mix(c, C["ink"], 0.75 * inside(np.minimum(xx, 1 - xx) - 0.03, 0.04)); c = mix(c, C["green"], 0.75 * inside(np.abs(up - 0.8) - 0.1, 0.12) * smoothstep(0.24, 0.34, tt) * smoothstep(0.8, 0.62, tt)); c = mix(c, C["violet"], 0.9 * inside(np.abs(up - 0.1) - 0.5, 0.2) * ((i == 1) | (i == 7))); c = mix(c, C["violet"], 0.5 * inside(np.abs(up - 0.6) - 0.15, 0.2) * (i == 3)); c = mix(c, C["ink"], 0.5 * smoothstep(-0.35, -0.95, up)); c = mix(c, C["violetd"], 0.85 * smoothstep(0.68, 0.76, tt) * smoothstep(0.95, 0.8, tt) * (0.4 + 0.6 * smoothstep(-0.2, 0.5, up))); c = mix(c, "#2B2F33", smoothstep(0.8, 0.86, tt))
        shp = outward((V, F)); tint(k, "belly", shp, np.vstack([c, c[:1], c[-1:]]), "body", surface="shell"); self.btree = m.tree_of(shp)

    def squirms(self, r=0.0034, glow=True):
        """The marsh light in its end: a bold bright thread that winds over its skin and a short one under it, on both faces, half sunk, so that the ink runs along it."""
        k, at, C, S = self.k, self.at, self.C, self.S
        for f in (1, -1):
            for i, L in enumerate((((700, 556), (722, 574), (738, 546), (760, 556), (770, 524), (790, 516), (792, 488)), ((734, 594), (756, 578), (776, 588), (792, 566)))):
                P = []
                for x, y in spline([(a, b, 0) for a, b in L], n=25)[:, :2]:
                    h = self.btree.ray_cast(Vector(at(x, y, -0.4 * f)), Vector(B_ * f))
                    if h[0] is not None:
                        P.append(np.array(h[0]) + B_ * f * 0.0008 * S)
                if len(P) > 4:
                    k.add(f"squirm{f}{i}", outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.2, 0.7, 1], [0.35, 1, 1.15, 0.5]) * r * S, seg=7, per=1)), C["lamp"], "body", fuse=False, **({"glow": C["lampglow"]} if glow else {}), surface="shell")

    def wing(self, tag, root, tip, w, d0, d1, bone, veins, bow=0.0, share=0.85):
        """A clear wing: a thin plate of one pale colour, its rim and a few bold veins painted flush on it. d0, d1: its depth at
        root and tip. Nothing on it is raised: the game's ink catches every thin thing that stands and breaks it into dots."""
        k, at, C, S = self.k, self.at, self.C, self.S; a, b = at(*root, d0), at(*tip, d1); D = b - a; L = np.linalg.norm(D); D = D / L; n = -B_ - D * (-B_ @ D); n /= np.linalg.norm(n); x = np.cross(D, n); x = x if x[2] > 0 else -x; nu, nv = 64, 37
        W = lambda u: w * S * np.interp(u, [0, 0.12, 0.35, 0.6, 0.8, 0.92, 0.98, 1.0], [0.13, 0.4, 0.78, 1.0, 0.96, 0.7, 0.36, 0.05])
        P = lambda u, v: a + D * (L * np.asarray(u, float))[..., None] + x * (W(u) * v + bow * w * S * np.sin(np.pi * np.asarray(u, float)))[..., None] + n * (0.02 * w * S * np.sin(np.pi * v))[..., None]
        Y = lambda P_: {bone: np.full(len(P_), share), "body": np.full(len(P_), 1 - share)}
        V, F = outward(sheet(lambda p, q: P(p, 2 * q - 1), nu, nv, 0.0011 * S)); u = np.tile(np.repeat(np.linspace(0, 1, nu), nv), 2); v = np.tile(np.linspace(-1, 1, nv), 2 * nu)
        q = np.stack([L * u, W(u) * v], 1); c = np.tile(srgb(C["wing"]), (len(V), 1)); far = np.full(len(V), 9.0)
        for L_ in veins:
            T = spline([(p, r, 0) for p, r in L_], n=25)[:, :2]; T = np.stack([L * T[:, 0], W(T[:, 0]) * T[:, 1]], 1); g = T[1:] - T[:-1]; f = np.clip(((q[:, None] - T[None, :-1]) * g).sum(2) / ((g * g).sum(1) + 1e-12), 0, 1); far = np.minimum(far, np.linalg.norm(q[:, None] - T[None, :-1] - f[..., None] * g, axis=2).min(1))
        c = mix(c, C["vein"], inside(far - np.minimum(0.0036 * S, 0.17 * W(u)), 0.0012 * S)); edge = np.minimum((1 - np.abs(v)) * W(u), L * (1 - u)); c = mix(c, C["vein"], inside(edge - np.where(v > 0, 0.0036, 0.0016) * S, 0.0012 * S)); tint(k, f"wing{tag}", (V, F), c, "body", share=Y, surface="glass")

    VEINS = (((0.04, 0.2), (0.4, 0.3), (0.75, 0.24), (0.99, -0.1)), ((0.04, -0.3), (0.3, -0.24), (0.5, -0.42), (0.7, -0.99)))        # two bold ones, root to rim, the second bending to the trailing edge

    def legs(self, rows, r=1.0):
        """Wires in four stretches, dark, with one pale band to each stretch below the first, knobbed at the joints, a claw's point at the end."""
        k, at, C, S = self.k, self.at, self.C, self.S
        for i, (L, d, bone) in enumerate(rows):
            P = [at(x, y, e) for (x, y), e in zip(L, d)]; Q, rad = [], []; n = len(P) - 1; g = np.array([0.0056, 0.0047, 0.0036, 0.0027, 0.0021])[:n + 1] * r * S
            for j in range(n):
                for t in np.linspace(0, 1, 13)[:-1]:
                    Q.append(P[j] + (P[j + 1] - P[j]) * t); q = g[j] * (1 - t) + g[min(j + 1, n)] * t; rad.append(q * (1 + 0.32 * math.exp(-(t / 0.09) ** 2) * (j > 0) + 0.28 * math.exp(-((1 - t) / 0.09) ** 2)))
            e = unit(*(P[-1] - P[-2])); Q += [P[-1], P[-1] + e * 0.006 * S]; rad += [g[-1] * 1.25, 0.0004 * S]; Q = np.array(Q); Q[1:-1] = Q[1:-1] * 0.7 + 0.15 * (Q[2:] + Q[:-2])
            V, F = outward(tube(Q, rad, seg=8, per=1)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]) / S; near = np.argmin(((V[:, None] - Q[None]) ** 2).sum(2), 1); a = s[near]; j = near / 12.0; f = j % 1
            c = np.tile(srgb(C["legd"]), (len(V), 1)); c = mix(c, C["legl"], ((f > 0.3) & (f < 0.66)) * (j < n) * (j >= max(1, n - 3)) * 1.0); tint(k, f"leg{i}", (V, F), c, bone, surface="shell")

    LEGS = ((((458, 462), (461, 528), (371, 547), (426, 638), (445, 752)), (0.012, 0.03, 0.045, 0.05, 0.055), "legL"), (((488, 470), (482, 585), (500, 668), (491, 796)), (0.02, 0.04, 0.052, 0.06), "legL"), (((548, 470), (571, 505), (553, 615), (549, 765)), (0.022, 0.045, 0.058, 0.066), "legL"),
            (((484, 462), (514, 540), (452, 590), (507, 668), (533, 806)), (-0.02, -0.035, -0.05, -0.055, -0.06), "legR"), (((522, 468), (622, 592), (580, 702), (614, 830), (676, 916)), (-0.022, -0.05, -0.065, -0.075, -0.08), "legR"), (((552, 470), (712, 481), (686, 660), (766, 789), (842, 850)), (-0.02, -0.066, -0.08, -0.09, -0.095), "legR"))

    def hairs(self, fur, places, L, w, colour, bone):
        for i, (p, d, q) in enumerate(places):
            a, n = fur.near(p); self.k.add(f"hair{bone}{i}", lick([a - n * w, a + (n * 0.7 + np.array(d) * 0.5) * L * q * 0.4, a + (n * 0.6 + np.array(d) * 0.75) * L * q * 0.72, a + (n * 0.5 + np.array(d) * 1.0) * L * q], [w, w * 0.85, w * 0.5, 0.0003 * self.S], B_, 0.8), colour, bone, fuse=False, surface="hair")

    def ruff(self, fur, L=1.0):
        """Short stiff hairs along the back of the thorax and over the crown."""
        S, C, up = self.S, self.C, np.array((0, 0, 1.0)); rs = np.random.RandomState(4)
        self.hairs(fur, [(self.at(x, 372 + 0.007 * (x - 522) ** 2, rs.uniform(-0.022, 0.022)), unit(*(R_ * (x - 512) / 55 + up)), rs.uniform(0.7, 1.15)) for x in np.linspace(474, 574, 7)], 0.017 * L * S, 0.0026 * S, C["greyd"], "body")
        self.hairs(fur, [(self.at(x, 368 + 0.006 * (x - 402) ** 2, rs.uniform(-0.018, 0.018)), unit(*(R_ * (x - 400) / 55 + up)), rs.uniform(0.7, 1.15)) for x in np.linspace(358, 450, 5)], 0.013 * L * S, 0.0024 * S, C["headd"], "head")

    def eyes(self, half, look, outline):
        S = self.S; lu.eyes(self.k, self.F, (0.73, -1.05, 0.0), (0.45, -0.9, 0.02), half, outline, look, self.C["head"], "#17151B", rim="#17151B", rimwide=1.13, line=0.18, lift=0.0022 * S, shut=1.05)

    def skin(self):
        F, C, S = self.F, self.C, self.S
        def f(P, C0):
            q = F.back(P); A = np.array(C0); p = (P @ R_) / S / self.U + 520; hd = (p < 463) * 1.0; body = 1 - hd
            x = np.minimum(np.abs(p - 497), np.abs(p - 547)); A = mix(A, C["greyd"], body * smoothstep(9.5, 12.5, x)); A = mix(A, C["ink"], body * 0.5 * smoothstep(0.31, 0.29, P[:, 2] / S))
            A = mix(A, C["brow"], hd * smoothstep(0.35, 0.8, q[:, 2]) * 0.7); return mix(A, C["headd"], hd * 0.7 * smoothstep(-0.35, -0.75, q[:, 2]))
        return f


def slit(C, tall=0.62):
    """An insect's angry eye: yellow-green, paler below, a slit pupil, a glint."""
    def look(u, v):
        r = np.hypot(u, v); c = mix(np.tile(srgb(C["eye"]), (len(u), 1)), C["eyed"], smoothstep(0.45, 1.0, r)); c = mix(c, "#EEF6B0", 0.85 * smoothstep(0.75, 0.2, np.hypot(u + 0.2, v + 0.3))); c[np.hypot((u + 0.12) / 0.15, v / tall) < 1] = srgb("#1B1B18"); c[np.hypot((u + 0.42) / 0.17, (v - 0.36) / 0.17) < 1] = srgb("#FFFFFF"); return c
    return look


ANGRY = [(-1.02, -0.3), (-0.98, 0.12), (-0.5, 0.42), (0.1, 0.72), (0.62, 0.92), (0.9, 0.62), (1.02, 0.1), (0.9, -0.42), (0.5, -0.86), (-0.1, -0.98), (-0.68, -0.76)]


def tantarel(src, out):
    k = Kit(src, coat="skin"); g = Gnat(k, 1.0, LOOK); at, C = g.at, g.C
    g.head(); g.thorax(); fur = Fur(k, g.V, 3, 5); g.needle(); g.feelers()
    g.belly((C["greyd"], "#8A8F92", "#3B3A44", "#7F8488", "#33323B", "#8D9296", C["ink"], "#84888C"))
    g.squirms(); g.legs(Gnat.LEGS)
    g.wing("R", (538, 380), (826, 152), 0.0335, -0.022, -0.062, "wingR", Gnat.VEINS); g.wing("R2", (560, 384), (852, 296), 0.022, -0.012, -0.03, "wingR", Gnat.VEINS, share=0.7)
    g.wing("L", (506, 366), (606, 110), 0.0335, 0.018, 0.055, "wingL", Gnat.VEINS); g.wing("L2", (530, 374), (742, 180), 0.022, 0.024, 0.07, "wingL", Gnat.VEINS, share=0.7)
    g.ruff(fur)
    build(k, g.skin(), voxel=g.V, smooth=3, band=0.003, wband=0.012)
    g.eyes((0.54, 0.54), slit(C), ANGRY)
    k.export(out)


if __name__ == "__main__":
    tantarel(*args())
