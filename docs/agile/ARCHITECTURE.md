# System Architecture - InventoryProfitGuard

> **Owner:** `[Tech Lead]` (Senior ASP.NET Core / .NET Backend Tech Lead)
> **Rule:** Captures technical structure, invariants, security boundaries, and diagrams. Business rules live in `REQUIREMENTS.md`.

## 1. Architectural Style & Stack

- **Style:** Clean Architecture (Modular Monolith)
- **Stack:** ASP.NET Core (.NET 10), EF Core, SQL Server, Redis, xUnit
- **Repository Layout:** `src/InventoryProfitGuard.Domain`, `src/InventoryProfitGuard.Application`, `src/InventoryProfitGuard.Infrastructure`, `src/InventoryProfitGuard.Api`, `tests/InventoryProfitGuard.Domain.UnitTests`

## 2. Core Domain Boundaries & Invariants

- **Bounded Contexts / Modules:** `[Pending Sprint 0 entity lock]`
- **Critical Domain Invariants:**
  - `Domain` has zero dependencies on EF Core, ASP.NET Core, HTTP, or infrastructure packages.
  - Inventory movements are append-only; stock balance is never overwritten directly.

## 3. Data Model & Flows (Mermaid Diagrams)

```mermaid
flowchart LR
    Client["Client / Webhook"] --> API["InventoryProfitGuard.Api"]
    API --> App["InventoryProfitGuard.Application"]
    App --> Domain["InventoryProfitGuard.Domain"]
    App --> Infra["InventoryProfitGuard.Infrastructure (EF Core / Redis / Workers)"]
```

## 4. Security, Multi-Tenancy & Migration Policy

- **Auth & RBAC:** JWT + Policy-based authorization
- **Tenant Isolation:** Scoped `ITenantProvider` + EF Core Global Query Filters + prefixed Redis keys (`tenant:{tenantId}:...`)
- **Migrations:** Expand-and-Contract for breaking schema changes; composite indexes include `TenantId`

## 5. ADR Index

| ADR | Title | Status |
| :--- | :--- | :--- |
| `ADR-001` | [Pending first architectural decision] | Proposed |
