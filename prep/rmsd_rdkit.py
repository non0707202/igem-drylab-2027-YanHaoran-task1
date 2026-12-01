# -*- coding: utf-8 -*-
"""rmsd_rdkit.py -- symmetry-corrected heavy-atom RMSD of the redocked pose.

Compares the top-ranked Vina pose (docking/pose1.sdf) with the crystallographic
ligand (docking/ligand.sdf).  Both SDF files are shipped with the repository; if
they are missing, they are rebuilt from the PDB files with Open Babel.

Run from the repository root:

    python prep/rmsd_rdkit.py

Output (no files are written):
    1. molecule descriptors of both ligands
    2. RMSD for every symmetry-equivalent atom mapping (no superposition)
    3. three summary numbers: naive by-name matching, best symmetric mapping,
       and the best RMSD after superposition
"""

import os
import sys

from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdMolDescriptors

RDLogger.DisableLog("rdApp.*")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCKING = os.path.join(ROOT, "docking")

PAIRS = [
    (os.path.join(DOCKING, "ligand.sdf"), os.path.join(DOCKING, "ligand.pdb")),
    (os.path.join(DOCKING, "pose1.sdf"), os.path.join(DOCKING, "pose1.pdb")),
]


def ensure_sdf(sdf_path, pdb_path):
    """Return the SDF path, converting from PDB with Open Babel when needed."""
    if os.path.isfile(sdf_path):
        return sdf_path
    if not os.path.isfile(pdb_path):
        raise SystemExit("missing input: %s" % pdb_path)
    from openbabel import pybel  # noqa: F401  (only to give a clear error if absent)
    import subprocess

    obabel = os.path.join(sys.prefix, "Library", "bin", "obabel.exe")
    if not os.path.isfile(obabel):
        obabel = "obabel"
    subprocess.check_call([obabel, pdb_path, "-O", sdf_path, "-p", "7.4"])
    return sdf_path


def read_block(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        return fh.read().split("$$$$")[0]


def load(path):
    mol = Chem.MolFromMolBlock(read_block(path), removeHs=False, sanitize=True)
    if mol is None:
        raise SystemExit("could not parse: %s" % path)
    return mol


def describe(mol, label):
    print("[%s] formula=%s  MW=%.2f  charge=%+d  rotatable=%d  rings=%d"
          % (label,
             rdMolDescriptors.CalcMolFormula(mol),
             Descriptors.MolWt(mol),
             Chem.GetFormalCharge(mol),
             rdMolDescriptors.CalcNumRotatableBonds(mol),
             rdMolDescriptors.CalcNumRings(mol)))


def main():
    print("repository root :", ROOT)
    ref_path = ensure_sdf(*PAIRS[0])
    pose_path = ensure_sdf(*PAIRS[1])
    print("crystal ligand  :", os.path.relpath(ref_path, ROOT))
    print("docked pose     :", os.path.relpath(pose_path, ROOT))
    print()

    ref = load(ref_path)
    pose = load(pose_path)
    describe(ref, "crystal")
    describe(pose, "pose")
    print()

    ref_h = Chem.RemoveHs(ref)
    pose_h = Chem.RemoveHs(pose)

    mappings = ref_h.GetSubstructMatches(pose_h, uniquify=False, useChirality=False)
    if not mappings:
        raise SystemExit("no symmetry-equivalent mapping found")

    conf_r = ref_h.GetConformer()
    conf_p = pose_h.GetConformer()
    n = ref_h.GetNumAtoms()

    values = []
    for m in mappings:
        s = 0.0
        for i in range(n):
            p = conf_p.GetAtomPosition(i)
            q = conf_r.GetAtomPosition(m[i])
            s += (p.x - q.x) ** 2 + (p.y - q.y) ** 2 + (p.z - q.z) ** 2
        values.append((s / n) ** 0.5)

    print("symmetry-equivalent mappings: %d" % len(mappings))
    for i, v in enumerate(values, 1):
        print("  mapping %d : %.3f A" % (i, v))
    print()

    print("RMSD, naive by-name matching (no superposition) : %.3f A" % values[0])
    print("RMSD, best symmetric mapping (no superposition) : %.3f A  <-- report this"
          % min(values))

    try:
        from rdkit.Chem import rdMolAlign
        print("RMSD, after optimal superposition              : %.3f A"
              % rdMolAlign.GetBestRMS(Chem.Mol(pose_h), Chem.Mol(ref_h)))
    except Exception as exc:  # pragma: no cover
        print("superposition RMSD unavailable:", exc)

    print()
    print("cut-off for a successful reproduction: < 2 A")


if __name__ == "__main__":
    main()
