# Gigantamax Machamp sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/machampgmax.py -- <the export's Machamp-Gmax.glb> <out.glb>
# Machamp's own frame (machamp.py builds as it is read, so its parts are copied here and changed): the same four
# arms, the upper pair flexed with fists over the head and the lower pair out with open hands, the thick neck, the
# belt with its great round buckle. From the two pictures: the skin gone a dark grey-violet with a pale lilac band
# across the lower belly; forearms and fists turned to dark rock split by glowing orange cracks, the lower hands
# molten orange with plates of rock on their backs; black tights from the belt to the ankles, the feet pale; one tall
# fin of a crest; a dark plum muzzle, the mouth shut; yellow eyes narrowed; and the red Gigantamax cloud streaming
# out of the belt's two sides.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, sheet, srgb, inside, smoothstep, unit, boxy, eye_look, args, hull,
                       outward, polygon, max_cloud, MAX_RED)

SKIN, CREST, INK = "#575166", "#6E3E3A", "#1E1A24"
SHADOW, TIGHTS, BELT, GOLD, GOLDLINE = "#3E394A", "#22202C", "#1E1E24", "#F0C840", "#B8902A"
PALE, FEET, LIPS, MOUTH = "#C4BAD6", "#B6BACC", "#5E3440", "#1C1218"
ROCK, LAVA, STUD = "#3C3236", "#F4841E", "#D8D8DE"
H = np.array([0, -0.02, 0.875])          # the head's centre


def join(*shapes):
    V, F, off = [], [], 0
    for v, f in shapes:
        V.append(np.asarray(v)); F.extend([[i + off for i in q] for q in f]); off += len(v)
    return np.vstack(V), F


