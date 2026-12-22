# Sanziana, the midsummer fairy (Carpathia No. 10177), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sanziana.py -- <the export's Sanziana.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10177-Sanziana.jpg) and its brief (CP-dex-4, "177. Sanziana: the
# midsummer fairy"): a slim fairy of Midsummer Night, floating. A young face with amber eyes, green ears like leaves, two
# antennae with lit buds, a thick crown of yellow bedstraw; golden hair longer than she is, streaming away on both sides
# and breaking into strands of the same flowers. A white folk dress: a collar of green leaves, a blouse with full sleeves
# gathered in a frill, sewn with gold flowers, a green belt, long green leaves laid over a wide skirt that swings to one
# side, golden flowers sprung up it and a border of flowers between green bands at its hem. Green hands, dark green legs
# with their toes pointed down, four clear veined wings, and a firefly's light behind the skirt.
#
# In the spirits' frame of valvoara.py. sanzianatale.py builds this with its own palette and reads HEAD, YAW, SIZE, AT and
# crown() from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

v_ = sibling("valvoara")
u_, m, ramp, mix, flat = v_.u_, v_.m, v_.ramp, v_.mix, v_.flat
TOWARD, RIGHT, UP = v_.TOWARD, v_.RIGHT, v_.UP
Bunch = sibling("cerbel").Bunch
leaf_on = sibling("ursifira").leaf_on

PAL = dict(skin="#F5DDBE", blush="#F0B596", skindk="#D9B08C", hair="#E9BE3E", hairlt="#F8DC74", hairdk="#B98420", flower="#F6D13C", flowerlt="#FBE788", heart="#D09A22", dress="#F3EFE6", fold="#C9C2B2", gold="#EDB637", golddk="#C68A20",
           leaf="#6E9A3C", leaflt="#8DB653", leafdk="#3F6428", limb="#4E6B34", limbdk="#33491F", wing="#F0F2EE", vein="#BFC5C1", bud="#FFD84A", lamp="#FFE257", lampheart="#FFF6BE", ink="#5A3A1E")
AT = v_.Place(487, 970, 0.00114, 0.124)
HEAD, YAW, SIZE = (487, 230, 4), -10, 130


def head():
    return m.Head(AT(*HEAD), 3, YAW, SIZE * AT.U)


def blossom(B, c, n, r, pal, petal=None, rs=None):
    """One flower of the bedstraw: four round petals about a small heart."""
    B.flower(c, n, r, None, petal or pal["flower"], pal["flowerlt"], pal["heart"], count=4, cup=0.18, wide=0.8, turn=0.0 if rs is None else rs.uniform(0, 1.6))


# ---- the dress --------------------------------------------------------------------------------------------------------------------
SKIRT = [(440, 441, 519, 0, 30, 30), (458, 439, 522, 0, 33, 32), (510, 424, 556, 0, 52, 52), (580, 398, 612, 0, 82, 86), (650, 366, 668, 0, 108, 118), (715, 338, 724, 0, 130, 146), (765, 318, 770, 0, 146, 168), (800, 308, 792, 0, 152, 178)]
LOW = u_.around([(-110, 772), (-75, 790), (-45, 796), (-18, 776), (6, 726), (28, 696), (55, 694), (90, 704), (130, 734), (180, 760), (215, 766), (250, 772)])


def low(T):
    return LOW((np.asarray(T, float) + 110) % 360 - 110) + 7 * np.sin(np.radians(np.asarray(T, float) * 5 + 40))


