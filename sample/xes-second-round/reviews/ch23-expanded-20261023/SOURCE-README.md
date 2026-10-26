# 第23章《光学仪器》可编辑源码

`main.tex` 编译含详解讲义，`training.tex` 编译无解答训练册。两者共用 `chapters/ch23*.tex` 与 `assets/ch23/`。所有插图均为TikZ/PGFPlots，数值曲线的数据文件与生成的可编辑TikZ色片、Cassini曲线一并保留。

解压后在本目录执行：

```sh
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error main.tex
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error training.tex
```

需要TeX Live中的ctex、TikZ、PGFPlots、unicode-math、tcolorbox等常用组件。当前工程使用macOS的Songti SC与Latin Modern数学字体；在其他系统编译，可将两个入口中的CJK字体设置改为本机已安装的中文字体。

章节结构：色度与视觉、光度量与守恒、光阑光瞳与视场、常见仪器与误差、8例、18练、26份详解。主入口仅用于本章；`book.json`保留全书目录信息，不表示其他章节已收入此源码包。

`source-manifest.json`列出包内每个源文件的SHA-256。原始CIE数据、作者、DOI与CC BY-SA 4.0许可见 `assets/ch23/README.md` 和相邻JSON元数据；其派生曲线与色度图保留相同许可。图底色和部分结构图是明确标注的示意，不用于定量读数。
