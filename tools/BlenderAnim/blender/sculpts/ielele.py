# Ielele, the night fairies (Carpathia No. 10243), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ielele.py -- <the export's Ielele.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10243-Ielele.jpg) and its brief (CP-dex-6, "243. Ielele: the
# night fairies"): the Iele, three slender fairies of the night meadows dancing in a ring above the grass, hands joined.
# One is on the far side and faces out of the ring's middle, two are nearer on either side and lean out from it, their
# knees bent and their pointed feet trailing; white gowns that all sweep round the one way, one of them running on under
# the ring into a curling train; shawls in loops from their arms; pale veils over nose and mouth, closed eyes, elves'
# ears; and hair as long as they are, streaming away from the ring like mist, sea green going to lilac.
#
# Everything is laid out on the picture itself: at(px, py, t) is the place that the game's front camera sees at the
# picture's (px, py), t nearer to it. A head and its hair move with a head's bone (the near left fairy's with `head`, the
# right one's with `head1`, the far one's with `head2`); the rest goes with the body. ieleletale.py takes HANDS, at and
# PALE from here, and hands the base another palette.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, sheet, srgb, smoothstep, unit, spline, outward, sibling, args

m = sibling("murgila")                       # its tint, build, tress and Head
ramp, mix = m.ramp, m.mix

TOWARD, RIGHT, UP = np.array([0.522, -0.853, 0.0]), np.array([0.853, 0.522, 0.0]), np.array([0, 0, 1.0])
UX, UZ, FLOOR, MID = 0.00091, 0.00096, 0.075, 527

PALE = dict(skin="#A9B4E8", skindeep="#8089CE", blush="#C4B8EC", gown="#E3E4F6", fold="#A3A0DE", hem="#CBC0F2", sheen="#BFEAE8", veil="#BAC3EE", ink="#37336E",
            hair=("#9FEFE0", "#A9DDEE", "#C3B4F0", "#B49BE6"), hairlt="#E2F8F8", hairdk="#7F86CC", light="#A8F0FF")


def at(px, py, t=0.0):
    """The place seen at the picture's px, py, t nearer to the camera."""
    return RIGHT * (px - MID) * UX + TOWARD * t + UP * ((935 - py) * UZ + FLOOR)


def line(pts):
    return [at(*p) for p in pts]


# where the three pairs of hands meet
HANDS = {"near": (527, 455, 0.105), "left": (394, 388, -0.02), "right": (660, 388, -0.02)}


