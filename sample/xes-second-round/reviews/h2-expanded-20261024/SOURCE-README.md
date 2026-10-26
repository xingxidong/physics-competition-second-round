# H2《热学》可编辑源码

- main.tex：含知识讲解、例题及全部练习详解的讲义入口。
- training.tex：15道无解答分层训练入口。
- advanced/h2*.tex：全部37个可编辑模块，图形均为TikZ源码；无需外部图片。
- style.tex：与项目一致的版式及宏定义。

使用XeLaTeX或latexmk -xelatex编译入口文件；从本目录运行，并至少编译两遍以解析交叉引用与目录。中文字体由ctex选择，需安装可用的中文字体及TikZ、tcolorbox、unicode-math等依赖。

本章以粒子数N和玻尔兹曼常数k书写，题目中另有说明的自然单位制除外。原讲义27道编号题全部映射为12道例题和15道训练，所有题目均有题图与解答过程图。对原件符号和不充分条件的处理记录保存在主项目的reviews/h2-expanded-20261024/source_audit.json。

