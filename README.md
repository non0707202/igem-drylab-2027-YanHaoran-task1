# igem-drylab-2027-HaoranYan-task1
iGEM dry lab task1 4EY7


【复现说明】

软件环境： Miniconda3 PyMOL 3.1.0 Open Babel 3.2.1 AutoDock Vina 1.2.5 RDKit 2026.09.3 Inkscape 1.4.4

工作流： 

step1:获取晶体结构：从 RCSB 下载 4EY7 （人乙酰胆碱酯酶与多奈哌齐复合物，X射线衍射，分辨率 2.35 Å）

step2:拆分与清洗（PyMOL）：运行 split.pml，按四条规则处理：只保留A链；删除全部结晶水；删除 NAG、EDO、NO3等添加剂；选择4A构象（ 4EY7 中 Gln54、Glu313、His381、Arg525 存在整残基双构象，经抽样用相同 seed 与其他参数运行 4B 构象 vina 检测，得 −12.104 kcal/mol、RMSD 0.384 Å，与 4A 的 −12.142 kcal/mol、0.390 Å 差值远小于 2 Å 阈值，故无影响）。out：配体 ligand.pdb 共 28 个重原子；受体 receptor.pdb 共 4130 个原子

step3:受体准备（Open Babel）：将 receptor.pdb 转为 receptor.pdbqt，使用两个参数：-xr 表示刚性受体；-p 7.4 表示按生理pH加氢并赋形式电荷；因 obabel -p 7.4 会把 ARG 胍基过度质子化为 +2（38 个 ARG 共多出 38 个极性氢，883 vs 845），故随后运行 fix_arg_h.py 删除多余氢，再用 obabel -xr（不加 -p）转成 PDBQT，输出 4973 个原子；受体与配体 PDBQT 均未添加部分电荷，Vina 的 --scoring vina 经验打分函数不含静电项，不影响对接结果，因此未启用 --partialcharge

step4:配体准备（Open Babel）：将 ligand.pdb 转为 ligand.pdbqt，仅使用 -p 7.4，未调节 -h （-h只补氢、不赋形式电荷，RDKit 随后会报氮原子价态错误）。out：29个原子（28 个重原子 + 1 个极性氢，Vina 合并非极性氢）、形式电荷+1（哌啶氮）、可旋转键数6

step5:确定对接盒：运行 make_box.py，以配体几何为基准：配体跨度 13.34 × 5.28 × 10.36 Å，取 22 × 22 × 22 Å 的立方盒，中心为 (−14.108, −43.833, 27.670)。参数写入 box.txt

step6:运行 Vina：以 box.txt 为配置文件，指定受体 receptor.pdbqt、配体 ligand.pdbqt、输出 out.pdbqt；打分函数用 vina，搜索强度 exhaustiveness 8，输出 9 个构象（num_modes 9），构象间能量差上限 3 kcal/mol（energy_range 3），随机种子固定为 42 以保证可复现

step7:读取结果：共得到 9 个构象，最优打分 −12.142 kcal/mol（第1个构象），另存为 pose1.pdb 供后续计算与出图

step8:验证 RMSD：运行 rmsd_rdkit.py。多奈哌齐具有 2×2 共 4 种对称等价原子映射，四种映射分别给出 0.991、0.390、1.337、0.979 Å；取最小值，即 0.390 Å（分子对称性校正）。若按原子名直接比对则为 0.991 Å；阈值 2 Å，本结果远优于阈值

step9:出图（PyMOL）：三个场景脚本分别对应三张图，统一渲染设置为：白色背景、ray_trace_mode 0（无描边）、antialias 2、保留柔性阴影、specular 0.20、关闭景深、视场角 18 度。figure 1 为全蛋白模型（螺旋砖红、β 折叠芥黄、loop 灰绿三种低饱和色）加紫色配体；figure 2 为晶体构象（青色）与对接构象（橙色、40% 半透明）叠合，仅显示两个配体；figure 3 为口袋特写，只保留Trp286、Trp86、Tyr337、Phe295、Phe338五个残基与一条氢键虚线

step10:标注与导出：在Inkscape中添加残基标签、作用线（氢键）、颜色图例与RMSD数值，导出PNG
 
  
问题回答： 
1. ⽤三到五句话解释重对接实际上在验证什么
 
验证vina算法的可行性：若vina重对接得到原子坐标与X射线得到晶体结构的原子坐标的RMSD在阈值2Å内，说明vina预测配体与受体配位时的构象较准确，说明vina的预测能力合格，能用于后续处理未知配体

2. 你得到的 RMSD 是多少？按照 2 Å 的惯例，复现是否成功？
 
准确值为 0.358 Å，由于算法本身存在分辨率问题，保留 0.36 Å 。复现成功

3. 哪⼀步耗时最⻓才解决？你最终是如何克服的？
 
在验证ai写出来的代码和跑出来的结果是否真实可复现上花的时间最多，解决方法是用不同的模型去评估我在GitHub上的库是否可复现，若有问题则再返工给ai

 
补充说明： 
在处理图片时，查询到论文中常将图1与图3并置来更好体现出口袋与蛋白关系，因此本次复现也用了同样的方法得到additional figure，一并放置于库中，且由于4EY7配体与受体的主要相互作用不仅仅是氢键，芳香基团的电子效应也是重要因素，因此在该图中还用其他线段标注了其他主要相互作用
