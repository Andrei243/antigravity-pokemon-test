# Buciumbill, the alphorn pelican (Carpathia No. 10009), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py), on the grown pelican of pelireed.py (through sibling("pelireed")):
#   blender --background --factory-startup --python sculpts/buciumbill.py -- <the export's Buciumbill.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10009-Buciumbill.jpg) and its brief (CP-dex-1, "9. Buciumbill: the
# alphorn pelican"): a tall pelican with a hard dark eye in a grey mask; its bill has grown into a bucium, the shepherds' long
# wooden horn, that runs down before it, bound twice with cord, to a flared bell; under it the pouch, the horn's bag of wind,
# striped blue and cream and aslant; a wild crest of grey and dark green curls, each ending in a hook; a white neck and
# breast, a mantle and folded wings of layered slate, long teal flight feathers, a slate tail and broad orange webbed feet.
#
# buciumbilltale.py builds it in other colours (pal) and hangs its ring of light on the bell (k.bell: its middle, the
# way it points and how wide it is, once the bird is laid out).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, loop, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

R_ = sibling("pelireed")
L_, av, m, Fur, look, plume, mix, I, UP = R_.L_, R_.av, R_.m, R_.Fur, R_.look, R_.plume, R_.mix, R_.I, R_.UP
Picture, ROUND, LEAF, FINGER = R_.Picture, R_.ROUND, R_.LEAF, R_.FINGER

PAL = dict(slate="#8797A0", slatelt="#A3B1B8", slatedk="#65757F", curl="#83919A", curllt="#A4B1B7", curldk="#5F6E78", dark="#4C6152", darklt="#6C8470", quill="#33756E", quilllt="#4B9087", quilldk="#22524E")
BODY, BODYLT, SHADE, LOW, LOWDK, MASK = "#E2EFE6", "#EDF6EF", "#C4D4D8", "#A9BAC4", "#8FA2AE", "#877F7D"
WOOD, WOODLT, WOODDK, CORD, CORDDK, BORE = "#A0815A", "#B99C70", "#6F573C", "#86673F", "#54402B", "#46352A"
BLUE, BLUEDK, CREAM, CREAMDK = "#4F93C2", "#356F9E", "#F0E3C2", "#CDBA90"
FOOT, FOOTDK, FOOTLT, INK = "#E2964C", "#AF6F34", "#F3B16C", "#171215"
U, X0, GROUND, YAW = 0.00138, 470, 880, 8
NECK = ((556, 276, 70), (556, 352, 52), (546, 424, 46), (524, 496, 62), (514, 576, 94))
HORN, DROP = 552, 38                                                    # how long the horn is, and how steeply it falls from the head's own level