class Fairy:
    """One of the three: g mirrors the picture's left fairy to the right."""

    def __init__(self, k, pal, tag, bone, g=1):
        self.k, self.pal, self.tag, self.bone, self.g = k, pal, tag, bone, g

    def p(self, x, y, t=0.0):
        return at(x if self.g > 0 else 2 * MID - x, y, t)

    def limb(self, name, pts, radii, bone="body"):
        self.k.add(f"{self.tag}{name}", tube([self.p(*q) for q in pts], [r * UX for r in radii], seg=12, per=4), self.pal["skin"], bone)

    def blob(self, name, q, r, bone="body"):
        self.k.add(f"{self.tag}{name}", ell(self.p(*q), np.array(r) * UX), self.pal["skin"], bone)

    def sweep(self, name, pts, wide, deep, colour, flutes=9, amp=0.2, twist=1.6, n=34, seg=54, bone="body", surface="cloth", full=0.3):
        """Something that streams: a soft horn along pts, wide across the picture and deep into it, its sides laid in folds
        that deepen over the first of it (full). colour(t along it, how deep in a fold, angle round it) gives its colours."""
        L = [self.p(*q) for q in pts]; P = spline(L, n=n); s = np.linspace(0, 1, n)
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        X = np.cross(T, TOWARD); X /= np.linalg.norm(X, axis=1, keepdims=True); D = np.cross(X, T)
        w, d = (np.interp(s, np.linspace(0, 1, len(r)), r) * UX for r in (wide, deep))
        th = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        ph = flutes * th[None] / 2 + twist * s[:, None] * 2 + 0.5 * np.sin(2 * th[None] + 3 * s[:, None])
        groove = (1 - np.abs(np.sin(ph))) ** 1.7
        a = amp * smoothstep(0.0, full, s)[:, None] * (0.75 + 0.25 * np.sin(3 * th[None] + self.g))
        r = 1 - a * groove
        V = P[:, None] + X[:, None] * (np.cos(th)[None] * r * w[:, None])[..., None] + D[:, None] * (np.sin(th)[None] * r * d[:, None])[..., None]
        V = np.vstack([V.reshape(-1, 3), P[0] - T[0] * 0.004, P[-1] + T[-1] * 0.004])
        F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
        F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
        t = np.concatenate([np.repeat(s, seg), [0, 1]]); gr = np.concatenate([(groove * np.minimum(1, a / amp + 0.15)).ravel(), [0, 0]]); ang = np.concatenate([np.tile(th, n), [0, 0]])
        m.tint(self.k, f"{self.tag}{name}", outward((V, F)), colour(t, gr, ang), bone, surface=surface)

    def gown(self, name, pts, wide, deep, **kw):
        """Cloth: white at the waist, lilac at the hem, a green sheen down some of its folds."""
        def colour(t, gr, ang):
            C = ramp(t, [(0, self.pal["gown"]), (0.45, self.pal["gown"]), (1, self.pal["hem"])])
            C = mix(C, self.pal["sheen"], 0.6 * smoothstep(0.55, 0.95, np.sin(ang * 2 + t * 4.0 + self.g)) * smoothstep(0.1, 0.4, t))
            return mix(C, self.pal["fold"], smoothstep(0.12, 0.8, gr) * 0.95)
        self.sweep(name, pts, wide, deep, colour, **kw)

    def ribbon(self, name, pts, radii, f=0.3, axis=None, bone="body", colour=None):
        """A band of the shawl, flat to the picture, in long folds."""
        base = colour or self.pal["gown"]
        def tone(t, gr, ang):
            C = mix(np.tile(srgb(base), (len(t), 1)), self.pal["hem"], 0.5 * smoothstep(0.5, 1.0, np.cos(ang - 2.4)))
            return mix(C, self.pal["fold"], smoothstep(0.1, 0.8, gr) * 0.95)
        self.sweep(name, pts, radii, [r * f for r in radii], tone, flutes=7, amp=0.34, twist=0.7, n=22, seg=28, bone=bone, full=0.12)

    def lock(self, name, pts, radii, shift=0.0, f=0.6, light=0.0):
        """A lock of hair along the picture: sea green at the crown, lilac at its end."""
        h = self.pal["hair"]
        def tone(t, gr, ang):
            q = np.clip(t + shift, 0, 1); C = ramp(q, [(0, h[0]), (0.35, h[1]), (0.7, h[2]), (1, h[3])])
            C = mix(C, self.pal["hairlt"], smoothstep(0.7, 1.0, np.sin(ang * 3 + 1 + 2 * t)) * (0.35 + light))
            return mix(C, self.pal["hairdk"], smoothstep(0.15, 0.85, gr) * 0.75)
        self.sweep(name, pts, radii, [r * f for r in radii], tone, flutes=8, amp=0.2, twist=1.2, n=30, seg=32, bone=self.bone, surface="fur", full=0.1)

    def head(self, x, y, t, yaw, pitch=4, size=1.0):
        """The head: a small oval face with a fine nose, a long neck, an elf's pointed ears; its veil and what flies of it."""
        H = m.Head(self.p(x, y, t), pitch, yaw, size); k, pal = self.k, self.pal; self.H = H
        put = lambda n, s, c=pal["skin"]: k.add(f"{self.tag}{n}", H.put(s), c, self.bone)
        put("skull", ell((0, 0.008, 0.012), (0.044, 0.05, 0.05))); put("face", ell((0, -0.012, -0.012), (0.036, 0.036, 0.046))); put("chin", ell((0, -0.026, -0.046), (0.0165, 0.017, 0.015)))
        put("nose", hull([(0.0065, -0.045, -0.018), (-0.0065, -0.045, -0.018), (0, -0.044, 0.008), (0, -0.061, -0.017), (0, -0.045, -0.024)], merge=0))
        for s in (1, -1):
            c = np.array((0.04 * s, 0.004, -0.004)); e = unit(0.8 * s, 0.34, 0.6)
            k.add(f"{self.tag}ear{s}", outward(H.put(hull([c + (0, -0.011, -0.012), c + (0, 0.013, -0.006), c + (0.006 * s, -0.004, -0.018), c + e * 0.026 + (0, -0.013, 0.004), c + e * 0.03 + (0.004 * s, 0.012, 0), c + e * 0.064, c + e * 0.02 + (0.008 * s, 0, 0)], merge=0))), pal["skin"], self.bone, fuse=False)
        # the hair close on her skull, back from brow and temples
        V, F = ell((0, 0, 0), (1, 1, 1), sub=3); W = V * (0.0488, 0.053, 0.056) + (0, 0.014, 0.0145)
        face = smoothstep(0.62, 0.8, -V[:, 1] * 0.95 + -V[:, 2] * 0.32 + 0.1) + smoothstep(-0.72, -0.95, V[:, 2])       # where it dives under the skin: the face and the nape
        W = W * (1 - 0.2 * np.clip(face, 0, 1))[:, None]; h = pal["hair"]
        C = mix(np.tile(srgb(h[0]), (len(V), 1)), h[1] if self.g > 0 else h[2], smoothstep(0.2, 0.9, V[:, 1]) * 0.8)
        m.tint(k, f"{self.tag}cap", outward(H.put((W, F))), mix(C, pal["hairdk"], smoothstep(0.1, -0.8, V[:, 2]) * 0.45), self.bone, surface="fur")
        # the veil: a cloth laid over nose and mouth that leaves the chin loose in folds
        def shell(U, V):
            a = (U - 0.5) * 2 * 1.75; z = -0.0085 - 0.0585 * V                                              # from ear to ear, from under the eyes down
            flare = 1 + 0.2 * smoothstep(0.6, 1.0, V) * (0.6 + 0.6 * np.cos(a * 7))
            top = 0.004 * np.cos(a) + 0.006 * np.abs(a) / 1.75
            r = np.interp(z, [-0.08, -0.06, -0.045, -0.02, 0.0], [0.0185, 0.0215, 0.0285, 0.0365, 0.041]) * flare
            fore = 0.0065 * smoothstep(-0.03, -0.046, z)
            nose = 0.0165 * np.exp(-(a / 0.2) ** 2) * np.exp(-((V - 0.2) / 0.16) ** 2)
            return np.stack([np.sin(a) * r * 1.06, -0.012 - np.cos(a) * (r * 1.02 + nose + fore), z + top], -1)
        V, F = sheet(shell, 27, 10, 0.0035); q = np.clip((-0.0085 - V[:, 2]) / 0.0585, 0, 1); C = ramp(q, [(0, pal["gown"]), (0.09, pal["gown"]), (0.2, pal["veil"]), (0.7, pal["veil"]), (1, pal["gown"])])
        m.tint(k, f"{self.tag}veil", outward(H.put((V, F))), C, self.bone, surface="cloth")

    def crown(self, paths, r=0.0165):
        """Locks combed over the crown and the back of the head, half sunk in the hair that is close on it."""
        h = self.pal["hair"]
        for i, P in enumerate(paths):
            shp, s, b = m.tress([self.H.at(*q) for q in P], [r * v for v in (0.35, 0.95, 1.1, 0.95, 0.5)], None, 1.0, seg=8, per=3)
            C = mix(ramp(s, [(0, h[0]), (0.5, h[0]), (1, h[1] if self.g > 0 else h[2])]), self.pal["hairdk"], smoothstep(0.35, 0.95, np.abs(b)) * 0.45); C = mix(C, self.pal["hairlt"], smoothstep(0.3, 0.0, np.abs(b)) * 0.35)
            m.tint(self.k, f"{self.tag}crown{i}", shp, C, self.bone, surface="fur")

    def eyes(self, state, tree):
        """Lashes closed over the eyes (that is their calm), drawn on the face; wide and alight when they are angry."""
        k, pal, H = self.k, self.pal, self.H
        LINES = {"Open": [(-1, 0.1), (-0.5, -0.38), (0.1, -0.5), (0.65, -0.3), (1.12, 0.22)], "Shut": [(-1, 0.0), (-0.5, -0.3), (0.1, -0.38), (0.65, -0.24), (1.1, 0.06)], "Smile": [(-1, -0.35), (-0.5, 0.18), (0.0, 0.32), (0.5, 0.18), (1, -0.3)]}
        for s in (1, -1):
            def on(u, v, lift=0.0008):
                q = H.at((0.0185 + 0.0125 * u) * s, -0.08, 0.0115 + 0.0125 * v); d = H.way(0, 1, 0); h = tree.ray_cast(Vector(q), Vector(d))
                return (np.array(h[0]) if h[0] is not None else q + d * 0.03) - d * lift
            def draw(n, pts, r):
                k.add(f"{self.tag}{n}{s}", outward(tube([on(*q) for q in pts], [r * 0.45] + [r] * (len(pts) - 2) + [r * 0.45], seg=6, per=4)), pal["ink"], self.bone, fuse=False)
            if state == "Fierce":
                th = np.linspace(0, 2 * math.pi, 20, endpoint=False); u, v = np.cos(th) * 1.05, np.sin(th) * 0.8; v = np.minimum(v, 0.28 + 0.34 * u)
                P = [on(a, b, l) for l, g in ((-0.002, 1), (0.0022, 0.9), (0.0034, 0.5)) for a, b in zip(u * g, v * g)]
                n = -H.way(0, 1, 0); c = on(0, -0.1, 0.0038)
                k.add(f"{self.tag}lit{s}", _bead(P, 20, c, c - n * 0.008), pal["light"], self.bone, fuse=False, glow=pal["light"])
                draw("lash", [(-1.1, -0.12), (-0.2, 0.28), (1.2, 0.72)], 0.0024)
            elif state == "Squeeze":
                draw("lash", [(1, 0.6), (0.2, 0.2), (-0.8, 0.0)], 0.0021); draw("lash_", [(-0.8, 0.0), (0.2, -0.22), (1, -0.6)], 0.0021)
            else:
                draw("lash", LINES[state], 0.0023)
                if state != "Smile":
                    for i, (a, b) in enumerate(((0.35, -0.44), (0.75, -0.24), (1.08, 0.12))):
                        draw(f"hair{i}", [(a, b), (a + 0.2, b - 0.14), (a + 0.42, b - 0.2)], 0.0014)
            draw("brow", [(-0.95, 1.35), (0.1, 1.72), (1.25, 1.35)] if state != "Fierce" else [(-0.95, 0.85), (0.2, 1.4), (1.35, 1.7)], 0.0015)


