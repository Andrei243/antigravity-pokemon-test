# Melcut, the garden snail (Carpathia No. 10043, Bug), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/melcut.py -- <the export's Melcut.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10043-Melcut.jpg) and its brief (CP-dex-1b-plateau-more, "43. Melcut:
# a garden snail"): a soft cream body that rises from a broad foot into a round head and tapers away to a point behind; two
# thin stalks from the crown, each with a round eye and a dark dot; two short feelers that droop at the corners of a small
# mouth; and on its back a round shell, a real one, coiled, striped in pale yellow and brown. The shining trail is a drawn
# effect and is left out.
#
# The frame of the snails is here; melcobor, rapanel and rapanor take it through sibling("melcut"):
#   Whorls   a shell: one tube wound in and in round an axis, coloured and shaped row by row, coiled on both its faces
#   foot     the sole and its skirt along a line on the ground, with a rippled hem
#   globe    an eye that is a ball on a stalk, in the five states, drawn on the ball itself
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, inside, unit, spline, outward, eye_look, sibling, args

c_ = sibling("clopotel")                                                            # stamp, brush, and the picture's Place
u_, m, mix, flat, noise = c_.u_, c_.m, c_.mix, c_.flat, c_.noise
TOWARD, RIGHT, UP, Place, around = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place, c_.around
stamp, brush = c_.stamp, c_.brush


