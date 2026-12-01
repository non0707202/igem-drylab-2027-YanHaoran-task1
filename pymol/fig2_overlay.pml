# ============================================================
#  fig2_overlay.pml -- Figure 2: crystal pose vs Vina pose overlay
#
#  Rendering settings identical to fig1 / fig3 (white background,
#  ray_trace_mode 0, antialias 2, soft shadows, specular 0.20,
#  no depth cue, field_of_view 18).
#
#  Only the two ligand poses are shown (protein hidden).
#  No labels, no text, no distances -- annotation goes to Inkscape.
#
#  Run from the repository root:  pymol -cq pymol/fig2_overlay.pml
#
#  Crystal pose : extracted from 4EY7 chain A, residue E20
#  Vina pose    : docking output pose 1 (model 1)
# ============================================================

reinitialize

load prep/4EY7.pdb, raw
remove raw and not chain A
remove raw and solvent
remove raw and resn NAG+EDO+NO3
remove raw and alt B
extract xtal, raw and resn E20
remove raw and resn E20

load docking/pose1.pdb, pose
remove pose and elem H

# ---------- background / quality ----------
bg_color white
set ray_opaque_background, 1
set ray_trace_mode, 0
set antialias, 2
set ray_shadows, 1
set specular, 0.20
set depth_cue, 0
set field_of_view, 18
set stick_radius, 0.20
set valence, 1

# ---------- two distinct colours ----------
set_color xtal_teal,  [0.20, 0.62, 0.65]
set_color pose_orange, [0.93, 0.47, 0.16]

# ---------- display ----------
hide everything
show sticks, xtal or pose
color xtal_teal, xtal
color pose_orange, pose

# Vina pose drawn semi-transparent so the crystal pose stays readable
# (sticks in ray tracing respond to stick_transparency, not transparency)
set stick_transparency, 0.40, pose
set transparency_mode, 1

# ---------- camera ----------
orient (xtal or pose)
zoom (xtal or pose), 0.85

print "=== Figure 2 overlay ready (crystal teal, Vina orange, no labels) ==="
python
from pymol import cmd
print("[check] xtal atoms :", cmd.count_atoms("xtal"))
print("[check] pose atoms :", cmd.count_atoms("pose"))
try:
    print("[check] rms_cur (name based) : %.3f A" % cmd.rms_cur("xtal", "pose"))
except Exception as e:
    print("[check] rms_cur failed:", e)
python end
