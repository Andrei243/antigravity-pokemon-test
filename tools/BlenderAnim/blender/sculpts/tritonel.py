# Tritonel (Carpathia No. 10068, Water) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tritonel.py -- <the export's Tritonel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10068-Tritonel.jpg) and its brief (CP-dex-2-mountains, "68"): a young
# mountain newt sitting up out of the pond on its two hind feet, plump as a pear: a round head held up with round dark eyes
# and a small smile, olive brown over and flame orange from its lip down its throat and belly to the root of the tail, with
# dark spots; little hands hung before it; a low wavy crest from the brow down the back, and a long tail, finned above and
# below, that runs out behind and lifts at its end; beads of water on its skin.
#
# The export's skeleton goes on four legs: here its front legs are the arms (body from the shoulder, leg{R,L} from the elbow)
# and its hind legs carry it. The picture is mirrored (it faces right) and laid on the plane the game's front camera sees.
# The body is one line from the tip of the tail to the nape (stimara.py's Cord) run into one skin with the head and limbs.
# tritanor.py takes from here: Newt (the picture's places, the painted belly, the binding), hand, spots, frill, bead, gold.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

v = sibling("viperin")
b, Snout, off = v.b, v.Snout, v.off
SEEN, UPZ, Cord = b.SEEN, b.UPZ, b.Cord
ramp, mix, tint, build, surface_of, steady, lay_eyes = b.ramp, b.mix, b.tint, b.build, b.surface_of, b.steady, b.lay_eyes

PAL = dict(skin="#7C7043", deep="#5A5030", orange="#FB7B1D", shade="#D45C16", spot="#4A4225", fin="#A98652", finhem="#C98A4C", fintail="#8F8050", vein="#6E5C38", ink="#1D1810", bead="#A3A88C", ring="#655A34")


