# Shriekpuff (No. 2985 of our own, grown from Scream Tail) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/shriekpuff.py -- <the export's Shriekpuff.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2985-Shriekpuff.jpg) and the side view of its three-view sheet:
# Scream Tail's pink ball of a body on short feet, its lock of hair grown into a cloud of wool round the whole head, out of
# which look a small cat's face, gentle, with round brown eyes under white brows (as its three views have them), and two
# broad ears tipped in violet; and its tail, longer than the body is tall, in an S with a tuft at its root, a second one
# half way (its new feature) and a flame of fur at its end.
# For others: Puff (a tuft of fur round a line: rings of unlike puffs with short points, each lit above and dark beneath).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, frames, inside, sibling, args

ed = sibling("elderdrake")
ex = sibling("excavabbit"); eyes_of, so = ex.eyes_of, ex.so
gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
lobe = sibling("uxinous").lobe
eased = sibling("mephitarch").eased

PINK, PINKDK, PINKLT = "#EB9DB9", "#CB7598", "#F6B6CC"
ed.CLOUD, ed.CLOUD_LT, ed.CLOUD_DK, ed.FOLD = "#DAC7D9", "#E4D5E3", "#B59ABB", "#AA8FB3"
VIOLET = ("#CDBFEE", "#B4A4DE", "#8D7DC0")
ROSE = ("#FBDDE6", "#F3CBD8", "#CF9AB2")
INNER, INNERDK, WHITE = "#A86F96", "#8A567F", "#F6ECF1"
INK, NOSE, MOUTH, TONGUE = "#33202F", "#A5637F", "#5C2C42", "#C77F92"
SIZE = 0.58


class Puff:
    """A tuft of fur round a line, fused with it: rings of unlike puffs, each with a short curled point; tones its main
    colour and the one its underside is painted in, every few puffs in the other pair."""

    def __init__(self, b, tag, bone):
        self.b, self.tag, self.bone, self.n, self.C, self.R, self.K = b, tag, bone, 0, [], [], []

    def _put(self, shape, c, r, tones):
        self.b.add(f"{self.tag}{self.n}", shape, tones[1], self.bone); self.n += 1; self.C.append(np.array(c, float)); self.R.append(r); self.K.append(tones)

    def ring(self, p, d, R, count, r, tones, other=None, phase=0.0, every=3, back=0.5, point=1.02):
        d = unit(*d); a = np.cross(d, (0.0, 0.0, 1.0)); a = unit(*(a if np.linalg.norm(a) > 1e-3 else np.array([1.0, 0, 0]))); c = np.cross(d, a); p = np.array(p, float)
        for i in range(count):
            w = 2 * math.pi * (i + phase) / count; m = a * math.cos(w) + c * math.sin(w); g = r * (1 + 0.2 * math.sin(i * 2.7 + self.n)); t = other if other and i % every == 0 else tones
            q = p + m * R + d * r * 0.35 * math.sin(i * 1.9 + phase * 5); k = unit(*(m + d * back + np.cross(d, m) * 0.5 * math.sin(i * 1.3 + 1)))
            self._put(ell(q, (g, g, g), sub=3), q, g, t)
            P = [q, q + k * g * 0.9, q + k * g * point + d * g * 0.3, q + k * g * (point + 0.25) + d * g * 0.75]; self._put(tube(P, [g * 0.8, g * 0.6, g * 0.3, 0.002], seg=10, per=4), q + k * g * 0.7, g, t)

    def lock(self, P, R, tones):
        self._put(tube(P, R, seg=14, per=6), np.mean(P, axis=0), max(R), tones)

    def shade(self, tones):
        """The undersides in the shadow tone and the tops in the lit one, each puff's own."""
        C, R = np.array(self.C), np.array(self.R); mine = np.array([k is tones for k in self.K])
        def own(P):
            D = np.linalg.norm(P[:, None] - C[None], axis=2) / R[None]; i = D.argmin(1); return (P[:, 2] - C[i, 2]) / R[i], mine[i]
        on = [self.tag]
        self.b.paint(lambda P: 0.75 * smoothstep(-0.1, -0.95, own(P)[0]) * own(P)[1], tones[2], on=on); self.b.paint(lambda P: 0.85 * smoothstep(0.2, 0.9, own(P)[0]) * own(P)[1], tones[0], on=on)


