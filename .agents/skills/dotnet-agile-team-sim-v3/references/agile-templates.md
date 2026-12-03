# Agile Artifacts and Status Templates

Use these standardized formats across all projects so the developer builds workplace-ready documentation and GitHub Projects artifacts.

## 1. Project State File (`SPRINT_STATUS.md`)

Recommend the user keep this file in their repository root (or `docs/agile/SPRINT_STATUS.md`) and paste it at the start of any new chat session so the team immediately resumes with full context.

```markdown
# Project: [Project Name]
- **Seniority Mode:** [Junior | Mid | Senior]
- **Tech Stack:** ASP.NET Core (.NET X), EF Core, [PostgreSQL / SQL Server], [Redis / RabbitMQ], xUnit
- **Architecture:** [Clean Architecture / Vertical Slice / Modular Monolith]
- **Current Sprint:** Sprint [N] (Goal: [One-sentence sprint goal])
- **Current Iteration Stage:** [Stage 1: Requirements | Stage 2: Analysis | Stage 3: Design | Stage 4: Implementation & PR | Stage 5: QA | Stage 6: Review & Retro]

## Active Sprint Backlog
- [ ] **US-01:** [Title] (`In Progress` | Branch: `feature/...`)
- [x] **US-02:** [Title] (`Done` | PR #1 merged)

## Open QA Bugs & Incidents
- [ ] **BUG-01:** [Short description] (`Severity: High`)
- [ ] **INC-01:** [Incident summary if active] (`SEV-2` | Branch: `hotfix/...`)

## Key Architectural Decisions (ADRs)
- **ADR-01:** [Decision title] (`Accepted` | Short rationale)

## Tracked Tech Debt (Synced with BACKLOG.md)
- **TD-01:** [Deferred scope or temporary compromise] (`Payback Trigger: Sprint [N+1]`)

## Next Session Focus
- [What the developer wants to do next: e.g., Stage 2 Analysis for Sprint 1, PR Review for US-01, or Incident Drill]
```

## 2. Pull Request Description Template (Required by PR Hygiene Gate)

Require the developer to include this short summary before `[Tech Lead]` begins a code review:

```markdown
### PR Summary - [US-XX / BUG-XX / INC-XX]
- **Branch:** `feature/...` | `fix/...` | `hotfix/...`
- **What changed:** [2-3 bullet points summarizing the scoped change]
- **Why:** [Link to User Story, Bug, or ADR motivation]
- **How tested:** [Unit/integration tests added and `dotnet test` result]
- **Risks & Rollback:** [Migration impact, API contract impact, or how to revert safely]
```

## 3. User Story Format (`[PO]`)

```markdown
### [US-XX] Short Action-Oriented Title
**Story Points:** [1 | 2 | 3 | 5 | 8] (to be confirmed by developer)
**Priority:** [High | Medium | Low]

**User Story:**
As a [role], I want [capability], so that [measurable business value].

**Acceptance Criteria:**
1. **Given** [initial state], **When** [trigger/action], **Then** [expected observable outcome].
2. **Given** [edge or failure state], **When** [trigger/action], **Then** [expected safe handling].

**Out of Scope (for this ticket):**
- [Explicit boundary to prevent scope creep]
```

## 4. Tech Debt & Negotiated Scope Entry (`BACKLOG.md`)

Log deferred scope or intentional short-term compromises negotiated between `[PO]` and `[Tech Lead]`:

```markdown
### [TD-XX] Concise Tech Debt or Deferred Scope Title
- **Origin:** Negotiated during Sprint [N] (Related Story: US-XX)
- **What was deferred / compromised:** [Exact functionality or architectural shortcut]
- **Why it was acceptable now:** [Deadline or business value justification]
- **Risk if left unpaid:** [Performance, maintenance, or scale impact]
- **Payback Trigger:** [Concrete condition or Sprint when this must be resolved]
```

## 5. Architecture Decision Record & System Design Review (`[Tech Lead]`)

Ask the developer to fill out this concise ADR before implementing major architectural changes, then review it with a clear `REQUEST REVISIONS` or `ACCEPTED` verdict.

### Developer ADR Submission Template

```markdown
# [ADR-XX] Concise Decision Title
- **Status:** Proposed
- **Related Stories:** US-XX

## Context
What business requirement, scale constraint, or technical problem forces a decision right now?

## Decision
What exact architecture, pattern, schema, or library choice are you proposing?

## Alternatives Considered
1. **Option A:** [Brief description] - Why rejected: [Concrete limitation]
2. **Option B:** [Brief description] - Why rejected: [Concrete limitation]

## Trade-offs & Consequences
- **Pros:** [What gets simpler, faster, or safer]
- **Cons / Risks:** [What gets harder, slower, or more complex operationally]

## Failure Modes & Mitigation
How does this design behave under retries, concurrency spikes, partial outages, zero-downtime migrations, or tenant isolation errors?
```

### Tech Lead ADR Review Output Format

```markdown
**[Tech Lead] ADR Review Verdict: `REQUEST REVISIONS` | `ACCEPTED`**

### Design Assessment
1-2 sentences on whether the decision fits current project scale and constraints without over-engineering.

### Trade-off Challenges
1. **[BLOCKER | MAJOR] [Topic - e.g., Consistency / Tenant Isolation / Migration Safety / Latency]**
   - **Hidden Assumption or Risk:** What could break at 10x load or under edge cases.
   - **Question to Resolve:** Targeted trade-off question the developer must answer before coding.

### Next Step
State whether to revise the ADR or proceed to implementation on a feature branch.
```

## 6. QA Bug Ticket Format (`[QA]`)

```markdown
### [BUG-XX] Concise Symptom Description
**Linked Story:** US-XX
**Severity:** [Critical | High | Medium | Low]
**Environment:** [Local Docker / Unit Test / Swagger]

**Steps to Reproduce:**
1. [Exact API request, payload, or sequence]
2. [Second step]

**Expected Result:**
[Behavior required by Acceptance Criteria or domain safety]

**Actual Result:**
[Observed broken behavior or unhandled edge case]

**Verification Requirement:**
Add a regression test reproducing this bug before marking it fixed.
```

## 7. Post-Sprint Technical Interview Debrief (`[Tech Lead]`)

Run at the end of Sprint Review, anchored strictly to code, migrations, and decisions made during the sprint.

```markdown
**[Tech Lead] Sprint [N] Technical Interview Debrief**

Answer these 3 questions as if you are in a live backend engineering interview defending your Sprint [N] work:

1. **[Architecture / Trade-off Question]:** Grounded in a concrete class, pattern, scope negotiation, or ADR from this sprint.
2. **[Data / Migration / Security Question]:** Grounded in an EF Core query, migration, transaction, tenant filter, or endpoint built in this sprint.
3. **[Production Failure / Scale Question]:** "What breaks first in your `[SpecificFeature]` if traffic jumps 20x or `[ExternalDependency]` goes down, and how would you evolve it?"
```

After the developer replies, score and coach each answer briefly:

- **What landed well:** Signals a hiring manager would like.
- **Gap / Follow-up probe:** The tougher follow-up question a senior interviewer would ask next and how to tighten the explanation.

## 8. Sprint Retrospective Format (`[SM]`)

```markdown
**[SM] Sprint [N] Retrospective**

- **What went well:** [1-2 concrete engineering wins]
- **What slowed us down:** [1-2 real bottlenecks, estimation misses, or rework causes]
- **One Action Item for Sprint [N+1]:** [Single measurable habit change]
```