def horn(H, k):
    """The bucium: a wooden pipe from the face to its bell, a hollow one, with its grain, its rim and its two bindings."""
    a = math.radians(DROP); d = np.array([0, -math.cos(a), -math.sin(a)]); o = np.array([0, -40, -2.0]); at = lambda s: o + d * s
    prof = [(0, 0), (37, 0), (36, 24), (31, 70), (28.5, 130), (28.5, 200), (30, 262), (32, 330), (35, 396), (41, 440), (52, 484), (66, 520), (77, 542), (81, HORN - 2), (79, HORN + 6), (73, HORN + 6), (67, HORN - 4), (52, HORN - 34), (34, HORN - 74), (24, HORN - 110), (0, HORN - 112)]
    V, F = lathe(o, d, prof, seg=44); V = np.asarray(V); s = (V - o) @ d; q = V - o - s[:, None] * d; r = np.linalg.norm(q, axis=1); an = np.arctan2(q[:, 0], q @ np.array([0, -math.sin(a), math.cos(a)]))
    g = np.sin(an * 9 + 1.3 * np.sin(s / 60) + 0.7) * np.sin(an * 4 - s / 90); D = m.ramp(np.clip(s / HORN, 0, 1), [(0, WOODDK), (0.06, WOOD), (0.5, WOOD), (0.8, WOODLT), (1, WOODLT)])
    D = mix(D, WOODDK, 0.55 * smoothstep(0.35, 0.8, g) + 0.35 * smoothstep(0.3, -1.0, np.cos(an))); D = mix(D, WOODLT, 0.5 * smoothstep(0.6, 1, np.cos(an - 0.5)) * (g < 0.3))
    n = len(V); i = np.arange(n) // 44 if n % 44 == 0 else None
    inner = (s > HORN - 113) & (r < np.interp(s, [p[1] for p in prof[:14]], [p[0] for p in prof[:14]]) - 9); D[inner] = m.ramp(np.clip((s[inner] - HORN + 112) / 100, 0, 1), [(0, "#33261E"), (0.6, BORE), (1, "#6B533A")])
    m.tint(k, "horn", outward(H.put((V, F))), D, "head", surface="wood")
    def cord(name, s0, n, r, th, lean, col):
        for j in range(n):
            c, w = at(s0 + j * th * 1.55), math.radians(lean * (-1) ** j); e1 = np.array([1.0, 0, 0]); e2 = np.array([0, -math.sin(a), math.cos(a)]); e2 = e2 * math.cos(w) + d * math.sin(w)
            R = r + 0.5 * th + (0 if j % 2 else 1.5)
            k.add(f"{name}{j}", H.put(loop([c + (e1 * math.cos(t) + e2 * math.sin(t)) * R for t in np.linspace(0, math.tau, 17)[:-1]], th, seg=8, per=2)), col[j % 2], "head", fuse=False, surface="wood")
    cord("cordup", 208, 4, 28.5, 6.4, 5, (CORD, CORDDK)); cord("cordlow", 352, 6, 34, 7, 7, (CORD, CORDDK))
    for i in range(6):                                                                                      # the cord laid crosswise over the lower binding
        t0 = math.tau * i / 6; P = [at(350 + 62 * v) + (np.array([math.sin(t0 + 0.9 * v * (-1) ** i), 0, 0]) + np.array([0, -math.sin(a), math.cos(a)]) * math.cos(t0 + 0.9 * v * (-1) ** i)) * (45 + 2 * v) for v in np.linspace(0, 1, 5)]
        k.add(f"cross{i}", outward(H.put(tube(P, [4.6] * 5, seg=7, per=3))), CORD, "head", fuse=False, surface="wood")
    k.bell = dict(at=H.at(*at(HORN)), way=H.way(*d), size=82 * H.s)
    return at


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(1024 - 552, 250)), 0, 16, p.u)
    k.add("skull", H.put(ell((0, 4, 0), (80, 94, 76))), BODY, "head")
    for s in (1, -1):
        k.add(f"cheek{s}", H.put(ell((30 * s, -36, -26), (48, 54, 42))), BODY, "head")
    at = horn(H, k)
    # the bill's root laid over the horn's: it holds the pipe to the face and draws the corner of the mouth back
    R_.bill(H, k, [(-44, -18, 72, 12, 14), (-74, -26, 64, 14, 30), (-106, -46, 50, 16, 34), (-150, -78, 36, 18, 26), (-196, -114, 22, 14, 16)], [(0, WOODDK), (0.2, WOOD), (1, WOODLT)], dark=WOODDK, sqt=1.8)
    c, sn = math.cos(math.radians(DROP)), math.sin(math.radians(DROP)); row = lambda s, w, lo, hi=8: (-40 - s * c, -8 - s * sn, w, lo, hi)
    R_.stripes(H, k, [row(12, 56, 60), row(56, 60, 136), row(112, 64, 206), row(172, 64, 234), row(232, 58, 224), row(290, 47, 176), row(338, 33, 104), row(368, 20, 36)], 8, (BLUE, CREAM), (BLUEDK, CREAMDK), (0.56, -0.5, 0.035, 0.2), first=0, skew=-0.3)
    R_.lip(H, k, "lip", [(66, -58, -28), (62, -78, -38), (50, -108, -58), (36, -150, -91)], 3.4, "#5F4830")
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((20 * s, -108, -18), (3, 11, 3.6), rot=(30, 0, -14 * s), sub=2)), "#4E3B29", "head", fuse=False, surface="shell")
    return H


def curls(H, k, pal):
    """The crest: locks that spring from the crown and the nape, each running out, back and round into a hook."""
    C = [[(0, pal[a]), (0.4, pal[b]), (1, pal[c])] for a, b, c in (("curldk", "curl", "curllt"), ("dark", "dark", "darklt"), ("curldk", "curl", "curl"), ("curldk", "curllt", "curllt"), ("dark", "dark", "dark"))]
    rs = np.random.RandomState(9); i = 0
    #   from the brow over the crown to the nape: where on the skull (degrees back from the brow), how many abreast, length
    for ph, n, L in ((40, 3, 92), (60, 4, 128), (80, 4, 152), (100, 5, 164), (120, 5, 168), (140, 5, 164), (160, 4, 152), (180, 4, 138), (200, 4, 120), (218, 3, 100)):
        for j in range(n):
            lat = ((j + 0.5) / n * 2 - 1) * 0.92 + rs.uniform(-0.08, 0.08); f = math.radians(ph + rs.uniform(-7, 7)); b = lat * 1.0
            o = np.array([math.sin(b), -math.cos(f) * math.cos(b), math.sin(f) * math.cos(b)]); root = o * np.array([80, 94, 76]) * 0.92 + (0, 4, 0)
            out = unit(*(o + np.array([0, 0.3, 0.25 if ph < 150 else -0.1]))); back = np.array([0, math.sin(f), math.cos(f)]) + np.array([lat * 0.5, 0, 0]); back = unit(*(back - out * (back @ out)))
            sgn = 1 if (j + int(ph / 20)) % 3 else -1; l = L * rs.uniform(0.85, 1.18); P, h, q = [root], -0.35 * sgn, root; N = 13
            for t in np.linspace(0, 1, N)[1:]:
                h += sgn * (0.12 + 0.62 * t ** 2.2) * (1.05 if sgn > 0 else 0.9); q = q + (out * math.cos(h) + back * math.sin(h)) * l * 1.3 / (N - 1) * (1 - 0.42 * t); P.append(q)
            (V, F), t, a = m.tress(P, [13, 17, 17, 14.5, 11, 7, 1.5], np.cross(out, back), f=0.62, seg=8, per=2)
            D = m.ramp(t, C[(i * 3 + j) % 5]); m.tint(k, f"curl{i}", outward(H.put((V, F))), mix(D, pal["curldk"], 0.0 * t), "head"); i += 1