def add_body(b):
    pear = lambda V: V * np.stack([1 + 0.07 * np.clip(-V[:, 2], 0, 1), 1 + 0.05 * np.clip(-V[:, 2], 0, 1), np.ones(len(V))], 1)
    b.add("ball", ell((0, 0, 0.29), (0.25, 0.222, 0.236), deform=pear), PINK, "body")
    b.add("chest", ell((0, -0.02, 0.48), (0.15, 0.14, 0.12)), PINK, "body")
    b.add("skull", ell((0, -0.07, 0.655), (0.145, 0.145, 0.13)), PINK, "body")
    b.add("cheeks", ell((0, -0.115, 0.605), (0.125, 0.108, 0.082)), PINK, "body")
    b.add("muzzle", ell((0, -0.2, 0.588), (0.052, 0.04, 0.036)), PINK, "body")
    b.add("leg", tube([(0.13, -0.0, 0.16), (0.142, -0.03, 0.07)], [0.092, 0.066]), PINK, "leg{s}", mirror=True)
    b.add("foot", ell((0.146, -0.085, 0.036), (0.06, 0.082, 0.036)), PINK, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.036, 0.0, 0.036)):
        b.add(f"toe{i}", ell((0.148 + dx, -0.155 + 0.25 * abs(dx), 0.026), (0.021, 0.026, 0.025), sub=3), PINK, "leg{s}", mirror=True)
    b.paint(lambda P: 0.75 * smoothstep(0.2, 0.03, P[:, 2]), PINKDK)
    b.paint(lambda P: 0.8 * inside(((P[:, 0] - 0.06) / 0.12) ** 2 + ((P[:, 2] - 0.33) / 0.085) ** 2 - 1, 0.5) * (P[:, 1] < -0.05), PINKLT, on=["ball"])


def add_face(b, tree):
    """Nose, the small open mouth with its two fangs, the pale fur about the eyes and the white brows: on the skin in every state."""
    f = so.Face(tree, (0.0, -0.24, 0.585), (0, -1, -0.04)); st = dict(fuse=False, surface="skin")
    m = lambda P: [(u, v) for u, v in P]; soft = lambda P: [tuple(q) for q in spline([(u, v, 0) for u, v in P], per=3, closed=True)[:, :2]]
    b.add("mouth", cutout(f.at, soft([(-0.0275, 0.008), (-0.014, 0.0055), (0, 0.001), (0.014, 0.0055), (0.0275, 0.008), (0.022, -0.009), (0.010, -0.0205), (-0.010, -0.0205), (-0.022, -0.009)]), 0.003, 0.006, 0.02), MOUTH, "body", **st)
    b.add("tongue", cutout(f.at, soft([(-0.0145, -0.0115), (0, -0.0070), (0.0145, -0.0115), (0.0085, -0.0185), (-0.0085, -0.0185)]), 0.0046, 0.005, 0.02), TONGUE, "body", **st)
    for s in (1, -1):
        b.add(f"fang{s}", cutout(f.at, m([(0.0115 * s, 0.0040), (0.0215 * s, 0.0062), (0.0170 * s, -0.0050)]), 0.0062, 0.005, 0.02), "#F2ECEE", "body", **st)
    g = so.Face(tree, (0.0, -0.24, 0.609), (0, -1, 0.25))
    b.add("nose", cutout(g.at, m([(-0.018, 0.006), (0, 0.009), (0.018, 0.006), (0.009, -0.007), (0, -0.011), (-0.009, -0.007)]), 0.006, 0.01, 0.02), NOSE, "body", **st)
    for s, side in ((1, "R"), (-1, "L")):
        e = so.Face(tree, EYE[0], EYE[1], s)
        b.add("pale" + side, cutout(e.at, so.oval(0.037, 0.0405, (0.001, -0.004), n=30), 0.0028, 0.006, 0.018), PINKLT, "body", **st)
        O = [(-0.031, 0.044), (-0.016, 0.060), (0.010, 0.069), (0.042, 0.074), (0.035, 0.060), (0.061, 0.058), (0.049, 0.047), (0.065, 0.034), (0.040, 0.034), (0.013, 0.044), (-0.010, 0.046)]
        b.add("brow" + side, cutout(e.at, O, 0.0062, 0.009, 0.014), WHITE, "body", **st)


