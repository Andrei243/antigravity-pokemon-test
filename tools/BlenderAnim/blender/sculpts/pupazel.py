# Pupazel, the hoopoe chick (Carpathia No. 10047), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py), on the frame of the standing birds (porumbel.py and cocosel.py, through sibling):
#   blender --background --factory-startup --python sculpts/pupazel.py -- <the export's Pupazel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10047-Pupazel.jpg) and its brief (CP-dex-1b, "47. Pupazel: a hoopoe
# chick"): a plump cinnamon chick with a big round head; a short fan of a crest swept back over its crown, each feather
# white and then black at its end; round bright eyes in a pale ring, a slim dark bill curved down and open to beg; a pale
# torn bib; folded wings, cinnamon at the shoulder and then barred black and white in scallops to their point; a short
# black tail with a white band; stout grey feet. It grows into Pupazoi (pupazoi.py), whose colours and crest it has.
#
# The picture faces right; its px are turned round here (1024 less each) for the frame, whose Left takes one facing left.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

b = sibling("porumbel")
C, av, m, Fur, look, plume, mix, I = b.C, b.av, b.m, b.Fur, b.look, b.plume, b.mix, b.I
ROUND, LEAF, FINGER, UP, OVAL = b.ROUND, b.LEAF, b.FINGER, b.UP, b.OVAL
BODY, BODYLT, BODYDK, CREAM, RING = "#C67A47", "#D58C58", "#985632", "#E9BE97", "#E6B98F"
BLACK, BLACKLT, WHITE = "#262320", "#3C3834", "#F1EDE4"
BEAK, BEAKLT, BEAKDK, MOUTH, TONGUE = "#524744", "#756865", "#352C2B", "#451A17", "#DB8478"
LEG, CLAW, INK = "#7C706D", "#403634", "#15100D"
U, X0, GROUND, YAW = 0.00069, 468, 850, 10


def trunk(p):
    p.ball("body", 482, 606, (206, 214, 184), BODY, "body", rot=(-12, 0, 0))
    p.ball("breast", 432, 548, (184, 168, 176), BODY, "body", rot=(-8, 0, 0))
    p.ball("rump", 590, 652, (124, 160, 82), BODY, "tail", rot=(-4, 0, 0))
    p.d.add("neckroot", tube([p.at(450, 500), p.at(440, 420)], [168 * p.u, 148 * p.u]), BODY, "body")
    p.d.add("neck", tube([p.at(446, 476), p.at(432, 400)], [157 * p.u, 141 * p.u]), BODY, "head")
    for s, n, px in ((1, "R", 486), (-1, "L", 462)):
        o = np.array([80 * s, 0, 0]) * p.u
        p.d.add(f"thigh{n}", tube([p.at(px, 700) + o * 0.9, p.at(px, 752) + o, p.at(px, 790) + o], [r * p.u for r in (80, 58, 28)]), BODYDK, f"leg{n}")


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(426, 358)), 0, 9, p.u)
    k.add("skull", H.put(ell((0, 6, 2), (145, 142, 122))), BODY, "head")
    k.add("muzzle", H.put(ell((0, -98, -24), (62, 56, 48))), BODY, "head")
    for s, n in ((1, "R"), (-1, "L")):
        k.add(f"cheek{n}", H.put(ell((58 * s, -30, -56), (84, 86, 62))), BODY, "head")
    av.beak(H, k, "beaklow", [(0, -108, -46), (0, -166, -64), (0, -218, -94), (0, -250, -124)], [32, 24, 14, 1.8], [(0, BEAKLT), (0.4, BEAK), (1, BEAKDK)], wide=0.98)
    av.beak(H, k, "beak", [(0, -104, -8), (0, -166, 6), (0, -232, 0), (0, -300, -36)], [36, 28, 17, 1.8], [(0, BEAKLT), (0.4, BEAK), (1, BEAKDK)], wide=0.92)
    k.add("mouth", outward(H.put(tube([(0, -96, -28), (0, -150, -29), (0, -186, -36)], [34, 25, 4], seg=16))), MOUTH, "head", fuse=False, surface="skin")
    k.add("tongue", outward(H.put(tube([(0, -120, -42), (0, -168, -50), (0, -206, -70)], [16, 14, 4], seg=12))), TONGUE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((22 * s, -152, 17), (4, 11, 4.5), sub=2)), BEAKDK, "head", fuse=False, surface="shell")
    return H


