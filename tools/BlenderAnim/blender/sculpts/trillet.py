# Trillet, the wren chick that never stops singing (Carpathia No. 10010), sculpted from nothing on the skeleton and clips of
# the game's own export of it (sculptkit.py), on the frame of the standing birds (porumbel.py and cocosel.py, through sibling):
#   blender --background --factory-startup --python sculpts/trillet.py -- <the export's Trillet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10010-Trillet.jpg) and its brief (CP-dex-1, "10. Trillet: a songbird
# chick"): a tiny brown bird as round as an apple, with no neck; its head turned aside and lifted, the bill thrown wide open
# in song, a round dark eye in a pale ring; a great cream breast strewn with dark drops, rosy at its foot; folded wings that
# end in long feathers past the rump, and three or four long narrow feathers of a tail cocked straight up behind; thin dark
# legs with long toes, set apart. The notes of light it sings are an effect and are left to the battle.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

b = sibling("porumbel")
C, av, m, gl, Fur, look, plume, mix, I = b.C, b.av, b.m, b.av.gl, b.Fur, b.look, b.plume, b.mix, b.I
ROUND, LEAF, FINGER, UP, OVAL = b.ROUND, b.LEAF, b.FINGER, b.UP, b.OVAL
BROWN, BROWNLT, BROWNDK, BAR, CREAM, ROSE, SPOT = "#AF7B47", "#C08C55", "#84562F", "#6B4426", "#F0DDB2", "#BE967C", "#5A3E2A"
BEAK, BEAKLT, BEAKDK, MOUTH, TONGUE, RING = "#6E6058", "#A08A74", "#463B38", "#421815", "#DE8C86", "#EBCB97"
LEG, CLAW, INK, IRIS = "#594548", "#372A2C", "#16100C", "#4A3020"
RIGHT = np.array([0.853, 0.522, 0])                                     # across the picture of the game's front camera
U, X0, GROUND, YAW = 0.00055, 535, 832, 7


def trunk(p):
    p.ball("body", 528, 545, (188, 196, 168), BROWN, "body", rot=(-10, 0, 0))
    p.ball("breast", 482, 520, (166, 150, 160), BROWN, "body", rot=(-8, 0, 0))
    p.ball("rump", 618, 548, (118, 146, 96), BROWN, "tail", rot=(14, 0, 0))
    p.d.add("neckroot", tube([p.at(500, 500), p.at(500, 430)], [150 * p.u, 132 * p.u]), BROWN, "body")
    p.d.add("neck", tube([p.at(500, 470), p.at(500, 400)], [138 * p.u, 122 * p.u]), BROWN, "head")
    for s, n, px in ((1, "R", 545), (-1, "L", 520)):
        o = np.array([76 * s, 0, 0]) * p.u
        p.d.add(f"thigh{n}", tube([p.at(px, 640) + o * 0.9, p.at(px, 690) + o, p.at(px + 4, 722) + o], [r * p.u for r in (62, 40, 19)]), ROSE, f"leg{n}")


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(492, 380)), -12, 21, p.u); q = lambda *P: [(x, y, z) for x, y, z in P]
    k.add("skull", H.put(ell((0, 4, 2), (124, 124, 110))), BROWN, "head")
    k.add("muzzle", H.put(ell((0, -88, -10), (52, 46, 44))), BROWN, "head")
    av.beak(H, k, "beaklow", q((0, -96, -34), (0, -146, -54), (0, -196, -74)), [36, 25, 2], [(0, BEAKLT), (0.45, BEAK), (1, BEAKDK)], wide=1.05)
    av.beak(H, k, "beak", q((0, -94, 14), (0, -146, 40), (0, -214, 62)), [38, 26, 2], [(0, BEAKLT), (0.4, BEAK), (1, BEAKDK)], wide=0.98)
    k.add("mouth", outward(H.put(tube(q((0, -84, -11), (0, -134, -7), (0, -166, -4)), [40, 30, 4], seg=16))), MOUTH, "head", fuse=False, surface="skin")
    k.add("tongue", outward(H.put(tube(q((0, -108, -28), (0, -152, -37), (0, -182, -47)), [17, 15, 4], seg=12))), TONGUE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((19 * s, -128, 37), (4, 9, 4), rot=(-20, 0, 0), sub=2)), BEAKDK, "head", fuse=False, surface="shell")
    return H


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); q = (P - H.o) @ H.M / H.s; a = p.d.back(P) / p.u; th = np.degrees(np.arctan2(a[:, 0], -a[:, 1] - 20)); D = np.array(D)
        side = np.interp(py, [380, 430, 500, 600, 680, 730], [58, 60, 62, 60, 48, 28]) + 5 * tri(py / 30.0)
        front = inside(np.abs(th) - side, 2.2)
        hq = np.degrees(np.arctan2(np.abs(q[:, 0]), -q[:, 1]))                                     # the head's own: the cream runs up to the bill under its cheeks
        top = np.interp(hq, [0, 30, 60, 100], [-30, -44, -78, -120]) + 6 * tri(hq / 14.0)
        front = front * inside(q[:, 2] - top, 4)
        D = mix(D, CREAM, front); D = mix(D, ROSE, inside(np.abs(th) - side - 16, 5) * smoothstep(634, 652, py - 0.06 * a[:, 0]))

        cheek = inside(np.hypot((q[:, 1] + 6) / 58, (q[:, 2] + 34) / 44) - 1, 0.1) * (np.abs(q[:, 0]) > 50) * (1 - front)
        return mix(D, "#9E6B3C", cheek * 0.8)
    return f


