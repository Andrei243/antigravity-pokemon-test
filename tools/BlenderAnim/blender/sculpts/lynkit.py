# Lynkit (Carpathia No. 10001) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/lynkit.py -- <the export's Lynkit.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10001-Lynkit.jpg) and its brief (CP-dex-1-plateau.md, 1): a round
# lynx kitten in soft moss green standing foursquare on paws too big for it, the haunches great soft ovals, the legs
# short and thick; big amber eyes in cream lids, a small muzzle cream from lip to throat, dark spots on brow, shoulder and
# back; a ruff of pale moss that hangs from its cheeks in leafy scallops; tall ears lined tan with cream hair, on each
# point two sprigs of fir; a stub of a tail turned up, black at its end and cream beneath. Firlynx's first stage: the
# ears' sprigs, the paws and the eyes are its own (firlynx.py).
#
# The frame of the two cats and the two foxes of this lot is here: Side (a body drawn facing front and turned aside, with
# limbs, paws and tufts), and tuft (a point of fur run into the skin, for an outline that breaks without a line inside).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

ie = sibling("iepurel")
lu, f_, mu = ie.lu, ie.lu.f_, ie.lu.mu
Fur, Frame, loft, lick, mix, tint, build = lu.Fur, lu.Frame, lu.loft, lu.lick, lu.mix, lu.mu.tint, lu.build
lock, steady = f_.lock, f_.steady

COAT, SHADE, SPOT = "#8EA56A", "#6F8752", "#4B6B3B"
CREAM, CREAM2 = "#F1ECC8", "#D3C6A2"
MOSS, MOSS2, MOSS3 = "#C6DA82", "#A9BC62", "#8DA24E"
FIR, FIR2, TAIL = "#2C5337", "#48764C", "#24241F"
EARIN, NOSE, INK, LINE = "#C4B38A", "#6E7F4E", "#1D1A12", "#8E8566"


# ==== the frame ==================================================================================================================
class Side(ie.Turn):
    """A four-legged body drawn facing front, turned aside by yaw degrees (toward -X below nought) as a whole."""

    def __init__(self, k, yaw, o=(0, 0, 0)):
        super().__init__(yaw, o); self.k, self.yaw = k, yaw

    def add(self, name, shape, colour, bone, **kw):
        self.k.add(name, self.put(shape), colour, bone, **kw)

    def trunk(self, rows, colour, sq=2.1, name="trunk", seg=28):
        """Rows of (y, z, half width, down to the belly, up to the back)."""
        self.add(name, loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in rows], (0, 0, 1), sq=sq, seg=seg), colour, "body")

    def limb(self, name, s, rows, colour, bone, sq=2.0):
        """Rows of (x, y, z), half its width, how far ahead, how far behind; s its side."""
        self.add(name, loft([((x * s, y, z), w, a, b) for (x, y, z), w, a, b in rows], (0, 1, 0), sq=sq), colour, bone)

    def paw(self, tag, c, w, l, h, colour, line, bone, yaw=0.0, **kw):
        paw(self.k, tag, self(*c), w, l, h, colour, line, bone, yaw=self.yaw + yaw, **kw)

    def tuft(self, name, p, d, L, w, colour, bone, n=(0, 0, 1), **kw):
        tuft(self.k, name, self(*p), self.way(*d), L, w, colour, bone, self.way(*n), **kw)


def tuft(k, name, p, d, L, w, colour, bone, n=(0, 0, 1), f=0.6, flick=0.14, sink=0.5):
    """A point of fur that is one with the skin: thick at its root, which is sunk, bent a little off the body (n) at its
    end. It breaks the outline and leaves no line on the coat."""
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d)))
    P = [p - d * L * sink, p, p + d * L * 0.42 + n * L * flick * 0.1, p + d * L * 0.75 + n * L * flick * 0.45, p + d * L + n * L * flick]
    k.add(name, lick(P, [w * 0.9, w, w * 0.86, w * 0.52, w * 0.12], n, f), colour, bone)


