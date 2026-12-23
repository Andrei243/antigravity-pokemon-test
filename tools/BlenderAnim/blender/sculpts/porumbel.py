# Porumbel, the city pigeon (Carpathia No. 10215), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py), on the frame of the standing birds (cocosel.py, through sibling("cocosel")):
#   blender --background --factory-startup --python sculpts/porumbel.py -- <the export's Porumbel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10215-Porumbel.jpg) and its brief (CP-dex-4b, "215. Porumbel: a city
# pigeon"): a stout little pigeon, round as a loaf: a great smooth grey head with round orange eyes, a pale swollen cere
# over a short dark bill, small pale tufts for brows and ragged cheeks; a ruff of large feathers round its neck that shines
# green and ends in violet, drawn to a point on the breast; a pale belly; folded wings crossed by two dark scalloped bars,
# long dark quills behind them and a fan of a tail; feathered thighs and thick pink feet with dark claws.
#
# The line's frame is here (porumbor.py takes it through sibling("porumbel"), and trillet.py, pupazel.py and cocomunte.py
# take Left, graded and the like): Left (cocosel's Picture for a picture that faces left), graded (a torn fall of feathers whose colour
# runs from its root to its points), tips (a feather whose end is dark), and the pigeons' head, feet, wings and tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

C = sibling("cocosel")
av, m, Fur, look, plume, mix = C.av, C.m, C.Fur, C.look, C.plume, C.mix
ROUND, LEAF, FINGER, UP, OVAL = C.ROUND, C.LEAF, C.FINGER, C.UP, C.OVAL

GREY, HEADC, HEADDK, WINGC, WINGLT, BELLY, UNDER, BAR = "#8E99AF", "#8390A6", "#6F7A92", "#97A2B8", "#A6B0C5", "#C6CEE0", "#6D748D", "#4A4F5C"
QUILL, QUILLDK, TAILC, TAILDK = "#6C7488", "#545A6B", "#727A8E", "#565C6D"
GREEN, GREENLT, GREENDK, VIOLET, VIOLETLT, VIOLETDK = "#2FA87A", "#5FDCA0", "#2C7D70", "#7E5CC0", "#A084E0", "#5B4C96"
BILL, BILLLT, BILLDK, CERE, CEREDK, TUFT = "#4A4F5E", "#646A7A", "#31343F", "#F0DDDC", "#D8BCC2", "#C3CADB"
FOOT, FOOTDK, CLAW, INK = "#E08C94", "#C06E7A", "#5C4654", "#17131C"
I = lambda *q: [(1024 - a, b) for a, b in q]


# ==== the frame ================================================================================================================
class Left(C.Picture):
    """cocosel's Picture for one that faces left: the same places, asked for by the picture's own px. right is the plain
    one, for Fold, whose places go through I."""

    def __init__(self, k, unit_, x0, ground, yaw):
        super().__init__(k, unit_, 1024 - x0, ground, yaw); self.right = C.Picture(k, unit_, 1024 - x0, ground, yaw)

    def at(self, px, py, x=0.0):
        return super().at(1024 - px, py, x)

    def seen(self, P):
        x, px, py = super().seen(P); return x, 1024 - px, py


