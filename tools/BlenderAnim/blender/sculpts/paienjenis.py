# Paienjenis (Păienjeniș, Carpathia No. 10166), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/paienjenis.py -- <the export's Paienjenis.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10166-Paienjenis.jpg) and its brief (CP-dex-3b, "166. Paienjenis: a
# web-hanging cave spider"): Paianjenel grown into the lace weaver (paianjenel.py's Spider, on a skeleton twice as large).
# A great egg of a belly, blue-black, thrown up behind and written over in silver: a lily up its back, crescents curling
# over its flank, a scalloped edge behind; a small dark head with eight cold blue eyes and ivory jaws; long legs, dark
# between ivory joints and ivory at their ends; and from the spinneret behind, a little curtain of web hung with drops.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

pj = sibling("paianjenel")
ch = pj.ch
mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

LOOK = dict(coat="#2A3340", coatd="#191C25", sheen="#3E5263", lace="#EDE4D0", laced="#C3BDAF", net="#5C6572", limb="#262C38", limbd="#191D26", joint="#E6DAC2", tip="#D9CCB4", eye="#CDEBF4", eyed="#6FB3CF", bead="#A9DDEC", mouth="#E6DAC2", web="#D3DAE0", drop="#EAF4F8", ink="#8FC6DA")
Z = lambda *L: [(430 + a / 3, 150 + b / 3) for a, b in L]                       # the places were read off the picture enlarged three times

# The silver hand: patches, and strokes with their widths
LILY = (Z((205, 1100), (178, 1020), (212, 985), (188, 955), (206, 915), (214, 880), (188, 820), (198, 755), (240, 690), (262, 630), (300, 560), (332, 580), (322, 640), (292, 700), (306, 760), (278, 820), (238, 855), (232, 910), (238, 955), (224, 1010)),
        Z((328, 535), (340, 450), (382, 388), (405, 325), (430, 255), (495, 212), (572, 172), (556, 240), (548, 296), (484, 345), (446, 400), (434, 448), (374, 482)))
STROKES = ((Z((206, 1050), (160, 1000), (126, 962), (112, 926)), 9, 4), (Z((214, 1050), (268, 1014), (300, 986), (352, 966)), 9, 4),
           (Z((618, 380), (752, 374), (852, 426), (924, 520), (944, 640), (908, 760), (826, 852), (716, 932), (560, 978), (476, 1006)), 7, 16), (Z((622, 378), (700, 312), (800, 288), (896, 300), (976, 272), (1022, 230)), 10, 6),
           (Z((388, 672), (476, 600), (580, 548), (690, 542), (770, 604), (802, 700), (788, 806), (736, 896)), 7, 14), (Z((700, 538), (762, 512), (808, 552), (788, 594)), 7, 7), (Z((374, 748), (470, 730), (540, 702), (620, 722), (668, 782), (664, 850), (626, 908)), 9, 9), (Z((520, 700), (500, 670), (508, 640)), 8, 5),
           (Z((976, 664), (1018, 562), (1024, 452), (1070, 396), (1106, 440), (1116, 560)), 9, 6), (Z((1000, 520), (996, 424), (1030, 358), (1090, 344), (1132, 392), (1172, 348), (1212, 328), (1256, 380)), 7, 7),
           (Z((566, 334), (648, 264), (722, 232), (812, 240)), 5, 7), (Z((714, 232), (724, 166), (782, 122), (862, 116), (950, 80)), 8, 6), (Z((398, 524), (452, 478), (528, 448)), 5, 12), (Z((280, 866), (366, 838), (438, 896)), 11, 6), (Z((82, 836), (130, 806), (176, 862)), 7, 11),
           (Z((184, 680), (216, 566), (206, 480), (198, 410)), 5, 8), (Z((290, 404), (302, 494)), 10, 4), (Z((262, 322), (318, 312), (326, 250)), 8, 5), (Z((384, 284), (412, 178)), 4, 8), (Z((524, 146), (576, 92)), 4, 8), (Z((296, 1100), (380, 1040), (480, 1000)), 13, 13), (Z((1050, 215), (1110, 214), (1190, 262)), 7, 5))