def add_dress(k, at, pal):
    D = v_.Drape(at, SKIRT); n = 15; f0, f1 = u_.fan(-180, 180, n, 5, wob=0.4), u_.fan(-180, 180, n, 9, wob=0.5); L = [[(440, p), (600, p * 0.5 + q * 0.5 + 6), (800, q + 14)] for p, q in zip(f0, f1)]
    tone = lambda T, Y, s: mix(mix(flat(pal["dress"], len(T)), pal["fold"], s * 0.85), pal["leaf"], smoothstep(13, 6, low(T) - Y))
    C = D.cloth((-180, 180), 446, low, relief=u_.pleats(L, [(440, 2), (540, 7), (660, 14), (790, 20)], ref=22), tone=tone, nu=120, nv=26, closed=True).lay(k, "skirt", thick=4, lining=pal["leafdk"], step=(2, 5))
    # its border, sewn on: a green hem, a line over it, a vine between them hung with flowers; and the golden flowers sprung up it, each with its buds and leaves
    G, Lf = Bunch(), Bunch(); U = at.U; V = np.linspace(0, 1, 121); qh = lambda h: 1 - h / 330
    C.seam(k, "hemband", [(v, 1.0) for v in V], 6.5, pal["leaf"], n=130, lift=0, seg=6, surface="cloth"); C.seam(k, "hemline", [(v, qh(46)) for v in V], 2.8, pal["leaf"], n=130, lift=0, seg=5, surface="cloth"); C.seam(k, "hemvine", [(v, qh(26 + 7 * math.sin(v * 2 * math.pi * 11))) for v in V], 2.4, pal["leaf"], n=150, lift=0.5, seg=5, surface="cloth")
    for i in range(22):
        u, q = np.array((i + 0.5) / 22), np.array(qh(26)); c = C.on(u, q, 2.5); du, dv = C.on(u + 0.012, q, 2.5) - C.on(u - 0.012, q, 2.5), C.on(u, q - 0.03, 2.5) - C.on(u, q + 0.03, 2.5); n = unit(*np.cross(du, dv)); n = n if n @ (c - np.array(at(500, 760, 0))) > 0 else -n; G.flower(c, n, 11.5 * U, None, pal["gold"], pal["golddk"], pal["flowerlt"], count=5, cup=0.12, wide=0.85)
    def spray(th, h, size, buds):
        py = float(low(th)) - h; u, q = C.find((th + 180) % 360 - 180, py); c = C.on(np.array(u), np.array(q), 2.5); e = 0.01; du = C.on(np.array(u + e), np.array(q), 2.5) - C.on(np.array(u - e), np.array(q), 2.5); dv = C.on(np.array(u), np.array(q - 0.02), 2.5) - C.on(np.array(u), np.array(q + 0.02), 2.5)
        n = unit(*np.cross(du, dv)); n = n if n @ (c - at(490, py, 0)) > 0 else -n; up = unit(*(dv - n * (dv @ n))); si = np.cross(up, n); put = lambda x, y, z=0.0: c + (si * x + up * y + n * z) * U
        G.flower(put(0, 0, 2), n, size * U, None, pal["gold"], pal["golddk"], pal["flowerlt"], count=6, cup=0.12, wide=0.72, up=up)
        for x, y, r in buds:
            G.flower(put(x, y, 3), n, r * U, None, pal["gold"], pal["golddk"], pal["flowerlt"], count=5, cup=0.12, wide=0.8, up=up); Lf.stalk([put(x * 0.2, y * 0.2, 2), put(x * 0.65, y * 0.5, 4), put(x, y, 2)], 1.6 * U, pal["leaf"], seg=5, per=2)
            for g in (1, -1):
                Lf.leaf(put(x * 0.6, y * 0.55, 3), si * (g * 0.8 + x * 0.01) + up * 0.7, size * 0.75 * U, size * 0.34 * U, pal["leaflt"], pal["leaf"], face=n, n=4)
        for g in (1, -1):
            Lf.leaf(put(g * size * 0.7, -2, 2), si * g + up * 0.35, size * 1.05 * U, size * 0.45 * U, pal["leaflt"], pal["leaf"], face=n, n=4)
    for th, h, r, b in ((-22, 92, 27, ((-24, 38, 13), (2, 62, 15), (26, 34, 12), (4, 100, 9))), (-66, 84, 22, ((-6, 42, 12), (18, 30, 9))), (24, 78, 20, ((-12, 34, 11), (16, 40, 9))), (66, 80, 22, ((-10, 40, 12), (20, 28, 9))), (108, 84, 22, ((0, 42, 12),)), (150, 88, 24, ((-20, 40, 12), (16, 48, 11))), (196, 88, 26, ((-18, 42, 12), (20, 44, 13), (0, 78, 10))), (242, 86, 22, ((0, 42, 12),))):
        spray(th, h, r, b)
    G.put(k, "goldflowers", "body", surface="cloth"); Lf.put(k, "goldleaves", "body")
    # long leaves laid over it from the belt
    for i, (th, dx, dy, w, c) in enumerate(((-84, -52, 150, 50, 0), (-62, -30, 118, 44, 1), (4, 62, 128, 58, 1), (28, 74, 116, 60, 0), (56, 78, 112, 56, 1), (92, 40, 128, 58, 0), (128, -30, 138, 60, 1), (164, -22, 142, 62, 0), (200, 14, 144, 62, 1), (236, 26, 140, 58, 0))):
        leaf_on(k, f"overleaf{i}", D, th, 452, dx * 1.05, dy, w, 15 + 5 * (i % 2), pal["leaflt"] if c else pal["leaf"], pal["leafdk"], rib=pal["leafdk"], n=11, thick=4)
    # the blouse, its belt and its gold
    D = v_.Drape(at, [(322, 458, 518, 0, 24, 24), (342, 438, 540, 0, 34, 33), (368, 436, 543, 0, 40, 35), (400, 443, 531, 0, 37, 33), (430, 443, 518, 0, 31, 30), (462, 440, 522, 0, 34, 33)])
    B = D.cloth((-180, 180), 326, 446, relief=lambda T, Y: (2.5 * smoothstep(380, 430, Y) * np.sin(np.radians(T * 14)), smoothstep(0.2, 1, -np.sin(np.radians(T * 14))) * smoothstep(380, 430, Y) * 0.6), tone=lambda T, Y, s: mix(flat(pal["dress"], len(T)), pal["fold"], s), nu=84, nv=18, closed=True).lay(k, "blouse", thick=4, lining=pal["fold"], step=(4, 5))
    for i, (a, b) in enumerate(((-52, -34), (-4, -30))):
        q = [B.find(a + (b - a) * v, 346 + 84 * v) for v in np.linspace(0, 1, 8)]; B.seam(k, f"vee{i}", q, 5.5, pal["leaf"], lift=0.5, surface="cloth"); g = 1 if i else -1
        for j, v in enumerate((0.12, 0.34, 0.56, 0.78)):
            u, w = B.find(a + (b - a) * v + g * (13 - 5 * v), 346 + 84 * v); S = Bunch(); c = B.on(np.array(u), np.array(w), 2); S.flower(c, unit(*(c - at(488, 346 + 84 * v, 0))), 8.5 * U, None, pal["gold"], pal["golddk"], pal["flowerlt"], count=5, cup=0.15, wide=0.8); S.put(k, f"sewn{i}{j}", "body", surface="cloth")
    E = D.cloth((-180, 180), 431, 459, lift=6, tone=lambda T, Y, s: mix(mix(flat(pal["leaf"], len(T)), pal["leafdk"], np.maximum(smoothstep(435, 432, Y), smoothstep(455, 458, Y))), pal["gold"], smoothstep(1.2, -1.2, np.hypot(((T % 45) - 22.5) * 0.72, Y - 445) - 7.5)), nu=112, nv=9, closed=True).lay(k, "belt", thick=5, lining=pal["leafdk"], step=(4, 4))


