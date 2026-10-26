# 第23章《光学仪器》续编与审阅记录

完成日期：2026-10-23。讲义44页、训练册10页，8例18练、26份详解，讲义69幅编号图、训练册18幅题图。训练分层A5/B10/C3。26题均有独立题图、解答图和解答中的图号引用，图源全部为TikZ/PGFPlots。

## 原资料与本轮范围

《兴趣二阶寒假班》物理页100—108共9页理论，135—137共3页配套题，均已逐页查看；99、109、134、138、139页只作边界确认。原7道习题及各小问映射到练23.6—23.10、23.16—23.17。图中8组10个子图信息与两张数表完成映射：浦金野照片改绘三状态机制图，原受体吸收示意改为明确标注的标准响应图，其余曲线按CIE数据重绘。

源PDF哈希、逐页理论落点、原题小问和图形改绘说明见 [source_audit.json](source_audit.json)。理论当前7541个中文字符，原9页OCR为4686，仅作为辅助下限，不能替代概念、公式、限定条件及图形的核对。原V表380—730 nm的71个5 nm采样点均保留，并延伸到780 nm共81点。

## 主要修正与展开

- 纠正原件孔径光阑、视场光阑作用对调，分别计算通光角、光束偏移、完整照明与部分渐晕。
- 亮度传递保留折射率平方和透过率，说明只有同介质无损时亮度相等；像面照度还依赖所接纳的角锥。
- 色匹配坐标与锥体信号分开，混色权重使用三刺激值之和，白点与色域评价注明参考；不保留脱离色度空间的固定色域百分比。
- 保留精确的683 SI常数与约683.002亮视觉峰值因子的区别；光效分清辐射功率、电输入功率及能量效率。
- 显微镜近点观察重算物镜共轭，原数据得到倍率−1042.75；焦深先说明所缺判据，另在明确的调节定义下得到0.250720微米物距区间。
- 望远镜联合设计保留100 m有限物距，给出波长依赖，再在550 nm时求物镜与目镜口径；完整米尺视场使用全部边缘光线，不能只放过主光线。
- Cassini题保留动力学和恒照度两问，法线与径向分开，恒照度限定过光源截面、光滑且无遮挡的点，排除力心奇点。

## 标准数据与参考核验

四份[CIE公开数据](https://cie.co.at/data-tables)的原始CSV与元数据均保留，官方MD5校验一致；数据及其派生曲线按CC BY-SA 4.0署名、保留许可。明暗视觉曲线、三类锥体响应、色匹配函数、光谱边界和RGB三角形均保留可编辑图源，屏幕底色只作示意。见 [data_sources.json](data_sources.json) 与 [数据及许可说明](../../assets/ch23/README.md)。

坎德拉定义核对[BIPM](https://www.bipm.org/en/si-base-units/candela)，683与683.002的用法核对[NIST](https://www.nist.gov/pml/sensor-science/optical-radiation/realization-candela)，望远镜圆孔分辨条件核对[Harvard教学演示](https://sciencedemonstrations.fas.harvard.edu/presentations/telescope-resolution)。分辨公式的衍射推导仍归第25章。

## 验证与交付

171项独立公式、数值、边界、光线及标准数据检查通过，见 [physics_checks.json](physics_checks.json)。题图/解图覆盖、题量分层、标签唯一、引用、语言和数表检查通过，见 [content_checks.json](content_checks.json)。两版分别完成两次显式编译，PDF结构、嵌入字体、文字编码、白色文字与日志检查通过，见 [pdf_checks.json](pdf_checks.json)。

两版54页逐页查看，讲义69幅图和训练题图放大检查；修正色度图波长、原色、温度标签重叠，补清出瞳光路延伸，分开联合设计的密集标记，将最后一题整题另起一页。最终视觉记录见 [visual_review.json](visual_review.json)。

源码包31文件，包含9份章节TeX、16份数据/图源/许可文件、共享样式与配置、讲义和训练入口及说明、源文件清单。解压后的两个入口分别独立编译，与当前审阅PDF的页数及提取文字完全一致，见 [package_checks.json](package_checks.json) 和 [bundle_compile_checks.json](bundle_compile_checks.json)。

本轮只将第23章标为审阅样章，共享样式、第20—22章源文件及审阅记录、其他章节状态未改变，全书仍为 `not_ready`。最终交付、证据指纹及范围检查见 [chapter-23-sample.json](../chapter-23-sample.json)、[final_delivery_checks.json](final_delivery_checks.json)。

[打开交付清单](/Users/dongxingxi/Documents/物理竞赛一轮资料/output/pdf/二轮/审阅样章/第23章交付清单.md)
