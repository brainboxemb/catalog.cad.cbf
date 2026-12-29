<!-- Made by `python -m catalog update`; change model.py instead. -->
# Wall hook

A wall hook with a sloping support, two screw holes and a hole for the screwdriver.

The screwdriver goes through the support to reach the lower screw. How much the hook can
carry was not tested.

| SolidCraft | MitCAD |
| --- | --- |
| ![SolidCraft](solidcraft.png) | ![MitCAD](mitcad.png) |

| | Solids | Volume (mm³) | Size (mm) |
| --- | --- | --- | --- |
| Expected | 1 | 10,142.262 | 32 x 15 x 57 |
| SolidCraft | 1 | 10,142.262 | 32 x 15 x 57 |
| MitCAD | 1 | 10,142.262 | 32 x 15 x 57 |

**Where the expected values come from.** The size follows from the sizes in the model. The volume is the one of the STEP file that the CBPF catalog keeps as its reference. An older version of SolidCraft made that file, so this value was not calculated by hand.

- Model: [model.py](model.py)
- Design: [tutorial on YouTube](https://www.youtube.com/watch?v=u6nD9K8C_T0), and `wall_hook` in the CBPF catalog
- Measured with CBF [`fc049ed`](https://github.com/brainboxemb/lib.py.cad.cbf/tree/fc049ede2f86d5f870a438a54875f78bd44b6e1b)

## Waits for CBF

- A linear pattern for the two screw holes. Now a loop places each part of a hole.

## Not here yet

- The technical drawing.