# ==== the snails' frame ============================================================================================================
class Whorls:
    """
    A coiled shell: a tube wound inward round an axis, each turn q times the breadth of the one before it. c: the coil's
    middle; axis: the way its near face looks; R: the breadth of its mouth's outer edge from c; start: where the mouth is
    (degrees, 0 to the picture's right and 90 up, as the near face is seen); it winds inward clockwise (hand 1) or the other
    way. near, far: how far each face stands out (a share of R) at s turns in from the mouth: a face that rises inward is a
    spire, one that sinks a hollow. relief(s, a) swells the tube (a share of its own thickness, by the rows as they lie; a is the angle round
    it, 0 at its outer edge, pi/2 on the near face); squash draws the whole coil in from side to side.
    """

    def __init__(self, c, axis, R, turns, start, q=0.52, near=lambda s: 0.42 * 0.75 ** s, far=None, lap=0.9, hand=1, squash=1.0, square=2.3, relief=None, skew=0.0, up=UP, slide=None):
        a = unit(*axis); e2 = unit(*(np.asarray(up, float) - a * (a @ np.asarray(up, float)))); self.a, self.e2, self.e1 = a, e2, np.cross(e2, a)
        self.c, self.R, self.turns, self.start, self.q, self.near, self.far, self.lap, self.hand, self.squash, self.sq, self.relief, self.skew, self.slide = np.asarray(c, float), R, turns, math.radians(start), q, near, far or near, lap, hand, squash, square, relief, skew, slide

    def turn(self, s, a):
        """How many turns in a place really is: the rows lean by skew across the tube."""
        return np.asarray(s, float) + self.skew * (1 - np.cos(a)) / 2

    def at(self, s, a, lift=0.0):
        s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float)); t = self.turn(s, a); r1, r0 = self.q ** t, self.lap * self.q ** (t + 1); mid, h = (r1 + r0) / 2, (r1 - r0) / 2
        g = 1.0 if self.relief is None else 1 + self.relief(s, a); p = 2 / self.sq; co, si = np.cos(a), np.sin(a); co, si = np.sign(co) * np.abs(co) ** p, np.sign(si) * np.abs(si) ** p
        rho = mid + h * co * np.where(co > 0, g, 1) + lift / self.R * co; ax = np.where(si > 0, self.near(t), self.far(t)) * si + ((g - 1) * h + lift / self.R) * si
        if self.slide is not None:
            ax = ax + self.slide(t)
        f = self.start - self.hand * 2 * math.pi * t
        return self.c + self.R * ((rho * np.cos(f) * self.squash)[..., None] * self.e1 + (rho * np.sin(f))[..., None] * self.e2 + ax[..., None] * self.a)

    def shape(self, rows, tone, ring=44, lip=None, throat="#3A2A20", mouth=0.8):
        """The tube through rows (turns in, a pair a hair apart where a colour changes) with tone(s, a) its colours; lip: the
        colour of the thick edge of its mouth. Returns the shape and a colour a point."""
        a = np.linspace(0, 2 * math.pi, ring, endpoint=False); S, A = np.meshgrid(rows, a, indexing="ij"); P = self.at(S, A); C = tone(S, A); V, K = [P.reshape(-1, 3)], [C.reshape(-1, 3)]; n = len(rows)
        first = P[0]; o = first.mean(0); deep = self.at(np.full(ring, rows[0] + 0.09), a); back = deep.mean(0)
        V = [first * 0.985 + o * 0.015, *V]; K = [flat(lip, ring) if lip else C[0], *K]                                      # the edge, a colour of its own
        V = [back + (first - o) * mouth * 0.9, o + (first - o) * mouth, *V]; K = [flat(throat, ring), flat(throat, ring), *K]
        V = [back[None], *V, self.at(rows[-1] + 0.12, 0.0)[None] * 0.0 + P[-1].mean(0)[None]]; K = [flat(throat, 1), *K, C[-1].mean(0)[None]]; V, K = np.vstack(V), np.vstack(K); R = n + 3; e = len(V) - 1
        F = [[0, 1 + (j + 1) % ring, 1 + j] for j in range(ring)] + [[1 + i * ring + j, 1 + i * ring + (j + 1) % ring, 1 + (i + 1) * ring + (j + 1) % ring, 1 + (i + 1) * ring + j] for i in range(R - 1) for j in range(ring)] + [[e, 1 + (R - 1) * ring + j, 1 + (R - 1) * ring + (j + 1) % ring] for j in range(ring)]
        return outward((V, F)), K

    def stroke(self, k, name, pts, half, colour, bone, lift=0.0014, per=6, across=5, share=None):
        """A flush stroke along places (turns in, angle round the tube) of the shell, half its half breadth in the model's
        units, a number or points along it."""
        Q = spline([(s, a, 0) for s, a in pts], per=per)[:, :2]; P = self.at(Q[:, 0], Q[:, 1]); d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); h = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(np.atleast_1d(half))), np.atleast_1d(half)); e = 1e-3
        ds, da = (self.at(Q[:, 0] + e, Q[:, 1]) - P) / e, (self.at(Q[:, 0], Q[:, 1] + e) - P) / e; n = np.cross(ds, da); n /= np.linalg.norm(n, axis=1, keepdims=True); o = np.cross(n, d); G = []
        for i in range(len(Q)):                                                                  # across the stroke, on the shell itself
            g = np.linalg.lstsq(np.stack([ds[i], da[i]], 1), o[i], rcond=None)[0]; G.append(Q[i] + g * (h[i] * np.linspace(-1, 1, across))[:, None])
        G = np.array(G); W = self.at(G[..., 0], G[..., 1], lift=lift); m_ = W[:, across // 2] - self.at(Q[:, 0], Q[:, 1], lift=-self.R * 0.03); V = W.reshape(-1, 3); ix = np.arange(len(V)).reshape(W.shape[:2]); F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4)
        c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).reshape(len(Q) - 1, across - 1, 3).sum(1); F = F[:, ::-1] if (c * m_[:-1]).sum() < 0 else F; m.tint(k, name, (V, F.tolist()), flat(colour, len(V)), bone, share=share, surface="shell")

    def heart(self, k, colour, bone, big=1.25, high=0.97):
        """The first turn of all, a button in the coil's middle on both faces, where the winding is too small to be seen."""
        r = self.R * self.q ** self.turns * big * 0.62; n, f = self.near(self.turns) * high * self.R, self.far(self.turns) * high * self.R; V, F = ell((0, 0, 0), (r * self.squash, r, 1.0), sub=3)
        z = np.where(V[:, 2] > 0, n, f) * np.sign(V[:, 2]) * np.abs(V[:, 2]) ** 0.6 + (self.slide(np.array(self.turns)) * self.R if self.slide else 0); k.add("heart", outward((self.c + V[:, :1] * self.e1 + V[:, 1:2] * self.e2 + z[:, None] * self.a, F)), colour, bone, fuse=False, surface="shell")

    def out(self, s, a, e=0.004):
        """The way out of the shell at a place of it."""
        P = lambda x, y: self.at(x, y); d = np.cross(P(s + e, a) - P(s - e, a), P(s, a + e * 6) - P(s, a - e * 6)); d /= np.linalg.norm(d); s_ = self.turn(s, a); mid = self.at(s, a, lift=-self.R * 0.05); return d if (P(s, a) - mid) @ d > 0 else -d


