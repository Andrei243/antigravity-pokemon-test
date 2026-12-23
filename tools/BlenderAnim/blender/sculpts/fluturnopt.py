# Fluturnopt (Carpathia No. 10050), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fluturnopt.py -- <the export's Fluturnopt.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10050-Fluturnopt.jpg) and its brief (CP-dex-1b, "50. Fluturnopt: the
# lantern moth"): a night moth in the air at a slant. A round grey face with wide pale eyes and a dark blunt snout, sunk in a
# great ruff of fur; a long soft belly in furred rolls, trailing down behind; two broad combs of feelers, gold on dark; four
# great dusk-violet wings with owls' eyes in gold, slate and cream; short furred arms and legs with dark claws, and in the
# first hand a real storm lantern, lit.
#
# Laid out on its picture by chirpet.py's Page. fluturapol.py takes tuft, fringe, limb and crisp from here through
# sibling("fluturnopt").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, lathe, loop, srgb, inside, smoothstep, unit, spline, outward, sibling, args

ch = sibling("chirpet")
Page, Frame, mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.Page, ch.Frame, ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

FACE, RUFF, RUFFL, FUR, FURL, FURD, SNOUT, CLAW = "#807A70", "#98908A", "#A9A198", "#8D857B", "#9F978C", "#675E62", "#3F3E3C", "#33302F"
WING, WINGD, VEIN, GOLD, SLATE, CREAM, INK = "#86739A", "#67517A", "#5B4869", "#E2BE62", "#3E4146", "#E9E2CE", "#1E1A1C"
COMB, COMBD, IRON, IRONL, LAMP, LAMPL, LAMPD = "#E6CB84", "#544F55", "#5F5148", "#8B7864", "#FFD978", "#FFF6CF", "#E8A848"
SLOPE = 0.55


# ==== what a furred moth or butterfly is made of ================================================================================
def tuft(g, name, x, y, d, a, L, w, colour, bone):
    """A point of fur one with the skin: its root at the picture's x, y, its way a degrees up from the picture's right."""
    a = math.radians(a); u, v = math.cos(a), -math.sin(a)
    g.rod(name, [(x - u * L * 0.35, y - v * L * 0.35, d, w), (x + u * L * 0.25, y + v * L * 0.25, d, w * 0.85), (x + u * L * 0.7, y + v * L * 0.7 + 1, d, w * 0.45), (x + u * L, y + v * L + 3, d, w * 0.12)], colour, bone, seg=8, per=3, fuse=True)


def fringe(g, name, line, d, n, lean, L, w, colour, bone, closed=False, wild=0.25, seed=3):
    """Tufts along a line of the picture that runs clockwise round a body as the picture shows it: each points out of the body, leaned by lean degrees
    toward the line's own way."""
    rs = np.random.RandomState(seed); P = curve(line, 101); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for i in range(n):
        j = int(100 * (i + 0.5) / n); x, y = P[j]; t = T[j]; out_ = np.array((t[1], -t[0])); a = math.radians(lean); v = out_ * math.cos(a) + t * math.sin(a); s = 1 + rs.uniform(-wild, wild)
        tuft(g, f"{name}{i}", x - out_[0] * w * 0.5, y - out_[1] * w * 0.5, d(x, y) if callable(d) else d, math.degrees(math.atan2(-v[1], v[0])), L * s, w, colour, bone)


def comb(g, name, line, half, teeth, d, bone, colours, thick=8, share=None):
    """A feathered feeler along a line of the picture: a gold rib, and down both sides broad barbs that lean to its tip, each gold
    over dark. half: how wide, at even places along it."""
    P = curve(line, 121); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); s = np.linspace(0, 1, 121); W = lambda t: np.interp(t, np.linspace(0, 1, len(half)), half)
    at = lambda t, h: np.array([np.interp(t, s, P[:, j]) + h * np.interp(t, s, N[:, j]) for j in (0, 1)]).T
    q = [(0.0, 0.16), (0.1, 0.16)]
    for i in range(teeth):
        a, b = (0.12 + 0.86 * e / teeth for e in (i, i + 1)); q += [(a + 0.004, 0.62), (b - 0.006, 1.0)]
    side = lambda m: [tuple(at(t, m * h * W(t))) for t, h in q]; O = side(1) + [tuple(P[-1] + T[-1] * 6)] + side(-1)[::-1]
    gold, dark = colours
    def colour(x, y, edge):
        Q = np.stack([x, y], 1); D = ((Q[:, None] - P[None]) ** 2).sum(2); j = D.argmin(1); h = np.sqrt(D.min(1)); t = s[j] - 0.055 * h / np.maximum(W(s[j]), 1e-6); f = ((t - 0.06) / 0.86 * teeth) % 1
        c = mix(tone(dark, len(x)), gold, inside(np.abs(f - 0.5) - 0.27, 0.1) * smoothstep(0.1, 0.14, s[j])); return mix(c, gold, inside(h - 4.6, 1.4))
    return g.vane(name, O, (tuple(P[0]), tuple(P[-1])), (lambda x, y: d + 0 * x) if not callable(d) else d, colour, bone, nu=teeth * 9 + 24, nv=15, thick=thick, fit=False, share=share, surface="hair")


