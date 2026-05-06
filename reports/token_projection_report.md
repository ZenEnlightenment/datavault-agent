# Token Projection Report

This report separates local deterministic trace tokens from projected LLM tokens. The current repository runs locally for reproducibility, while the production version would call an LLM at each Agent stage.

## Per-Query Projection Model

- Local trace token multiplier: 32x
- Base schema/glossary/context budget: 12000 tokens
- Average projected LLM tokens per question: 29968
- Total projected LLM tokens for evaluation set: 899040

## Production Volume Projection

- 1,000 questions/day: about 29,968,000 tokens/day
- 5,000 questions/day: about 149,840,000 tokens/day
- 10,000 questions/day: about 299,680,000 tokens/day
- 5,000 questions/day for 30 days: about 4,495,200,000 tokens/month

## Why The Token Need Is High

- Each user question passes through multiple Agent stages instead of one prompt.
- Each stage needs business glossary, metric definitions, schema context, examples, and prior Agent outputs.
- Validation and correction loops require additional context when SQL or field grounding fails.
- Production rollout across sales, finance, inventory, and customer domains would increase schema and glossary context.
