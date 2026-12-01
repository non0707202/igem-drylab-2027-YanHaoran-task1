# ============================================================
#  fig1_export.pml -- load the Figure-1 scene and export a PNG
#  (keeps the scene setup in fig1_setup.pml, so both stay in sync)
# ============================================================

@pymol/fig1_setup.pml

# extra sampling to kill jagged edges (viewport preview is aliased,
# the ray-traced export is not)
set antialias, 2
set ray_trace_mode, 0
set ray_shadows, 1

ray 2400

png figures/figure1.png
print "=== figure 1 exported to Desktop ==="