def add_collar(k, at, pal):
    """A high neck of green, and leaves that droop from it over her shoulders."""
    D = v_.Drape(at, [(292, 472, 512, -2, 20, 20), (312, 470, 514, 0, 21, 21), (330, 458, 524, 0, 28, 28)]); D.cloth((-180, 180), lambda T: 300 - 7 * np.cos(np.radians(2 * T + 60)), 330, tone=lambda T, Y, s: mix(flat(pal["leaf"], len(T)), pal["leafdk"], smoothstep(0.5, 1, np.abs(np.sin(np.radians(T * 3)))) * 0.6), nu=48, nv=8, closed=True).lay(k, "neckleaf", thick=4, lining=pal["leafdk"], step=(4, 3), surface="leaf")
    veins = lambda c: (lambda a, b: mix(mix(flat(pal["leaflt" if c else "leaf"], len(a)), pal["leaf" if c else "leafdk"], smoothstep(-0.1, 0.3, b) * 0.55), pal["leafdk"], np.maximum(np.maximum(smoothstep(0.1, 0.02, np.abs(b)), smoothstep(0.86, 0.97, np.abs(b))), smoothstep(0.35, 0.1, np.abs(np.sin((a - np.abs(b) * 0.25) * 17))) * 0.3)))
    for i, (th, L, w, c) in enumerate(((-100, 80, 25, 0), (-66, 76, 24, 1), (-31, 88, 24, 0), (2, 80, 24, 1), (38, 78, 26, 0), (74, 92, 28, 1), (112, 84, 28, 0), (150, 82, 28, 1), (188, 86, 28, 0), (226, 82, 27, 1))):
        a = math.radians(th); h = RIGHT * math.sin(a) + TOWARD * math.cos(a); wide = 1 + 0.35 * abs(math.sin(a)); o = np.array(at(490, 0, 0)); z = lambda py: UP * (at(0, py)[2]); o = np.array([o[0], o[1], 0.0])
        P = [o + h * r * wide * at.U + z(y) for r, y in ((18, 312), (34, 322), (20 + L * 0.42, 338), (26 + L * 0.5, 352 + L * 0.2), (24 + L * 0.52, 326 + L * 0.74))]
        v_.petal(k, at, f"collar{i}", None, h + UP * 0.9, w, veins(c), points=P, prof=((0, 0.3), (0.3, 0.9), (0.55, 1.0), (0.82, 0.55), (1, 0.04)), cup=-0.22, na=13, nb=9, thick=4, lining=pal["leafdk"], step=(3, 4))


