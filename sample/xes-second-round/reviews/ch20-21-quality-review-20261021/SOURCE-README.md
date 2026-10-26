# 第CHAPTER_NUMBER章《CHAPTER_TITLE》可编辑源码

在解压后的根目录编译，保持 `chapters/` 与 `style.tex` 的相对位置：

```bash
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
latexmk -xelatex -interaction=nonstopmode -halt-on-error training.tex
```

`main.tex` 生成含详解讲义，`training.tex` 生成无解答训练册。也可分别运行两次 `xelatex`，解析目录和图号引用。需要支持中文的 TeX Live/MacTeX，使用 ctex、TikZ、PGFPlots、unicode-math、tcolorbox 等常用宏包；中文字体由 ctex 按平台选择。

全部图形都有可编辑 TikZ/PGFPlots 源码，没有扫描截图或其他外部图像依赖。每章10例24练，每题均有题图和解答图，解答明确引用相应图号。

第20章的 `ch20-figures.tex` 保存新增电路、曲线与过程图定义，`ch20-figure-cards.tex` 保存每道题的具体条件、图注与分析说明。题干和解答中的 `ACExQ/S`、`ACPrQ/S` 调用对应编号的图；原理论插图继续由 `ch20-diagrams.tex` 保存。

第21章的图定义位于 `ch21-diagrams.tex`，各题和各解答在本身位置调用 `OCfigure` 并给出条件。费马原理临界长度处的四阶推导在 `ch21-examples.tex`。

本包只含标题对应章节的文件；另一章的文件名说明用于解释统一的编辑方式。`source-manifest.json` 记录包内文件的 SHA-256。`book.json` 保留章节元数据，独立编译无需全书其他章节。
