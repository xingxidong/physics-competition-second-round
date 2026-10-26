# 第24章《光的干涉与偏振》可编辑源码

本包包含47页含详解讲义、12页无解答训练册的两个编译入口，以及全部10个章节TeX文件。105幅讲义图、30幅训练图均由TikZ或PGFPlots绘制；每道题的题图、解图在对应章节文件中独立调用，可在ch24-diagrams.tex中修改绘图宏。无外部位图和绝对路径依赖。

- main.tex：含理论、12道例题、30道练习及42份详解。
- training.tex：仅30道训练题，不含解答。
- chapters/ch24-diagrams.tex：全部可编辑图源。
- chapters/ch24-*.tex：理论、例题、训练和详解。
- style.tex、book.json：本次编译使用的样式和目录元数据。
- source-manifest.json：包内文件SHA-256；不含该清单自身。

在本包根目录用XeLaTeX编译：

    latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error main.tex
    latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error training.tex

需要CTeX、unicode-math、TikZ、PGFPlots、tcolorbox、siunitx等常用TeX Live组件，数学字体latinmodern-math.otf。CTeX中文字体随平台选择；在不同机器更换字体后可能改变换行，应重新检查版面。两入口已在交付机上从此ZIP独立解压编译，页数及提取正文与交付PDF一致。

波动相位采用exp(-iωt)，相干矩阵J=<U U†>。原题的必要补充条件已直接写在题干：尤其环数边缘约定、球面反射探测模型，以及双棱镜横向周期拼接的最少数范围。不要删去这些条件后继续使用其特殊数值结论。

这是第24章审阅样章源码；book.json所列其余章节不全部打包，不应据此声称全书已完成。
