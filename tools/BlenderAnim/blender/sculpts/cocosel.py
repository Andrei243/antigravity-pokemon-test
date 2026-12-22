# Cocosel, the young village rooster (Carpathia No. 10033), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py), with the feathers of the birds' frame (acvilet.py, through sibling("acvilet")):
#   blender --background --factory-startup --python sculpts/cocosel.py -- <the export's Cocosel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10033-Cocosel.jpg) and its brief (CP-dex-1b, "33. Cocosel: a young
# village rooster"): a gangly young cock: a big round russet head cocked to one side, with a tiny soft comb, round white eyes
# under short brows and a small horn-coloured beak; a russet cape of neck feathers with a torn hem over a breast thrown out;
# the russet running into green down its belly and thighs; folded wings, russet at the shoulder, then falls of feathers that
# turn to green; a ragged green tail held up; and long yellow legs, bent at the joint, with big feet.
#
# The frame of the standing birds of this lot is here (cocosor.py, ciocbit.py, ciocanor.py and huhurez.py take it through
# sibling("cocosel")): Picture (the picture's own pixels laid over the skeleton: a place on the bird's midline, or out on
# its near flank, from where it is seen in the picture), Fold (a folded wing drawn feather by feather on those pixels), and
# the cocks' own body, legs and wing in colours to be given. At the end, as they were: eye_open and lay_eyes, which
# cocomunte.py takes from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

T = sibling("torchic")                       # for eye_open and lay_eyes below
av = sibling("acvilet")
m, gl, Fur, Dress, look, plume, leg, mix = av.m, av.gl, av.Fur, av.Dress, av.look, av.plume, av.leg, av.mix
ROUND, LEAF, FINGER, UP = av.ROUND, av.LEAF, av.FINGER, av.UP
OVAL = [(math.cos(a), math.sin(a)) for a in np.linspace(0, math.tau, 28, endpoint=False)]


# ==== the frame of the standing birds ==========================================================================================
class Picture:
    """
    The picture laid over the skeleton. The bird is authored looking straight ahead (x out to its right, y to its tail),
    turned yaw degrees toward -X, and the game's front camera, 31.5 degrees round, then sees it as the picture does,
    mirrored: at(px, py, x) is the place seen at the picture's px, py that lies x pixels out from the bird's midline.
    """

    def __init__(self, k, unit_, x0, ground, yaw):
        v = math.radians(yaw + 31.5)
        self.k, self.d, self.u, self.x0, self.g, self.c, self.s, self.yaw = k, Dress(k, yaw), unit_, x0, ground, math.cos(v), math.sin(v), yaw
        self.w = Dress(k, 0.0)

    def at(self, px, py, x=0.0):
        return np.array([x, ((self.x0 - px) - x * self.c) / self.s, self.g - py]) * self.u

    def seen(self, P):
        """For places of the model: how far out from the midline (in pixels), the midline's px abreast of them, and py."""
        q = self.d.back(P) / self.u
        return q[:, 0], self.x0 - q[:, 1] * self.s, self.g - q[:, 2]

    def ball(self, name, px, py, r, colour, bone, x=0.0, rot=(0, 0, 0), mirror=False, **kw):
        """An ellipsoid whose middle is seen on the midline's px (x moves it out from there), radii in pixels."""
        c = self.at(px, py) + np.array([x, 0, 0]) * self.u
        self.d.add(name, ell(c, np.array(r, float) * self.u, rot=rot), colour, bone, mirror=mirror, **kw)

    def ring(self, px, front, back, rx, ry, a0, a1, n=13, dip=1.0):
        """Places round the midline at px: py runs from front (straight ahead) to back; a0 to a1 degrees round toward +X."""
        R = []
        for a in np.radians(np.linspace(a0, a1, n)):
            f = (0.5 + 0.5 * math.cos(a)) ** dip
            R.append(self.d.out(self.at(px, back + (front - back) * f) + np.array([math.sin(a) * rx, -math.cos(a) * ry, 0]) * self.u))
        return R

    def fall(self, F, name, line, way, teeth, L, root, colour, bone, **kw):
        """A torn fall of feathers (Fur.tier) along places of the model; its lengths in pixels, its way the bird's own."""
        way = np.array(way, float); way = self.d.out(way) if way.ndim == 1 else [self.d.out(w) for w in way]
        kw = {**dict(ridge=0.1, flick=0.12, wild=0.35, sharp=0.95, sway=0.07, thick=4 * self.u, lift=5 * self.u), **kw}
        F.tier(name, line, way, teeth, np.array(L) * self.u if np.ndim(L) else L * self.u, root * self.u, colour, bone, **kw)

    def lock(self, F, name, p, way, L, half, col, bone, shape=LEAF, flick=0.06, lift=0.1, free=0.3, sink=0.4, thick=9, tilt=0.0, own=False):
        """One feather that lies on the skin from near p (a place of the model, or with own the bird's own) along way."""
        P, n = F.path(self.d.out(p) if own else p, self.d.out(way), L * self.u, half * 2 * self.u, flick, lift, free, sink)
        plume(self.w, name, bone, P, half * self.u, col, n, shape, thick * self.u, tilt)


