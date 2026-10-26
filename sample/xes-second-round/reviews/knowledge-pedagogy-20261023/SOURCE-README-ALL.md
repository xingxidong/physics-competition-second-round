# 第1—26章讲义与训练源码

本包为2026年10月23日知识讲解与分页修订后的版本，包含26章TeX正文、可编辑TikZ图、样式及编译资源。此前补写的解答完整保留；本轮把部分分类罗列改为连续讲解，并补充公式推导、适用条件、物理检验和例题衔接。

请在解压根目录编译，例如：

```sh
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error main-ch26.tex
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error training-ch26.tex
```

将26替换成01至26可选择其他章。每章有独立的讲义与训练入口，不能只移动入口而丢下chapters、assets或style.tex。环境需要XeLaTeX、ctex、TikZ/PGFPlots及样式所用宏包、中文字体。source-manifest.json保存文件哈希。

图形保留TikZ源码；光谱数据与图片按原用途保留。编审历史在原工程reviews目录，assets内的来源说明不属于编译输入。book.json保留全书规划；第27、28章尚未编写，本包为现有26章的审阅稿。
