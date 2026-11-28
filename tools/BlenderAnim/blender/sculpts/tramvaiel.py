# Tramvaiel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tramvaiel.py -- <the export's Tramvaiel.glb> <out.glb>
#
# The design (Carpathia No. 10199, the Streetcar Pokémon; picture 10199-Tramvaiel.jpg): a small round toy tram car,
# a rounded box low on four small wheels, cream above and red below with a dark grey band between. The face is its
# front: two large rounded-square windows for eyes (light blue glass, a dark outline, brown pupils with a glint), a
# small round headlamp for a nose between them just over the band, a little smile on the red and a dark U of a bumper
# under it. On the roof one pantograph: a grey base, a diamond of arms with knuckles and a contact bar across. On the
# +X side (the side the picture shows) a double door near the front and windows behind it; windows along the -X side;
# behind, a rear window, two tail lamps and a rear bar. The picture's sparks are dropped.
#
# The line's frame (Tramvaior is tram(..., grown=True)): the palette, the rounded box and its surface (N, surface_x,
# surface_y), belt(), wheel(), pantograph(), the window eyes and the side windows.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, eye_look, boxy, hull, lathe, slab, sheet, outward, inside, args

CREAM, RED, BAND = "#F1E6C6", "#DB3A36", "#4B4547"
DARK, STEEL, HUB = "#3E3A3C", "#9A9AA2", "#B3B1B6"
GLASS, RIM, INK = "#CBE4EE", "#4E3E32", "#3A2C24"
SIDEGLASS, LIT = "#6E6A72", "#F6C844"
LAMP = "#FFF3D2"
N = 3.2                     # the body's squareness (boxy)


class Car:
    """A car's rounded box: centre c and half sizes h (x, y, z)."""
    def __init__(self, c, h):
        self.c, self.h = np.array(c, float), np.array(h, float)

    def shape(self):
        return ell(self.c, self.h, deform=boxy(N), sub=5)

    def x_at(self, y, z):
        a, b, cc = self.h
        q = 1 - abs((y - self.c[1]) / b) ** N - abs((z - self.c[2]) / cc) ** N
        return a * max(q, 0) ** (1 / N)

    def y_front(self, x, z, sign=-1):
        a, b, cc = self.h
        q = 1 - abs(x / a) ** N - abs((z - self.c[2]) / cc) ** N
        return self.c[1] + sign * b * max(q, 0) ** (1 / N)


def belt(car, z, height, off=0.0022, thick=0.008):
    """A loose dark band round the car at height z: a sheet on the box's own section there, its seam behind."""
    a, b, cc = car.h
    q = 1 - abs((z - car.c[2]) / cc) ** N
    A, Bb = a * q ** (1 / N), b * q ** (1 / N)
    def at(u, v):
        th = math.pi / 2 + 2 * math.pi * u
        co, si = np.cos(th), np.sin(th)
        x = A * np.sign(co) * np.abs(co) ** (2 / N)
        y = Bb * np.sign(si) * np.abs(si) ** (2 / N)
        gx = np.sign(x) * np.abs(x / A) ** (N - 1) / A
        gy = np.sign(y) * np.abs(y / Bb) ** (N - 1) / Bb
        g = np.sqrt(gx * gx + gy * gy) + 1e-9
        P = np.stack([car.c[0] + x + off * gx / g, car.c[1] + y + off * gy / g,
                      np.full_like(x, z) + (v - 0.5) * height], axis=-1)
        return P
    return outward(sheet(at, 121, 3, thick))


def wheel(c, r, w):
    """A wheel turning about X: a dark tyre, its hub boss on the outer (+X) face."""
    return lathe(c, (1, 0, 0), [(0, -w / 2), (r * 0.94, -w / 2), (r, -w / 2 + w * 0.2), (r, w / 2 - w * 0.2),
                                (r * 0.94, w / 2), (0, w / 2)])