def banded(turns, bands, share=0.5, fine=5, edge=0.0012, first=0.0):
    """Rows for a shell striped across: bands to a turn (one number, or one for each turn), share of each the darker; returns
    the rows and which are dark."""
    s, d, a = [], [], first
    while True:
        b = bands[min(int(max(a, 0) + 1e-6), len(bands) - 1)] if np.ndim(bands) else bands
        for x0, x1, dark in ((a, a + (1 - share) / b, 0), (a + (1 - share) / b, a + 1 / b, 1)):
            if x0 >= turns:
                return np.array(s), np.array(d)
            for x in np.linspace(x0 + edge, x1 - edge, fine):
                if x > 0.0:
                    s.append(x); d.append(dark)
        a += 1 / b


def foot(at, line, wide, high, hem=9.0, wave=0.05, waves=9, n=90, ring=40, flare=1.5, seed=1, lift=0.0):
    """The sole and its skirt: line, its middle on the ground (px, t) from the front to the tip behind; wide and high along
    it (pixels); hem: how thick its edge is. A closed shape to be fused, flat on the ground."""
    L = spline([(x, t, 0) for x, t in line], n=n)[:, :2]; q = np.linspace(0, 1, n); d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.stack([-d[:, 1], d[:, 0]], 1)
    w = np.interp(q, np.linspace(0, 1, len(wide)), wide); h = np.interp(q, np.linspace(0, 1, len(high)), high); w, h = (np.convolve(np.pad(z, 6, mode="edge"), np.ones(13) / 13, "valid") for z in (w, h))
    w = w * np.sqrt(np.clip(1 - np.clip(1 - q / 0.1, 0, 1) ** 2, 0.02, 1)); l = np.concatenate([np.cos(np.linspace(0, math.pi, ring)), np.linspace(-0.96, 0.96, 14)]); top = np.arange(len(l)) < ring; V = []
    for i in range(n):
        r = 1 + wave * np.sin(q[i] * waves * 2 * math.pi + seed + 1.1 * np.sign(l)) * np.abs(l) ** 3; x = l * w[i] * r; e = min(hem, w[i] * 0.7) * (1 + 0.45 * np.sin(q[i] * waves * 2 * math.pi + seed + 1.1 * np.sign(l) + 1.2) * np.abs(l) ** 3 * (wave > 0))
        z = np.where(top, e * np.clip((1 - np.abs(l)) * 14, 0, 1) ** 0.5 + h[i] * np.clip(1 - np.abs(l) ** 1.7, 0, 1) ** flare, 0.0); z = z + lift * q[i] ** 3
        V.append(at(L[i, 0] + o[i, 0] * x, at.floor - z, L[i, 1] + o[i, 1] * x))
    m_ = len(l); V = np.vstack(V + [V[0].mean(0)[None], V[-1].mean(0)[None]]); F = [[i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j] for i in range(n - 1) for j in range(m_)]
    F += [[n * m_, (j + 1) % m_, j] for j in range(m_)] + [[n * m_ + 1, (n - 1) * m_ + j, (n - 1) * m_ + (j + 1) % m_] for j in range(m_)]; return outward((V, F))


def grounded(shape, low):
    """A shape with nothing under the ground: its lowest points brought up to low."""
    V, F = shape; V = np.array(V, float); V[:, 2] = np.maximum(V[:, 2], low); return V, F


def skin_tree(k, voxel, smooth=2):
    """What has been added so far, run together, to lay things on before it is built."""
    P, F = k._fuse(voxel, smooth); return u_.m.tree_of((P, F))


def folds(k, tree, at, L, r, colour, bone, sink=0.45):
    """Soft ridges of skin along lines of the picture, sunk into what stands behind them: tapering at both ends."""
    for i, pts in enumerate(L):
        Q = spline([(x, y, 0) for x, y in pts], per=5)[:, :2]; P = []
        for x, y in Q:
            p = u_.cast(tree, at(x, y, 420), -TOWARD)
            if p is not None:
                P.append(p - TOWARD * r * at.U * sink)
        if len(P) > 4:
            q = np.linspace(0, 1, len(P)); k.add(f"fold{i}", tube(np.array(P), r * at.U * np.clip(np.sin(math.pi * q) ** 0.6, 0.25, 1), seg=10, per=1), colour, bone)


