# Ogerpon in the Wellspring Mask, and the three masks its forms hold (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ogerponwellspringmask.py -- <Ogerpon-Wellspring-Mask.glb> <out.glb>
# ogerpon.py's own sculpt to the vertex, its coat in the mask's cloth and the mask itself in the hand that held the
# Teal Mask; from the two pictures of each. Wellspring: a white face asleep in a deep blue hood under two pale blue
# lobes, a tear of every colour under each eye. Hearthflame: a red ogre with curled brows, a turquoise lip and golden
# petals for a crown. Cornerstone: blocks of grey stone, two cyan bands, amber eyes in rings and a black jaw with tusks.
# ogerponhearthflamemask.py and ogerponcornerstonemask.py are a line each.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, hull, unit, args, sibling

O_ = sibling("ogerpon"); B = O_.B; E, N, UP = O_.E, O_.N, O_.UP; K = 0.914; Q = B.q * K; at = lambda x, y, d: B.at(K * x + 24, K * y, d); M = lambda P: [(K * x + 24, K * y) for x, y in P]; mb = "armL"
T = lambda L, R, sg=16: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=8)


def wellspring(b, J, A2, px, md):
    DEEP, PALE, FACE, INK = "#1C6CD2", "#3CC2E6", "#EAF1FC", "#1A1718"
    A2("mhood", M([(26, 116), (46, 66), (90, 52), (126, 56), (176, 44), (222, 74), (234, 122), (206, 178), (152, 212), (112, 238), (68, 266), (52, 224), (28, 176)]), md - 0.022, DEEP, 0.050)
    J("lobeR", ell(at(172, 108, md - 0.006), (54 * Q, 40 * Q, 64 * Q), rot=(0, 12, 0), sub=5), mb, PALE, "shell"); J("lobeL", ell(at(52, 104, md - 0.004), (28 * Q, 34 * Q, 44 * Q), rot=(0, 14, 0), sub=5), mb, PALE, "shell")
    for n, L in (("a", [(110, 46, md + 0.020), (152, 86, md + 0.044), (154, 142, md + 0.048), (120, 206, md + 0.042), (70, 262, md + 0.010)]), ("b", [(110, 46, md + 0.020), (64, 66, md + 0.040), (30, 122, md + 0.042), (30, 186, md + 0.038), (68, 262, md + 0.010)])): J("rim" + n, T(L, [10, 15, 14, 13, 2], 18), mb, DEEP, "shell")
    A2("mface", M([(56, 88), (84, 66), (118, 82), (138, 128), (128, 172), (92, 200), (72, 224), (56, 194), (46, 150), (46, 116)]), md + 0.026, FACE, 0.040); J("drop", T([(110, 62, md + 0.056), (106, 84, md + 0.066), (100, 98, md + 0.060)], [8, 11, 1.5]), mb, PALE, "shell")
    for i, (x, w) in enumerate(((62, 1.0), (106, 1.1))):
        J(f"lid{i}", T([(x - 16 * w, 122, md + 0.0710), (x, 131, md + 0.0740), (x + 17 * w, 121, md + 0.0710)], [1.6, 4.2, 1.6], 10), mb, INK, "shell")
        for j, (dx, dy, c) in enumerate(((0, 154, "#A8E0E8"), (-4, 148, "#F0B8D8"), (5, 158, "#C8E8A0"), (-3, 164, "#B8B4F0"))): J(f"tear{i}{j}", ell(at(x + dx, dy, md + 0.0665 + 0.0012 * (j > 0)), ((11 if j == 0 else 4.5) * Q, 3.5 * Q, (15 if j == 0 else 5.5) * Q), sub=4), mb, c, "metal")
    J("mouth", T([(74, 178, md + 0.0690), (84, 176, md + 0.0710), (92, 178, md + 0.0690)], [2.4, 3.4, 2.4], 10), mb, INK, "shell")