def add_arms(k, at, pal):
    U = at.U; tone = lambda P: mix(flat(pal["limb"], len(P)), pal["limbdk"], smoothstep(0, 1, np.sin(P[:, 0] * 55)) * 0.35); f = lambda t, g, a: mix(mix(flat(pal["dress"], len(t)), pal["fold"], smoothstep(0.1, 0.8, g) * 0.85), pal["fold"], smoothstep(0.93, 1, t) * 0.6)
    for b, P, W, fw, L, s, fl in (("L", [(450, 352, 2), (430, 376, 8), (410, 416, 20), (396, 452, 32), (386, 478, 40)], (22, 28, 37, 41, 17), -RIGHT * 0.86 - UP * 0.42 + TOWARD * 0.3, [(392, 462, 36), (372, 494, 46), (342, 516, 62)], -1, ((402, 440), (420, 408), (398, 462), (426, 452))),
                                  ("R", [(528, 352, 2), (550, 376, 6), (580, 414, 14), (600, 452, 24), (612, 482, 32)], (22, 28, 38, 43, 17), RIGHT * 0.86 - UP * 0.5 + TOWARD * 0.25, [(606, 466, 30), (626, 500, 38), (656, 528, 50)], 1, ((592, 432), (560, 404), (606, 456), (578, 456)))):
        v_.stream(k, at, f"sleeve{b}", P, W, [q * 0.95 for q in W], f, f"arm{b}", flutes=10, amp=0.1, twist=0.3, n=18, seg=36, full=0.5)
        c = np.array(at(*P[-1])); d = unit(*(np.array(at(*P[-1])) - np.array(at(*P[-2]))))
        x = unit(*np.cross(d, TOWARD)); y = np.cross(d, x); B = Bunch()                                                                      # the frill at the wrist
        for i in range(12):
            a = 2 * math.pi * i / 12; h = x * math.cos(a) + y * math.sin(a); B.plate([(-0.3, 0), (-0.42, 0.6), (0, 1.0), (0.42, 0.6), (0.3, 0)], c - d * 2 * U + h * 11 * U, d * 0.9 + h * 0.75, h - d * 0.4, 20 * U, pal["dress"], pal["dress"], dome=0.08, thick=0.004)
        B.put(k, f"frill{b}", f"arm{b}", surface="cloth")
        v_.arm(k, at, f"armskin{b}", L, (13.5, 12.5, 10.5), tone, f"arm{b}", voxel=0.0044, fw=fw, side=TOWARD * 0.7 + UP * 0.6, size=70, curls=tuple(tuple(q * s * -1 for q in r) for r in ((8, 18, 12), (2, 12, 10), (6, 16, 10), (12, 22, 14))), thumb=(0.6, 0.35 * -s), splay=0.2, fat=1.05)
        w = np.array(at(*L[-1])); S = Bunch()                                                                                                # a leaf grown from the wrist
        S.leaf(w - fw * 6 * U, fw * 0.5 + UP * 0.8, 34 * U, 18 * U, pal["leaflt"], pal["leaf"], n=5); S.leaf(w - fw * 12 * U, fw * 0.2 - UP * 0.9, 26 * U, 15 * U, pal["leaf"], pal["leafdk"], n=5); S.put(k, f"wristleaf{b}", f"arm{b}")
        tree = m.tree_of((next(p["V"] for p in k.parts if p["name"] == f"sleeve{b}"), next(p["F"] for p in k.parts if p["name"] == f"sleeve{b}"))); G = Bunch()
        for i, (px, py) in enumerate(fl):
            for back in (False, True):
                p = u_.cast(tree, at(px, py, -300 if back else 300), TOWARD if back else -TOWARD)
                if p is not None:
                    G.flower(p, -TOWARD if back else TOWARD, (11 if i < 1 else 8.5) * U, None, pal["gold"], pal["golddk"], pal["flowerlt"], count=5, cup=0.1, wide=0.8)
        G.put(k, f"sleeveflowers{b}", f"arm{b}", surface="cloth")


def add_legs(k, at, pal):
    tone = lambda P: mix(flat(pal["limb"], len(P)), pal["limbdk"], smoothstep(0.1, 1, np.sin(P[:, 0] * 70 + P[:, 2] * 8)) * 0.5); B = Bunch(); U = at.U
    for i, (L, R) in enumerate((([(476, 640, 14), (498, 720, 22), (518, 790, 26), (532, 850, 26), (543, 892, 30), (549, 928, 36), (557, 966, 40)], (30, 27, 22, 15, 12.5, 14.5, 3.5)), ([(520, 640, -10), (548, 720, -10), (566, 780, -14), (580, 830, -18), (588, 856, -16), (594, 882, -8), (602, 914, -2)], (30, 26, 21, 14, 12, 14, 3.5)))):
        u_.skin_piece(k, f"legskin{i}", [tube(at.line(L), np.array(R) * U, seg=16, per=5)], tone, "body", 0.0078); a = np.array(at(*L[4])); d = unit(*(np.array(at(*L[4])) - np.array(at(*L[3]))))
        for g, l in ((-1, 44), (1, 36)):
            B.leaf(a + RIGHT * g * 8 * U, -d * 0.8 + RIGHT * g * 0.5 + TOWARD * 0.2, l * U, 19 * U, pal["leaflt"], pal["leaf"], n=5, curl=-0.1)
    B.put(k, "ankleleaves", "body")
    # the firefly's light behind her skirt, in its green cup
    c = np.array(at(644, 768, -88)); d = unit(*(RIGHT * 0.4 - UP * 1.0 - TOWARD * 0.35)); V, F = ell((0, 0, 0), (1, 1, 1), sub=3); x = unit(*np.cross(d, TOWARD)); z = V[:, 2]; V = c + ((x * V[:, :1] + np.cross(d, x) * V[:, 1:2]) * (1 - 0.18 * z[:, None]) * 48 + d * z[:, None] * 63) * U; V, F = outward((V, F))
    m.tint(k, "lamp", (V, F), mix(mix(flat(pal["lamp"], len(V)), pal["lampheart"], smoothstep(0.2, 0.9, ((V - c) / (60 * U)) @ unit(*(TOWARD * 0.8 + UP * 0.1)))), "#F2B92E", smoothstep(0.5, 1.0, z) * 0.6), "body", glow=pal["lamp"])
    B = Bunch()
    for i in range(7):
        a = 2 * math.pi * i / 7; x = unit(*np.cross(d, TOWARD)); y = np.cross(d, x); h = x * math.cos(a) + y * math.sin(a); B.leaf(c - d * 62 * U + h * 18 * U, d * 0.75 + h * 0.8, 62 * U, 34 * U, pal["leaflt"], pal["leafdk"], face=h, n=5, curl=-0.35)
    B.put(k, "lampcup", "body")