def crest(p, H):
    """Short feathers over the crown, swept back, one over the next, white and then black at their ends; the fan runs back
    and out to +X, so that both of the game's cameras see it broad."""
    e = unit(0.42, 0.9, 0); f = np.array([0.9, -0.42, 0]); q = lambda a, z, o=0.0: H.at(*(e * a + UP * z + f * o))
    def col(c, L, white, black):
        w0, w1 = 1 - (white + black) / L, 1 - black / L
        return look([(0, BODY), (0.3, c), (w0, c), (1, BLACK)], bars=[(w0, w1, WHITE), (w1, 1.01, BLACK)], shade=0.12)
    # each: its root and its tip (back, up from the head's middle), half its breadth, how it bends
    F = (((-70, 96), (-62, 176), 25, -8), ((-46, 100), (-8, 210), 28, -14), ((-20, 104), (54, 222), 30, -18), ((8, 102), (112, 212), 31, -20), ((34, 96), (154, 184), 30, -20), ((56, 84), (178, 144), 28, -18), ((74, 66), (178, 100), 25, -14))
    T = ((0, 0.6), (0.3, 0.9), (0.62, 1), (0.8, 0.95), (0.92, 0.66), (1, 0.14))
    for i, (r, t, h, bow) in enumerate(F):
        r, t = np.array(r, float) * 0.94, np.array(t, float); L = np.linalg.norm(t - r); s = np.array([-(t - r)[1], (t - r)[0]]) / L; o = (i - 3) * -3.4
        P = [q(*(r + (t - r) * v - s * bow * 4 * v * (1 - v)), o) for v in (0, 0.33, 0.66, 1)]
        plume(p.w, f"crest{i}", "head", P, h * p.u, col((BODYLT, "#CC8250")[i % 2], L, 15, 30), H.way(*f), T, 16 * p.u, tilt=7, n=8)
    S = [look([(0, BODY), (0.6, c), (1, BODYLT)]) for c in (BODY, "#BC7040")]
    for sg in (1, -1):                                                  # the small ones at its root, on both sides
        for i, (r, t) in enumerate((((-74, 84), (-56, 134)), ((-40, 92), (-6, 148)), ((0, 92), (48, 144)), ((36, 82), (94, 120)))):
            plume(p.w, f"root{'ab'[sg < 0]}{i}", "head", [q(*r, 14 * sg), q((r[0] + t[0]) / 2, (r[1] + t[1]) / 2, 25 * sg), q(*t, 17 * sg)], 27 * p.u, S[i % 2], H.way(*(f * sg)), ROUND, 16 * p.u)


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); q = (P - H.o) @ H.M / H.s; a = p.d.back(P) / p.u; th = np.degrees(np.arctan2(a[:, 0], -a[:, 1] - 10)); D = np.array(D)
        hd = np.linalg.norm((q - (0, 0, -6)) / (162, 160, 140), axis=1) < 1.0
        D = mix(D, BODYDK, (~hd) * smoothstep(700, 780, py) * 0.85)
        e = np.abs(th); low = np.interp(e, [0, 14, 30, 44, 56], [640, 622, 590, 540, 470]) + 15 * tri(th / 10.0)
        front = inside(py - low, 5) * inside(e - 56 - 4 * tri(py / 26.0), 2.5) * (a[:, 1] < 20)
        hq = np.degrees(np.arctan2(np.abs(q[:, 0]), -q[:, 1])); top = np.interp(hq, [0, 24, 44, 80], [-44, -52, -76, -118]) + 5 * tri(hq / 11.0)
        D = mix(D, CREAM, front * inside(q[:, 2] - top, 4))
        return mix(D, BODYDK, hd * smoothstep(-70, -112, q[:, 2]) * smoothstep(30, 80, hq) * smoothstep(175, 110, hq) * 0.5)
    return f


