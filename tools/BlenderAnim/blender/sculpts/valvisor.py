# Valvisor, a mine spirit (Carpathia No. 10135), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/valvisor.py -- <the export's Valvisor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10135-Valvisor.jpg) and its brief (CP-dex-3, "135. Valvisor: a mine
# spirit"): a will-o'-the-wisp of the galleries, the child of the spirit it becomes. A round head as large as the rest of it,
# drawn up into one tall flame that leans and turns back at its tip, smaller licks peeling off its sides; two great dark
# eyes, a pale light standing deep in each, a small mouth a little open. A slip of a body that is blown away to one side in
# streaming ends. One arm is held out before it with an old rusted miner's lantern hanging from the hand by its bail, alight;
# the other is folded on its breast. A few grains of gold dust follow it.
#
# Laid out on the plane of the game's front camera from the picture (ursivia's Place, through valvoara's frame of spirits).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, torus, srgb, smoothstep, unit, spline, outward, sibling, args

v_ = sibling("valvoara")
u_, m, ramp, mix, flat = v_.u_, v_.m, v_.ramp, v_.mix, v_.flat
TOWARD, RIGHT, UP, Place = v_.TOWARD, v_.RIGHT, v_.UP, v_.Place

PALE, PALELT, PALEDK, SHADE = v_.PALE, "#EDF6F8", "#A3BACA", "#8397AC"
EYE, EYEBLUE, HALO, LIGHT = "#1B1C2E", "#3A4459", "#8FA3A8", "#E4EFCF"
MOUTH = "#2C2E40"
IRON, IRONDK, IRONLT, RUST = "#625A55", "#3B3431", "#8C847B", "#94593A"
GOLD, GLASS, FLAME, HEART = "#E3AE3E", "#FFB650", "#FFE07A", "#FFF8D2"
AT = Place(506, 808, 0.00076, 0.062); U = AT.U
VOXEL, SMOOTH = 0.0056, 3


# The ends it is blown away in: places (px, py, depth) and half their breadth
STREAMS = [([(530, 630, 0), (572, 690, -8), (640, 716, -20), (696, 744, -28), (708, 784, -28), (738, 808, -24), (790, 806, -20)], (50, 41, 32, 24, 16, 11, 1)),
           ([(552, 606, -14), (612, 640, -30), (678, 650, -40), (728, 676, -44), (748, 716, -44), (796, 738, -40)], (42, 32, 22, 16, 11, 1)),
           ([(508, 640, 22), (526, 700, 26), (570, 738, 22), (622, 740, 16), (668, 776, 14)], (42, 31, 20, 12, 1)),
           ([(556, 584, -8), (592, 612, -14), (616, 640, -16)], (30, 17, 1)),
           ([(520, 620, -36), (560, 670, -58), (606, 688, -72), (650, 690, -76)], (40, 26, 14, 1))]
ELBOW = [([(566, 530, 0), (600, 566, -14), (650, 580, -24), (702, 564, -28), (756, 578, -26)], (32, 25, 17, 11, 1)), ([(580, 524, -12), (622, 552, -26), (678, 540, -36)], (24, 14, 1))]
LICKS = [([(436, 352, 14), (444, 304, 14), (456, 258, 12), (440, 206, 10)], (36, 28, 18, 1)), ([(588, 392, -4), (614, 338, -8), (604, 288, -10), (626, 226, -10)], (42, 32, 20, 1)),
         ([(586, 450, -14), (626, 412, -20), (632, 374, -22), (668, 326, -22)], (38, 29, 18, 1)),
         ([(510, 400, -70), (490, 320, -104), (516, 264, -100), (500, 204, -92)], (46, 38, 22, 1)), ([(556, 440, -70), (590, 384, -100), (574, 330, -106), (600, 272, -98)], (42, 34, 20, 1)), ([(446, 440, -60), (424, 388, -88), (438, 344, -96), (414, 296, -86)], (38, 31, 18, 1))]