# ---- wings, hair, crown --------------------------------------------------------------------------------------------------------------
PANE = ((0, 0.12), (0.15, 0.36), (0.42, 0.8), (0.68, 1.0), (0.85, 0.86), (0.95, 0.5), (1, 0.06))


def pane(k, name, P, side, up, width, twigs, pal, bone, share, U, rib=5.6, twig=5.0):
    """One flat wing along P, all of it in the plane of side and up: a single closed sheet with two smooth faces, cut along
    its veins, which are only a colour in it: nothing stands out for the game's outline to catch. twigs: (where on the rib
    it starts, which side it goes to); rib and twig are half the breadth of a vein, in pixels."""
    from mathutils.geometry import delaunay_2d_cdt
    o = np.array(P[0]); Q = spline(P, n=61) - o; Q = np.stack([Q @ side, Q @ up], 1) / U; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); W = u_.fn(list(PANE))(np.linspace(0, 1, 61)) * width
    on = lambda t, g: np.array([np.interp(t * 60, np.arange(61), Q[:, j] + N[:, j] * W * g) for j in (0, 1)]); ts = np.concatenate([np.linspace(0, 0.9, 25), [0.93, 0.96, 0.98, 0.992]])
    rim = np.array([on(t, 1) for t in ts] + [on(1.0, 0)] + [on(t, -1) for t in ts[::-1]])
    veins = [(np.array([on(t, 0) for t in np.linspace(0, 0.97, 25)]), rib)] + [(np.array([on(t + 0.2 * q ** 0.8, g * q) for q in np.linspace(0, 1, 9)]), twig) for t, g in twigs]
    V, E = [], []
    def line(L, closed=False):
        n = len(V); V.extend(L); E.extend([n + i, n + i + 1] for i in range(len(L) - 1)); closed and E.append([n + len(L) - 1, n])
    line(rim, True); g = lambda t: 1 - 3.0 / max(float(np.interp(t * 60, np.arange(61), W)), 7.0); ti = np.linspace(0.05, 0.94, 24); line(np.array([on(t, g(t)) for t in ti] + [on(t, -g(t)) for t in ti[::-1]]), True)           # a ring within the rim keeps the rim's shade off the faces
    for L, r in veins:
        d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); m_ = np.stack([-d[:, 1], d[:, 0]], 1)
        for x in (r, r + 1.2):
            line(np.concatenate([L + m_ * x, (L[-1:] + d[-1:] * x), (L - m_ * x)[::-1]]), True)
    X, _, F, *_ = delaunay_2d_cdt([tuple(map(float, v)) for v in V], E, [], 0, 1e-4); X = np.array([tuple(v) for v in X]); F = np.array([list(t) for t in F])
    def inside(p):
        a, b = rim, np.roll(rim, -1, 0); c = (a[None, :, 1] > p[:, None, 1]) != (b[None, :, 1] > p[:, None, 1]); y = np.where(np.abs(b[:, 1] - a[:, 1]) < 1e-9, 1e-9, b[:, 1] - a[:, 1]); return (c & (p[:, None, 0] < (b[:, 0] - a[:, 0])[None] * (p[:, None, 1] - a[None, :, 1]) / y[None] + a[None, :, 0])).sum(1) % 2 == 1
    F = F[inside(X[F].mean(1))]; keep = np.unique(F); X = X[keep]; F = np.searchsorted(keep, F)
    def off(p, L):
        a, b = L[:-1], L[1:]; e = b - a; t = np.clip(((p[:, None] - a[None]) * e[None]).sum(2) / (e * e).sum(1)[None], 0, 1); return np.linalg.norm(p[:, None] - a[None] - e[None] * t[..., None], axis=2).min(1)
    C = mix(flat(pal["wing"], len(X)), pal["vein"], np.max([smoothstep(r + 1.0, r + 0.2, off(X, L)) for L, r in veins], axis=0)); n = np.cross(side, up); Y = o + (X[:, :1] * side + X[:, 1:] * up) * U; m_ = len(X); D = {}
    for f in F:
        for i in range(3):
            D[(f[i], f[(i + 1) % 3])] = 1
    edge = [(i, j) for i, j in D if (j, i) not in D]; G = F.tolist() + (F[:, ::-1] + m_).tolist() + [[j, i, i + m_, j + m_] for i, j in edge]
    m.tint(k, name, outward((np.vstack([Y + n * 1.1 * U, Y - n * 1.1 * U]), G)), np.vstack([C, C]), bone, share=share, surface="cloth")


