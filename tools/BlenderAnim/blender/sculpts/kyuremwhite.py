# Kyurem-White (and, through kyurem_fused, Kyurem-Black) sculpted on the skeleton and clips of the game's own export of
# the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kyuremwhite.py -- <the export's Kyurem-White.glb> <out.glb>
#
# Another body (a fusion): Kyurem's head and ice on the fused dragon's upright frame. The form's skeleton is Zekrom's
# and Reshiram's (body (0, 0, 0.44), head (0, -0.04, 0.6), arms (+-0.11, -0.03, 0.56), wings (+-0.06, 0.03, 0.56),
# tail (0, 0.06, 0.32), legs (+-0.07, 0, 0.3)), so the body, legs and arms are the dragon's own functions, run
# through a kit that recolours, leaves out and moves their parts (OneSide); the head is Kyurem's own, moved onto the
# fused neck and grown, its eyes laid by Kyurem's own eye function. No base script is edited.
#
# From the pictures, Kyurem-White, largest mass first: the long tail behind (as long as the model is tall: a white
# root, a grey turbine drum in dark bands, a ragged white frill trailing from its end); the white feathered wing on its
# left (-X, Reshiram's) and Kyurem's ice wing on its right (+X); the upright white body, a spiky white bib at the
# chest, grey lower belly and great grey thighs, ice on the shoulders, the right forearm, the shins and the claws;
# the long white neck; Kyurem's head in its ice helmet with the yellow crests along its sides and shards up off the
# crown, yellow eyes, and Reshiram's white mane swept up and back off the back of the head.
# Kyurem-Black: the long dark tail behind (a dark grey drum in black bands, a segmented tail tapering to a black
# point); Zekrom's dark wing of fingers on its left (-X) and Kyurem's ice wing on its right (+X); a heavy dark body,
# a pale grey belly, pale thighs plated in black, the right forearm a gauntlet of ice, ice claws; Kyurem's head with a
# dark jaw and Zekrom's dark crest swept back off the crown.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, ring_band, blade, srgb, unit, on_ell, sibling, args

ky = sibling("kyurem_first")
ICE, ICE2, YELLOW, CLAWC = ky.ICE, ky.ICE2, ky.YELLOW, ky.CLAW

# White's own colours
WHITE, WSHADE, GREYW = "#EEF0F5", "#D6DAE4", "#B3B8C3"
DRUM, DRUMBAND, DRUMFACE = "#A8ADB7", "#7E838D", "#8A8F99"
# Black's own colours
BGREY, BBLACK, BPALE = "#4C4E57", "#202127", "#C2C5CC"

H2 = {"white": np.array([0.0, -0.205, 0.845]), "black": np.array([0.0, -0.175, 0.825])}
HS = 1.18                                   # Kyurem's head grown a little: it must read on a tall body


class OneSide(Kit):
    """A kit that runs another script's functions with parts recoloured, left out, moved or kept to one side."""
    swap, names, skip, drop, move = {}, {}, (), (), None

    def add(self, name, shape, color, bone, fuse=True, mirror=False, glow=None, surface=None, carve=False):
        if any(name.startswith(s) for s in self.skip):
            return
        n0 = len(self.parts)
        Kit.add(self, name, shape, color, bone, fuse=fuse, mirror=mirror, glow=glow, surface=surface, carve=carve)
        new = [p for p in self.parts[n0:] if p["bone"] not in self.drop]
        del self.parts[n0:]
        for p in new:
            for pre, c in self.names.items():
                if p["name"].startswith(pre):
                    p["color"] = srgb(c)
            if isinstance(color, str) and color in self.swap and not any(p["name"].startswith(q) for q in self.names):
                p["color"] = srgb(self.swap[color])
            if self.move is not None:
                p["V"] = self.move(np.array(p["V"], float))
            self.parts.append(p)

    painting = True

    def paint(self, mask, color, on=None):
        if self.painting:
            Kit.paint(self, mask, self.swap.get(color, color) if isinstance(color, str) else color, on)

    def run(self, fn, swap=None, names=None, skip=(), drop=(), move=None, paints=True):
        self.swap, self.names, self.skip, self.drop, self.move = swap or {}, names or {}, skip, drop, move
        self.painting = paints
        fn(self)
        self.swap, self.names, self.skip, self.drop, self.move, self.painting = {}, {}, (), (), None, True


WING_SWING = 30.0     # the left wing turned out about its root, so the back camera sees its face, not its edge


def swing(root, deg):
    """Points turned about the upright through root: positive takes what lies behind out toward -X."""
    a = math.radians(deg)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
    return lambda V: root + (V - root) @ R.T


def grow(fusion):
    h = H2[fusion]
    return lambda V: h + (V - ky.H) * HS