def hub(c, r, w):
    return lathe(np.array(c) + np.array([w / 2 - 0.002, 0, 0]), (1, 0, 0),
                 [(0, 0), (r * 0.5, 0), (r * 0.5, 0.007), (r * 0.22, 0.011), (0, 0.011)])


def pantograph(k, base, s, bone, name="panto"):
    """The pantograph on the roof at base (x, y, z of the roof): a grey base block, two lower arms rising apart to
    knuckles, two upper arms crossing to the contact bar, which runs across the car (X) with its ends bent down."""
    bx, by, bz = base
    k.add(name + "base", hull([(bx + dx * 0.058 * s, by + dy * 0.034 * s, bz + dz) for dx in (-1, 1) for dy in (-1, 1)
                               for dz in (-0.008 * s, 0.016 * s)] +
                              [(bx + dx * 0.036 * s, by + dy * 0.022 * s, bz + 0.028 * s) for dx in (-1, 1) for dy in (-1, 1)]),
          STEEL, bone, fuse=False, surface="metal")
    r = 0.0105 * s
    z0, zk, zt = bz + 0.026 * s, bz + 0.072 * s, bz + 0.118 * s
    for sd in (1, -1):
        k.add(name + "low%d" % (sd > 0), outward(tube([(bx + 0.016 * s * sd, by, z0), (bx + 0.056 * s * sd, by, zk)], [r, r])),
              STEEL, bone, fuse=False, surface="metal")
        k.add(name + "knee%d" % (sd > 0), outward(ell((bx + 0.056 * s * sd, by, zk), (0.016 * s,) * 3, sub=2)), STEEL,
              bone, fuse=False, surface="metal")
        k.add(name + "up%d" % (sd > 0), outward(tube([(bx + 0.056 * s * sd, by + 0.006 * s * sd, zk),
                                                     (bx - 0.032 * s * sd, by + 0.006 * s * sd, zt)], [r, r])),
              STEEL, bone, fuse=False, surface="metal")
    k.add(name + "bar", outward(tube([(bx - 0.088 * s, by, zt - 0.014 * s), (bx - 0.074 * s, by, zt + 0.002 * s),
                                      (bx + 0.074 * s, by, zt + 0.004 * s), (bx + 0.090 * s, by, zt - 0.012 * s)],
                                     [0.012 * s] * 4)), "#A8A8B0", bone, fuse=False, surface="metal")


def superellipse(n):
    def out(th):
        return 1.0 / (abs(math.cos(th)) ** n + abs(math.sin(th)) ** n) ** (1 / n)
    return out


def sup(u, v, n):
    return (np.abs(u) ** n + np.abs(v) ** n) ** (1 / n)


def window_open(u, v):
    c = np.tile(srgb(GLASS), (len(u), 1))
    # the glass's glint: a pale streak low on the outer side
    g = (np.abs((u - 0.42) + (v + 0.45) * 0.6) < 0.09) & (v < -0.15) & (v > -0.75)
    c[g] = srgb("#FFFFFF")
    return c


def window_look(state):
    """A window eye in a state: the glass is the lid (the window is the design's eye), its dark outline always."""
    base = eye_look(state, window_open, srgb(GLASS), srgb(INK), line=0.15)
    def f(u, v):
        c = base(u, v)
        c[sup(u, v, 4) > 0.84] = srgb(RIM)
        return c
    return f


def pupil_look(iris):
    def f(u, v):
        r = np.sqrt(u * u + v * v)
        c = np.tile(srgb(iris), (len(u), 1))
        c[r < 0.56] = srgb("#2A1C14")
        return c
    return f


