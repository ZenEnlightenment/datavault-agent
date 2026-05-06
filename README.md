# DataVault Agent

DataVault Agent is a runnable AI-agent project for enterprise data analysis workflows. It turns a business question in natural language into a validated query plan, SQL, SQLite execution result, trace log, token estimate, and readable business summary.

The project is designed as a portfolio artifact for AI/Agent capability evaluation: it demonstrates long-chain reasoning, domain profile grounding, multi-agent collaboration, validation, and testable output.

## Pain Point

Business teams often rely on data analysts for repeated SQL requests, metric definitions, and cross-table joins. That creates three recurring problems:

- Non-technical users cannot independently query data.
- Different teams use inconsistent metric definitions.
- Analysts spend too much time on repetitive data extraction instead of higher-value analysis.

DataVault Agent addresses this by using a grounded domain profile to map natural language questions to trusted business metrics, dimensions, filters, and SQL.

## Agent Flow

```mermaid
flowchart LR
    A["User question"] --> B["Planner Agent"]
    B --> C["Domain Mapper"]
    C --> D["Query Spec Builder"]
    D --> E["SQL Agent"]
    E --> F["Validator Agent"]
    F --> G["Executor"]
    G --> H["Report Agent"]
```

## What It Demonstrates

- Long-chain reasoning from question parsing to final answer.
- Multi-agent decomposition across planning, SQL generation, validation, execution, and reporting.
- Domain profile grounding to reduce hallucinated fields and metric definitions.
- Guardrails that reject unknown metrics, dimensions, and unsafe SQL.
- Local SQLite execution over sample order data instead of a pure mock.
- Agent trace logs with per-step token estimation and latency.
- Batch evaluation report with measurable hit rates and validation rates.
- Testable behavior with example unit tests.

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
- `runs/eval/*.json` Agent trace files

The report includes metric hit rate, dimension hit rate, SQL validation pass rate, average latency, and estimated token usage.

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
