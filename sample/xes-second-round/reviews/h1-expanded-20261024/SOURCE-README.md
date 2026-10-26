# H1《力学》可编辑源码

包含50份TeX与TikZ模块、共享样式、目录数据及两个编译入口，共55个文件。无外部位图依赖。

- main.tex：含知识推导、18道例题、24道训练及42份图文详解。
- training.tex：24道分层训练，保留题图，隐藏解答。
- advanced/h1-diagrams.tex：通用TikZ图形命令；各题的题图与解图保存在对应的h1-e或h1-p文件。

用支持中文字体的XeLaTeX编译，建议latexmk -xelatex main.tex和latexmk -xelatex training.tex。
需安装ctex、unicode-math、tikz、pgfplots、tcolorbox等常用宏包。保留目录结构后可在其他路径编译。

编号H1独立于正文第1—28章。所有题目及解答图均可编辑；修改物理条件时须同步核对题图、解图及引用。