def stalk(k, at, name, pts, r, colour, bone, share=None, fuse=True):
    P = at.line(pts); k.add(name, tube(P, np.array(r) * at.U, seg=16), colour, bone, fuse=fuse); return P


def dot_eye(pupil=(0.42, 0.52), off=(0.0, 0.0), ink="#17110E", white="#FFF7E6", glint=0.17, iris=None):
    """A snail's eye: a dark dot with a glint, on the ball's own colour."""
    def look(u, v):
        C = np.tile(srgb(white), (len(u), 1)); x, y = u - off[0], v - off[1]
        if iris:
            C[(x / pupil[0] / 1.32) ** 2 + (y / pupil[1] / 1.32) ** 2 < 1] = srgb(iris)
        C[(x / pupil[0]) ** 2 + (y / pupil[1]) ** 2 < 1] = srgb(ink)
        if glint:
            C[((x + pupil[0] * 0.3) / glint) ** 2 + ((y - pupil[1] * 0.42) / glint / 1.15) ** 2 < 1] = (1, 1, 1)
        return C
    return look


def globes(k, balls, look, lid, ink="#17110E", line=0.15, wide=66, lift=0.03, share=None):
    """Eyes that are balls: balls is (middle, radius, the way it looks, bone, 1 or -1 for the outer side); each state is drawn
    on a cap of the ball itself, wide degrees from its middle. share(bone): the bones it hangs on, for one not its own alone."""
    def lay(state):
        for i, (c, r, d, bone, s) in enumerate(balls):
            d = unit(*d); x = unit(*np.cross(UP, d)); y = np.cross(d, x); rings, segs = 20, 56; rr = np.linspace(0, 1, rings + 1)[1:]; th = np.linspace(0, 2 * math.pi, segs, endpoint=False)
            U = np.concatenate([[0], np.outer(rr, np.cos(th)).ravel()]); W = np.concatenate([[0], np.outer(rr, np.sin(th)).ravel()]); g = np.radians(wide) * np.hypot(U, W); w = np.arctan2(W, U)
            P = np.asarray(c) + r * (1 + lift) * (np.cos(g)[:, None] * d + (np.sin(g) * np.cos(w))[:, None] * x + (np.sin(g) * np.sin(w))[:, None] * y)
            F = [[0, 1 + j, 1 + (j + 1) % segs] for j in range(segs)] + [[1 + a * segs + j, 1 + (a + 1) * segs + j, 1 + (a + 1) * segs + (j + 1) % segs, 1 + a * segs + (j + 1) % segs] for a in range(rings - 1) for j in range(segs)]
            C = eye_look(state, lambda a, b, s=s: look(a * s, b), srgb(lid), srgb(ink), line=line)(U * s, W); m.tint(k, f"eye{i}", (P, F), C, bone, share=share(bone) if share else None, surface="skin")
    c_.eye_states(k, lay)


# ==== Melcut =======================================================================================================================
CREAM, CREAMLT, CREAMDK, CREAMDP = "#F3E2C2", "#FAEED6", "#DDBF9C", "#BE967A"
YELLOW, YELLOWLT, BROWN, BROWNDK, LIP = "#E9DD84", "#F2EAA4", "#A07850", "#7C5A3C", "#8E6749"
INK = "#231712"
AT = Place(505, 775, 0.000625)
U = AT.U


def near_face(tilt):
    """The way a shell's near face looks: from the front camera, turned tilt degrees to the picture's right."""
    t = math.radians(tilt); return TOWARD * math.cos(t) + RIGHT * math.sin(t)


def add_shell(k):
    W = Whorls(AT(634, 492, -40), near_face(30), 262 * U, 2.45, 208, q=0.5, near=lambda s: 0.43 * 0.99 ** s, squash=0.9, skew=0.12)
    rows, dark = banded(2.4, (8, 7, 5), share=0.46, first=-0.03); W.heart(k, YELLOWLT, "shell")
    def tone(S, A):
        D = np.repeat(dark[:, None], S.shape[1], 1).ravel(); C = np.where(D[:, None] > 0, srgb(BROWN), srgb(YELLOW)); a = np.abs((A + math.pi) % (2 * math.pi) - math.pi).ravel(); s = S.ravel()
        C = np.where(D[:, None] > 0, C, mix(C, YELLOWLT, smoothstep(0.5, 0.0, np.abs(a - 0.75)) * 0.6))
        return mix(C, BROWNDK, smoothstep(1.75, 2.35, a) * 0.8).reshape(*S.shape, 3)                                       # the shade in the seam where a turn meets the next
    S, C = W.shape(rows, tone, lip=LIP, throat="#4A3326"); m.tint(k, "shell", S, C, "shell", surface="shell"); return W


