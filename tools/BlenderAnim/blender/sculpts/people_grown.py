# The grown people's files (style guide, "Characters from files" and "Grown characters"): one grown build's body,
# face, hair cuts, hats, garments and things held, each a piece of zones on the engine's 26-bone skeleton for the build.
#   blender --background --factory-startup --python sculpts/people_grown.py -- <Teen|Teen-curved|Grown|...> <out.glb> [only,pieces]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from peoplekit import People, E, Box, T, lathe, rounded, opening, strip, flat_top, pocket_edge, torus, cone, V, P, A, W, K, STRIPE, SHADE, THIRD, inside, smoothstep, unit

argv = sys.argv[sys.argv.index("--") + 1:]
build, out = argv[0], argv[1]
only = set(argv[2].split(",")) if len(argv) > 2 else None

pp = People(build)
f = pp.f
# The head is a little larger for the body than the frame's (a modern trainer's six and a half heads, not seven and a
# half): grown from the chin up, so the neck, the shoulders and every joint are where the frame has them, and the eyes
# stay on the frame's own eye line (the engine's face anchor), which is then a little under the larger head's middle
H0 = V(f["HeadC"]); R0 = f["HeadR"]
# (each so that the tallest hat, a beanie's bobble, stays under the frame's limit of the build's crown and 0.12)
HS = {"Teen": 1.30, "Grown": 1.27, "GrownBroad": 1.23, "Child": 1.16, "GrownElder": 1.24}.get(f["Build"], 1.24)
R = R0 * HS
H = H0 + (0, R - R0, 0)
SZ, G = f["Size"], f["Girth"]
CURVED = f["Curved"]
HIP, WAIST, CHESTM, CHESTJ, SHY, NECKF, CHIN, CROWN = f["HipY"], f["WaistY"], f["ChestMidY"], f["ChestJointY"], f["ShoulderY"], f["NeckFootY"], f["Chin"], f["Crown"]
SH, EL, WR = V(f["Shoulder"]), V(f["Elbow"]), V(f["Wrist"])
LT, KN, AN, BALL = V(f["LegTop"]), V(f["Knee"]), V(f["Ankle"]), V(f["Ball"])
CW, CD, WW, WD, PW, PD = f["ChestW"], f["ChestD"], f["WaistW"], f["WaistD"], f["PelvisW"], f["PelvisD"]
HL, FL, FWD = f["HandLength"], f["FootLength"], f["Forward"]
ARM = (WR - EL) / np.linalg.norm(WR - EL)
PALM = WR + ARM * HL * 0.45
MIR = np.array([-1.0, 1, 1])
CROWN = CHIN + 2 * R             # the larger head's own
EYE_Y = H0[1]; EYE_X = 0.34 * R
LF = EYE_Y - CHIN                # the lower face, from the eye line to the chin
NOSE_Y, MY = EYE_Y - 0.41 * LF, EYE_Y - 0.65 * LF
# The hair and the hats go by a ball over the skull: its middle and its radius (the chibi kit's head, at a grown head's size)
HH = H + (0, 0.24 * R, -0.12 * R)
RH = 0.9 * R
U = RH / 0.27                    # a chibi head's absolute sizes at this head's


def want(name):
    return only is None or any(name == o or name.startswith(o + ".") or o.startswith(name + ".") for o in only)


def lerp(a, b, t):
    return a + (b - a) * t


def head_dir(az, el):
    return np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])


def on_head(az, el, r=1.0):
    return HH + head_dir(az, el) * RH * r


def piece(name, tint, hides="", colours="zones", cut=None, surface=None, voxel=0.008, smooth=3, wband=0.045):
    cutb = None
    if cut is not None:
        cutb = lambda Pb: cut(np.stack([Pb[:, 0], Pb[:, 2], -Pb[:, 1]], axis=1))
    pp.k.build(voxel=voxel, smooth=smooth, wband=wband, band=0.009, name=name,
               props={"colours": colours, "tint": tint, "hides": hides}, cut=cutb, surface=surface, trim=14)
    pp.made.append(name)


# ---------------------------------------------------------------------------------------------------------------- body
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_body
from sculptkit import outward
# How much of the man's base body a build has, and of his face (the rest is the woman's): the young are nearer hers
MIX = {"Teen": (0.45, 0.22), "Child": (0.35, 0.0), "Grown": (0.78, 0.5), "GrownBroad": (1.0, 0.8), "GrownElder": (0.7, 0.62)}.get(f["Build"], (0.7, 0.4))
if CURVED: MIX = {"GrownBroad": (0.2, 0.2), "GrownElder": (0.12, 0.25), "Grown": (0.0, 0.08)}.get(f["Build"], (0.0, 0.0))
BODY = people_body.Body(f, R, H, EYE_Y, CROWN, MIX)
HIGH = BODY.V[:, 1]
# The frame's shoulder joints are high for a neck so short: the round over them is pressed down, or everyone shrugs
_w = np.clip((np.abs(BODY.V[:, 0]) / SZ - 0.055) / 0.07, 0, 1); _w = _w * _w * (3 - 2 * _w) * (HIGH > SHY + 0.002 * SZ) * (HIGH < CHIN - 0.02 * SZ)
HIGH -= _w * 0.62 * (HIGH - SHY - 0.002 * SZ)


def sides(name, mask, grow, zone, bone):
    """A part of the body on each side, closed, pushed out by `grow`, on that side's bone."""
    for sd, s_ in ((1, "L"), (-1, "R")): pp.add(name + s_, BODY.solid(mask(sd), grow), zone, bone + "." + s_)


def torso_parts(grow=0.0, pre="", top=True, zone=P):
    """The trunk, in the slices its bones carry, pushed out by `grow` for a garment."""
    pp.add(pre + "pelvis", BODY.solid(BODY.trunk(HIP - 0.075 * SZ, WAIST), grow), zone, "hips")
    pp.add(pre + "waist", BODY.solid(BODY.trunk(HIP + 0.05 * SZ, CHESTM + 0.01 * SZ), grow), zone, "spine")
    pp.add(pre + "ribs", BODY.solid(BODY.trunk(WAIST + 0.03 * SZ, NECKF + 0.012 * SZ), grow), zone, "chest")
    if top:
        sides(pre + "trap", lambda sd: (BODY.V[:, 0] * sd > SH[0] * 0.4) & (HIGH > SHY - 0.075 * SZ) & (HIGH < NECKF + 0.02 * SZ) & (BODY.arm < 0.97), grow, zone, "clavicle")
        # The slope from the neck's side down to the shoulder, which a fitted trunk has too little of
        pp.add(pre + "trapfill", T([(0.026 * SZ, NECKF + (0.0 if pre else 0.012) * SZ, (-0.048 if pre else -0.024) * SZ + FWD * 0.3), SH + (-0.35 * AU0, -0.62 * AU0, -0.006 * SZ)], [0.043 * G * SZ + grow * (0.5 if pre else 1), 0.74 * AU0 + grow * 0.7]), zone, "clavicle.{s}", mirror=True)
        if pre: pp.add(pre + "nape", E((0, NECKF + 0.006 * SZ, -0.066 * SZ + FWD * 0.3), (0.080 * G * SZ, 0.046 * SZ, 0.050 * G * SZ)), zone, "chest")


AU0, AU1, AF0, AF1 = 0.044 * G * SZ, 0.031 * G * SZ, 0.033 * G * SZ, 0.025 * G * SZ
TH0, TH1, SHN0, SHN1 = 0.074 * G * SZ, 0.047 * G * SZ, 0.05 * G * SZ, 0.031 * G * SZ
CALF = lerp(KN, AN, 0.3) + (0, 0, -0.008 * SZ)
ARM0 = lerp(SH, EL, 0.1)         # where the upper arm's tube begins, under the shoulder's round


def slope_top(x, grow=0.0):
    """The top of the shoulder's slope (torso_parts' trap, made bigger by `grow`) at x from the middle."""
    x0, y0 = 0.03 * SZ, NECKF + 0.012 * SZ + 0.04 * G * SZ + grow
    x1, y1 = SH[0] - 0.4 * AU0, SHY + 0.38 * AU0 + grow * 0.7
    return lerp(y0, y1, min(max((x - x0) / (x1 - x0), 0.0), 1.0))


def arm_parts(grow=0.0, pre="", to=1.0, zone=P):
    """The arms to `to` of the forearm (a half: a short sleeve's), a garment's a little fuller toward the wrist."""
    sides(pre + "delt", lambda sd: BODY.arms(-0.45, 0.4, sd), grow, zone, "upperArm")
    sides(pre + "upper", lambda sd: BODY.arms(0.0, 0.62 if to <= 0.5 else 1.07, sd), grow * (1.75 if to <= 0.5 else 1.1), zone, "upperArm")
    if to <= 0.5: return
    sides(pre + "fore", lambda sd: BODY.arms(0.93, 1 + to, sd), grow * 1.15, zone, "foreArm")
    if grow: pp.add(pre + "forefill", T([EL, lerp(EL, WR, to)], [AF0 + grow * 0.9, AF1 + grow]), zone, "foreArm.{s}", mirror=True)


SHNH = SHN0 * 0.95               # a trouser leg's half breadth at its hem: it hangs from the knee and the calf is not seen in it


def leg_parts(grow=0.0, pre="", to=1.0, zone=P, tucked=False):
    """The legs to `to` of their length; a garment's hang straight from the knee and the seat, the leg's own form under them (tucked: they narrow into a boot)."""
    top = LT + (0, 0.015 * SZ, 0)
    if to <= 0.5:
        sides(pre + "thigh", lambda sd: BODY.legs(-0.12, max(to * 2, 0.26), sd), grow * 1.2, zone, "thigh"); return
    sides(pre + "thigh", lambda sd: BODY.legs(-0.12, 1.06, sd), grow, zone, "thigh")
    sides(pre + "shin", lambda sd: BODY.legs(0.94, 1 + to, sd), grow, zone, "shin")
    if grow:
        pp.add(pre + "thighfill", T([top, KN], [TH0 * 0.97 + grow, TH1 * (1 if tucked else 1.10) + grow]), zone, "thigh.{s}", mirror=True)
        pp.add(pre + "shinfill", T([KN + (0, 0, -0.004 * SZ), CALF + (0, 0, -0.004 * SZ), lerp(KN, AN, to) + (0, 0, -0.006 * SZ)], [TH1 + grow, SHN0 * 0.96 + grow, SHN1 + grow * 1.6] if tucked else [TH1 * 1.10 + grow, SHN0 * 1.10 + grow, SHNH + grow * 1.2]), zone, "shin.{s}", mirror=True)


def seat_part(grow=0.0, pre="", zone=P):
    pp.add(pre + "seat", BODY.solid(BODY.trunk(HIP - 0.11 * SZ, HIP + 0.05 * SZ), grow), zone, "hips")


SLIM = 0.34 if CURVED else {"GrownBroad": 0.17, "Grown": 0.21, "GrownElder": 0.24, "Child": 0.22}.get(f["Build"], 0.30)
# Where the neck is cut off the skull matters: a cut whose cap folds over itself is no solid to the remesh, and a broad
# man's head was then a face with nothing behind it. The first cut that leaves a whole head is taken
from sculptkit import volume
for _low in (0.012, 0.016, 0.02, 0.008, 0.024, 0.03, 0.004):
    _on = (HIGH > CHIN - _low * SZ) & (BODY.arm < 0.02); SKULL = BODY.whole_head(_on, R, EYE_Y, CHIN, NOSE_Y, MY, SLIM)
    if volume(np.asarray(SKULL[0]), SKULL[1]) > 0.9 * volume(*BODY.solid(_on)): break
else: raise ValueError("no cut of the neck leaves a whole head")
_HEADQ = np.vstack([np.stack([S_[0][:, 0], S_[0][:, 2], -S_[0][:, 1]], axis=1) for S_ in (SKULL,)])     # in the game's axes


def front_at(x, y, reach=0.07):
    """How far forward the head's front is at a place on the face (the skull's and the face's own shapes)."""
    near = np.hypot(_HEADQ[:, 0] - x, _HEADQ[:, 1] - y) < reach * R
    return float(_HEADQ[near, 2].max())


