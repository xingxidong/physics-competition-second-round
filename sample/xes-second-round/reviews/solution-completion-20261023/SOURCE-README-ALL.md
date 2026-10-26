# 第1—26章讲义源码

本包包含已完成26章的当前TeX正文、可编辑TikZ配图、样式及实际引用的资源。解答修订日期为2026年10月23日；本轮补写104份解答，题干和原有实质内容保留。并非704份答案都重新扩写。

各章可独立编译：`main-ch26.tex`为第26章含详解讲义，`training-ch26.tex`为对应无解答训练版；把26替换成01至26即可选择其他章。请在解压后的根目录运行，例如：

```sh
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error main-ch26.tex
latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error training-ch26.tex
```

环境需要XeLaTeX、ctex、TikZ/PGFPlots及样式中使用的宏包和中文字体。相对路径从本包根目录计算，不能单独移动入口文件或chapters目录。

图形均保留TikZ源码；assets目录内的数据与光谱资源按原用途保留。资料来源的历史审阅说明另存原工程，不是本包的编译依赖。source-manifest.json记录本包文件哈希。book.json保留全书原有规划；第27、28章尚未完成，本包不包含这两章，也不作为全书正式发布版。
