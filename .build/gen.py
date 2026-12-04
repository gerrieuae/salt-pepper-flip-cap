"""Generates salt.json: the SolidCraft build script for the salt/pepper flip cap.

Run:  python3 gen.py   then   solidcraft-cli run salt.json --in empty.sc --save ..\\Salt_Shaker_Cap.sc
Model: Z up, Z=0 is the flat shoulder of the existing cap. The new cap sits over the raised
perforated disc; the lid sits on the new cap and hinges on a 1.75 mm filament pin.
"""
import json, math

C = []
def P(n, e, c): C.append({"command": "parameters.add", "params": {"name": n, "expression": e, "comment": c}})
def A(cmd, **p): C.append({"command": cmd, "params": p})

# ---- measured
P("cap_d", "54.25 mm", "Outside diameter of the existing cap (the new cap is flush with it)")
P("boss_d", "37.5 mm", "Raised perforated disc: diameter at the top")
P("boss_d_low", "37.25 mm", "Raised perforated disc: diameter near the bottom (slight undercut)")
P("boss_h", "4.6 mm", "Raised perforated disc: height above the flat shoulder")
# ---- fit
P("fit_c", "0.15 mm", "Radial clearance between pocket and raised disc")
P("snap_int", "0.1 mm", "Snap lip reaches this far inside the disc's top radius (grip); 0 = slip fit")
P("lid_c", "0.15 mm", "Radial clearance between lid skirt and cap rebate")
P("bead", "0.3 mm", "Lid snap bead height (click strength)")
# ---- cap
P("plate_t", "1.6 mm", "Thickness of the holed top plate")
P("wall", "1.6 mm", "Wall thickness round the hollow")
P("hole_d", "1.6 mm", "NEW pour hole diameter (the originals are about 4 mm)")
P("line_len", "22.2 mm", "Centre distance of the outer holes of a straight line of 5 (measured on the original)")
P("outer_r", "line_len/2", "Radius of the outer ring of 8 holes (every 45 deg)")
P("inner_r", "outer_r/2", "Radius of the inner ring of 4 holes (on the diagonals, evenly spaced along the line of 5)")
# ---- lid
P("lid_t", "1.8 mm", "Lid thickness")
P("skirt_h", "2.2 mm", "Lid skirt height (it drops into the rebate round the cap top)")
P("skirt_w", "1.2 mm", "Lid skirt wall thickness")
P("tab_l", "3 mm", "Thumb tab: how far it sticks out past the cap, opposite the hinge")
P("tab_w", "12 mm", "Thumb tab width")
# ---- hinge
P("pin_d", "2 mm", "Pin hole: 1.75 mm filament pin plus clearance")
P("kr", "2.4 mm", "Hinge knuckle radius")
P("kgap", "0.4 mm", "Hinge clearance between knuckles")
P("lid_kw", "6 mm", "Lid (middle) knuckle width")
P("base_kw", "5 mm", "Cap (outer) knuckle width, each")
# ---- derived
P("R", "cap_d/2", "Outside radius")
P("pocket_r", "boss_d/2 + fit_c", "Pocket radius")
P("salt_gap", "0.8 mm", "Gap between the old perforated top and the new plate, so salt reaches every new hole")
P("pocket_h", "boss_h + salt_gap", "Pocket depth")
P("snap_r", "boss_d/2 - snap_int", "Snap lip inner radius at the mouth")
P("H", "pocket_h + plate_t", "Cap height (top face)")
P("reb_r", "R - skirt_w - lid_c", "Rebate radius round the cap top (lid skirt sits outside it)")
P("bead_z", "H - skirt_h + 0.7 mm", "Height of the snap bead / groove centre")
P("hol_i", "pocket_r + 0.5 mm + wall", "Hollow inner radius")
P("hol_o", "reb_r - 0.4 mm - wall", "Hollow outer radius")
P("span_m", "lid_kw/2", "Half width of the lid knuckle")
P("span_o", "span_m + kgap + base_kw", "Half width of the whole hinge")
P("ax_x", "R + kr - 0.4 mm", "Hinge axis X")
P("ax_z", "H - kr", "Hinge axis Z (knuckles flush with the cap top, so it prints flat)")

SEC = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}  # sketch x = radius, y = Z

# ---- cap: revolved section
A("sketch.create", name="Sk_Cap_Section", plane=SEC)
A("sketch.line", closed=True, points=[
    [0, "pocket_h"], [0, "H"], ["reb_r", "H"],
    ["reb_r", "bead_z + 0.4 mm"], ["reb_r - 0.4 mm", "bead_z"], ["reb_r", "bead_z - 0.4 mm"],
    ["reb_r", "H - skirt_h"], ["R", "H - skirt_h"], ["R", 0],
    ["hol_o", 0], ["hol_o", "H - plate_t"], ["hol_i", "H - plate_t"], ["hol_i", 0],
    # mouth: 45 deg lead-in, snap lip, 45 deg back (printable upside down)
    ["pocket_r + 0.5 mm", 0],
    ["snap_r", "pocket_r + 0.5 mm - snap_r"],
    ["snap_r", "pocket_r + 0.7 mm - snap_r"],
    ["pocket_r", "0.7 mm + 0.5 mm"],
    ["pocket_r", "pocket_h"]])