def machamp_gmax(src, out):
    k = Kit(src, coat="fur")

    # The body: Machamp's broad chest, great pecs, narrower waist and hips
    k.add("chest", ell((0, 0.0, 0.66), (0.19, 0.13, 0.16)), SKIN, "body")
    k.add("pec", ell((0.078, -0.065, 0.68), (0.095, 0.07, 0.07), rot=(0, 0, -10)), SKIN, "body", mirror=True)
    k.add("lat", ell((0.14, 0.01, 0.62), (0.07, 0.09, 0.09)), SKIN, "body", mirror=True)
    k.add("waist", ell((0, 0.0, 0.53), (0.135, 0.1, 0.1)), SKIN, "body")
    k.add("hips", ell((0, 0.01, 0.44), (0.145, 0.11, 0.08)), SKIN, "body")
    k.add("delt", ell((0.2, 0.0, 0.735), (0.09, 0.085, 0.075)), SKIN, "arm{s}", mirror=True)
    k.add("trap", ell((0.0, 0.025, 0.78), (0.15, 0.09, 0.065)), SKIN, "body")

    # The head on its thick neck, the muzzle shut
    k.add("neck", ell((0, 0.0, 0.8), (0.085, 0.08, 0.06)), SKIN, "head")
    k.add("head", ell(H, (0.105, 0.1, 0.098), deform=boxy(2.4)), SKIN, "head")
    k.add("brow", ell((0.05, -0.085, 0.91), (0.045, 0.028, 0.018), rot=(0, 0, -15)), SKIN, "head", mirror=True)
    def billf(V):
        V = boxy(2.4)(V)
        V[:, 0] *= 1 + 0.12 * V[:, 1]
        return V
    k.add("lips", ell((0, -0.1, 0.84), (0.095, 0.07, 0.058), rot=(-6, 0, 0), deform=billf), LIPS, "head",
          surface="skin")

    # The crest: one tall fin of rust-dark bone from the brow back over the crown, loose so its edges stay hard
    pts = [(0.0, -0.1, 0.9), (0.0, -0.075, 0.975), (0.0, -0.025, 1.035), (0.0, 0.045, 1.02), (0.0, 0.1, 0.94)]
    k.add("crest", outward(blade(pts, [0.03, 0.042, 0.046, 0.04, 0.026], (1, 0, 0), 0.6)), CREST, "head", fuse=False,
          surface="shell")

    # The upper arms: out from the shoulders, the forearms up, fists over the head
    SH = np.array([0.2, 0.0, 0.74]); EL = np.array([0.37, 0.02, 0.79]); WR = np.array([0.38, -0.01, 0.95])
    k.add("upper", tube([SH, (SH + EL) / 2 + [0, 0, 0.012], EL], [0.068, 0.074, 0.064]), SKIN, "arm{s}", mirror=True)
    k.add("biceps", ell((0.3, -0.03, 0.8), (0.066, 0.052, 0.06), rot=(0, 10, 0)), SKIN, "arm{s}", mirror=True)
    k.add("fore", tube([EL, EL + (WR - EL) * 0.4 + [0.014, 0, 0], WR], [0.068, 0.08, 0.064]), ROCK, "arm{s}",
          mirror=True, surface="shell")
    FC = np.array([0.37, -0.02, 1.0])
    k.add("fist", ell(FC, (0.078, 0.072, 0.07), deform=boxy(2.6)), ROCK, "arm{s}", mirror=True, surface="shell")
    for i, x in enumerate((0.33, 0.365, 0.4)):
        k.add(f"knuckle{i}", ell((x, -0.082, 1.025), (0.019, 0.022, 0.032)), ROCK, "arm{s}", mirror=True,
              surface="shell")
    k.add("thumb", ell((0.33, -0.077, 0.975), (0.03, 0.024, 0.022)), ROCK, "arm{s}", mirror=True, surface="shell")

    # The lower arms: out from under the upper pair, elbows down, molten open hands held out
    LS = np.array([0.18, -0.02, 0.6]); LE = np.array([0.33, -0.03, 0.52]); LW = np.array([0.44, -0.07, 0.45])
    k.add("lowupper", tube([LS, (LS + LE) / 2 + [0, 0, -0.01], LE], [0.062, 0.066, 0.058]), SKIN, "lowArm{s}",
          mirror=True)
    k.add("lowfore", tube([LE, LE + (LW - LE) * 0.45 + [0, 0, 0.01], LW], [0.06, 0.068, 0.054]), ROCK, "lowArm{s}",
          mirror=True, surface="shell")
    # The great molten hands: each as wide as the chest is deep, the palm turned to the front camera, four thick
    # fingers spread and curling down and forward, the thumb in front, plates of rock on the back
    HC = np.array([0.47, -0.13, 0.415])
    hn = unit(0.45, -0.85, 0.1); ha = unit(0.85, 0.45, 0.0); hu = np.cross(hn, ha)
    Mh = np.stack([ha, hn, hu], axis=1)
    pv, pf = ell((0, 0, 0), (0.1, 0.055, 0.085), deform=boxy(2.4))
    hand = [outward((pv @ Mh.T + HC, pf))]
    for j, t in enumerate((-1.0, -0.33, 0.33, 1.0)):
        b0 = HC + ha * t * 0.068 - hu * 0.05
        kn = b0 + ha * t * 0.03 - hu * 0.05 + hn * 0.03
        tip = kn + ha * t * 0.02 - hu * 0.03 + hn * 0.05
        hand.append(outward(tube([b0, kn, tip], [0.036, 0.032, 0.026], seg=14, per=5)))
    tb = HC - ha * 0.085 + hu * 0.005
    hand.append(outward(tube([tb, tb - ha * 0.04 + hn * 0.035 - hu * 0.02, tb - ha * 0.055 + hn * 0.075 - hu * 0.05],
                             [0.036, 0.032, 0.026], seg=14, per=5)))
    k.add("lowhand", join(*hand), LAVA, "lowArm{s}", fuse=False, mirror=True, glow=LAVA, surface="shell")
    for i, (da, du, dn, s) in enumerate([(-0.035, 0.075, -0.01, 1.0), (0.045, 0.065, -0.02, 0.85), (0.08, 0.0, -0.045, 0.75)]):
        c = HC + ha * da + hu * du + hn * dn
        pts = [c + Mh @ (np.array(p) * s * 2.2) for p in [(-0.03, 0, 0.022), (0.02, 0.0, 0.03), (0.034, 0.004, -0.012),
                                                       (0.0, 0.008, -0.034), (-0.028, 0.006, -0.012), (0.0, 0.016, 0.0),
                                                       (0.004, -0.012, 0.004)]]
        k.add(f"handrock{i}", hull(pts), ROCK, "lowArm{s}", fuse=False, mirror=True, surface="shell")

    # The legs: Machamp's wide stance, black tights to the ankles, the feet pale
    HP = np.array([0.11, 0.0, 0.42]); KN = np.array([0.235, -0.04, 0.225]); AN = np.array([0.215, 0.0, 0.07])
    k.add("thigh", tube([HP, (HP + KN) / 2 + [0.012, 0, 0], KN], [0.088, 0.09, 0.066]), TIGHTS, "leg{s}", mirror=True,
          surface="cloth")
    k.add("shin", tube([KN, (KN + AN) / 2 + [0, 0.015, 0], AN], [0.066, 0.066, 0.05]), TIGHTS, "leg{s}", mirror=True,
          surface="cloth")
    k.add("foot", ell((0.22, -0.04, 0.035), (0.072, 0.115, 0.036)), FEET, "leg{s}", mirror=True)
    for i, (x, y) in enumerate([(0.19, -0.14), (0.223, -0.15), (0.255, -0.135)]):
        k.add(f"toe{i}", ell((x, y, 0.028), (0.021, 0.025, 0.025)), FEET, "leg{s}", mirror=True)

    # The belt: a loose black band, pale studs along it and the great gold buckle
    def belt_at(u, v):
        a = 2 * math.pi * u
        return np.stack([np.cos(a) * 0.147, np.sin(a) * 0.117 + 0.005, 0.483 + (v - 0.5) * 0.045 + 0 * u], -1)
    k.add("belt", sheet(belt_at, 97, 3, 0.012), BELT, "body", fuse=False, surface="leather")
    for i in range(14):
        a = 2 * math.pi * i / 14 + math.pi / 2 + math.pi / 14
        if abs(math.sin(a) + 1) < 0.25:
            continue
        p = (math.cos(a) * 0.155, math.sin(a) * 0.125 + 0.005, 0.483)
        k.add(f"stud{i}", ell(p, (0.011, 0.011, 0.011)), STUD, "body", fuse=False, surface="metal")
    k.add("buckle", ell((0, -0.115, 0.485), (0.05, 0.016, 0.042), deform=boxy(2.0)), GOLD, "body", surface="metal")

    # The tights: black from the belt down over hips and legs to the ankle
    k.paint(lambda P: inside(P[:, 2] - 0.485, 0.004) * inside(np.abs(P[:, 0]) - 0.32, 0.004)
            * smoothstep(0.07, 0.1, P[:, 2]), TIGHTS, on=["hips", "waist", "thigh", "shin"])
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.052, 0.0025) * inside(np.abs(P[:, 2] - 0.485) - 0.044, 0.0025)
            * smoothstep(-0.108, -0.118, P[:, 1]), GOLD, on=["buckle"])
    # The pale lilac band of the lower belly, front and sides, under a wavy top edge
    def belly(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        top = 0.585 - 0.03 * (np.abs(x) / 0.14) ** 2 + 0.006 * np.sin(x * 60)
        return inside(z - top, 0.004) * inside(0.508 - z, 0.003) * inside(y - 0.07, 0.02)
    k.paint(belly, PALE, on=["waist", "chest", "lat", "hips"])

    # Muscle lines down the chest, under the pecs and across the abs, darker than the skin
    def lines(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        front = smoothstep(-0.05, -0.09, y)
        mid = inside(np.abs(x) - 0.005, 0.003) * inside(np.abs(z - 0.64) - 0.06, 0.004)
        under = inside(np.abs(z - (0.615 + 0.25 * (np.abs(x) - 0.08) ** 2 * 10)) - 0.004, 0.003) \
            * inside(np.abs(x) - 0.15, 0.004) * smoothstep(0.01, 0.02, np.abs(x))
        return np.clip(np.maximum(mid, under), 0, 1) * front * 0.8
    k.paint(lines, SHADOW, on=["chest", "pec", "waist"])

    # The rock's cracks: the edges of cells round fixed seeds, glowing orange, over the forearms, fists and the
    # upper arms' outer halves
    rs = np.random.RandomState(68)
    seeds = np.vstack([rs.uniform((0.24, -0.15, 0.68), (0.5, 0.12, 1.1), (70, 3)),
                       rs.uniform((0.25, -0.17, 0.38), (0.5, 0.06, 0.6), (35, 3))])
    def cracks(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0])
        d = np.sqrt(((Q[:, None, :] - seeds[None]) ** 2).sum(2))
        d.sort(axis=1)
        edge = inside((d[:, 1] - d[:, 0]) - 0.005, 0.0025)
        reach = smoothstep(0.27, 0.31, Q[:, 0]) * np.maximum(smoothstep(0.66, 0.7, Q[:, 2]),
                                                              smoothstep(0.35, 0.37, Q[:, 0]))
        return edge * reach
    k.paint(lambda P: smoothstep(0.27, 0.31, np.abs(P[:, 0])) * smoothstep(0.7, 0.74, P[:, 2]), ROCK,
            on=["upper", "biceps"])
    k.paint(cracks, LAVA, on=["fore", "fist", "knuckle", "thumb", "upper", "biceps", "lowfore"])

    # The buckle's face: gold rings and a pale crescent in the middle
    CG, CL = srgb(GOLD), srgb(GOLDLINE)
    def buckle(u, v):
        r = np.sqrt(u * u + v * v)
        c = np.tile(CG, (len(u), 1))
        c[np.abs(r - 0.85) < 0.06] = CL
        c[r < 0.62] = srgb("#3A3020")
        moon = (r < 0.5) & (((u - 0.18) ** 2 + (v - 0.05) ** 2) > 0.16)
        c[moon] = CG
        return c
    k.decal((0, -0.131, 0.485), (0, -1, 0), (0.036, 0.036), buckle, eps=0.003, rings=18, segs=60)

    # The shut mouth: one dark line across the muzzle, its ends turned down
    MO = polygon([(-1, -0.25), (-0.6, 0.15), (0, 0.35), (0.6, 0.15), (1, -0.25), (0.6, -0.4), (0, -0.25),
                  (-0.6, -0.4)])
    k.decal((0, -0.168, 0.83), unit(0, -1, -0.05), (0.062, 0.02), srgb(MOUTH), eps=0.004, outline=MO, rings=10,
            segs=80)

    # The clouds: two wisps streaming out of the belt's sides and curling back up, under the lower arms
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        pts = np.array([(0.25, -0.05, 0.44), (0.3, -0.08, 0.395), (0.345, -0.07, 0.36), (0.385, -0.035, 0.345),
                        (0.4, 0.01, 0.365), (0.39, 0.05, 0.405)]) * m
        k.add(f"cloud{'R' if s > 0 else 'L'}", max_cloud(pts, 0.048), MAX_RED, "body", fuse=False, glow=MAX_RED)

    # The eyes: Machamp's shape, yellow, narrowed under the brow's slanting line
    CS = srgb(SKIN)
    IRIS, RIM, DARK, WHITE = srgb("#F8D838"), srgb("#C89418"), srgb("#2A1A10"), np.array([1.0, 1.0, 0.9])
    def eye(u, v):
        r = (u / 0.95) ** 2 + (v / 0.8) ** 2
        c = np.tile(CS, (len(u), 1))
        c[r < 1] = srgb(INK)
        c[r < 0.78] = RIM
        c[r < 0.58] = IRIS
        c[((u + 0.12) / 0.17) ** 2 + ((v + 0.02) / 0.22) ** 2 < 1] = DARK
        c[((u + 0.24) / 0.1) ** 2 + ((v - 0.2) / 0.1) ** 2 < 1] = WHITE
        brow = 0.4 + 0.32 * u
        c[(v > brow) & (r < 1.3)] = CS
        c[(np.abs(v - brow) < 0.13) & (r < 1.15)] = srgb(INK)
        return c
    de = unit(0.55, -0.82, 0.12)
    E = np.array([0.052, -0.09, 0.888])
    def eyes(state):
        k.decal(E, de, (0.034, 0.03), eye_look(state, eye, CS, srgb(INK)), eps=0.007, rings=20, segs=56, mirror=True)

    k.build(voxel=0.0075)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    src, out = args()
    machamp_gmax(src, out)
