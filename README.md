# 高中物理竞赛讲义

本仓库保存当前物理竞赛二轮讲义工程，包含主线第1—28章与高阶H1—H6，共34章、960道题及960份解答。知识讲解、题目和解答使用LaTeX排版，配图保留可编辑TikZ源码。

## 下载现行版本

现行版本为2026年10月26日全书审查后的修订版。完整合订本1457页，主线全册1270页。

- [完整合订本：主线与高阶深化](output/pdf/二轮/全书修订版/高中物理竞赛二轮讲义_主线与高阶深化.pdf)
- [主线第1—28章合订本](output/pdf/二轮/全书修订版/高中物理竞赛二轮讲义_主线全册.pdf)
- [完整合订本可编辑TeX与TikZ源码包](output/pdf/二轮/全书修订版/高中物理竞赛二轮讲义_主线与高阶深化_可编辑TeX与TikZ源码.zip)
- [各章讲义、无解答训练册、分卷及源码包](output/pdf/二轮/全书修订版/交付清单.md)
- [全书审查报告](output/pdf/二轮/全书修订版/全书审查报告.md)
- [交付文件校验清单](output/pdf/二轮/全书修订版/文件校验清单.json)

审查覆盖全书结构、题解与配图对应关系，并重新运行覆盖各章的34套独立检查程序；本轮重点人工核读57段解答。审查报告列出实际修改和人工核读范围。正式交付为76份PDF和42份可编辑源码包。

## 源码结构

| 目录 | 内容 |
|---|---|
| `sample/xes-second-round/chapters/` | 主线第1—28章正文、例题、训练与详解 |
| `sample/xes-second-round/advanced/` | 高阶H1—H6正文、训练与详解 |
| `sample/xes-second-round/assets/` | 讲义使用的数据和配套资源 |
| `sample/xes-second-round/tools/` | 构建、检查及发布工具 |
| `sample/xes-second-round/reviews/` | 各轮审查记录、核验脚本及结果 |
| `output/pdf/二轮/全书修订版/` | 当前正式PDF、可编辑源码包与交付清单 |
| `audit/` | 项目检查与整理记录 |

临时编译文件、审图渲染缓存、独立编译缓存和本地参考书不纳入仓库。部分历史审查记录保留本机路径及缓存文件指纹，用于记录当时的审查过程；下载和阅读请使用上面的现行版本入口。

本次公开快照包含现行源码、全部正式交付文件及本轮审查记录。另有50份较早的审查文件在本机仅存iCloud占位，未纳入本次快照；它们不参与现行讲义的TeX编译。

## 获取和编译

PDF等二进制文件使用Git LFS存储。克隆项目时先安装Git LFS，再运行：

```bash
git lfs install
git clone https://github.com/sabercldong/physics-competition-second-round.git
cd physics-competition-second-round
git lfs pull
```

直接修改或编译讲义时，可下载相应可编辑源码包，在解压目录中使用支持中文的TeX Live与XeLaTeX：

```bash
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
```

单章源码包同时提供训练版入口，入口文件名及编译说明以包内README为准。完整合订本源码包已经独立解压编译，并与交付PDF逐页核对。

二轮工程使用独立公开仓库；原一轮仓库保留其源码和Git历史。
