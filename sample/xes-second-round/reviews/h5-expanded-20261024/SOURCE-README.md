# H5《光学》可编辑TeX与TikZ
35个章节模块，包括9个知识模块、11例、12练和全部23份详解。全部图可在相应TeX内编辑。入口为main.tex和training.tex，后者只含训练题和题图。以XeLaTeX编译，推荐latexmk -xelatex main.tex；第二入口同理。需TeX Live常用ctex、TikZ/PGFPlots、tcolorbox包及style.tex指定的字体，其他系统可按已安装中文字体调整样式。
本包另附样式、目录数据、两个入口、此说明、两份CIE数据及许可说明，共43文件。光视效率图读取assets/ch23/CIE_sle_photopic.csv，保持相对路径即可独立编译。
全章采用exp(−iωt)、约化倾角和有符号曲率。拟光栅例题保留原约束审查并声明修订模型，条件答案不能移作未经定义的大角度实物设计。本包为H5单章审阅稿。