def ghost(at, P, shade=0.0):
    """Its colours: pale, darker down the side that turns from the light, in the long tongues a flame is drawn with."""
    px, py, t = at.back(P); C = flat(PALE, len(P)); q = px - np.interp(py, [120, 200, 270, 400, 500, 620, 700, 800], [566, 552, 530, 505, 505, 520, 600, 690]); w = np.interp(py, [120, 200, 270, 400, 500, 520, 620, 700, 800], [12, 28, 74, 111, 80, 60, 68, 60, 60])
    tongue = 0.2 * np.sin(py * 0.058 + q * 0.012) + 0.1 * np.sin(py * 0.13 + 1.0); s = q / w + tongue
    C = mix(C, PALEDK, smoothstep(0.38, 0.52, s) * 0.8); C = mix(C, SHADE, smoothstep(0.8, 0.94, s) * 0.55); g = q / w
    back = smoothstep(-20, -50, t); r = np.sin(q * 0.085 + 1.5 * np.sin(py * 0.022)); C = mix(C, PALEDK, back * smoothstep(0.2, 0.42, r) * 0.75)                      # the tongues behind
    front = smoothstep(0, 20, t); C = mix(C, PALELT, front * smoothstep(0.1, 0.04, np.abs(g + 0.3 + 0.0035 * (py - 330))) * smoothstep(226, 262, py) * smoothstep(370, 335, py)); C = mix(C, PALELT, front * smoothstep(0.12, 0.05, np.abs(g + 0.55)) * smoothstep(560, 585, py) * smoothstep(668, 640, py))
    C = mix(C, SHADE, smoothstep(486, 506, py) * smoothstep(538, 516, py) * (np.abs(q) < 90) * 0.7)                                                                       # under the chin
    return mix(C, PALEDK, shade)


def add_body(k, at):
    v_.body(k, at, "head", ((484, 503, 4, 56, 54, 46), (490, 488, 4, 90, 82, 76), (498, 462, 2, 108, 100, 94), (502, 430, 0, 112, 102, 100), (506, 392, -2, 112, 102, 102), (511, 356, -4, 108, 97, 100), (519, 322, -6, 96, 85, 90), (530, 290, -8, 78, 68, 74), (542, 260, -10, 56, 50, 54), (553, 232, -10, 38, 35, 36), (556, 204, -10, 28, 26, 26)), PALE, "head", surface="skin")
    v_.body(k, at, "tip", ((556, 212, -10, 30, 27, 27), (548, 182, -10, 24, 21, 21), (544, 160, -8, 18, 15, 15)), PALE, "head", surface="skin", seg=20)
    v_.body(k, at, "trunk", ((500, 494, 0, 40, 34, 34), (508, 520, 0, 56, 44, 44), (510, 556, 0, 66, 52, 50), (512, 596, 0, 69, 55, 52), (520, 632, 0, 62, 50, 48), (532, 660, -2, 50, 42, 42)), PALE)
    def lay(L, r, name, bone, off=0):
        P, r = at.line(L), np.array(r, float) * U; V, s, b = m.tress(P, r, TOWARD, 0.78, seg=16, per=6); k.add(name, V, PALE, bone, surface="skin"); q = 0.36
        V, s, b = m.tress(spline(P, n=40)[int(40 * q):], np.interp(np.linspace(q, 1, 9), np.linspace(0, 1, len(r)), r) * 0.98, TOWARD, 0.78, seg=12, per=2); m.tint(k, name + "end", V, mix(ghost(at, V[0], 0.0), PALEDK, smoothstep(0.35, 1.0, s) * 0.55 * off), bone, surface="skin")
    for i, (L, r) in enumerate(STREAMS):
        lay(L, r, f"stream{i}", "body", 1)
    for i, (L, r) in enumerate(LICKS):
        lay(L, r, f"lick{i}", "head")
    V, s, b = m.tress(at.line([(549, 184, -10), (543, 162, -8), (549, 144, -6), (570, 120, -4)]), np.array([24, 18.5, 12.5, 1]) * U, TOWARD, 0.85, seg=14, per=7); m.tint(k, "tipend", V, ghost(at, V[0]), "head", surface="skin")


NOD = 0.56
HOLD, FOLD = v_.part("armL", 0.34), v_.part("armR", 0.34)
HAND = np.array((366, 520, 74.0))