class Fold:
    """
    A folded wing drawn on the picture: a and b the places of its shoulder and its point, xs how far out from the midline it
    lies on the way from one to the other, half how broad it is, sag how far its lower and its upper edge curve in to the body.
    """

    def __init__(self, pic, a, b, xs, half, sag=(6, 40), bone="wing{s}"):
        self.p, self.a, self.xs, self.sag, self.bone = pic, np.array(a, float), xs, sag, bone
        e = np.array(b, float) - self.a; self.L = np.linalg.norm(e); self.e = e / self.L; self.f = np.array([-self.e[1], self.e[0]]); self.half = half
        self.n = unit(1.0, 0.05, 0.12)

    def at(self, px, py, off=0.0):
        q = np.array([px, py]) - self.a; u, v = q @ self.e / self.L, q @ self.f / self.half
        x = np.interp(u, np.linspace(0, 1, len(self.xs)), self.xs) - self.sag[v > 0] * min(v * v, 1.4)
        return self.p.at(px, py, x) + self.n * off * self.p.u

    def feather(self, name, root, tip, half, col, off, shape=ROUND, bow=0.05, lift=0.0, tilt=-6, thick=9, **kw):
        r, t = np.array(root, float), np.array(tip, float); s = np.array([-(t - r)[1], (t - r)[0]])
        P = [self.at(*(r + (t - r) * q + s * bow * 4 * q * (1 - q)), off + lift * q) for q in np.linspace(0, 1, 6)]
        plume(self.p.d, name, self.bone, P, half * self.p.u, col, self.n, shape, thick * self.p.u, tilt, mirror=True, **kw)

    def row(self, name, n, roots, tips, half, cols, off, step=1.1, bars=None, **kw):
        """n feathers whose roots and tips are spread along two lines of the picture, each a step over the last; cols: looks
        taken in turn. With bars [(from, to, colour)], shares of the wing's length, cols are functions that take each
        feather's own share of them, so that a band runs on from feather to feather."""
        ease = lambda L, t: np.array([np.interp(t, np.linspace(0, 1, len(L)), [q[j] for q in L]) for j in (0, 1)])
        for i in range(n):
            t = i / (n - 1); r, e, col = ease(roots, t), ease(tips, t), cols[i % len(cols)]
            if bars:
                u0, u1 = ((q - self.a) @ self.e / self.L for q in (r, e)); own = [(float(np.clip((a - u0) / (u1 - u0), 0.02, 0.97)), float(np.clip((b - u0) / (u1 - u0), 0.02, 0.97)), c) for a, b, c in bars]
                col = col([q for q in own if q[1] - q[0] > 0.01])
            self.feather(f"{name}{i}", r, e, half if not np.ndim(half) else np.interp(t, [0, 1], half), col, off + step * i, **kw)

    def pad(self, name, c, r, colour, off=0.0, turn=0.0, tint=None, **kw):
        """A smooth rounded shield of feathers too small to tell apart: r is (how far it stands out, along, across), turned
        by turn degrees in the picture; tint(along, across) colours it (both -1 to 1)."""
        q = math.radians(turn); e = self.e * math.cos(q) + self.f * math.sin(q); f = self.f * math.cos(q) - self.e * math.sin(q); c = np.array(c, float)
        B, G = ell((0, 0, 0), (1, 1, 1), sub=4); B = np.asarray(B); V = []
        for x, y, z in B:
            s = c + e * y * r[1] + f * z * r[2]; V.append(self.at(s[0], s[1], off + x * r[0]))
        shp = outward((np.array(V), G))
        self.p.d.add(name, shp, colour, self.bone, tint=None if tint is None else tint(B[:, 1], B[:, 2]), mirror=True, fuse=False, **kw)

    def mass(self, name, line, radii, colour, off=0.0, f=0.4, **kw):
        """The wing's own body under the feathers."""
        self.p.d.add(name, outward(blade([self.at(*q, off) for q in line], [r * self.p.u for r in radii], (1, 0, 0), f)), colour, self.bone, mirror=True, fuse=False, **kw)


