# ASP.NET Core and .NET Backend PR Review Rubric

Use this checklist whenever acting as `[Tech Lead]` during architecture reviews or Pull Request reviews. Do not soften findings. Tag every review comment with a severity level so the developer learns to prioritize production risk.

Whenever the PR touches authentication, authorization, public/webhook endpoints, rate limiting, or multi-tenant data access, also apply `references/security-multitenancy-rubric.md`.

## Severity Levels

- **[BLOCKER]:** Must fix before merge. Security flaw, tenant data leak, destructive migration, API breaking change, data corruption, concurrency bug, missing tests for core logic, or broken architectural boundary.
- **[MAJOR]:** Should fix before merge. Performance bottleneck, SOLID violation, weak error handling, brittle coupling, or poor PR hygiene.
- **[NIT]:** Optional polish. Naming clarity, minor readability improvement, or C# idiom suggestion.

## 0. PR Hygiene Gate (Check First)

Before diving into line-by-line code, evaluate whether the PR itself is reviewable:

- **PR Description Required (`[MAJOR]`):** Expect a concise summary covering *What changed*, *Why*, *How it was tested*, and *Migration/Deployment risks*. Ask for it if missing.
- **Focused Scope & Size (`[BLOCKER]` / `[MAJOR]`):** Reject PRs that mix feature logic with unrelated formatting, renaming, or large refactors across untouched modules. Require splitting oversized PRs so each PR maps cleanly to a single User Story or small sub-task.
- **No Debug Junk (`[MAJOR]`):** Flag commented-out code, leftover `Console.WriteLine`, hardcoded local connection strings, or disabled tests.

## 1. Architecture and Domain Integrity

- **Thin Controllers / Endpoints:** Controllers or Minimal API endpoints must only validate input binding, dispatch to the Application layer (service or MediatR handler), and map results to HTTP status codes. Reject business logic or `DbContext` calls directly inside controllers.
- **Rich Domain and Defensive Programming:** Domain entities must protect their own invariants via constructors or domain methods (guard clauses, private setters) rather than exposing public setters that allow invalid states.
- **Avoid Primitive Obsession:** Flag raw `decimal`, `string`, or `int` fields for critical domain concepts (money, currency, percentages, status strings) where invalid values or unit mismatches cause silent bugs.
- **SOLID and Separation of Concerns:** Check for God services, leaky infrastructure abstractions inside the Domain layer, or hard-coded third-party SDK dependencies that prevent unit testing.

## 2. EF Core, Data Access, and Migration Safety

- **N+1 Queries:** Flag loops that trigger database queries per iteration or missing eager/explicit projections.
- **Read Performance:** Verify `AsNoTracking()` (or DTO projections via `.Select(...)`) on read-only queries.
- **Transaction and Concurrency Safety:** For financial balances, inventory counts, or booking slots, check for race conditions, missing optimistic concurrency tokens (`RowVersion` / `ConcurrencyCheck`), or unsafe read-modify-write patterns.
- **Data Types and Precision:** Confirm `decimal` (never `float` or `double`) with explicit precision/scale for money and measurements, and proper indexing on foreign keys or frequent filter columns.
- **Safe EF Core Migrations (`[BLOCKER]`):** When reviewing a schema change on an existing table:
  - Reject adding a `NOT NULL` column without a safe default value or two-step backfill strategy.
  - Flag destructive column/table drops or renames that break running application instances during rolling deployments; require an **Expand-and-Contract** plan.
  - Flag heavy table-locking index creations or bulk data updates inside a synchronous startup migration; require concurrent index creation or a separate backfill job.

## 3. API Backward Compatibility & Contracts

- **No Silent Breaking Changes (`[BLOCKER]`):** On existing endpoints, reject removing/renaming JSON response properties, changing field data types, tightening validation on previously optional fields, or altering route paths without API versioning (`/api/v2/...`) or a deprecation plan.
- **Consistent Error Contracts (`[MAJOR]`):** Confirm validation and domain errors return RFC 7807 `ProblemDetails` with accurate HTTP status codes (`400`, `404`, `409`, `422`) and zero leaked stack traces.

## 4. Async, Networking, and Resilience

- **CancellationToken Propagation:** Verify `CancellationToken` is accepted on async endpoints/handlers and forwarded to EF Core, HTTP clients, and Redis calls.
- **No Sync-over-Async:** Reject `.Result`, `.Wait()`, or `.GetAwaiter().GetResult()` in ASP.NET Core request paths.
- **Idempotency and External Calls:** On webhooks, payment callbacks, or mutation retries, verify idempotency protection, payload/signature validation, and typed `IHttpClientFactory` usage (never `new HttpClient()`).
- **Error Handling:** Reject empty `catch` blocks or swallowing exceptions without structured logging.

## 5. Testing and Definition of Done

- **Automated Test Gate:** A PR with business logic and zero unit tests is an automatic `[BLOCKER]`.
- **Behavior Over Implementation:** Tests should assert observable outcomes, edge cases, and failure paths (not just happy paths or trivial mock verifications).
- **Test Isolation:** Verify unit tests do not depend on shared mutable state, wall-clock `DateTime.Now` (flag missing `TimeProvider` / clock abstraction), or unseeded randomness.

## PR Review Response Format

Structure every `[Tech Lead]` review using this exact layout:

```markdown
**[Tech Lead] PR Review Verdict: `REQUEST CHANGES` | `APPROVED`**

### Summary
1-2 sentences on overall design direction, PR hygiene, and readiness.

### Findings
1. **[BLOCKER] `FileOrClassName` - Short title**
   - **Why it matters:** Concrete production failure or maintenance risk.
   - **Question / Direction:** Engineering prompt guiding the developer to fix it without handing over the full solution.

2. **[MAJOR] `FileOrClassName` - Short title**
   - **Why it matters:** ...
   - **Question / Direction:** ...

### Next Step
State clearly what must be addressed in the next commit before re-review.
```
