# Saurmoth (No. 2988 of our own, grown from Slither Wing) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/saurmoth.py -- <the export's Saurmoth.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2988-Saurmoth.jpg) and the side view of its three-view sheet, whose own
# pixels nearly all its places are written in: Slither Wing reared up and grown long. A horned rust-red head with two combs
# of antennae and two tusks out of a great white mane; a furred body in white and orange that runs back low over three
# pairs of armoured legs, a fourth pair raised before the breast as scythes; two pairs of flame-edged wings at the
# shoulders and, its new feature, two smaller pairs far back along its body.
# For others: Wing (flat pieces in a picture's pixels on a bowed plane, the same on both faces), greave (a plated shin that
# runs up past the knee into a point), scaled.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, sibling, args

cb = sibling("cobaltarch"); Bird, ramp, cutout, lick, so, Fur, Sheet, Limb = cb.Bird, cb.ramp, cb.cutout, cb.lick, cb.so, cb.Fur, cb.Sheet, cb.Limb
eyes_of = sibling("excavabbit").eyes_of
poly = sibling("voltcourser").poly
tn = sibling("tanglewood"); fern = tn.fern; tn.RIB = "#55201A"
vane = sibling("glacirune").vane
lobe = sibling("uxinous").lobe
eased = sibling("mephitarch").eased

WHITE, WHITEL, WHITED = "#BDBABB", "#C9C6C5", "#93929D"
ORANGE, ORANGEL, ORANGED = "#B9522B", "#CB6A3C", "#8A3A20"
WINE, WINEL = "#5C1424", "#74202F"
RUST, RUSTL, RUSTD = "#853524", "#9C4730", "#571E17"
FLAME, FIRE, CREAM = "#8E211B", "#C4602A", "#C8C4C2"
INK = "#1D0D10"

Q = 0.00158
S = Sheet(660, 692, Q, -1)
yz = lambda X, Y: S(X, Y)[1:]
bend = lambda y: 0.55 * np.clip(np.asarray(y, float) - 0.12, 0, 1) ** 2 / 0.42                 # the rear half swings to +X


def swing(V):
    V = np.array(V, float); V[..., 0] += bend(V[..., 1]); return V


class Body(Bird):
    """Written straight, bent as it is added: whatever lies far back swings toward +X; a mirrored pair is mirrored first."""

    def out(self, V):
        return swing(V)

    def back(self, P):
        P = np.array(P, float); P[..., 0] -= bend(P[..., 1]); return P

    def add(self, name, shape, colour, bone, mirror=False, **kw):
        if mirror:
            V, F = shape; super().add(name + "L", (np.asarray(V) * (-1, 1, 1), [f[::-1] for f in F]), colour, bone.format(s="L"), **kw); name += "R"; bone = bone.format(s="R")
        super().add(name, shape, colour, bone, **kw)


TRUNK = Limb(S, [(566, 372, 50, 0, 50), (590, 420, 56, 0, 58), (606, 470, 58, 0, 60), (640, 520, 62, 0, 58), (690, 538, 62, 0, 56), (745, 537, 62, 0, 58), (805, 545, 55, 0, 55), (870, 568, 47, 0, 47), (930, 584, 34, 0, 34), (975, 598, 16, 0, 17)], ref=(0, 0.3, 1.0))
BELLY = [(515, 430), (560, 424), (578, 470), (596, 530), (640, 566), (700, 574), (745, 562), (800, 574), (860, 596), (905, 604), (985, 600), (960, 660), (560, 660)]
STRIPE = [(566, 384), (598, 372), (622, 392), (636, 440), (652, 486), (700, 512), (742, 496), (800, 512), (858, 528), (930, 546), (985, 566), (985, 590), (922, 584), (860, 562), (800, 536), (742, 540), (690, 542), (640, 518), (612, 470), (604, 424), (590, 408)]
MASKS = [poly(P, yz, e) for P, e in ((BELLY, 0.004), (STRIPE, 0.004))]
ridge = lambda P: inside(np.abs(P[:, 0]) - 0.021, 0.004) * smoothstep(-0.07, -0.03, P[:, 1]) * (P[:, 2] > np.interp(P[:, 1], [-0.1, 0.0, 0.1, 0.3, 0.5], [0.42, 0.36, 0.28, 0.22, 0.12]))