def drops(p, F):
    """The dark drops on its breast, few and large, laid on the skin in staggered rows."""
    R = np.random.RandomState(10); V0, G = ell((0, 0, 0), (1, 1, 1), sub=2); V0 = np.asarray(V0); n = 0
    for r, (py, c, wide) in enumerate(((452, 3, 26), (490, 5, 44), (530, 6, 50), (572, 6, 50), (614, 5, 44))):
        for i in range(c):
            a = -wide + 2 * wide * i / (c - 1) + R.uniform(-4, 4); s = math.radians(a); o = p.at(500, py + R.uniform(-8, 8)); d = p.d.out((math.sin(s), -math.cos(s), 0)); o = p.d.out(o)
            q, nn, _, _ = F.tree.ray_cast(tuple(o + d * 0.5), tuple(-d)); q, nn = np.array(q), np.array(nn)
            e1 = unit(*np.cross((0.36 * R.uniform(-1, 1), 0, 1.0), nn)); e2 = np.cross(nn, e1); z = R.choice((6.4, 8.2, 9.6)) * p.u
            t = V0[:, 1:2]; w = V0[:, :1] * (1 - 0.32 * t)
            p.k.add(f"drop{n}", (q + nn * 1.4 * p.u + w * e1 * z + t * e2 * z * 1.75 + V0[:, 2:] * nn * 3.4 * p.u, G), SPOT, "body", fuse=False); n += 1


def wing(p):
    w = C.Fold(p.right, I((590, 455))[0], I((838, 612))[0], (150, 186, 184, 160, 128, 104), 92, sag=(14, 40))
    B = lambda a, e: b.look([(0, BROWNDK), (0.4, a), (0.9, e), (1, BROWNLT)], bars=[(0.9, 1.01, BAR)], heart=[(0, BROWNDK), (1, BROWNDK)], shade=0.2)
    w.row("quill", 5, I((640, 548), (672, 480)), I((766, 618), (838, 614), (826, 588), (800, 560), (766, 532)), 25, [B("#9A683A", "#A8743F"), B("#8A5B31", "#9A683A")], 4, step=3.4, shape=FINGER, thick=13, share=b.calm(0.45))
    v = b.Shield(p, (580, 455), 32, [(-10, 0), (6, 20), (30, 34), (70, 42), (112, 40), (146, 32), (168, 18), (174, 4)], [(-10, -8), (2, -34), (30, -62), (70, -78), (112, -80), (146, -70), (168, -46), (174, -10)], (158, 194, 210, 214, 212, 204), tuck=(12, 40))
    v.add("wing", lambda u: m.ramp(np.clip(u / 170, 0, 1), [(0, BROWNLT), (0.45, "#B4804A"), (1, "#A8743F")]), ((66, 80, BAR), (112, 126, BAR)), lobes=4, deep=13, skew=-10, n=40, thick=26, share=b.calm(0.45))


