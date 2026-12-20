# Migration report: `examples/CustomerServlet.java`

**Risk:** HIGH

## Findings

| Line | Pattern | Problem | First move |
|---|---|---|---|
| 2 | servlet-api | HTTP handling is coupled to the servlet API | Extract a thin REST controller; keep business rules in a service layer. |
| 3 | servlet-api | HTTP handling is coupled to the servlet API | Extract a thin REST controller; keep business rules in a service layer. |
| 5 | hardcoded-config | Hardcoded connection/config values | Externalize to environment-backed configuration (12-factor). |
| 5 | raw-jdbc | Raw JDBC with manual connection handling | Move to Spring Data JPA / JdbcTemplate with parameterized queries. |
| 6 | raw-jdbc | Raw JDBC with manual connection handling | Move to Spring Data JPA / JdbcTemplate with parameterized queries. |
| 7 | raw-jdbc | Raw JDBC with manual connection handling | Move to Spring Data JPA / JdbcTemplate with parameterized queries. |
| 7 | sql-concatenation | SQL built by string concatenation (injection risk) | Replace with bind parameters before any other refactor. |
| 8 | business-rules-in-web-layer | Pricing/tax rules live in the web layer | Extract pure functions and pin behaviour with characterization tests first. |

## Strangler-fig plan

1. **Characterize first** — golden-master tests around current outputs (discount thresholds, tax-after-discount, rounding).
2. **Extract pure logic** — move pricing/tax rules out of the web layer unchanged.
3. **Parameterize SQL** — eliminate concatenation before touching anything else.
4. **Thin API** — Spring Boot REST controller returning DTOs; legacy route stays live behind a facade.
5. **Cut over by route** — shift traffic endpoint by endpoint, compare outputs, then retire the servlet/JSP.

## Characterization tests to write first

- Boundary values either side of every discount threshold (inclusive vs exclusive).
- Rounding mode and order of operations (tax after discount).
- Empty / null / malformed input behaviour exactly as the legacy code behaves today.
