# Salt & Pepper Flip Cap

A shallow cap that pushes over the raised perforated disc of an existing shaker cap, with the same 13-hole layout but smaller holes, and a flip lid that clicks shut. The old flip lid is removed. Modelled in SolidCraft; both parts print without supports.

**Status:** printed and tested: cap, lid, snap and hinge worked first time with the default parameters.

![Open](pictures/cap_open.png)

## Files

| File | What it is |
|---|---|
| `Salt_Shaker_Cap.sc` | **Main design**, fully parametric (bodies `Cap` and `Lid`) |
| `Salt_Cap.3mf` | Cap, print-ready (top face down) |
| `Salt_Lid.3mf` | Lid, print-ready (top face down, skirt up) |
| `parameters.csv` | Parameter table exported from the design |
| `.build/` | `gen.py` writes `salt.json`, which rebuilds the design from `empty.sc`; `exp.json` exports the 3MF and CSV files; `intf.json` checks cap/lid interference; `open.json` swings the lid open for the picture |

## Measured cap

| | |
|---|---|
| Outside diameter of the cap | 54.25 mm |
| Raised perforated disc | Ø37.5 at the top, Ø37.25 near the bottom, 4.6 mm high |
| Holes | 13: 1 centre, 4 on the diagonals, 8 round the outside; a straight line of 5 spans 22.2 mm |

## How it works

- **Fit:** the pocket (Ø37.8, `fit_c` 0.15 radial) drops over the raised disc and the cap sits on the flat shoulder, flush with the outside (Ø54.25). A small lip at the mouth (Ø37.3, `snap_int`) has a 45° lead-in and clicks under the disc's slight undercut.
- **Holes:** 13 holes Ø1.6 (`hole_d`) in the original layout (`line_len` 22.2). The new plate sits 0.8 mm (`salt_gap`) above the old one, so salt reaches every new hole even if the cap is turned.
- **Lid:** 1.8 mm plate with a skirt that drops into a rebate round the cap top, flush outside. A 0.3 mm bead (`bead`) on the skirt clicks into a V-groove. Thumb tab opposite the hinge.
- **Hinge:** three knuckles (Ø4.8, `kr`), flush with the cap top so the cap prints flat: two on the cap (5 mm each, `base_kw`), one on the lid (6 mm, `lid_kw`), 0.4 mm gaps (`kgap`). Overall hinge width 16.8 mm.
- **Pivot pin:** pivot hole Ø2.0 (`pin_d`) through all three knuckles. The pin is a 17–18 mm piece of 1.75 mm filament (0.25 mm clearance, swings freely); lightly melt or squash the ends so it stays in. For a metal pin, set `pin_d` to its diameter plus ~0.25 mm.

## Printing

Both parts top face down, no supports. 0.4 mm nozzle, 0.2 mm layers or finer for the Ø1.6 holes. Cap ~10 g, lid ~6 g.

Assembly: remove the old flip lid, push the cap over the raised disc until it clicks, line up the knuckles and push the filament pin through.

## Tuning

| Problem | Change |
|---|---|
| Holes pour too fast / slow | `hole_d` |
| Cap too loose / tight on the disc | `snap_int` (0 = slip fit), then `fit_c` |
| Lid click too weak / stiff | `bead` |
| Pin binds | `pin_d` |

Change the parameters in SolidCraft, or in `.build/gen.py`, then rebuild:
`python3 gen.py`, `solidcraft-cli run salt.json --in empty.sc --save ..\Salt_Shaker_Cap.sc`, `solidcraft-cli run exp.json --in ..\Salt_Shaker_Cap.sc`.
