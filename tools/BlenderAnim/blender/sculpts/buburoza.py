# Buburoza (Carpathia No. 10018), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/buburoza.py -- <the export's Buburoza.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10018-Buburoza.jpg) and its brief (CP-dex-1, "18. Buburoza: the
# lucky ladybird"): a ladybird in the air, her red wing cases thrown open like the petals of a wild rose, lips curled, with
# pale gold spots; a great round dark head with long-lashed eyes, white cheeks and a small smile; two feelers ending in
# curls; a ringed dark body leaning back; pink veined wings spread under the cases; slim arms holding a bouquet of wild
# flowers and short legs that hang.
#
# Laid out on its picture by chirpet.py's Page; the picture's wings are drawn in a little, or the game's cell would cut
# them. buburozatale.py builds the Tale Form on the same through sibling("buburoza"): buburoza(src, out, look, own), where
# look is this one's LOOK with other colours, and own(k, g, F) lays its own pieces; bloom() is a flower of the bouquet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

ch = sibling("chirpet")
Page, Frame, mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.Page, ch.Frame, ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

LOOK = dict(red="#D9523A", redd="#A8372B", redl="#EE7A5E", under="#B23C2E", gold="#EBD189", goldd="#C9A858", spotglow=None, pink="#F8C4DA", vein="#C9698F", rim="#B65C82", head="#57535C", headd="#3D3942", body="#5E5956", bodyd="#2F2A29", limb="#403C45", limbd="#2B272F",
            cheek="#FBF4EA", white="#FBF6EE", iris="#2C2225", irisl="#6A5A56", lash="#171216", ink="#EADFD6", stem="#5F9A4B", leaf="#74AE58", leafd="#4E8A44")
FLOWERS = {"yellow": ("#FFD038", "#E8912C"), "pink": ("#F58FA0", "#FFE08A"), "white": ("#FFFDF6", "#F6C33C")}


def bloom(k, name, c, n, r, colour, bone, petals=5, up=(0, 0, 1), glow=None, fine=10, h=(0.0, 0.16, 0.34, 0.52, 0.7, 0.86, 1.0)):
    """A flower of the bouquet, open toward n: its petals one cupped disc whose rim is cut between them, its heart a button."""
    petal, heart = FLOWERS[colour]; n = unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); m = petals * fine; q = len(h); a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    cut = 0.52 + 0.48 * np.abs(np.cos(petals * a / 2)) ** 0.62; V, C = [], []
    for face in (1, -1):
        for i, t in enumerate(h):
            R = r * t * (cut if t > 0.45 else 1 - (1 - cut) * t); z = r * (0.10 * face * math.sqrt(max(0, 1 - t ** 4)) + 0.26 * t * t * np.abs(np.cos(petals * a / 2)) - 0.1); V.append(c + (R * np.cos(a))[:, None] * x + (R * np.sin(a))[:, None] * y + (z * np.ones(m))[:, None] * n)
            s = tone(petal, m); C.append(np.clip(s * (0.62 + 0.38 * np.clip(np.abs(np.cos(petals * a / 2)) * 1.7, 0, 1) * min(1, 0.55 + t))[:, None], 0, 1))
    o = m * q; F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(q - 1) for j in range(m)]; F = F + [[t + o for t in f[::-1]] for f in F] + [[(q - 1) * m + j, (q - 1) * m + (j + 1) % m, o + (q - 1) * m + (j + 1) % m, o + (q - 1) * m + j] for j in range(m)]
    kw = {"glow": glow} if glow else {}; tint(k, name, outward((np.vstack(V), F)), np.vstack(C), bone, surface="leaf", **kw); k.add(name + "heart", ell(c + n * r * 0.1, (r * 0.27, r * 0.27, r * 0.27), sub=2 if fine > 8 else 1), heart, bone, fuse=False, surface="leaf", **kw)


