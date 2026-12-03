# 《幻灵镇魂曲》PS2 版简体中文补译

本项目面向《幻灵镇魂曲》（*Phantom of Inferno*）PS2 初回限定版 `SLPM-65203`。优先补译 PS2 新增和语义改写的文本，已能匹配的共通内容沿用 PC 汉化。PS2 已定稿内容作为衔接基准。

| 入口 | 用途 |
| --- | --- |
| [PS2-Missing-Translations.json](PS2-Missing-Translations.json) | 缺稿数据与回填映射。独立待译 5,489 条，另有复用位置 609 条 |
| [PS2-Glossary.md](PS2-Glossary.md) | 角色、组织、代号和已有排版约定 |
| [汉化规范](localization_standards.md) | 版本差分、译文要求、数据契约及验收门槛 |
| [任务计划](localization_project_plan.md) | 资料准备、试译、55 个批次及最终运行验证 |
| [修改索引](localization_modification_index.md) | 批次成果、未决条目和验收证据 |
| [AGENTS.md](AGENTS.md) / [MEMORY.md](MEMORY.md) | 协作规则与长期项目约定 |

目录沿用 [Grisaia 汉化项目](https://github.com/OthinusG/grisaia_zh_localization/tree/9c9cd3578a62af60b6fdff12f6f138d07d386abc) 的组织方式。`analysis/` 放对齐分析及验证记录，`scripts/` 放可复用工具，`tsv/` 放对齐表与统计表。`inputs/` 放输入资料，`dist/` 放交付产物，`tmp/` 放临时导出和试验文件。

仓库根目录提供缺稿 JSON，基线清单的 5,489 个 `zh` 均为空。翻译进度以正式复核过的批次计算，复用位置计入回填覆盖率。完整 PC 与 PS2 语料及回填链确认后，先跑通一个 BIN 的试译和回读，再扩大批量处理。工作数据为 UTF-8 JSON，现阶段采用 Git 和 Python 3 标准库，无包管理器依赖。
