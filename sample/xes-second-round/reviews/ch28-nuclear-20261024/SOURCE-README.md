# 第28章《量子论》可编辑源码

本版在2026-10-24原审阅版后续写“核反应、衰变与计数”一节，含14道例题、32道分层训练及46份图文详解。全部102幅编号图使用TikZ，图形源码在相应TeX文件及公用绘图文件中。

- `main.tex`：完整讲义与全部解答。
- `training.tex`：同源32道训练，不含解答。
- `chapters/ch28-nuclear*.tex`：本次新增的一节及其4例8练和详解。
- 其余 `chapters/ch28*.tex`：此前已交付的内容与绘图宏。

使用支持ctex、unicode-math和TikZ的XeLaTeX/TeX Live，在包目录运行 `latexmk -xelatex main.tex` 或 `latexmk -xelatex training.tex`，直到交叉引用稳定。共18个文件，不依赖外部截图和图文件。book.json保留原工程书目配置，本包只含第28章的源码与两个入口。

本节来源对照、公式核验和图形审查记录保存在原工程 `reviews/ch28-nuclear-20261024/`；学生正文不混入编审信息。