def add_wings(k, at, pal):
    U = at.U; back = math.radians(9); five, four = ((0.17, 1), (0.29, -1), (0.42, 1), (0.55, -1), (0.68, 1)), ((0.2, 1), (0.36, -1), (0.52, 1), (0.67, -1))
    for s, b in ((1, "R"), (-1, "L")):
        out = np.array([s * math.cos(back), math.sin(back), 0]); root = np.array([0.018 * s, 0.05, 0]); share = lambda P, b=b: {f"wing{b}": np.full(len(P), 0.6), "body": np.full(len(P), 0.4)}
        for i, (y0, dx, dy, w, bow, twigs) in enumerate(((338, 404, 232, 41, 0.08, five), (346, 252, 74, 28, 0.05, four), (360, 332, -72, 32, -0.06, four))):
            o = root + UP * at(0, y0)[2] + np.array([0, 0.012 * i, 0]); d = (out * dx + UP * dy) * U; e = unit(*np.cross(d, np.cross(out, UP))) * s; e = e if e[2] > 0 else -e
            pane(k, f"pane{b}{i}", [o + d * t + e * np.linalg.norm(d) * bow * math.sin(math.pi * t) for t in np.linspace(0, 1, 6)], out, UP, w, twigs, pal, f"wing{b}", share, U)


def add_hair(k, H, at, pal):
    def cap(P):
        q = (P - H.o) @ H.M / H.s; c = np.sin(np.arctan2(q[:, 0], -q[:, 1] + 0.1) * 11 + q[:, 2] * 4); return mix(mix(flat(pal["hair"], len(P)), pal["hairlt"], smoothstep(0.3, 1, c) * 0.7), pal["hairdk"], smoothstep(-0.4, -1, c) * 0.6)
    v_.cap(k, H, cap, line=((0, 0.36), (0.12, 0.3), (0.3, 0.08), (0.4, -0.2), (0.5, -0.45)), surface="fur")
    def tone(j):
        def f(t, g, a):
            C = mix(flat(pal["hair"], len(t)), pal["hairlt"], smoothstep(0.35, 1.0, np.sin(a * 3 + j + 2 * t)) * 0.85); C = mix(C, pal["hairdk"], smoothstep(0.12, 0.8, g) * 0.9); return mix(C, pal["hairlt"], smoothstep(0.6, 1, t) * 0.3)
        return f
    share = lambda P: (lambda w: {"head": 1 - w, "body": w})(smoothstep(300, 470, at.back(P)[1]))
    L = [# framing her face
         ([(462, 192, 54), (438, 212, 48), (422, 254, 34), (412, 306, 26), (396, 356, 20), (386, 398, 18), (396, 432, 16)], (7, 16, 18, 17, 14, 9, 1.5), 0.6), ([(466, 196, 57), (500, 212, 56), (530, 250, 42), (540, 306, 34), (560, 356, 26), (584, 400, 22)], (7, 17, 21, 21, 17, 2), 0.6),
         # the great mass away to the right
         ([(520, 210, -20), (560, 270, -34), (606, 340, -46), (662, 412, -52), (704, 492, -48), (742, 566, -40), (806, 600, -32), (866, 588, -28), (900, 604, -26)], (30, 46, 52, 54, 48, 35, 20, 10, 2), 0.42), ([(530, 230, 6), (572, 296, -4), (624, 356, -14), (684, 392, -20), (722, 440, -20), (742, 500, -16), (760, 556, -12)], (18, 28, 30, 25, 18, 10, 1.5), 0.45),
         ([(530, 260, -50), (580, 350, -74), (626, 440, -84), (656, 520, -80), (700, 580, -68), (764, 616, -56), (826, 636, -48), (862, 672, -42)], (36, 54, 58, 52, 40, 26, 14, 2), 0.45), ([(556, 262, 14), (604, 310, 10), (660, 336, 4), (706, 356, 0), (724, 396, -2), (722, 424, -2)], (12, 17, 15, 12, 8, 1.5), 0.5),
         # and what falls behind her and comes out on the left
         ([(480, 220, -52), (470, 320, -84), (446, 420, -98), (410, 510, -92), (360, 574, -78), (296, 616, -62), (232, 640, -52), (196, 690, -46), (188, 742, -42)], (52, 66, 66, 60, 48, 33, 20, 11, 2), 0.42), ([(500, 240, -56), (486, 360, -96), (456, 480, -108), (406, 580, -96), (340, 640, -76), (276, 690, -62), (246, 744, -54), (262, 792, -48), (292, 814, -44)], (50, 64, 66, 58, 46, 32, 19, 10, 2), 0.42),
         ([(446, 250, -30), (408, 330, -46), (390, 420, -56), (372, 500, -56), (330, 566, -50), (292, 640, -42), (290, 700, -36), (278, 744, -34)], (24, 32, 32, 30, 27, 18, 10, 1.5), 0.45), ([(520, 250, -62), (540, 380, -104), (536, 500, -118), (520, 600, -124), (540, 690, -120), (584, 750, -110)], (44, 62, 60, 48, 27, 2), 0.42)]
    for i, (P, w, f) in enumerate(L):
        if i > 1:                                                                                                    # each begins fine, under the crown
            P, w = [(488 + (P[0][0] - 488) * 0.6, 178, P[0][2] * 0.55)] + P, (8,) + tuple(w)
        v_.stream(k, at, f"hair{i}", P, w, [max(q * f, 1.5) for q in w], tone(i * 1.3), "head", share=share if i > 1 else (lambda P: (lambda w: {"head": 1 - w * 0.7, "body": w * 0.7})(smoothstep(300, 420, at.back(P)[1]))), flutes=7, amp=0.2, twist=0.7, n=23, seg=22, surface="fur", full=0.08)
    # where the strands end they flower
    B = Bunch(); rs = np.random.RandomState(4); U = at.U
    for i in (2, 3, 4, 6, 7, 8):
        Q = spline(at.line(L[i][0]), n=61); W = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(L[i][1])), L[i][1])
        for q in np.linspace(0.66, 0.985, 7 if i in (2, 6, 7) else 5):
            p = Q[int(q * 60)]; w = W[int(q * 60)]; x = rs.uniform(-0.75, 0.75); n = unit(*(TOWARD * (1 if rs.rand() < 0.62 else -1) + UP * rs.uniform(-0.2, 0.5) + RIGHT * rs.uniform(-0.4, 0.4))); d = unit(*(Q[min(int(q * 60) + 1, 60)] - Q[int(q * 60) - 1])); s = unit(*np.cross(d, TOWARD))
            blossom(B, p + s * w * x * U + n * (w * L[i][2] * math.sqrt(1 - x * x) + 2.5) * U, n, rs.uniform(12.5, 16) * U, pal, rs=rs)
    B.put(k, "hairflowers", "body")


