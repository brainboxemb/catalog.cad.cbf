# MFT top

The top of an MFT table, with 46 round holes, eight slots and four holes for inserts.

The outside size and the holes of 20 mm come from the product page. The corners and the
places of the inserts were measured on a real top. The grid of 76 mm and the slots were
estimated from photos, so check those before you make one.

| SolidCraft | MitCAD |
| --- | --- |
| ![SolidCraft](solidcraft.png) | ![MitCAD](mitcad.png) |

| | Solids | Volume (mm³) | Size (mm) | Files |
| --- | --- | --- | --- | --- |
| Expected in SolidCraft | 1 | 7,403,906.116 | 805 x 555 x 18 |  |
| Expected in MitCAD | 1 | 7,403,970.820 | 805 x 555 x 18 |  |
| SolidCraft | 1 | 7,403,906.116 | 805 x 555 x 18 | [commands](solidcraft.txt), [STEP](solidcraft.step) |
| MitCAD | 1 | 7,403,970.820 | 805 x 555 x 18 | [commands](mitcad.txt), [STEP](mitcad.step) |

**Where the expected values come from.** Calculated from the sizes, apart from any CAD program: the board, minus four corners, 46 holes and eight slots with their chamfers, and four holes for inserts. The CBPF catalog expects the volume of SolidCraft for `simple_mft`. For M8, SolidCraft drills 6.8 mm, and MitCAD the smallest diameter of the thread: 8 mm minus 1.0825 times the pitch of 1.25 mm.

- Model: [mft_top.py](mft_top.py)
- Design: the CRAFTMAKER ProStation S30 replacement top, and `simple_mft` in the CBPF catalog
- All models: [overview](../README.md)

## Not here yet

- The material, MDF.