def _bead(R, n, front, back):
    V = np.array(list(R) + [front, back]); q = len(R) // n
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(q - 1) for j in range(n)]
    F += [[(q - 1) * n + j, (q - 1) * n + (j + 1) % n, q * n] for j in range(n)] + [[(j + 1) % n, j, q * n + 1] for j in range(n)]
    return outward((V, F))


def side_fairy(k, pal, tag, bone, g):
    """The picture's left fairy, or mirrored the right one: leaning out from the ring, one arm to each sister."""
    f = Fairy(k, pal, tag, bone, g); T = 0.075
    f.limb("spine", [(364, 372, T), (352, 420, T - 0.004), (358, 480, T), (366, 535, T)], (24, 34, 27, 36))
    f.blob("ribs", (350, 418, T - 0.002), (40, 33, 44)); f.blob("hips", (364, 545, T), (41, 38, 40))
    f.limb("neck", [(357, 384, T), (356, 352, T), (352, 322, T)], (19, 15.5, 17), bone)
    f.blob("yoke", (360, 388, T + 0.002), (37, 40, 17))
    near, left = HANDS["near"], HANDS["left"]
    f.limb("arm", [(374, 392, T + 0.026), (412, 420, T + 0.042), (446, 437, T + 0.045), (490, 447, T + 0.038), (near[0] - 4, near[1], near[2])], (17.5, 14.5, 13, 11.5, 10))
    f.blob("palm", (near[0] - 9, near[1] + 1, near[2]), (15, 12, 11))
    f.limb("arm_", [(348, 392, T - 0.028), (340, 430, T - 0.06), (352, 446, T - 0.075), (378, 418, T - 0.09), (left[0] - 2, left[1] + 4, left[2])], (17, 14, 13, 11.5, 10))
    f.blob("palm_", (left[0] - 3, left[1] + 4, left[2]), (13, 12, 12))
    # the legs: one bent after the other, toes pointed down
    f.limb("leg", [(378, 552, T + 0.016), (394, 610, T + 0.034), (396, 655, T + 0.038), (374, 712, T + 0.02), (350, 762, T + 0.008), (341, 790, T + 0.008), (336, 814, T + 0.016), (322, 838, T + 0.024)], (29, 25, 19, 17, 9.5, 10, 10, 4))
    f.limb("leg_", [(358, 552, T - 0.012), (358, 608, T - 0.01), (344, 646, T - 0.012), (308, 684, T - 0.03), (278, 718, T - 0.036), (264, 738, T - 0.034), (250, 752, T - 0.028), (228, 764, T - 0.02)], (29, 24, 18, 16, 9.5, 9.5, 9.5, 4))
    # the gown: bodice, and its skirt blown back from the ring
    f.gown("bodice", [(346, 408, T - 0.001), (352, 450, T), (359, 490, T), (358, 540, T - 0.002)], (39, 40, 33, 46), (36, 36, 31, 44), flutes=10, amp=0.05, n=16, seg=44)
    f.gown("skirt", [(360, 482, T - 0.004), (326, 552, T - 0.012), (276, 628, T - 0.014), (249, 700, T - 0.01), (264, 772, T), (320, 846, T + 0.012)], (28, 52, 70, 63, 36, 3), (30, 56, 74, 68, 38, 3), flutes=9, amp=0.24)
    f.gown("skirt_", [(350, 488, T - 0.03), (302, 556, T - 0.045), (240, 622, T - 0.05), (204, 690, T - 0.045), (196, 752, T - 0.035), (216, 806, T - 0.02)], (20, 40, 46, 40, 24, 3), (22, 40, 44, 38, 22, 3), flutes=7, amp=0.26, n=28, seg=42)
    # the shawl: a loop before the hips and one that hangs behind her back
    f.ribbon("shawl", [(446, 424, T + 0.062), (428, 478, T + 0.07), (380, 517, T + 0.066), (325, 508, T + 0.056), (290, 458, T + 0.03), (302, 402, T + 0.012), (340, 388, T + 0.02)], (6, 16, 21, 20, 16, 11, 6), f=0.2)
    f.ribbon("shawl_", [(318, 398, T - 0.012), (268, 446, T - 0.03), (216, 500, T - 0.035), (204, 545, T - 0.03), (246, 556, T - 0.02), (302, 520, T - 0.01), (330, 500, T)], (6, 14, 18, 16, 18, 16, 6), f=0.2)
    f.ribbon("cuff", [(436, 420, T + 0.045), (444, 437, T + 0.063), (451, 452, T + 0.045)], (6, 9, 6), f=0.5)
    f.head(350, 306, T + 0.004, -31 - 48 * g, size=1.13)
    # her hair, blown out behind her
    HAIR = [([(372, 258, T + 0.01), (310, 244, T + 0.012), (235, 252, T + 0.02), (160, 262, T + 0.02), (100, 300, T + 0.005), (88, 356, T), (128, 398, T + 0.01), (178, 404, T + 0.016), (190, 436, T + 0.014), (160, 440, T + 0.01)], (16, 34, 38, 36, 34, 29, 23, 16, 9, 2), 0.0),
            ([(376, 270, T + 0.03), (318, 268, T + 0.046), (240, 286, T + 0.046), (178, 316, T + 0.04), (130, 352, T + 0.03), (122, 402, T + 0.03)], (14, 30, 33, 28, 19, 2), 0.08),
            ([(362, 262, T - 0.028), (300, 262, T - 0.042), (225, 268, T - 0.04), (150, 290, T - 0.03), (112, 342, T - 0.024), (140, 384, T - 0.012), (166, 372, T - 0.01)], (16, 32, 35, 31, 24, 14, 2), 0.15),
            ([(350, 292, T + 0.045), (300, 302, T + 0.056), (246, 316, T + 0.05), (212, 350, T + 0.046), (228, 372, T + 0.046), (244, 356, T + 0.046)], (13, 21, 18, 11, 7, 2), 0.3),
            ([(344, 300, T - 0.04), (290, 306, T - 0.05), (222, 312, T - 0.045), (176, 340, T - 0.04), (164, 380, T - 0.035)], (15, 24, 23, 14, 2), 0.35),
            ([(330, 246, T), (280, 230, T), (238, 238, T - 0.004), (224, 262, T - 0.004), (246, 264, T)], (12, 13, 9, 5, 1.5), 0.0)]
    for i, (P, R, sh) in enumerate(HAIR):
        f.lock(f"hair{i}", P, R, sh + (0.0 if g > 0 else 0.3), light=0.2 if i % 2 else 0)
    f.crown([[(x * 0.5, -0.036, 0.056), (x * 0.9, -0.004, 0.069), (x * 1.1, 0.036, 0.055), (x * 1.0, 0.06, 0.03), (x * 0.8, 0.078, 0.014)] for x in (-0.034, -0.012, 0.012, 0.034)] + [[(x, 0.02, 0.03), (x * 1.04, 0.036, 0.012), (x * 0.8, 0.052, -0.008), (x * 0.5, 0.066, -0.014), (x * 0.3, 0.085, -0.01)] for x in (-0.046, 0.046)])
    f.ribbon("scarf", [(352, 356, T + 0.034), (322, 366, T + 0.04), (292, 380, T + 0.03), (262, 378, T + 0.02), (244, 392, T + 0.02)], (17, 21, 19, 13, 3), f=0.34, bone=bone, colour=pal["gown"])
    return f