def side_window(k, car, y, z, hw, hh, side, colour, lit):
    """A window on a flank: a dark frame on the body and the glass, lit (a glowing loose pane) or dark with a
    cream cross bar (a patch)."""
    x = car.x_at(y, z) * side
    n = (side, 0, 0)
    if lit:
        k.decal((x, y, z), n, (hw * 1.18, hh * 1.12), DARK, eps=0.003, outline=superellipse(5), rings=8, segs=40)
        pane = slab([(-hw + 0.006, -hh), (hw - 0.006, -hh), (hw, -hh + 0.006), (hw, hh - 0.006), (hw - 0.006, hh),
                     (-hw + 0.006, hh), (-hw, hh - 0.006), (-hw, -hh + 0.006)],
                    (x + side * 0.0072, y, z), (0, side, 0), (0, 0, 1), 0.005)
        k.add("pane%.3f%d" % (y, side), pane, colour, "body" if car.c[1] < 0.3 else "tail", fuse=False, glow=LIT)
    else:
        def look(u, v):
            c = np.tile(srgb(colour), (len(u), 1))
            c[sup(u, v, 5) > 0.82] = srgb(DARK)
            return c
        k.decal((x, y, z), n, (hw * 1.15, hh * 1.1), look, eps=0.003, outline=superellipse(5), rings=14, segs=48)


def door(k, car, y, z, hw, hh, glasscol):
    """The double door on the +X flank: cream leaves with tall windows over red panels, a dark frame and middle."""
    x = car.x_at(y, z)
    def look(u, v):
        c = np.tile(srgb(CREAM), (len(u), 1))
        c[v < 0.02] = srgb(RED)
        leaf = np.abs(u) - 0.485
        win = (np.abs(leaf) < 0.37) & (v > 0.18) & (v < 0.84)
        c[win] = srgb(glasscol)
        pan = (np.abs(leaf) < 0.37) & (v < -0.16) & (v > -0.84)
        c[pan] = srgb("#B92C2A")
        c[(np.abs(u) < 0.13) | (np.abs(u) > 0.84) | (v > 0.9) | (v < -0.92)] = srgb(DARK)
        return c
    k.decal((x, y, z), (1, 0, 0), (hw, hh), look, eps=0.0095, outline=superellipse(8), rings=32, segs=96)


