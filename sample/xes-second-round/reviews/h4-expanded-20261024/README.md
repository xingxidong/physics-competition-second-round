# H4《电磁学》审阅记录

2026-10-24完成。对照[高阶原讲义](</Users/dongxingxi/Documents/物理竞赛一轮资料/参考资料/学而思资料/二轮/讲义 .pdf>)物理页131—160，共30页，其中160页仅页眉页码。全部27道编号题及分问均已保留，编为15例、12练和27份图文详解。

含详解讲义33页、无解答训练5页；讲义74幅TikZ图，训练保留12幅题图。40个本章TeX模块与样式、目录数据、双入口和说明共45文件。每题在题干及解答中均有图，解答明确引用图中条件与符号。

十个知识模块覆盖作用量与规范、静电分布与几何、多极展开、电介质、Green与导体电容、静磁能量、磁化与超导边界、电磁波与离子晶格、矩形波导、推迟势与辐射。知识讲解按条件、推导、物理含义和检验衔接，补齐原有略证和适用范围。

- [原件逐题与知识映射](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h4-expanded-20261024/source_audit.json)：27题及全部分问，30项规范、修正、条件与分页记录。
- [结构检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h4-expanded-20261024/content_checks.json)：题数、解答数、图号唯一性、题图与解图引用、用语。
- [数学物理核验](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h4-expanded-20261024/physics_checks.json)：85组独立符号、数值、边界和守恒检查，包括导体球倾斜偶极的完整力与力矩、椭球等效焦盘、Neumann连续像源、相交圆柱磁矩、黄昆系数与波导四壁连续性。
- [PDF检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h4-expanded-20261024/pdf_checks.json)：两版无编译警告、缺字、溢出、未解引用或整页空白；正文内部留白候选为0（内容末端低于正文高度58%，封面、目录和末页另计）。
- [图形目视记录](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h4-expanded-20261024/visual_review.json)与[编辑记录](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h4-expanded-20261024/editorial_review.json)：全部图和页面已复查，修复法向与长公式标签、介电函数图、三柱体边界和单句尾页。
- [源码包检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h4-expanded-20261024/package_checks.json)及[实际解压编译](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h4-expanded-20261024/bundle_compile_checks.json)：双入口页数与提取正文均同项目PDF一致。
- [最终交付核验](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h4-expanded-20261024/final_delivery_checks.json)：绑定本章源文件、PDF、ZIP及证据指纹，核对既有章节、样式和历史成品。

原件需要明确的问题包括高斯δ归一化、周期梳语义、Helmholtz符号、时间变化矢势力项、球外Neumann像源、介质动量的物质交换、黄昆位移坐标和辐射矢势相位。引力四极式作为广义相对论输入，未以替换电磁常数作为推导。所有规范差异与实质修正均在映射中区分。本次初稿也在独立测试中修复了一个辅助势符号错误。

见[H4交付清单](/Users/dongxingxi/Documents/物理竞赛一轮资料/output/pdf/二轮/审阅样章/H4交付清单.md)。本章为sample_reviewed，全书release_status仍为not_ready。原有H1—H3及正文第1—28章的源文件和成品保持不变。下一单元为H5《光学》。