def face_shell(mask, out):
    """A part of the head's own skin, picked by a mask of places in the game's axes, stood off it by `out` and closed behind."""
    import bmesh
    V_, F_ = np.asarray(SKULL[0], float), SKULL[1]
    on = mask(_HEADQ); keep = [f_ for f_ in F_ if all(on[i] for i in f_)]
    bm = bmesh.new(); at = {}
    for i in sorted({i for f_ in keep for i in f_}): at[i] = bm.verts.new(V_[i])
    for f_ in keep: bm.faces.new([at[i] for i in f_])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    middle = V_.mean(0)
    # (thinnest at its edge, so the beard grows out of the cheek)
    rim = {v for e_ in bm.edges if e_.is_boundary for v in e_.verts}; near = {v for r_ in rim for e_ in r_.link_edges for v in e_.verts}
    outer = []; inner = []; order = list(bm.verts)
    for v in order:
        c = np.array(v.co); n_ = np.array(v.normal); n_ = n_ if n_ @ (c - middle) > 0 else -n_
        outer.append(c + n_ * out * (0.35 if v in rim else 0.7 if v in near else 1.0)); inner.append(c - n_ * 0.05 * R)
    ix = {v: k for k, v in enumerate(order)}; m = len(order)
    G_ = [[ix[v] for v in f_.verts] for f_ in bm.faces]; F2 = [list(g) for g in G_] + [[k + m for k in reversed(g)] for g in G_]
    for e_ in bm.edges:
        if not e_.is_boundary: continue
        g = [ix[v] for v in e_.link_faces[0].verts]; a_, b_ = ix[e_.verts[0]], ix[e_.verts[1]]
        if g[(g.index(a_) + 1) % len(g)] != b_: a_, b_ = b_, a_
        F2.append([b_, a_, a_ + m, b_ + m])
    bm.free()
    return outward((np.array(outer + inner), F2))


if want("body"):
    # The head: a skull, the face's egg, a small nose, the ears; the neck on its own bone
    pp.add("skull", SKULL, P, "head")
    pp.add("neck", BODY.solid((HIGH > NECKF - 0.035 * SZ) & (HIGH < CHIN + 0.004 * SZ) & (np.abs(BODY.V[:, 0]) < 0.095 * SZ * max(G, 1)) & (BODY.V[:, 2] < H[2] + 0.12 * R)), P, "neck")
    # (drawn in at its foot, so it goes down inside whatever is worn: at its full width it came out through a coat behind)
    nk = pp.k.parts[-1]; nv = nk["V"]; low = np.clip((NECKF + 0.05 * SZ - nv[:, 2]) / (0.035 * SZ), 0, 1); near = 1 - 0.17 * low
    nv[:, 0] *= near; mid = -(-0.026 * SZ + FWD * 0.3); nv[:, 1] = mid + (nv[:, 1] - mid) * near
    pp.add("neckfill", T([(0, NECKF - 0.03 * SZ, -0.026 * SZ + FWD * 0.3), H0 + (0, -0.4 * R0, -0.32 * R0)], [0.04 * G * SZ, 0.034 * G * SZ]), P, "neck")      # (well inside the neck: level with its skin the two left pinholes that showed as ink)
    piece("body.head", "skin", voxel=0.0042, smooth=2, wband=0.03)

    torso_parts(-0.0035 * SZ)                 # (a hair inside the neck's own skin, or its outline showed through as specks of ink)
    pp.paint(lambda Q: inside(Q[:, 1] - (HIP + 0.085 * SZ), 0.003), W, on=["pelvis", "waist"])       # underwear
    piece("body.torso", "skin", voxel=0.01)
    arm_parts()
    piece("body.arms", "skin", voxel=0.0075)
    sides("palm", lambda sd: BODY.arms(1.9, 3.0, sd), 0.0, P, "hand")
    piece("body.hands", "skin", voxel=0.0034, smooth=1, wband=0.02)
    leg_parts()
    seat_part(zone=W)
    piece("body.legs", "skin", voxel=0.01)
    sides("heel", lambda sd: BODY.legs(1.88, 3.0, sd) & (BODY.V[:, 2] < BALL[2] + 0.012 * SZ), 0.0, P, "foot")
    sides("toes", lambda sd: BODY.legs(1.9, 3.0, sd) & (BODY.V[:, 2] > BALL[2] - 0.012 * SZ), 0.0, P, "toe")
    piece("body.feet", "skin", voxel=0.005, wband=0.03)

# ---------------------------------------------------------------------------------------------------------------- face
# Eyes that read at the game's sizes: upright, large and set well apart (an almond 0.17 by 0.1 of the head's half
# height, 0.3 from the middle, was two small dots close together behind heavy rims). The young have the largest;
# a grown face's are a little smaller, a woman's a little larger than a man's
ES = {"Teen": 0.97, "Child": 1.0, "Grown": 0.88, "GrownBroad": 0.83, "GrownElder": 0.82}.get(f["Build"], 0.88) * (1.0 if CURVED or f["Build"] in ("Teen", "Child") else 0.92)
EW, EH = 0.205 * R * ES, 0.215 * R * ES * (1.0 if CURVED or f["Build"] in ("Teen", "Child") else 0.86)
FZ = H[2] + 1.3 * R


def face_n(x, y):
    return unit(x * 0.6, (y - H[1]) * 0.15, R)


def patch(x, y, half, zone, turn=0.0, both=True, **kw):
    # Cast from straight before its own place on the skin, along its own way of looking: cast from far off, a tilted ray
    # lands nearer the nose than it was asked to, and the eyes stood close together on a wide face
    up = (-math.sin(turn), math.cos(turn), 0); n = face_n(x, y); at = V((x, y, front_at(x, y, 0.05))) + V(n) * 0.35 * R
    pp.decal(tuple(at), n, half, zone, up=up, mirror=both and x != 0, **kw)


def arc(x, y, w, h, thick, zone, steps=5, both=True, eps=0.0022):
    for i in range(steps):
        t0, t1 = -1 + 2 * i / steps, -1 + 2 * (i + 1) / steps
        tm = (t0 + t1) / 2
        dy0, dy1 = h * (1 - t0 * t0), h * (1 - t1 * t1)
        turn = math.atan2(dy1 - dy0, (t1 - t0) * w)
        seg = math.hypot(dy1 - dy0, (t1 - t0) * w) / 2 + thick * 0.6
        patch(x + tm * w, y + h * (1 - tm * tm), (seg, thick), zone, turn=turn, both=both, rings=2, segs=10, eps=eps)


from sculptkit import polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_eyes


def eye_open(wide=False):
    """An eye a side (people_eyes): a grown face's are wide and a little lifted, the lid cutting the iris; surprised, the whole iris shows."""
    shape = dict(up=0.84, low=0.82, lift=0.08) if wide else dict(up=0.60, low=0.76, lift=0.085)
    for side in (1, -1):
        colour, ring = people_eyes.eye(side, shape, iris=(0.53, 0.69) if wide else (0.60, 0.78))
        patch(side * EYE_X, EYE_Y, (EW, EH), colour, both=False, rings=34, segs=110, eps=0.002, outline=ring)


def tapered(x, y, half, zone, turn, **kw):
    """A stroke that is full at its inner end and runs out to a point at its outer."""
    patch(x, y, half, zone, turn=turn, outline=polygon([(-1, -0.35), (-0.94, 0.55), (-0.5, 0.9), (0.15, 0.85), (1, 0.05), (0.1, -0.15), (-0.5, -0.5)]), mirror_outline=True, rings=4, segs=40, **kw)