# ==== the newts' frame =========================================================================================================
class Newt:
    """
    A newt laid on its mirrored picture: scale px to the unit, mid the px that stands over the skeleton's middle, ground the
    px its feet stand on; turned `turn` degrees from the front camera. line: the body from the tip of the tail to the nape
    (px across, px down, half as thick, depth).
    """

    def __init__(self, k, c, scale, mid, ground, turn, line, back, belly):
        self.k, self.c, self.s, self.mid, self.g = k, c, scale, mid, ground; a = math.radians(turn)
        self.f, self.side = SEEN(-math.sin(a), 0, math.cos(a)), SEEN(math.cos(a), 0, math.sin(a))                  # the way it faces, and its near side
        self.cord = Cord([self.at(x, y, e) for x, y, _, e in line], [r / scale for _, _, r, _ in line], {q: SEEN(*w) for q, w in back.items()}, [], n=301)
        self.belly, self.capsules, self.yaw = belly, [], math.degrees(math.atan2(self.f[0], -self.f[1]))

    def at(self, px, py, e=0.0):
        return SEEN((px - self.mid) / self.s, (self.g - py) / self.s, e / self.s)

    def face(self, px, py, e, yaw, pitch):
        return Snout(self.at(px, py, e), 0, 0, 1, yaw, pitch, ground=self.g, scale=self.s, mid=self.mid, off=(0, 0))

    def limb(self, name, P, R, bone, guard=1.12, colour=None, seg=18):
        """An arm or a leg through places of the picture; the orange keeps off it."""
        P = [self.at(*p) if len(p) == 3 and not isinstance(p, np.ndarray) else p for p in P]; R = [r / self.s for r in R]
        self.k.add(name, tube(P, R, seg=seg), colour or self.c["skin"], bone); n = 8 * (len(P) - 1) + 1
        self.capsules.append((spline(P, per=8), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R) * guard)); return P

    def hand(self, name, p, d, up, r, L, spread, bone, fingers=4, thick=0.3, palm=(1.0, 1.1, 0.62), curl=0.25, claw=None, first=0.0, hold=1.0):
        """A palm at p and its fingers along d, laid flat to up; claw: (colour, length) for clawed ones;
        hold: what a claw has of its bone, the rest the body's (as much as k.weigh leaves the skin under it, or the claws come off)."""
        d = unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); x = np.cross(d, up); M = np.stack([x, d, up], 1); r, L = r / self.s, L / self.s; tips = []
        V, F = ell((0, 0, 0), (r * palm[0], r * palm[1], r * palm[2])); self.k.add(f"{name}palm", outward((V @ M.T + p, F)), self.c["skin"], bone)
        for i, a in enumerate(np.linspace(-spread, spread, fingers)):
            q = math.radians(a + first); w = d * math.cos(q) + x * math.sin(q); o = p + w * r * 0.55 + x * math.sin(q) * r * 0.25; l = L * (1 - 0.18 * abs(a) / max(spread, 1))
            P = [o, o + w * l * 0.55 + up * l * 0.05, o + w * l - up * l * curl]; self.k.add(f"{name}f{i}", tube(P, [r * thick * 1.1, r * thick, r * thick * 0.92], seg=10, per=4), self.c["skin"], bone)
            if claw:
                e = unit(*(P[2] - P[1])); C = b.claw(P[2] + e * r * thick * 0.35, e - up * 0.15, claw[1] / self.s, r * thick * 0.78, 0.4)
                tint(self.k, f"{name}c{i}", C, np.tile(srgb(claw[0]), (len(C[0]), 1)), bone, share=lambda P: {bone: np.full(len(P), hold), "body": np.full(len(P), 1 - hold)}, surface="shell")
            tips.append(P[2])
        self.capsules.append((np.array([p]), np.array([r * 1.35]))); [self.capsules.append((np.linspace(p, t, 5), np.full(5, r * thick * 2.4))) for t in tips]

    def skin(self, face):
        """The body's colours: olive over, orange under, the line between them by how far round the body's own line it runs."""
        c, cord = self.c, self.cord
        def f(P, C):
            j, a, d = cord.near(P); a = np.abs(a); kk = cord.k[j]; C = np.tile(srgb(c["skin"]), (len(P), 1)); K = list(self.belly)
            edge = np.interp(kk, K, [w[0] for w in self.belly.values()]); wave = 3.0 * np.sin(kk * 9)
            low = inside(np.radians(edge + wave - a) * cord.R[j], 0.006) * inside(d - 1.3, 0.06)
            for Q, R in self.capsules:
                D = np.linalg.norm(P[:, None] - Q[None], axis=2) - R[None]; low = low * smoothstep(0, 0.008, D.min(1))
            C = mix(C, c["deep"], 0.5 * smoothstep(55, 120, a)); C = mix(C, c["orange"], low); C = mix(C, c["shade"], low * 0.55 * smoothstep(40, 0, 180 - a) * (P[:, 2] < 0.16))
            return face(P, C, low)
        return f

    def bind(self, stops, own, still=0.45):
        """The line's bones along it; the tail gives the body as much of its own share as still says, so it sways the less."""
        c = self.cord; c.stops = stops; raw = c.share
        def share(k):
            w = raw(k); t = w["tail"]; return {**w, "tail": t * (1 - still), "body": w["body"] + t * still}
        c.share = share; self.k.weigh = c.weigh(own)

    def share(self, K):
        w = self.cord.share(np.asarray(K, float)); return lambda P, w=w: w