def mantle(p, F, pal):
    """The slate shawl over its back, in falls from the neck's root to the rump."""
    back = lambda px, py, r, t=0.55: [p.d.out(p.at(px, py) + np.array([x * r, 0, -abs(x) ** 2 * r * t]) * p.u) for x in np.linspace(-1, 1, 13)]
    for r, (px, py, w, n, L, c) in enumerate(((300, 588, 66, 7, 64, "slatedk"), (334, 548, 88, 8, 66, "slate"), (372, 520, 100, 9, 66, "slatedk"), (410, 504, 100, 9, 64, "slate"), (444, 500, 90, 8, 58, "slatelt"), (472, 500, 78, 7, 48, "slate"))):
        p.fall(F, f"mantle{r}", back(px, py, w), (0, 1, -0.35), n, L, 34, pal[c], "body", flick=0.16, wild=0.5, sway=0.14, ridge=0.12, sharp=1.05)


def wings(p, pal):
    Q = [look([(0, pal["quilldk"]), (0.45, pal[a]), (1, pal[b])], heart=[(0, pal["quilldk"]), (1, pal[a])], shade=0.2) for a, b in (("quill", "quilllt"), ("quilldk", "quill"))]
    S = [look([(0, pal["slatedk"]), (0.45, pal[a]), (1, pal[b])], shade=0.1) for a, b in (("slate", "slatelt"), ("slatedk", "slate"))]
    w = R_.folded(p, pal["slate"], Q, S)
    w.row("covert", 7, I((640, 646), (704, 570)), I((664, 712), (698, 702), (730, 686), (760, 664), (776, 634), (764, 600), (736, 574)), 28, S, 16, step=1.2, thick=12)
    w.row("mid", 6, I((612, 620), (676, 556)), I((634, 672), (664, 678), (694, 662), (718, 636), (724, 602), (704, 570)), 28, S[::-1], 24, step=0.9, thick=11)
    w.row("lesser", 5, I((576, 592), (624, 536)), I((590, 636), (620, 648), (650, 632), (668, 602), (662, 560)), 30, S, 31, step=0.7, thick=10)


def buciumbill(src, out_path, pal=None):
    k = Kit(src, coat="fur"); p = Picture(k, U, X0, GROUND, YAW); pal = {**PAL, **(pal or {})}
    R_.trunk(p, NECK, BODY, LOW); H = head(p)
    F = Fur(k, 0.009, 5, seed=10)
    R_.breast(p, F, BODY, LOW); R_.cuffs(p, F, (LOWDK, LOW)); mantle(p, F, pal); wings(p, pal); curls(H, k, pal)
    T = [look([(0, pal["slatedk"]), (0.5, pal[a]), (1, pal[b])], shade=0.12) for a, b in (("slatedk", "slate"), ("slate", "slatelt"))]
    R_.tail(p, T, (((690, 648), (792, 792), 25, 0, 0), ((696, 640), (808, 772), 25, 12, 30), ((696, 640), (806, 768), 25, -12, -30), ((700, 632), (814, 744), 24, 24, 56), ((700, 632), (812, 742), 24, -24, -56), ((684, 652), (758, 790), 23, 14, 22)))
    R_.feet(p, FOOT, FOOTDK, FOOTLT)
    shade = R_.skin(p, H, BODY, BODYLT, LOW)
    def skin(P, D):
        D = shade(P, D); q = (P - H.o) @ H.M / H.s; x, px, py = p.seen(P)
        D = mix(D, pal["slatedk"], (np.linalg.norm(q, axis=1) > 110) * smoothstep(420, 390, px) * smoothstep(690, 660, py - 0.12 * (330 - px)))
        return mix(D, MASK, 0.95 * np.exp(-(((np.abs(q[:, 0]) - 52) / 30) ** 4 + ((q[:, 1] + 62) / 40) ** 4 + ((q[:, 2] - 9 + 0.25 * (q[:, 1] + 62)) / 25) ** 4)))
    m.build(k, skin, voxel=0.009, smooth=5, band=0.012, wband=0.05)
    E = av.eye_places(k, H, (54, -64, 16), (0.68, -0.72, 0.08))
    eye = av.round_eye([(0, "#5C4644"), (0.5, "#3E2C2E"), (1, "#241A1C")], INK, INK, at=(-0.04, 0.0), size=0.5, glint=((-0.3, 0.24, 0.22), (0.22, -0.34, 0.1)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (21 * p.u, 16.5 * p.u), R_.CUT, eye, MASK, INK, rimwide=1.24, shut=1.0, line=0.18, rings=24, segs=72))
    R_.ease(k, R_.hold(p, H, 310, 530)); R_.ease(k, R_.slack(p, H, 330), "jaw")
    k.export(out_path)


if __name__ == "__main__":
    buciumbill(*args())
