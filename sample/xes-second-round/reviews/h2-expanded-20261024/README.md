# H2《热学》核验记录

2026-10-24完成：31页讲义、6页训练册；12例15练27份详解；62幅讲义TikZ图、15幅训练题图。

原件为[高阶讲义](</Users/dongxingxi/Documents/物理竞赛一轮资料/参考资料/学而思资料/二轮/讲义 .pdf>)的物理页67—86。source/保留20页原件图册，[source_audit.json](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h2-expanded-20261024/source_audit.json)记录全部27题及分问、全部知识对象和两组原图的映射，并列出16项原件错误修正或条件限定，无遗漏教学对象。

七个知识模块用模型、约束、推导及适用条件连贯讲解。每题题干与解答过程各有图，并明确引用；重力五问、表面三问及弱简并四问完整。原题简述不充分的振子、转子和无动能偶极模型已明确约定并记录。

[物理检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h2-expanded-20261024/physics_checks.json)87项通过，包括独立高度积分与能量方差、哈密顿相流体积、动量球计数、固定N费米数值积分、玻色积分与弱简并展开；校验不是对所有物理结论的穷尽证明。

[内容检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h2-expanded-20261024/content_checks.json)、[PDF检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h2-expanded-20261024/pdf_checks.json)、[编辑审阅](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h2-expanded-20261024/editorial_review.json)和[图文审阅](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h2-expanded-20261024/visual_review.json)均通过。62幅讲义图逐一检查，两版37页复核版面及衔接。最后仅调整练14的讲义换页，图源码保持一致，末三页再次目视复查。无整页空白、正文内部大面积留白候选、溢出、缺字或未解引用；正常封面、目录与末页留白另计。

[源码包检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h2-expanded-20261024/package_checks.json)与[解压编译检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h2-expanded-20261024/bundle_compile_checks.json)确认42文件ZIP两个入口的页数、正文与工程版相同。[最终交付检查](/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/h2-expanded-20261024/final_delivery_checks.json)绑定当前37源文件、交付PDF/ZIP及核验证据，并核对旧章节和既有成品不变。

复核顺序：prepare_review.py、build_h2.py、check_content.py、check_physics.py、audit_sources.py、check_pdf.py、package_sources.py、check_bundle.py，再完成图文人工复查与record_reviews.py及record_delivery.py交付记录。修改TeX后须重新构建与复查，旧审阅记录不可自动继承。

交付见[H2清单](/Users/dongxingxi/Documents/物理竞赛一轮资料/output/pdf/二轮/审阅样章/H2交付清单.md)。整书release_status保持not_ready。

