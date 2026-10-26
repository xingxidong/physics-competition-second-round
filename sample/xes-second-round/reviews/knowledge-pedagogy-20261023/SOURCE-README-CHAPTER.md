# 本章可编辑讲义源码

本包为2026年10月23日知识讲解与分页复核后的当前版本。包含TeX正文、可编辑TikZ图、样式和编译资源，原题、小问及已有解答保留。

请在解压根目录编译：

```sh
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error main.tex
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error training.tex
```

main.tex生成讲义，training.tex生成无解答训练册。环境需要XeLaTeX、ctex、TikZ/PGFPlots、样式所用宏包及中文字体。source-manifest.json记录逐文件哈希。原始资料及历史编审记录另存原工程。