def far_fairy(k, pal):
    """The fairy on the far side, who faces out over the ring with an arm to each of the others."""
    f = Fairy(k, pal, "b", "head2"); T = -0.105
    f.limb("spine", [(512, 302, T), (514, 350, T + 0.002), (511, 405, T), (508, 462, T)], (26, 28, 23, 34))
    f.blob("ribs", (513, 342, T + 0.001), (35, 27, 36)); f.blob("hips", (508, 470, T), (42, 37, 40)); f.blob("yoke", (511, 306, T), (44, 26, 15))
    f.limb("neck", [(512, 308, T), (510, 280, T), (508, 250, T)], (18, 15, 17), "head2")
    for s, h, g in ((-1, HANDS["left"], "l"), (1, HANDS["right"], "r")):
        x0 = 511 + 39 * s
        f.limb(f"arm{g}", [(x0, 311, T), (x0 + 30 * s, 341, T + 0.024), (x0 + 50 * s, 364, T + 0.045), (h[0] - 12 * s, 380, h[2] - 0.02), (h[0], h[1] - 4, h[2])], (17, 14.5, 13, 11, 10))
        f.blob(f"palm{g}", (h[0] - 2 * s, h[1] - 5, h[2] - 0.004), (13, 12, 11))
        f.ribbon(f"loop{g}", [(x0 + 44 * s, 350, T + 0.06), (x0 + 42 * s, 402, T + 0.05), (x0 + 12 * s, 436, T + 0.045), (x0 - 14 * s, 414, T + 0.04), (x0 - 16 * s, 372, T + 0.036)], (5, 11, 14, 12, 5), f=0.22)
    f.limb("leg", [(497, 478, T + 0.022), (497, 545, T + 0.04), (505, 598, T + 0.045), (510, 652, T + 0.036), (514, 696, T + 0.03), (516, 722, T + 0.034), (520, 750, T + 0.044)], (30, 25, 19, 17, 9.5, 10, 4))
    f.limb("leg_", [(524, 478, T + 0.018), (546, 540, T + 0.036), (551, 582, T + 0.036), (562, 622, T + 0.016), (568, 654, T + 0.01), (571, 672, T + 0.012), (580, 694, T + 0.02)], (29, 24, 18, 15.5, 9.5, 9.5, 4))
    f.gown("bodice", [(513, 326, T + 0.002), (513, 370, T + 0.002), (511, 410, T), (509, 462, T)], (43, 40, 32, 48), (37, 36, 30, 42), flutes=10, amp=0.05, n=16, seg=44)
    f.gown("skirt", [(510, 408, T - 0.008), (516, 480, T - 0.022), (532, 560, T - 0.035), (566, 640, T - 0.04), (612, 705, T - 0.03), (648, 742, T - 0.01)], (30, 66, 96, 92, 54, 3), (28, 42, 58, 60, 40, 3), flutes=11, amp=0.22)
    f.gown("skirt_", [(498, 412, T - 0.012), (466, 490, T - 0.02), (438, 566, T - 0.026), (430, 640, T - 0.02), (446, 706, T - 0.01)], (22, 42, 46, 32, 3), (22, 36, 38, 28, 3), flutes=7, amp=0.26, n=28, seg=42)
    f.ribbon("strapl", [(486, 334, T + 0.03), (482, 312, T + 0.02), (478, 302, T)], (8, 7, 6), f=0.5)
    f.head(507, 236, T + 0.004, -31 - 6, pitch=9, size=1.13)
    HAIR = [([(480, 206, T + 0.01), (520, 172, T + 0.012), (580, 170, T + 0.02), (632, 204, T + 0.03), (686, 196, T + 0.03), (726, 154, T + 0.02), (776, 136, T + 0.01), (800, 160, T), (772, 176, T), (754, 162, T)], (14, 32, 37, 34, 29, 23, 17, 11, 6, 2), 0.0),
            ([(476, 220, T + 0.022), (524, 192, T + 0.044), (584, 198, T + 0.05), (640, 226, T + 0.05), (690, 222, T + 0.044), (712, 186, T + 0.04)], (12, 28, 30, 25, 16, 2), 0.1),
            ([(520, 186, T - 0.034), (580, 182, T - 0.04), (640, 214, T - 0.03), (700, 208, T - 0.02), (744, 168, T - 0.012), (784, 152, T - 0.01)], (26, 34, 31, 24, 14, 2), 0.2),
            ([(470, 214, T + 0.008), (500, 168, T), (552, 146, T), (606, 148, T), (632, 160, T)], (9, 17, 15, 9, 2), 0.0),
            ([(545, 226, T + 0.03), (590, 234, T + 0.03), (632, 248, T + 0.025), (672, 246, T + 0.02)], (15, 19, 13, 2), 0.35),
            ([(540, 230, T - 0.03), (590, 236, T - 0.036), (650, 246, T - 0.03), (694, 234, T - 0.024)], (22, 25, 17, 2), 0.3)]
    for i, (P, R, sh) in enumerate(HAIR):
        f.lock(f"hair{i}", P, R, sh, light=0.2 if i % 2 else 0)
    f.crown([[(-0.044, y - 0.012, z - 0.016), (-0.026, y, z), (0.004, y + 0.004, z + 0.008), (0.034, y, z + 0.002), (0.066, y - 0.006, z - 0.002)] for y, z in ((0.002, 0.063), (0.03, 0.056), (0.05, 0.038), (0.06, 0.014), (0.056, -0.012))])
    f.ribbon("scarf", [(528, 284, T + 0.036), (556, 282, T + 0.046), (586, 292, T + 0.044), (612, 280, T + 0.036), (626, 292, T + 0.034)], (15, 20, 18, 12, 3), f=0.34, bone="head2", colour=pal["gown"])
    return f