def limb(g, name, P, colour, bone, claw, claws=3, tip=(0, 1), size=1.0, share=None):
    """A short furred leg through joints (px, py, d, half its thickness), its colour a ramp, with dark hooked claws at its end that point along tip."""
    g.rod(name, P, colour, bone, seg=12, per=5, soft=2, share=share, surface="fur"); x, y, d, r = P[-1]; u = np.array(tip, float); u /= np.linalg.norm(u); n = np.array((-u[1], u[0]))
    for i in range(claws):
        o = (i - (claws - 1) / 2) * 9.5 * size; b = np.array((x, y)) + n * o + u * r * 0.25; e = b + u * 19 * size - n * 5 * size; g.rod(f"{name}claw{i}", [(*b, d - 5, 6.5 * size), (*(b + u * 11 * size + n * 1.5), d - 7, 5.4 * size), (*e, d - 5, 1.6)], claw, bone, seg=7, per=3, share=share)


def eyespot(c, x, y, at, half, turn, colours, heart=True):
    """An owl's eye on a wing: an almond of slate about gold about a dark pupil with a pale heart in it."""
    slate, gold, cream = colours; a = math.radians(turn); u = ((x - at[0]) * math.cos(a) + (y - at[1]) * math.sin(a)) / half[0]; v = (-(x - at[0]) * math.sin(a) + (y - at[1]) * math.cos(a)) / half[1]
    r = np.maximum(np.hypot(u, v), 1e-6); al = (np.abs(u) ** 1.25 + np.abs(v) ** 1.9) ** (1 / 1.5); s = 3.2 / min(half)
    c = mix(c, slate, inside(al - 1, s)); c = mix(c, gold, inside(al - 0.76, s)); c = mix(c, slate, inside(np.hypot(u, v * half[1] / half[0] * 1.02) - 0.47 * (1 if half[1] >= 0.62 * half[0] else 1), s))
    if heart:
        p, q = u + 0.12, (v * half[1] / half[0]) - 0.12; c = mix(c, cream, np.maximum(inside(np.hypot(p + 0.09, q - 0.02) - 0.17, s), inside(np.hypot(p - 0.1, q - 0.1) - 0.14, s)))
    return c


def crisp(k, name):
    """Splits each square of a painted wing along the way its colours run, so that a slanting edge stays a line and is not combed."""
    for p in k.parts:
        if p["name"] == name:
            C, F = p["tint"], []
            for f in p["F"]:
                if len(f) == 4:
                    a, b, c, d = f; F += [[a, b, c], [a, c, d]] if ((C[a] - C[c]) ** 2).sum() <= ((C[b] - C[d]) ** 2).sum() else [[a, b, d], [b, c, d]]
                else:
                    F.append(f)
            p["F"] = F


# ==== the moth ===================================================================================================================
def flat(q, L, w, soft=3.4):
    return inside(line_far(q, curve(L)) - w, soft)


VR = [curve(l) for l in ([(556, 446), (640, 342), (760, 230), (880, 156)], [(600, 398), (700, 300), (800, 220), (930, 195)], [(812, 262), (870, 246), (912, 240)], [(800, 316), (850, 300), (890, 294)], [(786, 350), (840, 340), (880, 336)], [(572, 450), (660, 398), (750, 384), (870, 388)], [(610, 440), (700, 424), (860, 436)])]
VR2 = [curve(l) for l in ([(584, 484), (650, 480), (700, 500)], [(780, 510), (830, 528), (872, 550)], [(778, 536), (820, 566), (864, 588)], [(772, 556), (806, 594), (836, 612)], [(690, 566), (730, 610), (780, 654)], [(600, 496), (650, 530), (690, 560)])]