def melcut(src, out):
    k = Kit(src, coat="skin")
    k.add("foot", foot(AT, [(322, 205), (368, 130), (440, 55), (545, -20), (660, -95), (790, -190)], [112, 132, 132, 122, 102, 62, 9], [96, 186, 192, 156, 108, 52, 12], hem=20, wave=0.05, waves=4, lift=22, flare=1.3), CREAM, "body")
    rows = [((412, 706, 78), 84, 96, 130), ((386, 650, 108), 86, 96, 122), ((356, 590, 138), 78, 80, 96), ((334, 535, 152), 72, 72, 80), ((328, 490, 156), 70, 66, 72)]
    face = unit(*(TOWARD * 0.86 - RIGHT * 0.5)); side = np.cross(UP, face)
    k.add("neck", grounded(m.loft([(AT(*p), w * U, f * U, b * U) for p, w, f, b in rows], -face, side=side, seg=30), 6 * U), CREAM, "head")
    k.add("head", ell(AT(328, 487, 160), (74 * U, 74 * U, 68 * U)), CREAM, "head"); k.add("muzzle", ell(AT(306, 512, 200), (56 * U, 44 * U, 34 * U), rot=(0, 0, -5)), CREAM, "head")
    k.add("feelerL", tube(AT.line([(266, 505, 196), (243, 520, 206), (229, 545, 210)]), np.array([13, 9, 11]) * U), CREAM, "head"); k.add("feelerR", tube(AT.line([(332, 510, 232), (341, 530, 250), (343, 556, 252)]), np.array([13, 9, 11]) * U), CREAM, "head")
    stalk(k, AT, "stalkL", [(292, 448, 170), (272, 400, 176), (254, 356, 180), (242, 326, 182)], [23, 13, 10, 11], CREAM, "earL"); stalk(k, AT, "stalkR", [(360, 446, 158), (370, 396, 160), (375, 350, 160), (377, 318, 160)], [23, 13, 10, 11], CREAM, "earR")
    balls = [(AT(238, 316, 183), 27 * U, TOWARD * 0.95 - RIGHT * 0.25, "earL", -1), (AT(377, 308, 160), 28 * U, TOWARD * 0.97 - RIGHT * 0.2, "earR", 1)]
    for c, r, d, b, s in balls:
        k.add("ball" + b, ell(c, (r, r, r)), CREAMLT, b)
    # the folds of a soft body: ridges that run down from the cheek to the hem
    folds(k, skin_tree(k, 0.004), AT, ([(388, 600), (398, 660), (428, 712), (486, 740)], [(420, 560), (462, 618), (520, 668), (590, 700)], [(318, 640), (316, 700), (346, 748)]), 10, CREAM, "body")
    W = add_shell(k)

    def skin(P, C):
        px, py, t = AT.back(P); C = mix(C, CREAMLT, smoothstep(500, 430, py) * 0.8); C = mix(C, CREAMDK, smoothstep(748, 775, py) * 0.75)
        d = np.linalg.norm(P - W.c, axis=1) / U; return mix(C, CREAMDP, smoothstep(262, 215, d) * 0.6)
    m.build(k, skin, voxel=0.0028, smooth=3, band=0.004, wband=0.028)
    tree = m.tree_of(k.surfaces[k.name][:2])
    for i, L in enumerate(([(399, 604), (408, 660), (436, 704), (494, 732)], [(424, 548), (446, 590), (478, 628), (520, 656)], [(327, 648), (326, 700), (352, 740)])):
        brush(k, tree, AT, f"crease{i}", L, [0.6, 3.2, 3.4, 0.6], CREAMDP, "body", surface="skin", lift=0.0006)
    brush(k, tree, AT, "mouth", [(270, 527), (286, 538), (308, 541), (326, 533)], [2.4, 4.4, 4.4, 2.4], "#6E4632", "head", surface="skin", lift=0.0008); m.build(k, None, name="marks")
    globes(k, balls, dot_eye(pupil=(0.5, 0.62), white=CREAMLT), CREAM, INK)
    k.export(out)


if __name__ == "__main__":
    melcut(*args())