# ==== the wing cases, petal by petal ==========================================================================================
def case(C, spots, lit=(0, 0), seam=None):
    def f(x, y, edge):
        c = tone(C["red"], len(x)); c = mix(c, C["redl"], 0.55 * inside(np.hypot((x - lit[0]) / 62, (y - lit[1]) / 34) - 1, 0.6)); c = mix(c, C["redd"], 0.85 * smoothstep(17, 5, edge))
        for a, b, w, h in spots:
            e = np.hypot((x - a) / w, (y - b) / h) - 1; c = mix(c, C["goldd"], inside(e - 0.1, 0.1)); c = mix(c, C["gold"], inside(e, 0.08))
        return c if seam is None else mix(c, C["redd"], 0.9 * inside(line_far(np.stack([x, y], 1), curve(seam)) - 3.4, 1.8))
    return f


PETALS = (("lowR", "wingR", [(496, 548), (520, 500), (590, 460), (670, 440), (730, 446), (760, 440), (778, 412), (790, 400), (791, 440), (778, 496), (746, 556), (700, 596), (624, 612), (548, 600)], ((500, 560), (788, 410)), (52, 0.06), (26, 14, 70), (), (0, 0)),
          ("mainR", "wingR", [(478, 392), (520, 332), (586, 298), (660, 288), (716, 298), (752, 352), (756, 420), (726, 490), (664, 545), (592, 570), (528, 556), (490, 500)], ((506, 540), (728, 312)), (12, 0.06), (54, 18, 100), ((543, 368, 19, 19), (652, 350, 25, 24), (613, 462, 27, 28), (704, 428, 13, 14), (606, 302, 15, 9)), (580, 330)),
          ("lipR", "wingR", [(706, 294), (720, 284), (744, 300), (774, 346), (776, 400), (754, 458), (716, 506), (716, 480), (738, 430), (742, 372), (726, 324)], ((712, 292), (720, 500)), (6, 0.04), (26, 14, 18), (), (0, 0)),
          ("lowL", "wingL", [(456, 420), (464, 340), (484, 306), (514, 298), (536, 304), (546, 350), (536, 420), (500, 450)], ((490, 440), (512, 299)), (96, 0.0), (16, 16, 40), (), (0, 0)),
          ("mainL", "wingL", [(300, 560), (262, 500), (258, 430), (284, 368), (330, 314), (392, 276), (454, 258), (506, 262), (482, 296), (474, 352), (470, 420), (440, 520)], ((330, 560), (486, 268)), (84, -0.05), (40, 26, 90), ((390, 341, 22, 22), (287, 416, 14, 19), (352, 296, 20, 11)), (330, 356)),
          ("lipL", "wingL", [(264, 344), (290, 372), (284, 420), (282, 470), (300, 526), (330, 580), (280, 566), (246, 520), (230, 460), (236, 400), (248, 360)], ((264, 348), (318, 580)), (76, 0.0), (24, 16, 24), (), (0, 0)))
SPOT = {"lowR": ((716, 552, 18, 16),)}
WINGS = (("R1", "wingR", [(530, 586), (600, 572), (660, 554), (716, 542), (762, 545), (784, 568), (779, 600), (750, 632), (700, 650), (640, 646), (584, 622)], ((536, 594), (784, 586)), (34, -0.10), ([(556, 594), (660, 588), (790, 580)], [(600, 600), (680, 616), (744, 630)], [(640, 588), (700, 560), (752, 552)])),
         ("R2", "wingR", [(544, 594), (610, 614), (680, 654), (724, 704), (722, 736), (686, 742), (640, 720), (594, 672)], ((556, 602), (716, 736)), (44, -0.04), ([(560, 604), (640, 660), (706, 726)], [(610, 640), (640, 690), (660, 718)])),
         ("L1", "wingL", [(420, 600), (350, 572), (290, 540), (250, 524), (226, 526), (220, 546), (234, 580), (264, 610), (320, 632), (400, 630)], ((420, 614), (222, 534)), (66, 0.16), ([(400, 612), (310, 578), (222, 540)], [(320, 600), (268, 590)])),
         ("L2", "wingL", [(440, 640), (390, 650), (342, 676), (308, 706), (300, 732), (318, 746), (354, 740), (400, 706), (440, 670)], ((440, 654), (306, 738)), (66, 0.2), ([(424, 662), (366, 698), (310, 734)],)))