if want("face"):
    S = "body.head"
    eye_open(); piece("face.eyes.open", "eyes", surface=S)
    eye_open(True); piece("face.eyes.wide", "eyes", surface=S)
    SHUT_Y = EYE_Y - 0.085 * R
    arc(EYE_X, SHUT_Y, EW * 0.92, -0.07 * R, 0.017 * R, K, steps=9)
    piece("face.eyes.shut", "eyes", surface=S)
    for nm, y0, turn in (("open", 0.30, 0.55), ("wide", 0.40, 0.6), ("shut", (SHUT_Y - EYE_Y) / EH - 0.02, -0.15)):
        for i, (dx, dy, ln) in enumerate(((1.06, 0.03, 0.06), (0.96, 0.2, 0.05))):
            yy = EYE_Y + EH * (y0 + dy * (1 if nm != "shut" else 0.12))
            tapered(EYE_X + EW * dx + 0.02 * R, yy, (ln * R, 0.02 * R), K, turn + 0.22 * i, eps=0.0028)
        piece("face.lashes." + nm, "eyes", surface=S)
    BY = EYE_Y + EH + 0.055 * R
    brows = {"Neutral": (0.012 * R, 0.05), "Happy": (0.045 * R, 0.03), "Surprised": (0.075 * R, 0.08), "Sad": (0.01 * R, -0.3), "Angry": (-0.04 * R, 0.32)}
    BT = 0.042 if CURVED else 0.054
    for nm, (lift, turn) in brows.items():
        tapered(EYE_X + 0.045 * R, BY + lift, (EW * 1.14, BT * R), P * 0.7 + SHADE * 0.3, turn, eps=0.0022)
        piece("face.brows." + nm, "brows", surface=S)
    def lens(x, y, w, h, zone, curve=0.0, top=1.0, foot=1.0, eps=0.002, **kw):
        """A lip: a lens w by h whose corners stand `curve` higher than its middle; its upper edge `top` of its height, its lower `foot`."""
        n = 14; up = [(-1 + 2 * i / n, 0.0) for i in range(n + 1)]
        ring = [(q, curve * q * q + top * (1 - q * q) ** 0.8 * (1 - 0.22 * math.exp(-(q / 0.16) ** 2) * (top > foot))) for q, _ in up] + [(q, curve * q * q - foot * (1 - q * q) ** 0.8) for q, _ in up[::-1][1:-1]]
        patch(x, y, (w, h), zone, both=False, rings=5, segs=60, eps=eps, outline=polygon(ring), **kw)

    def mouth(w, bend, fall=0.0):
        """A shut mouth: an upper lip with its bow, a fuller lower one, the line between them; `bend` lifts its corners, `fall` lowers it all."""
        y = MY - fall * R; W2 = w * R
        lens(0, y, W2, 0.034 * R, P * 0.82 + A * 0.18, curve=bend / 0.034, top=0.85, foot=0.12)
        lens(0, y - 0.004 * R, W2 * 0.80, 0.05 * R, P, curve=bend / 0.05 * 0.7, top=0.05, foot=0.95, eps=0.0021)
        # (the line between them is one stroke, full in its middle and running out before the corners)
        n = 24; q = [-1 + 2 * i / n for i in range(n + 1)]; c = bend / 0.0075
        patch(0, y, (W2 * 0.96, 0.0075 * R), THIRD * 0.8 + P * 0.2, both=False, rings=3, segs=90, eps=0.003, outline=polygon([(v, c * v * v + (1 - v * v) ** 0.5) for v in q] + [(v, c * v * v - (1 - v * v) ** 0.5) for v in q[::-1][1:-1]]))

    # Where an ear's own middle is, and how far it goes up and back from there
    ear_at = BODY.V[(BODY.ears > 0.6) & (BODY.V[:, 0] > 0)]
    EARX, EARY, EARZ = ear_at[:, 0].max(), (ear_at[:, 1].max() + ear_at[:, 1].min()) / 2, (ear_at[:, 2].max() + ear_at[:, 2].min()) / 2
    ERY, ERZ = (ear_at[:, 1].max() - ear_at[:, 1].min()) / 2, (ear_at[:, 2].max() - ear_at[:, 2].min()) / 2

    def ear_lines():
        """The fold inside an ear's rim and the hollow it runs down into: a stroke round it from over the lobe to the brow's side."""
        way = np.array([1.0, 0.0, 0.22]); way /= np.linalg.norm(way); n = 11
        at = lambda t: (EARY + 0.02 * ERY + 0.50 * ERY * math.sin(t), EARZ + 0.02 * ERZ - 0.46 * ERZ * math.cos(t))
        for i in range(n):
            t0, t1 = -1.15 + 3.05 * i / n, -1.15 + 3.05 * (i + 1) / n
            (y0, z0), (y1, z1) = at(t0), at(t1); dy, dz = y1 - y0, z1 - z0; ln = math.hypot(dy, dz)
            pp.decal((EARX + 0.25 * R, (y0 + y1) / 2, (z0 + z1) / 2 + 0.05 * R), tuple(way), (ln * 0.62, (0.007 + 0.009 * math.sin(math.pi * (i + 0.5) / n)) * R), A, up=(0, dz / ln, -dy / ln), mirror=True, rings=2, segs=10, eps=0.0018)
        pp.decal((EARX + 0.25 * R, EARY - 0.16 * ERY, EARZ + 0.30 * ERZ + 0.05 * R), tuple(way), (0.17 * ERZ, 0.21 * ERY), A * 0.45 + P * 0.55, up=(0, 1, 0), mirror=True, rings=4, segs=18, eps=0.0016)

    def lines():
        """What a face has whatever it feels: a fold over each eye, the wings of the nose, and the years on an elder's."""
        ear_lines()
        fold = 0.72 * EH
        for i in range(7):
            q = -0.72 + 1.5 * (i + 0.5) / 7; yy = lambda t: EYE_Y + fold * (1 - abs(t) ** 2.4) ** 0.5 + 0.13 * EH * t + 0.05 * R
            t0, t1 = q - 0.107, q + 0.107; dy = yy(t1) - yy(t0); patch(EYE_X + q * EW, yy(q), (0.15 * EW, 0.0085 * R), A, turn=math.atan2(dy, 0.214 * EW), rings=2, segs=8, eps=0.0016)
        patch(0.038 * R, NOSE_Y - 0.042 * R, (0.016 * R, 0.007 * R), A, turn=0.35, rings=3, segs=12, eps=0.0018)
        if f["Build"] in ("GrownElder", "GrownBroad"):
            old = f["Build"] == "GrownElder"
            tapered(0.165 * R, lerp(NOSE_Y, MY, 0.5), (0.10 * R, 0.013 * R), A, -1.12, eps=0.0018)               # from the nose to the mouth's corner
            if old:
                tapered(EYE_X, EYE_Y - EH * 1.12, (0.13 * R, 0.0105 * R), A, -0.12, eps=0.0018)                    # under the eyes
                for k in (0, 1): patch(0, EYE_Y + (0.52 + 0.1 * k) * R, (0.2 * R, 0.0062 * R), A, both=False, rings=2, segs=16, eps=0.0018)
                tapered(EYE_X + EW * 1.28, EYE_Y - 0.03 * R, (0.045 * R, 0.0075 * R), A, -0.25, eps=0.0018)

    wide = 0.15 if CURVED else 0.165
    for nm, w, bend, fall in (("Neutral", wide, 0.006, 0.0), ("Happy", wide * 1.2, 0.05, 0.012), ("Sad", wide * 0.85, -0.03, 0.02), ("Angry", wide * 0.88, -0.02, 0.012)):
        mouth(w, bend, fall); lines()
        piece("face.mouth." + nm, "lips", surface=S)
    lens(0, MY - 0.012 * R, 0.078 * R, 0.10 * R, P, eps=0.0018); lens(0, MY - 0.012 * R, 0.054 * R, 0.076 * R, THIRD * 0.8, eps=0.0026); lines()
    piece("face.mouth.Surprised", "lips", surface=S)
    # Speaking: the lips round the dark, the upper teeth and a tongue
    lens(0, MY - 0.012 * R, 0.148 * R, 0.105 * R, P, curve=0.12, top=0.75, eps=0.0018); lens(0, MY - 0.014 * R, 0.122 * R, 0.082 * R, THIRD * 0.8, curve=0.12, top=0.72, eps=0.0025)
    lens(0, MY + 0.022 * R, 0.088 * R, 0.02 * R, W, top=0.9, foot=0.7, eps=0.0032); lens(0, MY - 0.062 * R, 0.066 * R, 0.024 * R, P * 0.9 + THIRD * 0.1, eps=0.0032); lines()
    piece("face.mouth.open", "lips", surface=S)
    patch(EYE_X + 0.09 * R, EYE_Y - EH - 0.075 * R, (0.13 * R, 0.055 * R), P, rings=4, segs=18, eps=0.0015)
    piece("face.Blush", "blush", surface=S)

    # What grows or sits on a face is set on the face's own front where it stands (front_at), not at a depth by rote
    MOY = lerp(NOSE_Y, MY, 0.55)
    pp.add("stache", E((0.1 * R, MOY, front_at(0.1 * R, MOY) + 0.02 * R), (0.15 * R, 0.055 * R, 0.07 * R), roll=-0.3), P, "head", fuse=False, mirror=True)
    piece("face.Mustache", "hair")
    # The beard is the jaw's own skin stood off the face: from before the ears down the jaw, under the lip and the chin
    def jaw(Q):
        x, y, z = np.abs(Q[:, 0]) / R, Q[:, 1], (Q[:, 2] - H[2]) / R
        edge = np.interp(x, [0.0, 0.2, 0.34, 0.55, 0.8], [MY - 0.13 * R, MY - 0.12 * R, MY + 0.05 * R, MY + 0.2 * R, EYE_Y - 0.2 * R])
        return (y < edge) & (z > -0.02 + 0.25 * np.clip((CHIN + 0.06 * R - y) / (0.2 * R), 0, 1))
    pp.add("beard", face_shell(jaw, 0.055 * R), P, "head")
    piece("face.Beard", "hair", voxel=0.0045, smooth=2, wband=0.03)
    pp.add("brow", E((EYE_X, BY, front_at(EYE_X, BY) + 0.015 * R), (0.22 * R, 0.06 * R, 0.07 * R), roll=0.12), P, "head", fuse=False, mirror=True)
    piece("face.BushyBrows", "hair")
    GR = min(1.2 * EH, EYE_X - 0.07 * R)                                          # a rim round the whole eye
    GZ = front_at(0, EYE_Y) + 0.07 * R
    pp.add("rim", torus((EYE_X, EYE_Y - 0.01 * R, GZ), GR, 0.022 * R, pitch=math.pi / 2, seg=18, ring=6), P, "head", fuse=False, mirror=True)
    pp.add("bridge", T([(-EYE_X + GR, EYE_Y, GZ), (EYE_X - GR, EYE_Y, GZ)], [0.02 * R, 0.02 * R], seg=6, per=1), P, "head", fuse=False)
    pp.add("arm", T([(EYE_X + GR, EYE_Y, GZ), (0.83 * R, EYE_Y + 0.02 * R, H[2] - 0.05 * R)], [0.02 * R, 0.02 * R], seg=6, per=2), P, "head", fuse=False, mirror=True)
    piece("face.Glasses", "glasses")

# ---------------------------------------------------------------------------------------------------------------- hair
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_hair
import sculptkit

def cap(k=1.0, low=0.36, wide=1.15, ear=-0.2, nape=-0.72, top=None, c=None, r=None, name="shell"):
    """The hair's cap over the skull, its points over the face, under the ears' line and above `top` drawn in under the skin."""
    def deform(Vb):
        Vb = Vb.copy()
        az = np.abs(np.arctan2(Vb[:, 0], -Vb[:, 1]))
        el = Vb[:, 2]
        face = (az < wide) & (el < low - 0.16 * (az / wide) ** 2)
        under = el < ear + (nape - ear) * np.clip((az - wide) / (math.pi - wide), 0, 1)
        gone = face | under
        if top is not None:
            gone |= el > top
        Vb[gone] *= 0.7
        return Vb
    rr = r if r is not None else (0.9 * R * k, 0.9 * R * k, 1.02 * R * k)
    pp.add(name, E(HH if c is None else c, rr, deform=deform, sub=5), P, "head")


def lock(a, b, ra, rb, bone="head", name="lock", mid=None, mirror=False):
    pts = [a, b] if mid is None else [a, mid, b]
    rs = [ra, rb] if mid is None else [ra, (ra + rb) * 0.55, rb]
    pp.add(name, T(pts, rs, seg=10, per=3), P, bone, mirror=mirror)


def hair(cut, hatted):
    # The chibi people's clumps, on a skull deeper than it is wide; long hair falls to the shoulder blades
    if people_hair.make(cut, pp, HH - (0, 0.02, -0.02), RH * 0.99, hatted, NECKF, K, deep=1.12, long=1.75, slim=0.87):
        # Plaited from behind the ear: bead over bead, forward over the shoulder, thinner as it goes
        root = HH + (RH * 0.72, -RH * 0.34, -RH * 0.34)
        sh = V((CW * 0.74, SHY + 0.035 * SZ, CD * 0.62)); end = V((CW * 0.60, CHESTM - 0.02 * SZ, CD + 0.03 * SZ))
        way = np.array(sculptkit.spline([list(root), list(sh), list(lerp(sh, end, 0.5)), list(end)], n=40), float)
        for i in range(9):
            t = (i + 0.5) / 9; at = way[int(t * (len(way) - 1))]; w = (0.050 - 0.016 * t) * U
            along = np.linalg.norm(np.diff(way, axis=0), axis=1).sum() / 9
            pp.add(f"bead{i}", E(at + V((0.006 * U * (1 if i % 2 else -1), 0, 0)), (w, along * 0.70, w * 0.92), sub=3), P if i % 2 else P * 0.9 + SHADE * 0.1, "head" if i < 3 else "chest", fuse=False, mirror=True)
        pp.add("tie", E(end + (0, -0.012 * U, 0), (0.026 * U,) * 3, sub=2), W, "chest", fuse=False, mirror=True)
        pp.add("tuft", cone(end + (0, -0.03 * U, 0), end + (0, -0.08 * U, 0), 0.026 * U, 0.01 * U), P, "chest", fuse=False, mirror=True)


CUTS = ["Short", "Spiky", "Long", "Swept", "Afro", "Bun", "Braids", "Bunches", "Bowl", "Ponytail", "Curls", "Bald"]
for cut in CUTS:
    for hatted in (False, True):
        name = f"hair.{cut}" + (".hat" if hatted else "")
        if want(name):
            hair(cut, hatted)
            piece(name, "hair", voxel=0.0055, smooth=6, wband=0.03)

# ---------------------------------------------------------------------------------------------------------------- hats
def half_dome(at_z=-0.3):
    def fn(Vb):
        Vb = Vb.copy(); Vb[:, 2] = np.maximum(Vb[:, 2], at_z); return Vb
    return fn