def graded(p, F, name, line, way, teeth, L, root, stops, bone, seed=0, **kw):
    """Picture.fall in colours that run from where it is rooted (0) to its points (1), every other point a little darker."""
    p.fall(F, name, line, way, teeth, L, root, stops[0][1], bone, **kw)
    q = p.k.parts[-1]; per, cols = kw.get("per", 6), 7; n = teeth * per + 1; v = np.tile(np.tile(np.linspace(0, 1, cols), n), 2)
    i = np.tile(np.repeat(np.arange(n), cols), 2); assert len(v) == len(q["V"]), (len(v), len(q["V"]))
    t = (i / per) % 1.0; tooth = np.minimum(i // per, teeth - 1); g = np.random.RandomState(seed).uniform(0.9, 1.04, teeth)[tooth]
    q["tint"] = m.ramp(v, stops) * (g * (0.86 + 0.18 * np.sin(np.pi * t)))[:, None]; q["share"] = kw.get("share")


def tips(a, b, end, at=0.72, root=None, shade=0.12, edge=None):
    """A wing feather's look: from its root to b, its end from at on in another colour."""
    return look([(0, root or a), (0.35, a), (at, b), (1, edge or b)], bars=[(at, 1.01, end)] if end else [], shade=shade)


class Shield:
    """
    The smooth part of a folded wing, drawn on the picture (its own px, facing left): a its shoulder, turn the degrees its
    length falls below level, up and lo its edges as (how far along, how far over or under its middle line), xs how far
    out from the midline it lies along it, tuck how far its lower and upper edges curve in to the body. paint(along) gives
    its colour, along in px; bars [(from, to, colour)] cross it with the round ends of lobes feathers, deep px each, leaning
    back by skew toward its upper edge: the mesh itself runs along those ends, so that they are crisp.
    """

    def __init__(self, p, a, turn, up, lo, xs, tuck=(45, 80)):
        q = math.radians(turn); self.p, self.a, self.e, self.f = p, np.array(a, float), np.array([math.cos(q), math.sin(q)]), np.array([math.sin(q), -math.cos(q)])
        self.up, self.lo, self.xs, self.tuck = np.array(up, float), np.array(lo, float), xs, tuck; self.u0, self.u1 = self.up[0, 0], self.up[-1, 0]

    def at(self, u, s, off=0.0):
        t = (u - self.u0) / (self.u1 - self.u0); a, b = np.interp(u, *self.lo.T), np.interp(u, *self.up.T); q = self.a + self.e * u + self.f * (a + (b - a) * (s + 1) / 2)
        x = np.interp(t, np.linspace(0, 1, len(self.xs)), self.xs) - self.tuck[s > 0] * abs(s) ** 2.4 - 24 * max(0.0, 1 - t / 0.12) ** 2
        return self.p.at(q[0], q[1], x + off)

    def add(self, name, paint, bars=(), lobes=4, deep=18, skew=-14, n=52, per=8, thick=24, off=0.0, bone="wing{s}", **kw):
        U_ = np.unique(np.concatenate([np.linspace(self.u0, self.u1, n)] + [[a - 0.6, a + 0.6, b - 0.6, b + 0.6] for a, b, _ in bars])); V_ = np.linspace(-1, 1, lobes * per + 1); m_ = len(V_); n = len(U_)
        lobe = skew * V_ + deep * np.abs(np.sin(np.pi * (V_ + 1) / 2 * lobes)) ** 0.8; L = self.u1 - self.u0; g = np.interp((U_ - self.u0) / L, [0, 0.26, 0.86, 1], [0, 1, 1, 0])
        G = np.array([[self.at(u + w * l, s, off) for s, l in zip(V_, lobe)] for u, w in zip(U_, g)]); V, f = sheet(lambda a, b: G, n, m_, thick * self.p.u); assert len(V) == 2 * n * m_
        C_ = paint(U_)
        for a, b, c in bars:
            C_[(U_ > a) & (U_ < b)] = srgb(c)
        C_ = (C_[:, None] * (1 - 0.1 * np.clip(-V_, 0, 1) ** 3)[None, :, None]).reshape(-1, 3)
        self.p.d.add(name, outward((V, f)), None, bone, tint=np.tile(C_, (2, 1)), mirror=True, fuse=False, **kw)


def calm(w):
    """A share for the parts of a wing: w of its turn, the rest the body's. A chick's idle clip beats its wings 28 degrees
    each way, and a folded wing that takes all of it goes into the flank."""
    return lambda P, w=w: {"wingR" if P[:, 0].mean() > 0 else "wingL": np.full(len(P), w), "body": np.full(len(P), 1.0 - w)}


def cuff(p, F, name, bone, c, x, rows, cols):
    """The torn feathers of a thigh: rows of (py, how wide, points, their length) round the midline's place c, x out."""
    s = 1 if x > 0 else -1
    for r, (py, R, n, L) in enumerate(rows):
        line = [p.d.out(p.at(c, py) + np.array([x + s * math.cos(a) * R, math.sin(a) * R, 0]) * p.u) for a in np.radians(np.linspace(-170, 175, 15))]
        p.fall(F, f"{name}{r}", line, (0.04 * s, 0.03, -1), n, L, 22, cols[r % len(cols)], bone, lift=2 * p.u, ridge=0.14)


# ==== the pigeons' parts =======================================================================================================
def bill(H, k, g=1.0):
    """The dark hooked bill and the two pale swellings over it, in the head's own pixels; g their size."""
    q = lambda *P: [(x * g, -100 + (y + 100) * g, z * g) for x, y, z in P]
    av.beak(H, k, "beaklow", q((0, -100, -46), (0, -146, -56), (0, -166, -62)), [30 * g, 21 * g, 5 * g], [(0, BILLDK), (1, BILL)], wide=1.12)
    av.beak(H, k, "beak", q((0, -96, -12), (0, -146, -14), (0, -181, -34), (0, -190, -72)), [40 * g, 36 * g, 23 * g, 2.5 * g], [(0, BILLDK), (0.35, BILL), (0.7, BILLLT), (1, BILLDK)], wide=0.98)
    shapes = [H.put(ell(c, r)) for s in (1, -1) for c, r in ((q((17 * s, -136, 12))[0], (25 * g, 27 * g, 21 * g)), (q((25 * s, -112, 14))[0], (20 * g, 24 * g, 17 * g)))]
    V, G = m.melt(k, shapes, 0.0052 * p_scale(k), 3); z = ((V - H.o) @ H.M / H.s)[:, 2]
    m.tint(k, "cere", (V, G), m.ramp(np.clip((z + 10 * g) / (40 * g), 0, 1), [(0, CEREDK), (0.5, CERE), (1, "#F6EAE8")]), "head", surface="skin")


def p_scale(k):
    return getattr(k, "scale_", 0.5)


def tufts(p, F, H, name, place, way, L, half, spread, col, n=3, lift=0.1, both=(1, -1), flick=0.14):
    """A few small pale feathers in a fan from one place of the head, on both sides."""
    for s in both:
        for i in range(n):
            a = (i - (n - 1) / 2) * spread; c, e = math.cos(a), math.sin(a); w = np.array(way, float); up = np.array([0, w[2], -w[1]])
            d = w * c + up * e; P, nn = F.path(H.at(place[0] * s, place[1], place[2]), H.way(d[0] * s, d[1], d[2]), L[i] * p.u, half * 2 * p.u, flick, lift, 0.4, 0.3)
            plume(p.w, f"{name}{'ab'[s < 0]}{i}", "head", P, half * p.u, col[i % len(col)], nn, LEAF, 10 * p.u)


def feet(p, F, places, r=20, L=78, claw=34, shin=24):
    """Thick pink legs: places are (side, midline px of the foot, how far out, turn, hip py, knee py)."""
    for side, px, x, turn, hip, knee in places:
        s = 1 if side == "R" else -1; o = lambda py, dy=0.0: p.at(px, py) + np.array([x * s, dy, 0]) * p.u
        av.leg(p.d, "shin", side, o(hip, 10), o(knee, 16), o(p.g - r * 1.05), [shin * p.u, shin * 0.94 * p.u, shin * 0.9 * p.u, shin * 0.98 * p.u], FOOT, CLAW, L=L * p.u, r=r * p.u, claw=claw * p.u, turn=turn, scutes=0, toes=(-38, 0, 38, 178))


def quill(a, b, e=None):
    return look([(0, QUILLDK), (0.4, a), (0.85, b), (1, e or b)], heart=[(0, QUILLDK), (1, a)], shade=0.2)


# ==== Porumbel =================================================================================================================
U, X0, GROUND, YAW = 0.00045, 505, 900, 9


def trunk(p):
    p.ball("body", 510, 606, (224, 238, 204), GREY, "body", rot=(-14, 0, 0))
    p.ball("breast", 462, 548, (208, 196, 196), GREY, "body", rot=(-10, 0, 0))
    p.ball("rump", 622, 640, (128, 186, 96), GREY, "tail", rot=(-2, 0, 0))
    for n, b, r in (("neckroot", "body", 6), ("neck", "head", 0)):
        p.d.add(n, tube([p.at(478, 452), p.at(462, 380), p.at(448, 320)], [(176 + r) * p.u, (156 + r) * p.u, (136 + r) * p.u]), HEADC, b)
    for s, b, px in ((1, "R", 530), (-1, "L", 503)):
        o = np.array([88 * s, 0, 0]) * p.u
        p.d.add(f"thigh{b}", tube([p.at(px, 700) + o * 0.9, p.at(px, 758) + o, p.at(px, 800) + o], [r * p.u for r in (92, 70, 40)]), UNDER, f"leg{b}")


def smile(p, F, H, line, r=3.6):
    """The corners of the mouth, a fine dark line laid on the face from the bill back under each eye."""
    for s in (1, -1):
        P = [np.add(*[v * q for v, q in zip(F.near(H.at(x * s, y, z)), (1, 1.2 * p.u))]) for x, y, z in line]
        p.k.add(f"smile{'ab'[s < 0]}", outward(tube(P, [r * 0.8 * p.u] + [r * p.u] * (len(P) - 2) + [r * 0.3 * p.u], seg=8, per=4)), INK, "head", fuse=False)


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(444, 264)), 2, -3, p.u)
    k.add("skull", H.put(ell((0, 6, 4), (141, 138, 128))), HEADC, "head")
    k.add("muzzle", H.put(ell((0, -88, -34), (60, 52, 50))), HEADC, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"cheek{b}", H.put(ell((58 * s, -32, -58), (84, 86, 62))), HEADC, "head")
    bill(H, k)
    return H


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); q = (P - H.o) @ H.M / H.s; b = p.d.back(P) / p.u; th = np.degrees(np.arctan2(b[:, 0], -b[:, 1])); D = np.array(D)
        hd = np.linalg.norm(q / (160, 160, 150), axis=1) < 1.0
        D = mix(D, UNDER, (~hd) * smoothstep(690, 770, py))
        e = np.abs(th); front = inside(e - np.interp(py, [470, 540, 640, 720, 772], [50, 58, 54, 44, 20]) - 6 * tri(py / 58.0), 2.4) * inside(py - 768 - 10 * tri(th / 16.0), 6) * smoothstep(440, 460, py)
        D = mix(D, BELLY, front * (~hd)); neck = 366 + 96 * (0.5 + 0.5 * np.cos(np.radians(th))) ** 1.6
        D = mix(D, GREENDK, (~hd) * inside(py - neck - 14, 8) * inside(neck - 58 - py, 8) * (np.abs(x) < 190))                   # what shows under the ruff when the head nods
        D = mix(D, HEADDK, hd * smoothstep(-60, -108, q[:, 2]) * 0.8)                          # the shade under its chin
        return D
    return f