def hearthflame(b, J, A2, px, md):
    REDC, DARKR, GOLD, LIP, WHITE, INK = "#E2382E", "#A81A20", "#F2B83A", "#3AC0D6", "#F8F6F0", "#1A1718"; leaf = O_.leaf
    for i, (p, q, w, d) in enumerate((((150, 100), (192, 2), 34, -0.012), ((160, 122), (262, 34), 33, -0.018), ((166, 158), (218, 170), 20, 0.0), ((84, 104), (88, 34), 26, -0.012), ((56, 160), (4, 160), 20, 0.0), ((60, 178), (18, 192), 14, 0.0), ((160, 176), (214, 208), 16, -0.004))):
        a, z = np.array(at(*p, md + d)), np.array(at(*q, md + d - 0.010)); leaf(b, f"petal{i}", a, z - a, N + UP * 0.1, float(np.linalg.norm(z - a)), w * Q, mb, GOLD)
    A2("mface", M([(58, 108), (100, 96), (146, 108), (180, 156), (172, 202), (146, 240), (108, 256), (70, 252), (38, 232), (28, 186), (42, 146)]), md, REDC, 0.056); J("crest", T([(104, 116, md + 0.030), (116, 72, md + 0.018), (138, 30, md)], [24, 19, 1.0], 18), mb, REDC, "shell")
    for i, (x, s) in enumerate(((72, -1), (122, 1))):
        J(f"brow{i}", ell(at(x, 134, md + 0.048), (26 * Q, 20 * Q, 21 * Q), sub=4), mb, REDC, "shell"); L = [(x + s * (12 - 9 * t) * math.cos(5.2 * t) , 126 + (12 - 9 * t) * math.sin(5.2 * t), md + 0.070 + 0.004 * t) for t in np.linspace(0, 1, 9)]; J(f"curl{i}", T(L, [4.4] * 8 + [2]), mb, DARKR, "shell")
        J(f"white{i}", ell(at(x + 2 * s, 164, md + 0.049), (17 * Q, 6 * Q, 9 * Q), rot=(0, -10 * s, 0), sub=4), mb, WHITE, "shell"); J(f"pupil{i}", ell(at(x + 2 * s, 164, md + 0.055), (5.5 * Q, 3 * Q, 6.5 * Q), sub=3), mb, INK, "shell"); J(f"lid{i}", T([(x - 18 * s, 164, md + 0.054), (x, 153, md + 0.060), (x + 20 * s, 152, md + 0.052)], [3, 5, 2], 10), mb, DARKR, "shell"); J(f"cheek{i}", ell(at(x - 1, 232, md + 0.030), (30 * Q, 24 * Q, 24 * Q), sub=4), mb, REDC, "shell")
    J("nose", ell(at(92, 178, md + 0.062), (13 * Q, 10 * Q, 10 * Q), sub=4), mb, LIP, "shell"); J("lip", T([(50, 212, md + 0.050), (68, 194, md + 0.062), (94, 190, md + 0.066), (118, 196, md + 0.062), (140, 214, md + 0.050)], [4, 8.5, 9.5, 8.5, 4], 14), mb, LIP, "shell"); J("maw", T([(62, 212, md + 0.046), (94, 206, md + 0.052), (128, 212, md + 0.046)], [5, 8, 5], 12), mb, INK, "shell")
    for i, (x, u) in enumerate(((48, 42), (142, 148))): J(f"tusk{i}", T([(x, 210, md + 0.052), ((x + u) / 2, 196, md + 0.060), (u, 180, md + 0.058)], [6, 5, 0.8], 12), mb, WHITE, "shell")
    S = [(112 + (15 if i % 2 == 0 else 6) * math.sin(math.pi * i / 5), 92 - (18 if i % 2 == 0 else 7) * math.cos(math.pi * i / 5)) for i in range(10)]; A2("mstar", M(S), md + 0.044, WHITE, 0.010)