def fore(x, y, edge):
    q = np.stack([x, y], 1); c = tone(WING, len(x)); c = mix(c, WINGD, 0.9 * smoothstep(155, 60, np.hypot(x - 560, y - 455) - 18 * np.sin(np.arctan2(y - 455, x - 560) * 11))); c = mix(c, WINGD, 0.8 * inside(edge - 9, 5) * smoothstep(760, 640, x) * (y < 420))
    for l in VR:
        c = mix(c, VEIN, 0.8 * inside(line_far(q, l) - 2.6, 3.2))
    c = mix(c, CREAM, flat(q, [(678, 284), (704, 256), (746, 240), (796, 239), (832, 256), (832, 290), (818, 338), (806, 370), (792, 394), (790, 424), (764, 458)], 8.5)); c = mix(c, SLATE, flat(q, [(664, 306), (690, 276), (722, 256), (770, 250), (812, 262), (806, 312), (790, 352), (774, 376), (768, 408), (742, 440), (722, 454)], 8.5))
    return eyespot(c, x, y, (746, 306), (84, 56), -38, (SLATE, GOLD, CREAM))


def hind(x, y, edge):
    q = np.stack([x, y], 1); c = tone(WING, len(x)); c = mix(c, WINGD, 0.9 * smoothstep(135, 50, np.hypot(x - 575, y - 485) - 16 * np.sin(np.arctan2(y - 485, x - 575) * 9)))
    a = np.arctan2(y - 548, x - 744); r = np.hypot(x - 744, y - 548) - 12 * np.abs(np.sin(a * 3 + 0.5)) + 8; m = 1 - inside(np.abs((a - 3.05 + math.pi) % (2 * math.pi) - math.pi) - 0.75, 0.12)
    c = mix(c, CREAM, m * inside(r - 113, 3.4)); c = mix(c, SLATE, m * inside(r - 100, 3.4)); c = mix(c, CREAM, inside(r - 74, 3.4))
    for l in VR2:
        c = mix(c, VEIN, 0.75 * inside(line_far(q, l) - 2.4, 3.0))
    return eyespot(c, x, y, (738, 542), (54, 42), 24, (SLATE, GOLD, CREAM))


def far(x, y, edge):
    q = np.stack([x, y], 1); c = tone(WING, len(x)); c = mix(c, WINGD, 0.9 * smoothstep(390, 330, 720 - y) * 0 + 0.9 * smoothstep(330, 380, y + 8 * np.sin(x / 7)))
    for l in ([(330, 170), (345, 260), (395, 380)], [(352, 150), (372, 215), (384, 240)], [(402, 340), (430, 380)], [(415, 290), (460, 340)]):
        c = mix(c, VEIN, 0.75 * flat(q, l, 2.4, 3.0))
    c = mix(c, CREAM, flat(q, [(362, 246), (380, 228), (404, 238), (418, 268), (446, 296)], 6)); c = mix(c, SLATE, flat(q, [(356, 262), (378, 240), (400, 250), (412, 280), (440, 312)], 6))
    return eyespot(c, x, y, (388, 288), (56, 30), 78, (SLATE, GOLD, CREAM))


def mix_ring(x, y):
    r = np.hypot(x - 534, y - 546); return np.maximum(inside(r - 60, 3.2), 0)


WINGS = (("R1", "wingR", [(548, 430), (585, 366), (640, 300), (700, 245), (760, 200), (830, 160), (890, 141), (928, 148), (945, 178), (938, 225), (915, 280), (897, 330), (888, 390), (875, 435), (845, 466), (800, 478), (740, 466), (680, 458), (620, 462), (566, 474)], ((552, 458), (940, 160)), (-24, -0.10), 0.48, fore, 94, 56),
         ("R2", "wingR", [(560, 476), (620, 460), (700, 453), (770, 463), (830, 486), (866, 520), (876, 560), (865, 605), (835, 645), (790, 662), (745, 655), (705, 625), (670, 580), (625, 536), (575, 506)], ((564, 488), (868, 590)), (-6, -0.05), 0.4, hind, 76, 48),
         ("L1", "wingL", [(368, 398), (340, 340), (322, 280), (313, 215), (315, 160), (332, 132), (358, 137), (385, 170), (405, 215), (435, 265), (462, 310), (500, 362), (520, 396), (470, 420), (410, 420)], ((444, 416), (334, 134)), (70, 0.16), 0.5, far, 66, 38),
         ("L2", "wingL", [(436, 398), (500, 408), (560, 446), (598, 506), (606, 566), (582, 614), (532, 624), (482, 598), (446, 548), (426, 470)], ((440, 406), (574, 618)), (130, 0.08), 0.5, lambda x, y, e: eyespot(mix(mix(tone(WING, len(x)), WINGD, 0.8 * smoothstep(90, 30, np.hypot(x - 440, y - 425))), CREAM, mix_ring(x, y)), x, y, (530, 540), (46, 36), 50, (SLATE, GOLD, CREAM)), 50, 32))