def paw(k, tag, c, w, l, h, colour, line, bone, yaw=0.0, claws=None, crease=1.0, claw=0.06):
    """A cat's great soft paw on the ground at c (under the wrist): a domed pad and four round toes in an arch, the middle
    two ahead, parted by three short creases that run over their front."""
    a = math.radians(yaw); fw, sd, up = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0]), np.array([0, 0, 1.0]); c = np.array(c, float)
    k.add(f"paw{tag}", ell(c + up * h * 0.5, (w * 0.49, l * 0.47, h * 0.54), rot=(0, 0, yaw)), colour, bone)
    T = (-0.36, -0.125, 0.125, 0.36)
    for i, t in enumerate(T):
        q = c + sd * t * w * 0.98 + fw * l * (0.35 - 0.7 * t * t) + up * h * (0.45 - 0.16 * abs(t))
        k.add(f"pawtoe{tag}{i}", ell(q, (w * 0.158, l * 0.24, h * 0.45), rot=(0, 0, yaw - 18 * t)), colour, bone)
        if claws:
            b = q + fw * l * 0.17 + up * h * 0.02; L = l * 0.26; r = w * claw
            k.add(f"claw{tag}{i}", lick([b - fw * L * 0.3, b + fw * L * 0.3, b + fw * L * 0.62 - up * L * 0.2, b + fw * L * 0.84 - up * L * 0.62], [r, r, r * 0.7, 0.001], sd, 0.85), claws, bone, fuse=False, surface="shell")
    for i, t in enumerate((-0.243, 0.0, 0.243)):
        P = [c + sd * t * w * 0.99 + fw * l * (e - 0.75 * t * t) + up * h * z for e, z in ((0.41, 0.86), (0.505, 0.75), (0.575, 0.56), (0.585, 0.36))]
        k.add(f"crease{tag}{i}", tube(P, [w * 0.007 * crease, w * 0.017 * crease, w * 0.019 * crease, w * 0.009 * crease], seg=6, per=3), line, bone, fuse=False)


def patches(k, tree, name, places, colour, bone, flat=0.42):
    """Spots laid flush on the skin where rays toward it land: (from, toward, half across, half along, along)."""
    for i, (o, d, a, b, up) in enumerate(places):
        d = unit(*d); h = tree.ray_cast(Vector(np.array(o, float)), Vector(d))
        if h[0] is None:
            print("LY: a spot missed", name, i); continue
        n = np.array(h[1]); n = n if n @ d < 0 else -n
        k.decal(np.array(h[0]), n, (a, b), colour, up=unit(*(np.array(up, float) - n * (np.array(up, float) @ n))), eps=0.0018, rings=3, segs=20)


# ==== Lynkit =====================================================================================================================
# Skeleton: body (0, 0.03, 0.22), head (0, -0.092, 0.288), ears (+-0.071, -0.134, 0.432), forelegs (+-0.07, -0.09, 0.15),
# hind legs (+-0.07, 0.11, 0.15), tail (0, 0.174, 0.264).
VOXEL, SMOOTH, YAW = 0.0054, 3, -13
TAILP = [(0, 0.17, 0.268), (0, 0.214, 0.266), (0.0, 0.25, 0.286), (0.0, 0.264, 0.322), (0.0, 0.252, 0.352)]
TAILR = [0.038, 0.034, 0.035, 0.04, 0.036]


