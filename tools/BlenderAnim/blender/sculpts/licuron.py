# Licuron (Carpathia No. 10168), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/licuron.py -- <the export's Licuron.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10168-Licuron.jpg) and its brief (CP-dex-3b, "168. Licuron: a
# lantern firefly"): Licurici grown into a lantern. The same firefly rising at a slant (licurici.py's Firefly, on a skeleton
# 1.85 times as large), its feelers great combs, its shield orange with dark petals and an orange collar running down under
# the head to a point, toothed shins, one more pair of legs; and for a tail a great egg of glass with the light swimming in
# it, held in six dark ribs that spring from a cap and close on a claw at the tip. The sparks the picture draws round its
# wings are left on them as a blue edge.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

li = sibling("licurici")
ch = li.ch
mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

LOOK = dict(li.LOOK, feeler="#6A574B", feelerd="#3F322B", rib="#4C3E33", ribd="#33281F", glass="#FFE27A", glassl="#FFF9D0", glassd="#F2B848", glow="#FFD75A", spark="#4FB4F0", leg="#6A584C", legd="#3F322B")
PETALS = ([(391, 382), (397, 352), (411, 331), (427, 324), (449, 333), (447, 354), (434, 373), (416, 390), (400, 391)], [(424, 412), (440, 386), (460, 370), (481, 368), (489, 384), (484, 400), (468, 414), (489, 424), (489, 440), (470, 455), (448, 465), (428, 458)],
          [(346, 352), (360, 344), (380, 350), (386, 384), (352, 386)], [(302, 394), (320, 387), (334, 400), (316, 410)], [(287, 418), (302, 412), (306, 428), (303, 452), (291, 440)])


