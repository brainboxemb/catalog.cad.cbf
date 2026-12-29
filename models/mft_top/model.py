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
    Countersink,
    Edges,
    Linear,
    Sketch,
    Slot,
    Thread,
)

width, depth, thickness = 805, 555, 18
pitch = 76  # nine holes along x and seven along y
slot_length, slot_width = 104, 24

board = Box(width, depth, thickness, anchor=Anchor.BOTTOM)
board = board.chamfer(30, Edges.along(Axis.Z))

# The slots take the places on the diagonals. The middle stays closed.
middle = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
places = [
    (column * pitch, row * pitch)
    for column in range(-4, 5)
    for row in range(-3, 4)
    if abs(column) != abs(row) and (column, row) not in middle
]
# The countersink is the chamfer of 1 mm around every hole.
model = board.hole(board.top, d=20, at=places, head=Countersink(22))

# Two slots on a diagonal. The round ends of the first start around the first place of
# the grid, and those of the second stop around the third place.
to_center = (slot_length - slot_width) / 2 / sqrt(2)
first = pitch + to_center
second = 3 * pitch - to_center
pair = Linear(2, x=second - first, y=second - first)
with Sketch(board.top) as two_slots:
    Slot(slot_length, slot_width).rotate(45).at(first, first).pattern(pair)
slots = two_slots.extrude(through_all=True).pattern(Circular(4))
model = (model - slots).chamfer(1, Edges.between(board.top, slots.side))

# For M8 inserts, 52 mm from the short sides and 136 mm from the long sides.
x, y = width / 2 - 52, depth / 2 - 136
corners = [(-x, -y), (x, -y), (-x, y), (x, y)]
model = model.hole(board.bottom, Thread("M8"), at=corners, depth=10)