def ruff(p, F):
    way = (0, -0.04, -1); G = [(0, GREENDK), (0.3, GREENDK), (0.55, GREEN), (0.76, GREENLT), (0.86, GREEN), (1, VIOLET)]; V = [(0, GREENDK), (0.4, VIOLETDK), (0.7, VIOLET), (1, VIOLETLT)]
    lie = dict(flick=0.16, ridge=0.16, wild=0.22, sharp=0.8, thick=6 * p.u, lift=7 * p.u)
    ln = lambda a, b: [a, a, a, a * 1.1, b, a * 1.1, a, a, a]
    graded(p, F, "ruff0", p.ring(470, 462, 366, 180, 176, -186, 186, 27, dip=1.6), way, 13, ln(58, 92), 40, V, "body", 1, **lie)
    graded(p, F, "ruff1", p.ring(464, 418, 334, 168, 164, -179, 193, 27, dip=1.5), way, 12, ln(56, 78), 40, G, "head", 2, **lie)
    graded(p, F, "ruff2", p.ring(458, 378, 304, 156, 152, -186, 186, 27, dip=1.4), way, 11, ln(48, 60), 34, [(0, HEADC), (0.3, HEADDK), (0.6, GREENDK), (0.85, GREENLT), (1, GREEN)], "head", 3, **lie)


