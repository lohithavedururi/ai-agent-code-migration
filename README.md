# Legacy Java Migration Agent (demo)

A small Python agent-style pipeline for legacy-to-modern Java migration:
**scan → classify risk → strangler-fig plan → characterization tests first.**

Built from the pattern of real migration work (servlet/JSP + raw JDBC →
Spring Boot REST), with synthetic examples only — no employer code. The
scanner is deterministic and offline on purpose: it shows the workflow an
AI agent follows, and an LLM rewrite step can be plugged in behind the same
Markdown report format.

## Run it

```bash
python3 legacy_migration_agent.py examples/CustomerServlet.java
python3 legacy_migration_agent.py examples/CustomerServlet.java -o report.md
```

## Test it

```bash
python3 -m unittest discover -s tests -v
```

## What it detects

Servlet API coupling, raw JDBC, SQL string concatenation (injection risk),
JSP scriptlets, business rules buried in the web layer, and hardcoded
config — each with a line number and a concrete first move.

## Roadmap

- Optional LLM step that drafts the extracted service layer from the report
- Multi-file scan with a repo-level risk summary
- Golden-master test generation from captured legacy outputs
