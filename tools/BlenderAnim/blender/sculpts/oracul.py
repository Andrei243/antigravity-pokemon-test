# Oracul (Carpathia No. 10120, Grass) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/oracul.py -- <the export's Oracul.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10120-Oracul.jpg) and its brief (CP-dex-4-folk-and-legends, "120"):
# the frog that conducts the pond's choir. It stands on two bent legs with long padded toes, one hand flung up and open, a
# baton of cane lifted in the other, its head thrown back and singing: a great blue throat bubble and one at each cheek, gold
# eyes on their bulges, a dark band from the nostril through the eye; its back's skin hangs as a coat with two tails, dark
# within and edged in cream, with a collar of leaves.
#
# The picture is mirrored (it faces right) and laid on the plane the game's front camera sees (tritonel.py's Newt: the trunk
# one line, painted from it). Its raised arms hang on the body for the better half, so that an attack does not throw them off.
# The rings of water at its feet and round the baton are the air's, not its body's, and are left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

t = sibling("tritonel")
b, v, off = t.b, t.v, t.off
SEEN, UPZ, Newt = b.SEEN, b.UPZ, t.Newt
ramp, mix, tint, build, surface_of, steady, lay_eyes, tress = b.ramp, b.mix, b.tint, b.build, b.surface_of, b.steady, b.lay_eyes, b.tress

PAL = dict(skin="#8CC34B", deep="#6F9F3C", cream="#F3EAC6", creamd="#D3C49C", orange="#F3EAC6", shade="#CDBE96", stripe="#4A4638", inside="#403D31", ink="#1C1A12", mouth="#5E2428", tongue="#D08A86", gold="#C99A45", goldd="#8F6426",
           bubble="#78AFE8", bubbled="#5388D4", teal="#96DECB", glint="#F4FBFF", wood="#B59A6C", woodd="#7E6844", leaf="#7DB542", leafd="#5E8E34")

M = lambda x: 1023 - x                                                                             # the picture's own px, mirrored
LINE = [(M(486), 612, 56, 8), (M(486), 556, 133, 12), (M(496), 478, 112, 10), (M(494), 420, 92, 0), (M(500), 372, 80, 0)]
BACK = {0: (0.5, 0.1, -0.86), 4: (0.5, 0.3, -0.8)}
BELLY = {0: (120,), 1: (123,), 2: (126,), 4: (120,)}
SCALE, MID, GROUND, SIZE = 760.0, 530.0, 936.0, 0.84


def frog_eye(u, w):
    r = np.hypot(u, w); c = ramp(r, [(0, PAL["gold"]), (0.62, "#D8AE5C"), (0.85, PAL["gold"]), (1, PAL["goldd"])])
    c[(np.abs(u + 0.05) < 0.72) & (np.abs(w - 0.05) < 0.5 * (1 - np.abs((u + 0.05) / 0.72) ** 2.2))] = srgb("#17130D"); c[np.hypot((u + 0.32) / 0.2, (w - 0.24) / 0.18) < 1] = 1.0; return c


