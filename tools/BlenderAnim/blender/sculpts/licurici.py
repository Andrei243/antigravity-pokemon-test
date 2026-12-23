# Licurici (Carpathia No. 10167), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/licurici.py -- <the export's Licurici.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10167-Licurici.jpg) and its brief (CP-dex-3b, "167. Licurici: a
# firefly"): a firefly rising, its body hung at a slant. A small dark head with great glossy eyes and two pale jaws, under a
# dark shield with an orange rim and an orange bar down its middle; two feathered feelers; four clear veined wings, the near
# pair spread wide and the far pair straight up; thin bent legs that hang; and the lit tail, soft rings of yellow-green.
#
# Laid out on its picture by chirpet.py's Page. licuron.py builds the elder on the same through sibling("licurici"): Firefly.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

ch = sibling("chirpet")
Page, Frame, mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.Page, ch.Frame, ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

LOOK = dict(body="#4A382F", bodyd="#33261F", bodyl="#6A5346", head="#6B584C", headl="#93796A", headd="#4C3C33", orange="#F58A22", oranged="#D9691A", panel="#443430", jaw="#B0907D", feeler="#7A6455", feelerd="#54443A",
            wing="#DDD6CB", vein="#75665A", blot="#BFB1A1", lead="#6E5C50", leg="#6A574B", legd="#463830", lamp="#DDF56A", lampl="#F4FF9E", lampd="#A3BF4C", glow="#C8F050", ink="#1C1512")
SLOPE = 0.6