EYE = ((0.072, -0.2, 0.655), (0.4, -0.9, 0.06))


def add_ears(b):
    o, EX = np.array([0.098, -0.075, 0.705]), unit(0.95, 0.31, 0.0); N = np.cross((0, 0, 1.0), -EX) * -1; N = N if N[1] < 0 else -N; g = 0.00118
    px = lambda P: [((x - 408) * g, (410 - y) * g) for x, y in P]
    def at(u, v, l):
        u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); r = (u * 0.72 + v * 0.69); q = (v * 0.72 - u * 0.69)
        return o + EX * u[..., None] + np.array([0, 0, 1.0]) * v[..., None] + N * (l + 3.4 * q ** 2 - 0.01 - 0.35 * r ** 2)[..., None]
    rim = [(396, 392), (418, 340), (452, 303), (490, 276), (520, 256), (546, 234), (571, 208), (574, 231), (597, 204), (599, 228), (590, 252), (604, 254), (590, 292), (572, 334), (546, 372), (510, 403), (470, 428), (428, 446), (402, 440)]
    inner = [(562, 262), (556, 300), (537, 342), (502, 382), (458, 412), (428, 420), (438, 392), (468, 350), (498, 312), (530, 282)]
    V, F = cutout(at, px(rim), 0.009, 0.018, 0.03); u = (V - o) @ EX; v = V[:, 2] - o[2]; t = (u * 0.72 + v * 0.69) / 0.3
    b.add("ear", (V, F), None, "ear{s}", tint=ramp(t + 0.05 * np.sin(v * 90), [(0, PINK), (0.52, PINK), (0.6, VIOLET[0]), (0.85, VIOLET[0]), (1, VIOLET[1])]), fuse=False, mirror=True, surface="fur")
    V, F = cutout(at, px(inner), 0.0115, 0.006, 0.03); u = (V - o) @ EX; v = V[:, 2] - o[2]; q = (v * 0.72 - u * 0.69)
    b.add("earin", (V, F), None, "ear{s}", tint=ramp(np.clip(0.5 + q / 0.07, 0, 1), [(0, INNER), (0.55, INNER), (0.7, INNERDK), (1, INNERDK)]), fuse=False, mirror=True, surface="fur")
    for i, (P, r) in enumerate((([(440, 420), (462, 392), (480, 350)], 0.02), ([(442, 424), (462, 408), (478, 388)], 0.015), ([(440, 430), (456, 420), (468, 412)], 0.012))):
        lobe(b, f"eartuft{i}", [at(*px([p])[0], 0.016 + 0.002 * i) for p in P], [r * 0.6, r, 0.002], ("#F0DCE4", "#E6CBD6", "#C49AB2"), "ear{s}", axis=N, f=0.6, seg=9, n=10, mirror=True)


# the cloud, each puff its place and its size: few and broad, no two alike
CLOUDS = [((0.0, -0.195, 0.412), 0.125), ((0.165, -0.135, 0.435), 0.112), ((-0.168, -0.135, 0.43), 0.118), ((0.252, -0.005, 0.485), 0.118), ((-0.25, 0.0, 0.475), 0.122),     # the collar, low in front
          ((0.195, 0.165, 0.5), 0.122), ((-0.185, 0.175, 0.49), 0.128), ((0.01, 0.235, 0.505), 0.125),                                                                         # and higher behind
          ((0.215, -0.065, 0.6), 0.088), ((-0.215, -0.065, 0.59), 0.092), ((0.238, 0.055, 0.64), 0.112), ((-0.238, 0.06, 0.645), 0.115), ((0.13, 0.205, 0.665), 0.118), ((-0.135, 0.2, 0.665), 0.125),
          ((0.128, 0.112, 0.785), 0.1), ((-0.135, 0.112, 0.775), 0.098), ((0.0, 0.165, 0.8), 0.125), ((0.0, 0.035, 0.86), 0.145),                                                 # its upper storeys and the dome
          ((0.105, -0.205, 0.345), 0.062), ((-0.125, 0.265, 0.425), 0.072), ((0.275, 0.1, 0.425), 0.07), ((-0.285, 0.1, 0.41), 0.072), ((0.09, 0.27, 0.6), 0.076), ((-0.205, 0.17, 0.79), 0.07), ((0.105, 0.17, 0.87), 0.072),   # and small ones between
          ((0.012, -0.125, 0.822), 0.084), ((-0.055, -0.145, 0.783), 0.054), ((0.066, -0.145, 0.79), 0.052)]                                                                    # the forelock over the brow


