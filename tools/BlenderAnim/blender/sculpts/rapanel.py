# Rapanel, the little whelk (Carpathia No. 10160, Water), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rapanel.py -- <the export's Rapanel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10160-Rapanel.jpg, read mirrored: it faces right) and its brief
# (CP-dex-3b-river-and-caves-more, "160. Rapanel: a small sea snail"): a heavy cream shell wound up to a point, its turns
# thrown into ribs that end in knobs on the shoulder, with brown flames between them; a soft blue-grey body with a darker
# throat, a pale wavy hem that climbs to the cheek, two tall stalks with round white eyes, and two short feelers.
#
# The shell, the foot and the eyes on stalks are melcut.py's. rapanor.py takes from here: whelk (the shell and its flames)
# and the colours.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

s_ = sibling("melcut")
u_, m, mix, flat, noise = s_.u_, s_.m, s_.mix, s_.flat, s_.noise
TOWARD, RIGHT, UP, Place, brush, Whorls, near_face = s_.TOWARD, s_.RIGHT, s_.UP, s_.Place, s_.brush, s_.Whorls, s_.near_face

CREAM, CREAMLT, CREAMDK, FLAME, FLAMEDK, SEAM = "#E9DFC4", "#F5EFDC", "#C4AC90", "#83542F", "#694023", "#8A6A4E"
BLUE, BLUELT, BLUEDK, SLATE, SLATEDK, HEM, INK = "#7A959C", "#97AFB4", "#5F7882", "#6C7A8A", "#566272", "#BACDD2", "#191420"
AT = Place(490, 805, 0.000621)
U = AT.U


def knobbed(ribs, deep=0.36, shoulder=0.7):
    """Ribs across the tube, ribs to a turn, each swelling into a knob where it goes over the shoulder on either face."""
    def f(s, a):
        a = np.abs((np.asarray(a) + math.pi) % (2 * math.pi) - math.pi); c = (0.5 + 0.5 * np.cos(np.asarray(s) * ribs * 2 * math.pi)) ** 1.6; return deep * c * (0.42 + 0.58 * np.exp(-((a - shoulder) / 0.4) ** 2)) * smoothstep(2.5, 1.5, a) * (1 - 0.35 * np.clip(s, 0, 2)) - 0.03
    return f


def whelk(k, at, c, R, start, bone="body", ribs=9, near=lambda s: 0.33 + 0.15 * s, far=lambda s: 0.34 + 0.08 * s, tilt=36, squash=0.9, turns=2.5, flames=True, tone=None, deep=0.36, extra=None, ring=48, colours=(CREAM, CREAMLT, CREAMDK, SEAM), flame=FLAME, throat="#6E4F3C"):
    """The family's shell, ribbed and pointed, with its flames. Returns it."""
    relief = knobbed(ribs, deep); both = relief if extra is None else (lambda s, a: relief(s, a) + extra(s, a))
    W = Whorls(at(*c), near_face(tilt), R * at.U, turns, start, q=0.5, near=near, far=far, squash=squash, skew=0.14, relief=both, square=2.2); rows = np.linspace(0, turns - 0.06, int(ribs * 8 * turns))
    def own(S, A):
        a = np.abs((A + math.pi) % (2 * math.pi) - math.pi).ravel(); r = (0.5 + 0.5 * np.cos(S * ribs * 2 * math.pi)).ravel(); C = mix(flat(colours[0], a.size), colours[1], r ** 2 * smoothstep(1.4, 0.6, a) * 0.9); C = mix(C, colours[2], (1 - r) ** 3 * 0.45)
        C = mix(C, colours[3], smoothstep(1.7, 2.35, a) * 0.85); return (C if tone is None else tone(S.ravel(), A.ravel(), C)).reshape(*S.shape, 3)
    S, C = W.shape(rows, own, ring=ring, lip=colours[2], throat=throat); m.tint(k, "shell", S, C, bone, surface="shell"); W.heart(k, colours[1], bone, big=1.6, high=1.04)
    if flames:
        n = 1; s = 0.5 / ribs; e = 1 / ribs
        while s < turns - 0.7:
            w = 0.5 ** s * R * at.U * 0.058
            for side in (1, -1):                                                                 # between two ribs, down either face: a long flame, and every other time one that curls over at its head
                if (n + (side < 0)) % 2:
                    L, H = [(s + 0.16 * e, -0.45 * side), (s + 0.02 * e, 0.1 * side), (s - 0.1 * e, 0.7 * side), (s - 0.02 * e, 1.25 * side), (s + 0.16 * e, 1.75 * side), (s + 0.2 * e, 2.1 * side)], [w * 0.1, w * 0.85, w * 1.15, w, w * 0.7, w * 0.15]
                else:
                    L, H = [(s + 0.12 * e, 2.1 * side), (s + 0.12 * e, 1.7 * side), (s, 1.25 * side), (s - 0.02 * e, 0.8 * side), (s + 0.16 * e, 0.45 * side), (s + 0.4 * e, 0.5 * side), (s + 0.42 * e, 0.75 * side), (s + 0.3 * e, 0.84 * side)], [w * 0.15, w * 0.8, w * 1.1, w, w * 0.8, w * 0.7, w * 0.6, w * 0.3]
                W.stroke(k, f"flame{n}{side}", L, H, flame, bone, per=8)
            n += 1; s += e
    return W