class Elder(li.Firefly):
    SHIELD = [(409, 296), (454, 314), (494, 352), (515, 404), (519, 452), (498, 484), (450, 488), (384, 500), (322, 496), (282, 460), (270, 416), (288, 366), (334, 318)]
    LEGS = li.Firefly.LEGS + (("e", ((368, 512), (360, 548), (316, 578), (310, 622)), (6, 14, 6, 4), 1.0), ("f", ((506, 508), (522, 556), (513, 590), (516, 616)), (-52, -74, -82, -84), 0.95))

    def petals(self, x, y, edge):
        C = self.C; c = tone(C["orange"], len(x))
        for p in PETALS:
            m = np.mean(p, 0); c = mix(c, C["panel"], within(x, y, [tuple(m + (np.array(q) - m) * 1.13) for q in p], 2.4))
        c = mix(c, C["oranged"], 0.75 * inside(np.abs(edge - 15) - 1.6, 1.6)); return mix(c, C["oranged"], inside(edge - 4.5, 2.5))

    def collar(self):
        """The orange collar under the head: a plate drawn to a point over the breast, rising to a second at the back."""
        g, C = self.g, self.C; O = [(338, 497), (366, 484), (400, 478), (450, 470), (496, 452), (520, 446), (516, 476), (500, 510), (478, 496), (452, 512), (434, 536), (430, 566), (398, 548), (364, 526)]
        g.vane("collar", O, ((338, 500), (520, 462)), lambda x, y: self.mid(x) - 62 + 0.10 * (y - 480), lambda x, y, e: mix(mix(tone(C["orange"], len(x)), C["oranged"], inside(e - 4.5, 2.5)), C["oranged"], 0.8 * inside(line_far(np.stack([x, y], 1), curve([(430, 560), (404, 520), (412, 492)])) - 2.2, 1.6)), "body", nu=56, nv=26, thick=8, fit=False, puff=(12, 30, 30), surface="shell")
        g.vane("collarL", O, ((338, 500), (520, 462)), lambda x, y: self.mid(x) + 60 - 0.10 * (y - 480), lambda x, y, e: mix(tone(C["orange"], len(x)), C["oranged"], inside(e - 4.5, 2.5)), "body", nu=40, nv=18, thick=8, fit=False, puff=(30, 12, 30), surface="shell")

    def lantern(self):
        g, C, k, mid = self.g, self.C, self.k, self.mid; a, b = np.array((560, 588.0)), np.array((746, 742.0)); up = unit(*(R_ * 0.64 + np.array((0, 0, 0.77)))); W = 98.0
        t = np.linspace(0, 1, 31); r = W * (1 - np.abs(2 * (0.075 + 0.905 * t) - 1) ** 2.15) ** 0.52; d = lambda x: mid(x) * 0.9 + 4
        V, Q = g.barrel("lantern", [(x, y, d(x), w, w, w) for (x, y), w in zip(a + (b - a) * t[:, None], r)], None, "body", ref=up, seg=48, fuse=False)
        x, y, _ = g.on(V); q = np.stack([x, y], 1); c = tone(C["glass"], len(V)); m0 = np.array((654, 664.0)); c = mix(c, C["glassd"], 0.9 * smoothstep(48, 92, np.abs((q - a) @ np.array((-0.638, 0.77))))); c = mix(c, C["glassd"], 0.6 * smoothstep(80, 130, np.abs((q - m0) @ np.array((0.77, 0.638)))))
        for u, v, w in ((648, 668, 34), (606, 628, 15), (700, 706, 12), (690, 612, 17), (722, 650, 13), (570, 660, 12), (612, 716, 14)):
            c = mix(c, C["glassl"], inside(np.hypot(x - u, y - v) / w - 1, 0.35))
        for L in ([(618, 690), (640, 712), (668, 722), (700, 716)], [(676, 590), (704, 600), (716, 628), (738, 640)], [(560, 640), (572, 672), (596, 700)]):
            c = mix(c, C["glassl"], inside(line_far(q, curve(L)) - 4.5, 3.0))
        tint(k, "lantern", (V, Q), c, "body", surface="glass", glow=C["glow"])
        p0, p1 = (g.at(*w, d(w[0])) for w in (a, b)); D = (p1 - p0) / np.linalg.norm(p1 - p0); L = np.linalg.norm(p1 - p0); X = unit(*(up - D * (up @ D))); Y = np.cross(D, X); U = g.U
        for i in range(6):                                                    # the ribs: broad at the cap and at the claw, narrow over the glass
            h = math.radians(-32 + 60 * i); N = X * math.cos(h) + Y * math.sin(h); s = np.linspace(-0.02, 0.97, 13); w = np.interp(s, t, r) * U
            P = np.array([p0 + D * L * u + N * (z + 0.5 * U) for u, z in zip(s, w)]); z = np.interp(s, [0, 0.12, 0.45, 0.8, 0.97], [19, 12.5, 8.5, 12, 17]) * U
            R, F = outward(tube(P, z, seg=8, per=2)); j = np.argmin(((R[:, None] - P[None]) ** 2).sum(2), 1); o = (R - P[j]) @ N; R = R - np.outer(o * 0.35, N)
            tint(k, f"rib{i}", (R, F), mix(tone(C["rib"], len(R)), C["ribd"], smoothstep(0, -0.004, o)), "body", surface="shell")
        k.add("cap", ell(p0 + D * 4 * U, (54 * U, 54 * U, 30 * U), sub=3), C["rib"], "body", fuse=False, surface="shell")
        V, F = ell((0, 0, 0), (40 * U, 40 * U, 24 * U), sub=3); k.add("claw", (V @ np.stack([X, Y, D]) + p1 - D * 6 * U, F), C["rib"], "body", fuse=False, surface="shell")
        for h in (15, 135, 255):                                               # the claw's points, laid up over the glass
            h = math.radians(h); N = X * math.cos(h) + Y * math.sin(h); P = [p1 - D * 14 * U + N * 34 * U, p1 - D * 40 * U + N * 63 * U, p1 - D * 74 * U + N * 84 * U]; k.add(f"point{h:.1f}", outward(tube(P, np.array([15, 10, 1.5]) * U, seg=8, per=5)), C["rib"], "body", fuse=False, surface="shell")

    def sparks(self, tag, x, y, edge, c):
        """The lightning the picture draws round the wings, laid on their rims."""
        q = np.stack([x, y], 1)
        for L in SPARKS.get(tag, ()):
            c = mix(c, self.C["spark"], inside(line_far(q, L) - 3.4, 1.8))
        return c


SPARKS = dict(R=([(596, 366), (606, 346), (604, 326), (622, 318)], [(712, 268), (726, 256), (724, 238), (744, 232)], [(764, 366), (790, 352), (800, 334), (822, 326), (820, 304), (834, 292)]),
              R2=([(668, 494), (694, 490), (704, 502), (734, 492)], [(752, 432), (764, 420), (786, 424)]), L=([(454, 296), (446, 270), (456, 250), (450, 232)], [(502, 238), (512, 214), (506, 194)]))


def licuron(src, out):
    k = Kit(src, coat="shell"); f = Elder(k, 0.00096, LOOK)
    f.head(); f.trunk([(424, 470, 46), (462, 506, 57), (505, 542, 58), (540, 570, 54), (568, 594, 52)]); f.feelers(((364, 400), (347, 238)), ((334, 402), (222, 272)), 21, 8); f.shield(f.petals); f.collar(); f.case(); f.wings(f.sparks); f.legs(spurs=2); f.lantern()
    build(k, f.skin(), voxel=f.V, smooth=3, band=0.004, wband=0.022); f.eyes(); k.export(out)


if __name__ == "__main__":
    licuron(*args())