def add_body(k, T):
    T.trunk([(-0.158, 0.232, 0.05, 0.06, 0.06), (-0.13, 0.226, 0.076, 0.088, 0.084), (-0.08, 0.222, 0.087, 0.096, 0.092), (-0.01, 0.222, 0.084, 0.088, 0.09), (0.06, 0.226, 0.086, 0.086, 0.09),
             (0.12, 0.23, 0.087, 0.09, 0.094), (0.165, 0.228, 0.071, 0.077, 0.076), (0.188, 0.226, 0.042, 0.046, 0.046)], COAT)
    T.add("neck", loft([((0, -0.09, 0.262), 0.074, 0.07, 0.07), ((0, -0.13, 0.31), 0.074, 0.066, 0.07), ((0, -0.145, 0.35), 0.074, 0.066, 0.07)], (0, 1, 0)), COAT, "head")
    for s, side, dy in ((1, "R", -0.026), (-1, "L", 0.018)):
        T.limb(f"fore{side}", s, [((0.058, -0.1, 0.235), 0.044, 0.058, 0.06), ((0.07, -0.098, 0.18), 0.049, 0.054, 0.058), ((0.076, -0.09 + dy * 0.5, 0.13), 0.047, 0.048, 0.05), ((0.079, -0.096 + dy * 0.85, 0.085), 0.045, 0.045, 0.045),
                                  ((0.08, -0.102 + dy, 0.045), 0.046, 0.045, 0.043)], COAT, f"leg{side}")
        T.paw(f"f{side}", (0.082 * s, -0.122 + dy, 0), 0.122, 0.13, 0.078, CREAM, LINE, f"leg{side}", yaw=6 * s)
    for s, side, dy in ((1, "R", 0.012), (-1, "L", -0.03)):
        T.limb(f"hind{side}", s, [((0.05, 0.115, 0.255), 0.05, 0.066, 0.064), ((0.068, 0.11 + dy * 0.2, 0.2), 0.054, 0.074, 0.07), ((0.077, 0.104 + dy * 0.4, 0.15), 0.05, 0.062, 0.062), ((0.08, 0.122 + dy * 0.8, 0.105), 0.042, 0.043, 0.047),
                                  ((0.081, 0.136 + dy, 0.07), 0.04, 0.04, 0.042), ((0.081, 0.134 + dy, 0.04), 0.041, 0.041, 0.04)], COAT, f"hind{side}")
        T.paw(f"h{side}", (0.082 * s, 0.114 + dy, 0), 0.108, 0.118, 0.068, CREAM, LINE, f"hind{side}", yaw=5 * s)
    k.add("tail", tube(T.pts(TAILP), TAILR, seg=20), COAT, "tail")
    # points of fur on the outline: the breast, the elbows, behind the thighs, under and over the tail's end
    for i, (x, y, z, dx, L, w) in enumerate(((0.0, -0.188, 0.235, 0.0, 0.05, 0.022), (0.036, -0.178, 0.25, 0.25, 0.045, 0.02), (-0.036, -0.178, 0.25, -0.25, 0.045, 0.02), (0.02, -0.176, 0.198, 0.1, 0.045, 0.02), (-0.024, -0.174, 0.196, -0.1, 0.045, 0.02))):
        T.tuft(f"bib{i}", (x, y + 0.004, z), (dx, 0.12, -1), L, w, CREAM, "body", n=(0, -1, 0.1), flick=0.24)
    for s, side in ((1, "R"), (-1, "L")):
        T.tuft(f"elbow{side}", (0.08 * s, -0.05, 0.156), (0.0, 0.35, -1), 0.036, 0.034, COAT, f"leg{side}", n=(0, 1, 0), f=0.5)
        T.tuft(f"breech{side}", (0.066 * s, 0.168, 0.18), (0, 0.3, -1), 0.036, 0.034, COAT, f"hind{side}", n=(0, 1, 0), f=0.5)
    for i, (x, y, z, d, L, c) in enumerate(((0.0, 0.244, 0.25, (0, 0.75, -0.66), 0.036, CREAM), (0.016, 0.222, 0.242, (0.2, 0.6, -0.8), 0.032, CREAM), (-0.014, 0.23, 0.244, (-0.2, 0.7, -0.7), 0.032, CREAM), (0.0, 0.288, 0.29, (0, 0.75, -0.1), 0.026, CREAM))):
        T.tuft(f"tailpoint{i}", (x, y, z), d, L, 0.017, c, "tail", n=(0, 1, 0), f=0.8)