def add_wool(b):
    for i, (c, r) in enumerate(CLOUDS):
        q = (r * (1 + 0.08 * math.sin(i * 2.4)), r * (1 + 0.08 * math.sin(i * 1.3 + 1)), r * (0.97 + 0.07 * math.sin(i * 3.1 + 2))); b.add(f"wool{i}", ell(c, q, sub=3), ed.CLOUD, "body")
    b.add("woolheart", ell((0, 0.115, 0.62), (0.262, 0.187, 0.24)), ed.CLOUD, "body"); b.add("woolcrown", ell((0, 0.1, 0.82), (0.15, 0.125, 0.12)), ed.CLOUD, "body")      # what fills the hollows between them
    b.add("woolflick", tube([(0.004, -0.17, 0.795), (0.0, -0.206, 0.76), (-0.001, -0.219, 0.728), (0.004, -0.222, 0.704)], [0.05, 0.039, 0.022, 0.003], seg=12, per=5), ed.CLOUD, "body")
    # lit above and in shade beneath, each puff's own running softly into the next one's
    C, R = np.array([c for c, _ in CLOUDS]), np.array([r for _, r in CLOUDS])
    def own(P):
        d = (P[:, None] - C[None]); D = np.linalg.norm(d, axis=2) - R[None]; w = np.exp(-(D - D.min(1, keepdims=True)) / 0.008); return (w * d[:, :, 2] / R[None]).sum(1) / w.sum(1)
    b.paint(lambda P: 0.7 * smoothstep(0.0, -0.95, own(P)), ed.CLOUD_DK, on=["wool"]); b.paint(lambda P: 0.95 * smoothstep(0.15, 0.85, own(P)), ed.CLOUD_LT, on=["wool"])


E = unit(0.64, 0.77, 0.0)
ROOT = np.array([0.05, 0.15, 0.0])
TAIL = [(-0.02, 0.19), (0.075, 0.105), (0.17, 0.066), (0.275, 0.082), (0.365, 0.155), (0.405, 0.26), (0.38, 0.36), (0.315, 0.44), (0.25, 0.515), (0.23, 0.6), (0.262, 0.675), (0.32, 0.725)]
TAIL_R = [0.055, 0.06, 0.06, 0.057, 0.053, 0.048, 0.043, 0.037, 0.033, 0.03, 0.028, 0.028]
at_tail = lambda d, z: ROOT + E * d + np.array([0, 0, z])


def add_tail(b):
    P = [at_tail(*q) for q in TAIL]; b.add("tail", tube(P, TAIL_R, seg=20), PINK, "tail"); L = spline(P, n=80); T = np.gradient(L, axis=0)
    b.paint(lambda P: 0.6 * smoothstep(0.17, 0.02, P[:, 2]), PINKDK, on=["tail"])
    t = Puff(b, "tuft", "tail"); w = lambda f: (L[int(f * 79)], T[int(f * 79)])
    # at the root: the points run back toward the body
    p, d = w(0.15); t.ring(p + (0, 0, 0.048), -d, 0.05, 7, 0.05, VIOLET, back=0.7); p, d = w(0.2); t.ring(p + (0, 0, 0.042), d, 0.04, 6, 0.042, ROSE, VIOLET, phase=0.4, back=0.5)
    # the second tuft, half way up: the new feature
    p, d = w(0.63); t.ring(p, d, 0.055, 7, 0.056, ROSE, VIOLET, back=0.35); t.ring(p - d * 0.03 / np.linalg.norm(d), -d, 0.052, 6, 0.052, VIOLET, ROSE, phase=0.5, back=0.4)
    # the flame of fur at its end in a violet cup
    p = L[-1]; e = lambda x, z: p + E * x + np.array([0, 0, z]); side = np.cross(E, (0, 0, 1.0))
    t.lock([e(-0.01, -0.01), e(0.045, 0.055), e(0.1, 0.105), e(0.125, 0.165), e(0.11, 0.225)], [0.045, 0.078, 0.076, 0.046, 0.003], ROSE)
    for q, r in ((((0.05, 0.02, 0.05), (0.11, 0.035, 0.07), (0.17, 0.03, 0.115), (0.19, 0.02, 0.17)), 0.05), (((0.03, -0.02, 0.08), (0.06, -0.035, 0.13), (0.065, -0.03, 0.18), (0.045, -0.02, 0.215)), 0.045), (((0.06, -0.03, 0.04), (0.12, -0.05, 0.05), (0.17, -0.05, 0.08), (0.2, -0.04, 0.125)), 0.042)):
        t.lock([e(x, z) + side * y for x, y, z in q], [r, r * 0.95, r * 0.55, 0.003], ROSE)
    d = unit(*(E * 0.62 + np.array([0, 0, 0.76]))); t.ring(p + d * 0.01, d, 0.055, 7, 0.046, VIOLET, back=0.45, point=1.3)
    for c in (VIOLET, ROSE):
        t.shade(c)


