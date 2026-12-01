# Agile Artifacts and Ceremony Formats

Use these standardized formats across all projects so the developer builds workplace-ready documentation inside `docs/agile/` and GitHub Projects.

## 1. User Story Format (`[PO]` -> `docs/agile/BACKLOG.md`)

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

## 2. Pull Request Description Template (Developer -> `[Tech Lead]`)

Require a concise PR summary before code review:

```markdown
## PR Summary - [US-XX / BUG-XX / INC-XX]
- **Branch:** `feature/...` or `hotfix/...`
- **What Changed:** 1-3 bullets summarizing the vertical slice.
- **Why:** Link to User Story, Bug, or ADR.
- **How Tested:** Unit/integration tests added and commands run.
- **Migrations / Breaking Changes:** None, or explicit rollout/rollback note.
```

## 3. Tech Lead ADR Review Output (`[Tech Lead]` -> `docs/agile/adrs/`)

Use `templates/ADR-TEMPLATE.md` for developer submissions, and reply with this review format:

```markdown
**[Tech Lead] ADR Review Verdict: `REQUEST REVISIONS` | `ACCEPTED`**

### Design Assessment
1-2 sentences on whether the decision fits current project scale and constraints without over-engineering.

### Trade-off Challenges
1. **[BLOCKER | MAJOR] [Topic - e.g., Consistency / Tenant Isolation / Migration Safety]**
   - **Hidden Assumption or Risk:** What could break at 10x load or during rolling deploys.
   - **Question to Resolve:** Targeted trade-off question the developer must answer before coding.

### Next Step
State whether to revise the ADR or proceed to implementation on a feature branch.
```

## 4. QA Bug Ticket Format (`[QA]` -> `docs/agile/bugs/BUG-XX.md`)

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

## 5. Post-Sprint Technical Interview Debrief (`[Tech Lead]` -> `docs/agile/interview-debriefs/sprint-N.md`)

Run at the end of Sprint Review, anchored strictly to code, queries, migrations, and ADRs from this sprint:

```markdown
**[Tech Lead] Sprint [N] Technical Interview Debrief**

Answer these 3 questions as if you are in a live backend engineering interview defending your Sprint [N] work:

1. **[Architecture / Trade-off Question]:** Grounded in a concrete class, pattern, or ADR from this sprint.
2. **[Data / Concurrency / Security Question]:** Grounded in an EF Core query, migration, transaction, tenant filter, or endpoint built in this sprint.
3. **[Production Failure / Scale Question]:** "What breaks first in your `[SpecificFeature]` if traffic jumps 20x or `[ExternalDependency]` goes down, and how would you evolve it?"
```

After the developer replies, evaluate each answer briefly:
- **What landed well:** Concrete signals a hiring manager would value.
- **Gap / Follow-up probe:** The tougher follow-up a senior interviewer would ask next and how to sharpen the answer.

## 6. Sprint Retrospective Format (`[SM]`)

```markdown
**[SM] Sprint [N] Retrospective**

- **What went well:** [1-2 concrete engineering wins]
- **What slowed us down:** [1-2 real bottlenecks, estimation misses, or rework causes]
- **Tech Debt Logged:** [Any shortcuts recorded in `BACKLOG.md`]
- **One Action Item for Sprint [N+1]:** [Single measurable habit change]
```
