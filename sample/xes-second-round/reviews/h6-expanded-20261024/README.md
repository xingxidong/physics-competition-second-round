# H6《近代物理》审阅记录

2026-10-24完成。对照原高阶讲义物理页191—221全部31页，18道原题及分问编为11例7练，另补7道训练。成品28页讲义、5页无解答训练，25份图文详解、65幅讲义TikZ图和14幅训练题图，源码包42文件。

九个知识模块连贯解释同时性、四动量与四电流、规范与黑体模式、因果响应与辐射反作用、Schrödinger概率流、边界及变分、Hilbert与测量、算符定义域及自旋。加速杆、反应端点、热稳定性和反线性映射中不足的模型条件均写明；势垒系数、谐振子归一化、RJ频率幂次、投影及升降算符的错误已修正。逐题保留题图与解答内图，解答引用图号和图中变量。

- [逐题及知识映射](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/source_audit.json)：18道原题、9知识模块、原图及26条修正/条件。
- [结构检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/content_checks.json)：37个TeX模块、11例14练25解、图号与引用、用语检查。
- [独立计算核验](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/physics_checks.json)：141组矩阵、数值积分、ODE、边界、变分和测量检查。
- [PDF检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/pdf_checks.json)：两版33页无缺字、溢出、未解引用或整页空白；正文内部大留白候选为0（封面、目录与末页另计）。
- [图文复查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/visual_review.json)及[编辑复查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/editorial_review.json)：全部页面及配图复核，修正曲线、标签和末题分页。
- [源码包检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/package_checks.json)及[ZIP独立编译](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/bundle_compile_checks.json)：实际解压后的两个入口均与审阅PDF的页数、正文一致。
- [最终交付核验](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/final_delivery_checks.json)：502份既有源文件及92份先前PDF/ZIP保持原指纹，交付文件与核验记录绑定。

[完整复验脚本](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h6-expanded-20261024/validate_final.py)可重建两版并执行结构、物理、原件、PDF及便携源码包检查；视觉复查仍需人工逐图判断。单元状态为sample_reviewed，全书release_status保持not_ready。