def add_arms(b):
    b.add("arm", tube([(0.205, -0.05, 0.43), (0.278, -0.08, 0.335), (0.284, -0.13, 0.25)], [0.062, 0.057, 0.043]), PINK, "arm{s}", mirror=True)
    for i, (x, y) in enumerate(((-0.024, -0.012), (0.004, -0.024), (0.028, -0.006))):
        b.add(f"finger{i}", ell((0.284 + x, -0.14 + y, 0.217), (0.0175, 0.02, 0.022), sub=3), PINK, "arm{s}", mirror=True)
    b.paint(lambda P: 0.5 * smoothstep(0.27, 0.19, P[:, 2]), PINKDK)


def shriekpuff(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, scale=SIZE)
    add_body(b); tree = b.skin(0.0105); add_face(b, tree); add_ears(b)
    ob = b.build(voxel=0.0105, smooth=5, band=0.006, wband=0.04)
    for e in ("earL", "earR"):                                            # with the wool round them, which their own nods bury them in
        eased(ob, e, "body", 0.5)
    add_arms(b); b.build(name="arms", voxel=0.0105, smooth=4, band=0.006, wband=0.03)
    add_wool(b)
    k.weigh = lambda P, W, bi: _wool(P, W, bi)
    b.build(name="wool", voxel=0.0125, smooth=13, band=0.008, wband=0.05)
    add_tail(b)
    def share(P, W, bi):
        q = b.back(P); d = (q - ROOT) @ E; s = smoothstep(0.02, 0.16, d); W = np.zeros_like(W); W[:, bi["tail"]] = s; W[:, bi["body"]] = 1 - s; return W
    k.weigh = share; b.build(name="tailmesh", voxel=0.0098, smooth=4, band=0.004, wband=0.04)
    brown = lambda u, v: ramp(np.clip(0.5 - v * 0.5, 0, 1), [(0, "#6B4634"), (0.45, "#805648"), (1, "#A87B66")])
    P, F, _ = k.surfaces[k.name]
    from mathutils.bvhtree import BVHTree
    skin = BVHTree.FromPolygons(b.back(P).tolist(), F)
    eyes_of(b, skin, EYE[0], EYE[1], (0.0275, 0.0325), [(u, v * (0.74 if v > 0 else 0.96)) for u, v in so.oval(1, 1, n=16)], [(None, brown, None), (so.oval(0.5, 0.5, (0.0, -0.06)), "#2B1A1E", None), (so.oval(0.25, 0.24, (-0.3, 0.27)), "#FFFFFF", None)],
            INK, brow=(0.3, 0.35), line=0.26, head="body", rim=1.13, base=0.003, lashes=([(-1.04, 0.26), (-0.45, 0.74), (0.4, 0.8), (1.18, 0.28)], 0.0085))
    k.export(out)


def _wool(P, W, bi):
    s = 0.22 * smoothstep(0.42, 0.56, P[:, 2]); W = np.zeros_like(W); W[:, bi["mane"]] = s; W[:, bi["body"]] = 1 - s; return W


if __name__ == "__main__":
    shriekpuff(*args())
