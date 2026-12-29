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
  volume: 7403906.116391747
  minimum: [-402.5, -277.5, 0]
  maximum: [402.5, 277.5, 18]
  reason: >-
    Calculated from the sizes, apart from any CAD program: the board, minus four
    corners, 46 holes and eight slots with their chamfers, and four holes for inserts.
    The CBPF catalog expects the same volume for `simple_mft`.
waits_for_cbf:
  - A threaded hole. The four M8 holes in the underside are now plain holes of 6.8 mm.
not_here_yet:
  - The material, MDF.
"""

from math import sqrt

from cbf import (
    Anchor,
    Axis,
    Box,
    Circle,
    Circular,
    Edges,
    Linear,
    Rectangular,
    Sketch,
    Slot,
)

width, depth, thickness = 805, 555, 18
pitch, columns, rows = 76, 9, 7
slot_length, slot_width = 104, 24

board = Box(width, depth, thickness, anchor=Anchor.BOTTOM)
board = board.chamfer(30, Edges.along(board, Axis.Z))

# The slots take the places on the diagonals. The middle stays closed.
diagonals = [
    (column, row)
    for column in range(columns)
    for row in range(rows)
    if abs(column - 4) == abs(row - 3) != 0
]
middle = [(4, 2), (3, 3), (4, 3), (5, 3), (4, 4)]
grid = Rectangular(
    columns, rows, x=pitch, y=pitch, centered=True, skip=diagonals + middle
)
with Sketch(board.top) as round_hole:
    Circle(d=20)
holes = round_hole.extrude(-thickness).pattern(grid)

# Two slots on a diagonal. The round ends of the first start around the first place of
# the grid, and those of the second stop around the third place.
to_center = (slot_length - slot_width) / 2 / sqrt(2)
first = pitch + to_center
second = 3 * pitch - to_center
pair = Linear(2, x=second - first, y=second - first)
with Sketch(board.top) as two_slots:
    Slot(slot_length, slot_width).rotate(45).at(first, first).pattern(pair)
slots = two_slots.extrude(-thickness).pattern(Circular(4))

# For M8 inserts, 52 mm from the short sides and 136 mm from the long sides.
corners = Rectangular(2, 2, x=width - 2 * 52, y=depth - 2 * 136, centered=True)
with Sketch(board.bottom) as insert_holes:
    Circle(d=6.8).pattern(corners)
inserts = insert_holes.extrude(-10)

model = board - holes - slots - inserts
model = model.chamfer(
    1, Edges.between(board.top, holes.side), Edges.between(board.top, slots.side)
)