def hat(kind):
    # (a head is narrower than it is deep, and so is what is worn on it)
    add = lambda name, shape, zone, bone="head": pp.add(name, (np.asarray(shape[0], float) * np.array([0.90, 1, 1]), shape[1]), zone, bone, fuse=False)
    Hc, Rr = HH, RH * 1.06          # over the cap and its locks
    if kind == "Beret":
        at = Hc + (0, Rr * 0.8, -0.035 * U)
        add("crown", lathe(at, rounded([(Rr * 0.6, -Rr * 0.3), (Rr * 1.0, -Rr * 0.22), (Rr * 1.16, -Rr * 0.02), (Rr * 1.08, Rr * 0.2), (Rr * 0.7, Rr * 0.38), (Rr * 0.25, Rr * 0.45)]),
                           pitch=-0.2, sz=1.05, seg=32), P)
        add("band", torus(at + (0, -Rr * 0.26, 0.012 * U), Rr * 0.98, 0.032 * U, pitch=-0.2, sz=1.08), A)
        add("stalk", cone(at + (0, Rr * 0.38, -0.012 * U), at + (0, Rr * 0.56, -0.03 * U), 0.022 * U, 0.014 * U), SHADE)
    elif kind == "Cap":
        at = Hc + (0, Rr * 0.3, -0.015 * U)
        add("crown", lathe(at, rounded([(Rr * 1.07, 0), (Rr * 1.08, Rr * 0.2), (Rr * 0.98, Rr * 0.52), (Rr * 0.62, Rr * 0.78), (Rr * 0.2, Rr * 0.86)]), pitch=-0.12, sz=1.12, seg=32), P)
        add("peak", E(Hc + (0, Rr * 0.36, Rr * 1.3), (Rr * 0.76, 0.028 * U, Rr * 0.6), pitch=0.2), A)
        add("button", E(at + (0, Rr * 0.87, -0.03 * U), (0.026 * U, 0.016 * U, 0.026 * U), sub=2), SHADE)
    elif kind == "Fedora":
        at = Hc + (0, Rr * 0.26, -0.015 * U)
        add("crown", lathe(at, rounded([(Rr * 1.05, 0), (Rr * 1.03, Rr * 0.5), (Rr * 0.9, Rr * 0.86), (Rr * 0.5, Rr * 0.95), (Rr * 0.2, Rr * 0.9)]), pitch=-0.1, sz=1.12, seg=32), P)
        add("brim", lathe(at + (0, -Rr * 0.06, 0), [(Rr * 0.9, -0.016 * U), (Rr * 1.45, -0.018 * U), (Rr * 1.5, 0.004 * U), (Rr * 0.9, 0.018 * U)], pitch=-0.1, sz=1.08), P)
        add("band", torus(at + (0, Rr * 0.12, 0), Rr * 1.05, 0.03 * U, pitch=-0.1, sz=1.12), A)
    elif kind == "Cowboy":
        at = Hc + (0, Rr * 0.32, -0.015 * U)
        add("crown", lathe(at, rounded([(Rr * 1.02, 0), (Rr * 0.98, Rr * 0.55), (Rr * 0.82, Rr * 0.92), (Rr * 0.4, Rr * 0.86), (Rr * 0.1, Rr * 0.74)]), pitch=-0.08, sz=1.14, seg=32), P)
        def curl(Vb):
            Vb = Vb.copy(); Vb[:, 2] += 0.9 * np.abs(Vb[:, 0]) ** 3; return Vb
        add("brim", E(at + (0, -Rr * 0.02, 0), (Rr * 1.62, Rr * 0.3, Rr * 1.5), deform=lambda Vb: curl(Vb * np.array([1, 1, 0.2])), sub=4), P)
        add("band", torus(at + (0, Rr * 0.1, 0), Rr * 1.03, 0.028 * U, pitch=-0.08, sz=1.14), A)
    elif kind == "WideHat":
        at = Hc + (0, Rr * 0.34, -0.02 * U)
        add("crown", lathe(at, rounded([(Rr * 1.05, 0), (Rr * 1.06, Rr * 0.3), (Rr * 0.9, Rr * 0.66), (Rr * 0.5, Rr * 0.88), (Rr * 0.15, Rr * 0.92)]), pitch=-0.14, sz=1.12, seg=32), P)
        add("brim", lathe(at + (0, -Rr * 0.04, 0), [(Rr * 0.9, -0.014 * U), (Rr * 1.6, -0.016 * U), (Rr * 1.64, 0.004 * U), (Rr * 0.9, 0.018 * U)], pitch=-0.14, sz=1.06), P)
        add("band", torus(at + (0, Rr * 0.08, 0), Rr * 1.06, 0.03 * U, pitch=-0.14, sz=1.12), A)
    elif kind == "FlatCap":
        # Low and wide, higher behind, drawn down over the front onto a short stiff peak in the band's colour
        at = Hc + (0, Rr * 0.6, -Rr * 0.02)
        def flat(Vb):
            Vb = Vb.copy()
            front, up = np.clip(-Vb[:, 1], 0, 1), np.clip(Vb[:, 2], 0, 1)
            Vb[:, 2] -= 0.16 * up ** 2 + 0.34 * front ** 2 * up
            Vb[:, 2] = np.maximum(Vb[:, 2], -0.5)
            return Vb
        add("crown", E(at, (Rr * 1.15, Rr * 0.66, Rr * 1.36), pitch=0.08, deform=flat, sub=4), P)
        add("edge", torus(Hc + (0, Rr * 0.3, -Rr * 0.01), Rr * 1.0, 0.024 * U, pitch=0.1, sz=1.14), SHADE)
        add("peak", E(Hc + (0, Rr * 0.3, Rr * 1.24), (Rr * 0.76, 0.03 * U, Rr * 0.42), pitch=0.34), A)
        add("button", E(Hc + (0, Rr * 1.16, -Rr * 0.06), (0.03 * U, 0.016 * U, 0.03 * U), pitch=0.08, sub=2), A)
    elif kind == "Helmet":
        at = Hc + (0, Rr * 0.4, -Rr * 0.02)
        add("shell", E(at, (Rr * 1.16, Rr * 0.8, Rr * 1.36), pitch=-0.12, deform=half_dome(-0.35), sub=4), P)
        add("stripe", E(at + (0, Rr * 0.02, 0), (Rr * 0.17, Rr * 0.815, Rr * 1.38), pitch=-0.12, deform=half_dome(-0.35), sub=3), A)
        add("peak", E(Hc + (0, Rr * 0.26, Rr * 1.3), (Rr * 0.62, 0.026 * U, Rr * 0.3), pitch=0.18), P)
    elif kind == "HardHat":
        at = Hc + (0, Rr * 0.45, 0)
        add("crown", E(at, (Rr * 1.12, Rr * 0.82, Rr * 1.28), deform=half_dome(-0.3), sub=4), P)
        add("brim", lathe(Hc + (0, Rr * 0.2, 0), [(Rr * 0.9, -0.016 * U), (Rr * 1.42, -0.016 * U), (Rr * 1.44, 0.006 * U), (Rr * 0.9, 0.018 * U)], sz=1.1), P)
        add("ridge", E(at + (0, Rr * 0.02, 0), (Rr * 0.12, Rr * 0.84, Rr * 1.26), deform=half_dome(-0.3), sub=3), A)
    elif kind == "Beanie":
        at = Hc + (0, Rr * 0.4, -Rr * 0.02)
        add("crown", E(at, (Rr * 1.12, Rr * 0.86, Rr * 1.28), pitch=-0.15, deform=half_dome(-0.3), sub=4), P)
        add("cuff", torus(Hc + (0, Rr * 0.2, 0), Rr * 1.06, 0.05 * U, pitch=-0.15, sz=1.14), A)
        add("pompom", E(at + (0, Rr * 0.9, -Rr * 0.14), (Rr * 0.22,) * 3), A)
    elif kind == "Bandana":
        at = Hc + (0, Rr * 0.34, -Rr * 0.02)
        add("cloth", E(at, (Rr * 1.1, Rr * 0.86, Rr * 1.26), deform=half_dome(-0.2), sub=4), P)
        knot = Hc + (0, Rr * 0.14, -Rr * 1.3)
        add("knot", E(knot, (Rr * 0.17,) * 3, sub=2), A)
        for s in (1, -1):
            add(f"tail{s}", cone(knot, knot + (s * Rr * 0.28, -Rr * 0.6, -Rr * 0.25), 0.034 * U, 0.02 * U), A, "hair")
    elif kind == "Headband":
        add("band", torus(Hc + (0, Rr * 0.3, 0), Rr * 0.97, 0.036 * U, pitch=0.18, sz=1.14), P)
        knot = Hc + (0, Rr * 0.50, -Rr * 1.1)
        add("knot", E(knot, (Rr * 0.13,) * 3, sub=2), A)
        for s in (1, -1):
            add(f"tail{s}", cone(knot, knot + (s * Rr * 0.22, -Rr * 0.75, -Rr * 0.3), 0.03 * U, 0.018 * U), A, "hair")
    elif kind == "Visor":
        add("band", torus(Hc + (0, Rr * 0.3, 0), Rr * 0.97, 0.034 * U, pitch=0.15, sz=1.14), A)
        add("peak", E(Hc + (0, Rr * 0.24, Rr * 1.3), (Rr * 0.72, 0.026 * U, Rr * 0.44), pitch=0.22), P)
    elif kind == "NurseCap":
        at = Hc + (0, Rr * 1.08, Rr * 0.5)
        add("cap", Box(at, (Rr * 0.52, 0.075 * U, 0.04 * U), pitch=-0.3), P)
        front = at + (0, 0.004 * U, 0.036 * U)
        add("crossV", Box(front, (0.014 * U, 0.038 * U, 0.012 * U), pitch=-0.3, sub=2), A)
        add("crossH", Box(front, (0.038 * U, 0.014 * U, 0.012 * U), pitch=-0.3, sub=2), A)
    elif kind == "Bow":
        normal = unit(0, 0.78, -0.62)
        knot = Hc + normal * np.array([Rr, Rr, Rr * 1.15]) * 1.12
        for s in (1, -1):
            add(f"loop{s}", E(knot + (s * Rr * 0.44, Rr * 0.06, Rr * 0.08), (Rr * 0.42, Rr * 0.25, Rr * 0.12), pitch=0.9, roll=s * 0.35), P)
            add(f"tail{s}", cone(knot, knot + (s * Rr * 0.28, -Rr * 0.55, -Rr * 0.42), 0.034 * U, 0.022 * U), A)
        add("knot", E(knot + normal * Rr * 0.1, (Rr * 0.2, Rr * 0.2, Rr * 0.15), pitch=0.9, sub=2), A)
    elif kind == "Mask":
        c = HH + (0, -RH * 0.1, 0)
        r = (RH * 0.93, RH * 1.10, RH * 1.17)
        cap(low=0.4, wide=1.0, ear=-0.9, nape=-0.95, c=c, r=r, name="hood")
        for i in range(7):
            a0, a1 = 0.62 - i * (2.6 / 7), 0.62 - (i + 1) * (2.6 / 7)
            p0 = c + (0, math.cos(a0) * r[1], math.sin(a0) * r[2])
            p1 = c + (0, math.cos(a1) * r[1], math.sin(a1) * r[2])
            pp.add(f"crest{i}", T([p0, p1], [0.04 * U, 0.04 * U], seg=8, per=1), A, "head", fuse=False)


HATS = ["Beret", "Cap", "NurseCap", "Bow", "Mask", "Fedora", "Helmet", "HardHat", "Beanie", "Bandana", "Headband", "Cowboy", "Visor", "WideHat", "FlatCap"]
for kind in HATS:
    if want("hat." + kind):
        hat(kind)
        piece("hat." + kind, "hat", voxel=0.0055, wband=0.03)

# ---------------------------------------------------------------------------------------------------------------- tops
OFF = 0.009 * max(SZ, 0.85)      # how far a garment stands off the body
HEM_Y = HIP + 0.06 * SZ


def neck_cut(depth=0.0):
    """Nothing: a garment closes round the neck and its neckband lies over the line (a window cut there showed skin under the band)."""
    return lambda Q: np.zeros(len(Q))


def garment_body(extra=0.0, hem=None, flare=0.0):
    """
    A garment's body: the torso's shapes made bigger, ending flat at its hem (the pelvis's ball would hang under it).
    One that falls past the hips clears the trousers' legs, which stand out wider than the pelvis.
    """
    g = OFF + extra
    torso_parts(g, "g")
    # A yoke round the neck's foot, so that no skin shows between the neckband and the shoulders
    pp.add("gyoke", E((0, NECKF - 0.012 * SZ, -0.02 * SZ + FWD * 0.3), (0.093 * G * SZ + extra, 0.033 * SZ, 0.089 * G * SZ + extra)), P, "chest")
    pp.k.parts = [p for p in pp.k.parts if p["name"] != "gpelvis"]
    hem = HEM_Y if hem is None else hem
    wide = PW + g if hem >= HIP + 0.03 * SZ else max(PW + g, LT[0] + TH0 + OFF * 0.9 + 0.012 * SZ)
    low = max(hem, HIP + 0.03 * SZ)
    pp.add("gpelvis", lathe((0, 0, 0), [(wide * 0.98, low), (lerp(wide, WW + g, 0.5) - 0.002, lerp(low, WAIST, 0.5)), (WW + g - 0.004, WAIST)],
                            sz=(lerp(PD, WD, 0.5) + g) / lerp(wide, WW + g, 0.5), seg=22), P, "hips")
    if hem < HIP + 0.03 * SZ:
        pp.add("gskirts", lathe((0, 0, 0), [(wide + flare, hem), (wide + flare * 0.4, lerp(hem, HIP, 0.6)), (wide, HIP + 0.05 * SZ)],
                               sz=(max(PD, WD) + g + 0.006 * SZ) / wide, seg=22), P, "skirt")


