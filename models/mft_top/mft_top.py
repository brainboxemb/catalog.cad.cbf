"""The top of an MFT table, with 46 round holes, eight slots and four holes for inserts.

The outside size and the holes of 20 mm come from the product page. The corners and the
places of the inserts were measured on a real top. The grid of 76 mm and the slots were
estimated from photos, so check those before you make one.

---
title: MFT top
source: >-
  the CRAFTMAKER ProStation S30 replacement top, and `simple_mft` in the CBPF catalog
expected:
  solids: 1
  volume:
    solidcraft: 7403906.116391747
    mitcad: 7403970.820018495
  minimum: [-402.5, -277.5, 0]
  maximum: [402.5, 277.5, 18]
  reason: >-
    Calculated from the sizes, apart from any CAD program: the board, minus four
    corners, 46 holes and eight slots with their chamfers, and four holes for inserts.
    The CBPF catalog expects the volume of SolidCraft for `simple_mft`. For M8,
    SolidCraft drills 6.8 mm, and MitCAD the smallest diameter of the thread: 8 mm minus
    1.0825 times the pitch of 1.25 mm.
not_here_yet:
  - The material, MDF.
"""

from math import sqrt

from cbf import (
    Anchor,
    Axis,
    Box,
    Circular,
    Edges,
    Linear,
    Outline,
    Plane,
    Rectangular,
    Sketch,
    Slot,
    Thread,
)

width, depth, thickness = 805, 555, 18
pitch = 76  # nine holes along x and seven along y
slot_length, slot_width = 104, 24

board = Box(width, depth, thickness, anchor=Anchor.BOTTOM)
board = board.chamfer(30, Edges.along(Axis.Z))

# The outline of half a hole, with its chamfer of 1 mm, turned around its own axis.
with Sketch(Plane.XZ) as half:
    Outline(0, -1).right(10).up(thickness).line_by(2, 2).left(12).close()
bore = half.revolve(Axis.Y)

# The slots take the places on the diagonals. The middle stays closed.
diagonals = [
    (column, row)
    for column in range(9)
    for row in range(7)
    if abs(column - 4) == abs(row - 3)
]
cross = [(3, 3), (5, 3), (4, 2), (4, 4)]
grid = Rectangular(9, 7, x=pitch, y=pitch, centered=True, skip=diagonals + cross)
model = board - bore.pattern(grid)

# One slot with its chamfer in it. The wide part begins 1 mm above the board, and its
# chamfer ends 1 mm below the top, where the slot has its own width.
with Sketch(board.top) as narrow:
    Slot(slot_length, slot_width).rotate(45)
with Sketch(board.top) as wide:
    Slot(slot_length + 2, slot_width + 2).rotate(45)
rim = wide.extrude(2, centered=True)
rim = rim.chamfer(1, Edges.between(rim.bottom, rim.side))
slot = narrow.extrude(-thickness - 1) + rim

# Two slots on a diagonal. The round ends of the first start around the first place of
# the grid, and those of the second stop around the third place. The pair goes around.
to_center = (slot_length - slot_width) / 2 / sqrt(2)
first = pitch + to_center
second = 3 * pitch - to_center
pair = Linear(2, x=second - first, y=second - first)
two_slots = slot.move(first, first).pattern(pair)
model = model - two_slots.pattern(Circular(4))

# For M8 inserts, 52 mm from the short sides and 136 mm from the long sides.
x, y = width / 2 - 52, depth / 2 - 136
corners = [(-x, -y), (x, -y), (-x, y), (x, y)]
model = model.hole(board.bottom, Thread("M8"), at=corners, depth=10)