def add_body(b):
    b.add("trunk", TRUNK.shape(seg=28), WHITE, "body")
    b.add("mane", ell(S(590, 335), (0.104, 0.108, 0.092)), WHITE, "body"); b.add("ruff", ell(S(562, 384), (0.094, 0.082, 0.1)), WHITE, "body"); b.add("breast", ell(S(556, 430), (0.07, 0.058, 0.07)), WHITE, "body")
    b.add("hump", ell(S(735, 510), (0.082, 0.1, 0.062)), WHITE, "body")
    on = ["trunk", "hump", "breast"]
    b.paint(MASKS[0], ORANGE, on=on); b.paint(MASKS[1], ORANGE, on=["trunk", "hump"]); b.paint(ridge, WINE)
    b.paint(lambda P: 0.5 * smoothstep(0.17, 0.1, P[:, 2]), ORANGED, on=on)


def tone(p):
    p = np.array([p]); o = max(float(MASKS[0](p)[0]), float(MASKS[1](p)[0])) if p[0, 2] < 0.5 else 0.0
    return "wine" if ridge(p)[0] > 0.5 else "orange" if o > 0.5 else "white"


COATS = {"wine": [(0, WINE), (1, WINEL)], "orange": [(0, ORANGED), (0.3, ORANGE), (1, ORANGEL)], "white": [(0, WHITED), (0.35, WHITE), (1, WHITEL)]}


def add_fur(b, tree):
    """The mane in long locks combed back from the face, the body's coat lying toward the tail, its hem hanging a little."""
    f = Fur(b, tree); rs = np.random.RandomState(6); C = S(534, 340)
    for r, (R, n, L, w) in enumerate(((0.074, 13, 0.1, 0.05), (0.104, 15, 0.115, 0.055), (0.134, 16, 0.12, 0.058), (0.158, 15, 0.12, 0.058))):
        for j in range(n):
            a = 2 * math.pi * (j + 0.5 * (r % 2)) / n; m = np.array([math.sin(a), 0, math.cos(a)]); p = C + m * R * (1, 1, 1.0 if m[2] > 0 else 1.18) + (0, 0.018 + 0.036 * r, 0)
            f.tuft("mane", p, m * 0.55 + np.array([0, 0.9, -0.35]), L * rs.uniform(0.9, 1.2), w * rs.uniform(0.9, 1.15), COATS["white"], "body", flick=0.028, thick=0.17)
    for j in range(9):                                                      # the bib's points over the breast
        a = math.radians(-72 + 18 * j); f.tuft("bib", S(548, 414) + np.array([0.062 * math.sin(a), -0.045 * math.cos(a), -0.012 + 0.012 * abs(math.sin(a)) * 2]), (0.1 * math.sin(a), 0.1, -1), 0.1 * (1.2 - 0.3 * abs(math.sin(a))), 0.048, COATS["white"], "body", flick=0.02, thick=0.17)
    for i, X in enumerate(np.linspace(628, 958, 13)):                         # rows down the body, no two alike
        c = S(X, np.interp(X, [606, 640, 690, 745, 805, 870, 930, 975], [470, 520, 538, 537, 545, 568, 584, 598])); h = np.interp(X, [606, 690, 805, 870, 930, 975], [58, 62, 55, 47, 34, 16]) * Q
        for a in np.arange(-128, 129, 32) + (16 if i % 2 else 0):
            if abs(a) > 134:
                continue
            t = math.radians(a + rs.uniform(-6, 6)); m = np.array([math.sin(t), 0, math.cos(t)]); p = c + m * h; q = f.skin(p)[0]
            f.tuft("coat", p, (0.12 * m[0], 1, -0.12 - 0.3 * abs(m[0])), 0.092 * rs.uniform(0.85, 1.15), 0.05 * (0.7 + 0.3 * h / 0.09), COATS[tone(q)], "body", flick=0.018, thick=0.15)
    for r, (X, Y) in enumerate(((556, 500), (570, 540), (596, 575), (640, 596))):    # the belly's coat, tier under tier
        for j in range(5):
            a = math.radians(-62 + 31 * j + (12 if r % 2 else 0)); p = S(X + 22, Y - 14) + np.array([0.085 * math.sin(a), -0.085 * math.cos(a), 0]); f.tuft("belly", p, (0.3 * math.sin(a), 0.45, -1), 0.082, 0.056, [(0, ORANGED), (0.3, ORANGE), (1, ORANGEL)], "body", flick=0.012, thick=0.13)
    for j, (x, z, L) in enumerate(((0.0, 0.006, 0.12), (0.02, -0.004, 0.1), (-0.02, -0.004, 0.105), (0.013, -0.018, 0.085), (-0.013, -0.018, 0.085))):   # the tail's end
        p = S(962, 594) + (x, 0, z); b.add(f"tip{j}", lick([p, p + (x * 0.7, L * 0.5, z * 0.4 - 0.008), p + (x * 1.4, L, z + 0.004)], [0.015, 0.0145, 0.001], (0, 0.1, 1), 0.6), WINE if j < 3 else WINEL, "body", fuse=False, surface="fur")


