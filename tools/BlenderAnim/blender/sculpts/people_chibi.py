# The chibi people's files (style guide, "Characters from files"): one build's body, face, hair cuts, hats, garments
# and things held, each a piece of zones on the engine's skeleton for the build.
#   blender --background --factory-startup --python sculpts/people_chibi.py -- <Kid|Adult|Little|Elder> <out.glb> [only,pieces]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from peoplekit import People, E, Box, T, lathe, rounded, opening, strip, flat_top, pocket_edge, torus, cone, V, P, A, W, K, STRIPE, SHADE, THIRD, inside, smoothstep, unit

argv = sys.argv[sys.argv.index("--") + 1:]
build, out = argv[0], argv[1]
only = set(argv[2].split(",")) if len(argv) > 2 else None

pp = People(build)
f = pp.f
H = V(f["HeadC"]); R = f["HeadR"]
HIP, WAIST, CHEST, NECK = f["HipY"], f["WaistY"], f["ChestY"], f["NeckY"]
SH, EL, WR = V(f["Shoulder"]), V(f["Elbow"]), V(f["Wrist"])
LT, KN, AN = V(f["LegTop"]), V(f["Knee"]), V(f["Ankle"])
TW, TD, AR, LR = f["TorsoW"], f["TorsoD"], f["ArmR"], f["LegR"]
EYE_Y = H[1] - f["EyeDrop"]; EYE_X = f["EyeHalf"]
ADULT = build in ("Adult", "Elder")
PALM = WR + (WR - EL) / np.linalg.norm(WR - EL) * 0.044
MIR = np.array([-1.0, 1, 1])
OFF = 0.014                      # how far a garment stands off the body
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_wear
mk = people_wear.Wear(pp, dict(PALM=PALM, WR=WR, EL=EL, SH=SH, AN=AN, KN=KN, LT=LT, TW=TW, TD=TD, AR=AR, LR=LR, HIP=HIP, WAIST=WAIST, CHEST=CHEST, NECK=NECK, OFF=OFF, ADULT=ADULT))


def want(name):
    return only is None or any(name == o or name.startswith(o + ".") or o.startswith(name + ".") for o in only)


def lerp(a, b, t):
    return a + (b - a) * t


def head_dir(az, el):
    """A direction from the head's middle: az round from the front toward the character's left, el up, in radians."""
    return np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])


def on_head(az, el, r=1.0):
    return H + head_dir(az, el) * R * r


def piece(name, tint, hides="", **kw):
    pp.piece(name, tint, hides, **kw)


# ---------------------------------------------------------------------------------------------------------------- body
def chin(Vb):
    # The unit sphere in Blender's axes (z up, -y front): narrower below, the jaw a little forward
    Vb = Vb.copy()
    low = np.clip(-Vb[:, 2], 0, 1)
    Vb[:, 0] *= 1 - 0.07 * low ** 2
    Vb[:, 1] -= 0.03 * low
    return Vb


if want("body"):
    pp.add("skull", E(H, (R, R * 0.95, R * 0.95), deform=chin, sub=4), P, "head")
    pp.add("cheeks", E(H + (0, -R * 0.24, R * 0.18), (R * 0.83, R * 0.62, R * 0.76)), P, "head")
    pp.add("nose", E((0, EYE_Y - 0.055, H[2] + R * 0.93), (0.017, 0.014, 0.014)), P, "head")
    pp.add("ear", E(H + (R * 0.97, -R * 0.1, -0.005), (0.03, 0.048, 0.034)), P, "head", mirror=True)
    pp.add("neck", T([(0, NECK - 0.07, 0), (0, NECK + 0.05, 0.004)], [0.05, 0.048]), P, "head")
    # The ears' hollows, a shade of the skin
    pp.paint(lambda Q: inside(np.hypot((np.abs(Q[:, 0]) - R * 1.0) / 0.02, (Q[:, 1] - (H[1] - R * 0.1)) / 0.03) - 1, 0.3)
             * (np.abs(Q[:, 0]) > R * 0.96), SHADE, on=["ear"])
    piece("body.head", "skin", voxel=0.011)

    pp.add("chest", E((0, lerp(WAIST, NECK, 0.52), 0), (TW * 0.95, (NECK - WAIST) * 0.66, TD * 0.95)), P, "spine")
    pp.add("belly", E((0, WAIST - 0.01, 0.004), (TW * 0.9, (WAIST - HIP) * 0.9, TD * 0.95)), P, "spine")
    pp.add("hips", E((0, HIP + 0.035, 0), (TW * 0.92, 0.075, TD * 0.95)), W, "hips")
    piece("body.torso", "skin")

    pp.add("upper", T([SH, EL], [AR * 0.92, AR * 0.86]), P, "upperArm.{s}", mirror=True)
    pp.add("fore", T([EL, WR], [AR * 0.86, AR * 0.8]), P, "foreArm.{s}", mirror=True)
    piece("body.arms", "skin")
    mk.hand()
    piece("body.hands", "skin", voxel=0.0048, smooth=2)

    pp.add("thigh", T([LT, lerp(LT, KN, 0.5), KN], [LR * 0.98, LR * 0.92, LR * 0.76]), P, "thigh.{s}", mirror=True)
    pp.add("shin", T([KN, lerp(KN, AN, 0.35) + (0, 0, -0.006), AN + (0, 0.01, 0)], [LR * 0.76, LR * 0.82, LR * 0.58]), P, "shin.{s}", mirror=True)
    piece("body.legs", "skin")
    pp.add("foot", E((AN[0], 0.034, 0.03), (0.046, 0.034, 0.08)), P, "foot.{s}", mirror=True)
    pp.add("ankle", T([AN + (0, 0.02, 0), (AN[0], 0.04, 0.0)], [LR * 0.72, 0.04]), P, "foot.{s}", mirror=True)
    piece("body.feet", "skin")

# ---------------------------------------------------------------------------------------------------------------- face
# Everything of the face is a patch on the head's surface, cast from the front
EW, EH = (0.038, 0.055) if ADULT else (0.046, 0.066)
EYE_Y -= 0.012


def face_n(x, y):
    """The way a patch at (x, y) of the face looks out: mostly forward, a little with the head's round."""
    return unit(x * 0.55, (y - H[1]) * 0.3, R)


def face_c(x, y):
    return (x, y, H[2] + R * 0.9)


def patch(x, y, half, zone, turn=0.0, both=True, **kw):
    """A patch on the face at (x, y), turned by an angle (positive lifts its outer end), on both sides."""
    up = (-math.sin(turn), math.cos(turn), 0)
    pp.decal(face_c(x, y), face_n(x, y), half, zone, up=up, mirror=both and x != 0, **kw)


def arc(x, y, w, h, thick, zone, steps=5, both=True, eps=0.005):
    """A curved line on the face: w across, h how far its middle stands above its ends (below, if negative)."""
    for i in range(steps):
        t0, t1 = -1 + 2 * i / steps, -1 + 2 * (i + 1) / steps
        tm = (t0 + t1) / 2
        dy0, dy1 = h * (1 - t0 * t0), h * (1 - t1 * t1)
        turn = math.atan2(dy1 - dy0, (t1 - t0) * w)
        seg = math.hypot(dy1 - dy0, (t1 - t0) * w) / 2 + thick * 0.6
        patch(x + tm * w, y + h * (1 - tm * tm), (seg, thick), zone, turn=turn, both=both, rings=2, segs=10, eps=eps)


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_eyes
from sculptkit import polygon