def add_arms(k, at):
    x, y, t = HAND; fist = [ell(at(x, y - 2, t), np.array((23, 21, 21)) * U, sub=3)] + [tube([at(x - 14 + 11 * i, y - 16, t + 12), at(x - 15 + 11 * i, y - 2, t + 23), at(x - 14 + 11 * i, y + 13, t + 12)], np.array([8, 8.5, 7.5]) * U, seg=10, per=3) for i in range(3)]
    A = at.line([(486, 542, 4), (446, 558, 26), (408, 546, 52), (x + 16, y + 6, t - 2)]); u_.skin_piece(k, "armL", [tube(A, np.array([32, 32, 26, 20]) * U, seg=16, per=6)] + fist, lambda P: arm_tone(at, P, 556), "armL", 0.0046, share=HOLD)
    B = at.line([(548, 528, 6), (574, 562, 24), (548, 584, 58), (506, 580, 74)]); u_.skin_piece(k, "armR", [tube(B, np.array([30, 33, 26, 20]) * U, seg=16, per=6), ell(at(494, 582, 77), np.array((21, 17, 17)) * U, sub=3), tube(at.line([(500, 566, 84), (494, 552, 88)]), np.array([9, 7.5]) * U, seg=10, per=3)], lambda P: arm_tone(at, P, 582), "armR", 0.0046, share=FOLD)
    for i, (L, r) in enumerate(ELBOW):                                                                                  # what the wind takes from its elbow
        V, s, b = m.tress(at.line(L), np.array(r, float) * U, TOWARD, 0.75, seg=14, per=6); m.tint(k, f"elbow{i}", V, mix(flat(PALE, len(V[0])), PALEDK, smoothstep(-0.1, 0.3, b + 0.3 * np.sin(s * 7)) * 0.8), "body", surface="skin")


def arm_tone(at, P, y0):
    px, py, t = at.back(P); C = flat(PALE, len(P)); C = mix(C, PALEDK, smoothstep(6, 14, py - y0 + 4 * np.sin(px * 0.07)) * 0.85); return mix(C, PALELT, smoothstep(-14, -20, py - y0) * 0.6)


def add_lantern(k, at):
    """An old storm lantern, hung by its bail: foot and fount, a glass between its two pipes with crossed wires, a chimney
    under its hat. In the lantern's own measures, the picture's pixels under the hand, S times their size."""
    S = 0.92; o = np.array(at(HAND[0] + 1, HAND[1] - 4, HAND[2] + 8)); p = lambda x, y, t=0.0: o + (RIGHT * x - UP * y + TOWARD * t) * U * S
    noise = lambda V: np.sin(V[:, 0] * 230 + 2 * np.sin(V[:, 2] * 170)) * np.sin(V[:, 2] * 240 + V[:, 1] * 190)
    rust = lambda V: mix(mix(flat(IRON, len(V)), RUST, smoothstep(0.15, 0.5, noise(V)) * 0.9), IRONLT, smoothstep(0.3, 0.7, -noise(V * 0.8 + 1)) * 0.5)
    def turn(name, prof, colour, seg=26, **kw):
        V, F = outward(lathe(o, UP, [(r * U * S, -y * U * S) for r, y in prof][::-1], seg=seg)); m.tint(k, name, (V, F), flat(colour, len(V)) if isinstance(colour, str) else colour(V), "armL", share=HOLD, **kw)
    turn("foot", [(0, 224), (21, 224), (25, 230), (42, 240), (45, 252), (53, 258), (54, 286), (50, 292), (0, 292)], rust, surface="metal"); turn("footline", [(0, 255), (55.5, 256), (55.5, 263), (0, 264)], IRONDK, surface="metal")
    turn("chimney", [(0, 54), (22, 54), (36, 64), (37, 70), (21, 72), (21, 80), (29, 83), (30, 108), (36, 113), (36, 119), (23, 122), (23, 134), (31, 139), (31, 146), (0, 147)], rust, surface="metal"); turn("vent", [(0, 73), (22.5, 73), (22.5, 80), (0, 80)], IRONDK, surface="metal"); turn("band", [(0, 121), (24.5, 122), (24.5, 133), (0, 134)], IRONDK, surface="metal")
    turn("glass", [(0, 140), (28, 141), (36, 156), (40, 178), (37, 204), (27, 224), (0, 226)], GLASS, glow=GLASS, surface="plastic")
    for i, (r, h, c, t) in enumerate(((17, 56, FLAME, 27), (9.5, 34, HEART, 37))):                                      # its flame, seen from both sides
        for g in (1, -1):
            V, s, b = m.tress([p(0, 214, t * g), p(-3, 200, (t + 3) * g), p(3, 214 - h * 0.62, (t + 1) * g), p(-1, 214 - h, (t - 4) * g)], np.array([r * 0.8, r, r * 0.55, 0.5]) * U * S, TOWARD, 0.5, seg=10, per=4); m.tint(k, f"flame{i}{g}", V, flat(c, len(V[0])), "armL", share=HOLD, glow=c)
    cord = lambda n, L, r, c=IRON: u_.cord_of(k, n, spline(L, per=5), r * U * S, c, "armL", share=HOLD, surface="metal", seg=8, ends=0.8)
    for g in (1, -1):
        cord(f"pipe{g}", [p(g * 28, 100), p(g * 46, 97), p(g * 57, 112), p(g * 61, 170), p(g * 62, 222), p(g * 54, 240), p(g * 34, 244)], 7.6)
        for d in (1, -1):
            cord(f"wire{g}{d}", [p(g * 36, 160, 20 * d), p(g * 18, 178, 38 * d), p(0, 190, 43 * d), p(-g * 18, 203, 37 * d), p(-g * 33, 216, 20 * d)], 3.6, IRONDK)
    cord("bail", [p(-57, 108), p(-57, 78), p(-46, 38), p(-26, 10), p(0, 1), p(26, 10), p(46, 38), p(57, 78), p(57, 108)], 5.4, IRONDK)
    k.add("ring", outward(torus(p(0, 42), TOWARD, 10 * U * S, 4 * U * S, seg=18, rseg=7)), IRONDK, "armL", fuse=False, surface="metal"); k.parts[-1]["share"] = HOLD; k.parts[-1]["tint"] = flat(IRONDK, len(k.parts[-1]["V"]))
    for i, (x, y, r) in enumerate(((594, 772, 8), (560, 762, 6), (640, 782, 9.5), (664, 640, 7), (706, 626, 6), (536, 786, 7))):                    # grains of gold that follow it
        k.add(f"dust{i}", outward(ell(at(x, y, -10), np.array([r, r * 0.8, r * 0.9]) * U, rot=(20 * i, 30, 0), sub=1)), GOLD, "body", fuse=False, glow=GOLD)


