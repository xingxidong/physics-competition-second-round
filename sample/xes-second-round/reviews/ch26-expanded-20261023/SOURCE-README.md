# 第26章《物理光学》可编辑源文件

用 XeLaTeX 编译 `main.tex` 得含详解讲义，编译 `training.tex` 得无解答训练册。推荐分别运行 `latexmk -xelatex main.tex` 和 `latexmk -xelatex training.tex`。目录结构须保持不变，中文字体沿用工程配置。

`chapters/ch26-diagrams.tex` 包含全部可编辑 TikZ/PGFPlots 图。`assets/ch26/*.dat` 是可编辑文本数据；运行 `python3 assets/ch26/generate_data.py` 可再生四张模型数据表，需要 NumPy。水的双轴曲线为定性示意，其坐标直接保存在 TikZ 源文件中，不应作为测量光学常数使用。

9份章节源文件分别包含入口、图、复波矢与介质传播、电子响应、辐射与散射、频谱、例题、训练、详解。训练含18题，完整讲义另有8例，26份解答均有题图、解图及明确引用。`style.tex` 和 `book.json` 为本包编译依赖。

`source-manifest.json` 记录除自身外每个文件的 SHA-256。源码包两个入口均从实际ZIP解压后独立编译，并与审阅PDF核对页数及可提取正文。

这些文件是第26章审阅样章的可编辑版本，全书尚未正式发布。