def head_frame(k, T):
    return Frame(k, T(0, -0.154, 0.392), 0.1235, yaw=6, pitch=-1)


# the ruff's locks: root, way, length, half width, tone, how deep (the head's measures): a dark row behind, the pale before
RUFF = [((0.74, 0.4, 0.16), (0.85, 0.5, -0.3), 0.55, 0.28, MOSS2), ((0.8, 0.38, -0.16), (0.8, 0.45, -0.7), 0.64, 0.3, MOSS2), ((0.76, 0.32, -0.5), (0.5, 0.42, -1), 0.66, 0.3, MOSS2), ((0.58, 0.22, -0.76), (0.25, 0.3, -1), 0.6, 0.28, MOSS2),
        ((0.8, 0.12, 0.22), (1, 0.2, 0.05), 0.5, 0.25, MOSS), ((0.88, 0.06, -0.06), (1, 0.2, -0.5), 0.58, 0.28, MOSS), ((0.86, 0.0, -0.36), (0.75, 0.2, -0.9), 0.6, 0.29, MOSS), ((0.72, -0.1, -0.62), (0.4, 0.15, -1), 0.58, 0.28, MOSS), ((0.52, -0.22, -0.82), (0.12, 0.08, -1), 0.46, 0.24, MOSS)]


def leaf_lock(p, d, L, w, n, seed):
    """A scallop of moss: a broad lock whose lower edge is cut in three round lobes, one long and two short."""
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d); rs = np.random.RandomState(seed)
    S = [lock(p, d, L, w * 0.8, n, flick=0.12, f=0.62, sink=0.3, shape=(0.9, 1.0, 1.0, 0.72))]
    for j in (1, -1):
        S.append(lock(p + s * j * w * 0.55 + d * L * 0.02, d + s * j * (0.5 + rs.uniform(-0.12, 0.12)), L * (0.8 + rs.uniform(-0.1, 0.06)), w * 0.62, n, flick=0.14, f=0.66, sink=0.3, shape=(0.9, 1.0, 1.0, 0.72)))
    return f_.joined(S)


