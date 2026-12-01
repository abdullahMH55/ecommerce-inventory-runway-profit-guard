# Product Requirements - {{PROJECT_NAME}}

> **Owner:** `[PO]` (Product Owner)
> **Rule:** This file is the single source of truth for business logic, domain terminology, and clarified edge cases. `[Tech Lead]` reads this as read-only and never changes business scope without `[PO]` sign-off.

## 1. Business Vision & Problem Statement

- **Target Users:** [Who pays for or uses this system?]
- **Core Pain Point:** [What concrete operational or financial problem does it solve?]
- **Success Metrics:** [Measurable business outcome]

## 2. Domain Glossary

| Term | Business Meaning |
| :--- | :--- |
| `[Term 1]` | [Exact business definition] |

## 3. Core Business Rules

- **BR-01:** [Example: Orders below the merchant's configured margin floor must be held for manual review before fulfillment.]

## 4. Non-Functional Requirements (NFRs)

- **Security & Multi-Tenancy:** [Tenant isolation, auth model, compliance needs]
- **Reliability & Consistency:** [Idempotency, zero double-booking / zero double-deduction]
- **Performance & Scale:** [Expected latency, throughput, background job windows]

## 5. Clarified Edge Cases Log

| Date | Story | Question Asked by Developer | `[PO]` Decision |
| :--- | :--- | :--- | :--- |
| {{DATE}} | S0 | [Pending kickoff] | [Pending kickoff] |