def spots(n, tree, name, spec, colour, bone, lift=0.0028, share=None):
    """Dark spots laid on the skin: (px, py, half as wide, half as high) of the picture, met from the way it faces."""
    V, F = [], []
    for i, (px, py, rx, ry) in enumerate(spec):
        t0 = n.at(px, py, 0); near = SEEN(0, 0, 1); hit = tree.ray_cast(Vector(t0 + near * 1.5), Vector(-near))
        if hit[0] is None: continue
        if any((np.linalg.norm(Q - np.array(hit[0]), axis=1) < G + 0.012).any() for Q, G in n.capsules): continue            # an arm or a leg is before it
        p, m = np.array(hit[0]), unit(*np.array(hit[1])); a = unit(*np.cross((0, 0, 1.0), m)); u = np.cross(m, a); o = len(V); ph = 1.7 * i
        for f, h in ((0, 1), (0.5, 1), (0.85, 0.9), (1.0, -0.9)):
            for t in ([0] if f == 0 else np.linspace(0, 2 * math.pi, 14, endpoint=False)):
                g = f * (1 + 0.09 * math.sin(2 * t + ph) + 0.06 * math.sin(3 * t + 2 * ph)); q = p + (a * math.cos(t) * rx + u * math.sin(t) * ry) / n.s * g
                e = tree.ray_cast(Vector(q + m * 0.06), Vector(-m)); s = np.array(e[0]) if e[0] is not None and np.linalg.norm(np.array(e[0]) - q) < 0.05 else q; V.append(s + m * lift * h)
        F += [[o, o + 1 + j, o + 1 + (j + 1) % 14] for j in range(14)]
        F += [[o + 1 + 14 * g + j, o + 15 + 14 * g + j, o + 15 + 14 * g + (j + 1) % 14, o + 1 + 14 * g + (j + 1) % 14] for g in range(2) for j in range(14)]
    tint(n.k, name, (np.array(V), F), np.tile(srgb(colour), (len(V), 1)), bone, share=share(np.array(V)) if share else None, surface="skin")


def frill(k, name, base, up, high, tones, bone, waves=6.0, thick=0.017, dip=0.2, sway=0.12, share=None, nq=6, sink=0.02, phase=0.0, lean=0.0):
    """
    A low wavy fin along base (places on the skin, up the way out of it at each): high its height along it, its hem in soft
    scallops, its skin in folds that go with them. tones: (root, middle, hem, fold).
    """
    m = len(base); t = np.linspace(0, 1, m); T = np.gradient(base, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross(T, up); N /= np.linalg.norm(N, axis=1, keepdims=True)
    h = np.interp(t, np.linspace(0, 1, len(high)), high); w = np.sin(t * waves * 2 * math.pi + phase); H = h * (1 - dip * (0.5 - 0.5 * w)); q = np.linspace(0, 1, nq)
    P = base[:, None] - up[:, None] * sink + (up[:, None] * (H + sink)[:, None, None] - T[:, None] * (H * lean)[:, None, None]) * q[None, :, None] + N[:, None] * (np.cos(t * waves * 2 * math.pi + phase) * h * sway)[:, None, None] * (q ** 1.3)[None, :, None]
    g = thick / 2 * (1 - 0.8 * q[None] ** 1.2) * np.clip(np.minimum(t, 1 - t) * 14 + 0.15, 0, 1)[:, None]
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); W = np.cross(du, dv); W /= np.maximum(np.linalg.norm(W, axis=2, keepdims=True), 1e-9)
    A, B = P + W * g[..., None], P - W * g[..., None]; o = m * nq; at = lambda a, c: a * nq + c; F = []
    for a in range(m - 1):
        for c in range(nq - 1):
            s = [at(a, c), at(a + 1, c), at(a + 1, c + 1), at(a, c + 1)]; F += [s, [o + z for z in s[::-1]]]
        F += [[at(a, 0), o + at(a, 0), o + at(a + 1, 0), at(a + 1, 0)], [at(a, nq - 1), at(a + 1, nq - 1), o + at(a + 1, nq - 1), o + at(a, nq - 1)]]
    for c in range(nq - 1):
        F += [[at(0, c), at(0, c + 1), o + at(0, c + 1), o + at(0, c)], [at(m - 1, c), o + at(m - 1, c), o + at(m - 1, c + 1), at(m - 1, c + 1)]]
    C = ramp(np.tile(q, m), [(0, tones[0]), (0.45, tones[1]), (0.95, tones[2])]); C = mix(C, tones[3], (np.clip(-w - 0.72, 0, 1)[:, None] * 2.6 * (1 - 0.5 * q[None]) * (q[None] > 0.1)).ravel())
    tint(k, name, outward((np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]), F)), np.vstack([C, C]), bone, share=share, surface="skin")