def eye_open(wide=False):
    """An eye a side (people_eyes): a chibi face's are tall, the iris most of them."""
    k = 1.1 if wide else 1.0
    shape = dict(up=0.86 if wide else 0.76, low=0.86, lift=0.05, square=2.3)
    for side in (1, -1):
        colour, ring = people_eyes.eye(side, shape, iris=(0.66, 0.74) if wide else (0.74, 0.80), at=(-0.03, 0.0), lash=(0.12, 0.09), wing=(1.1, 0.34),
                                       light=((-0.27, 0.30, 0.21, 0.19), (0.26, -0.34, 0.1, 0.09)))
        patch(side * EYE_X, EYE_Y, (EW * k * 1.12, EH * k * 1.02), colour, both=False, rings=30, segs=96, outline=ring)


def tapered(x, y, half, zone, turn, **kw):
    """A stroke that is full at its inner end and runs out to a point at its outer."""
    patch(x, y, half, zone, turn=turn, outline=polygon([(-1, -0.35), (-0.94, 0.55), (-0.5, 0.9), (0.15, 0.85), (1, 0.05), (0.1, -0.15), (-0.5, -0.5)]), mirror_outline=True, rings=4, segs=40, **kw)


if want("face"):
    S = "body.head"
    eye_open(); piece("face.eyes.open", "eyes", surface=S)
    eye_open(True); piece("face.eyes.wide", "eyes", surface=S)
    arc(EYE_X, EYE_Y - EH * 0.2, EW * 1.0, -EH * 0.34, 0.0052, K, steps=9)       # shut: the lid down, its line curving under
    piece("face.eyes.shut", "eyes", surface=S)

    # Lashes, for the looks that have them: two ticks at each eye's outer corner
    for nm, k, dy in (("open", 1.0, 0.0), ("wide", 1.12, 0.0), ("shut", 1.0, -EH * 0.5)):
        tapered(EYE_X + EW * k * 1.16, EYE_Y + EH * k * 0.46 + dy, (0.015, 0.005), K, 0.55, eps=0.006)
        tapered(EYE_X + EW * k * 1.02, EYE_Y + EH * k * 0.70 + dy, (0.013, 0.0045), K, 0.85, eps=0.006)
        piece("face.lashes." + nm, "eyes", surface=S)

    BY = EYE_Y + EH + 0.022
    brows = {"Neutral": (0.0, -0.06), "Happy": (0.006, 0.05), "Surprised": (0.016, 0.0), "Sad": (0.0, -0.32), "Angry": (-0.006, 0.38)}
    for nm, (lift, turn) in brows.items():
        tapered(EYE_X + 0.004, BY + lift, (EW * 1.05, 0.0078), P * 0.7 + SHADE * 0.3, turn, eps=0.005)
        piece("face.brows." + nm, "brows", surface=S)

    MY = EYE_Y - EH - 0.036
    LIP, DARK_MOUTH, TONGUE = "#96404A", "#5A2630", "#E88A8E"
    arc(0, MY - 0.004, 0.022, -0.006, 0.0032, LIP, steps=7, both=False)
    piece("face.mouth.Neutral", "", colours="true", surface=S)
    arc(0, MY + 0.004, 0.034, -0.016, 0.0036, LIP, steps=9, both=False)
    piece("face.mouth.Happy", "", colours="true", surface=S)
    patch(0, MY - 0.004, (0.014, 0.017), DARK_MOUTH, both=False, rings=4, segs=16)
    piece("face.mouth.Surprised", "", colours="true", surface=S)
    arc(0, MY - 0.012, 0.024, 0.01, 0.0034, LIP, steps=7, both=False)
    piece("face.mouth.Sad", "", colours="true", surface=S)
    arc(0, MY - 0.01, 0.02, 0.005, 0.0036, LIP, steps=7, both=False)
    piece("face.mouth.Angry", "", colours="true", surface=S)
    patch(0, MY - 0.004, (0.024, 0.02), DARK_MOUTH, both=False, rings=5, segs=18)
    patch(0, MY - 0.014, (0.014, 0.008), TONGUE, both=False, rings=3, segs=12, eps=0.007)
    piece("face.mouth.open", "", colours="true", surface=S)

    patch(EYE_X + 0.05, EYE_Y - EH * 0.95, (0.034, 0.016), P, rings=4, segs=18, eps=0.003)
    piece("face.Blush", "blush", surface=S)

    # What grows on the face, in the hair's colour
    pp.add("stache", E((0.045, EYE_Y - 0.088, H[2] + R * 0.9), (0.05, 0.022, 0.026), roll=-0.28), P, "head", fuse=False, mirror=True)
    piece("face.Mustache", "hair")
    pp.add("beard", E(H + (0, -R * 0.84, R * 0.34), (R * 0.72, R * 0.3, R * 0.58)), P, "head")
    pp.add("burn", T([H + (R * 0.9, -R * 0.08, R * 0.08), H + (R * 0.64, -R * 0.78, R * 0.4)], [0.05, 0.06]), P, "head", mirror=True)
    piece("face.Beard", "hair")
    pp.add("brow", E((EYE_X, EYE_Y + 0.07, H[2] + R * 0.86), (0.05, 0.017, 0.024), roll=0.12), P, "head", fuse=False, mirror=True)
    piece("face.BushyBrows", "hair")
    # Glasses: a rim round each eye, a bridge and the arms back to the ears
    GZ = H[2] + R * 0.97
    pp.add("rim", torus((EYE_X, EYE_Y, GZ), 0.046, 0.006, pitch=math.pi / 2, seg=18, ring=6), P, "head", fuse=False, mirror=True)
    pp.add("bridge", T([(-EYE_X + 0.046, EYE_Y, GZ), (EYE_X - 0.046, EYE_Y, GZ)], [0.005, 0.005], seg=6, per=1), P, "head", fuse=False)
    pp.add("arm", T([(EYE_X + 0.046, EYE_Y, GZ), (R * 0.98, EYE_Y + 0.01, H[2] + 0.02)], [0.005, 0.005], seg=6, per=2), P, "head", fuse=False, mirror=True)
    piece("face.Glasses", "glasses")

# ---------------------------------------------------------------------------------------------------------------- hair
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_hair

HC = H + (0, 0.02, -0.02)        # the hair's middle, a little up and back of the head's


def cap(k=1.05, low=0.5, wide=1.25, ear=-0.12, nape=-0.62, top=None, c=None, r=None, name="shell"):
    """
    The hair's cap over the skull: a ball whose points over the face (up to `low` of the radius above the middle and
    `wide` radians to each side), under the line from the ears (`ear`) down to the nape, and above `top` when given,
    are drawn in under the skin, so the hairline is the cap's own smooth edge.
    """
    def deform(Vb):
        Vb = Vb.copy()
        az = np.abs(np.arctan2(Vb[:, 0], -Vb[:, 1]))
        el = Vb[:, 2]
        face = (az < wide) & (el < low - 0.14 * (az / wide) ** 2)
        under = el < ear + (nape - ear) * np.clip((az - wide) / (math.pi - wide), 0, 1)
        gone = face | under
        if top is not None:
            gone |= el > top
        Vb[gone] *= 0.72
        return Vb
    rr = r if r is not None else (R * k, R * k * 0.97, R * k)
    pp.add(name, E(HC if c is None else c, rr, deform=deform, sub=5), P, "head")


