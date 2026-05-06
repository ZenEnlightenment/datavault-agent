# Mimo Token Plan Project Description

我构建了一个面向企业经营分析场景的 DataVault Agent，用来解决业务人员不会写 SQL、跨表口径不一致、指标定义分散、数据查询长期依赖分析师的问题。用户可以用自然语言提出复杂业务问题，例如“统计本月各区域销售额和同比变化”“分析今年各渠道客单价排名”“统计本周各品类订单数”，系统会自动完成意图识别、业务字段映射、指标口径匹配、结构化 Query Spec 生成、SQL 生成、安全校验、SQLite 数据执行、结果总结和评测记录。

项目的核心逻辑包含多阶段长链推理和多 Agent 协作：Planner Agent 负责从自然语言中拆解时间范围、指标、维度、对比方式和隐含分析意图；Domain Mapper Agent 根据预设的 sales domain profile 绑定可信业务口径，避免模型自由生成不存在的字段；Query Spec Builder 将开放式问题转成可审计的中间结构；SQL Agent 负责生成只读 SQL；Validator Agent 检查 SQL 是否包含危险操作、是否引用合法业务表、是否带有时间字段保护；SQLite Executor Agent 在本地样例数据库中执行查询；Report Agent 将查询结果转化为业务人员可理解的结论；Evaluation Runner 批量统计 metric 命中率、dimension 命中率、SQL 校验通过率、耗时和 token projection。

目前项目已完成 MVP+ 工程增强版本，包括核心 Agent 代码、业务域配置、销售订单样例数据、SQLite 初始化脚本、CLI 命令行入口、30 条业务问题评测集、批量评测脚本、单元测试、Agent trace 日志、token 消耗投影报告和 README 说明。每次运行都会输出完整 trace，记录每个 Agent 节点的输入、输出、耗时和 token 估算，便于复盘长链推理过程。当前批量评测可生成 `reports/eval_report.md` 和 `reports/token_projection_report.md`，用于证明项目具备可复现运行链路、可审计过程和可量化效果。

token 消耗方面，当前仓库采用本地确定性执行，保证审核者可以复现；生产版本接入 LLM 后，每个用户问题会经过多个 Agent 节点，每个节点都需要业务 glossary、schema、指标定义、few-shot 示例、上游 Agent 输出和验证反馈。项目内置的 projection 模型显示，单个复杂业务问题预计会消耗数万 tokens。如果企业内部按每日 1,000-10,000 次自然语言查询计算，日 token 需求可达到千万到亿级。这个项目的目标是让非技术业务人员稳定获取可信数据分析结果，同时显著减少数据团队在重复取数、口径解释和 SQL 编写上的时间消耗。