def bead(k, name, p, d, r, colour, bone, share=None, down=0.5):
    """A drop of water that hangs on the skin."""
    r *= 0.72; d = unit(*d); V, F = ell((0, 0, 0), (r, r, r * 1.25), sub=2); V = V * np.stack([1 - 0.42 * np.clip(V[:, 2] / r, 0, 1.3), 1 - 0.42 * np.clip(V[:, 2] / r, 0, 1.3), np.ones(len(V))], 1)
    tint(k, name, outward((V + np.array(p) + d * r * 0.25, F)), ramp(V[:, 2] / r - V[:, 0] / r * 0.4, [(-1.0, colour), (0.55, colour), (1.15, "#DDE2D2")]), bone, share=share, surface="shell")


# ==== the young one ============================================================================================================
LINE = [(782, 632, 7, 6), (772, 660, 17, -18), (736, 678, 30, -48), (682, 675, 43, -76), (612, 662, 60, -86), (524, 656, 92, -60), (440, 636, 124, -22), (392, 584, 141, 0), (352, 508, 139, 12), (314, 436, 130, 14), (276, 372, 112, 14)]
BACK = {0: (-0.8, 0.6, 0.1), 2: (-0.4, 1, 0.1), 4.5: (0, 1, 0), 5.5: (0.3, 1, -0.1), 6.5: (0.62, 0.75, -0.42), 7.5: (0.72, 0.42, -0.55), 10: (0.74, 0.3, -0.6)}
BELLY = {0: (150,), 3: (150,), 5: (128,), 6.2: (112,), 7.5: (106,), 10: (104,)}
SCALE, MID, GROUND, SIZE = 630.0, 462.0, 830.0, 0.36
LIP = [(312, 386), (290, 402), (262, 408), (224, 402), (176, 386), (152, 384), (98, 390), (20, 400), (20, 620), (345, 620), (338, 470), (330, 420)]


def round_eye(iris):
    def look(u, w):
        c = np.tile(srgb(iris), (len(u), 1)); r = np.hypot(u, w); c[(r < 0.9) & (w < -0.3)] = srgb("#8A6A50"); c[np.hypot(u / 0.64, (w - 0.02) / 0.7) < 1] = srgb("#120E0C")
        c[np.hypot((u + 0.26) / 0.27, (w - 0.36) / 0.27) < 1] = 1.0; return c
    return look


DISC = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]