class Firefly:
    def __init__(self, k, U, look):
        self.k, self.g, self.C = k, Page(k, U, 460, 861), look; self.mid = lambda x: SLOPE * (x - 460); self.V = 6.2 * U
        self.F = Frame(k, self.g.at(364, 441, -112), 64 * U, yaw=13, pitch=-4)

    def head(self):
        F, C = self.F, self.C
        F.add("skull", ell((0, 0.05, 0.08), (1.0, 0.92, 0.86), sub=5), C["head"]); F.add("snout", ell((0, -0.42, -0.42), (0.6, 0.6, 0.5)), C["head"]); F.add("neck", ell((0, 0.4, -0.1), (0.7, 0.6, 0.66)), C["headd"])
        F.add("socket", ell((0.6, -0.48, 0.08), (0.42, 0.42, 0.54)), C["headl"], both=True)
        for s in (1, -1):                                                    # the jaws: two pale hooks that all but meet
            P = [(0.24 * s, -0.68, -0.66), (0.42 * s, -0.86, -0.76), (0.42 * s, -0.96, -0.95), (0.17 * s, -1.0, -1.06)]
            F.add(f"jaw{s}", outward(tube(P, [0.16, 0.2, 0.15, 0.04], seg=9, per=4)), C["jaw"], fuse=False, surface="shell")

    def feelers(self, near=((364, 400), (341, 262)), far=((334, 402), (231, 300)), w=13.5, teeth=6):
        g, C = self.g, self.C
        for tag, (a, b), d in (("R", near, -150), ("L", far, -128)):
            D = np.array(b, float) - a; L = np.linalg.norm(D); n = np.array((-D[1], D[0])) / L
            def colour(x, y, edge):
                h = np.abs((np.stack([x, y], 1) - a) @ n); return mix(tone(C["feeler"], len(x)), C["feelerd"], inside(h - 2.6, 1.2))
            g.vane(f"feeler{tag}", ch.feather(a, b, w, teeth), (a, b), lambda x, y, d=d: d + 0 * x, colour, "head", nu=teeth * 8 + 20, nv=9, thick=7, fit=False, surface="hair")

    SHIELD = [(407, 296), (446, 306), (482, 336), (507, 382), (520, 436), (500, 470), (446, 490), (384, 497), (318, 486), (277, 450), (270, 414), (297, 362), (346, 318)]

    def shield(self, paint=None):
        """The shield: a cushion behind the head, broad to both cameras, dark with its rim and its bar in orange."""
        g, C = self.g, self.C; bar = curve([(407, 296), (394, 334), (386, 360), (384, 400)])
        def colour(x, y, edge):
            c = tone(C["panel"], len(x)); c = mix(c, C["orange"], inside(edge - 19 - 5 * smoothstep(420, 480, y), 2.0)); c = mix(c, C["orange"], inside(line_far(np.stack([x, y], 1), bar) - np.interp(y, [300, 330, 400], [24, 11, 8]), 2.0))
            return mix(c, C["oranged"], inside(edge - 5.5, 2.5))
        lean = lambda x, y: self.mid(x) * 1.0 - 8 + 0.12 * (400 - y)
        g.vane("shield", self.SHIELD, ((396, 494), (408, 296)), lean, paint or colour, "body", nu=64, nv=60, thick=5, puff=(40, 34, 95), surface="shell")

    def trunk(self, rows=None):
        g, C, mid = self.g, self.C, self.mid; up = unit(*(R_ * 0.6 + np.array((0, 0, 0.8))))
        rows = rows or [(424, 470, 46), (462, 508, 55), (505, 543, 55), (540, 572, 50), (572, 598, 47), (596, 617, 40)]
        self.rows = np.array(rows, float); g.barrel("trunk", [(x, y, mid(x) + 6, r * 0.96, r, r) for x, y, r in rows], C["body"], "body", ref=up)

    def case(self):
        """The dark wing case folded along the back."""
        g, C = self.g, self.C
        for tag, o, d in (("R", 0, -44), ("L", -12, 50)):
            O = [(500 + o, 478), (536 + o, 488), (572 + o, 520), (602 + o, 552), (618 + o, 578), (596 + o, 572), (560 + o, 548), (520 + o, 512)]
            g.vane(f"case{tag}", O, ((500 + o, 480), (618 + o, 578)), lambda x, y, d=d: self.mid(x) + d, lambda x, y, e: mix(tone(C["bodyd"], len(x)), C["bodyl"], inside(np.abs(e - 5) - 1.6, 1.2)), "body", nu=30, nv=12, thick=5, puff=(9, 9, 16), surface="shell")

    # ---- the wings: near pair and far pair, each cut to the picture's outline
    WINGS = (("R", "wingR", [(512, 444), (556, 390), (636, 314), (716, 252), (786, 218), (838, 212), (853, 234), (846, 278), (812, 336), (762, 380), (700, 408), (622, 427)], ((514, 442), (850, 222)), (-26, -0.16), 0.86,
              ([(530, 430), (640, 356), (740, 296), (846, 252)], [(560, 424), (660, 392), (760, 340), (822, 318)], [(640, 356), (700, 330), (760, 262), (800, 222)]), ((722, 300, 25, 21, -30), (748, 338, 30, 12, -34), (790, 284, 13, 9, 0), (620, 412, 48, 9, -6)), [(516, 438), (560, 388), (640, 312), (716, 252), (790, 216)]),
             ("R2", "wingR", [(510, 452), (560, 438), (640, 424), (728, 411), (798, 410), (820, 424), (802, 460), (756, 492), (690, 510), (636, 511), (580, 490)], ((512, 454), (818, 420)), (-14, -0.05), 0.7,
              ([(536, 455), (620, 448), (720, 440), (812, 436)], [(540, 458), (600, 474), (660, 480), (740, 498)]), ((688, 466, 34, 13, -6), (762, 446, 18, 13, 20)), [(514, 450), (600, 431), (720, 412), (800, 410)]),
             ("L", "wingL", [(462, 412), (440, 352), (442, 296), (456, 226), (476, 176), (499, 152), (514, 172), (520, 226), (512, 286), (494, 338), (478, 392)], ((466, 410), (500, 156)), (44, 0.26), 0.86,
              ([(464, 396), (470, 320), (484, 250), (500, 168)], [(470, 330), (500, 280), (516, 240)]), ((486, 236, 13, 24, 6), (494, 288, 9, 18, 10)), [(452, 372), (441, 330), (450, 246), (474, 180)]),
             ("L2", "wingL", [(478, 420), (488, 368), (512, 314), (538, 285), (551, 296), (544, 340), (520, 384), (494, 418)], ((482, 418), (546, 290)), (56, 0.36), 0.7,
              ([(488, 404), (512, 350), (542, 306)],), ((522, 336, 9, 17, 30),), [(480, 402), (492, 356), (514, 312)]))

    def wings(self, extra=None):
        g, C = self.g, self.C
        for tag, bone, O, ax, (d0, sl), share, vs, blots, lead in self.WINGS:
            base = ch.veins(C["wing"], C["vein"], vs, wide=4.6, rim=3.6, soft=2.6, blots=blots, blot=C["blot"]); l = curve(lead); at = np.array(ax[0], float)
            def colour(x, y, edge, base=base, l=l, tag=tag):
                q = np.stack([x, y], 1); c = base(x, y, edge); c = mix(c, C["lead"], inside(line_far(q, l) - (7.5 if tag in "RL" else 5.5), 1.8)); return extra(tag, x, y, edge, c) if extra else c
            far = lambda x, y, at=at, d0=d0, sl=sl: self.mid(at[0]) + d0 + sl * np.hypot(x - at[0], y - at[1])
            g.vane(f"wing{tag}", O, ax, far, colour, bone, nu=84 if tag == "R" else 60, nv=40 if tag == "R" else 28, thick=3.4, share=lambda P, bone=bone, w=share: {bone: np.full(len(P), w), "body": np.full(len(P), 1 - w)})

    # ---- the legs hang, bent twice, thin; feet of two hooks
    LEGS = (("a", ((398, 506), (394, 566), (352, 598), (356, 636)), (-44, -52, -76, -80), 1.0), ("b", ((452, 486), (482, 566), (412, 592), (402, 634)), (-58, -80, -108, -112), 1.06),
            ("c", ((492, 584), (456, 658), (516, 712), (506, 760)), (40, 48, 60, 62), 1.05), ("d", ((538, 566), (578, 654), (556, 730), (563, 776)), (-26, -48, -58, -60), 1.12))

    def legs(self, spurs=0):
        g, C = self.g, self.C
        for tag, P, d, r in self.LEGS:
            Q = [np.array((*p, e), float) for p, e in zip(P, d)]; J = []
            for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
                w = (11.5, 8.5, 6.6)[i] * r; J += [(*(a + (b - a) * t), w * q) for t, q in ((0.0, 0.8), (0.3, 1.12), (0.75, 0.86), (0.97, 0.78))]
            f = lambda j, V: mix(mix(tone(C["leg"], len(V)), C["legd"], 0.9 * inside(np.minimum(np.abs(j - 3.5), np.abs(j - 7.5)) - 0.32, 0.12)), C["legd"], 0.6 * smoothstep(8.5, 11, j))
            g.rod(f"leg{tag}", J, f, "body", seg=9, per=4, soft=1); e = Q[-1]
            for i, (x, y) in enumerate(((13, 13), (-2, 17))):
                g.rod(f"claw{tag}{i}", [(*e, 5.2), (e[0] + x * 0.8, e[1] + y * 0.5, e[2] - 2, 4.6), (e[0] + x, e[1] + y, e[2] - 4, 1.4)], C["legd"], "body", seg=6, per=2)
            for i in range(spurs):
                q = Q[1] + (Q[2] - Q[1]) * (0.42 + 0.24 * i); u = Q[2] - Q[1]; n = np.array((-u[1], u[0], 0.0)) / np.linalg.norm(u[:2]); n *= np.sign(n[1]); w = u / np.linalg.norm(u)
                g.rod(f"spur{tag}{i}", [(*(q - n * 2), 6), (*(q + n * 15 + w * 7), 1.2)], C["legd"], "body", seg=6, per=2, soft=0)

    def tail(self):
        """The lit tail: four soft rings, each swelling over the next, pale where the light is, dark in the creases."""
        g, C, mid = self.g, self.C, self.mid; a, b = np.array((566, 604.0)), np.array((744, 714.0)); up = unit(*(R_ * 0.53 + np.array((0, 0, 0.85))))
        t = np.linspace(0, 1, 41); cut = np.array((0, 0.34, 0.6, 0.82, 1.0)); big = np.interp(t, [0, 0.08, 0.3, 0.55, 0.8, 0.93, 1.0], [52, 78, 95, 88, 68, 50, 34])
        i = np.clip(np.searchsorted(cut, t, side="right") - 1, 0, 3); f = (t - cut[i]) / (cut[i + 1] - cut[i]); r = big * (0.86 + 0.16 * np.sin(np.pi * np.clip(f, 0, 1)) ** 0.6); sag = 7 * np.sin(np.pi * t)
        V, Q = g.barrel("tail", [(x, y, mid(x) * 0.9 + 6, w, w, w) for (x, y), w in zip(a + (b - a) * t[:, None] + np.stack([-sag * 0.4, sag], 1), r)], None, "body", ref=up, seg=44, fuse=False)
        x, y, _ = g.on(V); p, q = (g.at(*w, mid(w[0]) * 0.9 + 6) for w in (a, b)); T = ((V - p) @ (q - p)) / ((q - p) @ (q - p)); s = ((x - a[0]) * -(b[1] - a[1]) + (y - a[1]) * (b[0] - a[0])) / np.linalg.norm(b - a) / np.interp(T, t, r)     # s: -1 the back, 1 the underside
        c = tone(C["lamp"], len(V)); crease = np.min([np.abs(T - q) for q in cut[1:4]], 0); c = mix(c, C["lampd"], 0.95 * inside(crease - 0.014, 0.016)); c = mix(c, C["lampd"], 0.55 * smoothstep(0.55, 1.0, np.abs(s))); c = mix(c, "#C3DB62", 0.7 * smoothstep(0.78, 1.0, T))
        for p, q, w, h in ((0.17, -0.1, 0.085, 0.42), (0.47, -0.02, 0.075, 0.42), (0.71, 0.0, 0.055, 0.4), (0.2, -0.68, 0.05, 0.14), (0.46, -0.66, 0.035, 0.13)):
            c = mix(c, C["lampl"], inside(np.hypot((T - p) / w, (s - q) / h) - 1, 0.3))
        c = mix(c, C["bodyd"], smoothstep(0.045, -0.01, T)); tint(self.k, "tail", (V, Q), c, "body", surface="skin", glow=C["glow"])

    def skin(self):
        g, F, C, k = self.g, self.F, self.C, self.k; R = self.rows
        def f(P, C0):
            x, y, d = g.on(P); q = F.back(P); c = np.array(C0); hd = inside(np.linalg.norm(q * (1, 0.95, 0.95), axis=1) - 1.32, 0.05) * (q[:, 1] < 0.5); a = np.interp(x, R[:, 0], R[:, 1]); up = (a - y) / 50
            bod = 1 - hd; c = mix(c, C["bodyl"], bod * 0.55 * smoothstep(0.3, 0.8, up)); c = mix(c, C["bodyd"], bod * 0.7 * smoothstep(-0.2, -0.8, up)); seam = np.min([np.abs((x - p) * 0.8 + (y - np.interp(p, R[:, 0], R[:, 1])) * 0.6) for p in (506, 548, 578)], 0); c = mix(c, C["ink"], bod * 0.7 * inside(seam - 1.8, 1.6))
            c = mix(c, C["headl"], hd * 0.75 * inside(np.hypot(q[:, 0] / 0.3, (q[:, 1] + 0.35) / 0.3) - 1, 0.2) * (q[:, 2] > 0.6)); c = mix(c, C["headd"], hd * 0.8 * inside(np.hypot((np.abs(q[:, 0]) - 0.12) / 0.07, (q[:, 2] + 0.38) / 0.05) - 1, 0.4) * (q[:, 1] < -0.7)); return mix(c, C["headd"], hd * 0.6 * smoothstep(-0.55, -0.95, q[:, 2]))
        return f

    def eyes(self, half=(0.44, 0.5)):
        C = self.C; look = ch.glossy("#2C1713", "#7A4A34", ring="#120C0B", glint=(-0.16, 0.44, 0.26), second=(0.24, 0.52, 0.12))
        ch.eyes(self.k, self.F, (0.62, -0.78, 0.08), (0.6, -0.8, 0.05), half, ch.ROUND, look, C["head"], "#E0C4B0", lift=0.0026 * self.g.U / 0.00052, line=0.13, shut=0.96)


def licurici(src, out):
    k = Kit(src, coat="shell"); f = Firefly(k, 0.00052, LOOK)
    f.head(); f.trunk(); f.feelers(); f.shield(); f.case(); f.wings(); f.legs(); f.tail()
    build(k, f.skin(), voxel=f.V, smooth=3, band=0.002, wband=0.012); f.eyes(); k.export(out)


if __name__ == "__main__":
    licurici(*args())