def oracul(src, out):
    k = Kit(src, coat="skin"); c = PAL; px = 1 / SCALE
    n = Newt(k, c, SCALE, MID, GROUND, 32, LINE, BACK, BELLY); at, cord = n.at, n.cord
    k.add("trunk", cord.tube(0, 4, seg=30, step=4), c["skin"], "body"); k.add("paunch", ell(at(M(486), 560, 12), (133 * px, 133 * px, 112 * px)), c["skin"], "body")
    def digits(name, palm, r, tips, bone, thick=10.0, pad=17.0, arch=0.0):
        """A hand or a foot: a palm and long digits out to round pads, each through a place of the picture."""
        p = at(*palm); k.add(f"{name}palm", ell(p, tuple(q * px for q in r)), c["skin"], bone); n.capsules.append((np.array([p]), np.array([max(r) * px])))
        for i, q in enumerate(tips):
            e = at(*q[:3]); m = (p + e) / 2 + UPZ * arch * px; k.add(f"{name}{i}", tube([p, m, e], [thick * 1.35 * px, thick * px, thick * 0.95 * px], seg=12, per=5), c["skin"], bone)
            n.capsules.append((np.linspace(p, e, 7), np.full(7, 26 * px))); k.add(f"{name}p{i}", ell(e, (pad * px, pad * px, pad * 0.86 * px), sub=3), c["skin"], bone)
    # the legs
    n.limb("legR", [(M(412), 606, 60), (M(394), 684, 112), (M(380), 752, 112), (M(376), 800, 100), (M(374), 846, 98), (M(368), 878, 102)], (62, 58, 41, 38, 28, 25), "legR")
    digits("footR", (M(364), 892, 112), (34, 34, 22), [(M(288), 906, 150), (M(343), 922, 236), (M(414), 912, 186)], "legR", arch=10)
    n.limb("legL", [(M(556), 632, -52), (M(604), 700, -30), (M(566), 770, -74), (M(538), 832, -110)], (62, 46, 31, 24), "legL")
    digits("footL", (M(556), 842, -96), (36, 34, 20), [(M(622), 880, 30), (M(698), 864, -40), (M(684), 836, -130)], "legL", arch=8)
    # the arm flung up and its open hand
    n.limb("armR", [(M(420), 440, 74), (M(364), 484, 96), (M(312), 488, 92), (M(268), 452, 80)], (42, 36, 33, 23), "armR")
    digits("handR", (M(244), 430, 78), (28, 24, 26), [(M(168), 392, 84), (M(225), 357, 74), (M(274), 380, 100), (M(210), 384, 34)], "armR", thick=9.5, pad=15.5)
    # the arm with the baton: the fingers shut round it
    n.limb("armL", [(M(590), 452, -66), (M(640), 508, -36), (M(682), 514, -6), (M(744), 468, 26)], (40, 34, 31, 22), "armL")
    B0, B1 = at(M(736), 516, 46), at(M(900), 310, 30); d = unit(*(B1 - B0)); on = lambda f: B0 + (B1 - B0) * f; r0 = 9 * px
    k.add("handLpalm", ell(at(M(776), 448, 30), (30 * px, 24 * px, 27 * px)), c["skin"], "armL"); side = unit(*np.cross(d, SEEN(0, 0, 1)))
    for i, f in enumerate((0.27, 0.36, 0.45)):
        o = on(f); r = 14 * px; P = [at(M(776), 448, 30) + d * (i - 1) * 9 * px] + [o + (side * math.cos(a) + SEEN(0, 0, 1) * math.sin(a)) * r * 1.35 for a in np.radians((190, 130, 70, 10))]
        k.add(f"grip{i}", tube(P, [11 * px, 10 * px, 9.5 * px, 9.5 * px, 9 * px], seg=10, per=5), c["skin"], "armL"); k.add(f"gripp{i}", ell(P[-1], (14 * px,) * 3), c["skin"], "armL")
    k.add("point", tube([at(M(776), 440, 30), at(M(806), 420, 34), at(M(830), 422, 40)], [12 * px, 10 * px, 9.5 * px], seg=12, per=5), c["skin"], "armL"); k.add("pointp", ell(at(M(832), 422, 40), (15 * px,) * 3), c["skin"], "armL")
    S = tube([on(q) for q in (0, 0.2, 0.5, 0.6, 0.9, 1)], [r0 * 0.95, r0, r0 * 0.9, r0 * 0.82, r0 * 0.5, r0 * 0.12], seg=12, per=4); q = (np.array(S[0]) - B0) @ d / np.linalg.norm(B1 - B0)
    half = lambda P, bone: {bone: np.full(len(P), HOLD), "body": np.full(len(P), 1 - HOLD)}
    tint(k, "baton", outward(S), ramp(q + 0.02 * np.sin(q * 60), [(0, c["woodd"]), (0.04, c["wood"]), (0.5, c["wood"]), (0.56, c["woodd"]), (0.6, "#A8A86A"), (1, "#8E9458")]), "armL", share=lambda P: half(P, "armL"), surface="skin")
    # the head, thrown back and singing
    f = n.face(M(548), 288, 42, -13, 17); h = f.h; a = math.radians(HEADROLL); h.M = h.M @ np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    H = lambda x, y, z: h(np.array((x, y, z), float) * px); D = lambda x, y, z: (x * px, y * px, z * px)
    k.add("skull", h.put(ell(D(0, 24, 8), D(112, 92, 66))), c["skin"], "head")
    k.add("snout", h.put(ell(D(0, -62, 2), D(92, 88, 36), rot=(-4, 0, 0))), c["skin"], "head"); k.add("bridge", h.put(ell(D(0, -30, 26), D(70, 84, 34), rot=(-10, 0, 0))), c["skin"], "head")
    k.add("jaw", h.put(ell(D(0, -28, -74), D(96, 92, 20), rot=(19, 0, 0))), c["cream"], "head"); k.add("gorge", h.put(ell(D(0, 34, -52), D(100, 66, 46))), c["skin"], "head")
    for s in (1, -1): k.add(f"bulge{s}", h.put(ell(D(76 * s, -6, 34), D(46, 47, 43))), c["skin"], "head")
    V, F = h.put(ell(D(0, 0, -50), D(84, 54, 24), rot=(9, 0, 0))); tint(k, "gullet", (V, F), np.tile(srgb(c["mouth"]), (len(V), 1)), "head", surface="skin")
    # what it sings with


    def face(P, C, low):
        q = (P - h.c) @ h.M / px; x, y, z = q.T; hd = np.linalg.norm(q / (132, 168, 135), axis=1) < 1.05
        under = inside(z + 34, 3) * inside(y - 40, 5)
        C = mix(C, c["skin"], hd * (1 - under)); C = mix(C, c["cream"], under * hd); C = mix(C, c["creamd"], under * hd * smoothstep(-92, -108, z) * 0.6)
        lipl = inside(z - np.interp(y, [-150, -100, 0, 40], [-14, -19, -24, -26]), 2.5) * inside(y - 40, 5) * hd; C = mix(C, c["cream"], lipl)
        roof = inside(z + 25, 2.5) * inside((-40 + (y - 30) * 0.2) - z, 3) * inside(y - 24, 5) * inside(np.hypot(x / 92, (y + 62) / 88) - 0.95, 0.04) * hd
        floor = inside((-74 + 0.344 * (y + 28) + 3) - z, 3) * inside(z - (-40 + (y - 30) * 0.2), 3) * inside(np.hypot(x / 96, (y + 28) / 92) - 0.84, 0.04) * hd; C = mix(C, c["mouth"], np.maximum(roof, floor))
        # the dark band: from the nostril through the eye and down behind it to the shoulder
        sq = spline([(-118, 24, 0), (-88, 18, 0), (-40, 20, 0), (0, 22, 0), (36, 8, 0), (58, -24, 0), (70, -64, 0)], per=8); wd = np.interp(np.linspace(0, 1, len(sq)), [0, 0.12, 0.4, 0.6, 0.85, 1], [5, 9, 20, 24, 17, 10])
        C = mix(C, c["stripe"], inside(np.min(np.hypot(y[:, None] - sq[None, :, 0], z[:, None] - sq[None, :, 1]) - wd[None], axis=1), 3) * hd * (np.abs(x) > 18))
        return C
    tree = surface_of(k, 0.0072, 3)
    tint(k, "tongue", h.put(ell(D(0, -46, -66), D(58, 62, 13), rot=(17, 0, 0))), np.tile(srgb(c["tongue"]), (len(ell((0, 0, 0), (1, 1, 1))[0]), 1)), "head", surface="skin")
    for s in (1, -1):
        p, w = H(26 * s, -128, 34), h.way((0.35 * s, -0.6, 0.7)); q = tree.ray_cast(Vector(p + w * 0.1), Vector(-w))[0]
        if q is not None: k.add(f"nostril{s}", ell(np.array(q), (5.5 * px, 7.5 * px, 4.5 * px)), c["ink"], "head", fuse=False)
    see = SEEN(0, 0, 1)
    def bubble(name, p, r, spin):
        V, F = ell((0, 0, 0), (1, 1, 1), sub=4); V = np.array(V); face_ = V @ see; up = V @ SEEN(-0.45, 0.75, 0.48); warm = V @ unit(*(see + SEEN(*spin)))
        C = ramp(face_, [(-1, c["bubble"]), (0.05, c["bubbled"]), (0.45, c["bubble"]), (1, c["bubble"])]); C = mix(C, c["teal"], smoothstep(0.62, 0.95, warm) * 0.9); C = mix(C, "#A9CDF2", smoothstep(0.72, 0.9, V @ SEEN(0.3, -0.78, 0.55)) * 0.6)
        sh = np.linalg.norm(np.stack([(V - unit(*SEEN(-0.42, 0.62, 0.66))) @ SEEN(0.8, 0.6, 0) / 0.26, (V - unit(*SEEN(-0.42, 0.62, 0.66))) @ SEEN(-0.6, 0.8, 0) / 0.12], 1), axis=1)
        C = mix(C, c["glint"], inside(sh - 1, 0.12) * (up > 0.5)); C = mix(C, c["glint"], inside(np.linalg.norm(V - unit(*SEEN(-0.66, 0.3, 0.68)), axis=1) - 0.08, 0.02))
        tint(k, name, (V * np.array(r) * px + p, F), C, "head", surface="shell")
    bubble("sac", at(M(604), 402, 110), (110, 106, 100), (0.12, 0.12, 0)); bubble("cheekR", at(M(458), 362, 118), (43, 43, 43), (0.2, 0, 0)); bubble("cheekL", at(M(690), 298, -8), (34, 34, 34), (0.1, 0.1, 0))
    # the coat: its back's skin, from the nape round to under the arms, and down in two tails
    AA = np.linspace(-1, 1, 61); TT = np.linspace(0, 1, 34); G = np.zeros((61, 34, 3)); N = np.zeros((61, 34, 3))
    for i, a_ in enumerate(AA):
        deg = a_ * 104; u = abs(a_); low = np.interp(u, [0, 0.1, 0.3, 0.46, 0.6, 0.78, 0.92, 1.0], [644, 676, 734, 764, 752, 676, 566, 468])
        for j, q in enumerate(TT):
            y = 372 + (low - 372) * q; kk = np.interp(y, [372, 420, 478, 556], [4, 3, 2, 1]); flare = 0.5 + 5 * smoothstep(372, 430, y) + 16 * smoothstep(450, 640, y) + 24 * max(y - 600, 0) / 150 + 34 * smoothstep(0.45, 0.95, u) * smoothstep(440, 560, y)
            p, w = cord.on(kk, deg, flare * px); p = p.copy(); p[2] -= max(y - 556, 0) * px; w = np.array((w[0], w[1], 0)); G[i, j] = p; N[i, j] = w / np.linalg.norm(w)
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1); W = np.cross(du, dv); W /= np.maximum(np.linalg.norm(W, axis=2, keepdims=True), 1e-9); W *= np.sign((W * N).sum(2, keepdims=True)); m1, m2 = 61, 34
    uu, vv = np.meshgrid(np.abs(AA), TT, indexing="ij"); rim = np.minimum(np.clip((1 - uu) / 0.05, 0, 1), np.clip((1 - vv) / 0.05, 0, 1)); th = 0.0075 * (0.35 + 0.65 * rim)[..., None]
    V = np.vstack([(G + W * th).reshape(-1, 3), (G - W * th).reshape(-1, 3)]); o = m1 * m2; I = lambda i, j: i * m2 + j; F = []
    for i in range(m1 - 1):
        for j in range(m2 - 1): s_ = [I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)]; F += [s_, [o + z for z in s_[::-1]]]
        F += [[I(i, 0), o + I(i, 0), o + I(i + 1, 0), I(i + 1, 0)], [I(i, m2 - 1), I(i + 1, m2 - 1), o + I(i + 1, m2 - 1), o + I(i, m2 - 1)]]
    for j in range(m2 - 1): F += [[I(0, j), I(0, j + 1), o + I(0, j + 1), o + I(0, j)], [I(m1 - 1, j), o + I(m1 - 1, j), o + I(m1 - 1, j + 1), I(m1 - 1, j + 1)]]
    edge = np.maximum(smoothstep(0.90, 0.935, uu), smoothstep(0.945, 0.965, vv) * (uu > 0.5)).ravel(); outc = mix(mix(np.tile(srgb(c["skin"]), (o, 1)), c["deep"], 0.5 * smoothstep(0.55, 1, vv).ravel()), c["cream"], edge); inc = mix(np.tile(srgb(c["inside"]), (o, 1)), c["cream"], smoothstep(0.965, 0.985, uu).ravel())
    tint(k, "coat", outward((V, F)), np.vstack([outc, inc]), "body", surface="skin")
    # the collar's leaves
    for i, (P, R, ax) in enumerate((([(M(424), 392, 112), (M(462), 428, 150), (M(500), 466, 158), (M(530), 496, 150)], (10, 24, 20, 1), (0.3, 0.35, 0.9)), ([(M(636), 396, 40), (M(626), 430, 72), (M(608), 478, 92)], (10, 18, 1), (-0.3, 0.3, 0.9)),
                                    ([(M(428), 330, 70), (M(396), 346, 96), (M(364), 350, 92)], (12, 16, 1), (0.4, 0.8, 0.4)), ([(M(430), 366, 88), (M(398), 380, 108), (M(368), 382, 100)], (12, 17, 1), (0.4, 0.7, 0.5)),
                                    ([(M(440), 372, 20), (M(404), 372, 0), (M(372), 392, -30)], (14, 24, 1), (0.6, 0.7, 0.0)), ([(M(590), 372, -66), (M(618), 392, -96), (M(640), 420, -96)], (12, 20, 1), (-0.5, 0.5, -0.7)))):
        L, tt, _ = tress([at(*p) for p in P], [r * px for r in R], SEEN(*ax), 0.26, seg=12, per=5); tint(k, f"leaf{i}", L, ramp(tt, [(0, c["leafd"]), (0.4, c["leaf"]), (1, c["skin"])]), "body", surface="leaf" if "leaf" in getattr(k, "SURFACES", ()) else "skin")
    def weigh(P, W, bi):
        for o in "RL": W[:, bi["body"]] += W[:, bi[f"arm{o}"]] * (1 - HOLD); W[:, bi[f"arm{o}"]] *= HOLD
        return W
    k.weigh = weigh
    build(k, skin=n.skin(face), voxel=0.0072, smooth=3, band=0.006, wband=0.034)
    E = []
    for s in (1, -1):
        w = h.way((0.84 * s, -0.5, 0.2)); E.append((steady(k, H(112 * s, -28, 42), w, reach=0.0025), w))
    k.eye_states(lambda state: lay_eyes(k, state, E, (33 * px, 32 * px), t.DISC, frog_eye, c["skin"], c["ink"], up=h.way((0, 0, 1)), rimwide=1.12, shut=1.05, line=0.15, rings=28, segs=76))
    v.at_size(k, SIZE); k.export(out)


HOLD, HEADROLL = 0.45, -10.0

if __name__ == "__main__":
    oracul(*args())
