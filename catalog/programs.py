"""The CAD programs that this catalog uses.

---
architecture: [ARCH-FOLDER-01]
"""

from cbf.backends import MitCad, SolidCraft

PROGRAMS = {"solidcraft": SolidCraft, "mitcad": MitCad}
NAMES = {"solidcraft": "SolidCraft", "mitcad": "MitCAD"}
