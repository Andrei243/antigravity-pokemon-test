# Drapion (No. 452) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/drapion.py -- <the export's Drapion.glb> <out.glb>
# From its two pictures: a scorpion that carries its head on a tower. A round pink trunk low on four short clawed legs; out
# of its front a neck of thick rings, pink and plum by turns, that climbs forward to a broad flat head with a wide open maw,
# white forked mandibles at the corners, small white eyes under blue brows; from behind the head two arms that arch out and
# down, each four great pointed scales, plum and pink, then a plum ball with a blue spot and two white claws; and the tail
# the same again. The colour is the 3D picture's plum and rose, not the old violet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, boxy, inside, smoothstep, unit, spline, outward, srgb, args, sibling

G = sibling("gabite")
g, ramp, claw, share, over, eyes5, ringed, Place, follow = G.g, G.ramp, G.claw, G.share, G.over, G.eyes5, G.ringed, G.Place, G.follow
ball = sibling("riolu").ball
poly = sibling("pidgeotto").poly

ROSE, ROSELT, ROSEDK = "#C583A5", "#DEA2C2", "#8F5D7A"
PLUM, PLUMLT, PLUMDK = "#93396F", "#B45390", "#5E2347"
BLUE, BLUEDK, MAW, GUM, INK = "#1493D8", "#0B69A6", "#4A1838", "#A83F7C", "#1B121A"
WHITE = [(0, "#C2BFC8"), (0.3, "#E6E5EA"), (1, "#F2F2F4")]
TONES = {"rose": (ROSEDK, ROSE, ROSELT), "plum": (PLUMDK, PLUM, PLUMLT)}


def lit(V, c, r, tone):
    """A loose piece's colours: dark beneath, light above."""
    a, m, z = TONES[tone]; return ramp(np.clip((V[:, 2] - c[2]) / (2 * r) + 0.5, 0, 1), [(0, a), (0.45, m), (1, z)])


HC, YAW, PITCH = np.array([0.0, -0.232, 0.462]), -14, 0
NECK = [(0, 0.04, 0.205), (0, -0.03, 0.255), (0, -0.09, 0.308), (0, -0.142, 0.36), (0, -0.185, 0.41)]


def add_trunk(b):
    b.add("trunk", ell((0, 0.152, 0.195), (0.142, 0.156, 0.128)), ROSE, "body"); b.add("chest", ell((0, 0.06, 0.185), (0.112, 0.1, 0.105)), ROSE, "body")
    b.paint(lambda P: 0.6 * inside(P[:, 2] - 0.15, 0.06), ROSEDK, on=["trunk", "chest"]); b.paint(lambda P: 0.55 * smoothstep(0.24, 0.32, P[:, 2]), ROSELT, on=["trunk"])
    b.paint(lambda P: inside(np.abs(P[:, 1] - 0.236 - 0.25 * (P[:, 2] - 0.2)) - 0.026, 0.005), PLUM, on=["trunk"])          # the plum band before the tail
    for i, (p, r, w, tone, bone) in enumerate(zip(NECK, (0.112, 0.102, 0.093, 0.085, 0.08), (0.055, 0.05, 0.047, 0.045, 0.04), ("plum", "rose", "plum", "rose", "plum"), ("body", "body", "body", "head", "head"))):
        p = np.array(p); d = unit(*(np.array(NECK[min(i + 1, 4)]) - np.array(NECK[max(i - 1, 0)]))); V, F = ball(p, (r, r * 0.94, w), (1, 0, 0), d, sub=4, deform=boxy(2.5)); b.add(f"ring{i}", (V, F), None, bone, tint=lit(V, p, r, tone), fuse=False, surface="shell")


