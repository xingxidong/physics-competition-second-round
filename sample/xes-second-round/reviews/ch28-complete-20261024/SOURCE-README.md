# 第28章《量子论》可编辑源码

2026-10-24章末核过程续写后，本版补齐康普顿散射，按原规划六个知识专题完成章节对照。全章17例38练55份图文详解、122幅TikZ编号图。

- `main.tex`：完整讲义与全部解答。
- `training.tex`：同源38道训练，不含解答。
- `chapters/ch28-compton*.tex`：康普顿知识讲解和新增3例6练及解答。
- `chapters/ch28-nuclear*.tex`：核反应、衰变与计数及其题解。
- 其他 `chapters/ch28*.tex`：辐射、原子、波函数、选读及原有题解；全部图形源在TeX内。

使用支持ctex、unicode-math和TikZ的XeLaTeX/TeX Live，在包目录运行 `latexmk -xelatex main.tex` 或 `latexmk -xelatex training.tex`，直到交叉引用稳定。共22个文件，不依赖外部截图和图文件。book.json保留原工程书目配置，包内只含第28章与两个入口。

来源、章节覆盖、计算及视觉核验记录保存在原工程 `reviews/ch28-complete-20261024/`；学生正文不混入编审信息。
