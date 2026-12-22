# Somnoros (Carpathia No. 10118, Water / Dark) sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/somnoros.py -- <the export's Somnoros.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10118-Somnoros.jpg) and its brief (CP-dex-3, "118"): the giant wels of
# the river's bottom: a broad flat head that is half of it, eyes in heavy lids that never open far, a mouth from one side to
# the other with a crooked end to its smile, a pot of a belly and a tail that draws out thin, swings up and curls over; olive
# and tan in blotches under a near-black back; ragged fins all along; two whiskers like ropes that hang from the corners of
# its mouth and trail along the ground; and a nightcap of river weed, a tangle of strands that hang over its brow and down.
#
# It stands on the frame of stiucuta.py (Swim: the picture as the front camera sees it; Cord, flesh, ropefin). The head looks
# nearly straight ahead, as the picture has it (both eyes show); the body swings out behind it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta"); finely = sibling("proteu").finely
Swim, Cord, flesh, ropefin, soft, UPZ, EYE, K, R = s.Swim, s.Cord, s.flesh, s.ropefin, s.soft, s.UPZ, s.EYE, s.K, s.R
veil, ramp, mix, tint, tress, build, surface_of, lay_eyes = s.veil, s.ramp, s.mix, s.tint, s.tress, s.build, s.surface_of, s.lay_eyes

C = dict(tan="#8A8260", olive="#58553A", dark="#222A26", belly="#988E68", lip="#BDB68C", lid="#6A6845", mouth="#33251F", tongue="#94735C", ink="#14170F", weed="#33461F", weedlit="#5A7434", weeddk="#1E2C15", whisk="#8C8560", whiskdk="#5E5A3E", nose="#3A3B2A")
FIN = ("#33352A", "#4E4D36", "#6E6A4A", "#2B2C22")
W = Swim(480, 812, 950, -8, off=(-0.03, -0.02, -0.011))
LINE = [(505, 562, 158, 0.05), (560, 550, 164, 0.0), (625, 544, 148, -0.07), (700, 542, 120, -0.14), (775, 550, 85, -0.2), (845, 543, 63, -0.25), (905, 508, 53, -0.28), (940, 452, 46, -0.29), (936, 392, 41, -0.29), (898, 350, 36, -0.28), (846, 331, 30, -0.27), (798, 326, 23, -0.26), (764, 322, 14, -0.255)]
V3 = lambda r, z, e: R * r + UPZ * z + K * e
CORD = Cord([W.deep(x, y, e) for x, y, _, e in LINE], [r / 950 for _, _, r, _ in LINE], {0: V3(0.1, 1, 0), 4: V3(0.1, 1, 0), 5: V3(-0.3, 1, 0.1), 6: V3(-0.8, 0.7, 0.15), 7: V3(-1, 0.1, 0.15), 8: V3(-0.9, -0.5, 0.15), 9: V3(-0.5, -1, 0.15), 10: V3(0, -1, 0.15), 12: V3(0.1, -1, 0.15)},
            [(0.6, "body"), (3.2, "body"), (5.4, "tail")])
H = W.turned(400, 520, 0.13, -8)
HOLD = lambda P: CORD.share(CORD.k[CORD.near(np.asarray(P))[0]])


def blotch(P, size, seed, n=2):
    """A slow noise through space, -1 to 1: where one tone of the hide runs into another."""
    out_ = np.zeros(len(P)); amp = 1.0; rs = np.random.RandomState(seed)
    for o in range(n):
        T = rs.uniform(-1, 1, (17, 17, 17)); q = np.asarray(P) * (2 ** o) / size + 40.0; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); v = 0.0
        for a in (0, 1):
            for b in (0, 1):
                for d in (0, 1): v = v + T[(i[:, 0] + a) % 17, (i[:, 1] + b) % 17, (i[:, 2] + d) % 17] * np.abs(1 - a - f[:, 0]) * np.abs(1 - b - f[:, 1]) * np.abs(1 - d - f[:, 2])
        out_ += amp * v; amp *= 0.5
    return out_