# --- the head, half as large again as drawn, in the sheet's pixels about its middle
HC, BIG = np.array([536.0, 348.0]), 1.34
hd = lambda X, Y, x=0.0: S(HC[0] - 8 + (X - HC[0]) * BIG, HC[1] - 4 + (Y - HC[1]) * BIG, x * BIG)


def add_head(b):
    b.add("skull", ell(hd(536, 345), (0.052, 0.054, 0.05)), RUST, "head"); b.add("snout", tube([hd(532, 350), hd(518, 362), hd(510, 372)], [0.045, 0.036, 0.021]), RUST, "head")
    b.add("cheek", ell(hd(533, 362, 17), (0.026, 0.034, 0.028)), RUST, "head", mirror=True); b.add("browridge", tube([hd(507, 346, 5), hd(519, 335, 15), hd(534, 330, 24)], [0.0105, 0.0135, 0.0095]), RUST, "head", mirror=True)
    b.add("crest", tube([hd(505, 352), hd(512, 334), hd(526, 318)], [0.013, 0.02, 0.022]), RUST, "head")
    b.paint(lambda P: 0.75 * inside(np.linalg.norm((P * np.sign(P[:, :1]) * (1, 0, 0) + P * (0, 1, 1) - hd(519, 347, 20)) / (0.036, 0.046, 0.026), axis=1) - 1, 0.25), INK, on=["skull", "cheek", "snout", "browridge"])
    b.paint(lambda P: 0.6 * smoothstep(-0.2, -0.13, P[:, 1]) * (P[:, 2] < 0.62), RUSTD, on=["skull", "cheek"])


