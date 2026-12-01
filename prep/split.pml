# split.pml -- 4EY7: human acetylcholinesterase (chain A) + donepezil (E20)
# run from the repository root:  pymol -cq prep/split.pml
# Rules from the assessment:
#   keep chain A only, remove waters, remove NAG / EDO / NO3 additives.
# NOTE: keep this file ASCII-only -- PyMOL on Windows reads scripts with the
#       local codepage and will fail on UTF-8 Chinese comments.

load prep/4EY7.pdb, raw

# 1) keep chain A only (this also drops NAG / NO3 / FUC sitting on chains B/C/D)
remove not chain A

# 2) drop waters
remove solvent

# 3) drop leftover additives (NAG and NO3 were on other chains; EDO is on chain A)
remove resn NAG+EDO+NO3

# 4) keep only the first alternate conformation (altLoc B duplicates atoms)
remove alt B

# 4) split ligand and receptor
select lig,  resn E20
select prot, polymer

save docking/ligand.pdb,   lig
save docking/receptor.pdb, prot

# 5) print sanity numbers
python
from pymol import cmd
print("[split] ligand atoms   =", cmd.count_atoms("lig"))
print("[split] receptor atoms =", cmd.count_atoms("prot"))
print("[split] ligand resn    =", cmd.get_object_list("lig"))
python end
