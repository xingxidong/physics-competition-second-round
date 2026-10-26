# 第22章《光学成像》可编辑源码

本包包含讲义与无解答训练版所需的全部章节TeX、TikZ图源、样式和编译入口。

使用XeLaTeX编译，需安装ctex、unicode-math、TikZ/PGFPlots、tcolorbox等常用TeX组件。讲义入口为main.tex，训练版入口为training.tex；在本目录运行latexmk -xelatex main.tex或latexmk -xelatex training.tex。图形均由TeX内的TikZ代码生成，不依赖外部栅格图片。

chapters/ch22-diagrams.tex包含可编辑的几何图、近轴光路和数值追迹宏。其余文件依次为物像基础、透镜组、矩阵理论、10道例题、24道训练题和训练详解。每道题有题图与解图；IMfig命令的三个实参分别是图标签、TikZ绘图调用和图注，解答引用相应图标签。

有向坐标、折轴方向与近轴精度须与图注一起修改。不同外界折射率、主平面与顶点不可混用；三维图为投影，不应直接测量图上线长作为实际距离。source-manifest.json逐项记录包内文件SHA-256，修改文件后该清单将不再对应修改后的内容。

本包只包含第22章；全书仍处于逐章审阅阶段。