def wing(p):
    w = C.Fold(p.right, I((600, 430))[0], I((880, 640))[0], (172, 196, 214, 206, 164, 106), 128, sag=(16, 60))
    Q = [quill(QUILL, "#7C8498"), quill("#626A7E", QUILL)]
    # the long dark ones first, then the falls, each ending in a bar, and over them the smooth shoulder
    w.row("quill", 4, I((690, 590), (740, 520)), I((812, 694), (860, 668), (892, 622), (892, 572)), 36, Q, -14, step=4, shape=FINGER, thick=15)
    T = [tips(WINGC, "#A1ABC0", None, root=HEADDK), tips("#8D98AE", WINGC, None, root=HEADDK)]
    w.row("tertial", 4, I((690, 600), (750, 530)), I((746, 716), (800, 698), (836, 656), (842, 606)), 42, T, 1, step=2.5, thick=15)
    v = Shield(p, (570, 420), 41.3, [(-12, 0), (12, 40), (36, 65), (97, 86), (189, 73), (271, 42), (318, 20), (338, -14)], [(-12, -6), (5, -56), (29, -94), (98, -127), (168, -145), (232, -142), (297, -111), (326, -66), (338, -26)], (196, 230, 246, 246, 236, 214), tuck=(26, 70))
    v.add("wing", lambda u: m.ramp(np.clip(u / 330, 0, 1), [(0, WINGLT), (0.5, WINGC), (1, "#8B96AC")]), ((112, 170, BAR), (222, 268, BAR)))
    return v