def add_head(k, F):
    F.add("skull", ell((0, 0, 0.02), (0.99, 0.96, 0.95)), COAT)
    F.add("cheek", ell((0.42, -0.24, -0.42), (0.5, 0.56, 0.46)), COAT, both=True)
    F.add("bridge", tube([(0, -0.74, 0.2), (0, -0.92, -0.1), (0, -0.98, -0.34)], [0.3, 0.24, 0.2]), COAT)
    F.add("muzzle", ell((0.15, -0.88, -0.56), (0.27, 0.27, 0.22)), CREAM, both=True)
    F.add("chin", ell((0, -0.76, -0.78), (0.26, 0.26, 0.17)), CREAM)
    F.add("nose", outward(ell((0, -1.15, -0.37), (0.165, 0.09, 0.1), sub=3, deform=lambda V: V * np.stack([1 + 0.45 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    tip, d, ac, face = f_.ear(F, (0.58, 0.12, 0.52), (0.42, 0.08, 1), 1.3, 0.56, (COAT, FIR, EARIN, CREAM, CREAM), tip=0.82, cup=0.34)
    for i, (o, way, L, w) in enumerate((((0.0, 0, -0.05), d + ac * 0.3, 0.86, 0.33), ((-0.06, 0.02, -0.12), d - ac * 0.5, 0.62, 0.26))):
        a, b = f_.sprig(tip + np.array(o), way, face, L, w, pairs=5, bend=0.04, fat=1.55)
        F.add(f"sprig{i}a", a, FIR, both=True, bone="ear{s}", fuse=False, surface="leaf")
        F.add(f"sprig{i}b", b, FIR2, both=True, bone="ear{s}", fuse=False, surface="leaf")
    # a tuft on the crown, blown back
    for i, (x, dx, L) in enumerate(((-0.14, -0.35, 0.34), (0.04, 0.1, 0.4), (0.2, 0.5, 0.32))):
        tuft(k, f"crown{i}", F.at((x, -0.02, 0.92)), F.way((dx, 0.8, 0.55)), L * F.g, 0.12 * F.g, COAT, "head", F.way((0, -0.4, 1)))
    F.add("puff", ell((0.66, 0.14, -0.32), (0.44, 0.38, 0.56)), MOSS2, both=True, surface="leaf")
    for i, (p, d, L, w, c) in enumerate(RUFF):
        n = unit(p[0] * 0.8, -0.8 if i > 3 else 0.35, 0.2)
        F.add(f"ruff{i}", leaf_lock(p, d, L, w, n, i), c, both=True, fuse=False, surface="leaf")


def skin(F, T):
    ends = spline(TAILP, n=33)
    def colour(P, C):
        p = T.back(P); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; q = F.back(P); a = np.abs(q[:, 0])
        hd = inside(np.linalg.norm(q * (0.95, 0.85, 0.9), axis=1) - 1.18, 0.04); body = 1 - hd
        # the pale underside and breast, its edge in points
        jag = 0.007 * tri(y * 26)
        C = mix(C, CREAM, smoothstep(0.006, -0.006, z - 0.166 - jag) * (z > 0.115) * smoothstep(-0.07, -0.055, y) * smoothstep(0.1, 0.085, y) * smoothstep(0.075, 0.07, x) * body)
        w = np.interp(z, [0.13, 0.17, 0.22, 0.28, 0.34], [0.03, 0.05, 0.062, 0.058, 0.05]) + 0.008 * tri(z * 24)
        C = mix(C, CREAM, smoothstep(0.004, -0.004, x - w) * smoothstep(-0.105, -0.12, y) * (z > 0.12) * body)
        # the tail: black at its end, cream beneath
        d = np.linalg.norm(p[:, None] - ends[None], axis=2); t = d.argmin(1) / 32; tl = (d.min(1) < 0.05) * smoothstep(0.195, 0.205, y)
        C = mix(C, CREAM, tl * smoothstep(0.004, -0.004, (z - np.interp(t, [0, 0.5, 0.75], [0.246, 0.25, 0.3])) - 0.0) * (t < 0.7) * (y > 0.2) * smoothstep(0.236, 0.244, y + 0.4 * (0.262 - z)))
        C = mix(C, TAIL, tl * smoothstep(-0.02, 0.02, t - 0.72 - 0.05 * tri(np.arctan2(p[:, 0], y - 0.26) * 0.9)))
        # the face: cream lips that run back along the jaw and under it
        top = np.interp(a, [0.0, 0.12, 0.3, 0.48, 0.66, 0.85, 1.0], [-0.48, -0.42, -0.42, -0.56, -0.56, -0.62, -0.8])
        return mix(C, CREAM, smoothstep(0.03, -0.03, q[:, 2] - top) * smoothstep(0.05, -0.05, q[:, 1] - 0.1) * hd)
    return colour


EYE = [(p[0], p[1]) for p in spline([(-1.12, -0.42, 0), (-0.86, 0.32, 0), (-0.32, 0.88, 0), (0.35, 0.98, 0), (0.9, 0.62, 0), (1.05, -0.02, 0), (0.78, -0.68, 0), (0.15, -0.98, 0), (-0.55, -0.86, 0)], per=4, closed=True)]


def amber(u, v):
    """The open eye, u outward: amber dark above and bright low, a tall brown pupil, a round glint high toward the nose."""
    c = mix(np.tile(srgb("#F2B45C"), (len(u), 1)), "#7A4312", smoothstep(-0.35, 0.75, v)); c = mix(c, "#4E280C", smoothstep(0.7, 0.95, np.hypot(u, v)))
    c[np.hypot((u + 0.04) / 0.36, (v - 0.02) / 0.56) < 1] = srgb("#2E1708")
    c[np.hypot((u + 0.26) / 0.24, (v - 0.38) / 0.26) < 1] = (0.97, 0.97, 0.94)
    return c


def add_marks(k, F, T, tree):
    # brow: a spot over each eye, five on the forehead
    way = lambda p: (np.array(F.at(np.array(p) * 2.2)), -F.way(p))
    up = F.way((0, -0.4, 1))
    L = [((0.36, -0.72, 0.56), 0.13, 0.1), ((-0.36, -0.72, 0.56), 0.13, 0.1), ((0.17, -0.62, 0.74), 0.068, 0.11), ((-0.17, -0.62, 0.74), 0.068, 0.11), ((0.0, -0.5, 0.86), 0.062, 0.1), ((0.3, -0.42, 0.84), 0.085, 0.125), ((-0.3, -0.42, 0.84), 0.085, 0.125)]
    patches(k, tree, "brow", [(*way(p), a * F.g, b * F.g, up) for p, a, b in L], SPOT, "head")
    # back, haunch and shoulder: few and large, longer along the body
    S = [(0.15, 22, 0.012, 0.019), (0.105, 48, 0.013, 0.021), (0.055, 24, 0.012, 0.022), (0.02, 52, 0.011, 0.018), (-0.02, 26, 0.012, 0.02), (0.15, 66, 0.012, 0.018), (0.108, 82, 0.01, 0.014), (0.06, 74, 0.01, 0.014),
         (-0.092, 70, 0.012, 0.018), (-0.066, 88, 0.0105, 0.016), (-0.108, 96, 0.009, 0.013)]
    P = []
    for s in (1, -1):
        for y, a, r, l in S:
            r_ = math.radians(a); d = np.array([math.sin(r_) * s, 0, math.cos(r_)]); P.append((T(*(np.array([0, y, 0.215]) + d * 0.3)), -T.way(*d), r, l, T.way(0, 1, 0.15)))
    P.append((T(0, 0.09, 0.6), (0, 0, -1), 0.011, 0.019, T.way(0, 1, 0))); P.append((T(0, 0.0, 0.6), (0, 0, -1), 0.011, 0.018, T.way(0, 1, 0)))
    patches(k, tree, "back", P, SPOT, "body")


def lynkit(src, out):
    k = Kit(src, coat="fur"); T = Side(k, YAW)
    add_body(k, T)
    F = head_frame(k, T)
    add_head(k, F)
    fur = Fur(k, VOXEL, SMOOTH, 1)
    add_marks(k, F, T, fur.tree)
    # the mouth: a stroke down from the nose, a corner each way turned down
    k.add("split", tube([ie.cast(fur.tree, F, 0, z) for z in (-0.44, -0.52, -0.6)], [0.02 * F.g] * 3, seg=6, per=3), INK, "head", fuse=False)
    for s in (1, -1):
        k.add(f"mouth{s}", tube([ie.cast(fur.tree, F, s * x, z) for x, z in ((0.0, -0.6), (0.07, -0.655), (0.15, -0.7), (0.23, -0.71))], [0.02 * F.g, 0.022 * F.g, 0.02 * F.g, 0.01 * F.g], seg=6, per=3), INK, "head", fuse=False)
    E, N, H = (0.53, -0.82, -0.02), (0.5, -0.86, 0.02), (0.29, 0.3)
    F.patch(E, N, (H[0] * 1.42, H[1] * 1.36), CREAM, both=True, outline=EYE, eps=0.0022, rings=10, segs=64)
    build(k, skin(F, T), voxel=VOXEL, smooth=SMOOTH, band=0.004, wband=0.03)
    lu.eyes(k, F, E, N, H, EYE, amber, CREAM, INK, rim=INK, up=(0, 0, 1), line=0.15, rimwide=1.17, lift=0.0046)
    k.export(out)


if __name__ == "__main__":
    lynkit(*args())