# ==== the cocks' body, in colours to be given ==================================================================================
NECK = ((618, 446, 86), (604, 392, 76), (592, 340, 64), (584, 300, 60))


def trunk(p, c, neck=NECK):
    """c: body, breast and thigh; neck: places and radii up it. The breast thrown out, the back falling to the tail, the
    thighs set wide."""
    p.ball("body", 540, 520, (90, 160, 98), c[0], "body", rot=(-20, 0, 0))
    p.ball("breast", 628, 452, (86, 86, 98), c[1], "body", rot=(-14, 0, 0))
    p.ball("rump", 428, 492, (50, 66, 50), c[0], "tail", rot=(26, 0, 0))
    p.d.add("neck", tube([p.at(a, b) for a, b, _ in neck], [r * p.u for _, _, r in neck]), c[1], "head")
    a, b, r = neck[1]                                                       # the root of the neck stays with the body when the head is thrown back
    p.d.add("neckroot", tube([p.at(*neck[0][:2]), p.at(a, b)], [(neck[0][2] + 3) * p.u, (r + 3) * p.u]), c[1], "body")
    for s, b, px in ((1, "R", 527), (-1, "L", 566)):                       # the -X leg a little ahead
        o = np.array([51 * s, 0, 0]) * p.u
        p.d.add(f"thigh{b}", tube([p.at(px + 8, 566) + o, p.at(px, 618) + o * 1.03, p.at(px - 14, 672) + o * 1.05], [r * p.u for r in (56, 46, 24)]), c[2], f"leg{b}")


def thigh_falls(p, F, cols):
    """The thigh's feathers, ending in a torn cuff over the shank."""
    for s, b, px in ((1, "R", 527), (-1, "L", 566)):
        for r, (py, R, dx, n, L) in enumerate(((674, 23, -14, 7, 38), (640, 34, -7, 8, 40), (600, 42, 2, 8, 38))):
            line = [p.d.out(p.at(px + dx, py) + np.array([55 * s + s * math.cos(a) * R, math.sin(a) * R, 0]) * p.u) for a in np.radians(np.linspace(-170, 175, 15))]
            p.fall(F, f"cuff{b}{r}", line, (0.05 * s, 0.05, -1), n, L, 20, cols[r % len(cols)], f"leg{b}", lift=2 * p.u, ridge=0.16)


