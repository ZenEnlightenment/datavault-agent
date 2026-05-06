# Mimo Token Plan Project Description

我构建了一个面向企业数据分析场景的 DataVault Agent，用来解决业务人员“不会写 SQL、跨表口径不一致、数据查询依赖数据分析师”的核心痛点。用户可以用自然语言提出问题，例如“统计本月各区域销售额和同比变化”，Agent 会自动完成意图识别、业务字段映射、指标口径匹配、SQL 生成、执行结果校验和结果解释。

项目的核心逻辑包含多阶段长链推理：首先解析用户问题中的时间、维度、指标和筛选条件；然后根据预设的 domain profile 匹配业务口径，避免模型自由发挥；接着生成结构化 Query Spec，再转成 SQL；最后通过规则校验和测试用例对结果进行验证，降低错误查询和幻觉风险。系统采用多 Agent 协作模式，Planner Agent 负责拆解问题，Domain Mapper 负责业务口径绑定，SQL Agent 负责生成查询，Validator Agent 负责检查字段、权限和结果合理性，Executor Agent 负责执行或模拟执行，Report Agent 负责输出可读的业务结论。

目前该项目已经完成 MVP+ 工程增强版本，包括意图解析、SQL 生成、查询编排、领域配置校验、SQLite 样例数据库执行、Agent trace 日志、token 使用估算、批量评测报告、结果总结和单元测试。项目内置销售订单样例数据和评测问题集，可自动统计 metric 命中率、dimension 命中率、SQL 校验通过率、平均耗时和估算 token 消耗。它的目标是让非技术业务人员也能稳定获取可信数据分析结果，同时减少数据团队在重复取数、口径解释和报表核对上的时间消耗。后续计划接入真实数据库、权限控制、Excel 对照评测和自动化报表生成流程。

可量化证明方面，项目支持运行 `python scripts/run_eval.py` 自动生成 `reports/eval_report.md` 和 `runs/eval/*.json`。这些文件可以作为审核材料，证明项目不是静态 Demo，而是具备可复现运行链路、可审计 Agent 过程和可量化效果指标的工程项目。