def rapanel(src, out):
    k = Kit(src, coat="skin")
    k.add("foot", s_.foot(AT, [(268, 285), (330, 190), (430, 85), (560, -15), (690, -110), (822, -205)], [128, 150, 152, 144, 122, 76, 11], [110, 196, 206, 172, 118, 56, 13], hem=26, wave=0.085, waves=6, lift=22, flare=1.35), BLUE, "body")
    face = unit(*(TOWARD * 0.86 - RIGHT * 0.5)); side = np.cross(UP, face)
    rows = [((330, 730, 170), 88, 102, 140), ((308, 670, 194), 86, 92, 120), ((288, 600, 212), 80, 82, 98), ((272, 530, 222), 78, 76, 84), ((268, 484, 222), 74, 70, 74)]
    k.add("neck", s_.grounded(m.loft([(AT(*p), w * U, f * U, b * U) for p, w, f, b in rows], -face, side=side, seg=30), 6 * U), BLUE, "head")
    k.add("head", ell(AT(268, 480, 226), (80 * U, 80 * U, 68 * U)), BLUE, "head"); k.add("muzzle", ell(AT(246, 500, 268), (62 * U, 48 * U, 36 * U)), BLUE, "head")
    k.add("feelerL", tube(AT.line([(202, 498, 262), (176, 522, 274), (158, 546, 278)]), np.array([16, 11, 13]) * U), BLUE, "head"); k.add("feelerR", tube(AT.line([(282, 502, 300), (298, 530, 316), (302, 562, 318)]), np.array([16, 11, 13]) * U), BLUE, "head")
    s_.stalk(k, AT, "stalkL", [(232, 436, 236), (212, 392, 242), (192, 346, 246), (180, 316, 248)], [27, 16, 13, 14], BLUE, "head"); s_.stalk(k, AT, "stalkR", [(306, 436, 222), (314, 384, 224), (318, 334, 224), (320, 306, 224)], [27, 16, 13, 14], BLUE, "head")
    balls = [(AT(176, 304, 249), 31 * U, TOWARD * 0.95 - RIGHT * 0.25, "head", -1), (AT(320, 292, 224), 32 * U, TOWARD * 0.97 - RIGHT * 0.2, "head", 1)]
    for i, (c, r, d, b, s) in enumerate(balls):
        k.add(f"ball{i}", ell(c, (r, r, r)), BLUE, b)
    EDGE = [(334, 548), (346, 610), (356, 668), (384, 706), (430, 738)]; FAR = [(206, 560), (210, 640), (218, 710), (214, 770)]
    s_.folds(k, s_.skin_tree(k, 0.005), AT, [EDGE], 13, HEM, "body", sink=0.35)
    k.parts = [dict(p, V=p["V"] + RIGHT * 16 * U * smoothstep(620, 560, AT.back(p["V"])[1])[:, None]) if p["bone"] == "head" else p for p in k.parts]      # the head carried a little nearer the shell than the picture has it, for the cell
    balls = [(c + RIGHT * 16 * U, *b) for c, *b in balls]; W = whelk(k, AT, (640, 510, -60), 360, 197)

    def skin(P, C):
        px, py, t = AT.back(P); px = px - 16 * smoothstep(620, 560, py); C = flat(BLUE, len(P)); C = mix(C, BLUELT, smoothstep(500, 420, py) * 0.7)
        mid = np.interp(py, [480, 600, 670, 805], [268, 288, 308, 350]); tm = np.interp(py, [480, 600, 805], [222, 212, 150]); x, f = px - mid, t - tm; ang = np.degrees(np.arctan2(x * 0.86 + f * 0.5, f * 0.86 - x * 0.5)); line = np.interp(py, [540, 640, 720, 805], [66, 66, 74, 92])
        near = smoothstep(150, 135, np.hypot(x, f) - np.maximum(py - 640, 0) * 1.2); throat = near * smoothstep(4, -4, np.abs(ang) - line) * smoothstep(532, 544, py); C = mix(C, SLATE, throat); C = mix(C, SLATEDK, throat * smoothstep(720, 800, py) * 0.6)
        rim = near * smoothstep(8, 5, np.abs(np.abs(ang) - line - 5)) * smoothstep(540, 560, py); hem = smoothstep(26, 21, AT.floor - py) * (1 - throat); C = mix(C, HEM, np.maximum(rim, hem) * 0.9)
        d = np.linalg.norm(P - W.c, axis=1) / U; return mix(C, BLUEDK, smoothstep(390, 300, d) * 0.8 * (1 - throat) * smoothstep(400, 450, px))
    m.build(k, skin, voxel=0.0034, smooth=5, band=0.004, wband=0.03)
    tree = m.tree_of(k.surfaces[k.name][:2])
    brush(k, tree, AT, "mouth", [(220, 518), (242, 526), (266, 526), (288, 518)], [2.4, 4.8, 4.8, 2.4], "#2C3440", "head", surface="skin", lift=0.0008)
    for i, (x, y, r) in enumerate(((452, 690, 13), (478, 670, 8), (424, 640, 9), (366, 470, 0), (540, 756, 9))):
        if r:
            s_.stamp(k, tree, AT, f"dot{i}", s_.c_.oval((x, y), (r * 1.25, r), 18, -20), BLUEDK, "body", centre=(x, y), rings=2, surface="skin", lift=0.0008)
    m.build(k, None, name="marks")
    s_.globes(k, balls, s_.dot_eye(pupil=(0.46, 0.56), white="#F7F4EC", ink=INK), BLUELT, INK)
    k.export(out)


if __name__ == "__main__":
    rapanel(*args())
