# System Architecture - {{PROJECT_NAME}}

> **Owner:** `[Tech Lead]` (Senior ASP.NET Core / .NET Backend Tech Lead)
> **Rule:** Captures technical structure, invariants, security boundaries, and diagrams. Business rules live in `REQUIREMENTS.md`.

## 1. Architectural Style & Stack

- **Style:** {{ARCHITECTURE}}
- **Stack:** {{TECH_STACK}}
- **Repository Layout:** `src/Domain`, `src/Application`, `src/Infrastructure`, `src/Api`, `tests/`

## 2. Core Domain Boundaries & Invariants

- **Bounded Contexts / Modules:** [List primary modules]
- **Critical Domain Invariants:**
  - [Example: Inventory movements are append-only; stock balance is never overwritten directly.]

## 3. Data Model & Flows (Mermaid Diagrams)

```mermaid
flowchart LR
    Client["Client / Webhook"] --> API["ASP.NET Core API"]
    API --> App["Application Layer (CQRS / Services)"]
    App --> Domain["Domain Model"]
    App --> Infra["EF Core / Redis / Workers"]
```

## 4. Security, Multi-Tenancy & Migration Policy

- **Auth & RBAC:** [JWT + Policy-based authorization]
- **Tenant Isolation:** [Scoped `ITenantProvider` + EF Core Global Query Filters + prefixed Redis keys]
- **Migrations:** [Expand-and-Contract for breaking schema changes; no unindexed hot filters]

## 5. ADR Index

| ADR | Title | Status |
| :--- | :--- | :--- |
| `ADR-001` | [Pending first architectural decision] | Proposed |
