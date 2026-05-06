# DataVault Agent

DataVault Agent is an enterprise data-analysis Agent system for natural-language business intelligence. It turns ambiguous business questions into grounded metric definitions, validated SQL, SQLite execution results, Agent trace logs, token-consumption projections, and analyst-style conclusions.

The project is designed as a portfolio artifact for AI/Agent capability evaluation. It demonstrates long-chain reasoning, multi-agent collaboration, domain profile grounding, deterministic guardrails, batch evaluation, and a realistic token consumption model for production LLM deployment.

## Pain Point

Business teams often rely on data analysts for repeated SQL requests, metric definitions, and cross-table joins. That creates three recurring problems:

- Non-technical users cannot independently query data.
- Different teams use inconsistent metric definitions.
- Analysts spend too much time on repetitive data extraction instead of higher-value analysis.

DataVault Agent addresses this by using grounded domain profiles, repeatable Agent traces, SQL safety checks, and evaluation reports that can be audited by data, engineering, and business teams.

## Agent Flow

```mermaid
flowchart LR
    A["User question"] --> B["Planner Agent"]
    B --> C["Domain Mapper Agent"]
    C --> D["Query Spec Builder"]
    D --> E["SQL Agent"]
    E --> F["Validator Agent"]
    F --> G["SQLite Executor Agent"]
    G --> H["Report Agent"]
    H --> I["Evaluation & Token Projection"]
```

## What It Demonstrates

- Long-chain reasoning from question parsing to final answer.
- Multi-agent decomposition across planning, domain mapping, SQL generation, validation, execution, reporting, and evaluation.
- Domain profile grounding to reduce hallucinated fields and metric definitions.
- Guardrails that reject unknown metrics, dimensions, and unsafe SQL.
- Local SQLite execution over sample order data instead of a pure mock.
- Agent trace logs with per-step token estimation and latency.
- Batch evaluation report with measurable hit rates, validation rates, latency, and projected LLM token consumption.
- Production token projection model for high-volume business usage.
- Testable behavior with example unit tests.

## Complexity Highlights

- 7-stage Agent pipeline: Planner, Domain Mapper, Query Spec, SQL Generator, Validator, Executor, Reporter.
- Domain contract: metrics, dimensions, table, date guardrails, and allowed filters are defined outside the prompt in `configs/sales_domain.yaml`.
- Evaluation set: 30 representative business questions covering regional analysis, channel analysis, category analysis, order volume, revenue, average order value, time windows, and comparison-style prompts.
- Observability: each run writes `runs/*.json` with Agent inputs, outputs, latency, and estimated local trace tokens.
- Token planning: `reports/token_projection_report.md` estimates production LLM usage from per-query Agent stages and daily request volume.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
python scripts/init_demo_db.py
datavault "统计本月各区域销售额和同比变化"
```

You can also run it without installing:

```powershell
python scripts/init_demo_db.py
python -m datavault_agent.cli "统计本月各区域销售额和同比变化"
```

## Example Output

The CLI prints:

- parsed intent
- grounded query spec
- generated SQL
- validation result
- SQLite result rows
- final business summary
- estimated tokens and trace file path

## Evaluation

Run a batch evaluation against the example question set:

```powershell
python scripts/init_demo_db.py
python scripts/run_eval.py
```

This creates:

- `reports/eval_report.json`
- `reports/eval_report.md`
- `reports/token_projection_report.md`
- `runs/eval/*.json` Agent trace files

The report includes metric hit rate, dimension hit rate, SQL validation pass rate, average latency, local trace tokens, and projected LLM token usage.

## Run Tests

```powershell
python -m unittest discover -s tests
```

If you install the optional development dependencies, the same tests can also be run with `python -m pytest`.

## Suggested Proof Materials

For a token plan or AI builder application, you can submit:

- terminal screenshot of the CLI run
- test run screenshot
- `reports/eval_report.md` screenshot
- `runs/*.json` Agent trace screenshot
- GitHub repository link
- README screenshot showing the agent workflow
- AI platform usage or billing screenshot if available
