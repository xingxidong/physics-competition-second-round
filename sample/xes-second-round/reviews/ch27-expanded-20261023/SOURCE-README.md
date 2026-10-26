# 第27章《相对论》可编辑源码

本包包含讲义和无解答训练册两个入口，全部图形为TikZ源码，未使用原页截图或不可编辑的外部图。完成于2026-10-24。

- `main.tex`：含知识讲解、10道例题、24道训练及34份图文解答。
- `training.tex`：同源输出24道训练题，不含答案。
- `chapters/ch27-diagrams.tex`：共用TikZ绘图宏；题设专用图也保留在相应TeX文件内。
- 其余 `chapters/ch27-*.tex`：运动学、动力学、碰撞、连续物质、例题、训练与解答。

使用支持ctex和unicode-math的XeLaTeX/TeX Live，建议在本包目录执行 `latexmk -xelatex main.tex` 和 `latexmk -xelatex training.tex`。首次应运行到交叉引用稳定。正文默认沿用工程的宋体与Latin Modern数学字体，字体由ctex按平台配置。

`book.json` 是原工程书目配置，本包只交付第27章，两个入口均可独立编译。原件出处、编辑记录、核算脚本和页面截图保存在工程内部审阅目录，不混入学生正文。题目中的近似条件和模型限制属于解题所需信息，已写入正文。