def tail(p):
    T = [look([(0, UNDER), (0.35, a), (0.72, b), (1, TAILDK)], bars=[(0.78, 1.01, "#4C5160")], heart=[(0, TAILDK), (1, a)], shade=0.18) for a, b in ((TAILC, "#838BA0"), ("#666E82", TAILC))]
    for i, (dx, dy, dz, L, h) in enumerate(((-0.12, 1, 0.02, 262, 34), (0.62, 0.9, 0.24, 250, 34), (0.04, 1, 0.0, 280, 36), (0.5, 0.92, 0.17, 276, 36), (0.2, 1, 0.05, 292, 37), (0.36, 0.96, 0.1, 290, 37))):
        e = unit(dx, dy, dz - 0.12); o = p.at(660, 650) + np.array([dx * 70, 0, 0]) * p.u
        plume(p.d, f"tail{i}", "tail", [o, o + e * L * 0.5 * p.u + UP * 7 * p.u, o + e * L * p.u], h * p.u, T[i % 2], (0.55, -0.45, 0.78), FINGER, 13 * p.u, tilt=5, n=6)


def small(p, F, H):
    """Cheeks, brows, and the feathers that break its outline at the thighs and under the tail."""
    for s in (1, -1):                                                   # brows: a soft pale tuft of three lobes
        q, n = F.near(H.at(76 * s, -92, 66)); S = [H.put(ell(np.array([x * s, y, z]) + (H.M.T @ (q - H.o)) / H.s, r)) for (x, y, z), r in (((-5, -4, -8), (15, 11, 11)), ((-7, -2, 9), (10, 9, 14)), ((10, 4, 6), (11, 9, 13)), ((20, 10, -3), (12, 9, 8)))]
        k_ = m.melt(p.k, S, 0.0026, 2); p.k.add(f"brow{'ab'[s < 0]}", k_, TUFT, "head", fuse=False)
    smile(p, F, H, ((26, -150, -46), (46, -138, -44), (66, -126, -38), (82, -114, -26)))
    W = [look([(0, HEADC), (0.4, "#8E9AB0"), (1, "#A7B1C5")], shade=0.12)]
    for j, (y, z, L) in enumerate(((-14, -26, 52), (-6, -58, 58), (-12, -90, 50))):
        tufts(p, F, H, f"cheeks{j}", (136, y, z), (0.55, 0.8, 0.22 - 0.24 * j), (L,), 22, 0, W, n=1, lift=0.2, flick=0.3)

    for b, x, px in (("R", 88, 530), ("L", -88, 503)):
        cuff(p, F, f"cuff{b}", f"leg{b}", px, x, ((786, 48, 7, 30), (744, 70, 7, 30)), (UNDER, "#747C95"))


def porumbel(src, out_path):
    k = Kit(src, coat="fur"); k.scale_ = 0.66; p = Left(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p); F = Fur(k, 0.004, 4, seed=215)
    ruff(p, F); small(p, F, H); wing(p); tail(p)
    feet(p, F, (("R", 536, 90, 4, 800, 838), ("L", 496, 92, -8, 800, 838)))
    m.build(k, skin(p, H), voxel=0.004, smooth=4, band=0.005, wband=0.024)
    E = av.eye_places(k, H, (88, -104, 18), (0.64, -0.76, 0.05))
    eye = av.round_eye([(0, "#FFC46A"), (0.45, "#F09A34"), (1, "#C96A1C")], INK, INK, at=(-0.12, 0.04), size=0.5, glint=((-0.32, 0.36, 0.22), (0.18, -0.24, 0.1)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (34 * p.u, 35.5 * p.u), OVAL, eye, HEADC, INK, rimwide=1.14, shut=1.0, line=0.17, rings=30, segs=84, lift=-0.0007))
    k.export(out_path)


if __name__ == "__main__":
    porumbel(*args())