def hair(cut, hatted):
    if people_hair.make(cut, pp, H, R, hatted, NECK, K):
        root = H + (R * 0.88, -R * 0.42, -R * 0.02)
        sh = V((0.175, NECK + 0.025, 0.11)); end = V((0.165, CHEST - 0.045, TD + 0.045))
        pp.add("plait", T([root, sh], [0.05, 0.042], seg=12), P * 0.6 + SHADE * 0.4, "head", fuse=False, mirror=True)
        for i in range(4):
            at = lerp(sh, end, (i + 0.5) / 4)
            pp.add(f"bead{i}", E(at, (0.04, np.linalg.norm(end - sh) / 4 * 0.62, 0.034)), P, "head", fuse=False, mirror=True)
        pp.add("tie", E(end + (0, -0.012, 0), (0.026,) * 3, sub=3), W, "head", fuse=False, mirror=True)
        pp.add("tuft", cone(end + (0, -0.03, 0), end + (0, -0.07, 0), 0.026, 0.008), P, "head", fuse=False, mirror=True)

CUTS = ["Short", "Spiky", "Long", "Swept", "Afro", "Bun", "Braids", "Bunches", "Bowl", "Ponytail", "Curls", "Bald"]
for cut in CUTS:
    for hatted in (False, True):
        if hatted and cut in ("Bowl", "Bald"):
            continue                 # the same under a hat: the reader takes the plain piece
        name = f"hair.{cut}" + (".hat" if hatted else "")
        if not want(name):
            continue
        hair(cut, hatted)
        piece(name, "hair", voxel=0.012, smooth=7)