def head(k, fusion):
    names = {"jaw": "#C9CDD6"} if fusion == "white" else {"jaw": "#34353C"}
    k.run(ky.head, names=names, move=grow(fusion))


def shard(k, name, base, d, length, width, thick, bone, color=ICE, up=None, sink=0.02):
    ky.spike(k, name, base, d, length, width, thick, bone, color=color, up=up, sink=sink)


def ice_wing(k):
    """Kyurem's own ice wing, its right one, moved onto the form's right wing joint; its white cones left out."""
    off = np.array([0.06, 0.03, 0.56]) - np.array([0.07, -0.02, 0.44])
    k.run(ky.wings, drop=("wingL",), skip=("cone",), move=lambda V: V + off)


def pauldrons(k, x=0.15, y=-0.04, z=0.62, r=0.075):
    for s, sd in ((1, "R"), (-1, "L")):
        c = np.array((x * s, y, z))
        P = [c + np.array(p) * np.array([s, 1, 1]) * r for p in
             ((0.0, -0.9, 0.6), (1.0, -0.6, 0.4), (1.1, 0.5, 0.3), (0.2, 0.9, 0.7), (-0.6, 0.3, 0.9), (-0.7, -0.6, 0.5),
              (0.9, -0.2, -0.7), (0.4, 0.6, -0.8), (-0.3, -0.5, -0.6), (0.6, 0.0, 1.2))]
        k.add(f"pauldron{sd}", hull(P), ICE, f"arm{sd}", fuse=False, surface="shell")
        shard(k, f"pauldronshard{sd}", c + np.array((0.4 * s, 0.2, 0.8)) * r, np.array((0.5 * s, 0.4, 0.8)), 0.09,
              0.05, 0.032, f"arm{sd}", color=ICE2)


def gauntlet(k, a, b, r, bone="armR"):
    """Ice cased round a forearm from a (the elbow) to b (past the fist): a faceted block of ice."""
    a, b = np.array(a, float), np.array(b, float)
    d = unit(*(b - a)); u = np.cross(d, (0, 0, 1.0)); u /= np.linalg.norm(u); w = np.cross(u, d)
    P = []
    for t, rr in ((0.0, 0.8), (0.35, 1.05), (0.7, 1.1), (1.0, 0.85)):
        c = a + (b - a) * t
        for ang in (20, 95, 160, 215, 290, 340):
            q = math.radians(ang + 25 * t)
            P.append(c + r * rr * (math.cos(q) * u + math.sin(q) * w) * (1.1 if ang in (20, 340) else 1.0))
    P.append(b + d * r * 0.6)
    k.add("gauntlet", hull(P), ICE, bone, fuse=False, surface="shell")
    shard(k, "gauntletshard", a + (b - a) * 0.45 + u * r, u * 0.8 + d * 0.2 + w * 0.3, 0.08, 0.05, 0.03, bone,
          color=ICE2)


# --- Kyurem-White ---------------------------------------------------------------------------------------------------------
def white_body(k):
    rs = sibling("reshiram_first")
    lower = {"hips": GREYW, "thigh": GREYW, "shin": GREYW, "foot": GREYW}
    k.run(rs.body, swap={rs.WHITE: WHITE}, names=lower, skip=("band", "hipfeather"))
    k.run(rs.legs, swap={rs.WHITE: WHITE, rs.CLAW: ICE2}, names=lower, skip=("shinfeather",))
    k.run(rs.arms, swap={rs.WHITE: WHITE, rs.CLAW: ICE2})
    k.run(rs.wings, swap={rs.WHITE: WHITE, rs.SHADE: WSHADE, rs.CLAW: ICE2}, drop=("wingR",),
          move=swing(np.array([-0.06, 0.03, 0.58]), WING_SWING))
    # the grey lower belly, under the white chest
    from sculptkit import inside
    k.paint(lambda P: inside(0.43 - P[:, 2], 0.01) * inside(P[:, 1] - 0.02, 0.02), GREYW, on=["torso", "hips"])
    # the spiky white bib hanging at the chest's front
    for j, (x, z, L) in enumerate(((0.0, 0.58, 0.12), (0.04, 0.565, 0.1), (-0.04, 0.565, 0.1), (0.025, 0.51, 0.08),
                                   (-0.025, 0.51, 0.08))):
        shard(k, f"bib{j}", (x, -0.14, z), (x * 2.5, -0.35, -1), L, 0.05, 0.03, "body", color=WHITE)
    # ice on the shins' fronts and the right forearm
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        P = np.array([(0.1, 0.03, 0.2), (0.15, 0.04, 0.2), (0.1, 0.0, 0.07), (0.16, 0.01, 0.07), (0.13, -0.01, 0.2),
                      (0.135, -0.03, 0.07), (0.13, 0.03, 0.23), (0.13, -0.02, 0.13)]) * m
        k.add(f"greave{sd}", hull(P), ICE, f"leg{sd}", fuse=False, surface="shell")
    gauntlet(k, (0.125, -0.12, 0.5), (0.135, -0.27, 0.465), 0.05)
    pauldrons(k, x=0.115, y=-0.04, z=0.585, r=0.066)