def wing(p):
    w = C.Fold(p.right, I((540, 490))[0], I((760, 690))[0], (170, 206, 204, 176, 140, 100), 100, sag=(14, 50))
    Q = [look([(0, BLACK), (1, BLACKLT)], bars=[(0.7, 0.84, WHITE)], shade=0.12), look([(0, BLACKLT), (1, BLACK)], bars=[(0.66, 0.8, WHITE)], shade=0.12)]
    w.row("quill", 4, I((596, 650), (690, 560)), I((690, 712), (738, 716), (768, 696), (768, 660)), 36, Q, 18, step=4, shape=FINGER, thick=14, share=b.calm(0.45))
    v = b.Shield(p, (510, 500), 38.6, [(-10, 6), (0, 32), (20, 72), (54, 98), (128, 100), (203, 74), (262, 38), (296, 10)], [(-12, -8), (8, -56), (58, -82), (128, -90), (206, -78), (262, -44), (296, -8)], (174, 212, 232, 236, 230, 218), tuck=(10, 52))
    bars = [(74, 112, BLACK), (112, 146, WHITE), (146, 186, BLACK), (186, 214, WHITE), (214, 244, BLACK), (244, 262, WHITE), (262, 310, BLACK)]
    v.add("wing", lambda u: m.ramp(np.clip(u / 80, 0, 1), [(0, BODYLT), (0.6, BODY), (1, "#BC7040")]), bars, lobes=5, deep=17, skew=-16, n=54, thick=26, share=b.calm(0.45))


def tail(p):
    T = [look([(0, BLACKLT), (1, BLACK)], bars=[(0.52, 0.72, WHITE)], shade=0.12)]
    for i, (dx, dy, dz, L) in enumerate(((-0.06, 1, -0.16, 208), (0.66, 0.86, 0.06, 196), (0.14, 1, -0.14, 226), (0.48, 0.92, -0.02, 220), (0.31, 0.98, -0.08, 234))):
        e = unit(dx, dy, dz); o = p.at(620, 668) + np.array([dx * 70, 0, 0]) * p.u
        plume(p.d, f"tail{i}", "tail", [o, o + e * L * 0.5 * p.u + UP * 6 * p.u, o + e * L * p.u], 33 * p.u, T[0], (0.55, -0.45, 0.78), FINGER, 14 * p.u, tilt=5, n=6)


def pupazel(src, out_path):
    k = Kit(src, coat="fur"); p = b.Left(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p); F = Fur(k, 0.0055, 4, seed=47)
    crest(p, H); wing(p); tail(p)

    # the back, barred between the wings as they are: each band the end of a fall that the next one covers
    for i, (py, r, n, L, c0, c1) in enumerate(((560, 186, 7, 62, BLACK, BLACK), (526, 180, 7, 60, WHITE, WHITE), (492, 172, 7, 60, BLACK, BLACK), (460, 162, 7, 58, BODY, "#BC7040"), (424, 150, 6, 58, BODY, BODYLT))):
        b.graded(p, F, f"mantle{i}", p.ring(478, py, py, r, r, 108, 252, 17), (0, 0.55, -1), n, L, 26, [(0, c0), (1, c1)], "body", 60 + i, flick=0.05, ridge=0.08, wild=0.12, sharp=0.4, thick=6 * p.u, lift=5 * p.u)
    for n, x, px in (("R", 80, 486), ("L", -80, 462)):
        b.cuff(p, F, f"cuff{n}", f"leg{n}", px, x, ((772, 40, 6, 28),), (BODYDK,))
    for side, s, px, turn in (("R", 1, 490, 4), ("L", -1, 456, -8)):
        o = lambda py, x, y=0.0: p.at(px, py) + np.array([x * s, y, 0]) * p.u
        av.leg(p.d, "shin", side, o(782, 80, 8), o(806, 82, 16), o(p.g - 14, 84), [q * p.u for q in (17, 16.5, 15.5, 17)], LEG, CLAW, L=72 * p.u, r=14 * p.u, claw=28 * p.u, turn=turn)
    m.build(k, skin(p, H), voxel=0.0055, smooth=4, band=0.006, wband=0.024)
    E = av.eye_places(k, H, (94, -104, 6), (0.66, -0.74, 0.05))
    eye = av.round_eye([(0, "#7A4E30"), (0.4, "#4C2E1E"), (1, INK)], INK, INK, at=(-0.06, 0.04), size=0.6, glint=((-0.26, 0.4, 0.26), (0.34, -0.42, 0.13)))
    def lay(s):
        for q, n in E if s in ("Open", "Fierce") else ():                # the pale ring round it
            k.decal(q, n, (50 * p.u, 50 * p.u), RING, eps=0.0024, rings=8, segs=72)
        av.lay_eyes(k, s, E, (37 * p.u, 37.5 * p.u), OVAL, eye, BODY, INK, rimwide=1.08, shut=1.0, line=0.18, rings=26, segs=78)
    k.eye_states(lay)
    k.export(out_path)


if __name__ == "__main__":
    pupazel(*args())