# ---------------------------------------------------------------------------------------------------------------- hats
def hat(kind):
    add = lambda name, shape, zone, bone="head": pp.add(name, shape, zone, bone, fuse=False)
    if kind == "Beret":
        at = H + (0, R * 0.84, -0.035)
        add("crown", lathe(at, rounded([(R * 0.6, -R * 0.3), (R * 1.0, -R * 0.22), (R * 1.16, -R * 0.02), (R * 1.08, R * 0.2), (R * 0.7, R * 0.38), (R * 0.25, R * 0.45)]),
                           pitch=-0.2, sz=0.95, seg=32), P)
        add("band", torus(at + (0, -R * 0.26, 0.012), R * 0.98, 0.03, pitch=-0.2), A)
        add("stalk", cone(at + (0, R * 0.38, -0.012), at + (0, R * 0.56, -0.03), 0.022, 0.014), SHADE)
    elif kind == "Cap":
        at = H + (0, R * 0.36, -0.015)
        add("crown", lathe(at, rounded([(R * 1.09, 0), (R * 1.11, R * 0.2), (R * 1.0, R * 0.52), (R * 0.62, R * 0.78), (R * 0.2, R * 0.86)]), pitch=-0.12, seg=32), P)
        add("peak", E(H + (0, R * 0.45, R * 1.1), (R * 0.78, 0.02, R * 0.6), pitch=0.2), A)
        add("button", E(at + (0, R * 0.87, -0.03), (0.024, 0.014, 0.024), sub=2), SHADE)
    elif kind == "Fedora":
        at = H + (0, R * 0.3, -0.015)
        add("crown", lathe(at, rounded([(R * 1.08, 0), (R * 1.06, R * 0.5), (R * 0.9, R * 0.86), (R * 0.5, R * 0.95), (R * 0.2, R * 0.9)]), pitch=-0.1, seg=32), P)
        add("brim", lathe(at + (0, -R * 0.06, 0), [(R * 0.9, -0.012), (R * 1.45, -0.014), (R * 1.5, 0.004), (R * 0.9, 0.014)], pitch=-0.1, sz=0.93), P)
        add("band", torus(at + (0, R * 0.12, 0), R * 1.08, 0.028, pitch=-0.1), A)
    elif kind == "Cowboy":
        at = H + (0, R * 0.38, -0.015)
        add("crown", lathe(at, rounded([(R * 1.05, 0), (R * 1.0, R * 0.55), (R * 0.82, R * 0.92), (R * 0.4, R * 0.86), (R * 0.1, R * 0.74)]), pitch=-0.08, sz=1.05, seg=32), P)
        def curl(Vb):
            Vb = Vb.copy(); Vb[:, 2] += 0.9 * np.abs(Vb[:, 0]) ** 3; return Vb
        add("brim", E(at + (0, -R * 0.02, 0), (R * 1.62, R * 0.3, R * 1.38), deform=lambda Vb: curl(Vb * np.array([1, 1, 0.16])), sub=4), P)
        add("band", torus(at + (0, R * 0.1, 0), R * 1.05, 0.026, pitch=-0.08, sz=1.05), A)
    elif kind == "WideHat":
        at = H + (0, R * 0.42, -0.02)
        add("crown", lathe(at, rounded([(R * 1.08, 0), (R * 1.09, R * 0.3), (R * 0.92, R * 0.66), (R * 0.5, R * 0.88), (R * 0.15, R * 0.92)]), pitch=-0.14, seg=32), P)
        add("brim", lathe(at + (0, -R * 0.04, 0), [(R * 0.9, -0.01), (R * 1.6, -0.012), (R * 1.64, 0.004), (R * 0.9, 0.014)], pitch=-0.14, sz=0.96), P)
        add("band", torus(at + (0, R * 0.08, 0), R * 1.09, 0.028, pitch=-0.14), A)
    elif kind == "FlatCap":
        # Low and wide, higher behind, drawn down over the front onto a short stiff peak in the band's colour
        at = H + (0, R * 0.7, -R * 0.02)
        def flat(Vb):
            Vb = Vb.copy()
            front, up = np.clip(-Vb[:, 1], 0, 1), np.clip(Vb[:, 2], 0, 1)
            Vb[:, 2] -= 0.16 * up ** 2 + 0.34 * front ** 2 * up
            Vb[:, 2] = np.maximum(Vb[:, 2], -0.5)
            return Vb
        add("crown", E(at, (R * 1.2, R * 0.66, R * 1.26), pitch=0.08, deform=flat, sub=4), P)
        add("edge", torus(H + (0, R * 0.4, -R * 0.01), R * 1.06, 0.022, pitch=0.1, sz=1.03), SHADE)
        add("peak", E(H + (0, R * 0.4, R * 1.1), (R * 0.8, 0.026, R * 0.42), pitch=0.34), A)
        add("button", E(H + (0, R * 1.26, -R * 0.06), (0.028, 0.014, 0.028), pitch=0.08, sub=2), A)
    elif kind == "Helmet":
        at = H + (0, R * 0.5, -R * 0.06)
        def half(Vb):
            Vb = Vb.copy(); Vb[:, 2] = np.maximum(Vb[:, 2], -0.35); return Vb
        add("shell", E(at, (R * 1.2, R * 0.8, R * 1.28), pitch=-0.12, deform=half, sub=4), P)
        add("stripe", E(at + (0, R * 0.02, 0), (R * 0.17, R * 0.815, R * 1.3), pitch=-0.12, deform=half, sub=3), A)
        add("peak", E(H + (0, R * 0.36, R * 1.12), (R * 0.62, 0.02, R * 0.3), pitch=0.18), P)
    elif kind == "HardHat":
        at = H + (0, R * 0.55, -R * 0.02)
        def half(Vb):
            Vb = Vb.copy(); Vb[:, 2] = np.maximum(Vb[:, 2], -0.3); return Vb
        add("crown", E(at, (R * 1.14, R * 0.82, R * 1.18), deform=half, sub=4), P)
        add("brim", lathe(H + (0, R * 0.3, 0), [(R * 0.9, -0.012), (R * 1.42, -0.012), (R * 1.44, 0.006), (R * 0.9, 0.014)], sz=0.96), P)
        add("ridge", E(at + (0, R * 0.02, 0), (R * 0.12, R * 0.84, R * 1.16), deform=half, sub=3), A)
    elif kind == "Beanie":
        at = H + (0, R * 0.5, -R * 0.06)
        def half(Vb):
            Vb = Vb.copy(); Vb[:, 2] = np.maximum(Vb[:, 2], -0.3); return Vb
        add("crown", E(at, (R * 1.16, R * 0.86, R * 1.2), pitch=-0.15, deform=half, sub=4), P)
        add("cuff", torus(H + (0, R * 0.3, -R * 0.04), R * 1.1, 0.045, pitch=-0.15), A)
        add("pompom", E(at + (0, R * 0.9, -R * 0.14), (R * 0.22,) * 3), A)
    elif kind == "Bandana":
        at = H + (0, R * 0.42, -R * 0.08)
        def half(Vb):
            Vb = Vb.copy(); Vb[:, 2] = np.maximum(Vb[:, 2], -0.2); return Vb
        add("cloth", E(at, (R * 1.14, R * 0.86, R * 1.18), deform=half, sub=4), P)
        knot = H + (0, R * 0.2, -R * 1.2)
        add("knot", E(knot, (R * 0.17,) * 3, sub=2), A)
        for s in (1, -1):
            add(f"tail{s}", cone(knot, knot + (s * R * 0.28, -R * 0.55, -R * 0.25), 0.032, 0.02), A, "hair")
    elif kind == "Headband":
        add("band", torus(H + (0, R * 0.38, -R * 0.02), R * 1.1, 0.032, pitch=0.18), P)
        knot = H + (0, R * 0.62, -R * 1.14)
        add("knot", E(knot, (R * 0.13,) * 3, sub=2), A)
        for s in (1, -1):
            add(f"tail{s}", cone(knot, knot + (s * R * 0.22, -R * 0.7, -R * 0.3), 0.03, 0.018), A, "hair")
    elif kind == "Visor":
        add("band", torus(H + (0, R * 0.4, -R * 0.02), R * 1.1, 0.03, pitch=0.15), A)
        add("peak", E(H + (0, R * 0.36, R * 1.12), (R * 0.72, 0.02, R * 0.44), pitch=0.22), P)
    elif kind == "NurseCap":
        at = H + (0, R * 1.14, R * 0.42)
        add("cap", Box(at, (R * 0.52, 0.075, 0.04), pitch=-0.3), P)
        front = at + (0, 0.004, 0.036)
        add("crossV", Box(front, (0.014, 0.038, 0.012), pitch=-0.3, sub=2), A)
        add("crossH", Box(front, (0.038, 0.014, 0.012), pitch=-0.3, sub=2), A)
    elif kind == "Bow":
        normal = unit(0, 0.78, -0.62)
        knot = H + normal * R * 1.2
        for s in (1, -1):
            add(f"loop{s}", E(knot + (s * R * 0.44, R * 0.06, R * 0.08), (R * 0.42, R * 0.25, R * 0.12), pitch=0.9, roll=s * 0.35), P)
            add(f"tail{s}", cone(knot, knot + (s * R * 0.28, -R * 0.55, -R * 0.42), 0.034, 0.022), A)
        add("knot", E(knot + normal * R * 0.1, (R * 0.2, R * 0.2, R * 0.15), pitch=0.9, sub=2), A)
    elif kind == "Mask":
        c = H + (0, R * 0.12, -R * 0.12)
        cap(low=0.42, wide=1.05, ear=-0.75, nape=-0.9, c=c, r=(R * 1.12, R * 1.08, R * 1.06), name="hood")
        for i in range(7):
            a0, a1 = 0.62 - i * (2.6 / 7), 0.62 - (i + 1) * (2.6 / 7)
            p0 = c + (0, math.cos(a0) * R * 1.08, math.sin(a0) * R * 1.06)
            p1 = c + (0, math.cos(a1) * R * 1.08, math.sin(a1) * R * 1.06)
            pp.add(f"crest{i}", T([p0, p1], [0.04, 0.04], seg=8, per=1), A, "head", fuse=False)
    return None


HATS = ["Beret", "Cap", "NurseCap", "Bow", "Mask", "Fedora", "Helmet", "HardHat", "Beanie", "Bandana", "Headband", "Cowboy", "Visor", "WideHat", "FlatCap"]
for kind in HATS:
    if want("hat." + kind):
        piece("hat." + kind, "hat", cut=hat(kind))

# ---------------------------------------------------------------------------------------------------------------- tops
CH_C = V((0, lerp(WAIST, NECK, 0.52), 0)); CH_R = V((TW * 0.95, (NECK - WAIST) * 0.66, TD * 0.95))


def torso_shell(hem_y, flare=0.0, name="body"):
    """A garment's body: over the chest and down to its hem (flared out by `flare` there)."""
    pp.add(name + "chest", E(CH_C, CH_R + OFF), P, "spine")
    pp.add(name + "waist", E((0, WAIST - 0.01, 0.004), (TW * 0.9 + OFF, (WAIST - HIP) * 0.9, TD * 0.95 + OFF)), P, "spine")
    low = min(hem_y, HIP + 0.02)
    pp.add(name + "hem", lathe((0, 0, 0), [(TW * 0.98 + OFF + flare, low), (TW * 0.96 + OFF + flare * 0.5, lerp(low, WAIST, 0.5)), (TW * 0.9 + OFF, WAIST)],
                               sz=(TD + OFF) / (TW + OFF), seg=20), P, "hips")


