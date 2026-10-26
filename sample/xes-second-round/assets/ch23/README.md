# 第23章光度与色度数据

原始数据作者及发布者：International Commission on Illumination (CIE), Vienna, Austria。

- CIE 2019, Colour-matching functions of CIE 1931 standard colorimetric observer. DOI: https://doi.org/10.25039/CIE.DS.xvudnb9b
- CIE 2006, CIE 2006 LMS cone fundamentals for 2° field size in terms of energy. DOI: https://doi.org/10.25039/CIE.DS.tijidesg
- CIE 2019, CIE spectral luminous efficiency for photopic vision. DOI: https://doi.org/10.25039/CIE.DS.dktna2s3
- CIE 2019, CIE spectral luminous efficiency for scotopic vision. DOI: https://doi.org/10.25039/CIE.DS.gr6w4b5g

以上数据及元数据中的许可为 **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**：https://creativecommons.org/licenses/by-sa/4.0/ 。原始CSV与JSON元数据原样保留，MD5与官方公布值校验一致。

本章据这些数据生成 `cie-plot.dat`、`locus-path.dat`、`chromatic-fill.tex`、`v-table.tex`，并将Planck谱对标准色匹配函数积分得到 `planck.dat` 与 `planck-path.dat`。这些数据派生文件、图中相应数据曲线及色度图也按CC BY-SA 4.0提供。改动包括：线性插值、截取绘图区间、色度归一化、数表转排、用有限三角片作仅供示意的屏幕底色。未将色匹配函数替换为拟合高斯。

`cassini-paths.tex` 为根据Cassini曲线方程计算的独立几何图源，不来自CIE数据。所有TikZ源均可编辑；屏幕底色不能用于色度测量，色差也不能直接用xy图中的欧氏距离衡量。

下载日期：2026-10-23。下载与派生脚本：`reviews/ch23-expanded-20261023/prepare_data.py`。完整数据来源和文件校验记录：同目录 `data_sources.json`。
