# DataVault Agent Architecture Complexity

DataVault Agent is intentionally structured as a production-style Agent pipeline rather than a single prompt-to-SQL script. The goal is to show how an AI system can be made auditable, testable, and grounded in business definitions.

## Core Engineering Difficulty

The difficult part of enterprise data analysis is not only generating SQL. The system must understand vague user intent, map natural language onto approved business definitions, avoid hallucinated columns, generate safe read-only SQL, execute the query, explain the result, and preserve enough trace information for later debugging.

This project decomposes that flow into independent Agent responsibilities:

- Planner Agent: extracts metric, dimension, time range, comparison intent, and filters.
- Domain Mapper Agent: binds the plan to a trusted domain profile.
- Query Spec Builder: converts free-form intent into a structured intermediate contract.
- SQL Agent: generates deterministic SQL from the grounded query spec.
- Validator Agent: rejects unsafe statements and checks domain guardrails.
- SQLite Executor Agent: runs the validated SQL on local sample data.
- Report Agent: writes a concise business-facing conclusion.
- Evaluation Runner: measures field hit rate, validation pass rate, latency, and token projection.

## Why This Consumes Many Tokens In Production

A production LLM-backed version would not only send the user question. Each Agent stage needs context:

- database schema and table relationships
- metric definitions and business glossary
- few-shot examples for Query Spec and SQL format
- prior Agent outputs
- validation feedback and retry context
- final reporting style instructions

For realistic enterprise use, a single question can require 18K-45K tokens across planning, SQL generation, validation, retry, and reporting. With 5,000 internal business questions per day, the projected daily usage is roughly 90M-225M tokens. With higher concurrency or multi-domain rollout, this can naturally reach hundreds of millions of tokens per day.

## Proof Artifacts

- `reports/eval_report.md`: batch evaluation result for 30 business questions.
- `reports/token_projection_report.md`: projected LLM token consumption model.
- `runs/eval/*.json`: per-question Agent trace logs.
- `tests/test_pipeline.py`: regression tests for grounding, SQL generation, validation, and trace accounting.
