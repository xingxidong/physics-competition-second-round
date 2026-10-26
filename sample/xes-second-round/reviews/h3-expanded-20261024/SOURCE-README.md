# H3《数学工具》可编辑源码

本包包含 34 个本章 TeX 模块及完整 TikZ 配图源码，另附样式、目录数据和两个独立入口，共 39 个文件。

- `main.tex`：含知识讲解、13 道例题、10 道训练题及全部详解。
- `training.tex`：10 道训练题，保留题图，不含解答。

请在解压目录以 XeLaTeX 编译；推荐 `latexmk -xelatex main.tex` 和 `latexmk -xelatex training.tex`。需要 ctex、TikZ/PGFPlots、tcolorbox 等 TeX Live 常用包，以及样式指定的 macOS 中文字体；在其他系统可在 style.tex 中更换为已安装字体。

所有图均为可编辑 TikZ；题图、过程图和解图位于相应的 h3-eNN.tex / h3-pNN.tex，知识图位于知识模块，公共图宏在 advanced/h3-diagrams.tex。请同时调整题干、图中符号和解答引用。独立编译已在当前 TeX Live 环境验证。

本包为 H3 单章审阅稿，不包含整套讲义的发布认证。

