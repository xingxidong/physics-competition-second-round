# 本章可编辑讲义源码

本包为2026年10月23日解答修订后的当前版本，包含本章TeX正文、可编辑TikZ配图、样式和所需资源。题干及既有内容保留，补充了关键推导和解题图中的计算说明。

请在解压后的根目录编译：

```sh
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error main.tex
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error training.tex
```

main.tex生成含详解讲义，training.tex生成无解答训练版。需要XeLaTeX、ctex、TikZ/PGFPlots、样式所用宏包及中文字体；相对路径从本包根目录计算。source-manifest.json可用于逐文件核对。原始参考材料的历史审阅记录另存于工程，不是本包编译依赖。