def shank(p, name, side, hip, knee, foot, r, colour, claws, plates=0, plate=None, L=78, toe=9.6, claw=30, **kw):
    """A bare leg in two straight bones: from under the feathers back to a knobbed joint, from there down to the foot; its
    front in plates. Places in the bird's own measures, r (above the joint, the joint, the shank's middle, its foot) in pixels."""
    b, u = f"leg{side}", p.u; hip, knee, foot = (np.array(q, float) for q in (hip, knee, foot)); s = 1 if side == "R" else -1
    line = [hip, knee + (hip - knee) * 0.22, knee, knee + (foot - knee) * 0.13, knee + (foot - knee) * 0.5, foot + (0, 0, toe * u * 0.4)]
    p.d.add(f"{name}{side}", outward(tube(line, [q * u for q in (r[0], r[0] * 0.97, r[1], r[2] * 1.04, r[2], r[3])], seg=14, per=5)), colour, b, fuse=False, surface="scales")
    e = unit(*(foot - knee)); f = unit(*np.cross(e, (1.0, 0, 0))); f = f if f[1] < 0 else -f                      # the shank's front
    for i in range(plates):
        t = 0.2 + 0.66 * i / max(plates - 1, 1); c = knee + (foot - knee) * t; w = r[2] * u
        p.d.add(f"{name}plate{side}{i}", outward(tube([c + np.array([math.sin(a), 0, 0]) * w * 1.03 + f * math.cos(a) * w * 1.03 for a in np.radians((-78, -40, 0, 40, 78))], [w * q for q in (0.12, 0.2, 0.22, 0.2, 0.12)], seg=6, per=2)), plate or colour, b, fuse=False, surface="scales")
    leg(p.d, name + "foot", side, foot + UP * toe * u * 1.6, foot + UP * toe * u * 0.8, foot, [r[3] * u * 0.9] * 4, colour, claws, L=L * u, r=toe * u, claw=claw * u, **kw)


def shins(p, colour, claws, r=1.0, plates=5, scute=None, scutes=2, L=80, claw=32):
    """The cocks' legs, long and yellow, the -X foot a little ahead. Gives the places of the joints and the feet."""
    out = []
    for side, s, px, turn in (("R", 1, 527, 2), ("L", -1, 566, -4)):
        o = lambda q, x: q + np.array([x * s, 0, 0]) * p.u
        hip, knee, foot = o(p.at(px - 12, 660), 53), o(p.at(px - 40, 733), 55), o(p.at(px + 10, p.g - 13), 62)
        shank(p, "shin", side, hip, knee, foot, [q * r for q in (13.5, 17, 12, 13.5)], colour, claws, plates, scute, L, 10.2 * r, claw, toes=(-36, 0, 36, 176), turn=turn, scutes=scutes, scute=scute)
        out.append((side, s, knee, foot))
    return out


def folded(p, mass, shoulder, row0, row1, row2, quills):
    """The cocks' folded wing: a smooth shoulder, two falls of round feathers under it, and the long ones to its point."""
    w = Fold(p, (548, 452), (352, 616), (88, 98, 103, 92, 66, 40), 72)
    w.pad("wingmass", (464, 528), (13, 104, 62), mass, off=-8, tint=lambda a, b: m.ramp(a, [(-1, shoulder), (-0.45, shoulder), (0.1, mass), (1, mass)]))
    w.row("quill", 7, [(500, 548), (470, 506)], [(462, 612), (408, 620), (356, 617), (346, 600), (358, 578), (376, 552), (398, 526)], 19, quills, 3, step=1.5, shape=FINGER, thick=8)
    w.row("second", 6, [(540, 520), (470, 462)], [(524, 584), (494, 604), (454, 600), (424, 574), (406, 540), (410, 506)], 23, row2, 13, step=1.0, thick=9)
    w.row("covert", 6, [(550, 494), (478, 446)], [(546, 548), (516, 568), (480, 562), (446, 540), (424, 508), (430, 478)], 24, row1, 20, step=1.0, thick=9)
    w.row("lesser", 7, [(546, 480), (490, 440)], [(556, 518), (538, 540), (512, 546), (486, 538), (464, 520), (450, 496), (450, 472)], 19, row0, 25, step=0.7, thick=6, tilt=-3)
    w.pad("shoulder", (510, 480), (12, 57, 48), shoulder, off=22, turn=-8, tint=lambda a, b: m.ramp(np.clip(0.5 + 0.5 * a, 0, 1), [(0, shoulder), (0.6, shoulder), (1, row0[1].dark)]))
    return w