def tram(src, out, grown=False):
    k = Kit(src, coat="plastic")
    g = 1.0 if not grown else 1.08
    if not grown:
        front = Car((0, 0, 0.302), (0.198, 0.24, 0.246))
        cars = [front]
    else:
        front = Car((0, -0.08, 0.352), (0.238, 0.32, 0.262))
        rear = Car((0, 0.566, 0.352), (0.232, 0.236, 0.262))
        cars = [front, rear]
    zc, hz = front.c[2], front.h[2]
    zband = zc - hz * 0.205                         # the band, a little under the middle
    for i, car in enumerate(cars):
        k.add("car%d" % i, car.shape(), CREAM, "body" if i == 0 else "tail")
        k.add("belt%d" % i, belt(car, zband, 0.024 * g), BAND, "body" if i == 0 else "tail", fuse=False)
    # Red below the band, a faint line where the roof's dome meets the walls
    k.paint(lambda P: inside(P[:, 2] - zband, 0.003), RED)
    zroof = zc + hz * 0.62

    # Wheels: two pairs under the front car (the leg and hind bones), one more pair under the rear car
    rw, ww = 0.052 * g, 0.036 * g
    wx = front.h[0] - 0.03 * g
    wheels = [(front.c[1] - front.h[1] * 0.62, "leg{s}"), (front.c[1] + front.h[1] * 0.58, "hind{s}")]
    if grown:
        wheels.append((rear.c[1] + rear.h[1] * 0.5, "tail"))
    for y, bone in wheels:
        c = (wx, y, rw + 0.001)
        k.add("wheel%.2f" % y, wheel(c, rw, ww), DARK, bone, fuse=False, mirror=True, surface="metal")
        k.add("hub%.2f" % y, hub(c, rw, ww), HUB, bone, fuse=False, mirror=True, surface="metal")
    for i, car in enumerate(cars):
        ch = car.h
        k.add("chassis%d" % i, hull([(dx * (ch[0] - 0.105), car.c[1] + dy * (ch[1] - 0.12), dz)
                                     for dx in (-1, 1) for dy in (-1, 1) for dz in (0.058 * g, car.c[2] - ch[2] + 0.03)]),
              DARK, "body" if i == 0 else "tail", fuse=False, surface="metal")

    # The face on the front
    yF = front.y_front(0, zc)
    ex, ez = 0.086 * g, zc + 0.045 * g
    ehw, ehh = 0.063 * g, 0.076 * g
    eye_at = (ex, front.y_front(ex, ez), ez)
    # The nose: a little round headlamp between the windows, just over the band
    k.add("nose", outward(ell((0, front.y_front(0, zband + 0.03 * g) - 0.004, zband + 0.03 * g), (0.017 * g, 0.012, 0.017 * g),
                              sub=3)), LAMP, "body", fuse=False, glow=LAMP if grown else None)
    # The smile, a short curve on the red
    zs = zband - 0.05 * g
    def smile(u, v):
        c = np.tile(srgb(RED), (len(u), 1))
        c[np.abs(v - (0.45 - 0.9 * (1 - u * u))) < 0.32] = srgb("#7A1C1A")
        return c
    k.decal((0, front.y_front(0, zs), zs), (0, -1, 0), (0.036 * g, 0.014 * g), smile, eps=0.003, rings=12, segs=48)
    # The bumper: a dark U across the lower front, its ends turned up
    zb = zband - 0.105 * g
    pts = [(-0.118 * g, zb + 0.040 * g), (-0.104 * g, zb + 0.008 * g), (-0.05 * g, zb), (0.05 * g, zb),
           (0.104 * g, zb + 0.008 * g), (0.118 * g, zb + 0.040 * g)]
    k.add("bumper", outward(tube([(x, front.y_front(x, z) - 0.014 * g, z) for x, z in pts], [0.0165 * g] * len(pts))),
          DARK, "body", fuse=False, surface="metal")
    if grown:
        # Brows over the windows, inner ends low: a hard-working look
        a = math.radians(14)
        bz = ez + ehh + 0.024 * g
        k.decal((ex - 0.004, front.y_front(ex, bz), bz), (0, -1, 0), (0.05 * g, 0.0115 * g), INK,
                up=(-math.sin(a), 0, math.cos(a)), eps=0.003, outline=superellipse(2.6), rings=10, segs=48, mirror=True)
        # Headlamps beside the smile, a grille under it, a steel fender and its plate under the bumper
        for sd in (1, -1):
            lx, lz = 0.150 * g * sd, zband - 0.045 * g
            k.add("lamp%d" % (sd > 0), outward(ell((lx, front.y_front(lx, lz) - 0.003, lz), (0.022, 0.012, 0.022), sub=3)),
                  "#FFD860", "body", fuse=False, glow="#FFD860")
        zg = zb + 0.042 * g
        def grille(u, v):
            c = np.tile(srgb(DARK), (len(u), 1))
            c[(np.abs(np.sin(u * math.pi * 3.5)) < 0.35) & (np.abs(v) < 0.6)] = srgb("#77737A")
            return c
        k.decal((0, front.y_front(0, zg), zg), (0, -1, 0), (0.048 * g, 0.017 * g), grille, eps=0.003,
                outline=superellipse(5), rings=10, segs=56)
        yf = front.y_front(0, zb) - 0.028
        k.add("fender", hull([(dx * 0.19, yf + dy, zb - 0.034 + dz) for dx in (-1, 1) for dy in (-0.006, 0.03)
                              for dz in (0, 0.03)]), STEEL, "body", fuse=False, surface="metal")
        k.add("plate", hull([(dx * 0.052, yf + dy, zb - 0.075 + dz) for dx in (-1, 1) for dy in (-0.006, 0.03)
                             for dz in (0, 0.046)]), "#8C8C94", "body", fuse=False, surface="metal")

    # The flanks: the door on +X near the front, windows behind it, windows all along -X
    zw = zc + 0.06 * g
    dy0 = front.c[1] - front.h[1] + (0.12 if not grown else 0.2)
    door(k, front, dy0, zc - 0.02 * g, 0.05 * g, 0.175 * g, LIT if grown else SIDEGLASS)
    step = 0.09 * g
    if not grown:
        ys_p = [dy0 + 0.088 + i * 0.08 for i in range(3)]
        ys_m = [dy0 - 0.01 + i * 0.08 for i in range(4)]
    else:
        ys_p = [dy0 + 0.11 + i * 0.085 for i in range(3)]
        ys_m = [dy0 - 0.02 + i * 0.085 for i in range(4)]
    for y in ys_p:
        side_window(k, front, y, zw, 0.033 * g, 0.058 * g, 1, LIT if grown else SIDEGLASS, grown)
    for y in ys_m:
        side_window(k, front, y, zw, 0.033 * g, 0.058 * g, -1, LIT if grown else SIDEGLASS, grown)
    last = front
    if grown:
        # The bellows between the cars, ribbed, and the rear car's lit windows and its own pantograph
        y0, y1 = front.c[1] + front.h[1] - 0.03, rear.c[1] - rear.h[1] + 0.03
        for i in range(6):
            y = y0 + (y1 - y0) * i / 5
            k.add("rib%d" % i, outward(ell((0, y, zc + 0.01), (0.198, 0.016, 0.218), deform=boxy(3.0), sub=3)),
                  DARK if i % 2 == 0 else "#5A5558", "tail", fuse=False)
        for sd in (1, -1):
            for i in range(5):
                side_window(k, rear, rear.c[1] + (i - 2) * 0.064, zw, 0.024, 0.056 * g, sd, LIT, True)
        pantograph(k, (0, rear.c[1] + 0.01, rear.c[2] + rear.h[2] - 0.004), 1.08, "tail", "pantorear")
        last = rear
    # Behind: a rear window, two tail lamps, a rear bar
    lb = "body" if not grown else "tail"
    ry = last.y_front(0, zw, sign=1)
    def rear_glass(u, v):
        c = np.tile(srgb(LIT if grown else SIDEGLASS), (len(u), 1))
        c[sup(u, v, 4) > 0.86] = srgb(DARK)
        return c
    k.decal((0, ry, zw), (0, 1, 0), (0.11 * g, 0.062 * g), rear_glass, eps=0.003, outline=superellipse(4),
            rings=14, segs=56)
    for sd in (1, -1):
        tx, tz = 0.105 * g * sd, zband - 0.085 * g
        k.add("tail%d" % (sd > 0), outward(ell((tx, last.y_front(tx, tz, sign=1) + 0.002, tz), (0.02, 0.011, 0.02), sub=3)),
              "#E8402E", lb, fuse=False, glow="#E8402E")
    # The front pantograph
    pantograph(k, (0, front.c[1] + 0.0, zc + hz - 0.004), 1.0 if not grown else 1.3, "body")

    ob = k.build(voxel=0.006 if not grown else 0.0086, smooth=4, band=0.008, wband=0.05)

    def lay(state):
        k.decal(eye_at, (0, -1, 0), (ehw, ehh), window_look(state), eps=0.0035, outline=superellipse(4),
                rings=20, segs=56, mirror=True)
        if state in ("Open", "Fierce"):
            dz = 0.0 if state == "Open" else -0.012 * g
            pr = 0.027 * g
            px, pz = ex - 0.008 * g, ez - 0.006 * g + dz
            k.decal((px, front.y_front(px, pz), pz), (0, -1, 0), (pr, pr), pupil_look("#E0962F" if grown else "#7A5536"),
                    eps=0.0055, rings=12, segs=44, mirror=True)
            for sd in (1, -1):
                hx, hz_ = sd * px + 0.010 * g, pz + 0.011 * g
                k.decal((hx, front.y_front(hx, hz_), hz_), (0, -1, 0), (0.0075 * g, 0.0075 * g), "#FFFFFF", eps=0.0075,
                        rings=6, segs=24)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    tram(*args())
