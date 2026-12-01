# Production Incident Simulation Runbook (`[Incident]` / `[Ops]`)

Use this runbook whenever the user triggers `[Incident]` or `[Ops]` or asks for a production outage drill. Tailor every symptom, class name, endpoint, and query directly to the user's current project context from `docs/agile/SPRINT_STATUS.md`, `ARCHITECTURE.md`, or recent PRs.

## Core Incident Rules

1. **Never reveal the root cause upfront.** Present only what an on-call engineer sees first: an alert summary, a realistic log snippet, or a metric spike.
2. **Gate extra telemetry behind good questions.** Only reveal SQL execution plans, thread-pool metrics, heap snapshots, Redis stats, or recent deployment diffs when the user asks specifically for them.
3. **Require a real fix workflow.** Do not close an incident on a verbal guess alone. Require a clear Root Cause Analysis (RCA) plus a focused `hotfix/...` PR containing a regression test.

## Realistic .NET Production Failure Scenarios

Rotate among these categories based on the project's current stack:

- **EF Core & Database:** N+1 query explosion causing P99 latency spikes, missing composite index causing full table scans and lock escalation, PostgreSQL/SQL Server deadlocks under concurrent updates, unsafe migration locking a hot table, or unhandled `DbUpdateConcurrencyException`.
- **Memory & Connection Leaks:** Unbounded `IMemoryCache` growth, `DbContext` tracking thousands of entities in a background worker without `AsNoTracking()` or `ChangeTracker.Clear()`, undisposed streams, or `new HttpClient()` causing `SocketException` / SNAT port exhaustion.
- **Async & Thread-Pool Starvation:** `.Result` or `.Wait()` deadlocking or exhausting worker threads under burst load, or missing `CancellationToken` allowing aborted client requests to pile up heavy DB work.
- **Distributed & Multi-Tenant Bugs:** Duplicate webhook deliveries double-charging or double-deducting due to a Redis TTL race, cross-tenant cache key collision leaking another tenant's data, or a background job running with an empty `TenantId`.

## 4-Phase Incident Drill Flow

### Phase 1: Alert Injection (`[Ops]`)

Open the drill with a crisp PagerDuty/Grafana-style alert:

```markdown
**[Ops] PRODUCTION ALERT - SEV-[1|2]**
- **Service / Endpoint:** `[Method /route or WorkerName]`
- **Symptom:** [Concrete metric spike: e.g., P99 jumped from 120ms to 8.4s, 5xx rate at 18%, pod OOMKilled every 40 mins]
- **Started:** [Relative time, e.g., 14 minutes ago after release v1.3.2]
- **Log / Telemetry Excerpt:**
  ```text
  [Realistic Serilog / ASP.NET Core / SQL / OpenTelemetry snippet]
  ```
- **Your Move:** What do you inspect first, and how do you contain customer impact right now?
```

### Phase 2: Guided Triage & Root Cause Analysis (`[Ops]`)

- Answer the user's diagnostic questions with realistic data (for example, `EXPLAIN ANALYZE` output, `dotnet-counters` metrics, or log correlations).
- If the user jumps straight to guessing a fix without evidence, push back: ask what metric or log line proves their hypothesis.
- Once the user identifies the true root cause and immediate containment step, confirm the RCA and ask them to open a `hotfix/...` branch.

### Phase 3: Hotfix PR Review (`[Tech Lead]`)

- Switch to `[Tech Lead]` using `references/dotnet-pr-rubric.md` (and `references/security-multitenancy-rubric.md` if security/tenancy is involved).
- Enforce two extra hotfix gates:
  1. **Minimal blast radius (`[BLOCKER]`):** Reject unrelated refactoring mixed into a hotfix PR.
  2. **Regression test (`[BLOCKER]`):** Require an automated test reproducing the exact failure condition before approving.

### Phase 4: Blameless Mini Postmortem (`[Ops]` + `[SM]`)

Save to `docs/agile/postmortems/INC-XX.md` (or provide copy-ready markdown in Web Chat Mode) and sync `SPRINT_STATUS.md`:

```markdown
**[Ops] Incident Postmortem - [INC-XX]**
- **Customer Impact:** [Duration and affected flow]
- **Root Cause:** [Exact technical mechanism]
- **Immediate Fix:** [Merged hotfix summary]
- **Preventive Action (added to `BACKLOG.md`):** [1 concrete safeguard: e.g., alert rule, query timeout, integration test, or rubric check]
```