# ==== Cocosel ==================================================================================================================
RUSSET, RUSSETLT, RUSSETDK, GREEN, GREENLT, GREENDK = "#B84C26", "#C75A2E", "#94381C", "#42853F", "#64A44C", "#2C6331"
COMB, COMBLT, COMBDK, BEAKLT, BEAKDK, SHIN, SHINDK, CLAWC, BROW, INKH = "#E04A38", "#F0705A", "#B83428", "#CBB188", "#94785A", "#E9BF5E", "#CC9A44", "#A87B3C", "#6E2A16", "#1C120E"
U = 0.00081                                                             # the picture's pixels on the model


def head(p):
    k = p.k
    H = m.Head(p.d.out(p.at(577, 262)), -5, 5, p.u)
    a = math.radians(9); H.M = H.M @ np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])       # cocked to one side
    k.add("skull", H.put(ell((0, 4, 2), (101, 100, 96))), RUSSET, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"cheek{b}", H.put(ell((36 * s, -34, -28), (56, 58, 50))), RUSSET, "head")
    k.add("muzzle", H.put(ell((0, -82, -12), (32, 26, 27))), RUSSET, "head")
    av.beak(H, k, "beaklow", [(0, -84, -25), (0, -118, -31), (0, -147, -31)], [24, 17, 4], [(0, BEAKDK), (1, "#A88A68")], wide=1.15)
    av.beak(H, k, "beak", [(0, -84, -5), (0, -116, -2), (0, -143, -12), (0, -158, -27)], [27, 24, 14, 2], [(0, "#BBA07A"), (0.4, "#D8C099"), (1, BEAKLT)], wide=0.95)
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((17 * s, -118, 9), (3, 6, 4), sub=2)), "#7A6048", "head", fuse=False, surface="shell")
    # a soft little comb, its plane turned so that both of the game's cameras see it broad
    e = unit(0.5, 0.86, 0); n = np.array([0.86, -0.5, 0])
    c = lambda a, z: np.array([0, -30, 78]) + e * a + UP * z
    S = [m.tress([c(*q) for q in L], R, n, f, seg=12)[0] for L, R, f in (
        ([(-34, -2), (-8, 22), (24, 28), (58, 18)], (9, 20, 23, 13), 0.62),
        ([(16, 22), (12, 52), (20, 74)], (22, 24, 15), 0.6), ([(-12, 16), (-22, 40), (-20, 56)], (16, 17, 10), 0.62), ([(46, 20), (62, 38), (80, 44)], (16, 17, 9), 0.62))]
    S += [ell(c(a, z), np.array([r, r, r]) * 1.0, sub=3) for a, z, r in ((21, 72, 14), (-20, 55, 10.5), (79, 44, 9.5))]
    V, G = m.melt(k, [H.put(s) for s in S], 0.0036, 4)
    z = ((V - H.o) @ H.M)[:, 2] / p.u
    m.tint(k, "comb", (V, G), m.ramp(np.clip((z - 84) / 76, 0, 1), [(0, COMBDK), (0.35, COMB), (0.75, "#E8573F"), (1, COMBLT)]), "head", surface="skin")
    return H


def skin(p):
    def f(P, C):
        x, px, py = p.seen(P)
        edge = np.interp(px, [390, 450, 540, 640, 720], [452, 500, 545, 560, 566])
        D = mix(C, GREEN, smoothstep(edge - 30, edge + 34, py))
        D = mix(D, GREENDK, 0.65 * smoothstep(600, 650, py) * smoothstep(40, 14, np.abs(x)))
        return mix(D, RUSSETDK, 0.55 * smoothstep(318, 350, py) * smoothstep(388, 360, py))                       # the shade under the big head
    return f


