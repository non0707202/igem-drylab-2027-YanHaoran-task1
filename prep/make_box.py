#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""make_box.py -- 由配体坐标算出 AutoDock Vina 搜索盒的中心与边长

用法（在仓库根目录下）:
    python prep/make_box.py docking/ligand.pdb

输出可直接粘进 box.txt（注意：以 # 开头的两行只是注释，写进 box.txt 前要删掉，
Vina 1.2.5 的配置解析器不认注释，遇到 # 会直接打印帮助并退出）:
    center_x / center_y / center_z   = 配体重原子的几何中心
    size_x   / size_y   / size_z     = max(22A, 配体最大跨距 + 8A)
"""
import sys

PAD = 8.0      # 盒子相对配体最长维度的余量（A）
MIN_SIZE = 22.0  # 题目说 22-26 A 通常够用


def read_atoms(path):
    atoms = []
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if line[:6] not in ("ATOM  ", "HETATM"):
                continue
            elem = line[76:78].strip().upper()
            name = line[12:16].strip()
            if not elem:
                elem = "".join(c for c in name if c.isalpha())[:1].upper()
            if elem == "H":
                continue
            atoms.append((
                float(line[30:38]),
                float(line[38:46]),
                float(line[46:54]),
            ))
    return atoms


def main():
    if len(sys.argv) < 2:
        print("usage: python make_box.py <ligand.pdb>")
        return 1
    atoms = read_atoms(sys.argv[1])
    if not atoms:
        print("no heavy atoms found in", sys.argv[1])
        return 1

    n = len(atoms)
    cx = sum(a[0] for a in atoms) / n
    cy = sum(a[1] for a in atoms) / n
    cz = sum(a[2] for a in atoms) / n

    xs = [a[0] for a in atoms]
    ys = [a[1] for a in atoms]
    zs = [a[2] for a in atoms]
    span = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    size = [max(MIN_SIZE, s + PAD) for s in span]

    print("# ligand heavy atoms = %d" % n)
    print("# spans (A) = %.2f %.2f %.2f" % span)
    print("center_x = %.3f" % cx)
    print("center_y = %.3f" % cy)
    print("center_z = %.3f" % cz)
    print("size_x = %.1f" % size[0])
    print("size_y = %.1f" % size[1])
    print("size_z = %.1f" % size[2])
    return 0


if __name__ == "__main__":
    sys.exit(main())