def below(y):
    """Nothing: a garment ends at its hem by its own shape (a cut's rim is stepped)."""
    return lambda Q: np.zeros(len(Q))


def cuts(*fns):
    def cut(Q):
        m = np.zeros(len(Q))
        for fn in fns:
            m = np.maximum(m, fn(Q))
        return m
    return cut


def stripes_on(parts, period=0.05, lo=HIP, hi=SHY):
    period *= SZ
    pp.paint(lambda Q: inside(np.sin((Q[:, 1] - lo) * 2 * math.pi / period) * 0.01 + 0.002, 0.0025) * (Q[:, 1] > lo) * (Q[:, 1] < hi), STRIPE, on=parts)


def hem_band(y, on, depth=0.012):
    pp.paint(lambda Q: inside(Q[:, 1] - (y + depth * SZ), 0.002), SHADE, on=on)


def cuffs(on=("gfore",)):
    c = lerp(EL, WR, 0.8)
    pp.paint(lambda Q: inside(Q[:, 1] - c[1], 0.002) * (np.abs(Q[:, 0]) > CW + 0.03 * SZ), SHADE, on=list(on))


import people_wear
mk = people_wear.Wear(pp, dict(PALM=PALM, WR=WR, EL=EL, SH=SH, AN=AN, KN=KN, LT=LT, BALL=BALL, TW=CW, TD=CD, SZ=SZ, OFF=OFF, WAIST=WAIST, CHEST=CHESTM, NECK=NECKF))
# (the neck's own middle at its foot: it stands behind the middle of the body and is a tenth of it wide)
NKB = V((0, NECKF + 0.024 * SZ, -0.045 * SZ + FWD * 0.3))


def neckline(zone, h=0.012, t=0.0065, up=0.001, wide=0.0735):
    """A band round the neck's opening: it covers the opening's own edge."""
    mk.loop(NKB + (0, up * SZ, 0), (wide - 0.007) * G * SZ, (wide - 0.012) * G * SZ, h * SZ, t * SZ, zone, "chest", tilt=(0, 1, 0.28), seg=36)


