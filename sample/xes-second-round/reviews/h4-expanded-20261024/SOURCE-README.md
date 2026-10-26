# H4《电磁学》可编辑源码

本包包含40个本章TeX模块与全部TikZ配图源码，另附样式、目录数据和两个入口，共45文件。

- `main.tex`：知识讲解、15道例题、12道训练题及27份详解。
- `training.tex`：12道分层训练题，保留题图，不含解答。

在解压目录用XeLaTeX编译；推荐 `latexmk -xelatex main.tex` 和 `latexmk -xelatex training.tex`。需要ctex、TikZ/PGFPlots、tcolorbox等TeX Live常用包及style.tex指定的macOS中文字体；其他系统可将字体替换为已安装字体。

74幅讲义图均为可编辑TikZ。题图、辅助图与解图位于相应h4-eNN.tex和h4-pNN.tex中，知识图在知识模块，公共宏在advanced/h4-diagrams.tex。请同步修改题设、图中符号和解答引用。两个入口已从实际ZIP独立编译核对。

全章采用SI单位及时间因子exp(−iωt)；格林函数、边界法向、固定电流或磁通约束在正文中明示。本包为H4单章审阅稿。
