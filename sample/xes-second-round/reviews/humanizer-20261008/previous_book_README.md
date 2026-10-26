# 学而思物理竞赛二轮独立工程

本工程与一轮讲义完全分离。正文、分卷和总册共用 `chapters/`、`style.tex` 和 `book.json`，不使用 `\includepdf` 拼接正文。

本轮范围为四份原件的547个物理页、第1—28章及五个分卷，不含221页独立高阶讲义和H1—H6。来源目录仍保留历史元数据，但 `--scope main` 不依赖高阶单元。

构建命令：

```bash
python3 tools/build.py --chapter 1
python3 tools/build.py --volume mechanics
python3 tools/build.py --all --scope main
python3 tools/build.py --all --scope main --list
```

所有构建默认仅生成 `build/<构建名>/main.pdf`。编译两遍、通过 `qpdf` 并记录源文件和PDF哈希后，状态仍是 `built_not_reviewed`，不会复制到正式目录。未完成的章节不会用占位PDF代替；分卷或总册缺源文件时明确停止。

来源准备与审查：

```bash
python3 tools/prepare_sources.py --workers 2
python3 tools/audit.py --chapter 1
python3 tools/audit.py --all --scope main --sources --require-review
python3 tools/render_review.py --artifact chapter-01 --dpi 300
python3 -m unittest discover -s tests -v
```

`prepare_sources.py` 生成工作文本、中文OCR及源页预览，不会将机器识别标成已审阅。

- `page_inventory.jsonl`：547页独立清单，未审阅页明确保持 `unreviewed`。
- `source_inventory.jsonl`：从原件独立枚举的教学对象，不由旧台账反推。
- `source_ledger.jsonl`：源对象到正文的落点；无 `source_object_id` 的历史粗粒度条目不作为本轮完整性证据。
- `reviews/source_inventory/*.json`：人工逐页查看后录入的对象清单，可用 `tools/import_inventory.py` 合并。导入只验证对象落点，不升级章节验收。
- `reviews/<构建名>.json`：最终人工审阅记录，必须绑定当前源文件、PDF哈希和证据文件。见 `reviews/README.md`。

统一发布（默认只检查）：

```bash
python3 tools/release.py --scope main
python3 tools/release.py --scope main --publish
```

发布要求28章、五卷和总册共34份全部通过。缺任何内容、人工证据或来源映射时，正式目录不动。发布成功前将旧目录及构建源归档，再一次性替换，不生成 `final2`。

## 第1章当前样章

2026-10-04修订：70页讲义、48幅编号图，10例24练；训练版9页。将重复的场模式类比改为平面波色散和固定端弦初值的具体推导，并用两质点方程讲清内力与质心运动，保留原知识内容。 详见[本轮核验记录](reviews/ch01-04-revision-20261004/README.md)，输出与指纹见 `reviews/chapter-01-sample.json`。

## 本轮状态

2026-09-04开始全面复核。已有第1—8章底稿，第9—28章尚未编写。`chapter_status.json` 的 `chapters` 记录本轮真实进度；旧第1—7章的 `verified_locked` 已移入 `historical_chapters` 保留，不代表本轮已通过。当前工作详见 `reviews/2026-09-04-progress.md`。不依据“有PDF”“总图数相等”或自动检查通过宣称内容零遗漏。

## 第2章当前样章

2026-10-04修订：54页讲义、24幅编号图，6例21练；训练版7页。滑轮题的光滑桌面、不可伸长轻绳和滑轮半径假设前置，并说明约束求导中的方向变化。 详见[本轮核验记录](reviews/ch01-04-revision-20261004/README.md)，输出与指纹见 `reviews/chapter-02-sample.json`。

## 第3章当前样章

2026-10-04修订：54页讲义、41幅编号图，5例18练；训练版8页。圆环斜杆改成两问并完整求解；平板车明确锁止过程与几何范围、证明接触冲量非负；双螺旋补齐起滑、自锁与停止；水带明确绷紧范围，小圆柱补静动摩擦关系。题图同步修改。 详见[本轮核验记录](reviews/ch01-04-revision-20261004/README.md)，输出与指纹见 `reviews/chapter-03-sample.json`。

## 第4章当前样章

2026-10-04修订：51页讲义、35幅编号图，5例14练；训练版6页。补周期与非周期外力叠加响应、方波例子及图；补两类二重操作、全部六个正交环模图及方程核验；统一绳题阶段符号，明确软链假设。 详见[本轮核验记录](reviews/ch01-04-revision-20261004/README.md)，输出与指纹见 `reviews/chapter-04-sample.json`。

## 第5章当前样章

2026-10-04：20页讲义、14幅编号图，5例6练、11份解答；训练版3页。逐模块对照原资料，补全轨道积分、稳定性和散射条件，重绘原图及分析图，修正彗星角度和叉乘符号。详见[本轮核验记录](reviews/ch05-expanded-20261004/README.md)，输出与指纹见 `reviews/chapter-05-sample.json`。

## 第6章当前样章

2026-10-04：25页讲义、18幅编号图，6例10练、16份解答；训练版5页。补齐六条动力学关系与张量推导，详解瞬心、硬币、台球和非均匀椭圆板，增加平面与空间转动例题；原图全部重绘。详见[本轮核验记录](reviews/ch06-expanded-20261004/README.md)，输出与指纹见 `reviews/chapter-06-sample.json`。

## 第7章当前样章

2026-10-07：33页讲义、26幅编号图，6例12练、18份解答；训练版5页。逐页对照16个源教学页，三个原理论模块未压缩表述量，原11幅插图重绘；补齐音叉的机械边界、连续悬绳平衡、柱面波远场条件及粘滑重置模型，增加波能量、驻波、声学、多普勒和色散训练。详见[本次核验记录](reviews/ch07-expanded-20261007/README.md)，输出与指纹见 `reviews/chapter-07-sample.json`。