def tailored(grow, hem=None, cuff=0.02, thick=0.0075, zone=SHADE, ribs=0, y=None, wide=None, deep=None, bone="hips"):
    """The cuffs turned back and the hem's band, as pieces of their own."""
    if cuff:
        c = lerp(EL, WR, 0.88); mk.loop(c, AF1 + grow + 0.002 * SZ, AF1 + grow + 0.002 * SZ, cuff * SZ, thick * SZ, zone, "foreArm.{s}", tilt=WR - EL, mirror=True, seg=22, n=ribs // 2, wave=0.2 if ribs else 0)
    if hem:
        g = grow; mk.loop((0, HEM_Y + hem * SZ if y is None else y, 0), PW * 0.985 + g if wide is None else wide, (PD * 0.99 + g) if deep is None else deep, hem * SZ, thick * SZ * 0.8, zone, bone, seg=36, n=ribs, wave=0.2 if ribs else 0)


if want("top.Shirt"):
    garment_body(); arm_parts(OFF * 0.8, "g", to=0.96)
    stripes_on(["gribs", "gwaist", "gpelvis", "gupper", "gfore", "gdelt", "gbust", "gtrap"])
    hem_band(HEM_Y, ["gpelvis", "gwaist"])
    neckline(P); tailored(OFF * 0.8, 0.008, cuff=0.012, thick=0.006)
    piece("top.Shirt", "top", "torso,arms", voxel=0.0095, cut=cuts(neck_cut(), below(HEM_Y)))
if want("top.Tee"):
    garment_body(); arm_parts(OFF * 0.9, "g", to=0.5)
    stripes_on(["gribs", "gwaist", "gpelvis", "gupper", "gdelt", "gbust", "gtrap"])
    hem_band(HEM_Y, ["gpelvis", "gwaist"])
    neckline(A); tailored(OFF * 0.9, 0.007, cuff=0, thick=0.005)
    e = lerp(SH, EL, 0.6); mk.loop(e, lerp(AU0, AU1, 0.62) + OFF * 1.2, lerp(AU0, AU1, 0.62) + OFF * 1.2, 0.007 * SZ, 0.005 * SZ, A, "upperArm.{s}", tilt=EL - SH, mirror=True, seg=22)
    piece("top.Tee", "top", "torso", voxel=0.0095, cut=cuts(neck_cut(), below(HEM_Y)))
if want("top.Jacket"):
    garment_body(0.004 * SZ); arm_parts(OFF * 1.2, "g", to=0.96)
    neckline(P, h=0.02, t=0.008, up=0.008, wide=0.075); neckline(A, h=0.0045, t=0.0088, up=0.026, wide=0.0752)
    tailored(OFF * 1.2, 0.02, cuff=0.019, thick=0.009, ribs=32)
    ys = np.linspace(NECKF - 0.02 * SZ, HEM_Y + 0.006 * SZ, 11); mk.add(strip([(0, y, mk.front(0, y) + 0.002 * SZ) for y in ys], [0.0055 * SZ] * 11, 0.006 * SZ), A, "spine")
    mk.plate([(WW * 0.42, WAIST + 0.012 * SZ), (WW * 0.8, WAIST - 0.022 * SZ), (WW * 0.8, WAIST - 0.036 * SZ), (WW * 0.42, WAIST - 0.002 * SZ)], 0.005 * SZ, SHADE, "spine", mirror=True)
    mk.collar_points(0.066 * SZ, zone=P); mk.flap(CW * 0.50, CHESTM + 0.018 * SZ, 0.024 * SZ, 0.018 * SZ, "chest", pocket=0.045 * SZ)
    mk.seam([(0.012 * SZ, SHY - 0.052 * SZ), (CW * 0.5, SHY - 0.055 * SZ), (CW * 0.86, SHY - 0.062 * SZ)], "chest"); mk.back_seam(NECKF - 0.05 * SZ, HEM_Y + 0.03 * SZ)
    piece("top.Jacket", "top", "torso,arms", voxel=0.0095, cut=cuts(neck_cut(0.05 * SZ), below(HEM_Y)))
def follow_thighs(most=0.85):
    """
    A long garment's front goes with the thigh under it (left and right, eased into one another at the middle), so a
    knee that comes up carries the cloth with it instead of standing out through it. It begins at the hip's joint and
    takes the length of a hand to be whole: begun over the joint, the cloth of the belly came up with the knee and
    lay in a ledge before the waist.
    """
    def weigh(Pb, W, bi):
        x, y, z = Pb[:, 0], Pb[:, 2], -Pb[:, 1]
        share = most * smoothstep(-0.03 * SZ, 0.05 * SZ, z) * (1 - smoothstep(LT[1] - 0.18 * SZ, LT[1] - 0.005 * SZ, y))
        left = smoothstep(-0.05 * SZ, 0.05 * SZ, x)
        W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
        # Never the sleeves, whose cuffs hang beside the thighs
        share = share * (1 - np.clip(sum(W[:, bi[b]] for b in ("upperArm.L", "upperArm.R", "foreArm.L", "foreArm.R")) * 2, 0, 1))
        W = W * (1 - share)[:, None]
        W[:, bi["thigh.L"]] += share * left
        W[:, bi["thigh.R"]] += share * (1 - left)
        return W
    pp.k.weigh = weigh


if want("top.Coat"):
    hem = KN[1] - 0.05 * SZ
    garment_body(0.006 * SZ, hem=hem, flare=0.04 * SZ); arm_parts(OFF * 1.3, "g", to=0.96)
    # The back of the skirts on the coat's tail
    pp.add("gtail", E((0, lerp(hem, HIP, 0.55), -PD * 0.7), (PW * 0.7, (HIP - hem) * 0.4, 0.03 * SZ)), P, "coatTail")
    pp.paint(lambda Q: inside(np.abs(Q[:, 0] - 0.004 * SZ) - 0.004 * SZ, 0.0015) * (Q[:, 2] > 0) * (Q[:, 1] < NECKF - 0.05 * SZ), SHADE, on=["gribs", "gwaist", "gpelvis", "gskirts"])
    neckline(SHADE, h=0.018, t=0.009, up=0.004, wide=0.077); tailored(OFF * 1.3, cuff=0.024, thick=0.0085)
    lo = WAIST - 0.02 * SZ; mk.plate([(0.006 * SZ, lo), (0.024 * SZ, lo + 0.02 * SZ), (0.098 * SZ, SHY - 0.085 * SZ), (0.074 * SZ, SHY - 0.066 * SZ), (0.092 * SZ, SHY - 0.026 * SZ), (0.062 * SZ, NECKF - 0.012 * SZ), (0.046 * SZ, NECKF - 0.03 * SZ), (0.040 * SZ, CHESTM)], 0.010 * SZ, SHADE, "chest", lift=0.012 * SZ, mirror=True)
    mk.flap(PW * 0.60, HIP + 0.012 * SZ, 0.036 * SZ, 0.028 * SZ, "skirt"); mk.welt(CW * 0.52, CHESTM + 0.01 * SZ, 0.022 * SZ, 0.0055 * SZ, "chest")
    for y in (WAIST - 0.042 * SZ, WAIST - 0.105 * SZ, HIP - 0.03 * SZ): mk.button(0.016 * SZ, y, 0.0088 * SZ, "spine" if y > HIP + 0.04 * SZ else "skirt")
    mk.sleeve_buttons(AF1 + OFF * 1.3); mk.seam([(CW * 0.60, SHY - 0.09 * SZ), (CW * 0.50, CHESTM - 0.05 * SZ), (WW * 0.62, WAIST), (PW * 0.60, HIP + 0.05 * SZ)], "spine")
    mk.back_seam(NECKF - 0.05 * SZ, hem + 0.02 * SZ); mk.half_belt(WAIST - 0.012 * SZ, WW + OFF)
    follow_thighs()
    piece("top.Coat", "top", "torso,arms", voxel=0.011, cut=cuts(neck_cut(0.06 * SZ), below(hem)))
    # A coat worn open: the shirt in the accent colour between its two fronts, down to the waist
    low = WAIST - 0.03 * SZ; top = NECKF - 0.035 * SZ; tall = (top - low) / 2
    pp.decal((0, low + tall - 0.006 * SZ, 1.0), (0, 0, 1), (0.062 * SZ, tall + 0.008 * SZ), SHADE, outline=opening, rings=8, segs=36, eps=0.003)
    pp.decal((0, low + tall, 1.0), (0, 0, 1), (0.053 * SZ, tall), A, outline=opening, rings=8, segs=36, eps=0.005)
    pp.decal((0, low + tall, 1.0), (0, 0, 1), (0.0016 * SZ, tall * 0.94), A * 0.72, rings=3, segs=12, eps=0.0062)
    for i in range(4): pp.decal((0.0, lerp(top - 0.05 * SZ, low + 0.05 * SZ, i / 3), 1.0), (0, 0, 1), (0.0058 * SZ, 0.0058 * SZ), A * 0.5, rings=3, segs=16, eps=0.0068)
    piece("extra.Front", "top", surface="top.Coat")
    # Or buttoned, with three pairs of buttons on the cloth itself (hung on the hips they went under it with a knee that came up)
    pp.buttons("top.Coat", 0.03 * SZ, [lerp(CHESTM - 0.03 * SZ, HIP + 0.02 * SZ, i / 2) for i in range(3)], 0.012 * SZ, lift=0.012 * SZ)
    piece("extra.Buttons", "accent", surface="top.Coat")
if want("top.Hoodie"):
    # A pullover for a hood (extra.Hood): roomier than a shirt, a ribbed hem and cuffs, a pocket across the front
    garment_body(0.004 * SZ); arm_parts(OFF * 1.25, "g", to=0.96)
    neckline(P); tailored(OFF * 1.25, 0.02, cuff=0.019, thick=0.009, ribs=32)
    pp.paint(lambda Q: pocket_edge(Q, lerp(HEM_Y, WAIST, 0.75), 0.07 * SZ, 0.031 * SZ, 0.0028 * SZ), SHADE, on=["gwaist", "gribs", "gpelvis"])
    piece("top.Hoodie", "top", "torso,arms", voxel=0.0095, cut=cuts(neck_cut(), below(HEM_Y)))
if want("top.ShortCoat"):
    # To the top of the thighs, wide enough at its hem for a skirt under it
    hem = lerp(LT, KN, 0.3)[1]
    garment_body(0.006 * SZ, hem=hem, flare=0.026 * SZ); arm_parts(OFF * 1.4, "g", to=0.96)
    pp.paint(lambda Q: inside(np.abs(Q[:, 0]) - 0.004 * SZ, 0.0015) * (Q[:, 2] > 0) * (Q[:, 1] < NECKF - 0.03 * SZ), SHADE, on=["gribs", "gwaist", "gpelvis", "gskirts"])
    pp.paint(lambda Q: inside(np.maximum(np.abs(np.abs(Q[:, 0]) - PW * 0.62) - 0.026 * SZ, np.abs(Q[:, 1] - (HIP + 0.01 * SZ)) - 0.006 * SZ), 0.0015) * (Q[:, 2] > 0), SHADE, on=["gpelvis", "gskirts"])
    neckline(SHADE, h=0.02, t=0.0095, up=0.006, wide=0.077); tailored(OFF * 1.4, cuff=0.022, thick=0.0085); mk.pockets(PW * 0.6, HIP + 0.012 * SZ, 0.033 * SZ, 0.0095 * SZ, "hips")
    follow_thighs(0.8)
    piece("top.ShortCoat", "top", "torso,arms", voxel=0.0105, cut=cuts(neck_cut(0.02 * SZ), below(hem)))
    pp.zip("top.ShortCoat", NECKF - 0.04 * SZ, hem + 0.006 * SZ, 0.0055 * SZ, 0.004 * SZ)
    piece("extra.Zip", "accent", surface="top.ShortCoat")
    pp.buttons("top.ShortCoat", 0.032 * SZ, [CHESTM - 0.02 * SZ, WAIST - 0.005 * SZ, HIP + 0.05 * SZ], 0.0125 * SZ)
    piece("extra.ShortButtons", "accent", surface="top.ShortCoat")
if want("top.Robe"):
    hem = AN[1] + 0.03 * SZ
    torso_parts(OFF + 0.006 * SZ, "g")
    # Over the trousers' hips, which stand out wider than the pelvis, as the coat goes
    wide = max(PW + OFF + 0.006 * SZ, LT[0] + TH0 + OFF * 0.9 + 0.012 * SZ)
    pp.add("gskirts", lathe((0, 0, 0), [(max(PW * 1.25 + 0.03 * SZ, wide), hem), (max(PW * 1.12 + 0.02 * SZ, wide), lerp(hem, HIP, 0.5)), (wide, HIP - 0.01 * SZ), (PW + OFF + 0.008 * SZ, HIP + 0.075 * SZ)], sz=0.8, seg=22), P, "skirt")
    arm_parts(OFF * 1.8, "g", to=0.96)
    pp.paint(lambda Q: inside(np.abs(Q[:, 0] - 0.004 * SZ) - 0.007 * SZ, 0.0015) * (Q[:, 2] > 0) * (Q[:, 1] < NECKF - 0.05 * SZ), A, on=["gribs", "gwaist", "gpelvis", "gskirts"])
    pp.paint(lambda Q: inside(np.abs(Q[:, 1] - WAIST) - 0.014 * SZ, 0.002), A, on=["gwaist", "gribs", "gpelvis"])
    follow_thighs()
    piece("top.Robe", "top", "torso,arms,legs", voxel=0.013, cut=cuts(neck_cut(0.05 * SZ), below(hem)))
if want("top.Swimsuit"):
    # A one-piece's top: the waist and the lower rib cage (and the bust), ending by its own shape under the collarbones
    g = 0.005
    pp.add("gwaist", BODY.solid(BODY.trunk(HIP - 0.02 * SZ, WAIST + 0.05 * SZ), g), P, "spine")
    pp.add("gribs", BODY.solid(BODY.trunk(WAIST - 0.02 * SZ, CHESTM + 0.045 * SZ), g), P, "chest")
    piece("top.Swimsuit", "top", "")

# ---------------------------------------------------------------------------------------------------------------- bottoms
WAISTBAND = HIP + 0.1 * SZ


def trouser_top(grow=OFF * 0.7):
    pp.add("bpelvis", E((0, HIP + 0.035 * SZ, 0), (PW + grow, 0.1 * SZ, PD + grow), sub=4), P, "hips")
    seat_part(grow, "b")


if want("bottoms.Trousers"):
    trouser_top(); leg_parts(OFF * 0.6, "b", to=0.97)
    c = lerp(KN, AN, 0.955) + (0, 0, -0.006 * SZ); mk.loop(c, SHNH + OFF * 0.72 + 0.001, SHNH + OFF * 0.72 + 0.001, 0.011 * SZ, 0.0045 * SZ, SHADE, "shin.{s}", mirror=True, seg=26)
    mk.loop((0, HIP + 0.088 * SZ, 0), PW * 0.9 + OFF, PD * 0.93 + OFF, 0.012 * SZ, 0.006 * SZ, SHADE, "hips", seg=36); mk.add(E((0, HIP + 0.088 * SZ, PD * 0.93 + OFF + 0.007 * SZ), (0.016 * SZ, 0.0125 * SZ, 0.005 * SZ), sub=3), W, "hips")
    # (the belt's make is a piece of its own, left off under a coat, which it came through at a run)
    n = len(pp.k.parts); mk.trouser_make(HIP + 0.088 * SZ, PW * 0.9 + OFF, PD * 0.93 + OFF); belt = pp.k.parts[n:]; del pp.k.parts[n:]
    piece("bottoms.Trousers", "bottom", "legs", voxel=0.0095)
    pp.k.parts.extend(belt); piece("extra.Belt", "bottom")
if want("bottoms.TuckedTrousers"):
    # The same narrowing into a boot's shaft: a leg that hangs straight came out through it
    trouser_top(); leg_parts(OFF * 0.6, "b", to=0.97, tucked=True)
    mk.loop((0, HIP + 0.088 * SZ, 0), PW * 0.9 + OFF, PD * 0.93 + OFF, 0.012 * SZ, 0.006 * SZ, SHADE, "hips", seg=36); mk.add(E((0, HIP + 0.088 * SZ, PD * 0.93 + OFF + 0.007 * SZ), (0.016 * SZ, 0.0125 * SZ, 0.005 * SZ), sub=3), W, "hips")
    piece("bottoms.TuckedTrousers", "bottom", "legs", voxel=0.0095)
if want("bottoms.Shorts"):
    # A leg of cloth of its own round each thigh (the C# kit's GrownShortsLeg, style guide, "Grown characters", "The
    # body under the clothes"): a straight tube as wide as the thigh's top to 0.6 down the thigh, set out so its inner
    # side is the thigh's own at the hem, with a cuff a shade darker; a tube hugging the thigh read as bare legs
    trouser_top()
    top = LT + (0, 0.015 * SZ, 0)
    hem = lerp(LT, KN, 0.6)
    r = lerp(TH0, TH1, 0.22) + OFF * 0.9
    aside = np.array([lerp(TH0, TH1, 0.22) - lerp(TH0, TH1, 0.6), 0, 0.004 * SZ])
    pp.add("bthigh", T([top + aside * 0.5, hem + aside], [r, r]), P, "thigh.{s}", mirror=True)
    # (and the thigh's own shape under it, or the body came through where the two legs meet)
    sides("bthighin", lambda sd: BODY.legs(-0.12, 0.5, sd), OFF * 0.8, P, "thigh")
    mk.loop(hem + aside + (0, 0.006 * SZ, 0), r + 0.002, r + 0.002, 0.014 * SZ, 0.006 * SZ, SHADE, "thigh.{s}", mirror=True, seg=24)
    piece("bottoms.Shorts", "bottom", "")
if want("bottoms.Skirt") or want("bottoms.LongSkirt"):
    # The waist a skirt is held at: a shirt's own section there, measured (a band by the pelvis's breadth, 2026-12-27, stood
    # round a narrow waist like a hoop)
    mk.under(garment_body)
    _at = (0, WAISTBAND, 0); _side, _fore, _back = mk.reach(_at, (1, 0, 0)), mk.reach(_at, (0, 0, 1)), mk.reach(_at, (0, 0, -1))
    SKW, SKD, SKZ = _side + 0.002 * SZ, (_fore + _back) / 2 + 0.002 * SZ, (_fore - _back) / 2
if want("bottoms.Skirt"):
    hem = lerp(KN[1], HIP, 0.3)
    mk.pleats([(PW * 1.42 + 0.03 * SZ, hem), (PW * 1.23 + 0.02 * SZ, lerp(hem, HIP, 0.55)), (max(PW + OFF, LT[0] + TH0 + 0.02 * SZ), HIP + 0.035 * SZ), (SKW, WAISTBAND + 0.01)], 0.86, P, "skirt", n=18, waist=(SKD / SKW, SKZ))
    mk.loop((0, WAISTBAND, SKZ), SKW, SKD, 0.013 * SZ, 0.0055 * SZ, SHADE, "skirt", seg=40)
    piece("bottoms.Skirt", "bottom", "")
if want("bottoms.UnderSkirt"):
    # What shows of a skirt under a short coat (plan 47 · WD4): from inside the coat's hem down
    hem, over = lerp(KN[1], HIP, 0.3), lerp(LT, KN, 0.3)[1] + 0.014 * SZ
    g = OFF + 0.006 * SZ
    wide = max(PW + g, LT[0] + TH0 + OFF * 0.9 + 0.012 * SZ)
    pp.add("skirt", lathe((0, 0, 0), [(PW * 1.35 + 0.03 * SZ, hem), (wide + 0.014 * SZ, over)], sz=min(0.82, (max(PD, WD) + g + 0.004 * SZ) / wide), seg=24), P, "skirt")
    hem_band(hem, ["skirt"], depth=0.016)
    follow_thighs(0.8)
    piece("bottoms.UnderSkirt", "bottom", "")
if want("bottoms.LongSkirt"):
    # To the ankles in soft folds (plan 47 · WD4); the legs are left out under it, as under a robe
    hem = AN[1] + 0.036 * SZ
    mk.long_skirt([(PW * 1.72 + 0.03 * SZ, hem), (PW * 1.42 + 0.028 * SZ, lerp(hem, HIP, 0.55)), (max(PW + OFF, LT[0] + TH0 + 0.02 * SZ), HIP + 0.02 * SZ), (SKW, WAISTBAND + 0.01)], 0.86, HIP + 0.02 * SZ, n=16, waist=(SKD / SKW, SKZ))
    mk.loop((0, WAISTBAND, SKZ), SKW, SKD, 0.013 * SZ, 0.0055 * SZ, SHADE, "hips", seg=40)
    piece("bottoms.LongSkirt", "bottom", "legs")
if want("bottoms.UnderLongSkirt"):
    # What shows of a long skirt under a coat of either length: within the short one's hem, and within the long one's to over the knee
    hem, over = AN[1] + 0.036 * SZ, lerp(LT, KN, 0.3)[1] + 0.02 * SZ
    g = OFF + 0.006 * SZ
    wide = max(PW + g, LT[0] + TH0 + OFF * 0.9 + 0.012 * SZ)
    mk.long_skirt([(PW * 1.62 + 0.03 * SZ, hem), (wide + 0.022 * SZ, KN[1] - 0.05 * SZ), (wide - 0.006 * SZ, over)], min(0.82, (max(PD, WD) + g + 0.004 * SZ) / wide), HIP + 0.02 * SZ, n=16, over=lambda z: 0.83 * smoothstep(-0.03 * SZ, 0.05 * SZ, z))
    piece("bottoms.UnderLongSkirt", "bottom", "legs")
if want("bottoms.Swim"):
    trouser_top(0.004); leg_parts(0.004, "b", to=0.08)
    piece("bottoms.Swim", "bottom", "")

# ---------------------------------------------------------------------------------------------------------------- shoes, bag, extras
if want("shoes"):
    def flat(Vb):
        Vb = Vb.copy(); Vb[:, 2] = np.maximum(Vb[:, 2], -0.8); return Vb
    g = 0.006 * SZ
    pp.add("heel", E((AN[0], 0.036 * SZ, AN[2] + 0.012 * SZ), (0.04 * SZ + g, 0.036 * SZ + g * 0.5, 0.07 * SZ + g), deform=flat), P, "foot.{s}", mirror=True)
    pp.add("instep", T([AN + (0, 0.012 * SZ, 0), (AN[0], 0.034 * SZ, BALL[2] - 0.02 * SZ)], [SHN1 + g, 0.034 * SZ + g], seg=10, per=2), P, "foot.{s}", mirror=True)
    pp.add("toes", E((BALL[0], 0.026 * SZ, BALL[2] + 0.02 * SZ), (0.044 * SZ + g, 0.026 * SZ + g * 0.5, 0.05 * SZ + g), deform=flat), P, "toe.{s}", mirror=True)
    pp.paint(lambda Q: inside(Q[:, 1] - 0.014 * SZ, 0.0015), A, on=["heel", "toes", "instep"])
    mk.grown_shoe()
    piece("shoes.Shoes", "shoes", "feet", voxel=0.0075, wband=0.03)
    # Tall boots: the same foot, and a shaft over the trouser's leg to a hand under the knee with a band round its top
    top = lerp(AN, KN, 0.76)[1]
    pp.add("heel", E((AN[0], 0.038 * SZ, AN[2] + 0.012 * SZ), (0.042 * SZ + g, 0.038 * SZ + g * 0.5, 0.07 * SZ + g), deform=flat), P, "foot.{s}", mirror=True)
    pp.add("instep", T([AN + (0, 0.012 * SZ, 0), (AN[0], 0.036 * SZ, BALL[2] - 0.02 * SZ)], [SHN1 + g * 1.6, 0.036 * SZ + g], seg=10, per=2), P, "foot.{s}", mirror=True)
    pp.add("toes", E((BALL[0], 0.027 * SZ, BALL[2] + 0.02 * SZ), (0.045 * SZ + g, 0.027 * SZ + g * 0.5, 0.05 * SZ + g), deform=flat), P, "toe.{s}", mirror=True)
    pp.paint(lambda Q: inside(Q[:, 1] - 0.016 * SZ, 0.0015), A, on=["heel", "toes", "instep"])
    over = OFF * 0.6 + 0.006 * SZ
    pp.add("shaft", flat_top(T([AN + (0, -0.004 * SZ, 0), lerp(AN, KN, 0.3) - (0, 0, 0.004 * SZ), CALF - (0, 0, 0.006 * SZ), KN - (0, 0, 0.006 * SZ)], [SHN1 + over * 1.7, SHN1 + over * 1.9 + 0.003 * SZ, SHN0 + over + 0.006 * SZ, TH1 + over * 1.3 + 0.006 * SZ], seg=22, per=4), top), P, "shin.{s}",
           fuse=False, mirror=True)
    # (and the calf's own shape in it, which stands out behind a round shaft)
    for sd, s_ in ((1, "L"), (-1, "R")): pp.add("calf" + s_, flat_top(BODY.solid(BODY.legs(1.05, 1.9, sd), over + 0.004 * SZ), top), P, "shin." + s_, fuse=False)
    at = lerp(CALF, KN, (top - CALF[1]) / (KN[1] - CALF[1]))
    pp.add("band", torus((at[0], top - 0.008 * SZ, at[2] - 0.006 * SZ), lerp(SHN0, TH1, 0.6) + over * 0.9 + 0.006 * SZ, 0.009 * SZ, seg=22, ring=8), SHADE, "shin.{s}", fuse=False, mirror=True)
    piece("shoes.Boots", "shoes", "feet", voxel=0.0075, wband=0.03)
if want("bag"):
    # (laid on the thickest thing it is worn over)
    mk.under(lambda: garment_body(0.012 * SZ, hem=lerp(LT, KN, 0.3)[1], flare=0.026 * SZ))
    mk.rucksack(lerp(WAIST, SHY, 0.52), 1.06 * SZ, (CW * 0.6, slope_top(CW * 0.6, OFF + 0.008 * SZ)), lerp(WAIST, CHESTM, 0.10))
    piece("bag.Bag", "bag")
    # The bags on a strap, a belt and two handles (plan 47 · WD4), laid round the thickest things they are worn over: a vest,
    # and at the hips a coat's skirts
    mk.under(lambda: garment_body(0.012 * SZ, hem=lerp(LT, KN, 0.3)[1], flare=0.026 * SZ))
    k = 1.2 * SZ
    mk.shoulder_bag((CW * 0.56, SHY + 0.01 * SZ), (PW * 1.05, HIP + 0.06 * SZ), HIP + 0.012 * SZ, k, up="chest")
    piece("bag.Shoulder", "bag")
    mk.waist_bag(WAIST - 0.002 * SZ, k)           # over a skirt's waistband, which swings wider than it in a run
    piece("bag.Waist", "bag")
    mk.tote((CW * 0.62, SHY + 0.01 * SZ), (PW * 1.08, HIP + 0.1 * SZ), HIP + 0.04 * SZ, k * 1.08, up="chest")
    piece("bag.Tote", "bag")
if want("extra"):
    NK = V((0, NECKF + 0.02 * SZ, -0.02 * SZ + FWD * 0.3))
    back_ = V((0, 0.007 * SZ, -0.010 * SZ - FWD * 0.28)); wide_ = 0.058 * G * SZ + FWD * 0.12       # (a little up and back: at the nape a jumper's collar stood over it)
    pp.add("wrap", torus(NK + back_, wide_ + 0.004 * SZ, 0.03 * SZ, sx=1.06, seg=24), P, "neck", fuse=False)
    pp.add("wrap2", torus(NK + back_ * 0.8 + (0.004 * SZ, 0.021 * SZ, 0.002 * SZ), wide_ - 0.005 * SZ, 0.022 * SZ, pitch=0.12, roll=0.14, sx=1.1, seg=24), P * 0.7 + SHADE * 0.3, "neck", fuse=False)
    out_ = CD + OFF + (0.05 if CURVED else 0.024) * SZ
    # (its tail through a curve of a dozen points: with four it hung in two straight boards)
    tl = [V(q) for q in (NK + (0.026 * SZ, 0.012 * SZ, CD * 0.3), NK + (0.035 * SZ, 0.004 * SZ, CD * 0.55), (0.044 * SZ, SHY - 0.06 * SZ, out_), (0.043 * SZ, CHESTM - 0.03 * SZ, out_ + 0.004 * SZ), (0.047 * SZ, CHESTM - 0.1 * SZ, out_), (0.049 * SZ, CHESTM - 0.16 * SZ, out_ - 0.004 * SZ))]
    tw = (0.018, 0.02, 0.027, 0.03, 0.032, 0.033); fall, broad = [], []
    for i_ in range(1, 4):
        for u_ in np.linspace(0, 1, 5)[: 5 if i_ == 3 else 4]:
            a_, b_, c_, d_ = tl[i_ - 1: i_ + 3]
            fall.append(0.5 * (2 * b_ + (c_ - a_) * u_ + (2 * a_ - 5 * b_ + 4 * c_ - d_) * u_ ** 2 + (3 * b_ - a_ - 3 * c_ + d_) * u_ ** 3)); broad.append(lerp(tw[i_], tw[i_ + 1], u_) * SZ)
    pp.add("tail", strip(fall, broad, 0.014 * SZ), P, "chest", fuse=False)
    for i in range(4): x = (0.047 - 0.022 + i * 0.0147) * SZ; pp.add(f"tassel{i}", T([(x, CHESTM - 0.096 * SZ, out_), (x, CHESTM - 0.124 * SZ, out_ - 0.002 * SZ)], [0.006 * SZ, 0.0042 * SZ], seg=6), SHADE, "chest", fuse=False)
    piece("extra.Scarf", "accent")
    neckline(P, h=0.012, t=0.0085, up=0.004, wide=0.074)
    piece("extra.Collar", "accent")
    # A hood lying down, for a hoodie or a parka (plan 47 · WD4)
    pp.hood(lambda a: NK + (math.sin(a) * 0.076 * G * SZ, (-0.026 + 0.018 * (0.5 - 0.5 * math.cos(a))) * SZ, (math.cos(a) * 0.068 * G - 0.02 * (0.5 - 0.5 * math.cos(a))) * SZ), "chest", thick=0.86 * SZ, pouch=0.98 * SZ)
    piece("extra.Hood", "top")
    if "top.Hoodie" in pp.k.surfaces:
        pp.cords("top.Hoodie", 0.026 * SZ, NECKF - 0.03 * SZ, NECKF - 0.115 * SZ, 0.0052 * SZ)
        piece("extra.Cords", "accent", surface="top.Hoodie")
    if "top.Shirt" in pp.k.surfaces:
        # A uniform's collar, white, turned down to two points, and its tie (plan 47 · WD7c)
        fz = lambda y, half: pp.front("top.Shirt", y, half * SZ)
        pp.add("collar", torus(NK + (0, -0.014 * SZ, 0), 0.062 * G * SZ, 0.018 * SZ, sx=1.12, seg=20, ring=6), W, "chest", fuse=False)
        points = [(0.018 * SZ, NECKF - 0.004 * SZ, fz(NECKF - 0.02 * SZ, 0.03) + 0.004 * SZ), (0.031 * SZ, NECKF - 0.028 * SZ, fz(NECKF - 0.028 * SZ, 0.04) + 0.005 * SZ),
                               (0.043 * SZ, NECKF - 0.058 * SZ, fz(NECKF - 0.058 * SZ, 0.045) + 0.004 * SZ)]
        halves = [0.021 * SZ, 0.017 * SZ, 0.003 * SZ]
        # A tie has no outline of its own, so each point lies on a pale grey edge that shows on a white shirt
        pp.add("edge", strip([(x, y - 0.002 * SZ, z - 0.004 * SZ) for x, y, z in points], [h + 0.0035 * SZ for h in halves], 0.007 * SZ), W * 0.72, "under", fuse=False, mirror=True)
        pp.add("point", strip(points, halves, 0.007 * SZ), W, "under", fuse=False, mirror=True)
        pp.tie("top.Shirt", NECKF - 0.03 * SZ, HEM_Y + 0.012 * SZ, 0.016 * SZ, 0.011 * SZ, 0.024 * SZ, 0.007 * SZ)
        piece("extra.Tie", "accent", surface="top.Shirt")
    zc = CD + OFF + 0.006 * SZ
    pp.add("bib", Box((0, lerp(WAIST, CHESTM, 0.55), max(zc, WD + OFF + 0.006)), (CW * 0.6, (CHESTM - WAIST) * 0.75, 0.012 * SZ), n=5), P, "chest", fuse=False)
    pp.add("strap", T([(CW * 0.5, CHESTM + 0.02 * SZ, zc), (CW * 0.6, slope_top(CW * 0.6, OFF) + 0.006 * SZ, 0.0), (CW * 0.45, CHESTM, -zc - 0.004), (CW * 0.4, WAIST, -WD - OFF - 0.004)],
                      [0.012 * SZ] * 4, seg=8, per=3), P, "chest", fuse=False, mirror=True)
    pp.add("stud", E((CW * 0.46, CHESTM + 0.0 * SZ, zc + 0.012 * SZ), (0.011 * SZ, 0.011 * SZ, 0.006 * SZ), sub=2), A, "chest", fuse=False, mirror=True)
    piece("extra.Overalls", "bottom")
    # An apron lies on whoever wears it: the bib measured on the clothes under it, the lap a part of a cone round the
    # hips, close over trousers and wide over a skirt (a piece each)
    n = len(pp.k.parts); garment_body(0.002 * SZ)
    ys = np.linspace(WAIST - 0.012 * SZ, CHESTM + 0.05 * SZ, 9); us = np.linspace(-1, 1, 13)
    bib = [[(u * lerp(CW * 0.66, CW * 0.46, i / 8), y, mk.front(u * lerp(CW * 0.66, CW * 0.46, i / 8), y) + 0.007 * SZ) for u in us] for i, y in enumerate(ys)]
    del pp.k.parts[n:]

    def cloth(rows, thick):
        """A piece of cloth given by its rows of points, with a back and an edge."""
        m, w = len(rows), len(rows[0]); X = np.array(rows, float); X = np.concatenate([X.reshape(-1, 3), X.reshape(-1, 3) - (0, 0, thick)])
        q = lambda i, j, b=0: b * m * w + i * w + j
        F = [[q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)] for i in range(m - 1) for j in range(w - 1)] + [[q(i + 1, j, 1), q(i + 1, j + 1, 1), q(i, j + 1, 1), q(i, j, 1)] for i in range(m - 1) for j in range(w - 1)]
        rim = [(0, j) for j in range(w)] + [(i, w - 1) for i in range(1, m)] + [(m - 1, j) for j in range(w - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]
        F += [[q(*a), q(*a, 1), q(*b, 1), q(*b)] for a, b in zip(rim, rim[1:] + rim[:1])]
        return outward((np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1), F))

    for name, profile, sz_ in (("Apron", [(PW + OFF + 0.034 * SZ, lerp(KN[1], HIP, 0.36)), (PW + OFF + 0.03 * SZ, lerp(KN[1], HIP, 0.8)), (PW + OFF + 0.022 * SZ, HIP + 0.05 * SZ), (WW + OFF + 0.012 * SZ, WAIST)], 0.92),
                               ("SkirtApron", [(PW * 1.42 + 0.05 * SZ, lerp(KN[1], HIP, 0.36)), (PW * 1.23 + 0.042 * SZ, lerp(lerp(KN[1], HIP, 0.3), HIP, 0.55)), (max(PW + OFF, LT[0] + TH0 + 0.02 * SZ) + 0.016 * SZ, HIP + 0.035 * SZ), (WW + OFF + 0.016 * SZ, WAIST)], 0.88)):
        pp.add("bib", cloth(bib, 0.006 * SZ), P, "chest", fuse=False)
        hs = [y for _, y in profile]; rows = []
        for t in np.linspace(0, 1, 14):
            y = lerp(hs[0], hs[-1], t); r = float(np.interp(y, hs, [r for r, _ in profile])); round_ = max(0.0, 1 - t / 0.12) ** 2 * 0.16
            rows.append([(math.sin(a) * r, y, math.cos(a) * r * sz_) for a in np.linspace(-0.95 + round_, 0.95 - round_, 17)])
        pp.add("lap", cloth(rows, 0.006 * SZ), P, "skirt", fuse=False)
        pp.add("lapPocket", cloth([[(x * 1.0, y, z + 0.004 * SZ) for x, y, z in row[5:12]] for row in rows[6:11]], 0.004 * SZ), SHADE, "skirt", fuse=False)
        pp.add("tie", torus((0, WAIST - 0.004 * SZ, 0.002), WW + OFF + 0.012 * SZ, 0.0085 * SZ, sz=(WD + OFF + 0.012 * SZ) / (WW + OFF + 0.012 * SZ), seg=28, ring=6), SHADE, "spine", fuse=False)
        for sd in (1, -1):
            x, y, z = bib[-1][-2 if sd > 0 else 1]
            pp.add("strap" + str(sd), T([(x, y - 0.01 * SZ, z), (sd * 0.062 * SZ, NECKF - 0.012 * SZ, 0.026 * SZ), (sd * 0.071 * G * SZ, NECKF + 0.03 * SZ, -0.045 * SZ), (0, NECKF + 0.022 * SZ, -0.122 * SZ)], [0.0065 * SZ] * 4, seg=8, per=3), P, "chest", fuse=False)
        piece("extra." + name, "apron")
    # A vest over the top, to its hem: the shirt shows in a wedge laid on it, as an open coat's does (a wedge cut out of it
    # had a rim in steps), and its two fronts meet in a line below
    # (ending under a skirt's waistband, whose sides and front it would come through lower down)
    foot = WAISTBAND - 0.012 * SZ
    garment_body(0.012 * SZ, hem=foot)
    pp.paint(lambda Q: inside(np.abs(Q[:, 0]) - 0.003 * SZ, 0.0015) * (Q[:, 2] > 0) * (Q[:, 1] < WAIST + 0.03 * SZ), SHADE, on=["gribs", "gwaist", "gpelvis"])
    hem_band(foot, ["gpelvis", "gwaist"])
    low = WAIST + 0.0; top = NECKF + 0.01 * SZ; tall = (top - low) / 2
    pp.decal((0, low + tall - 0.006 * SZ, 1.0), (0, 0, 1), (0.056 * SZ, tall + 0.008 * SZ), SHADE, outline=opening, rings=8, segs=36, eps=0.002)
    pp.decal((0, low + tall, 1.0), (0, 0, 1), (0.047 * SZ, tall), THIRD, outline=opening, rings=8, segs=36, eps=0.004)
    mk.plate([(0.006 * SZ, low - 0.004 * SZ), (0.024 * SZ, low + 0.016 * SZ), (0.070 * SZ, CHESTM + 0.03 * SZ), (0.052 * SZ, CHESTM + 0.05 * SZ), (0.062 * SZ, SHY - 0.028 * SZ), (0.050 * SZ, NECKF - 0.012 * SZ), (0.040 * SZ, SHY - 0.03 * SZ)], 0.007 * SZ, SHADE, "chest", lift=0.006 * SZ, mirror=True)
    for i in range(4): mk.button(0.0, lerp(low - 0.018 * SZ, foot + 0.022 * SZ, i / 3), 0.0082 * SZ, "spine")
    mk.flap(WW * 0.60, lerp(foot, low, 0.34), 0.026 * SZ, 0.014 * SZ, "spine"); mk.welt(CW * 0.60, CHESTM + 0.005 * SZ, 0.02 * SZ, 0.005 * SZ, "chest")
    piece("extra.Vest", "vest", cut=cuts(lambda Q: ((Q[:, 0] / (0.098 * G * SZ)) ** 2 + ((Q[:, 2] + 0.022 * SZ - FWD * 0.3) / (0.094 * G * SZ)) ** 2 < 1) & (Q[:, 1] > SHY), lambda Q: (Q[:, 1] < foot - 0.003 * SZ).astype(float), lambda Q: (np.abs(Q[:, 0]) > CW * 1.02).astype(float)))
    # The tie a vest is worn with lies in its opening, on the shirt that shows there
    pp.tie("extra.Vest", NECKF - 0.012 * SZ, WAIST + 0.03 * SZ, 0.0145 * SZ, 0.010 * SZ, 0.019 * SZ, 0.006 * SZ)
    piece("extra.VestTie", "accent", surface="extra.Vest")
    mz = CD + OFF + 0.012 * SZ + (0.03 * SZ if CURVED else 0)
    pp.add("field", E((CW * 0.45, CHESTM + 0.03 * SZ, mz - 0.006 * SZ), (0.03 * SZ, 0.03 * SZ, 0.008 * SZ), sub=3), "#F2D23C", "chest", fuse=False)
    pp.add("facetA", Box((CW * 0.45, CHESTM + 0.03 * SZ, mz), (0.017 * SZ, 0.005 * SZ, 0.004 * SZ), roll=0.6, sub=2), "#2A2630", "chest", fuse=False)
    pp.add("facetB", Box((CW * 0.45, CHESTM + 0.03 * SZ, mz), (0.017 * SZ, 0.005 * SZ, 0.004 * SZ), roll=-0.6, sub=2), "#2A2630", "chest", fuse=False)
    piece("extra.GalacticMark", "", colours="true")