def add_legs(b):
    for s in (1, -1):
        t = "R" if s > 0 else "L"
        for n, bone, h, k, f in (("fore", "leg", (0.075, 0.05, 0.19), (0.152, 0.0, 0.165), (0.182, -0.035, 0.075)), ("aft", "hind", (0.092, 0.175, 0.19), (0.164, 0.192, 0.165), (0.2, 0.182, 0.075))):
            if s < 0 and n == "fore":
                f = (0.18, -0.06, 0.075)
            H, K, F_ = [over(q, s) for q in (h, k, f)]; b.add(n + t, tube([H, K, F_], [0.066, 0.061, 0.037], seg=20), ROSE, bone + t); d = unit(*(F_ - K)); p = F_ + d * 0.012
            sh, c = claw([F_ - d * 0.006, F_ + d * 0.018 - (0, 0, 0.006), F_ + d * 0.028 - (0, 0, 0.03), F_ + (0.012 * s, -0.012, -0.073)], 0.0365, WHITE, seg=16); b.add("nail" + n + t, sh, None, bone + t, tint=c, fuse=False, surface="shell")
    b.paint(lambda P: 0.5 * inside(P[:, 2] - 0.1, 0.04), ROSEDK, on=["fore", "aft"]); b.paint(lambda P: 0.5 * smoothstep(0.17, 0.215, P[:, 2]), ROSELT, on=["fore", "aft"])


MOUTH = [(-0.098, -0.018), (-0.082, 0.008), (-0.05, 0.017), (0, 0.02), (0.05, 0.017), (0.082, 0.008), (0.098, -0.018), (0.094, -0.05), (0.078, -0.058), (0.066, -0.043), (0.05, -0.066), (0.034, -0.049), (0.017, -0.07), (0, -0.052), (-0.017, -0.07), (-0.034, -0.049), (-0.05, -0.066), (-0.066, -0.043), (-0.078, -0.058), (-0.094, -0.05)]


def add_head(b):
    h = Place(b, HC, yaw=YAW, pitch=PITCH); loc = lambda P: (P - h.c) @ h.M
    h.add("skull", ell((0, 0.004, 0.024), (0.132, 0.108, 0.066), deform=boxy(2.3)), ROSE); h.add("jaw", ell((0, 0.0, -0.058), (0.118, 0.104, 0.043), deform=boxy(2.4)), ROSE); h.add("core", ell((0, 0.018, -0.018), (0.12, 0.09, 0.06)), ROSE)
    h.add("snout", ell((0, -0.07, 0.034), (0.09, 0.05, 0.034)), ROSE); h.add("socket", ell((0.083, -0.062, 0.05), (0.044, 0.042, 0.038)), ROSE, both=True)
    m = lambda P: poly(loc(P)[:, 0], loc(P)[:, 2], MOUTH, 0.0035) * (loc(P)[:, 1] < 0.0)
    b.paint(lambda P: 0.5 * smoothstep(0.05, 0.09, loc(P)[:, 2]), ROSELT, on=["skull", "socket", "snout"]); b.paint(lambda P: 0.55 * inside(loc(P)[:, 2] + 0.075, 0.02), ROSEDK, on=["jaw"])
    b.paint(m, GUM); b.paint(lambda P: m(P) * inside(-0.02 + 1.2 * np.abs(loc(P)[:, 0]) ** 2 * 0 - loc(P)[:, 2], 0.012), MAW)
    # studs on the brow and a point on the crown, a tooth in the middle of the lip
    for i, (x, y, z, d, L, r, tone) in enumerate(((0.0, -0.005, 0.082, (0, -0.1, 1), 0.052, 0.0165, "rose"), (0.036, -0.072, 0.068, (0.15, -0.75, 0.6), 0.03, 0.0145, "dk"), (-0.036, -0.072, 0.068, (-0.15, -0.75, 0.6), 0.03, 0.0145, "dk"), (0, -0.108, 0.026, (0, -0.1, -1), 0.034, 0.013, "rose"))):
        p, d = np.array([x, y, z]), unit(*d); sh, _ = claw([p - d * 0.008, p + d * L * 0.4, p + d * L], r, seg=10); h.add(f"stud{i}", sh, ROSELT if tone == "rose" else ROSEDK, fuse=False, surface="shell")
    for s in (1, -1):
        # the blue brow over each eye, drawn up to a point outward
        P = [over(p, s) for p in ((0.046, -0.104, 0.069), (0.118, -0.062, 0.079), (0.05, -0.082, 0.086), (0.112, -0.05, 0.09), (0.128, -0.052, 0.146), (0.084, -0.088, 0.099))]; h.add(f"brow{s}", hull(P), BLUE, fuse=False, surface="shell")
        # the mandible: a stout root at the mouth's corner, one tine down and in, one out
        o = over((0.108, -0.09, -0.004), s); sh, c = claw([o + over((0.0, 0.02, 0.012), s), o + over((0.012, -0.022, -0.012), s), o + over((0.006, -0.034, -0.056), s), o + over((-0.016, -0.03, -0.098), s)], 0.0315, WHITE, seg=16); h.add(f"tine{s}", sh, None, tint=c, fuse=False, surface="shell")
        q = o + over((0.008, -0.018, -0.012), s); sh, c = claw([q, q + over((0.034, -0.006, -0.004), s), q + over((0.076, -0.004, -0.002), s)], 0.0245, WHITE, seg=14); h.add(f"prong{s}", sh, None, tint=c, fuse=False, surface="shell")
    return h