def sleeves(to=1.0, r=1.14, name="sleeve"):
    """Sleeves from the shoulder: to 1 at the wrist, shorter as a share of the upper arm when under 0.5."""
    if to <= 0.5:
        end = lerp(SH, EL, to * 2 * 0.62)
        pp.add(name, T([SH, end], [AR * r, AR * r * 1.02]), P, "upperArm.{s}", mirror=True)
        return
    # Only the shoulder is fused with the body: fused further down, a sleeve grew into the coat's side and tore out of it as the arm moved
    pp.add(name + "U", T([SH, lerp(SH, EL, 0.55)], [AR * r, AR * r * 0.96]), P, "upperArm.{s}", mirror=True)
    pp.add(name + "E", T([lerp(SH, EL, 0.2), lerp(SH, EL, 0.6), EL], [AR * r * 0.86, AR * r * 0.985, AR * r * 0.95], seg=20, per=4), P, "upperArm.{s}", mirror=True, fuse=False)
    pp.add(name + "F", T([EL, lerp(EL, WR, 0.93)], [AR * r * 0.95, AR * r * 0.92], seg=20, per=4), P, "foreArm.{s}", mirror=True, fuse=False)


def stripes_on(parts, period=0.062, lo=HIP, hi=NECK):
    pp.paint(lambda Q: inside(np.sin((Q[:, 1] - lo) * 2 * math.pi / period) * 0.01 + 0.002, 0.003) * (Q[:, 1] > lo) * (Q[:, 1] < hi),
             STRIPE, on=parts)


if want("top.Shirt"):
    torso_shell(HIP + 0.03)
    sleeves(1.0, 1.1)
    stripes_on(["bodychest", "bodywaist", "bodyhem", "sleeve"])
    mk.hem(HIP + 0.037, h=0.009, t=0.004); mk.cuff(AR * 1.1 * 0.9, h=0.012, t=0.0065)
    piece("top.Shirt", "top", "torso,arms")
if want("top.Tee"):
    torso_shell(HIP + 0.03)
    sleeves(0.5, 1.16)
    stripes_on(["bodychest", "bodywaist", "bodyhem", "sleeve"])
    mk.neckband(A); mk.hem(HIP + 0.037, h=0.008, t=0.004)
    e = lerp(SH, EL, 0.62); mk.loop(e, AR * 1.17, AR * 1.17, 0.008, 0.006, A, "upperArm.{s}", tilt=EL - SH, mirror=True, seg=22)
    piece("top.Tee", "top", "torso")
if want("top.Jacket"):
    torso_shell(HIP + 0.015)
    sleeves(1.0, 1.2)
    # A ribbed band at the hem and the cuffs, a stand collar, a zip down the front with its pull and two slanted pockets
    mk.hem(HIP + 0.036, h=0.021, t=0.009, n=30); mk.cuff(AR * 1.2 * 0.86, h=0.017, t=0.009, n=14); mk.loop((0, NECK - 0.003, 0.0), 0.073, 0.066, 0.02, 0.009, P, "spine", tilt=(0, 1, 0.16)); mk.loop((0, NECK + 0.013, 0.003), 0.0735, 0.0665, 0.005, 0.0098, A, "spine", tilt=(0, 1, 0.16))
    ys = np.linspace(NECK - 0.03, HIP + 0.02, 9); mk.add(strip([(0, y, mk.front(0, y) + 0.0025) for y in ys], [0.0062] * 9, 0.007), A, "spine"); mk.add(E((0, CHEST + 0.004, mk.front(0, CHEST) + 0.006), (0.007, 0.014, 0.005), sub=2), W, "spine")
    mk.plate([(TW * 0.44, WAIST + 0.016), (TW * 0.8, WAIST - 0.012), (TW * 0.8, WAIST - 0.026), (TW * 0.44, WAIST + 0.002)], 0.005, SHADE, "spine", mirror=True)
    piece("top.Jacket", "top", "torso,arms")
if want("top.Hoodie"):
    # A pullover for a hood (extra.Hood): roomier than a shirt, a ribbed hem and cuffs, a pocket across the front
    torso_shell(HIP + 0.015)
    sleeves(1.0, 1.2)
    mk.hem(HIP + 0.034, h=0.02, t=0.009, n=30); mk.cuff(AR * 1.2 * 0.86, h=0.017, t=0.009, n=14)
    pp.paint(lambda Q: pocket_edge(Q, WAIST - 0.012, TW * 0.62, 0.032, 0.0035), SHADE, on=["body"])
    piece("top.Hoodie", "top", "torso,arms")
if want("top.ShortCoat"):
    # To the top of the thighs, wide enough at its hem for a skirt under it
    hem = lerp(LT, KN, 0.36)[1]
    torso_shell(HIP - 0.0, flare=0.012)
    pp.add("skirts", lathe((0, 0, 0), [(TW * 1.24 + OFF + 0.018, hem), (TW * 1.1 + OFF + 0.012, lerp(hem, HIP + 0.03, 0.55)), (TW * 0.98 + OFF + 0.01, HIP + 0.04)],
                           sz=(TD + OFF + 0.012) / (TW + OFF), seg=20), P, "skirt")
    sleeves(1.0, 1.24)
    pp.paint(lambda Q: inside(np.abs(Q[:, 0]) - 0.004, 0.002) * (Q[:, 2] > 0) * (Q[:, 1] < NECK - 0.03), SHADE, on=["body", "skirts"])
    pp.paint(lambda Q: inside(Q[:, 1] - (hem + 0.012), 0.003), SHADE, on=["skirts"])
    mk.cuff(AR * 1.24 * 0.95, h=0.019, t=0.0085, at=0.82); mk.pockets(TW * 0.68, HIP + 0.012, 0.03, 0.01, "hips"); mk.loop((0, NECK - 0.002, 0.0), 0.075, 0.067, 0.021, 0.010, SHADE, "spine", tilt=(0, 1, 0.18))
    piece("top.ShortCoat", "top", "torso,arms")
    pp.zip("top.ShortCoat", NECK - 0.03, hem + 0.008, 0.007, 0.005)
    piece("extra.Zip", "accent", surface="top.ShortCoat")
    pp.buttons("top.ShortCoat", 0.034, [CHEST + 0.0, WAIST - 0.012, HIP - 0.0], 0.0145)
    piece("extra.ShortButtons", "accent", surface="top.ShortCoat")
if want("top.Coat"):
    # To just over the knee, over any skirt and wide enough for shorts and trousers (Wanted leaves a skirt out under it)
    hem = KN[1] + 0.035
    torso_shell(HIP - 0.0, flare=0.012)
    pp.add("skirts", lathe((0, 0, 0), [(TW * 1.2 + OFF + 0.03, hem), (TW * 1.08 + OFF + 0.022, lerp(hem, HIP, 0.6)), (TW * 0.98 + OFF + 0.012, HIP + 0.03)],
                           sz=(TD + OFF + 0.012) / (TW + OFF), seg=20), P, "skirt")
    sleeves(1.0, 1.2)
    # The opening down the front, a dark line; the cuffs turned back
    pp.paint(lambda Q: inside(np.abs(Q[:, 0] - 0.004) - 0.004, 0.002) * (Q[:, 2] > 0) * (Q[:, 1] < NECK - 0.03), SHADE, on=["body", "skirts"])
    mk.cuff(AR * 1.2 * 0.97, h=0.021, t=0.0085, at=0.82); mk.loop((0, hem + 0.012, 0), TW * 1.2 + OFF + 0.03, (TW * 1.2 + OFF + 0.03) * (TD + OFF + 0.012) / (TW + OFF), 0.008, 0.005, SHADE, "skirt")
    mk.lapels(WAIST - 0.006); mk.pockets(TW * 0.72, HIP + 0.012, 0.03, 0.009, "hips")
    piece("top.Coat", "top", "torso,arms")
    # A coat worn open: the shirt in the accent colour between its two fronts, down to the waist
    low = WAIST - 0.02; mid = lerp(low, NECK - 0.012, 0.5); tall = (NECK - 0.012 - low) / 2
    pp.decal((0, mid - 0.006, 0.5), (0, 0, 1), (0.05, tall + 0.008), SHADE, outline=opening, rings=8, segs=36, eps=0.003)
    pp.decal((0, mid, 0.5), (0, 0, 1), (0.04, tall), A, outline=opening, rings=8, segs=36, eps=0.005)
    piece("extra.Front", "top", surface="top.Coat")