def lantern(g, x, d, bone, share):
    """A storm lantern hung from a ring at (x, 662): iron base and cap, two side pipes, a glass that is lit."""
    k, U = g.k, g.U; at = lambda y: g.at(x, y, d); up = np.array((0, 0, 1.0))
    def turn(name, y, prof, c, **kw):
        shp = lathe(at(y), up, [(r * U, h * U) for r, h in prof], seg=22); tint(k, name, shp, c(shp[0]) if callable(c) else tone(c, len(shp[0])), bone, share=share, **{**dict(surface="metal"), **kw})
    iron = lambda V: mix(tone(IRON, len(V)), IRONL, 0.8 * smoothstep(4, 20, -(V - g.at(x, 700, d)) @ R_ / U) * smoothstep(-30, 0, -(V - g.at(x, 700, d)) @ B_ / U))
    turn("base", 832, [(0, 0), (39, 0), (39, 9), (34, 13), (33, 30), (22, 40), (19, 50), (0, 50)], iron); turn("cap", 730, [(0, 0), (23, 0), (25, 5), (19, 10), (19, 28), (27, 32), (25, 37), (10, 46), (6, 56), (0, 58)], iron)
    def lit(V):
        q = (V - at(760)) / U; r = np.hypot((q @ R_) / 24, q[:, 2] / 34); return mix(mix(tone(LAMP, len(V)), LAMPD, smoothstep(0.75, 1.15, r)), LAMPL, inside(r - 0.5, 0.3))
    turn("glass", 786, [(0, 0), (19, 0), (27, 12), (29, 24), (26, 38), (19, 50), (17, 58), (0, 58)], lit, surface="glass", glow=LAMP)
    for s in (1, -1):                                                         # the pipes at its sides, and the wire crossed before the glass
        g.rod(f"pipe{s}", [(x + 17 * s, 712, d, 6.5), (x + 38 * s, 710, d, 6.5), (x + 47 * s, 726, d, 6.5), (x + 44 * s, 770, d, 6.5), (x + 38 * s, 800, d, 6.5), (x + 24 * s, 810, d, 6.5)], IRON, bone, seg=9, per=5, soft=3, share=share, surface="metal")
        for f in (1, -1):
            g.rod(f"wire{s}{f}", [(x - 25 * s, 742, d - f * 17, 2.8), (x, 760, d - f * 31, 2.8), (x + 25 * s, 780, d - f * 17, 2.8)], IRON, bone, seg=6, per=5, soft=2, share=share, surface="metal")
    c = g.at(x - 6, 656, d); t = np.linspace(0, 2 * math.pi, 20, endpoint=False); ring = loop([c + 21 * U * (math.cos(a) * R_ + math.sin(a) * up) for a in t], 5.2 * U, seg=8, per=2); tint(k, "ring", ring, tone(IRON, len(ring[0])), bone, share=share, surface="metal")


