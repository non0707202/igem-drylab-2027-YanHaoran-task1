# -*- coding: utf-8 -*-
"""fix_arg_h.py -- remove the extra guanidinium hydrogen Open Babel adds to ARG.

Why this is needed
------------------
`obabel -p 7.4` protonates every ARG side chain to the +2 state (7 H per residue
instead of 6), which is not physical at pH 7.4: the guanidinium group is +1.
This script removes exactly one hydrogen from the over-protonated nitrogen of
each ARG (the one carrying three H), using a simple N-H distance criterion.

Usage (from the repository root):

    obabel docking/receptor.pdb -O receptor_H.pdb -p 7.4
    python prep/fix_arg_h.py receptor_H.pdb receptor_H_fixed.pdb
    obabel receptor_H_fixed.pdb -O docking/receptor.pdbqt -xr

Notes
-----
* `-p 7.4` is kept for the pH-correct states of ASP / GLU / LYS / HIS;
* the final obabel call must NOT use `-p` again (hydrogens are already present),
  otherwise the extra ARG hydrogen is added back;
* no `--partialcharge` is requested: the Vina scoring function does not use
  partial charges, so the PDBQT carries zero charges by design.
"""

import math
import sys

BOND_CUT = 1.35   # N-H bond length upper bound, A


def parse(path):
    atoms = []
    for i, line in enumerate(open(path)):
        if line.startswith(("ATOM", "HETATM")):
            atoms.append({
                "i": i,
                "line": line.rstrip("\n"),
                "name": line[12:16].strip(),
                "resn": line[17:20].strip(),
                "resi": line[22:26].strip(),
                "elem": (line[76:78].strip() or line[12:16].strip()[0]).upper(),
                "xyz": (float(line[30:38]), float(line[38:46]), float(line[46:54])),
            })
    return atoms


def dist(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def main(src, dst):
    atoms = parse(src)
    res = {}
    for a in atoms:
        res.setdefault((a["resn"], a["resi"]), []).append(a)

    drop = set()
    for (resn, _resi), lst in res.items():
        if resn != "ARG":
            continue
        nitrogens = [a for a in lst if a["name"] in ("NE", "NH1", "NH2")]
        hydrogens = [a for a in lst if a["elem"] == "H"]
        for n in nitrogens:
            bound = [h for h in hydrogens if dist(n["xyz"], h["xyz"]) <= BOND_CUT]
            allowed = 1 if n["name"] == "NE" else 2
            while len(bound) > allowed:
                victim = max(bound, key=lambda h: dist(n["xyz"], h["xyz"]))
                drop.add(victim["i"])
                bound.remove(victim)

    out = [a["line"] for a in atoms if a["i"] not in drop]
    with open(dst, "w", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")

    print("ARG residues processed : %d" % sum(1 for k in res if k[0] == "ARG"))
    print("hydrogens removed      : %d" % len(drop))
    print("atoms                  : %d -> %d" % (len(atoms), len(out)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python prep/fix_arg_h.py <input.pdb> <output.pdb>")
    main(sys.argv[1], sys.argv[2])