if want("top.Robe"):
    hem = AN[1] + 0.02
    torso_shell(HIP, flare=0.014)
    pp.add("skirts", lathe((0, 0, 0), [(TW * 1.25 + 0.04, hem), (TW * 1.12 + 0.03, lerp(hem, HIP, 0.5)), (TW * 0.98 + OFF + 0.014, HIP + 0.03)],
                           sz=0.82, seg=20), P, "skirt")
    sleeves(1.0, 1.35)
    pp.paint(lambda Q: inside(np.abs(Q[:, 0] - 0.004 - (NECK - Q[:, 1]) * 0.0) - 0.006, 0.002) * (Q[:, 2] > 0) * (Q[:, 1] < NECK - 0.03), A, on=["body", "skirts"])
    pp.paint(lambda Q: inside(np.abs(Q[:, 1] - WAIST) - 0.014, 0.003), A, on=["body"])                             # a sash
    piece("top.Robe", "top", "torso,arms,legs")
if want("top.Swimsuit"):
    pp.add("suit", E(CH_C + (0, -0.02, 0), CH_R * np.array([1, 0.8, 1]) + 0.006), P, "spine")
    pp.add("suitw", E((0, WAIST - 0.01, 0.004), (TW * 0.9 + 0.006, (WAIST - HIP) * 0.9, TD * 0.95 + 0.006)), P, "spine")
    piece("top.Swimsuit", "top", "")

# ---------------------------------------------------------------------------------------------------------------- bottoms
def seat(r=1.0):
    pp.add("seat", E((0, HIP + 0.035, 0), (TW * 0.94 * r + 0.008, 0.08, TD * 0.97 * r + 0.008)), P, "hips")


if want("bottoms.Trousers"):
    seat()
    pp.add("thigh", T([LT, lerp(LT, KN, 0.5), KN], [LR * 1.12, LR * 1.06, LR * 0.96]), P, "thigh.{s}", mirror=True)
    pp.add("shin", T([KN, lerp(KN, AN, 0.5), AN + (0, 0.022, 0)], [LR * 0.96, LR * 0.94, LR * 0.98]), P, "shin.{s}", mirror=True)
    mk.loop(AN + (0, 0.028, 0), LR * 1.0, LR * 1.03, 0.014, 0.0065, SHADE, "shin.{s}", mirror=True, seg=22)          # the hem turned up
    mk.loop((0, HIP + 0.092, 0.002), TW * 0.92, TD * 0.97, 0.011, 0.007, SHADE, "hips"); mk.add(E((0, HIP + 0.092, TD * 0.97 + 0.008), (0.015, 0.012, 0.006), sub=2), W, "hips")   # a belt and its buckle
    piece("bottoms.Trousers", "bottom", "legs")
if want("bottoms.Shorts"):
    seat()
    pp.add("leg", T([LT, lerp(LT, KN, 0.7)], [LR * 1.08, LR * 1.1]), P, "thigh.{s}", mirror=True)
    e = lerp(LT, KN, 0.7); mk.loop(e + (0, 0.004, 0), LR * 1.13, LR * 1.15, 0.013, 0.0065, SHADE, "thigh.{s}", mirror=True, seg=22)
    piece("bottoms.Shorts", "bottom", "")
if want("bottoms.Skirt"):
    hem = lerp(KN[1], HIP, 0.3)
    mk.pleats([(TW * 1.36 + 0.03, hem), (TW * 1.18 + 0.02, lerp(hem, HIP, 0.55)), (TW * 0.97 + 0.01, HIP + 0.05), (TW * 0.9, HIP + 0.085)], 0.84, P, "skirt")
    mk.loop((0, HIP + 0.082, 0.0), TW * 0.94 + 0.004, (TW * 0.94 + 0.004) * 0.84, 0.011, 0.007, SHADE, "skirt")
    piece("bottoms.Skirt", "bottom", "")
if want("bottoms.UnderSkirt"):
    # What shows of a skirt under a short coat (plan 47 · WD4): from inside the coat's hem down
    hem, over = lerp(KN[1], HIP, 0.3), lerp(LT, KN, 0.36)[1] + 0.014
    pp.add("skirt", lathe((0, 0, 0), [(TW * 1.3 + 0.028, hem), (TW * 1.22 + OFF + 0.006, over)], sz=0.84, seg=24), P, "skirt")
    pp.paint(lambda Q: inside(Q[:, 1] - (hem + 0.016), 0.003), SHADE, on=["skirt"])
    piece("bottoms.UnderSkirt", "bottom", "")
if want("bottoms.LongSkirt"):
    # To the ankles in soft folds (plan 47 · WD4); the legs are left out under it, as under a robe
    hem = AN[1] + 0.032
    mk.long_skirt([(TW * 1.42 + 0.03, hem), (TW * 1.24 + 0.024, lerp(hem, HIP, 0.55)), (TW * 1.02 + 0.012, HIP + 0.004), (TW * 0.95 + 0.006, HIP + 0.034), (TW * 0.88, HIP + 0.085)], 0.84, HIP + 0.02)
    piece("bottoms.LongSkirt", "bottom", "legs")
if want("bottoms.UnderLongSkirt"):
    # What shows of a long skirt under a coat of either length: within the short one's hem, and within the long one's to over the knee
    hem = AN[1] + 0.032
    mk.long_skirt([(TW * 1.36 + 0.03, hem), (TW * 1.16 + OFF + 0.014, KN[1] + 0.03), (TW * 1.1 + OFF + 0.004, lerp(LT, KN, 0.36)[1] + 0.02)], 0.8, HIP + 0.02, over=lambda z: 0 * z)
    piece("bottoms.UnderLongSkirt", "bottom", "legs")
if want("bottoms.Swim"):
    seat(1.0)
    pp.add("leg", T([LT, lerp(LT, KN, 0.3)], [LR * 1.03, LR * 1.03]), P, "thigh.{s}", mirror=True)
    piece("bottoms.Swim", "bottom", "")

