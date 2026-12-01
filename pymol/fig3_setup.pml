# ============================================================
#  fig3_setup.pml -- Figure 3: binding-pocket close-up (PREVIEW ONLY)
#
#  Deliberately contains NO labels and NO interaction lines:
#  those will be drawn manually in Inkscape.
#  Run from the repository root:  pymol -cq pymol/fig3_setup.pml
#
#  Only geometry + element colouring + camera are set here.
#
#  5 key residues kept (real interactions, from contact analysis):
#    TRP86   pi-pi with benzyl ring AND cation-pi with piperidinium N
#    TRP286  pi-pi with indanone benzene ring
#    TYR337  cation-pi with piperidinium N
#    PHE338  hydrophobic contact
#    PHE295  backbone N-H ... O=C H-bond (only direct H-bond)
#
#  Heteroatoms are coloured by element (N blue, O red).
#  NOTE: Phe side chains carry no heteroatoms, so Phe295/Phe338
#        legitimately show only grey carbon.
# ============================================================

reinitialize

load prep/4EY7.pdb, raw
remove raw and not chain A
remove raw and solvent
remove raw and resn NAG+EDO+NO3
remove raw and alt B
extract lig, raw and resn E20
remove raw and resn E20
set_name raw, rec

# ---------- background / quality ----------
bg_color white
set ray_opaque_background, 1
set ray_trace_mode, 0
set antialias, 2
set ray_shadows, 1
set specular, 0.20
set depth_cue, 0

# ---------- colours ----------
set_color lig_purple, [0.557, 0.310, 0.659]
set_color res_grey,   [0.520, 0.545, 0.580]

# ---------- residues ----------
hide everything
select keyres, resi 86+286+337+338+295
show sticks, keyres and not (name N+C+O)
color res_grey, keyres and elem C
util.cnc keyres

# ---------- ligand ----------
show sticks, lig
color lig_purple, lig and elem C
util.cnc lig

set stick_radius, 0.16, keyres
set stick_radius, 0.22, lig

# ---------- camera ----------
orient (lig or resi 86+286)
turn y, 8
zoom (lig or resi 86+286+337+338+295), 0.92

print "=== Figure 3 scene ready: no labels, no dashes (annotate in Inkscape) ==="