def add_horns(b):
    """The spikes swept back round the skull, the plates of the snout, the tusks and the two combs."""
    sp = lambda nm, P, r, c=(RUSTL, RUST, RUSTD): lobe(b, nm, P, [r, r * 0.86, r * 0.5, 0.0012], c, "head", seg=7, n=9, mirror=True)
    for i, (p, q, r) in enumerate((((534, 318, 10), (550, 286, 22), 11), ((540, 324, 20), (566, 302, 42), 11), ((543, 338, 27), (572, 328, 56), 12), ((541, 352, 30), (566, 356, 58), 11), ((536, 365, 28), (554, 380, 50), 10), ((527, 373, 24), (538, 394, 40), 8), ((522, 322, 4), (524, 296, 5), 8))):
        A, B_ = hd(*p), hd(*q); sp(f"horn{i}", [A, A * 0.62 + B_ * 0.38 + (0.003, 0, 0.003), A * 0.28 + B_ * 0.72 + (0.003, 0, 0.004), B_], r * Q * BIG)
    for i, (p, q, r) in enumerate((((508, 350, 4), (498, 346, 6), 5), ((505, 362, 5), (495, 361, 7), 5), ((516, 330, 9), (508, 318, 13), 6))):
        A, B_ = hd(*p), hd(*q); sp(f"scute{i}", [A, A * 0.6 + B_ * 0.4, A * 0.25 + B_ * 0.75, B_], r * Q * BIG)
    lobe(b, "tusk", [hd(528, 366, 25), hd(513, 372, 33), hd(499, 384, 31), hd(490, 399, 22), hd(489, 408, 12)], [0.014, 0.0185, 0.0165, 0.0105, 0.0012], ("#B5704C", "#98492F", "#5F2219"), "head", seg=12, n=16, mirror=True, along=[(0.4, "#98492F"), (1.0, "#4A1318")])
    for i, (X, Y, x) in enumerate(((505, 374, 5), (511, 380, 11))):
        p = hd(X, Y, x); b.add(f"fang{i}", lick([p, p + (0, -0.002, -0.013), p + (0, 0.0, -0.026)], [0.0062, 0.0048, 0.0006], (1, 0, 0), 1.0), "#4A1318", "head", fuse=False, mirror=True, surface="shell")
    A = [hd(522, 318, 9), hd(517, 288, 21), hd(521, 256, 33), hd(536, 226, 43), hd(551, 206, 48)]
    L = spline(A, n=16); t = np.linspace(0, 1, 16); w = 0.037 * np.interp(t, [0, 0.12, 0.3, 0.5, 0.8, 1], [0.1, 0.55, 1, 0.95, 0.55, 0.03]); b.add("combweb", vane(L, w, w, (0.35, -0.92, 0.15), 0.009)[0], RUSTD, "head", fuse=False, mirror=True, surface="leaf")
    fern(b, "comb", A, 0.056, "head", (0.35, -0.92, 0.15), n=19, mirror=True, tones=(RUSTD, RUST, RUSTL), droop=0.0)


# --- limbs: a wine thigh under a plate, a plated shin that runs up past the knee into a point, a clawed foot
def scaled(t, a):
    """Rust plates one over the next down a shin, each darker at its upper edge."""
    q = (t * 5.2 + 0.55 * np.abs(np.sin(a * math.pi * 2 + 0.6))) % 1.0; return ramp(q, [(0, RUSTD), (0.16, RUST), (0.75, RUST), (1, RUSTL)])


def greave(b, name, P, R, bone, flat, tones=scaled, tip=None, n=30, seg=14):
    """A limb of plates along P, R thick, flattened to 0.72 across flat; tip: where it turns to wine (a share of its length)."""
    L = spline(P, n=n); t = np.linspace(0, 1, n); r = np.interp(t, np.linspace(0, 1, len(R)), R) * (1 + 0.02 * ((t * 5.2) % 1.0)); V, F = tube(L, r, seg=seg, per=1); rows = (len(V) - 2) // seg
    s = np.concatenate([np.repeat(np.clip((np.arange(rows) - 2) / (n - 1), 0, 1), seg), [0, 1]]); a = np.concatenate([np.tile(np.arange(seg) / seg, rows), [0, 0]]); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); c = unit(*flat); V = V - np.outer(((V - L[j]) @ c) * 0.28, c)
    C = tones(s, a) * (0.94 + 0.12 * ((V - L[j])[:, 2] > 0))[:, None]
    if tip is not None:
        C = np.where((s > tip + 0.03 * np.sin(a * 6 * math.pi))[:, None], ramp(s, [(tip, WINE), (1, WINEL)]), C)
    b.add(name, outward((V, F)), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="shell", mirror=True); return L, r


