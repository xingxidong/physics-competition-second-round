# 第28章《量子论》可编辑源码

本包包含讲义与无解答训练册两个入口。完成于2026-10-24，所有图形均为可编辑TikZ源码。

- `main.tex`：知识讲解、10道例题、24道分层训练及34份图文详解。
- `training.tex`：同源24道训练题，不含答案。
- `chapters/ch28-diagrams.tex`：公用绘图宏；专用图也保留在相应TeX文件内。
- 其余 `chapters/ch28-*.tex`：辐射、原子、波函数、选读深化、例题、训练和解答。

使用支持ctex与unicode-math的XeLaTeX/TeX Live，在本包目录运行 `latexmk -xelatex main.tex` 或 `latexmk -xelatex training.tex`，直到交叉引用稳定。字体沿用原工程的ctex平台配置和Latin Modern数学字体。

`book.json` 保留原工程书目配置，本包只包含第28章及其两个入口。源码不依赖原页截图和外部图文件。来源映射、核算脚本和编审记录保存在原工程内部的 `reviews/ch28-expanded-20261024/`，不混入学生正文。题设中的模型、边界和近似条件属于解题所需信息，保留在正文。