def eye(u, v):
    """Dark all through, blue toward its foot, and a pale light standing in it with a soft glow round."""
    C = mix(flat(EYE, len(u)), EYEBLUE, smoothstep(0.2, -0.9, v) * 0.7); e = np.hypot((u + 0.12) / 0.42, (v + 0.1) / 0.56); C = mix(C, HALO, smoothstep(1.25, 0.75, e) * 0.75); return mix(C, LIGHT, smoothstep(0.72, 0.62, e))


def valvisor(src, out):
    k = Kit(src, coat="skin"); at = AT
    H = m.Head(at(504, 400, 0), 0, -5, 111 * U)
    add_body(k, at)
    k.add("nose", H.put(ell((0, -0.915, -0.4), (0.07, 0.07, 0.055), sub=3)), PALE, "head", surface="skin")
    P, F = k._fuse(VOXEL, SMOOTH); tree = m.tree_of((P, F))

    u_.stroke(k, "mouth", H, tree, [(-0.105, -0.575), (0.0, -0.56), (0.105, -0.575)], 0.052 * H.s, MOUTH, seg=10)

    add_arms(k, at); add_lantern(k, at)

    def skin(P, C):
        C = ghost(at, P); q = (P - H.o) @ H.M / H.s
        for s in (1, -1):                                                                                                # the hollows its eyes stand in
            d = np.linalg.norm((q - (0.445 * s, -0.88, -0.125)) / (0.345, 0.5, 0.36), axis=1); C = mix(C, PALEDK, smoothstep(1.0, 0.88, d) * (py_head(at, P))); C = mix(C, SHADE, smoothstep(1.1, 0.8, np.linalg.norm((q - (0.7 * s, -0.66, -0.47)) / (0.13, 0.4, 0.055), axis=1)) * 0.8)
        return C
    # The head and all that stands on it take the same share of its nods, a little over half: the face stays to be seen
    def nod(P, W, bi):
        W = W.copy(); h, b = bi["head"], bi["body"]; W[:, b] += W[:, h] * (1 - NOD); W[:, h] *= NOD; return W
    k.weigh = nod
    for p in k.parts:
        if p["bone"] == "head" and not p["fuse"]:
            p["share"] = v_.part("head", NOD); p.setdefault("tint", None); p["tint"] = np.tile(p["color"], (len(p["V"]), 1)) if p["tint"] is None else p["tint"]
    u_.build(k, skin, voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.022)
    H.eyes(k, (0.445, -0.88, -0.125), (0.45, -0.9, -0.04), np.array((0.255, 0.275)) * H.s, eye, srgb(PALEDK), srgb(MOUTH), line=0.16, lift=0.003, rings=22, segs=60)
    k.export(out)


def py_head(at, P):
    return (at.back(P)[1] < 500) * 1.0


if __name__ == "__main__":
    valvisor(*args())