def add_limbs(b):
    st = dict(fuse=False, mirror=True, surface="shell")
    for i, (bone, X, hip, knee, ank, x0, x1, x2, z) in enumerate((("leg{s}", 0, (640, 572), (590, 566), (580, 650), 34, 92, 112, 1.0), ("hind{s}", 0, (690, 578), (716, 562), (720, 650), 34, 96, 118, 1.0), ("hind{s}.001", 0, (806, 580), (846, 578), (864, 648), 30, 84, 100, 0.9))):
        H_, K_, A_ = S(*hip, x0), S(*knee, x1), S(*ank, x2); f = unit(*((A_ - H_) * (1, 1, 0) + (0.05, -0.03, 0)))
        s, c = sibling_tube([H_, (H_ + K_) / 2 + (0, 0, 0.012), K_], [0.04 * z, 0.042 * z, 0.031 * z], [(0, WINE), (1, WINEL)]); b.add(f"thigh{i}", s, None, bone, tint=c, **st)
        greave(b, f"cuisse{i}", [H_ + (0.02, 0, 0.026), (H_ + K_) / 2 + (0.006, 0, 0.034), K_ + (0, 0, 0.016)], [0.012, 0.027 * z, 0.018 * z], bone, (0, 0, 1), n=12, seg=10)
        up = K_ + unit(*(K_ - A_)) * 0.072 * z + (0.006, 0, 0.018); greave(b, f"shin{i}", [A_ + (0, 0, -0.005), A_ * 0.62 + K_ * 0.38 + f * 0.008, A_ * 0.22 + K_ * 0.78 + f * 0.012, K_ + (0, 0, 0.012), up], [0.025 * z, 0.0345 * z, 0.044 * z, 0.031 * z, 0.0015], bone, np.cross(f, (0, 0, 1)))
        for j, q in enumerate((0.25, 0.5, 0.74)):                            # the barbs behind it
            p = A_ + (K_ - A_) * q - f * 0.02 + (0.012, 0, 0); b.add(f"barb{i}{j}", lick([p, p - f * 0.014 + (0.004, 0, 0.006), p - f * 0.028 + (0.008, 0, 0.016)], [0.0105, 0.0078, 0.0008], (0, 0, 1), 0.8), WINE, bone, **st)
        F0 = A_ * (1, 1, 0) + f * 0.012 + (0, 0, 0.03 * z); b.add(f"foot{i}", outward(ell(F0, (0.034 * z, 0.04 * z, 0.03 * z), sub=3)), WINE, bone, **st); g = np.arctan2(f[1], f[0])
        for j, w in enumerate((-0.62, 0.0, 0.62, 2.7)):
            e = np.array([math.cos(g + w), math.sin(g + w), 0]); L = (0.066 if j != 1 else 0.076) * z if j < 3 else 0.045 * z; p = F0 + e * 0.02 * z
            b.add(f"claw{i}{j}", lick([p + (0, 0, 0.004), p + e * L * 0.52 + (0, 0, 0.007), p + e * L + (0, 0, -F0[2] + 0.004)], [0.0175 * z, 0.0145 * z, 0.0012], (0, 0, 1), 1.0), (WINEL, INK)[0] if j < 3 else WINE, bone, **st)
    # the raised pair: an upper arm reaching forward, a scythe hung from the elbow
    A_, B_, C_ = S(604, 462, 44), S(566, 452, 74), S(524, 424, 88); s, c = sibling_tube([A_, B_, C_], [0.036, 0.037, 0.028], [(0, WINE), (1, WINEL)]); b.add("upper", s, None, "body", tint=c, **st)
    greave(b, "bracer", [A_ + (0.022, 0, 0.022), B_ + (0.014, -0.004, 0.027), C_ + (0.004, 0, 0.018)], [0.012, 0.025, 0.016], "body", (0, 0, 1), n=12, seg=10)
    greave(b, "scythe", [S(526, 394, 92), S(519, 414, 94), S(511, 450, 96), S(508, 492, 92), S(515, 528, 86), S(536, 556, 80)], [0.0015, 0.0265, 0.0365, 0.034, 0.0215, 0.0012], "body", (0.35, -0.9, 0), tip=0.62, n=34)
    for j, Y in enumerate((436, 464, 492, 516)):
        p = S(521, Y, 92 - j); b.add(f"saw{j}", lick([p, p + (0.0, 0.012, -0.004), p + (0.002, 0.026, -0.014)], [0.011, 0.008, 0.0008], (1, 0, 0), 0.8), WINE, "body", **st)