def crown(H):
    """Where the wreath lies: a ring round her head. Returns at(turn, out, up) in the head's own shares: out from its middle line, up over it."""
    return lambda a, o=0.0, u=0.0: H.at((0.49 + o) * math.sin(a), 0.04 - (0.53 + o) * math.cos(a), 0.36 + u + 0.05 * math.cos(a))


def add_crown(k, H, at, pal):
    B = Bunch(); rs = np.random.RandomState(8); C = crown(H); U = at.U; q = 0.163 * H.s; bed = "#E9BC34"
    B.add(outward(tube([C(2 * math.pi * i / 24) for i in range(25)], [q] * 25, seg=12, per=1)), bed)
    bloom = lambda p, n, r, i, cup: B.flower(p, n, r * U, None, pal["flower"] if i % 3 else pal["flowerlt"], pal["flowerlt"], "#DDA62C", count=4, cup=cup, wide=0.86, turn=rs.uniform(0, 1.6))
    for n_, up, turn, r in ((13, -22, 0.0, 26), (11, 44, 0.28, 26)):                                                     # few and large, wrapped to the roll: many small ones are a speckle in the game
        for i in range(n_):
            a = 2 * math.pi * i / n_ + turn; e = math.radians(up); p = C(a, 0.165 * math.cos(e), 0.165 * math.sin(e)); bloom(p, unit(*(H.way(math.sin(a), -math.cos(a), 0) * math.cos(e) + UP * math.sin(e))), r + 2 * (i % 2), i + n_, -0.3)
    for i in range(7):                                                                                                                       # heaped over her head too
        a = 2 * math.pi * i / 6; r = 0.27 * (i < 6); p = H.at(r * math.sin(a), 0.04 - r * 1.08 * math.cos(a), 0.41 + 0.3 * math.sqrt(1 - (r / 0.56) ** 2)); bloom(p, unit(*(p - H.at(0, 0.04, 0.1))), 28, i, -0.12)
    B.add(H.put(ell((0, 0.04, 0.38), (0.5, 0.54, 0.29), sub=3)), bed); B.put(k, "crown", "head")
    for i, L in enumerate(([(452, 190, 10), (444, 158, 12), (440, 128, 12), (452, 100, 12), (464, 84, 12)], [(512, 190, -4), (516, 160, -4), (532, 124, -4), (556, 102, -4), (578, 90, -4)])):
        P = spline(at.line(L), n=24); u_.cord_of(k, f"feeler{i}", P, np.array([6, 5, 4.2, 4.2, 6]) * U, pal["limb"], "head", surface="leaf", seg=8, ends=1); d = unit(*(P[-1] - P[-2])); V, F = outward(ell((0, 0, 0), (9 * U, 9 * U, 16 * U), sub=2)); x = unit(*np.cross(d, TOWARD)); M = np.stack([x, np.cross(d, x), d], 1); V = V @ M.T + P[-1] + d * 11 * U; m.tint(k, f"bud{i}", outward((V, F)), flat(pal["bud"], len(V)), "head", glow=pal["bud"])


