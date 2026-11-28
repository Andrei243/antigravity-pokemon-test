# Sableye-Carpathia (plan 46 · Nos. 250, 11302), the salt-mine Sableye, laid over Sableye's own script (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sableyecarpathia.py -- <the export's Sableye-Carpathia.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/11302-Carpathian-Sableye.jpg) and its brief (CP-dex-5-forms.md,
# "250. Carpathian Sableye: from the salt mines"): Sableye's own crouching goblin body, ears, claws and pose, the body
# pale pink rock salt crusted with whiter patches in place of purple; the gem eyes, the chest gem and the two back gems
# clear amber salt crystal in a brown setting; a little cluster of salt cubes, white and pale orange, on each shoulder.
# The base's body is kept whole: its colours are module globals read as it builds (set below), and the cubes and the
# crust are laid on its kit just before it is meshed (the Mega Dynamax forms' wrap of Kit.build).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, hull, unit, sibling, args

SALT = "#D9B8BF"            # the body's pale pink salt (sampled from the picture's coat between its white flecks)
CRUST = "#F4ECEC"           # the whiter crust in patches over it
AMBER, AMBER_DEEP, SETTING = "#E2803A", "#CF6A28", "#7A3C1C"
CUBE_WHITE, CUBE_PEACH = "#F6F2EF", "#ECA868"

m = sibling("sableye")
m.PURPLE = SALT
m.GEM, m.GEM_RIM, m.GEM_GLOW = AMBER, SETTING, AMBER
m.RED, m.RED_GLOW = AMBER_DEEP, AMBER_DEEP


def cube(c, edge, turn, tilt):
    """A salt cube: eight corners of a box of that edge about c, turned about z and tipped about x (a hull)."""
    a, t = math.radians(turn), math.radians(tilt)
    ex = np.array([math.cos(a), math.sin(a), 0.0])
    ey = np.array([-math.sin(a), math.cos(a), 0.0])
    ez = np.array([0.0, 0.0, 1.0])
    ey, ez = ey * math.cos(t) + ez * math.sin(t), -ey * math.sin(t) + ez * math.cos(t)
    h = edge / 2
    return hull([np.array(c) + ex * i * h + ey * j * h + ez * q * h for i in (-1, 1) for j in (-1, 1) for q in (-1, 1)])


def crust(P):
    """Whiter patches of crust: a few long waves of the place, their tops taken as flecks some 0.015 to 0.03 across."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    n = (np.sin(x * 97 + 1.3) * np.sin(y * 89 + 0.4) + np.sin(z * 103 + x * 41 + 2.1) * 0.8
         + np.sin(y * 71 - z * 77 + 0.7) * 0.6)
    return np.clip((n - 0.95) / 0.1, 0, 1)


def salted(k):
    k.coat = "shell"                                       # rock salt, hard where Sableye's coat was fur
    # the cubes on each shoulder, seated in the top of the upper arm: a large one, two smaller, one tipped over
    for s, side in ((1, "R"), (-1, "L")):
        mm = np.array([s, 1, 1.0])
        for j, (c, e, turn, tilt, col) in enumerate([
                ((0.112, -0.05, 0.293), 0.044, 18, 6, CUBE_PEACH),
                ((0.142, -0.068, 0.272), 0.032, -25, 14, CUBE_WHITE),
                ((0.094, -0.022, 0.296), 0.03, 40, -10, CUBE_WHITE),
                ((0.13, -0.035, 0.29), 0.024, 5, 30, CUBE_PEACH)]):
            k.add(f"cube{side}{j}", cube(np.array(c) * mm, e, turn * s, tilt), col, f"arm{side}", fuse=False,
                  surface="shell")
    k.paint(crust, CRUST)


_build, _laid = Kit.build, []
def build(self, *a, **kw):
    if not _laid:               # the first build is the body's; the eyes' five states build after it
        _laid.append(True)
        salted(self)
    return _build(self, *a, **kw)
Kit.build = build


if __name__ == "__main__":
    m.sableye(*args())