def fluturnopt(src, out):
    k = Kit(src, coat="fur"); U = 0.00087; g = Page(k, U, 500, 914); at = g.at; mid = lambda x: SLOPE * (x - 500); V = 5.5 * U
    # ---- the face, sunk in its ruff; the ruff and the breast; the belly in rolls, trailing down behind
    F = Frame(k, at(394, 478, mid(394) - 40), 88 * U, yaw=11, pitch=-3)
    F.add("head", ell((0, 0.02, 0.02), (1.0, 0.96, 0.92), sub=5), FACE); F.add("muzzle", ell((0, -0.62, -0.5), (0.5, 0.42, 0.36)), FACE)
    g.barrel("ruff", [(362, 520, mid(362) + 6, 70, 74, 70), (404, 514, mid(404) + 16, 98, 104, 100), (452, 502, mid(452) + 14, 108, 122, 108), (508, 498, mid(508) + 6, 98, 114, 100), (548, 504, mid(548), 66, 74, 72)], RUFF, "body")
    g.barrel("breast", [(362, 566, mid(362) - 24, 44, 44, 40), (410, 580, mid(410) - 30, 66, 60, 60), (470, 588, mid(470) - 16, 74, 62, 60)], RUFF, "body")
    B = [(492, 560, 82), (530, 602, 98), (566, 648, 101), (602, 698, 97), (630, 746, 82), (650, 786, 58), (660, 812, 28)]; up = unit(*(R_ * 0.8 + np.array((0, 0, 0.6))))
    t = np.linspace(0, 6, 49); X, Y, W = (np.interp(t, range(7), [b[i] for b in B]) for i in range(3)); roll = 1 + 0.035 * np.abs(np.sin(np.pi * t)) ** 0.6 - 0.02
    g.barrel("belly", [(x, y, mid(x) * 0.8 + 6, w * r, w * r, w * r) for x, y, w, r in list(zip(X, Y, W, roll))[::2]], FUR, "body", ref=up)
    # ---- the fur's points stand at the outline alone
    dr = lambda x, y: mid(x) + 14
    fringe(g, "crown", [(372, 404), (420, 396), (470, 390), (520, 404), (556, 432)], dr, 5, 34, 50, 25, RUFF, "body"); fringe(g, "nape", [(560, 440), (580, 480), (578, 530), (556, 572), (520, 600)], dr, 5, 34, 50, 25, RUFF, "body", seed=5)
    fringe(g, "beard", [(500, 640), (450, 640), (410, 640), (370, 612), (334, 584), (318, 544), (312, 510)], lambda x, y: mid(x) - 24, 7, -36, 48, 23, RUFF, "body", seed=7); fringe(g, "bib", [(530, 610), (480, 640), (430, 642), (384, 628), (350, 600)], lambda x, y: mid(x) - 66, 5, 0, 44, 24, RUFF, "body", seed=13)
    fringe(g, "back", [(646, 566), (684, 616), (712, 672), (718, 724), (708, 768), (690, 806)], lambda x, y: mid(x) * 0.8 + 6, 7, 40, 46, 22, FUR, "body", seed=9); fringe(g, "low", [(630, 824), (586, 804), (546, 764), (514, 726), (478, 690)], lambda x, y: mid(x) * 0.8 + 6, 5, -40, 42, 21, FUR, "body", seed=11)
    # ---- the feelers, two broad combs
    comb(g, "feelerR", [(402, 440), (424, 392), (466, 348), (520, 308), (556, 272), (574, 232)], (16, 50, 62, 58, 42, 9), 10, -118, "earR", (COMB, COMBD)); comb(g, "feelerL", [(347, 446), (322, 398), (280, 362), (236, 340), (206, 312), (196, 276)], (16, 48, 60, 56, 38, 8), 9, -104, "earL", (COMB, COMBD)); crisp(k, "feelerR"); crisp(k, "feelerL")
    # ---- the wings
    for tag, bone, O, ax, (d0, sl), own, colour, nu, nv in WINGS:
        a = np.array(ax[0], float)
        g.vane(f"wing{tag}", O, ax, lambda x, y, a=a, d0=d0, sl=sl: d0 + sl * np.hypot(x - a[0], y - a[1]), colour, bone, nu=nu, nv=nv, thick=5, surface="fur", share=lambda P, bone=bone, w=own: {bone: np.full(len(P), w), "body": np.full(len(P), 1 - w)}); crisp(k, f"wing{tag}")
    # ---- three pairs of short furred limbs; the first hand holds the lantern
    hold = lambda b, w: (lambda P: {b: np.full(len(P), w), "body": np.full(len(P), 1 - w)}); shade = lambda a, b: (lambda j, P: mix(tone(a, len(P)), b, smoothstep(1.2, 0.2, j)))
    limb(g, "arml", [(408, 596, -96, 30), (380, 606, -116, 30), (352, 616, -130, 23), (338, 626, -134, 16)], shade(RUFFL, FURD), "body", CLAW, tip=(-0.25, 1), share=hold("armL", 0.3))
    limb(g, "armr", [(520, 598, -86, 30), (490, 612, -112, 35), (462, 634, -128, 30), (446, 650, -132, 19)], shade(FURL, FURD), "body", CLAW, tip=(-0.3, 1), share=hold("armR", 0.45))
    limb(g, "midl", [(452, 640, -36, 26), (432, 660, -56, 27), (424, 678, -62, 19)], FURD, "body", CLAW, tip=(0, 1), share=hold("legL", 0.4)); limb(g, "midr", [(566, 616, -78, 24), (552, 642, -104, 30), (544, 668, -110, 20)], shade(FURL, FURD), "body", CLAW, tip=(-0.25, 1), share=hold("legR", 0.4))
    limb(g, "hindl", [(500, 692, -20, 24), (488, 716, -40, 25), (486, 732, -44, 18)], FURD, "body", CLAW, tip=(0.1, 1), share=hold("legL", 0.4)); limb(g, "hindr", [(620, 646, -66, 26), (606, 680, -92, 33), (600, 712, -98, 24)], shade(FURL, FURD), "body", CLAW, tip=(-0.15, 1), share=hold("legR", 0.4))
    for i, (x, y) in enumerate(((616, 812), (664, 814))):
        g.rod(f"tailclaw{i}", [(x, y - 10, 70, 9), (x + 2, y + 8, 68, 7), (x - 4, y + 20, 68, 2)], CLAW, "body", seg=7, per=3)
    lantern(g, 344, -136, "body", hold("armL", 0.3))
    # ---- the snout
    F.add("snout", ell((0.02, -1.02, -0.62), (0.37, 0.29, 0.31), sub=4), SNOUT, fuse=False, surface="skin"); F.add("nostril", ell((0.19, -1.27, -0.6), (0.06, 0.04, 0.09), sub=2), INK, both=True, fuse=False, surface="skin")

    def skin(P, C0):
        x, y, d = g.on(P); c = np.array(C0); q = F.back(P); face = srgb(FACE); fur = srgb(FUR); hd = inside(np.abs(c - face).max(1) - 0.02, 0.02)
        bel = 1 - inside(np.abs(c - fur).max(1) * -1 + 0.03, 0.012); zig = lambda v, w, h: h * np.abs((v / w) % 2 - 1); ruff = (1 - hd) * (1 - bel)
        c = mix(c, FURD, 0.85 * hd * smoothstep(0.80, 0.98, np.hypot(q[:, 0], q[:, 2] - 0.02) + 0.05 * np.abs(np.sin(np.arctan2(q[:, 2], q[:, 0]) * 9)))); c = mix(c, "#8F897E", 0.8 * hd * inside(np.hypot(q[:, 0] / 0.3, (q[:, 2] - 0.62) / 0.24) - 1, 0.3) * (q[:, 1] < 0))
        c = mix(c, RUFFL, 0.8 * ruff * inside(np.hypot((x - 402) / 74, (y - 588) / 34) - 1, 0.35) * (d < -20)); c = mix(c, FURD, 0.6 * ruff * smoothstep(428, 396, y + zig(x, 13, 12)))
        s = (x - 492) * 0.6 + (y - 560) * 0.8; r = (x - 492) * 0.8 - (y - 560) * 0.6                                                 # down the belly, and across it toward the back
        c = mix(c, FURL, 0.9 * bel * smoothstep(20, -20, r)); c = mix(c, FURD, 0.75 * bel * smoothstep(40, 86, r + 0.25 * np.abs(d)))
        rr = np.hypot(x - 448, (y - 500) * 1.03) + zig(np.arctan2(y - 500, x - 448) * 100, 17, 15); c = mix(c, FURD, 0.45 * ruff * smoothstep(86, 91, rr) * (x > 420) * (d < 60)); c = mix(c, FURD, 0.4 * ruff * smoothstep(112, 118, rr + 6) * (x > 420))
        e = s + zig(r + 0.7 * d, 17, 16) + 0.0009 * r * r; E = np.array([58, 108, 158, 206, 250, 330.0]); j = np.clip(np.searchsorted(E, e), 1, 5); f = (e - E[j - 1]) / (E[j] - E[j - 1])          # each roll light at its head, dark under the points of the one before
        return mix(c, FURD, 0.85 * bel * (e > E[0]) * smoothstep(0.42, 0.0, f))
    build(k, skin, voxel=V, smooth=2, band=0.004, wband=0.025)
    def look(u, v):
        c = tone(CREAM, len(u)); c = mix(c, SNOUT, inside(np.hypot((u + 0.05) / 0.58, (v - 0.0) / 0.68) - 1, 0.1)); c[np.hypot(u + 0.2, v - 0.34) < 0.17] = srgb("#FFFFFF"); return c
    ch.eyes(k, F, (0.56, -0.8, 0.05), (0.5, -0.86, 0.04), (0.37, 0.38), ch.ROUND, look, FACE, INK, rim=INK, lift=0.0034, line=0.15, rimwide=1.16, shut=1.0, rings=14, segs=44); k.export(out)


if __name__ == "__main__":
    fluturnopt(*args())
