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
    Cylinder,
    Edges,
    Linear,
    Outline,
    Plane,
    Rectangle,
    Rectangular,
    Sketch,
)

width, depth, thickness = 805, 555, 18
pitch, columns, rows = 76, 9, 7
bevel = 1  # at the top of the holes and the slots
slot_width, slot_length = 24, 80  # the length is between the middles of the round ends

board = Box(width, depth, thickness, anchor=Anchor.BOTTOM)
board = board.chamfer(30, Edges.along(board, Axis.Z))

# Half of a round hole. It starts 1 mm below the board, so that it goes through.
with Sketch(Plane.XZ) as half:
    (
        Outline(0, -1)
        .right(10)
        .up(thickness + 1 - bevel)
        .line_by(bevel + 1, bevel + 1)
        .left(10 + bevel + 1)
        .close()
    )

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
holes = half.revolve(Axis.Y).pattern(grid)

# Two slots in a row on each diagonal, from the first to the third place of the grid.
with Sketch(Plane.XY) as outline:
    ends = Circle(d=slot_width).pattern(Linear(2, x=slot_length, centered=True))
    Rectangle(slot_length, slot_width) + ends
along = slot_length / sqrt(2)
first = pitch + along / 2
slot = outline.extrude(thickness + 2).rotate(z=45).at(first, first, -1)
step = 2 * pitch - along
slots = slot.pattern(Linear(2, x=step, y=step)).pattern(Circular(4))

# For M8 inserts, 52 mm from the short sides and 136 mm from the long sides.
insert = Cylinder(d=6.8, h=10, anchor=Anchor.BOTTOM)
inserts = insert.pattern(
    Rectangular(2, 2, x=width - 2 * 52, y=depth - 2 * 136, centered=True)
)

model = board - holes - slots - inserts
model = model.chamfer(bevel, Edges.between(board.top, slots.side))
