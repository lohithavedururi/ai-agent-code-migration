#!/usr/bin/env python3
"""Legacy Java migration assistant (demo).

A small, dependency-free agent-style pipeline inspired by real legacy-to-modern
Java migration work: scan -> classify risks -> propose a strangler-fig plan ->
suggest characterization tests. It is deliberately deterministic and offline:
no employer code, no API keys, and no claim that an LLM rewrote anything.
An LLM step can be plugged in later behind the same report format.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

RULES = [
    ("servlet-api", r"HttpServlet|doGet|doPost", "HTTP handling is coupled to the servlet API",
     "Extract a thin REST controller; keep business rules in a service layer."),
    ("raw-jdbc", r"DriverManager|createStatement|executeQuery", "Raw JDBC with manual connection handling",
     "Move to Spring Data JPA / JdbcTemplate with parameterized queries."),
    ("sql-concatenation", r'"\s*(SELECT|INSERT|UPDATE|DELETE)[^"]*"\s*\+', "SQL built by string concatenation (injection risk)",
     "Replace with bind parameters before any other refactor."),
    ("jsp-scriptlet", r"<%[^@=]", "JSP scriptlets mix view and logic",
     "Return DTO/JSON from an API; render in Angular/React."),
    ("business-rules-in-web-layer", r"discount|taxRate|HALF_UP", "Pricing/tax rules live in the web layer",
     "Extract pure functions and pin behaviour with characterization tests first."),
    ("hardcoded-config", r'"jdbc:|password\s*=\s*"', "Hardcoded connection/config values",
     "Externalize to environment-backed configuration (12-factor)."),
]


@dataclass
class Finding:
    rule: str
    line: int
    problem: str
    action: str


@dataclass
class Report:
    path: str
    findings: list[Finding] = field(default_factory=list)

    @property
    def risk(self) -> str:
        rules = {f.rule for f in self.findings}
        if "sql-concatenation" in rules:
            return "HIGH"
        return "MEDIUM" if len(rules) >= 3 else "LOW" if rules else "NONE"


def scan(text: str, path: str = "<input>") -> Report:
    report = Report(path=path)
    for rule, pattern, problem, action in RULES:
        for match in re.finditer(pattern, text):
            line = text.count("\n", 0, match.start()) + 1
            report.findings.append(Finding(rule, line, problem, action))
    seen=set(); report.findings=[f for f in report.findings if (f.rule,f.line) not in seen and not seen.add((f.rule,f.line))]
    report.findings.sort(key=lambda f: (f.line, f.rule))
    return report


def render(report: Report) -> str:
    out = [f"# Migration report: `{report.path}`", "", f"**Risk:** {report.risk}", ""]
    if not report.findings:
        return "\n".join(out + ["No legacy patterns detected. Safe to migrate incrementally.", ""])
    out += ["## Findings", "", "| Line | Pattern | Problem | First move |", "|---|---|---|---|"]
    out += [f"| {f.line} | {f.rule} | {f.problem} | {f.action} |" for f in report.findings]
    out += ["", "## Strangler-fig plan", "",
            "1. **Characterize first** — golden-master tests around current outputs (discount thresholds, tax-after-discount, rounding).",
            "2. **Extract pure logic** — move pricing/tax rules out of the web layer unchanged.",
            "3. **Parameterize SQL** — eliminate concatenation before touching anything else.",
            "4. **Thin API** — Spring Boot REST controller returning DTOs; legacy route stays live behind a facade.",
            "5. **Cut over by route** — shift traffic endpoint by endpoint, compare outputs, then retire the servlet/JSP.",
            "", "## Characterization tests to write first", "",
            "- Boundary values either side of every discount threshold (inclusive vs exclusive).",
            "- Rounding mode and order of operations (tax after discount).",
            "- Empty / null / malformed input behaviour exactly as the legacy code behaves today.", ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="Legacy .java/.jsp file to scan")
    parser.add_argument("-o", "--output", help="Write the Markdown report here instead of stdout")
    args = parser.parse_args(argv)
    path = Path(args.file)
    if not path.is_file():
        print(f"error: no such file: {path}", file=sys.stderr)
        return 2
    report = render(scan(path.read_text(encoding="utf-8", errors="replace"), str(path)))
    if args.output:
        Path(args.output).write_text(report, encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