# ---------------------------------------------------------------------------------------------------------------- shoes, bag, extras
if want("shoes"):
    def shoe(Vb):
        # Flat underneath
        Vb = Vb.copy(); Vb[:, 2] = np.maximum(Vb[:, 2], -0.75); return Vb
    mk.stitched_sneaker()
    piece("shoes.Shoes", "shoes", "feet")
    # Tall boots: the same shoe, and a shaft over the trouser's leg to under the knee with a turned band round its top
    top = lerp(AN, KN, 0.72)[1]
    pp.add("shoe", E((AN[0], 0.046, 0.030), (0.060, 0.050, 0.098), deform=shoe), P, "foot.{s}", fuse=False, mirror=True)
    pp.add("sole", E((AN[0], 0.014, 0.030), (0.063, 0.018, 0.102), deform=shoe), A, "foot.{s}", fuse=False, mirror=True)
    pp.add("shaft", flat_top(T([AN + (0, -0.004, 0.002), lerp(AN, KN, 0.4), KN], [LR * 0.95 + 0.002, LR * 0.97 + 0.003, LR * 1.0 + 0.004], seg=20, per=4), top), P, "shin.{s}", fuse=False, mirror=True)
    pp.add("band", torus((lerp(AN, KN, 0.72)[0], top - 0.009, lerp(AN, KN, 0.72)[2]), LR * 0.93, 0.0125, seg=20, ring=8), SHADE, "shin.{s}", fuse=False, mirror=True)
    piece("shoes.Boots", "shoes", "feet")
if want("bag"):
    mk.backpack()
    piece("bag.Bag", "bag")
    # The bags on a strap, a belt and two handles (plan 47 · WD4), laid round the thickest things they are worn over: a coat
    # and a vest, and at the hips a coat's skirts and a pleated skirt
    def worn():
        torso_shell(HIP, flare=0.012, name="under")
        g = OFF + 0.009
        pp.add("underchest", E(CH_C + (0, -0.006, 0), CH_R * np.array([1, 0.97, 1]) + g), P, "spine")
        pp.add("underwaist", E((0, WAIST - 0.01, 0.004), (TW * 0.9 + g, (WAIST - HIP) * 0.9, TD * 0.95 + g)), P, "spine")
        pp.add("undercoat", lathe((0, 0, 0), [(TW * 1.24 + OFF + 0.018, lerp(LT, KN, 0.36)[1]), (TW * 0.98 + OFF + 0.012, HIP + 0.04)], sz=(TD + OFF + 0.012) / (TW + OFF), seg=36), P, "skirt")
    mk.under(worn)
    mk.shoulder_bag((0.078, NECK), (TW * 0.95, HIP + 0.05), HIP + 0.022, 1.0)
    piece("bag.Shoulder", "bag")
    mk.waist_bag(WAIST - 0.004, 1.0)            # over a skirt's waistband, which swings wider than it in a run
    piece("bag.Waist", "bag")
    mk.tote((0.078, NECK), (TW * 0.98, HIP + 0.07), HIP + 0.03, 1.0)
    piece("bag.Tote", "bag")
if want("extra"):
    # A scarf wound round the neck with an end hanging in front
    pp.add("wrap", torus((0, NECK + 0.012, 0.004), 0.07, 0.036, sx=1.1, sz=1.0, seg=20), P, "spine", fuse=False)
    pp.add("wrap2", torus((0.006, NECK + 0.03, 0.006), 0.062, 0.026, pitch=0.12, roll=0.14, sx=1.1, sz=1.0, seg=24), P * 0.7 + SHADE * 0.3, "spine", fuse=False)
    tail = [(0.045, NECK + 0.012, TD * 0.8), (0.052, NECK - 0.05, TD + 0.034), (0.05, NECK - 0.11, TD + 0.036), (0.054, NECK - 0.168, TD + 0.03)]
    pp.add("tail", strip(tail, [0.024, 0.031, 0.034, 0.036], 0.017), P, "spine", fuse=False)
    for i in range(4): x = 0.054 - 0.025 + i * 0.0167; pp.add(f"tassel{i}", T([(x, NECK - 0.164, TD + 0.03), (x, NECK - 0.19, TD + 0.027)], [0.0072, 0.005], seg=6), SHADE, "spine", fuse=False)
    piece("extra.Scarf", "accent")
    pp.add("collar", torus((0, NECK - 0.012, 0.002), 0.062, 0.022, sx=1.15, seg=20, ring=6), P, "spine", fuse=False)
    piece("extra.Collar", "accent")
    # A hood lying down, for a hoodie or a parka (plan 47 · WD4)
    pp.hood(lambda a: V((math.sin(a) * 0.092, NECK - 0.022 + 0.012 * (0.5 - 0.5 * math.cos(a)), 0.002 + math.cos(a) * 0.074 - 0.018 * (0.5 - 0.5 * math.cos(a)))), "spine")
    piece("extra.Hood", "top")
    if "top.Hoodie" in pp.k.surfaces:
        pp.cords("top.Hoodie", 0.03, NECK - 0.035, NECK - 0.105, 0.0068)
        piece("extra.Cords", "accent", surface="top.Hoodie")
    if "top.Shirt" in pp.k.surfaces:
        # A uniform's collar, white, turned down to two points, and its tie (plan 47 · WD7c)
        pp.add("collar", torus((0, NECK - 0.012, 0.002), 0.064, 0.024, sx=1.15, seg=20, ring=6), W, "spine", fuse=False)
        points = [(0.022, NECK - 0.012, pp.front("top.Shirt", NECK - 0.02, 0.03) + 0.004), (0.036, NECK - 0.034, pp.front("top.Shirt", NECK - 0.034, 0.05) + 0.006),
                               (0.05, NECK - 0.064, pp.front("top.Shirt", NECK - 0.064, 0.05) + 0.004)]
        halves = [0.026, 0.021, 0.004]
        # A tie has no outline of its own, so each point lies on a pale grey edge that shows on a white shirt
        pp.add("edge", strip([(x, y - 0.002, z - 0.004) for x, y, z in points], [h + 0.0035 for h in halves], 0.009), W * 0.72, "under", fuse=False, mirror=True)
        pp.add("point", strip(points, halves, 0.009), W, "under", fuse=False, mirror=True)
        pp.tie("top.Shirt", NECK - 0.034, HIP + 0.05, 0.02, 0.013, 0.027, 0.009)
        piece("extra.Tie", "accent", surface="top.Shirt")
    hem = lerp(KN[1], HIP, 0.45)
    for i in range(3):
        y = lerp(CHEST + 0.02, HIP + 0.02, i / 2)
        zc = TD * 0.95 + OFF + (0.014, 0.016, 0.03)[i]           # the last pair stands on the coat's flare
        pp.add(f"btn{i}", E((0.034, y, zc), (0.015, 0.015, 0.01), sub=2), P, "spine" if i < 2 else "hips", fuse=False, mirror=True)
    piece("extra.Buttons", "accent")
    # Overalls: a bib on the chest and two straps over the shoulders, in the bottom's colour
    zc = TD * 0.95 + OFF + 0.004
    pp.add("bib", Box((0, lerp(WAIST, CHEST, 0.45), zc), (TW * 0.6, (CHEST - WAIST) * 0.62, 0.012), n=5), P, "spine", fuse=False)
    pp.add("strap", T([(TW * 0.5, CHEST - 0.01, zc), (TW * 0.56, NECK - 0.012, 0.0), (TW * 0.45, CHEST - 0.02, -zc), (TW * 0.4, WAIST, -zc)],
                      [0.014] * 4, seg=8, per=3), P, "spine", fuse=False, mirror=True)
    pp.add("stud", E((TW * 0.44, CHEST - 0.03, zc + 0.012), (0.012, 0.012, 0.006), sub=2), A, "spine", fuse=False, mirror=True)
    piece("extra.Overalls", "bottom")
    pp.add("bib", Box((0, lerp(WAIST, CHEST, 0.3), zc), (TW * 0.66, (CHEST - WAIST) * 0.7, 0.01), n=5), P, "spine", fuse=False)
    pp.add("lap", Box((0, HIP - 0.01, zc + 0.012), (TW * 0.92, (WAIST - HIP) * 0.95, 0.012), n=5), P, "hips", fuse=False)
    pp.add("tie", torus((0, WAIST, 0.004), TW * 0.93 + OFF, 0.009, sz=(TD + OFF) / (TW + OFF), seg=20, ring=5), P, "spine", fuse=False)
    piece("extra.Apron", "apron")
    # A vest over the top, to its hem: the shirt shows in a wedge laid on it, as an open coat's does (a wedge cut out of it
    # had a rim in steps), and its two fronts meet in a line below
    g = OFF + 0.009
    pp.add("vest", E(CH_C + (0, -0.006, 0), CH_R * np.array([1, 0.97, 1]) + g), P, "spine")
    pp.add("vestw", E((0, WAIST - 0.01, 0.004), (TW * 0.9 + g, (WAIST - HIP) * 0.9, TD * 0.95 + g)), P, "spine")
    pp.add("vesth", lathe((0, 0, 0), [(TW * 0.98 + g, HIP + 0.034), (TW * 0.96 + g, lerp(HIP + 0.034, WAIST, 0.5)), (TW * 0.9 + g, WAIST)], sz=(TD + g) / (TW + g), seg=20), P, "hips")
    pp.paint(lambda Q: inside(np.abs(Q[:, 0]) - 0.003, 0.002) * (Q[:, 2] > 0) * (Q[:, 1] < WAIST + 0.02), SHADE, on=["vest"])
    pp.paint(lambda Q: inside(Q[:, 1] - (HIP + 0.044), 0.003), SHADE, on=["vesth"])
    low = WAIST + 0.0; mid = lerp(low, NECK - 0.012, 0.5); tall = (NECK - 0.012 - low) / 2
    pp.decal((0, mid - 0.006, 0.5), (0, 0, 1), (0.056, tall + 0.008), SHADE, outline=opening, rings=8, segs=36, eps=0.002)
    pp.decal((0, mid, 0.5), (0, 0, 1), (0.046, tall), THIRD, outline=opening, rings=8, segs=36, eps=0.004)
    piece("extra.Vest", "vest")
    # Team Galactic's mark on the chest: our own, a yellow field with the mark's facets in ink
    pp.add("field", E((0, CHEST - 0.005, zc + 0.002), (0.036, 0.036, 0.008), sub=3), "#F2D23C", "spine", fuse=False)
    pp.add("facetA", Box((0, CHEST - 0.005, zc + 0.008), (0.02, 0.006, 0.004), roll=0.6, sub=2), "#2A2630", "spine", fuse=False)
    pp.add("facetB", Box((0, CHEST - 0.005, zc + 0.008), (0.02, 0.006, 0.004), roll=-0.6, sub=2), "#2A2630", "spine", fuse=False)
    piece("extra.GalacticMark", "", colours="true")

