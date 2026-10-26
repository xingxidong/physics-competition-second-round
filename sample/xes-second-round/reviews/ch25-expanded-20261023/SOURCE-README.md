# 第25章《光的衍射》可编辑源文件

包含完整讲义与无解答训练册两个独立入口，全部配图由TikZ/PGFPlots绘制。解压后在该目录执行：

```sh
latexmk -g -norc -xelatex -interaction=nonstopmode -halt-on-error main.tex
latexmk -g -norc -xelatex -interaction=nonstopmode -halt-on-error training.tex
```

需要XeLaTeX、ctex、TikZ、PGFPlots、tcolorbox及宋体等中文字体；当前工程使用macOS Songti SC与Latin Modern Math。实际字体选择沿用所附style.tex。

`chapters/ch25-diagrams.tex` 保存全部可编辑图形宏，四个理论文件、例题、训练和详解分别保存。`assets/ch25/` 包含可编辑曲线数据及生成脚本。数据表已随包提供，编译不需要Python；重新生成表格需Python、NumPy与mpmath，运行 `python3 assets/ch25/generate_data.py`。

题图和解图分别编号并相互引用。六屏题F包括左下象限的内圆遮挡与外侧遮挡，不能删掉外侧灰区。振幅、强度和无限孔径归一化的前提见正文。

源码与配图供继续修订。来源对照、校核脚本及审阅过程保存在工程的编审目录，不混入学生正文。`source-manifest.json` 记录包内文件的SHA-256，可据此核对文件是否改变。