def sleepy(u, v):
    """The half of a pale eye that shows under its lid: a dark pupil up against the lid, a glint."""
    c = np.tile(srgb("#E9E6BE"), (len(u), 1)); c[v < -0.45] = srgb("#BDB98C"); c[np.hypot((u + 0.1) / 0.34, (v - 0.2) / 0.56) < 1] = srgb("#12140D"); c[np.hypot((u + 0.24) / 0.12, (v - 0.14) / 0.18) < 1] = srgb("#FFFFFF")
    return c


HALF = soft([(-1.0, 0.4), (-0.5, 0.5), (0.0, 0.42), (0.5, 0.2), (0.96, -0.12), (0.84, -0.42), (0.5, -0.72), (0.0, -0.92), (-0.5, -0.72), (-0.9, -0.15)], 56)


def catfish(src, out):
    c = C; k = Kit(src, coat="skin")
    k.add("trunk", flesh(CORD, 0, 12, lambda q: float(np.interp(q, [0, 2, 5, 12], [1.05, 0.98, 0.82, 0.7])), seg=30), c["tan"], "body")
    def ball(name, p, r, col, bone="head"): V, F = ell(p, r); k.add(name, outward((H.put(V), F)), col, bone)
    ball("skull", (0, 0.0, 0.062), (0.2, 0.165, 0.142), c["tan"]); ball("jaw", (0, 0.012, -0.024), (0.186, 0.166, 0.1), c["tan"]); ball("nape", (0.0, -0.09, 0.055), (0.18, 0.15, 0.155), c["tan"]); ball("gullet", (0.015, -0.03, -0.085), (0.16, 0.15, 0.115), c["tan"])
    from mathutils.bvhtree import BVHTree
    scalp = [p for p in k.parts if p["name"] in ("skull", "nape", "jaw")]; o = np.cumsum([0] + [len(p["V"]) for p in scalp]); scalp = BVHTree.FromPolygons(np.vstack([p["V"] for p in scalp]).tolist(), [[i + a for i in f] for p, a in zip(scalp, o) for f in p["F"]])
    for sd in (1, -1):
        ball(f"orb{sd}", (0.146 * sd, 0.052, 0.112), (0.046, 0.049, 0.048), c["lid"]); ball(f"cheek{sd}", (0.15 * sd, 0.03, 0.01), (0.06, 0.08, 0.055), c["tan"])
    bare = surface_of(k, 0.01, 4); on = lambda path, d=0.0: [W.cast(bare, x, y, lift=d)[0] for x, y in path]
    k.add("lipup", tube(on([(228, 480), (258, 463), (300, 450), (356, 446), (412, 456), (450, 474), (474, 490)], 0.0), [0.009, 0.0125, 0.0145, 0.0155, 0.0145, 0.0125, 0.009], seg=12), c["olive"], "head")
    k.add("liplow", tube(on([(232, 488), (262, 508), (306, 520), (356, 524), (410, 520), (448, 508), (472, 494)], 0.0), [0.009, 0.0135, 0.017, 0.0185, 0.017, 0.013, 0.009], seg=12), c["lip"], "head")
    # ---- the hide: tan, olive blotches, a near-black back whose edge runs down in tongues
    mid = lambda P: smoothstep(-0.05, 0.05, blotch(P, 0.058, 118) - 0.16)
    k.paint(mid, c["olive"], on=["trunk", "skull", "jaw", "nape", "cheek", "gullet"])
    def back(P):
        j, a, _ = CORD.near(P); kk = CORD.k[j]; q = (P - H.o) @ np.stack([H.N, H.F, UPZ], 1); hd = smoothstep(1.9, 0.8, kk); up = (1 - hd) * (72 - np.abs(a)) / 40 + hd * (q[:, 2] - 0.088 + 0.1 * np.clip(q[:, 1], 0, 0.1)) / 0.045
        return smoothstep(-0.07, 0.07, up + 0.18 + 1.0 * blotch(P, 0.085, 7))
    k.paint(back, c["dark"], on=["trunk", "skull", "nape", "cheek"])
    k.paint(lambda P: smoothstep(-0.05, 0.05, blotch(P, 0.06, 31) - 0.42) * back(P), c["olive"], on=["trunk", "skull", "nape"])
    def under(P):
        j, a, _ = CORD.near(P); return 0.6 * smoothstep(118, 150, np.abs(a)) * (CORD.k[j] < 6)
    k.paint(under, c["belly"], on=["trunk"])
    tree = surface_of(k, 0.0078, 4)
    W.bar(k, tree, "gape", [(238, 483, 3), (268, 485, 11), (312, 485, 17), (358, 485, 18), (404, 487, 14), (440, 489, 8), (466, 491, 2)], c["mouth"], "head", lift=0.0045, sides=(1,), per=7)
    W.bar(k, tree, "tongue", [(300, 495, 2), (330, 494, 7), (366, 494, 8), (400, 495, 6), (424, 496, 1.5)], c["tongue"], "head", lift=0.0075, sides=(1,), per=7)
    for sd, path in ((1, [(468, 490), (500, 488), (532, 480), (548, 472), (556, 484)]), (-1, [(236, 484), (226, 478), (220, 470)])): W.line(k, tree, f"smirk{sd}", path, [3.5, 4, 4, 3.5, 1], c["ink"], "head", sides=(1,))
    for i, x in enumerate((379, 297)): W.line(k, tree, f"nostril{i}", [(x - 6, 434), (x, 431), (x + 6, 435)], [2, 5.5, 2], c["ink"], "head", sides=(1,))
    # ---- fins
    rag = lambda nm, spec, **q: ropefin(k, W, nm, CORD, spec, FIN, bow=0.05, **{**dict(cut=0.2, valley=None, thick=0.014, nq=7), **q})
    rag("dorsal", [(1.3, 596, 306, 0), (1.7, 640, 300, 0), (2.1, 676, 322, 0), (2.5, 692, 362, 0), (2.9, 728, 388, 0), (3.4, 762, 420, 0), (3.9, 800, 446, 0), (4.4, 806, 474, 0)], cut=(0.07, 0.12, 0.2, 0.1, 0.18, 0.12, 0.2))
    rag("anal", [(3.4, 742, 676, 0), (3.9, 800, 648, 0), (4.4, 852, 628, 0), (4.9, 902, 604, 0), (5.4, 946, 572, 0), (5.9, 978, 530, 0), (6.4, 992, 480, 0), (6.9, 996, 430, 0), (7.4, 990, 382, 0), (7.9, 966, 334, 0), (8.5, 928, 304, 0), (9.2, 880, 288, 0), (9.9, 832, 284, 0), (10.4, 812, 300, 0)], cut=(0.12, 0.2, 0.1, 0.2, 0.12, 0.18))
    rag("inner", [(5.3, 830, 462, 0), (6.0, 850, 436, 0), (6.7, 868, 418, 0), (7.4, 874, 396, 0), (8.2, 858, 384, 0), (9.0, 836, 376, 0), (9.8, 812, 366, 0)], cut=0.24, thick=0.012)
    P = lambda x, y, d=0.0: W.deep(x, y, -0.255 + d)
    T = [[P(778, 314), P(752, 288), P(732, 272)], [P(774, 318), P(744, 302), P(722, 292)], [P(772, 322), P(742, 322), P(719, 320)], [P(774, 327), P(746, 344), P(728, 350)], [P(778, 331), P(760, 358), P(748, 376)]]
    V, col, _ = veil(T, FIN, cut=0.12, valley=None, thick=0.014, nq=8); tint(k, "fan", V, col, "tail", share=HOLD, surface="skin")
    pad = lambda nm, rays, bone, pair, **q: W.fin(k, nm, rays, FIN, bone, pair=pair, **{**dict(cut=0.03, valley=None, thick=0.018, nq=8), **q})
    Y = lambda *r: [[(x, y, d) for x, y, d in q] for q in r]
    for sd, bone in ((1, "finR"), (-1, "finL")):
        L = [[H.at(*p) for p in q] for q in Y([(602, 552, 0.2), (596, 610, 0.235), (616, 660, 0.25)], [(610, 548, 0.2), (628, 612, 0.245), (652, 672, 0.262)], [(618, 550, 0.2), (654, 600, 0.243), (686, 654, 0.258)], [(624, 556, 0.2), (662, 584, 0.235), (692, 612, 0.246)])]
        V, col, _ = veil([[p if sd > 0 else H.flip(p) for p in q] for q in L], FIN, cut=0.03, valley=None, thick=0.02, nq=8); tint(k, f"pectoral{sd}", V, col, bone, surface="skin")
    for i, (kk, a, l) in enumerate(((1.6, 128, 0.085), (3.6, 138, 0.07))):
        for sd in (1, -1):
            p, d = CORD.on(kk, a * sd, -0.012); t = CORD.at(kk)[1]; q = [[p + t * x, p + t * (x + g * l * 0.5) + d * l * 0.45, p + t * (x + g * l) + d * l * h - UPZ * 0.01] for x, g, h in ((-0.016, 0.1, 0.72), (-0.005, 0.55, 0.9), (0.006, 0.95, 0.72), (0.016, 1.1, 0.4))]
            V, col, _ = veil(q, FIN, cut=0.03, valley=None, thick=0.018, nq=7); tint(k, f"paddle{i}{sd}", V, col, "body", share=HOLD, surface="skin")
    # ---- whiskers: two ropes and a pair of short ones
    e0 = lambda x, y: (W.cast(tree, x, y)[0] - W.o) @ K
    a, b_ = e0(470, 488), e0(236, 482)
    ROPES = [([(464, 486, a - 0.01), (492, 520, a + 0.02), (516, 584, a + 0.055), (538, 656, a + 0.085), (574, 726, a + 0.105), (632, 780, a + 0.1), (700, 794, a + 0.06), (766, 776, a + 0.0), (828, 750, a - 0.07), (874, 748, a - 0.11), (904, 764, a - 0.14)]),
             ([(240, 482, b_ - 0.01), (216, 512, b_ + 0.01), (206, 580, b_ + 0.03), (204, 654, b_ + 0.045), (200, 716, b_ + 0.065), (187, 751, b_ + 0.08), (168, 752, b_ + 0.095), (164, 730, b_ + 0.11), (190, 712, b_ + 0.12), (238, 708, b_ + 0.13), (288, 726, b_ + 0.135)])]
    ropes = []
    for i, p in enumerate(ROPES):
        r = np.interp(np.linspace(0, 1, len(p)), [0, 0.12, 0.5, 0.8, 1], [0.0135, 0.0115, 0.0105, 0.008, 0.0012]); V, t, _ = tress([W.deep(*q) for q in p], list(r), None, 1.0, seg=10, per=7); tip = np.array(W.deep(*p[0]))
        def hang(P, tip=tip): g = 0.5 * smoothstep(0.05, 0.45, np.linalg.norm(np.asarray(P) - tip, axis=1)); return {"head": 1 - g, "body": g}
        tint(k, f"rope{i}", V, ramp(t, [(0, c["whisk"]), (0.55, c["whisk"]), (1, c["whiskdk"])]), "head", share=hang, surface="skin"); ropes.append(k.parts[-1])
    for i, p in enumerate(([(280, 552), (286, 596), (272, 632)], [(414, 556), (420, 602), (440, 640)])):
        q, m = W.cast(tree, *p[0]); d = (q - W.o) @ K; V, t, _ = tress([q - m * 0.008, W.deep(*p[1], d + 0.02), W.deep(*p[2], d + 0.02)], [0.0095, 0.0085, 0.0012], None, 1.0, seg=9, per=5); tint(k, f"barb{i}", V, ramp(t, [(0, c["whisk"]), (1, c["whiskdk"])]), "head", surface="skin")
    # ---- the nightcap: a tangle heaped on its crown, strands of it draped down all round, short over its brow, long beside and behind
    rs = np.random.RandomState(1180); n = 0; crown = np.array(H.put(np.array((0.02, -0.035, 0.18)))); heart = np.array(H.put(np.array((0.0, -0.03, 0.05)))); X_, Y_ = H.N, H.F
    V, F = ell((0.02, -0.04, 0.183), (0.122, 0.104, 0.043)); k.add("cap", outward((H.put(V), F)), c["weeddk"], "head", fuse=False, surface="leaf")
    def ray(az, el):
        """The way out of the head's heart at an azimuth (0 its left flank, 90 ahead) and an elevation, degrees."""
        a, e = math.radians(az), math.radians(el); return (X_ * math.cos(a) + Y_ * math.sin(a)) * math.cos(e) + UPZ * math.sin(e)
    def over(az, el, off):
        d = ray(az, el); hit = scalp.ray_cast(tuple(heart + d * 0.6), tuple(-d)); return (np.array(hit[0]) if hit[0] is not None else heart + d * 0.16) + d * off
    def strand(name, Q, r, tone, leaves=()):
        """A strand through places, thin to its tip, lit on its upper side; leaves: where along it a small blade stands off."""
        Q = [np.asarray(q, float) for q in Q]; rr = np.interp(np.linspace(0, 1, len(Q)), [0, 0.15, 0.7, 1], [0.75, 1, 0.8, 0.1]) * r; V, t, _ = tress(Q, list(rr), None, 1.0, seg=7, per=5)
        line = spline(Q, per=5); mid = line[np.minimum(np.round(t * (len(line) - 1)).astype(int), len(line) - 1)]; up = np.clip((V[0] - mid) @ unit(*(UPZ + 0.5 * EYE)) / r, -1, 1)
        tint(k, name, V, ramp(0.42 + 0.42 * up + tone, [(0, c["weeddk"]), (0.5, c["weed"]), (1, c["weedlit"])]), "head", surface="leaf")
        for g in leaves:
            L = spline(Q, n=21); i = int(g * 20); d = unit(*(L[min(i + 1, 20)] - L[i - 1])); o = unit(*np.cross(d, unit(*(L[i] - heart)))) * (1 if int(g * 100) % 2 else -1)
            B = tress([L[i], L[i] + o * 0.012 + d * 0.01, L[i] + o * 0.018 + d * 0.027], [r * 0.6, r * 0.6, 0.0008], None, 1.0, seg=6, per=3)[0]; tint(k, f"{name}leaf{int(g * 100)}", B, np.tile(srgb(c["weed"]), (len(B[0]), 1)), "head", surface="leaf")
    # azimuth, how far down it hangs (an elevation), how far it drifts sideways, how thick, its leaves
    HANG = [(8, 2, -8, 9, (0.45, 0.61, 0.78)), (-3, -10, 5, 9.5, (0.4, 0.55, 0.71, 0.84)), (-14, 4, -9, 8.5, (0.5, 0.67)), (-26, -4, 6, 9, (0.45, 0.63, 0.8)), (-38, 16, -10, 8, ()), (-52, 6, 8, 8.5, (0.6,)), (-70, 22, -8, 8, ()), (-90, 14, 9, 8.5, (0.55, 0.75)), (-110, 24, -8, 8, ()), (-128, 4, 7, 9, (0.5, 0.7)), (-146, 14, -8, 8, ()), (-160, -6, 8, 9, (0.45, 0.6, 0.8)), (-174, 2, -7, 9, (0.5, 0.66)),
            (20, 33, 10, 7.5, ()), (34, 46, -8, 7, ()), (52, 42, 9, 7.5, ()), (66, 36, -8, 8, ()), (82, 47, 10, 7, ()), (98, 40, 8, 7.5, ()), (114, 35, -9, 8, ()), (130, 44, 10, 7, ()), (146, 38, -9, 7.5, ()), (162, 32, 8, 7.5, ())]
    for i, (az, el, drift, r, lv) in enumerate(HANG):
        g = np.linspace(0, 1, 8); E_ = 74 + (el - 74) * g; wob = drift * np.sin(g * 4.4 + i) * g ** 0.6 + drift * g; r = r / 1000
        Q = [heart + ray(az, 80) * 0.2] + [over(az + w, e, r * (0.55 if f < 0.95 else 1.2)) + ray(az, e) * 0.026 * max(0, 1 - f * 2.4) for f, w, e in zip(g[1:], wob[1:], E_[1:])]; strand(f"weed{i}", Q, r * 1.15, rs.uniform(-0.14, 0.1), lv[1:2])
    # a hank that has slid off on the far side and hangs free beside its cheek
    for i, (da, l) in enumerate(((0, 0.19), (8, 0.13), (-8, 0.15))):
        p = over(166 + da, 6, 0.034); strand(f"hank{i}", [over(166 + da, 44, 0.008), over(166 + da, 24, 0.012), p, p - UPZ * l * 0.4 - X_ * 0.012, p - UPZ * l * 0.75 - X_ * 0.004, p - UPZ * l - X_ * 0.014], 0.0085, -0.05, (0.5, 0.67, 0.81))
    # the tangle itself: loops thrown over one another, and ends that curl off it
    base = lambda a, q, h=0.0: H.put(np.array((0.02 + 0.13 * q * math.cos(a), -0.04 + 0.11 * q * math.sin(a), 0.178 + 0.052 * math.sqrt(max(1 - q * q, 0)) + h)))
    for i in range(20):
        a0 = 2 * math.pi * (i * 0.618 % 1.0); da = rs.uniform(0.7, 2.6) * rs.choice([-1, 1]); q0, q1, q2 = rs.uniform(0.75, 1.05), rs.uniform(0.0, 0.7), rs.uniform(0.7, 1.08); up = rs.uniform(0.002, 0.016); w = rs.uniform(-0.25, 0.25)
        Q = [base(a0, q0, -0.01), base(a0 + da * 0.2 + w, (q0 + q1) / 2, up), base(a0 + da * 0.45, q1, up * 1.3), base(a0 + da * 0.7 - w, (q1 + q2) / 2, up), base(a0 + da, q2, -0.012)]
        strand(f"tangle{i}", Q, rs.uniform(0.0092, 0.0118), rs.uniform(-0.25, 0.12))
    for i, (az, l, cu) in enumerate(((128, 0.045, -1), (66, 0.04, 1), (-75, 0.05, 1), (-125, 0.05, -1))):
        a = math.radians(az); o = X_ * math.cos(a) + Y_ * math.sin(a); s_ = np.cross(UPZ, o) * cu; p = np.array(base(a, 0.8, 0.0))
        h = (0.008, 0.02, -0.006)[i % 3]; strand(f"stray{i}", [p - o * 0.03 - s_ * 0.05, p - s_ * 0.02 + UPZ * 0.008, p + o * l * 0.45 + UPZ * h * 0.25 + s_ * 0.006, p + o * l * 0.85 + UPZ * h * 0.6 + s_ * 0.022, p + o * l + UPZ * h + s_ * 0.04], 0.0062, 0.0)
    k.weigh = lambda P, X, bi: weighed(P, X, bi)
    def weighed(P, X, bi):
        w = X[:, bi["body"]].copy(); X = X.copy(); X[:, bi["body"]] = 0
        for b, q in HOLD(P).items(): X[:, bi[b]] += w * q
        return X
    build(k, voxel=0.007, smooth=4, band=0.012, wband=0.06)
    for p in ropes: finely(p)
    E = H.eyes(k, 489, 420, 0.152, (0.5, 0.86, 0.02), reach=0.0028)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0335, 0.0265), HALF, sleepy, c["lid"], c["ink"], rimwide=1.16, shut=1.0, line=0.17, rings=22, segs=72))
    k.export(out)


if __name__ == "__main__":
    catfish(*args())