def feathers(p, F, H):
    back = lambda px, py, w: [p.d.out(p.at(px, py) + np.array([x * w, 0, -abs(x) ** 2 * w * 0.5]) * p.u) for x in np.linspace(-1, 1, 11)]
    for r, (px, py, w, n, c) in enumerate(((442, 440, 44, 5, "#6E7A36"), (470, 424, 56, 6, "#8E5A2C"), (500, 412, 64, 6, RUSSETDK), (530, 402, 68, 6, RUSSET))):       # over the back
        p.fall(F, f"mantle{r}", back(px, py, w), (0, 1, -0.5), n, 34, 26, c, "body")
    for r, (f0, b0, n, L, c, o) in enumerate(((454, 400, 13, 50, RUSSETDK, 0), (424, 384, 12, 46, RUSSET, 14), (394, 366, 11, 44, "#C2552C", -10), (366, 344, 10, 40, RUSSET, 8), (338, 322, 10, 34, "#AE4522", -6))):    # the cape
        p.fall(F, f"cape{r}", p.ring(616 - 6 * r, f0, b0, 92 - 7 * r, 92 - 7 * r, -186 + o, 186 + o, 27), (0, -0.05, -1), n, L, 26, c, "head" if r else "body", flick=0.18, lift=3 * p.u)
    thigh_falls(p, F, (GREENDK, GREEN))
    p.fall(F, "belly", p.ring(600, 580, 570, 90, 120, -112, 112), (0, 0.2, -1), 12, 26, 22, "#4B7F3A", "body")
    p.fall(F, "belly1", p.ring(616, 545, 535, 90, 110, -112, 112), (0, 0.15, -1), 12, 26, 22, "#8A6431", "body")


def tail(p):
    A = [look([(0, GREENDK), (0.4, a), (0.85, b), (1, c)], heart=[(0, "#24532A"), (1, a)], shade=0.24) for a, b, c in (("#4E9242", GREENLT, "#79B558"), ("#397A3A", "#55974A", "#6CAA54"))]
    for i, (L, h, x) in enumerate((([(434, 480), (384, 440), (330, 386), (250, 372)], 30, 0), ([(430, 492), (366, 474), (318, 440), (268, 418)], 26, 9), ([(430, 498), (376, 492), (328, 484), (284, 480)], 21, -9),
                                   ([(432, 480), (408, 446), (390, 416), (371, 386)], 22, -10), ([(434, 474), (424, 446), (418, 424), (414, 400)], 16, 8), ([(430, 504), (386, 512), (350, 520), (308, 540)], 20, 7), ([(434, 508), (402, 526), (376, 538), (344, 552)], 17, -6))):
        plume(p.d, f"tail{i}", "tail", [p.at(a, b, x * t) for (a, b), t in zip(L, (0.3, 0.7, 1.2, 1.6))], h * p.u, A[i % 2], (1, 0.0, 0.15 if x >= 0 else -0.1), ROUND, 10 * p.u, tilt=6 * (1 if x >= 0 else -1), n=12)
    B = [look([(0, "#5E5A2A"), (0.5, "#5F7A36"), (1, "#7C9A46")]), look([(0, "#5E4A26"), (0.6, "#4F6A30"), (1, "#6A8A3E")])]
    for sg in (1, -1):                                                   # the tuft at its root, on both sides
        for i, (a, b) in enumerate(((372, 448), (390, 428), (412, 440), (352, 478), (362, 506), (384, 530))):
            plume(p.d, f"tuft{'fb'[sg < 0]}{i}", "tail", [p.at(446, 484, 26 * sg), p.at((446 + a) / 2, (484 + b) / 2, 34 * sg), p.at(a, b, 24 * sg)], 19 * p.u, B[i % 2], (sg, 0, 0.1), ROUND, 12 * p.u)


