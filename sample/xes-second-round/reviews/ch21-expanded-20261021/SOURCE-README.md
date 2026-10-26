# 第21章《光波与光线》可编辑源码

`main.tex` 编译含详解讲义，`training.tex` 编译无解答训练册。请在解压后的根目录运行 XeLaTeX，保持 `chapters/` 与 `style.tex` 的相对位置。

```bash
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
latexmk -xelatex -interaction=nonstopmode -halt-on-error training.tex
```

也可各运行两次 `xelatex main.tex`、`xelatex training.tex`，以解析目录及交叉引用。需要支持中文的 TeX Live/MacTeX、TikZ、PGFPlots、tcolorbox、unicode-math 等常用宏包；原项目使用 macOS 中文字体，其他平台由 ctex 选择其中文字体配置。

- `chapters/ch21.tex`：本章入口与训练版分支。
- `chapters/ch21-waves.tex`、`ch21-interface.tex`、`ch21-rays.tex`、`ch21-interpretation.tex`：理论与条件检验。
- `chapters/ch21-examples.tex`：10道例题及详解。
- `chapters/ch21-practice.tex`、`ch21-solutions.tex`：24道分层练习及详解。
- `chapters/ch21-diagrams.tex`：全部配图的可编辑 TikZ/PGFPlots 定义；题目和解答在各自位置调用图形并填写条件与标签。
- `source-manifest.json`：包内文件的 SHA-256，便于确认版本。

讲义有82幅编号图。每道例题、练习均含题图及解答图，解答正文引用相应图号。源码不依赖扫描图或外部图片。`book.json` 保留全书章节元数据；本源码包只包含第21章，按上面的独立入口编译即可。