A("sketch.finish")
A("solid.revolve", name="Cap_Body", sketch="Sk_Cap_Section", axis="Z", profiles="all", operation="new", body_name="Cap")

# pour holes: 13, in the same layout as the original (1 centre, 4 inner, 8 outer)
pts = [(0, 0)]
pts += [(f"{sx}*inner_r*0.70711", f"{sy}*inner_r*0.70711") for sx in (1, -1) for sy in (1, -1)]
pts += [("outer_r", 0), ("-outer_r", 0), (0, "outer_r"), (0, "-outer_r")]
pts += [(f"{sx}*outer_r*0.70711", f"{sy}*outer_r*0.70711") for sx in (1, -1) for sy in (1, -1)]
A("sketch.create", name="Sk_Holes", plane="XY", offset="pocket_h - 0.5 mm")
for x, y in pts:
    A("sketch.circle.center", center=[x, y], diameter="hole_d")
A("sketch.finish")
A("solid.extrude", name="Pour_Holes", sketch="Sk_Holes", distance="plate_t + 1 mm", profiles="all", operation="cut", targets=["Cap"])

# cap hinge knuckles (outer pair)
for nm, y0 in (("L", "-span_o"), ("R", "span_m + kgap")):
    A("solid.box", name=f"Knuckle_Block_{nm}", length="ax_x - R + 1 mm", width="base_kw", height="H",
      corner=["R - 1 mm", y0, 0], operation="join", targets=["Cap"])
    A("solid.cylinder", name=f"Knuckle_{nm}", radius="kr", height="base_kw", base=["ax_x", y0, "ax_z"],
      axis="Y", operation="join", targets=["Cap"])
A("solid.cylinder", name="Lid_Knuckle_Clear", radius="kr + kgap", height="lid_kw + 2*kgap - 0.1 mm",
  base=["ax_x", "-span_m - kgap + 0.05 mm", "ax_z"], axis="Y", operation="cut", targets=["Cap"])
A("solid.box", name="Lid_Arm_Clear", length="10 mm", width="lid_kw + 2*kgap - 0.1 mm", height="10 mm",
  corner=["R - 1.4 mm", "-span_m - kgap + 0.05 mm", "ax_z"], operation="cut", targets=["Cap"])
A("solid.cylinder", name="Cap_Pin_Hole", radius="pin_d/2", height="2*span_o + 2 mm",
  base=["ax_x", "-span_o - 1 mm", "ax_z"], axis="Y", operation="cut", targets=["Cap"])

# ---- lid: revolved section (modelled closed, sitting on the cap)
A("sketch.create", name="Sk_Lid_Section", plane=SEC)
A("sketch.line", closed=True, points=[
    [0, "H"], [0, "H + lid_t"], ["R", "H + lid_t"], ["R", "H - skirt_h"],
    ["R - skirt_w", "H - skirt_h"],
    ["R - skirt_w", "bead_z - bead - 0.1 mm"], ["R - skirt_w - bead", "bead_z"],
    ["R - skirt_w", "bead_z + bead + 0.1 mm"], ["R - skirt_w", "H"]])
A("sketch.finish")
A("solid.revolve", name="Lid_Body", sketch="Sk_Lid_Section", axis="Z", profiles="all", operation="new", body_name="Lid")
# no skirt by the hinge, so the lid can swing open
A("solid.box", name="Skirt_Hinge_Cut", length="10 mm", width="2*span_o + 6 mm", height="skirt_h + 1 mm",
  corner=["R - skirt_w - bead - 0.2 mm", "-span_o - 3 mm", "H - skirt_h - 1 mm"], operation="cut", targets=["Lid"])
A("solid.box", name="Lid_Arm", length="ax_x - R + 1 mm", width="lid_kw", height="H + lid_t - ax_z",
  corner=["R - 1 mm", "-span_m", "ax_z"], operation="join", targets=["Lid"])
A("solid.cylinder", name="Lid_Knuckle", radius="kr", height="lid_kw", base=["ax_x", "-span_m", "ax_z"],
  axis="Y", operation="join", targets=["Lid"])
A("solid.cylinder", name="Lid_Pin_Hole", radius="pin_d/2", height="2*span_o + 2 mm",
  base=["ax_x", "-span_o - 1 mm", "ax_z"], axis="Y", operation="cut", targets=["Lid"])
A("solid.box", name="Thumb_Tab", length="tab_l + 1 mm", width="tab_w", height="lid_t",
  corner=["-R - tab_l", "-tab_w/2", "H"], operation="join", targets=["Lid"])

A("appearance.assign", bodies=["Cap"], color="#d9d9d9")
A("appearance.assign", bodies=["Lid"], color="#4f8fd6")
A("body.print_face", body="Cap", point=[-22, 0, 7.0])     # top face down
A("body.print_face", body="Lid", point=[0, 0, 8.8])      # top face down, skirt up

json.dump({"commands": C}, open("salt.json", "w"), indent=1)
print(len(pts), "holes,", len(C), "commands")