def white_tail(k):
    k.add("tailroot", tube([(0, 0.06, 0.36), (0, 0.15, 0.33), (0.02, 0.24, 0.31)], [0.085, 0.07, 0.062]), WHITE,
          "tail")
    c0, d = np.array([0.02, 0.22, 0.31]), unit(0.22, 1, -0.04)
    L, R = 0.24, 0.088
    k.add("drum", lathe(c0, d, [(0, 0.0), (0.06, 0.0), (R, 0.03), (R, L - 0.02), (R - 0.012, L), (0, L)], seg=48),
          DRUM, "tail", fuse=False, surface="shell")
    for j, v in enumerate((0.08, 0.16)):
        k.add(f"drumband{j}", ring_band(c0 + d * v, d, R + 0.004, 0.018, thick=0.01), DRUMBAND, "tail", fuse=False,
              surface="shell")
    k.add("drumface", lathe(c0, d, [(0, L - 0.004), (0.06, L - 0.004), (0.06, L + 0.008), (0, L + 0.008)], seg=40),
          DRUMFACE, "tail", fuse=False, surface="shell")
    # the ragged white frill trailing from the drum's end, rising behind
    e = c0 + d * L
    up = np.array([0.0, 0.0, 1.0]); up = up - d * (up @ d); up /= np.linalg.norm(up)
    out = [(-0.02, -0.05), (0.1, -0.08), (0.14, -0.04), (0.2, -0.06), (0.26, 0.0), (0.22, 0.04), (0.28, 0.08),
           (0.2, 0.1), (0.22, 0.15), (0.12, 0.13), (0.12, 0.18), (0.04, 0.12), (-0.02, 0.08)]
    k.add("frill", slab(out, e, d, up, 0.03), WHITE, "tail", fuse=False, surface="fur")
    for j, (t, a, L2) in enumerate(((0.3, 120, 0.09), (0.55, 75, 0.1), (0.8, 30, 0.09))):
        b = e + d * (0.26 * t) + up * 0.05
        dd = math.cos(math.radians(a)) * d + math.sin(math.radians(a)) * up
        shard(k, f"frillspike{j}", b, dd, L2, 0.045, 0.028, "tail", color=WSHADE)


def white_mane(k):
    """Reshiram's white mane off the back of Kyurem's head: locks down the nape, one long lock swept up and back."""
    h = H2["white"]
    for j, (x, L) in enumerate(((0.0, 0.2), (0.045, 0.16), (-0.045, 0.16))):
        b = h + (x, 0.09, 0.03)
        k.add(f"lock{j}", blade([b, b + (x * 0.6, 0.09, -0.05), b + (x * 1.1, 0.14, -L)], [0.045, 0.036, 0.016],
                                (1, 0, 0), 0.6), WHITE, "head")
    S = [h + (0.0, 0.1, 0.06), h + (0.025, 0.16, 0.12), h + (0.06, 0.24, 0.16), h + (0.1, 0.32, 0.16),
         h + (0.14, 0.38, 0.13)]
    k.add("streamer", blade(S, [0.052, 0.048, 0.042, 0.032, 0.016], (0.4, 0, 1), 0.5), WHITE, "head")
    # tufts at the chin
    shard(k, "chintuft", h + (0, -0.04, -0.09), (0, 0.3, -1), 0.07, 0.05, 0.028, "head", color=WHITE)


# --- Kyurem-Black ---------------------------------------------------------------------------------------------------------
def black_body(k):
    zk = sibling("zekrom_first")
    ice = {zk.BLUE: ICE2}
    sw = {zk.GREY: BGREY, "#5E616C": BPALE, **ice}
    k.run(zk.body, swap=sw)
    k.run(zk.legs, swap=sw, paints=False)       # no ovals on the legs: the thighs are plated in black at their sides
    k.run(zk.arms, swap=sw)
    from sculptkit import inside
    # the great pale belly between the dark plates, down onto the thighs' inner fronts
    k.paint(lambda P: inside(np.sqrt((P[:, 0] / 0.14) ** 2 + ((P[:, 2] - 0.37) / 0.19) ** 2) - 1, 0.008)
            * inside(P[:, 1] + 0.0, 0.01), BPALE, on=["torso", "hips", "thigh", "chest"])
    # black plates on the thighs' outer sides
    k.paint(lambda P: inside(0.165 - np.abs(P[:, 0]), 0.006) * inside(P[:, 2] - 0.36, 0.01), BBLACK, on=["thigh"])
    k.run(zk.wings, swap={zk.GREY: BGREY}, drop=("wingR",), move=swing(np.array([-0.08, 0.07, 0.6]), 25.0))
    gauntlet(k, (0.205, -0.1, 0.48), (0.21, -0.3, 0.385), 0.085)
    pauldrons(k, x=0.18, y=-0.04, z=0.63, r=0.08)