def wing(p):
    dk = dict(shade=0.2)
    Q = [look([(0, GREENDK), (0.5, c), (0.92, e), (1, "#7DB45C")], heart=[(0, "#234F28"), (1, "#8CC068")], **dk) for c, e in (("#458A40", GREENLT), ("#397A3A", "#579A4A"))]
    R2 = [look([(0, "#4E3A1C"), (0.45, c), (0.86, e), (1, "#93A750")], **dk) for c, e in (("#5E8038", "#6FA048"), ("#50782F", "#62933F"))]
    R1 = [look([(0, "#5E2A14"), (0.4, c), (0.84, e), (1, "#A4984C")], **dk) for c, e in (("#8C5A2C", "#86893F"), ("#7E5228", "#747C36"))]
    R0 = [look([(0, RUSSETDK), (0.5, c), (0.9, c), (1, "#D06A3A")], **dk) for c in ("#BE522A", "#AE4722")]; R0[1].dark = "#A9441F"
    folded(p, GREENDK, "#BE522A", R0, R1, R2, Q)


def cocosel(src, out_path):
    k = Kit(src, coat="fur"); p = Picture(k, U, 532, 925, 21.5)
    trunk(p, (RUSSET, RUSSET, GREEN)); H = head(p)
    F = Fur(k, 0.0055, 4, seed=33)
    feathers(p, F, H); tail(p); wing(p)
    shins(p, SHIN, CLAWC, scute=SHINDK)
    E0, W = (54, -78, 6), (0.55, -0.83, 0.1)
    m.brow(k, H, F.tree, E0, W, [(-0.85, 1.5), (-0.1, 1.78), (0.85, 1.5)], (23 * p.u, 23.5 * p.u), [2.2 * p.u, 6.2 * p.u, 1.8 * p.u], BROW, f=0.6)
    m.build(k, skin(p), voxel=0.0055, smooth=4, band=0.007, wband=0.03)
    E = av.eye_places(k, H, E0, W)
    def eye(u, v):
        C = np.tile(srgb("#F6F0E6"), (len(u), 1)); r = np.hypot(u + 0.1, v - 0.02)
        C[r < 0.64] = srgb("#5A3420"); C[r < 0.5] = srgb("#1E120D"); C[np.hypot(u + 0.32, v - 0.26) < 0.21] = (1, 1, 1); C[np.hypot(u - 0.14, v + 0.24) < 0.09] = srgb("#C9A08A")
        return C
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (23 * p.u, 23.5 * p.u), OVAL, eye, RUSSET, INKH, rimwide=1.13, shut=1.0, line=0.17, rings=24, segs=72))
    k.export(out_path)


# ==== what cocomunte.py takes from here, kept to the letter =====================================================================
INK = srgb("#1A1412")
WHITE = np.array([1.0, 1.0, 1.0])
SCLERA = srgb("#FBF6EE")
IRIS = srgb("#6A4226")


def eye_open(sclera=SCLERA, iris=IRIS, ink=INK, iris_r=0.62, pupil_r=0.3, iris_c=(-0.14, -0.06), rim=0.86):
    def eye(u, v):
        r = np.hypot(u, v)
        c = np.tile(sclera, (len(u), 1))
        c[np.hypot(u - iris_c[0], v - iris_c[1]) < iris_r] = iris
        c[np.hypot(u - iris_c[0], v - iris_c[1] + 0.02) < pupil_r] = ink
        c[np.hypot(u - iris_c[0] - 0.14, v - iris_c[1] - 0.22) < 0.16] = WHITE
        c[r > rim] = ink
        return c
    return eye


def lay_eyes(k, state, E, de, half, look, lid, ink=INK, eps=0.003):
    T.lay_eyes(k, state, E, de, half, look, lid, ink, eps=eps)


if __name__ == "__main__":
    cocosel(*args())