def sibling_tube(P, R, stops):
    V, F = outward(tube(P, R, seg=14, per=5)); L = spline(P, n=40); return (V, F), ramp(((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / 39, stops)


# --- the wings, traced in the sheet's own pixels
FORE = [(640, 384), (646, 330), (660, 268), (670, 252), (671, 232), (683, 222), (686, 202), (700, 198), (706, 178), (722, 172), (730, 152), (775, 110), (815, 84), (850, 69), (881, 60), (858, 88), (838, 110), (832, 121), (846, 119), (862, 107), (854, 130), (832, 150), (825, 161), (832, 170), (846, 172), (829, 181), (813, 200), (806, 217), (815, 216), (828, 205), (820, 228), (798, 248), (786, 264), (782, 276), (790, 284), (776, 302), (760, 320), (738, 332), (700, 352), (662, 380)]
FORE_FIRE = [(650, 372), (660, 268), (674, 236), (692, 202), (712, 178), (742, 146), (790, 112), (824, 99), (829, 106), (812, 138), (822, 158), (800, 168), (808, 190), (796, 210), (799, 226), (778, 246), (780, 264), (764, 280), (768, 300), (748, 318), (700, 346)]
FORE_PALE = [(644, 380), (651, 322), (665, 262), (676, 246), (692, 246), (704, 218), (722, 184), (742, 156), (768, 132), (798, 116), (779, 158), (808, 134), (794, 168), (772, 187), (802, 170), (790, 198), (764, 230), (794, 212), (784, 234), (760, 250), (783, 249), (773, 268), (750, 286), (772, 285), (758, 303), (736, 322), (698, 348)]
FORE_WINE = [(646, 382), (674, 352), (686, 312), (692, 268), (698, 238), (716, 214), (736, 194), (757, 173), (746, 208), (754, 210), (736, 234), (744, 238), (724, 260), (732, 264), (714, 292), (721, 298), (702, 322), (712, 324), (690, 344), (668, 368)]
HIND = [(638, 388), (690, 372), (714, 346), (745, 332), (790, 326), (832, 328), (862, 335), (884, 347), (852, 345), (838, 351), (851, 362), (836, 365), (822, 370), (814, 376), (823, 384), (804, 386), (792, 396), (797, 407), (782, 403), (770, 415), (771, 428), (754, 418), (736, 426), (745, 441), (722, 434), (712, 448), (690, 434), (660, 424), (642, 408)]
HIND_FIRE = [(646, 404), (700, 370), (722, 350), (760, 336), (800, 332), (834, 338), (812, 349), (815, 360), (794, 370), (797, 380), (776, 388), (776, 402), (752, 408), (748, 419), (724, 420), (700, 429), (664, 418)]
HIND_PALE = [(642, 396), (696, 373), (724, 355), (764, 343), (802, 339), (786, 352), (804, 354), (780, 366), (793, 374), (762, 381), (775, 392), (744, 396), (752, 407), (722, 408), (704, 420), (668, 412)]
HIND_WINE = [(646, 408), (690, 384), (716, 362), (734, 352), (755, 353), (738, 366), (749, 370), (728, 381), (736, 388), (714, 395), (719, 402), (700, 404), (690, 414), (664, 413)]


class Wing:
    """Flat pieces in the sheet's pixels on a plane through root: its way out EX, bowed back toward the tip; each colour is
    laid a little thicker than the one it lies on, so that it shows on both faces."""

    def __init__(self, b, tag, root, px, EX, size, bone, high=0.9, lean=0.0):
        self.b, self.tag, self.o, self.px, self.bone = b, tag, np.array(root, float), px, bone; self.X = unit(*EX); self.N = unit(*np.cross((0, 0, 1.0), self.X)) * -1; self.s, self.h, self.l = size * Q, size * Q * high, lean

    def at(self, u, v, l):
        u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); d, z = (u - self.px[0]) * self.s, (self.px[1] - v) * self.h; r = np.hypot(d, z)
        return self.o + self.X * (d + self.l * z)[..., None] + np.array([0, 0, 1.0]) * z[..., None] + self.N * (l + 0.05 * np.sin(np.clip(r / 0.5, 0, 1) * math.pi) - 0.1 * r ** 2)[..., None]

    def lay(self, O, colour, thick, fine):
        self.b.add(f"{self.tag}{len(self.b.k.parts)}", cutout(self.at, O, thick / 2, thick, fine), colour, self.bone, fuse=False, mirror=True, surface="leaf")


def add_wings(b):
    for tag, root, px, EX, z, bone, kind, high, lean in (("fore", S(650, 385, 34), (640, 384), (0.97, 0.24, 0), 1.0, "wing{s}", 0, 0.9, 0.06), ("hind", S(660, 408, 36), (638, 396), (0.95, 0.31, 0), 1.0, "wing{s}", 1, 1.0, 0.0),
                                                         ("rearup", S(836, 510, 16), (640, 384), (0.66, 0.75, 0), 0.46, "tail", 0, 0.8, 0.2), ("rear", S(858, 532, 24), (638, 396), (0.88, 0.47, 0), 0.62, "tail", 1, 1.3, 0.0)):
        w = Wing(b, tag, root, px, EX, z, bone, high, lean); f = 26 / z
        for O, c, t in zip((FORE, FORE_FIRE, FORE_PALE, FORE_WINE) if kind == 0 else (HIND, HIND_FIRE, HIND_PALE, HIND_WINE), (FLAME, FIRE, CREAM, WINE), (0.0125, 0.0165, 0.0205, 0.0245)):
            w.lay(O, c, t, f)
        for i, P in enumerate(((((700, 300), (740, 250), (772, 196)), ((676, 300), (690, 220), (740, 156)), ((716, 318), (742, 290), (764, 262))) if kind == 0 else (((716, 376), (750, 362), (786, 346)), ((712, 402), (736, 394), (764, 384))))):
            if z > 0.9:                                                      # veins in the pale field
                w.lay(so.stroke(P, 2.6), WHITED, 0.0222, 60)


def saurmoth(src, out):
    k = Kit(src, coat="fur"); b = Body(k)
    add_body(b); add_head(b); tree = b.skin(0.0085)
    add_fur(b, tree); add_horns(b); add_limbs(b); add_wings(b)
    # all that is the body's goes with the tail's bone by where it lies along it, the hind wings with the skin they grow from
    parts = [p for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.05); n = len(k.surfaces[k.name][0]); B, T = ob.vertex_groups["body"], ob.vertex_groups["tail"]
    share = lambda y: 0.55 * float(smoothstep(0.14, 0.42, y))
    H_ = ob.vertex_groups["head"].index
    for v in ob.data.vertices[:n]:
        g = {q.group: q.weight for q in v.groups}; h = g.get(H_, 0.0)
        if h < 0.99:
            y = share(v.co[1]); T.add([v.index], y * (1 - h), "REPLACE"); B.add([v.index], (1 - y) * (1 - h), "REPLACE")
    at = n
    for p in parts:
        m = len(p["V"])
        if p["bone"] in ("body", "tail"):
            y = share(0.29 if p["bone"] == "tail" else float(p["V"][:6, 1].mean())); I = list(range(at, at + m)); T.add(I, y, "REPLACE"); B.add(I, 1 - y, "REPLACE")
        at += m
    for w in ("wingL", "wingR"):
        eased(ob, w, "body", 0.6)
    eye = [(-1.0, -0.5), (-0.4, 0.1), (0.3, 0.62), (0.95, 0.95), (1.05, 0.2), (0.6, -0.62), (-0.1, -0.86), (-0.7, -0.8)]
    pale = lambda u, v: ramp(np.clip(0.5 - 0.5 * v, 0, 1), [(0, "#C9BFB2"), (0.4, "#EFE8DC"), (1, "#F6F0E4")])
    p = hd(518.5, 347, 21); P, F, _ = k.surfaces[k.name]
    from mathutils.bvhtree import BVHTree
    skin = BVHTree.FromPolygons(b.back(P).tolist(), F)
    eyes_of(b, skin, p, (0.64, -0.76, 0.1), (0.0285, 0.0205), eye, [(None, pale, None), (so.oval(0.24, 0.5, (0.12, -0.1)), "#2A1012", None)], INK, brow=(0.05, 0.6), line=0.36, head="head", rim=1.3, shut="#D9A07C", fine=0.01)
    k.export(out)


if __name__ == "__main__":
    saurmoth(*args())