def tail(p):
    o = p.d.out(p.at(664, 520)); n = unit(0.5, -0.83, 0.1)
    T = [lambda B, c=c, e=e: look([(0, BROWNDK), (0.35, c), (0.85, e), (1, BROWNLT)], bars=B, heart=[(0, BROWNDK), (0.95, BROWNDK), (1, c)], shade=0.18) for c, e in (("#A8743F", "#B4804A"), ("#96653A", "#A8743F"))]
    for i, (r, z, h) in enumerate(((-6, 212, 27), (128, 196, 29), (38, 270, 30), (98, 296, 32))):
        e = (RIGHT * r + UP * z) * p.u; bk = np.array([0, 0.05, 0]) + n * (i - 1.5) * 0.006
        plume(p.w, f"tail{i}", "tail", [o + e * t + bk * t + (RIGHT * z - UP * r) * p.u * 0.05 * math.sin(math.pi * t) for t in (0, 0.33, 0.66, 1)], h * p.u, T[i % 2]([(d / math.hypot(r, z), (d + 13) / math.hypot(r, z), BAR) for d in (128, 172, 216, 260) if d + 30 < math.hypot(r, z)]), n, ((0, 0.42), (0.3, 0.75), (0.62, 1), (0.82, 0.9), (0.93, 0.6), (1, 0.12)), 13 * p.u, tilt=5, n=6)
    S = [look([(0, BROWNDK), (0.6, c), (1, BROWNLT)]) for c in (BROWN, "#A06C3C")]
    for sg in (1, -1):                                                  # the tuft at its root, before and behind
        for i, (r, z) in enumerate(((-34, 60), (8, 96), (52, 98), (86, 66), (96, 22))):
            e = (RIGHT * r + UP * z) * p.u; c = o - (RIGHT * 14 + UP * 22) * p.u
            plume(p.w, f"tuft{'fb'[sg < 0]}{i}", "tail", [c, c + e * 0.55 + n * sg * 16 * p.u, c + e + n * sg * 13 * p.u], 25 * p.u, S[i % 2], n * sg, ROUND, 15 * p.u)


def small(p, F, H):
    K = [look([(0, BROWN), (0.4, "#A6723F"), (1, BROWNLT)], shade=0.12)]

    b.tufts(p, F, H, "crown", (6, 40, 108), (0, 0.8, 0.28), (44, 54, 44), 15, 0.36, K, lift=0.2, flick=0.35, both=(1,))



def trillet(src, out_path):
    k = Kit(src, coat="fur"); p = b.Left(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p); F = Fur(k, 0.0042, 4, seed=10)
    drops(p, F); small(p, F, H); wing(p); tail(p)
    for side, s, px, dy, turn in (("R", 1, 548, 0, 4), ("L", -1, 523, -34, -10)):
        o = lambda py, x, y=0.0: p.at(px, py) + np.array([x * s, y, 0]) * p.u
        av.leg(p.d, "shin", side, o(712, 76, 2), o(752, 80, 26), o(p.g - 10, 86, dy), [q * p.u for q in (11, 12.5, 9.5, 11)], LEG, CLAW, L=72 * p.u, r=9.6 * p.u, claw=26 * p.u, turn=turn)
    m.build(k, skin(p, H), voxel=0.0042, smooth=4, band=0.005, wband=0.024)
    E = av.eye_places(k, H, (92, -74, 24), (0.8, -0.6, 0.1))
    eye = av.round_eye([(0, "#6E4A30"), (0.4, IRIS), (1, INK)], INK, INK, at=(-0.04, 0.05), size=0.62, glint=((-0.3, 0.36, 0.27), (0.28, -0.42, 0.13)))
    def lay(s):
        for q, n in E if s in ("Open", "Fierce") else ():                # the pale ring round it
            k.decal(q, n, (41 * p.u, 42 * p.u), RING, eps=0.0018, rings=8, segs=72)
        av.lay_eyes(k, s, E, (30 * p.u, 31 * p.u), OVAL, eye, BROWN, INK, rimwide=1.06, shut=1.05, line=0.19, rings=24, segs=72, lift=-0.0006)
    k.eye_states(lay)
    k.export(out_path)


if __name__ == "__main__":
    trillet(*args())
