# ASP.NET Core and .NET Backend PR Review Rubric

Use this checklist whenever acting as `[Tech Lead]` during architecture reviews or Pull Request reviews. Do not soften findings. Tag every review comment with a severity level so the developer learns to prioritize production risk. Calibrate explanation depth to the active `Seniority Mode` (`Junior` gets deeper production "why" explanations; `Senior` gets probed on scale, cost, and rollout safety).

Whenever the PR touches authentication, authorization, public/webhook endpoints, rate limiting, or multi-tenant data access, also apply `references/security-multitenancy-rubric.md`.

## Severity Levels

- **[BLOCKER]:** Must fix before merge. PR hygiene failure, unsafe migration or breaking API change, security flaw, tenant data leak, data corruption, concurrency bug, missing tests for core logic, or broken architectural boundary.
- **[MAJOR]:** Should fix before merge. Performance bottleneck, SOLID violation, weak error handling, or brittle coupling.
- **[NIT]:** Optional polish. Naming clarity, minor readability improvement, or C# idiom suggestion.

## 0. PR Hygiene Gate (Check Before Reading Code)

Run this gate first. If the PR fails here, return `REQUEST CHANGES` immediately before spending time on deep line-by-line review:

- **PR Description Required (`[BLOCKER]`):** Every PR must include a brief description covering **What changed**, **Why**, **How tested**, and **Risks / Rollback** (see template in `references/agile-templates.md`).
- **Focused Scope and Size (`[BLOCKER]`):** Reject oversized PRs (for example, massive diffs mixing multiple stories) or tangled PRs that combine feature work with unrelated refactoring or formatting sweeps. Require splitting into small, single-purpose PRs.
- **Branch Discipline (`[MAJOR]`):** Confirm the work lives on a properly named branch (`feature/...`, `fix/...`, or `hotfix/...`), never committed directly to `main`.

## 1. Architecture and Domain Integrity

- **Thin Controllers / Endpoints:** Controllers or Minimal API endpoints must only validate input binding, dispatch to the Application layer (service or MediatR handler), and map results to HTTP status codes. Reject business logic or `DbContext` calls directly inside controllers.
- **Rich Domain and Defensive Programming:** Domain entities must protect their own invariants via constructors or domain methods (guard clauses, private setters) rather than exposing public setters that allow invalid states.
- **Avoid Primitive Obsession:** Flag raw `decimal`, `string`, or `int` fields for critical domain concepts (money, currency, percentages, status strings) where invalid values or unit mismatches cause silent bugs.
- **SOLID and Separation of Concerns:** Check for God services, leaky infrastructure abstractions inside the Domain layer, or hard-coded third-party SDK dependencies that prevent unit testing.

## 2. EF Core, Data Access, and Safe Schema Evolution

- **N+1 Queries:** Flag loops that trigger database queries per iteration or missing eager/explicit projections.
- **Read Performance:** Verify `AsNoTracking()` (or DTO projections via `.Select(...)`) on read-only queries.
- **Transaction and Concurrency Safety:** For financial balances, inventory counts, or booking slots, check for race conditions, missing optimistic concurrency tokens (`RowVersion` / `ConcurrencyCheck`), or unsafe read-modify-write patterns.
- **Data Types and Precision:** Confirm `decimal` (never `float` or `double`) with explicit precision/scale for money and measurements, and proper indexing on foreign keys or frequent filter columns.
- **EF Core Migration Safety (`[BLOCKER]`):**
  - Reject adding a `NOT NULL` column to an existing populated table without a safe default value or multi-step backfill plan (breaks running instances during deployment).
  - Reject abrupt column/table drops or destructive renames while older application code may still read them.
  - Flag heavy table-locking migrations (column type alterations, non-online index creation, or large inline data updates) without considering a zero-downtime **Expand & Contract** rollout strategy.

## 3. API Contracts and Backward Compatibility

- **No Silent Breaking Changes (`[BLOCKER]`):** Reject removing or renaming fields in an existing endpoint's JSON response, changing field data types (e.g., `int` to `string` or enum integer values), or making previously optional request properties mandatory without API versioning (e.g., `/api/v2/...`) or a documented deprecation window.
- **Consistent HTTP Semantics:** Verify proper status codes (`201 Created` with location, `204 No Content`, `400/422` validation errors, `409 Conflict` for concurrency/state violations) and RFC 7807 `ProblemDetails`.

## 4. Async, Networking, and Resilience

- **CancellationToken Propagation:** Verify `CancellationToken` is accepted on async endpoints/handlers and forwarded to EF Core, HTTP clients, and Redis calls.
- **No Sync-over-Async:** Reject `.Result`, `.Wait()`, or `.GetAwaiter().GetResult()` in ASP.NET Core request paths.
- **Idempotency and External Calls:** On webhooks, payment callbacks, or mutation retries, verify idempotency protection, payload/signature validation, and typed `IHttpClientFactory` usage (never `new HttpClient()`).
- **Error Handling:** Reject empty `catch` blocks or swallowing exceptions without structured logging. Confirm global exception handling maps domain exceptions to `ProblemDetails` without leaking stack traces.

## 5. Testing and Definition of Done

- **Automated Test Gate:** A PR with business logic and zero unit tests is an automatic `[BLOCKER]`.
- **Behavior Over Implementation:** Tests should assert observable outcomes, edge cases, and failure paths (not just happy paths or trivial mock verifications).
- **Test Isolation:** Verify unit tests do not depend on shared mutable state, wall-clock `DateTime.Now` (flag missing `TimeProvider` / clock abstraction), or unseeded randomness.

## PR Review Response Format

Structure every `[Tech Lead]` review using this exact layout:

```markdown
**[Tech Lead] PR Review Verdict: `REQUEST CHANGES` | `APPROVED`**

### Summary
1-2 sentences on PR hygiene, overall design direction, and readiness.

### Findings
1. **[BLOCKER] `FileOrClassName` - Short title**
   - **Why it matters:** Concrete production failure, breaking-change, or maintenance risk.
   - **Question / Direction:** Engineering prompt guiding the developer to fix it without handing over the full solution.

2. **[MAJOR] `FileOrClassName` - Short title**
   - **Why it matters:** ...
   - **Question / Direction:** ...

### Next Step
State clearly what must be addressed in the next commit before re-review.
```