def cornerstone(b, J, A2, px, md):
    GREY, GREYLT, GREYDK, CYAN, BLACK, AMBER, WHITE = "#868C90", "#A6ACB0", "#5C6266", "#30C8E4", "#26262A", "#F2A23A", "#F2F2EE"
    def block(n, P, z, th, c, bev=0.86): m = np.mean(np.array(P, float), 0); J(n, hull([np.array(at(*(m + (np.array(p) - m) * f), z + e * th)) for p in P for f, e in ((1.0, 0.55), (bev, 1.0), (1.0, -1.0))], merge=3), mb, c, "shell")
    block("slab", [(54, 92), (96, 58), (192, 40), (232, 60), (222, 120), (192, 158), (60, 160), (46, 130)], md, 0.036, GREY)
    for i, (P, z, c) in enumerate((([(72, 92), (74, 30), (100, 24), (116, 60), (116, 100)], 0.0, GREYLT), ([(112, 96), (130, 26), (162, 14), (172, 90)], 0.010, GREY), ([(160, 90), (176, 6), (204, 0), (212, 80)], -0.004, GREYLT), ([(200, 100), (208, 24), (244, 40), (228, 110)], -0.014, GREY), ([(100, 146), (104, 92), (128, 88), (132, 146)], 0.030, GREYLT))): block(f"pillar{i}", P, md + z, 0.030, c, 0.80)
    block("lipu", [(34, 156), (90, 146), (196, 148), (206, 168), (40, 174)], md + 0.018, 0.034, GREYDK); block("maw", [(48, 164), (190, 160), (186, 188), (56, 190)], md + 0.024, 0.026, BLACK, 0.94); block("jaw", [(24, 186), (70, 196), (120, 192), (196, 182), (200, 214), (170, 238), (108, 256), (48, 242), (26, 216)], md + 0.012, 0.044, GREYLT)
    for i in range(5): x = 82 + 17 * i; J(f"tooth{i}", hull([np.array(at(x + a, y, md + z)) for a in (-7, 7) for y in (180, 196) for z in (0.040, 0.057)], merge=1), mb, WHITE, "shell")
    for i, (x, r) in enumerate(((84, 17), (146, 18))): J(f"ring{i}", ell(at(x, 128, md + 0.030), ((r + 8) * Q, 13 * Q, (r + 9) * Q), sub=4), mb, GREYDK, "shell"); J(f"eye{i}", ell(at(x, 130, md + 0.043), (r * 0.80 * Q, 8 * Q, r * 0.84 * Q), sub=4), mb, AMBER, "metal"); J(f"shine{i}", ell(at(x, 130, md + 0.053), (r * 0.36 * Q, 3 * Q, r * 0.42 * Q), sub=3), mb, "#E8F8F4", "metal")
    for i, L in enumerate(([(52, 78), (44, 104), (52, 134), (76, 154)], [(224, 84), (214, 112), (190, 138), (158, 154)])): J(f"band{i}", T([(x, y, md + 0.040) for x, y in L], [9, 9, 9, 6], 4), mb, CYAN, "metal")
    for i, L in enumerate(([(34, 134), (38, 162), (54, 192)], [(188, 130), (178, 164), (160, 194)])): J(f"tusk{i}", T([(x, y, md + 0.060) for x, y in L], [3, 11, 10], 6), mb, BLACK, "shell")


CLOTH = {"Wellspring": (("#1E70D4", "#3CC4E4", "#CCDCF2", "#CCDCF2", "#134C9A"), wellspring), "Hearthflame": (("#E0382E", "#8E1824", "#EAC044", "#EAC044", "#9C1C20"), hearthflame), "Cornerstone": (("#5E6E7C", "#2E2E32", "#949CA2", "#3A3A3E", "#3E4A56"), cornerstone)}


def masked(src, out, name): O_.ogerpon(src, out, CLOTH[name])


if __name__ == "__main__":
    masked(*args(), "Wellspring")