def tritonel(src, out):
    k = Kit(src, coat="skin"); c = PAL
    n = Newt(k, c, SCALE, MID, GROUND, 49, LINE, BACK, BELLY); at, cord = n.at, n.cord
    k.add("trunk", cord.tube(0, 10, seg=28, step=4), c["skin"], "body"); k.add("loins", ell(cord.on(5.9, 14, -0.125)[0], (0.15, 0.15, 0.135)), c["skin"], "body")          # the hollow of its back, filled where the line bends
    n.bind([(3.4, "tail"), (5.4, "body"), (8.0, "body"), (9.6, "head")], ["body"], still=0.76)
    # it stands on its hind feet, the far one a step ahead
    for s, o, P, R, foot in ((1, "R", [(466, 676, 52), (502, 714, 98), (508, 766, 110), (506, 802, 104)], (72, 56, 41, 35), (508, 812, 116)), (-1, "L", [(352, 700, -50), (302, 726, -66), (276, 764, -62), (274, 790, -50)], (72, 58, 42, 35), (268, 802, -40))):
        n.limb(f"leg{o}", P, R, f"hind{o}")
        p = at(*foot); p[2] = 0.034; n.hand(f"foot{o}", p + n.f * 0.03, n.f + n.side * 0.18 * s, UPZ, 38, 58, 50, f"hind{o}", fingers=4, thick=0.27, palm=(0.95, 1.25, 0.62), curl=0.16)
    for s, o, P, R, d in ((1, "R", [(386, 506, 70), (420, 560, 124), (396, 616, 160)], (50, 39, 30), (-0.6, -0.65, 0.35)), (-1, "L", [(236, 508, -64), (184, 562, -58), (176, 614, -30)], (47, 37, 29), (-0.1, -1, 0.4))):
        Q = n.limb(f"arm{o}", P, R, "body"); e = SEEN(*d); p = Q[-1] + unit(*e) * 0.03
        n.capsules[-1] = (n.capsules[-1][0], n.capsules[-1][1] * 1.06); k.add(f"wrist{o}", ell(Q[-1], (0.043,) * 3), c["skin"], f"leg{o}")
        n.hand(f"hand{o}", p, e, SEEN(-0.5, 0.2, 0.8), 27, 44, 40, f"leg{o}", fingers=4, thick=0.3, curl=0.3)
    # the head
    f = n.face(238, 340, 26, -9, 4); h = f.h; px = 1 / SCALE
    k.add("skull", h.put(ell((0, 0.02, 0.02), (150 * px, 142 * px, 114 * px))), c["skin"], "head")
    k.add("muzzle", h.put(ell((0, -0.12, -0.045), (134 * px, 98 * px, 80 * px))), c["skin"], "head")
    k.add("chin", h.put(ell((0, -0.05, -0.13), (130 * px, 124 * px, 78 * px))), c["skin"], "head")
    for s in (1, -1): k.add(f"orbit{s}", h.put(ell((0.13 * s, -0.093, 0.033), (0.082, 0.08, 0.074))), c["skin"], "head")

    def face(P, C, low):
        q = (P - h.c) @ h.M; x, y, z = q.T; hd = (np.linalg.norm(q * (1, 1, 1.1), axis=1) < 0.37) & (P[:, 2] > at(0, 500)[2])
        edge = np.interp(np.abs(x), [0, 0.05, 0.1, 0.15, 0.19, 0.215, 0.25], [-0.07, -0.072, -0.083, -0.093, -0.088, -0.074, -0.12]); lip = inside(z - edge, 0.004) * inside(y - 0.055 + 0.0 * z, 0.006) * hd
        C = mix(C, c["skin"], hd * (1 - lip) * (z > -0.1)); C = mix(C, c["orange"], lip); C = mix(C, c["shade"], lip * smoothstep(-0.15, -0.185, z) * 0.6)
        for s in (1, -1): C = mix(C, c["ring"], 0.75 * inside(np.linalg.norm(q - (0.162 * s, -0.135, 0.036), axis=1) - 0.077, 0.006))
        return C
    tree = surface_of(k, 0.0072, 5)
    def on(x, z, s=1, lift=0.0):
        d = unit(x * 3.0 * s, -1, 0); p = h(np.array((x * s, -0.08, z)) + d * 0.4); return np.array(tree.ray_cast(Vector(p), Vector(-h.way(d)))[0]) + h.way(d) * lift
    for s in (1, -1):
        L = spline([(0, -0.072, 0), (0.05, -0.074, 0), (0.1, -0.085, 0), (0.15, -0.095, 0), (0.19, -0.09, 0), (0.214, -0.074, 0)], n=26)
        k.add(f"lip{s}", outward(tube([on(p[0], p[1], s) for p in L], np.interp(np.linspace(0, 1, 26), [0, 0.12, 0.2, 0.9, 1], [0.0095, 0.008, 0.0048, 0.0048, 0.0012]), seg=8, per=1)), c["ink"], "head", fuse=False)
        k.add(f"nostril{s}", outward(tube([on(0.032, -0.03, s), on(0.037, -0.023, s), on(0.045, -0.021, s)], [0.004, 0.0085, 0.0035], seg=8, per=3)), c["ink"], "head", fuse=False)
    spots(n, tree, "throat", [(286, 445, 8, 7), (242, 438, 11, 9), (200, 420, 6, 6), (164, 427, 9, 9), (224, 462, 7, 6), (186, 456, 8, 7), (130, 415, 6, 7)], c["spot"], "head")
    spots(n, tree, "spots", [(306, 505, 9, 11), (283, 534, 12, 17), (243, 530, 9, 8), (212, 512, 11, 13), (322, 562, 11, 11), (237, 572, 12, 15), (275, 576, 7, 7), (316, 602, 10, 12), (268, 616, 12, 17), (228, 602, 6, 7), (290, 656, 11, 9), (245, 640, 11, 12), (415, 684, 14, 14), (358, 702, 9, 8), (310, 698, 15, 12), (410, 724, 10, 8), (420, 642, 8, 8), (206, 546, 7, 7)], c["spot"], "body", share=lambda V: n.share(cord.k[cord.near(V)[0]]))
    # the crest: from the brow over the crown, down the back to the tail's root; the tail's fins over and under it
    A0 = np.radians([14, 34, 56, 78, 100]); H = [h((0, 0.02 + 142 * px * math.sin(a - 0.6), 0.02 + 114 * px * math.cos(a - 0.6))) for a in A0]; Hu = [h.way((0, math.sin(a - 0.6), math.cos(a - 0.6) * 1.2)) for a in A0]
    Kb = np.linspace(8.7, 4.9, 34); base = spline(H + [cord.on(q, 0)[0] for q in Kb[::3]] + [cord.on(4.9, 0)[0]], n=80); D = np.array([u for u in Hu] + [cord.on(q, 0)[1] for q in Kb[::3]] + [cord.on(4.9, 0)[1]])
    tone = (c["skin"], c["fin"], c["finhem"], c["vein"])
    ku = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, len(D)), [10, 10, 10, 10, 9.8, *Kb[::3], 4.9]); U = np.stack([np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, len(D)), D[:, i]) for i in range(3)], 1); U /= np.linalg.norm(U, axis=1, keepdims=True)
    hw = n.share(np.minimum(np.repeat(ku, 6), 10)); two = lambda w: (lambda P: {q: np.tile(g, 2) for q, g in w(P).items()})
    frill(k, "crest", base, U, np.array((26, 50, 52, 52, 48, 46, 42, 34, 14)) * px, tone, "body", waves=8.5, share=two(hw), sway=0.16, dip=0.3)
    tone = (c["skin"], c["fintail"], c["fin"], c["vein"])
    for nm, a, hi, K, w in (("over", 0, (16, 50, 58, 56, 50, 34, 10), np.linspace(5.1, 0.1, 60), 5.5), ("under", 180, (12, 40, 50, 48, 44, 30, 10), np.linspace(4.7, 0.1, 56), 4.5)):
        P = np.array([cord.on(q, a) for q in K]); frill(k, nm, P[:, 0], P[:, 1], np.array(hi) * px, tone, "tail", waves=w, share=two(n.share(np.repeat(K, 6))), sway=0.12, dip=0.24, lean=0.25)
    for i, (x, y, r) in enumerate(((276, 262, 14), (388, 380, 17), (462, 482, 21), (606, 622, 16))):
        near = SEEN(0, 0, 1); q = tree.ray_cast(Vector(at(x, y, 0) + near * 1.5), Vector(-near))
        if q[0] is None: continue
        p = np.array(q[0]); w = n.share([cord.k[cord.near(p[None])[0][0]]]) if i else None
        bead(k, f"bead{i}", p, q[1], r * px, c["bead"], "head" if not i else "body", share=(lambda P, w=w: {q: np.full(len(P), float(g[0])) for q, g in w(P).items()}) if w else None)
    build(k, skin=n.skin(face), voxel=0.0077, smooth=5, band=0.006, wband=0.034)
    E = []
    for s in (1, -1):
        w = h.way((0.62 * s, -0.78, 0.1)); E.append((steady(k, h((0.162 * s, -0.135, 0.032)), w, reach=0.0025), w))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.047, 0.049), DISC, round_eye("#5E3F2C"), c["ring"], c["ink"], up=h.way((0, 0, 1)), rimwide=1.1, shut=1.05, line=0.17, rings=30, segs=80))
    v.at_size(k, SIZE); k.export(out)


if __name__ == "__main__":
    tritonel(*args())
