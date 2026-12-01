# ============================================================
#  fig1_setup.pml -- Figure 1: binding-mode overview
#  Style target: reference Fig 5A
#    whole protein ribbon coloured by secondary structure
#    (helix / sheet / loop) + ligand as purple sticks
#
#  NOTE: secondary-structure colouring needs the HELIX/SHEET
#  records of the ORIGINAL 4EY7.pdb, so this script loads the
#  original file and cleans it in-script instead of using
#  receptor.pdb (PyMOL's save drops HELIX/SHEET).
#
#  Run from the repository root:  pymol -cq pymol/fig1_setup.pml
#
#  Done here: background, ray quality, SS colouring, ligand
#  colour, camera framing.
#  Left for Inkscape/Figma: black selection box, panel letter,
#  arrows, scale bar, legend, 2D interaction diagram.
# ============================================================

reinitialize

load prep/4EY7.pdb, raw

# ---- clean receptor: chain A only, no water / additives / altLoc B ----
remove raw and not chain A
remove raw and solvent
remove raw and resn NAG+EDO+NO3
remove raw and alt B

# ---- split ligand out ----
extract lig, raw and resn E20
remove raw and resn E20
set_name raw, rec

# ---------- background / ray tracing ----------
bg_color white
set ray_opaque_background, 1
set ray_trace_mode, 0
set antialias, 2
set ray_shadows, 1
set specular, 0.20
set depth_cue, 0
set ambient, 0.35
set direct, 0.60
set field_of_view, 20

# ---------- palette: muted helix / sheet / loop (NOT PyMOL default) ----------
set_color ss_helix,   [0.694, 0.325, 0.290]
set_color ss_sheet,   [0.851, 0.663, 0.243]
set_color ss_loop,    [0.498, 0.627, 0.373]
set_color lig_purple, [0.557, 0.310, 0.659]

# ---------- protein: ribbon by secondary structure ----------
hide everything
show cartoon, rec
color ss_loop,  rec
color ss_helix, rec and ss h
color ss_sheet, rec and ss s
set cartoon_transparency, 0.0, rec
set cartoon_fancy_helices, 1
set cartoon_smooth_loops, 1
set cartoon_side_chain_helper, 1

# ---------- ligand ----------
show sticks, lig
color lig_purple, lig and elem C
util.cnc lig
set stick_radius, 0.20

# ---------- camera: pocket faces viewer, frame = whole protein ----------
orient lig
zoom rec, 0.95
center

print "=== Figure 1 scene ready (reference Fig 5A style) ==="
print "=== rec atoms / lig atoms / helix atoms / sheet atoms ==="
python
from pymol import cmd
print("rec    :", cmd.count_atoms("rec"))
print("lig    :", cmd.count_atoms("lig"))
print("helix  :", cmd.count_atoms("rec and ss h"))
print("sheet  :", cmd.count_atoms("rec and ss s"))
print("loop   :", cmd.count_atoms("rec and not (ss h+s)"))
python end

# ============================================================
#  Optional variant A -- grey protein, ligand stands out
# ------------------------------------------------------------
# set_color prot_grey, [0.541, 0.592, 0.659]
# color prot_grey, rec
# set cartoon_transparency, 0.35, rec
# set ray_trace_mode, 1
#
#  Optional variant B -- add binding-site side chains (for Fig 3)
# ------------------------------------------------------------
# select pocket, byres (rec within 4.5 of lig)
# show sticks, pocket and not (name N+C+O)
# set_color pocket_dark, [0.290, 0.353, 0.416]
# color pocket_dark, pocket and elem C
# ============================================================