# ---------------------------------------------------------------------------------------------------------------- held
PR = PALM * MIR                  # the right hand, on -X
if want("held"):
    add = lambda name, shape, zone, bone: pp.add(name, shape, zone, bone, fuse=False)
    add("rod", cone(PR, PR + (-0.05, 0.5, 0.85), 0.011, 0.005), "#54423A", "hand.R")
    add("reel", E(PR + (0, 0.05, 0.085), (0.02,) * 3, sub=2), "#B0B4BE", "hand.R")
    piece("held.Rod", "", colours="true")
    tip = PR + (-0.02, 0.62, 0.42); hoop = tip + (0, 0.06, 0.09)
    add("pole", cone(PR, tip, 0.011, 0.009), "#B08854", "hand.R")
    add("hoop", torus(hoop, 0.1, 0.009, pitch=0.5, seg=16, ring=6), "#B0B4BE", "hand.R")
    add("bag", E(hoop + (0, -0.085, 0.02), (0.082, 0.1, 0.082)), "#EEEEE4", "hand.R")
    piece("held.Net", "", colours="true")
    can = V((-0.16, CROWN + 0.22, -0.2))
    add("shaft", T([PR, can], [0.011, 0.011], seg=8, per=1), K, "hand.R")
    add("canopy", lathe(can, [(0.4, -0.03), (0.37, 0.025), (0.22, 0.085), (0.03, 0.115)], pitch=-0.4, roll=0.3, seg=22), P, "hand.R")
    add("rim", torus(can + (0, -0.03, 0), 0.39, 0.015, pitch=-0.4, roll=0.3, seg=22, ring=6), A, "hand.R")
    piece("held.Parasol", "parasol")
    top = V((-SH[0] - 0.06, SHY + 0.3 * SZ, -0.1))
    add("handle", T([PR, top], [0.014, 0.013], seg=8, per=1), "#966C42", "hand.R")
    add("head", T([top + (0, -0.04, 0.2), top, top + (0, 0.04, -0.22)], [0.008, 0.024, 0.008], seg=8, per=3), "#969AA6", "hand.R")
    piece("held.Pickaxe", "", colours="true")
    along = unit(0.55, 0.84, 0); roll = -math.atan2(0.55, 0.84)
    gb = V((-0.04 * SZ, HIP + 0.06 * SZ, max(PD, CD) + OFF + 0.06 * SZ))
    add("body", E(gb, (0.15 * SZ, 0.13 * SZ, 0.04 * SZ), roll=roll), P, "spine")
    add("bout", E(gb + along * 0.17 * SZ, (0.11 * SZ, 0.09 * SZ, 0.038 * SZ), roll=roll), P, "spine")
    add("neck", T([gb + along * 0.24 * SZ, gb + along * 0.58 * SZ], [0.018 * SZ, 0.016 * SZ], seg=8, per=1), A, "spine")
    add("hole", E(gb + along * 0.08 * SZ + (0, 0, 0.034 * SZ), (0.035 * SZ, 0.035 * SZ, 0.01 * SZ), sub=2), K, "spine")
    piece("held.Guitar", "guitar")
    at = V((-SH[0] - 0.01 - 0.9 * (R - R0), SHY + 0.1 * SZ, 0.03))             # clear of the larger head's hair
    add("box", Box(at, (0.06, 0.07, 0.15)), P, "chest")
    add("grip", T([at + (0, 0.08, -0.06), at + (0, 0.08, 0.06)], [0.011, 0.011], seg=8, per=1), P, "chest")
    add("lens", lathe(at + (0, 0.005, 0.14), [(0.042, 0), (0.042, 0.045), (0.032, 0.05)], pitch=math.pi / 2, seg=14), A, "chest")
    piece("held.Camera", "camera")
    ring = max(PW, WW) + 0.075 * SZ
    add("ring", torus((0, HIP + 0.08 * SZ, 0.004), ring, 0.05 * SZ, seg=32, ring=8), P, "hips")
    for i in range(4):
        a = (i + 0.5) * math.pi / 2
        add(f"stripe{i}", E((math.sin(a) * ring, HIP + 0.08 * SZ, 0.004 + math.cos(a) * ring), (0.034 * SZ, 0.053 * SZ, 0.053 * SZ), yaw=a, sub=2), A, "hips")
    piece("held.FloatRing", "float")

pp.export(out)