def scale(b, name, bone, c, d, L, r, tone, n):
    """One scale of an arm: round at its foot and drawn to a point along d, a ridge down its outer face, looking along n."""
    c, d = np.array(c, float), unit(*d); V, F = tube([c - d * L * 0.42, c - d * L * 0.16, c + d * L * 0.16, c + d * L * 0.58], [r * 0.74, r, r * 0.86, r * 0.03], seg=20, per=6)
    n = np.array(n, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n); q = V - c; a, z = q @ x, q @ n; V = V + np.outer(a * -0.12, x); V = V + np.outer(0.16 * np.clip(r * 0.5 - np.abs(a), 0, 1) * np.sign(z) * (np.abs(z) > r * 0.2), n)
    b.add(name, outward((V, F)), None, bone, tint=lit(V, c, L * 0.5, tone), fuse=False, surface="shell")


def fist(b, name, bone, c, r, look_, horns):
    """The ball at an arm's end: plum, a blue spot on the face it shows, two white claws curved toward one another."""
    c = np.array(c, float); V, F = ell(c, (r, r, r), sub=4); b.add("ball" + name, (V, F), None, bone, tint=lit(V, c, r, "plum"), fuse=False, surface="shell")
    n = unit(*look_); V, F = ball(c + n * r * 0.83, (r * 0.46, r * 0.2, r * 0.5), unit(*np.cross((0, 0, 1.0), n)), (0, 0, 1), sub=3); b.add("spot" + name, (V, F), BLUE, bone, fuse=False, surface="shell")
    for i, (a, m, e) in enumerate(horns):
        a = unit(*a); p = c + a * r * 0.86; sh, k = claw([p - a * r * 0.2, p + a * r * 0.5, p + a * r * 0.62 + np.array(m) * r * 0.62, p + a * r * 0.3 + np.array(e) * r * 1.42], r * 0.41, WHITE, seg=16); b.add(f"horn{name}{i}", sh, None, bone, tint=k, fuse=False, surface="shell")


def add_arms(b):
    for s in (1, -1):
        t = "R" if s > 0 else "L"; A = "arm" + t; front = over((0.35, -1, 0.1), s)
        # the left arm hangs beside it and the right one before it: both on one line would run off the game's cell
        lag = (0.0, 0.012, 0.03, 0.05, 0.08) if s < 0 else (0, 0, 0, 0, 0)
        for i, (c, d, L, r, tone) in enumerate((((0.142, -0.128, 0.5), (0.1, 0.05, 1), 0.2, 0.062, "plum"), ((0.212, -0.145, 0.493), (0.5, 0.05, 0.9), 0.172, 0.055, "rose"), ((0.27, -0.168, 0.456), (0.76, 0.05, 0.72), 0.172, 0.055, "plum"), ((0.312, -0.195, 0.405), (0.92, 0.05, 0.5), 0.166, 0.053, "rose"))):
            scale(b, f"scale{t}{i}", A, over((c[0] * 0.94, c[1] + lag[i], c[2]), s), over(d, s), L, r, tone, front)
        c = over((0.294, -0.222 + lag[4] * 1.35, 0.312), s)
        fist(b, t, A, c, 0.067, over((0.62, -0.75, 0.18), s), [(over((-0.72, -0.62, 0.32), s), over((-0.5, -0.5, -0.5), s), over((-0.45, -0.3, -1.0), s)), (over((0.3, -0.3, -0.9), s), over((0.3, -0.35, -0.6), s), over((-0.1, -0.45, -1.0), s))])
        b.add("root" + t, outward(tube([over((0.03, -0.1, 0.4), s), over((0.09, -0.115, 0.455), s), over((0.14, -0.128, 0.485), s)], [0.045, 0.046, 0.04], seg=14)), PLUM, "body", fuse=False, surface="shell")