def black_tail(k):
    k.add("tailroot", tube([(0, 0.05, 0.36), (0, 0.14, 0.33), (0.02, 0.22, 0.31)], [0.1, 0.085, 0.075]), BGREY, "tail")
    c0, d = np.array([0.02, 0.2, 0.31]), unit(0.22, 1, -0.04)
    L, R = 0.2, 0.1
    k.add("drum", lathe(c0, d, [(0, 0.0), (0.07, 0.0), (R, 0.03), (R, L - 0.02), (R - 0.014, L), (0, L)], seg=48),
          BGREY, "tail", fuse=False, surface="scales")
    for j, v in enumerate((0.1,)):
        k.add(f"drumband{j}", ring_band(c0 + d * v, d, R + 0.004, 0.05, thick=0.012), BBLACK, "tail", fuse=False,
              surface="scales")
    k.add("drumface", lathe(c0, d, [(0, L - 0.004), (0.075, L - 0.004), (0.075, L + 0.008), (0, L + 0.008)], seg=40),
          BBLACK, "tail", fuse=False, surface="metal")
    # the segmented tail on from the drum, tapering to a black point
    e = c0 + d * L
    T = [e, e + d * 0.1 + (0, 0, 0.0), e + d * 0.2 + (0, 0, -0.01), e + d * 0.28 + (0, 0, -0.01)]
    k.add("tailend", tube(T, [0.07, 0.06, 0.045, 0.03]), BGREY, "tail")
    for j, (v, r) in enumerate(((0.12, 0.059),)):
        k.add(f"tailband{j}", ring_band(e + d * v, d, r, 0.028, thick=0.012), BBLACK, "tail", fuse=False,
              surface="scales")
    shard(k, "tailtip", e + d * 0.27, d, 0.12, 0.06, 0.04, "tail", color=BBLACK, up=(0, 0, 1), sink=0.03)
    for j, (v, a) in enumerate(((0.1, 1), (0.2, -1))):
        shard(k, f"tailfin{j}", e + d * v + np.array((0, 0, 0.05)), np.array((0.4 * a, 0.6, 0.7)), 0.07, 0.045, 0.03,
              "tail", color=BBLACK)


def black_crest(k):
    """Zekrom's dark crest off the back of Kyurem's head, swept back over the nape."""
    h = H2["black"]
    C = [h + (0, 0.04, 0.06), h + (0, 0.1, 0.1), h + (0.02, 0.17, 0.1), h + (0.05, 0.23, 0.08)]
    k.add("crest", blade(C, [0.04, 0.038, 0.03, 0.02], (1, 0, 0), 0.6), BGREY, "head")
    shard(k, "cresttip", h + (0.05, 0.23, 0.08), (0.35, 0.8, 0.1), 0.07, 0.04, 0.03, "head", color=BBLACK,
          up=(0, 0, 1), sink=0.03)


# --- the eyes: Kyurem's own, moved with its head -----------------------------------------------------------------------------
def eyes(k, state, fusion):
    g = grow(fusion)
    E = g(ky.on_ell(ky.H + (0, 0.01, 0.01), ky.HR, ky.DE) + np.array([-0.004, -0.012, -0.005]))
    look = ky.eye_look(state, ky.eye_open, ky.LID, ky.CK, line=0.2)
    m = np.array([-1, 1, 1.0])
    half = (0.037 * HS, 0.027 * HS)
    k.decal(E, ky.DE, half, look, eps=0.005, rings=20, segs=56, outline=ky.EYE_OUT)
    k.decal(E * m, ky.DE * m, half, lambda u, v: look(-u, v), eps=0.005, rings=20, segs=56,
            outline=lambda th: ky.EYE_OUT(math.pi - th))


def kyurem_fused(src, out_path, fusion="white"):
    k = OneSide(src, coat="fur" if fusion == "white" else "scales")
    if fusion == "white":
        white_body(k)
        white_tail(k)
    else:
        black_body(k)
        black_tail(k)
    ice_wing(k)
    head(k, fusion)
    if fusion == "white":
        white_mane(k)
    else:
        black_crest(k)
    k.build(voxel=0.0075, smooth=4, band=0.006)
    k.eye_states(lambda state: eyes(k, state, fusion))
    k.export(out_path)


if __name__ == "__main__":
    kyurem_fused(*args(), fusion="white")