# ---------------------------------------------------------------------------------------------------------------- held
PR = PALM * MIR                  # the right hand, on -X
if want("held"):
    add = lambda name, shape, zone, bone: pp.add(name, shape, zone, bone, fuse=False)
    add("rod", cone(PR, PR + (-0.04, 0.34, 0.56), 0.015, 0.007), "#54423A", "hand.R")
    add("reel", E(PR + (0, 0.05, 0.08), (0.024,) * 3, sub=2), "#B0B4BE", "hand.R")
    piece("held.Rod", "", colours="true")
    tip = PR + (-0.02, 0.4, 0.32); hoop = tip + (0, 0.05, 0.07)
    add("pole", cone(PR, tip, 0.014, 0.012), "#B08854", "hand.R")
    add("hoop", torus(hoop, 0.08, 0.011, pitch=0.5, seg=16, ring=6), "#B0B4BE", "hand.R")
    add("bag", E(hoop + (0, -0.07, 0.02), (0.066, 0.085, 0.066)), "#EEEEE4", "hand.R")
    piece("held.Net", "", colours="true")
    can = V((-0.13, H[1] + R * 1.25, -0.28))
    add("shaft", T([(-0.2, WAIST, 0.07), can], [0.016, 0.016], seg=8, per=1), K, "spine")
    add("canopy", lathe(can, [(0.33, -0.03), (0.3, 0.02), (0.18, 0.07), (0.03, 0.095)], pitch=-0.55, roll=0.35, seg=20), P, "spine")
    add("rim", torus(can + (0, -0.03, 0), 0.32, 0.02, pitch=-0.55, roll=0.35, seg=20, ring=6), A, "spine")
    piece("held.Parasol", "parasol")
    low = V((-0.22, HIP + 0.02, 0.11)); top = V((-0.25, CHEST + 0.3, -0.06))
    add("handle", T([low, top], [0.019, 0.018], seg=8, per=1), "#966C42", "spine")
    add("head", T([top + (0, -0.03, 0.17), top, top + (0, 0.03, -0.19)], [0.01, 0.028, 0.01], seg=8, per=3), "#969AA6", "spine")
    piece("held.Pickaxe", "", colours="true")
    along = unit(0.55, 0.84, 0); roll = -math.atan2(0.55, 0.84)
    gb = V((-0.03, HIP + 0.03, TD + 0.075))
    add("body", E(gb, (0.115, 0.1, 0.04), roll=roll), P, "spine")
    add("bout", E(gb + along * 0.13, (0.085, 0.07, 0.038), roll=roll), P, "spine")
    add("neck", T([gb + along * 0.18, gb + along * 0.42], [0.02, 0.018], seg=8, per=1), K, "spine")
    add("hole", E(gb + along * 0.06 + (0, 0, 0.034), (0.028, 0.028, 0.01), sub=2), K, "spine")
    piece("held.Guitar", "guitar")
    at = V((-0.27, CHEST + 0.09, 0.02))
    add("box", Box(at, (0.06, 0.065, 0.13)), P, "spine")
    add("grip", T([at + (0, 0.075, -0.05), at + (0, 0.075, 0.05)], [0.012, 0.012], seg=8, per=1), P, "spine")
    add("lens", lathe(at + (0, 0.005, 0.12), [(0.04, 0), (0.04, 0.04), (0.03, 0.045)], pitch=math.pi / 2, seg=14), K, "spine")
    piece("held.Camera", "camera")
    ring = TW * 1.15 + 0.04
    add("ring", torus((0, HIP + 0.04, 0.004), ring, 0.045, seg=32, ring=8), P, "hips")
    for i in range(4):
        a = (i + 0.5) * math.pi / 2
        add(f"stripe{i}", E((math.sin(a) * ring, HIP + 0.04, 0.004 + math.cos(a) * ring), (0.03, 0.048, 0.048), yaw=a, sub=2), W, "hips")
    piece("held.FloatRing", "float")

pp.export(out)