def add_tail(b):
    for i, (c, d, L, r, tone) in enumerate((((0.035, 0.285, 0.21), (0.3, 0.6, 0.55), 0.14, 0.069, "rose"), ((0.088, 0.322, 0.215), (0.7, 0.3, 0.66), 0.148, 0.061, "plum"), ((0.13, 0.33, 0.252), (0.8, 0.2, 0.6), 0.142, 0.056, "rose"), ((0.148, 0.318, 0.31), (0.94, 0.05, 0.34), 0.132, 0.052, "plum"))):
        scale(b, f"tailscale{i}", "tail", c, d, L, r, tone, (0.6, -0.7, 0.3))
    fist(b, "T", "tail", (0.148, 0.29, 0.394), 0.061, (0.3, -0.9, 0.3), [((-0.75, -0.2, 0.62), (-0.35, 0, 0.8), (0.25, -0.1, 1.05)), ((0.8, 0.0, 0.6), (0.4, 0, 0.8), (-0.15, -0.1, 1.15))])


EYE = [(-1.0, -0.1), (-0.72, 0.36), (-0.1, 0.6), (0.6, 0.88), (0.95, 0.98), (1.0, 0.2), (0.82, -0.46), (0.3, -0.92), (-0.3, -0.9), (-0.8, -0.56)]


def look(u, v):
    mix = lambda c, d, col, e: c * (1 - inside(d - 1, e)[:, None]) + srgb(col)[None] * inside(d - 1, e)[:, None]
    c = mix(np.tile(srgb("#F1F1F2"), (len(u), 1)), np.hypot((u + 0.04) / 0.27, (v + 0.02) / 0.4), "#17121A", 0.12); return mix(c, np.hypot((u + 0.04) / 0.09, (v - 0.04) / 0.13), "#C9C9D0", 0.2)


def drapion(src, out):
    k = Kit(src, coat="shell"); b = g.Bird(k)
    add_trunk(b); add_legs(b); h = add_head(b); tree = b.skin(0.0068, 4)
    for s in (1, -1):
        t = "R" if s > 0 else "L"
        ringed(b, tree, "foreseam" + t, over((0.166, -0.017, 0.125) if s > 0 else (0.166, -0.03, 0.125), s), over((0.3, -0.35, -0.9), s), -170, 170, 0.0034, "leg" + t, colour=PLUMDK, ref=over((-1, 0, 0), s), n=25, far=0.09); ringed(b, tree, "aftseam" + t, over((0.182, 0.187, 0.12), s), over((0.4, -0.1, -0.9), s), -170, 170, 0.0034, "hind" + t, colour=PLUMDK, ref=over((-1, 0, 0), s), n=25, far=0.09)
    add_arms(b); add_tail(b)
    ob = b.build(voxel=0.0068, smooth=4, band=0.005, wband=0.03); share(ob, "armR", "body", 0.5); share(ob, "armL", "body", 0.5)
    P = [h.at((0.085 * s, -0.094, 0.052)) for s in (1, -1)]; N = [h.way((0.5 * s, -1, 0.14)) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.0345, 0.0285), EYE, look, ROSE, INK, rim=PLUMDK, rimwide=1.14, cut=(0.14, 0.4), shut=0.92, lw=0.2)
    k.export(out)


if __name__ == "__main__":
    drapion(*args())