def train(k, pal):
    """The near fairy's gown runs on under the ring and curls away below it."""
    f = Fairy(k, pal, "t", "body")
    f.gown("train", [(374, 500, 0.088), (402, 580, 0.09), (452, 656, 0.085), (524, 712, 0.075), (590, 742, 0.05), (616, 782, 0.03), (572, 822, 0.03), (506, 846, 0.035), (478, 880, 0.035), (506, 908, 0.03), (522, 930, 0.026)],
           (22, 50, 64, 66, 54, 34, 23, 18, 13, 8, 2), (20, 34, 40, 42, 40, 32, 22, 18, 13, 8, 2), flutes=9, amp=0.24, twist=2.4, n=54)


def ielele(src, out, pal=PALE):
    k = Kit(src)
    F = [side_fairy(k, pal, "a", "head", 1), side_fairy(k, pal, "c", "head1", -1), far_fairy(k, pal)]
    train(k, pal)
    heads = [f.H for f in F]
    def skin(P, C):
        C = np.tile(srgb(pal["skin"]), (len(P), 1))
        C = mix(C, pal["skindeep"], smoothstep(0.42, 0.2, P[:, 2]) * 0.6)
        for q in HANDS.values():
            C = mix(C, pal["skindeep"], smoothstep(0.03, 0.008, np.linalg.norm(P - at(*q), axis=1)) * 0.45)
        for H in heads:
            L = (P - H.o) @ H.M / H.s
            C = mix(C, pal["blush"], smoothstep(0.075, 0.05, np.linalg.norm(L, axis=1)) * 0.5)
            for s in (1, -1):
                C = mix(C, pal["skindeep"], smoothstep(1.0, 0.3, np.linalg.norm((L - (0.0195 * s, -0.045, 0.012)) / (0.018, 0.03, 0.011), axis=1)) * 0.42)
        return C
    m.build(k, skin, voxel=0.0064, smooth=1, band=0.004, wband=0.02)
    P, Q = k.surfaces[k.name][:2]; tree = BVHTree.FromPolygons(P.tolist(), Q)
    def lay(state):
        for f in F:
            f.eyes(state, tree)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    ielele(*args())
