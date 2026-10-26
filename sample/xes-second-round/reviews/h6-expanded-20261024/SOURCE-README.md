# H6《近代物理》可编辑TeX与TikZ

37个章节模块，包括9个知识模块、11例、14练和25份详解。每题题干及解答内均有可编辑TikZ图；讲义65图，训练14图。入口main.tex与training.tex，后者只含训练题和题图。

本包另附style.tex、book.json、两个入口和本说明，共42文件，不依赖项目目录或额外图像。使用XeLaTeX，推荐latexmk -xelatex main.tex及latexmk -xelatex training.tex。需TeX Live的ctex、TikZ/PGFPlots、tcolorbox等常用包；中文字体按系统可安装字体调整style.tex即可。

时空号差为+---，频域约定exp(−iωt)，电子电荷−e。加速杆明确Born刚性及加速历史；衰变端点区分入射能量；负热容区分热约束；连续谱密度不当作普通秩一投影，自伴性包含定义域。本包为H6单章审阅稿。