SLEEK = [(-1.0, -0.2), (-0.92, 0.36), (-0.62, 0.78), (-0.1, 1.0), (0.42, 0.95), (0.8, 0.72), (1.5, 0.98), (1.16, 0.3), (1.02, -0.2), (0.8, -0.7), (0.3, -0.98), (-0.3, -0.98), (-0.78, -0.68)]


def gaze(C):
    """Her eye: a white almond, a great dark iris toward its outer side, light at its foot, a lash above that runs past the corner."""
    def f(u, v):
        c = tone(C["white"], len(u)); a, b = u - 0.16, v - 0.06; r = np.hypot(a / 0.74, b / 0.84); c = mix(c, C["iris"], inside(r - 1, 0.05)); c = mix(c, C["irisl"], inside(r - 0.86, 0.06) * smoothstep(-0.1, -0.5, b))
        c[(v > 0.8 - 0.34 * u * u) | (u > 1.04)] = srgb(C["lash"]); c[np.hypot(a + 0.2, b - 0.32) < 0.25] = srgb("#FFFFFF"); c[np.hypot(a - 0.26, b + 0.42) < 0.12] = srgb("#FFFFFF"); return c
    return f


def bouquet(k, g, C, own=None):
    share = lambda P: {"armR": np.full(len(P), 0.25), "body": np.full(len(P), 0.75)}; hand = (398, 692)
    for i, (x, y) in enumerate(((452, 748), (436, 758), (420, 756), (466, 736))):                        # the stems under the hand
        g.rod(f"stalk{i}", [(392 - i * 4, 684, -152, 4.6), (hand[0] + (x - hand[0]) * 0.5, 692 + (y - 692) * 0.5, -152 - i, 4.4), (x, y, -150 - i, 3.6)], C["stem"], "body", seg=6, per=3, share=share, surface="leaf")
    for i, (x, y) in enumerate(((338, 606), (302, 654), (392, 632), (262, 618), (354, 668))):
        g.rod(f"stem{i}", [(394, 688, -150, 4.6), ((394 + x) / 2 + 4, (688 + y) / 2 - 2, -158, 4.4), (x, y, -160, 4.0)], C["stem"], "body", seg=6, per=3, share=share, surface="leaf")
    for i, (a, b, w, n) in enumerate((((316, 622), (272, 548), 13, 4), ((300, 660), (244, 665), 13, 4), ((330, 684), (270, 722), 12, 4), ((398, 672), (430, 628), 12, 1), ((372, 690), (328, 706), 12, 1))):       # sprigs and leaves
        O = ch.feather(a, b, w, n, thin=0.42) if n > 1 else [a, tuple(np.array(a) * 0.65 + np.array(b) * 0.35 + (w, w * 0.8)), b, tuple(np.array(a) * 0.65 + np.array(b) * 0.35 - (w, w * 0.8))]
        g.vane(f"sprig{i}", O, (a, b), lambda x, y, i=i: -150 + 0 * x - (6 if i > 2 else 0), lambda x, y, e: mix(tone(C["leaf"], len(x)), C["leafd"], inside(e - 2.4, 1.6)), "body", nu=34, nv=9, thick=5, fit=n == 1, share=share, surface="leaf")
    way = lambda a, b: -B_ + R_ * a + np.array((0, 0, b))
    for i, (x, y, d, r, c, n, w) in enumerate(((336, 602, -176, 33, "yellow", 6, (-0.1, 0.1)), (300, 656, -174, 30, "pink", 5, (-0.3, -0.2)), (396, 632, -172, 26, "white", 6, (0.25, 0.1)), (260, 610, -160, 24, "yellow", 5, (-0.45, 0.25)), (350, 668, -178, 22, "pink", 5, (0.05, -0.35)))):
        bloom(k, f"flower{i}", g.at(x, y, d), way(*w), r * g.U, c, "body", petals=n, up=unit(0.3, 0.1 * i, 1))
        for p in k.parts[-2:]:
            p["share"] = share; p.setdefault("tint", None)


