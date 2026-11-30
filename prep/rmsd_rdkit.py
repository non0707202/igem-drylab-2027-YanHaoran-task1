# -*- coding: utf-8 -*-
"""
rmsd_rdkit.py —— 用 RDKit 比较「Vina 预测姿势」与「晶体实验姿势」的 RMSD

环境：Miniconda (drylab) 里的 python（rdkit 2026.09.3）
用法（先 cd 到桌面）：python rmsd_rdkit.py

核心概念（三行看懂）：
  * 同一个物理姿势，可以有多种"原子编号对应关系"（对称等价映射）
  * 所以 RMSD 不是一个数，而是"一组数"，取决于你用哪种对应关系
  * 对接领域惯例：不叠合（因为姿势本来就在受体坐标系里），并取所有等价映射中的最小值

本脚本打印：
  1. 两个 SDF 的化学描述（分子式 / 分子量 / 电荷 / 可旋转键 / 环数）
  2. 全部对称等价映射各自的 RMSD（不叠合）
  3. 三个代表性数字：按序号硬配（反例）、无叠合最佳映射、叠合后最佳映射
  只打印，不写文件。
"""

import os
import sys
import math

# Windows 控制台默认 GBK，先切 UTF-8，否则中文乱码
if os.name == "nt":
    os.system("chcp 65001 >nul")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors, rdMolDescriptors
from rdkit import RDLogger

RDLogger.DisableLog("rdApp.*")

CANDIDATE_DIRS = [
    r"C:\Users\21374\Desktop\CP-dry lab test\过程\拓展：RDKit求RMSD",
    r"C:\Users\21374\Desktop\CP-dry lab test\过程",
    r"C:\Users\21374\Desktop",
    r"D:\cp-task1",
]


def locate_pair():
    for d in CANDIDATE_DIRS:
        ref = os.path.join(d, "ligand.sdf")
        pose = os.path.join(d, "pose1.sdf")
        if os.path.isfile(ref) and os.path.isfile(pose):
            return ref, pose
    print("找不到 ligand.sdf / pose1.sdf，已尝试：")
    for d in CANDIDATE_DIRS:
        print("   - " + d)
    raise SystemExit(1)


def read_block(path):
    """自己读文本再解析，绕开 RDKit 对中文路径的编码问题。"""
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        text = fh.read()
    return text.split("$$$$")[0]


def describe(path, label):
    mol = Chem.MolFromMolBlock(read_block(path), removeHs=False, sanitize=True)
    if mol is None:
        raise SystemExit("[%s] 解析失败: %s" % (label, path))
    net_q = sum(a.GetFormalCharge() for a in mol.GetAtoms())
    charged = [(a.GetIdx() + 1, a.GetSymbol(), a.GetFormalCharge())
               for a in mol.GetAtoms() if a.GetFormalCharge() != 0]
    print("[%s] %s" % (label, path))
    print("    分子式        : %s" % rdMolDescriptors.CalcMolFormula(mol))
    print("    相对分子质量  : %.2f Da" % Descriptors.MolWt(mol))
    print("    原子总数      : %d（重原子 %d + 氢 %d）"
          % (mol.GetNumAtoms(), mol.GetNumHeavyAtoms(),
             mol.GetNumAtoms() - mol.GetNumHeavyAtoms()))
    print("    键数 / 环数   : %d / %d" % (mol.GetNumBonds(), rdMolDescriptors.CalcNumRings(mol)))
    print("    净形式电荷    : %+d    带电原子: %s" % (net_q, charged))
    print("    可旋转键      : %d" % rdMolDescriptors.CalcNumRotatableBonds(mol))
    print("")
    return mol


def rmsd_nofit(prb, ref, mapping):
    """给定原子对应关系，算不叠合的 RMSD。mapping[i_ref] = i_pose"""
    cr, cp = ref.GetConformer(), prb.GetConformer()
    s = 0.0
    for i_ref, i_pose in enumerate(mapping):
        a, b = cr.GetAtomPosition(i_ref), cp.GetAtomPosition(i_pose)
        s += (a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2
    return math.sqrt(s / len(mapping))


def rmsd_indexwise(a, b):
    ca, cb = a.GetConformer(), b.GetConformer()
    n = min(a.GetNumAtoms(), b.GetNumAtoms())
    s = 0.0
    for i in range(n):
        pa, pb = ca.GetAtomPosition(i), cb.GetAtomPosition(i)
        s += (pa.x - pb.x) ** 2 + (pa.y - pb.y) ** 2 + (pa.z - pb.z) ** 2
    return math.sqrt(s / n)


def main():
    ref_path, pose_path = locate_pair()
    ref = describe(ref_path, "crystal")
    pose = describe(pose_path, "pose1")

    ref_h = Chem.RemoveHs(ref)
    pose_h = Chem.RemoveHs(pose)
    print("去氢后：crystal %d 个重原子，pose %d 个重原子"
          % (ref_h.GetNumAtoms(), pose_h.GetNumAtoms()))

    maps = pose_h.GetSubstructMatches(ref_h, uniquify=False, maxMatches=1000)
    print("化学等价映射（对称等价原子对应关系）共有 %d 种：" % len(maps))
    vals = []
    for k, m in enumerate(maps):
        r = rmsd_nofit(pose_h, ref_h, m)
        vals.append(r)
        print("    映射 %d : RMSD = %.3f A" % (k + 1, r))
    vals.sort()
    print("")
    print("(a) 按原子序号硬配（错误示范）       : %6.3f A" % rmsd_indexwise(pose_h, ref_h))
    print("(b) 不叠合 + 最佳映射（对接惯例）    : %6.3f A" % vals[0])
    print("(c) 叠合后 + 最佳映射（GetBestRMS）  : %6.3f A" % AllChem.GetBestRMS(pose_h, ref_h))
    print("")
    print("映射之间的离散度（最大-最小）        : %6.3f A" % (max(vals) - min(vals)))
    print("阈值 2.0 A -> %s" % ("SUCCESS" if vals[0] < 2.0 else "FAILED"))


if __name__ == "__main__":
    main()