def add_ears(k, H, at, pal):
    tone = lambda a, b: mix(mix(flat(pal["leaflt"], len(a)), pal["leaf"], smoothstep(-0.2, 0.3, b) * 0.7), pal["leafdk"], np.maximum(smoothstep(0.12, 0.03, np.abs(b)), smoothstep(0.82, 0.95, np.abs(b))))
    for s in (1, -1):
        P = [H.at(s * x, y, z) for x, y, z in ((0.4, -0.06, -0.1), (0.56, -0.06, -0.04), (0.78, 0.0, 0.1), (0.98, 0.08, 0.34))]; v_.petal(k, at, f"ear{s}", None, H.way(0.25 * s, -1, 0.1), 21, tone, "head", points=P, prof=((0, 0.5), (0.3, 1.0), (0.55, 0.85), (0.8, 0.42), (1, 0.03)), cup=0.35, na=14, nb=9, thick=4, lining=pal["leaf"], step=(3, 4))


EYE, EYEN, EYEH = (0.215, -0.43, -0.05), (0.38, -1, 0.0), (0.142, 0.158)
WIDE = v_.soft([(-0.95, -0.1), (-0.62, 0.6), (0.0, 0.94), (0.6, 0.84), (1.18, 0.5), (0.95, -0.15), (0.5, -0.8), (-0.1, -0.95), (-0.7, -0.64)])


def sanziana(src, out, pal=PAL):
    k = Kit(src, coat="skin"); at = AT; H = head(); v_.visage(k, H, pal["skin"])
    k.add("neck", tube(at.line([(488, 270, -4), (489, 304, -4), (490, 340, -2)]), np.array([21, 18, 24]) * at.U, seg=16, per=5), pal["skin"], "head", surface="skin"); v_.body(k, at, "yoke", ((490, 330, 0, 26, 20, 20), (489, 366, 0, 44, 32, 28), (486, 410, 0, 34, 28, 26)), pal["dress"])
    tree = m.tree_of(k._fuse(0.0062, 3)); v_.smile(k, H, tree, "mouth", [(-0.095, -0.33), (-0.03, -0.355), (0.04, -0.355), (0.1, -0.322)], 0.017, "#A8543C")
    for s in (1, -1):
        u_.stroke(k, f"eyebrow{s}", H, tree, [(0.1 * s, 0.17), (0.21 * s, 0.205), (0.33 * s, 0.155)], 0.016 * H.s, "#A8762A")
    add_dress(k, at, pal); add_collar(k, at, pal); add_arms(k, at, pal); add_legs(k, at, pal); add_wings(k, at, pal); add_hair(k, H, at, pal); add_crown(k, H, at, pal); add_ears(k, H, at, pal)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; f = (np.linalg.norm(q * (1, 1, 0.9), axis=1) < 0.72) * 1.0; px, py, _ = at.back(P); C = mix(flat(pal["skin"], len(P)), pal["dress"], smoothstep(322, 334, py)); C = mix(C, pal["skindk"], f * smoothstep(-0.45, -0.6, q[:, 2]) * 0.6)
        for s in (1, -1):
            C = mix(C, pal["blush"], f * smoothstep(1.0, 0.25, np.linalg.norm((q - (0.29 * s, -0.36, -0.235)) / (0.13, 0.4, 0.09), axis=1)) * 0.9)
        return mix(C, pal["blush"], f * smoothstep(0.08, 0.02, np.linalg.norm(q - (0, -0.5, -0.17), axis=1)) * 0.5)
    u_.build(k, skin, voxel=0.0062, smooth=3, band=0.008, wband=0.028)
    look = v_.gaze([(0, "#FFD45E"), (0.5, "#D98F1E"), (1, "#8A4E12")], white="#FDF8EC", lash=pal["ink"], pupil="#4A270C", size=(0.74, 0.92), glint=0.26, low="#C08A5C", outline=WIDE, slit=(0.45, 0.45))
    H.eyes(k, EYE, EYEN, np.array(EYEH) * H.s, look, srgb("#EFCFA8"), srgb(pal["ink"]), line=0.15, lift=0.0036, rings=22, segs=64, outline=WIDE)
    k.export(out)


if __name__ == "__main__":
    sanziana(*args())