DOTS = Z((500, 396), (456, 540), (290, 930), (150, 910), (155, 758), (340, 782), (1050, 690), (1094, 640), (754, 86), (1122, 590), (258, 508), (346, 366))
NETS = (Z((640, 366), (720, 322), (830, 304), (936, 340), (940, 470), (1000, 500), (960, 640), (930, 520), (860, 426), (752, 374)), Z((780, 632), (842, 690), (868, 790), (800, 838), (792, 740)))


class Weaver(pj.Spider):
    LEGS = (("hindL", ((470, 540), (420, 437), (452, 330), (538, 268)), (-60, -120, -150, -160), 1.35), ("hindR", ((536, 552), (602, 438), (640, 358), (638, 284)), (-90, -166, -178, -176), 1.4),
            ("midL2", ((452, 556), (388, 492), (354, 572), (414, 688)), (0, 50, 90, 78), 1.35), ("midL1", ((448, 574), (335, 538), (258, 634), (248, 782)), (-46, -46, -40, -44), 1.4),
            ("legL", ((452, 598), (332, 625), (295, 765), (369, 880)), (-90, -134, -154, -160), 1.5), ("legR", ((512, 604), (517, 690), (538, 792), (627, 905)), (-100, -146, -164, -150), 1.55),
            ("midR1", ((532, 592), (610, 558), (651, 676), (610, 812)), (-76, -120, -126, -128), 1.45), ("midR2", ((540, 580), (718, 492), (836, 584), (906, 790)), (-40, -96, -60, -50), 1.5))

    def egg(self):
        """The belly: an egg laid along its own line, its writing cast on it from the picture's side and from behind alike."""
        g, C = self.g, self.C; a = math.radians(41); e = np.array((math.cos(a), -math.sin(a))); c0 = np.array((648, 354.0)); t = -np.cos(np.linspace(0.05, np.pi - 0.05, 31)); P = c0 + e * (t * 230)[:, None]; w = np.sqrt(1 - t * t) * (156 + 8 * t)
        dep = lambda t: 8 + 74 * t
        V, F = g.barrel("belly", [(x, y, dep(q), r * 0.97, r, r) for (x, y), r, q in zip(P, w, t)], None, "body", ref=unit(*(R_ * 0.656 + np.array((0, 0, 0.755)))), seg=168, fuse=False)
        x, y, d = g.on(V); q = np.stack([x, y], 1); u = (q - c0) @ e / 230; v = (q - c0) @ np.array((e[1], -e[0])) / 156           # v: down the flank
        c = tone(C["coat"], len(V)); c = mix(c, C["sheen"], smoothstep(1.0, 0.1, np.hypot((x - 610) / 150, (y - 285) / 120))); c = mix(c, C["coatd"], smoothstep(0.55, 0.95, np.hypot(u, v) + 0.25 * np.clip(v, 0, 1)))
        for p in NETS:
            m = within(x, y, p, 2.0); bars = np.abs(((x * 0.8 + y * 0.6) / 26) % 1 - 0.5); c = mix(c, C["net"], m * 0.8); c = mix(c, C["laced"], m * inside(bars - 0.13, 0.08))
        far = np.full(len(V), 9.0)
        for L, w0, w1 in STROKES:
            l = np.array(L, float); s = curve(L, 41); g1, k_ = s[1:] - s[:-1], np.linspace(0, 1, 40); f = np.clip(((q[:, None] - s[None, :-1]) * g1).sum(2) / (g1 * g1).sum(1), 0, 1); dd = np.linalg.norm(q[:, None] - s[None, :-1] - f[..., None] * g1, axis=2); i = dd.argmin(1)
            ta = (i + f[np.arange(len(q)), i]) / 40; far = np.minimum(far, dd.min(1) - 0.62 * (w0 + (w1 - w0) * ta) * np.minimum(1, 0.25 + 4 * np.minimum(ta, 1 - ta)))
        for a_, b_ in DOTS:
            far = np.minimum(far, np.hypot(x - a_, (y - b_) * 0.85) - 5.2)
        c = mix(c, C["lace"], inside(far, 1.8))
        for p in LILY:
            c = mix(c, C["lace"], within(x, y, p, 1.8))
        c = mix(c, C["laced"], inside(far, 1.8) * 0.6 * smoothstep(0.1, 0.7, u)); c = mix(c, C["laced"], 0.9 * smoothstep(-0.9, -0.96, u)); tint(self.k, "belly", (V, F), c, "body", surface="skin")
        p = g.at(*(c0 + e * 226), dep(1)); s = self.U; self.k.add("spinneret", ell(p, (15 * s, 15 * s, 15 * s), sub=2), C["laced"], "body", fuse=False, surface="shell")

    def web(self):
        """A little curtain of web: two swags from the spinneret to the belly's underside, tied across, hung with drops."""
        g, C = self.g, self.C; A = curve([(836, 300), (836, 380), (812, 460), (768, 540), (704, 596), (636, 596), (590, 562)], 25); I = curve([(822, 350), (800, 430), (756, 500), (696, 548), (640, 552), (606, 530)], 25); dep = lambda x: 40 + 0.34 * (x - 620)
        for n, L, r in (("a", A, 5.4), ("b", I, 4.4)):
            g.rod(f"web{n}", [(x, y, dep(x), r) for x, y in L], C["web"], "body", seg=7, per=2, surface="glass")
        for i in (5, 9, 13, 17, 21):
            g.rod(f"tie{i}", [(*I[max(0, i - 2)], dep(I[i][0]), 4.2), (*A[i], dep(A[i][0]), 4.2)], C["web"], "body", seg=6, per=2, soft=0, surface="glass")
        for i, L in ((8, 74), (13, 60), (18, 88)):
            x, y = A[i]; d = dep(x); g.rod(f"drip{i}", [(x, y, d, 4.0), (x + 1, y + L * 0.7, d, 3.0), (x + 1, y + L * 0.86, d, 8.5), (x + 1, y + L, d, 6.5)], C["drop"], "body", seg=8, per=4, surface="glass")

    def skin(self):
        g, F, C = self.g, self.F, self.C
        def f(P, C0):
            q = F.back(P); x, y, d = g.on(P); w = np.stack([x, y], 1); c = np.array(C0); r = np.linalg.norm(q, axis=1); face = inside(r - 1.12, 0.04); jaw = (q[:, 2] < -0.62) * (q[:, 1] < 0.1)
            far = np.min([line_far(w, curve(L)) - h for L, h in (([(484, 534), (488, 546), (480, 560)], 5.5), ([(508, 540), (530, 552), (540, 572)], 5), ([(502, 552), (520, 566), (526, 584)], 4.5), ([(462, 552), (456, 560)], 4))], 0)
            c = mix(c, C["lace"], (1 - face) * inside(far, 1.8)); c = mix(c, C["sheen"], face * 0.7 * smoothstep(0.35, 0.9, q[:, 2])); return mix(c, C["mouth"], jaw * inside(np.abs(np.abs(q[:, 0]) - 0.32) - 0.4, 0.05))
        return f

    def palp(self, j, V):
        return tone(self.C["mouth"], len(V))

    def eyes(self, half=0.31):
        C = self.C
        def look(u, v):
            r = np.hypot(u, v); c = mix(tone(C["eye"], len(u)), C["eyed"], smoothstep(0.45, 0.95, np.hypot(u - 0.15, v + 0.25))); c[r > 0.88] = srgb("#0E1118"); c[np.hypot(u + 0.25, v - 0.35) < 0.3] = srgb("#FFFFFF"); return c
        ch.eyes(self.k, self.F, (0.36, -0.9, 0.0), (0.36, -0.92, 0.0), (half, half), ch.ROUND, look, C["coat"], C["ink"], lift=0.0024 * 2, line=0.2, shut=1.05, rings=12, segs=36)


def paienjenis(src, out):
    k = Kit(src, coat="skin"); C = LOOK; s = Weaver(k, 0.00114, C, floor=906, face=(465, 600, -112), size=56)
    s.head(); s.beads(); s.egg(); s.web()
    def bands(t, V):
        c = tone(C["limb"], len(V)); c = mix(c, C["limbd"], smoothstep(0.25, 0.0, t)); c = mix(c, C["joint"], inside(np.minimum(np.abs(t - 0.97) - 0.2, np.abs(t - 1.92) - 0.17), 0.05)); return mix(mix(c, C["joint"], smoothstep(2.02, 2.08, t)), "#A89C8C", 0.7 * smoothstep(2.6, 3.0, t))
    s.legs(bands); build(k, s.skin(), voxel=s.V * 0.7, smooth=3, band=0.004, wband=0.02); s.eyes(); k.export(out)


if __name__ == "__main__":
    paienjenis(*args())
