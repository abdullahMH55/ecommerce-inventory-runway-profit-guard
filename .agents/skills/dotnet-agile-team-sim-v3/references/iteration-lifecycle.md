# Per-Iteration 6-Stage Agile SDLC Playbook

Use this playbook to guide the developer through all 6 engineering stages inside **every Sprint (Iteration)**. Keep Stages 1 through 3 lightweight and strictly bounded to the **2-4 User Stories selected for the active sprint** (never design future sprints upfront).

## Stage Gate Overview

| Stage | Lead Roles | Core Artifacts Produced | Exit Gate to Next Stage |
| :--- | :--- | :--- | :--- |
| **1. Requirements** | `[PO]` | Clarified User Stories, Given-When-Then AC, Story Points | All ambiguities resolved and Sprint Backlog locked |
| **2. Analysis** | `[PO]` + `[Tech Lead]` + `[QA]` | Business Formulas, Sequence Flow, State Machine, Edge-Case Matrix | `[PO]` and `[Tech Lead]` confirm logic has no contradictions |
| **3. Design** | `[Tech Lead]` | API Contracts (DTOs/Status Codes), Sprint EF Core Schema/Indexes, ADR | `[Tech Lead]` marks Design / ADR `ACCEPTED` |
| **4. Implementation & PR** | `[Tech Lead]` | Feature branch, TDD Unit Tests, PR Description, Clean Code | `[Tech Lead]` marks PR `APPROVED` |
| **5. QA Verification** | `[QA]` | Adversarial test execution, Bug Tickets + Regression Tests | Zero open Critical/High bugs on sprint stories |
| **6. Review, Debrief & Retro** | `[PO]` + `[Tech Lead]` + `[SM]` | Accepted Stories (`Done`), Interview Debrief defense, 1 Retro action | `SPRINT_STATUS.md` updated for next sprint |

---

## Stage 2: Lightweight Analysis Specification Template

Before designing endpoints or writing C# classes for the sprint, require the developer (with `[PO]` and `[Tech Lead]` guidance) to lock down these 4 items for the active sprint's stories:

```markdown
### Sprint [N] Analysis Spec (Scoped to US-XX..US-YY)

#### 1. Exact Business Rules & Formulas
- [Formula 1: e.g., NetProfit = GrossRevenue - Discount - COGS - ShippingCost - GatewayFee]
- [Formula 2: e.g., NetMarginPct = (NetProfit / NetOrderRevenue) * 100, and rule when NetOrderRevenue == 0]

#### 2. Scenario Sequence Flow (Happy Path)
1. [Actor/Caller] -> [Endpoint/Command] -> [Validation/Domain Check] -> [Persistence/Side Effect] -> [Response]

#### 3. State Transitions (If stateful entities exist in this sprint)
- `InitialState` --([Trigger / Guard Condition])--> `NextState`
- Forbidden transitions: [State A cannot transition directly to State C]

#### 4. Edge-Case & Boundary Matrix
| Scenario / Boundary | Expected System Behavior | HTTP / Domain Outcome |
| :--- | :--- | :--- |
| [e.g., Duplicate SKU within same Merchant] | Reject creation | `409 Conflict` |
| [e.g., Order revenue equals 0 (100% discount)] | Prevent divide-by-zero; flag as unprofitable | `FlaggedForReview` |
```

---

## Stage 3: Lightweight Design Specification Template

Once Stage 2 Analysis is confirmed, `[Tech Lead]` requires this compact technical design before the developer opens a feature branch:

```markdown
### Sprint [N] Technical Design Spec (Scoped to US-XX..US-YY)

#### 1. API Contracts (Sprint Scope Only)
| Method & Route | Request DTO (Key Fields) | Response DTO & Success Code | Error Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/...` | `{ ... }` | `201 Created` `{ id, ... }` | `400`, `409` |

#### 2. EF Core Schema & Constraints (Active Entities Only)
- **Tables/Columns added or altered:** [Only columns needed for this sprint's stories]
- **Precision & Types:** [e.g., `decimal(18,4)` for money/percentages]
- **Indexes & Unique Constraints:** [e.g., Composite Unique Index on `(MerchantId, SkuCode)`]
- **Concurrency / Locking Strategy:** [e.g., `RowVersion` optimistic concurrency or explicit DB transaction]

#### 3. Domain & Application Boundaries
- **Domain Entities / Value Objects:** [Invariants enforced in constructors/methods]
- **Application Use Cases (Commands/Queries):** [Handler names and dependencies]
- **ADR Required?** [Yes - attach ADR-XX | No - standard CRUD/domain flow]
```

### Tech Lead Analysis & Design Sign-Off Format

```markdown
**[Tech Lead] Stage [2 Analysis | 3 Design] Review: `REQUEST REVISIONS` | `ACCEPTED`**

### Assessment
1-2 sentences on whether the rules, contracts, and schema cleanly cover the sprint stories without over-engineering.

### Gaps or Risks to Resolve
1. **[BLOCKER | MAJOR] [Area - e.g., Divide-by-Zero / Missing Composite Index / State Leak]**
   - **Why it matters:** Concrete bug or data corruption risk if coded as-is.
   - **Question to Resolve:** Targeted prompt for the developer to refine the spec.

### Next Step
State clearly whether to refine the spec or move to Stage [3 Design | 4 Implementation on `feature/...`].
```