def buburoza(src, out, look=LOOK, own=None):
    C = look; k = Kit(src, coat="shell"); U = 0.00113; g = Page(k, U, 450, 890); F = Frame(k, g.at(420, 492, -38), 119 * U, yaw=14, pitch=0)
    F.add("head", ell((0, 0, 0.02), (1.0, 0.93, 0.94), sub=5), C["head"]); F.add("jowl", ell((0, -0.06, -0.24), (0.94, 0.86, 0.7)), C["head"])
    g.barrel("body", [(464, 580, -2, 74, 78, 78), (478, 622, 2, 92, 96, 96), (492, 664, 6, 98, 101, 101), (500, 706, 10, 82, 86, 86), (503, 738, 12, 46, 50, 50)], C["body"], "body", ref=tuple(R_))
    # ---- the face
    for s in (1, -1):
        F.patch((0.76 * s, -0.62, -0.4), (0.76 * s, -0.64, -0.34), (0.225, 0.235), C["cheek"], eps=0.0034, rings=8, segs=40)
    F.patch((0.0, -0.95, -0.42), (0, -1, -0.2), (0.25, 0.12), lambda u, v: np.where(((np.abs(v - (1.1 * u * u - 0.5)) < 0.27) & (np.abs(u) < 0.94))[:, None], srgb(C["lash"]), srgb(C["head"])), eps=0.0032, rings=12, segs=52)
    # ---- the feelers, ending in a curl and a finer one
    fe = lambda j, P: tone(C["limb"], len(P))
    g.rod("feelerR", [(449, 402, -70, 9), (449, 356, -74, 8.6), (438, 312, -76, 8.4), (422, 288, -78, 8.8), (404, 276, -80, 9.6), (389, 279, -82, 10.5), (384, 294, -84, 11), (394, 303, -86, 9.5)], fe, "head", seg=11, per=5, soft=2)
    g.rod("feelerL", [(360, 402, -64, 9), (340, 358, -62, 8.6), (314, 322, -60, 8.4), (292, 304, -60, 8.8), (272, 298, -60, 9.6), (258, 304, -61, 10.5), (254, 318, -62, 11), (264, 327, -64, 9.5)], fe, "head", seg=11, per=5, soft=2)
    # ---- the wing cases and the wings
    for tag, bone, O, ax, (d0, sl), puff, spots, lit in PETALS:
        spots = SPOT.get(tag, () if tag == "lowR" else spots); at = np.array(ax[0], float); big = tag.startswith("main"); C2 = dict(C, red=C["under"]) if tag.startswith(("low", "lip")) else C
        g.vane(f"case{tag}", O, ax, lambda x, y, at=at, d0=d0, sl=sl: d0 + sl * np.hypot(x - at[0], y - at[1]), case(C2, spots, lit), bone, nu=(56 if C["spotglow"] else 74) if big else 34, nv=(40 if C["spotglow"] else 54) if big else 22, thick=7, puff=puff, surface="shell", share=lambda P, bone=bone: {bone: np.full(len(P), 0.4), "body": np.full(len(P), 0.6)})
        if C["spotglow"]:
            for i, (x, y, w, h) in enumerate(spots):                                   # a lit spot is a piece of its own, before and behind
                e = min(np.hypot(x - a, y - b) for a, b in spline([(a, b, 0) for a, b in O + [O[0]]], n=121)[:, :2]); z = math.sqrt(1 - (1 - min(1, e / puff[2])) ** 2); q = d0 + sl * math.hypot(x - at[0], y - at[1])
                for s_, p in ((-1, puff[0]), (1, puff[1])) if e > 14 else ():
                    k.add(f"spot{tag}{i}{s_}", ell(g.at(x, y, q + s_ * (p * z - 2)), (w * U, 8 * U, h * U), rot=(0, 0, 31.5), sub=2), C["gold"], "body", fuse=False, glow=C["spotglow"]); k.parts[-1].update(tint=None, share=lambda P, bone=bone: {bone: np.full(len(P), 0.4), "body": np.full(len(P), 0.6)})
    for tag, bone, O, ax, (d0, sl), vs in WINGS:
        at = np.array(ax[0], float); g.vane(f"wing{tag}", O, ax, lambda x, y, at=at, d0=d0, sl=sl: d0 + sl * np.hypot(x - at[0], y - at[1]), ch.veins(C["pink"], C["vein"], vs, wide=4.6, rim=4.4, soft=2.4), bone, nu=54, nv=28, thick=4, share=lambda P, bone=bone: {bone: np.full(len(P), 0.55), "body": np.full(len(P), 0.45)})
    # ---- slim limbs: the first pair round the bouquet, the second at the belly, the legs hanging
    li = lambda j, P: mix(tone(C["limb"], len(P)), C["limbd"], 0.6 * smoothstep(-0.2, 0.9, j - 1.6) * 0.5)
    half = lambda b: (lambda P: {b: np.full(len(P), 0.25), "body": np.full(len(P), 0.75)})
    g.rod("armR", [(500, 618, -84, 13), (490, 650, -112, 15), (462, 676, -138, 14.5), (424, 690, -154, 13.5), (400, 692, -160, 13)], li, "body", seg=11, share=half("armR"))
    g.rod("armL", [(396, 612, -58, 13), (376, 640, -96, 14.5), (366, 668, -132, 14), (380, 690, -150, 14), (392, 694, -156, 13)], li, "body", seg=11, share=half("armL"))
    g.rod("midR", [(540, 652, -78, 12), (536, 676, -98, 13.5), (522, 702, -112, 13), (498, 722, -118, 12)], li, "body", seg=11); g.rod("midL", [(398, 700, -30, 12), (386, 724, -40, 13), (380, 748, -46, 12), (388, 762, -48, 11)], li, "body", seg=11)
    g.rod("legR", [(556, 706, -44, 13), (566, 738, -58, 14.5), (576, 766, -62, 13.5), (584, 790, -64, 14), (580, 812, -72, 12.5)], li, "legR", seg=11); g.rod("legL", [(446, 736, -28, 13), (462, 762, -40, 14), (482, 780, -46, 13.5), (488, 798, -48, 14), (484, 818, -56, 12.5)], li, "legL", seg=11)
    bouquet(k, g, C)
    if own:
        own(k, g, F)

    def skin(P, C0):
        x, y, d = g.on(P); q = F.back(P); c = np.array(C0); hd = inside(np.linalg.norm(q * (1, 1.05, 1.04), axis=1) - 1.04, 0.02); u = y - 0.34 * (x - 480) - 0.18 * d; c = mix(c, C["bodyd"], (1 - hd) * inside(np.min([np.abs(u - s) for s in (622, 655, 688, 718)], 0) - 2.6, 1.8)); c = mix(c, C["bodyd"], (1 - hd) * 0.5 * smoothstep(0.4, 1.0, (x - 492) / 98))
        c = mix(c, C["headd"], hd * 0.7 * smoothstep(-0.45, -0.9, q[:, 2])); return mix(c, "#8D8894", hd * 0.85 * np.maximum(inside(np.hypot((q[:, 0] + 0.12) / 0.24, (q[:, 1] + 0.4) / 0.15) - 1, 0.15) * (q[:, 2] > 0.3), inside(np.hypot((q[:, 0] + 0.46) / 0.1, (q[:, 1] + 0.5) / 0.1) - 1, 0.2) * (q[:, 2] > 0.3)))
    build(k, skin, voxel=6.2 * U, smooth=3, band=0.004, wband=0.025)
    ch.eyes(k, F, (0.52, -0.84, 0.03), (0.52, -0.86, 0.02), (0.275, 0.3), SLEEK, gaze(C), C["head"], C["ink"], lift=0.0036, line=0.13, shut=1.0); k.export(out)


if __name__ == "__main__":
    buburoza(*args())
