# Paianjenel (Păianjenel, Carpathia No. 10165), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/paianjenel.py -- <the export's Paianjenel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10165-Paianjenel.jpg) and its brief (CP-dex-3b, "165. Paianjenel: a
# cave spider"): a pale cream spider hanging head down on one thread. A round belly with faint grey marks above, a small
# head below it with eight dark eyes, two short feelers at its mouth, and eight long thin legs, each a high knee, an ankle
# and a last curved stretch drawn out to a point, two reaching up beside the thread and six hanging round.
#
# Laid out on its picture by chirpet.py's Page. paienjenis.py builds the elder on the same through sibling("paianjenel"):
# Spider.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

ch = sibling("chirpet")
Page, Frame, mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.Page, ch.Frame, ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

LOOK = dict(coat="#F0E7D0", shade="#B8AA9A", mark="#ABA59E", markd="#96908A", limb="#EADFC6", joint="#C2B4A0", tip="#A2968A", eye="#2B2724", eyel="#6E655E", bead="#39332F", mouth="#E2D5BC", thread="#EDEEEA", ink="#4B423B")


class Spider:
    def __init__(self, k, U, look, floor=886, face=(467, 602, -106), size=50):
        self.k, self.g, self.C, self.V, self.U = k, Page(k, U, 545, floor), look, 5.6 * U, U
        self.F = Frame(k, self.g.at(*face), size * U, yaw=12, pitch=-3)

    # (bone, the four joints on the picture, how far behind it each lies, how thick)
    LEGS = (("hindL", ((470, 540), (420, 437), (452, 330), (538, 268)), (-10, 14, 24, 14), 1.15), ("hindR", ((536, 552), (602, 438), (640, 358), (638, 284)), (-70, -112, -104, -80), 1.2),
            ("midL2", ((452, 556), (388, 492), (354, 572), (414, 682)), (0, 40, 74, 62), 1.15), ("midL1", ((448, 574), (335, 538), (258, 628), (250, 762)), (-40, -36, -30, -34), 1.2),
            ("legL", ((452, 598), (332, 625), (295, 765), (369, 868)), (-86, -124, -144, -150), 1.28), ("legR", ((512, 604), (517, 690), (538, 782), (620, 884)), (-92, -134, -152, -140), 1.32),
            ("midR1", ((532, 592), (610, 558), (651, 668), (610, 794)), (-66, -86, -90, -92), 1.25), ("midR2", ((538, 572), (625, 500), (690, 554), (672, 664)), (-26, -6, 16, 28), 1.2))
    BOW = 0.13

    def legs(self, look):
        """Eight limbs in three stretches: the first swells toward the knee, the last bows and runs out to a point."""
        g = self.g
        for bone, P, d, w in self.LEGS:
            Q = [np.array((*p, e), float) for p, e in zip(P, d)]; J, at = [], []
            for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
                u = b - a; n = np.array((-u[1], u[0], 0.0)); m = (P[0][0] + P[1][0]) / 2 - 545; prev = Q[i] - Q[i - 1] if i else u; s = np.sign(prev[0] * u[1] - prev[1] * u[0]) or 1.0
                shape = (((0, 7.5), (0.12, 7.0), (0.5, 9.0), (0.88, 8.2)), ((0, 10.2), (0.13, 8.0), (0.5, 7.4), (0.87, 7.0)), ((0, 8.8), (0.12, 7.0), (0.35, 6.4), (0.6, 5.2), (0.82, 3.6), (1.0, 1.3)))[i]
                for t, r in shape:
                    J.append((*(a + u * t - n * s * self.BOW * (i == 2) * 4 * t * (1 - t)), r * w)); at.append(i + t)
            at = np.array(at); g.rod(f"leg{bone}", J, lambda j, V, at=at: look(np.interp(j, np.arange(len(at)), at), V), bone, seg=10, per=4, soft=1)

    def head(self):
        F, C, g = self.F, self.C, self.g
        g.barrel("ceph", [(524, 550, -34, 44, 41, 41), (504, 564, -52, 57, 51, 50), (486, 580, -72, 52, 48, 48)], C["coat"], "head", ref=unit(*(np.array((0, 0, 1)) - R_ * 0.5)))
        F.add("face", ell((0, 0, 0.06), (1.0, 1.0, 0.98), sub=5), C["coat"]); F.add("jaw", ell((0.32, -0.62, -0.78), (0.36, 0.42, 0.48)), C["mouth"], both=True)
        for s, P in ((1, [(498, 636, -136, 9), (510, 660, -146, 9), (506, 680, -152, 8), (516, 692, -156, 4.5)]), (-1, [(436, 628, -124, 9), (420, 644, -134, 9), (418, 666, -142, 8), (434, 680, -148, 4.5)])):      # the feelers at the mouth
            g.rod(f"palp{s}", P, self.palp, "head", seg=8, per=4)

    def palp(self, j, V):
        return mix(tone(self.C["limb"], len(V)), self.C["joint"], smoothstep(1.7, 2.4, j))

    BEADS = ((0.86, -0.62, 0.22, 0.17), (0.52, -0.84, 0.52, 0.135), (0.2, -1.0, -0.36, 0.1))

    def beads(self):
        """The six small eyes round the great pair, each a bead with its light."""
        for i, (x, y, z, r) in enumerate(self.BEADS):
            n = unit(x, y, z); p = n * (1.0, 1.0, 0.98) + (0, 0, 0.06)
            V, F = ell((0, 0, 0), (r, r, r), sub=2); c = tone(self.C["bead"], len(V)); c[np.linalg.norm(V / r - unit(-0.3, -0.75, 0.6), axis=1) < 0.55] = srgb("#FFFFFF" if r > 0.12 else self.C["bead"])
            for s in (1, -1):
                q = (V if s > 0 else V * (-1, 1, 1)) + p * (s, 1, 1); f = F if s > 0 else [list(t)[::-1] for t in F]; tint(self.k, f"bead{i}{s}", (q * self.F.g @ self.F.M.T + self.F.c, f), c if s > 0 else c, "head", surface="shell")

    def belly(self):
        """The round belly, with the grey marks the picture gives it, on both of its faces."""
        g, C = self.g, self.C; c0, r = (534, 458), 95; t = -np.cos(np.linspace(0.07, np.pi - 0.07, 25))
        V, F = g.barrel("belly", [(c0[0] + 0.16 * r * u, c0[1] - r * u, 8 + 10 * u, r * w, r * w, r * w) for u, w in zip(t, np.sqrt(1 - t * t))], None, "body", ref=tuple(-B_), side=tuple(R_), seg=120, fuse=False)
        x, y, d = g.on(V); q = np.stack([x, y], 1); c = tone(C["coat"], len(V)); c = mix(c, C["shade"], 0.95 * smoothstep(0.82, 0.92, np.hypot(x - c0[0] + 14, y - c0[1] + 16) / r))
        front = smoothstep(14, 0, d - 8)
        for y0, w in ((408, 26), (440, 38), (474, 44)):                      # three pale chevrons down the back, for whoever sees it from behind
            c = mix(c, C["mark"], (1 - front) * inside(line_far(q, curve([(533 - w, y0 + 14), (533 - w * 0.5, y0), (533, y0 + 7), (533 + w * 0.5, y0), (533 + w, y0 + 14)])) - 5, 1.8))
        for L, w in (([(492, 513), (490, 496), (491, 476), (493, 452)], 16), ([(492, 500), (474, 492), (463, 476)], 10), ([(492, 500), (514, 494), (534, 480)], 10), ([(521, 438), (538, 428), (556, 430), (570, 444)], 12), ([(464, 420), (474, 424), (479, 436)], 10), ([(533, 410), (543, 405)], 10), ([(562, 407), (580, 414)], 9), ([(516, 462), (526, 458)], 9)):
            l = curve(L); c = mix(c, C["mark"], front * inside(line_far(q, l) - w * 0.62, 1.8))
        c = mix(c, C["markd"], front * inside(np.hypot((x - 492) / 8, (y - 470) / 10) - 1, 0.25)); c = mix(c, "#FFFEF8", inside(np.hypot(((x - 497) * 0.75 + (y - 415) * -0.66) / 19, ((x - 497) * 0.66 + (y - 415) * 0.75) / 11) - 1, 0.12))
        tint(self.k, "belly", (V, F), c, "body", surface="skin")

    def thread(self, top=236):
        g = self.g; g.rod("thread", [(540, 392, 8, 18), (541, 364, 8, 11), (542, 344, 8, 6), (543, 330, 8, 4.6), (543, top + 40, 8, 4.6), (543, top, 8, 4.4)], self.C["thread"], "body", seg=8, per=3)

    def skin(self):
        g, F, C = self.g, self.F, self.C
        def f(P, C0):
            q = F.back(P); x, y, d = g.on(P); w = np.stack([x, y], 1); c = np.array(C0); face = inside(np.linalg.norm(q - (0, 0, 0.0), axis=1) - 1.1, 0.04)
            c = mix(c, C["mark"], (1 - face) * inside(np.minimum(line_far(w, curve([(478, 541), (486, 548), (482, 558)])), np.minimum(line_far(w, curve([(504, 546), (522, 553)])), line_far(w, curve([(506, 558), (514, 568)])))) - 3.2, 1.6))
            c = mix(c, C["shade"], 0.8 * (1 - face) * smoothstep(592, 606, y + 0.35 * (x - 500))); return mix(c, C["joint"], 0.8 * inside(np.abs(np.linalg.norm(q, axis=1) - 1.12) - 0.05, 0.05) * (q[:, 1] < 0.6))
        return f

    def eyes(self, half=0.31):
        C = self.C; look = ch.glossy(C["eye"], C["eyel"], glint=(-0.2, 0.34, 0.34), second=(0.4, -0.4, 0.0))
        ch.eyes(self.k, self.F, (0.36, -0.9, 0.0), (0.36, -0.92, 0.0), (half, half), ch.ROUND, look, C["coat"], C["ink"], lift=0.0024 * self.U / 0.00057, line=0.2, shut=1.05, rings=12, segs=36)


def paianjenel(src, out):
    k = Kit(src, coat="skin"); s = Spider(k, 0.00057, LOOK); C = LOOK
    s.head(); s.beads(); s.belly(); s.thread()
    s.legs(lambda t, V: mix(mix(tone(C["limb"], len(V)), C["joint"], 0.85 * inside(np.minimum(np.abs(t - 1.0), np.abs(t - 2.0)) - 0.035, 0.03)), C["tip"], 0.8 * smoothstep(2.45, 2.95, t)))
    build(k, s.skin(), voxel=s.V * 0.62, smooth=3, band=0.002, wband=0.01); s.eyes(); k.export(out)


if __name__ == "__main__":
    paianjenel(*args())
