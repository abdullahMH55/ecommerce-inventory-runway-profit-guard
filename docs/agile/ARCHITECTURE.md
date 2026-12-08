# System Architecture - InventoryProfitGuard

> **Owner:** `[Tech Lead]` (Senior ASP.NET Core / .NET Backend Tech Lead)
> **Rule:** Captures technical structure, invariants, security boundaries, and diagrams. Business rules live in `REQUIREMENTS.md`.

## 1. Architectural Style & Stack

- **Style:** Clean Architecture (Modular Monolith)
- **Stack:** ASP.NET Core (.NET 10 LTS), EF Core, SQL Server (Local/LocalDB or Docker in Sprint 1; Docker + Testcontainers in Sprint 2), xUnit (mandatory Day 1); Redis deferred to Sprint 2 per YAGNI (for webhook idempotency & rate limiting)
- **Repository Layout:** `src/InventoryProfitGuard.Domain`, `src/InventoryProfitGuard.Application`, `src/InventoryProfitGuard.Infrastructure`, `src/InventoryProfitGuard.Api`, `tests/InventoryProfitGuard.Domain.UnitTests`

## 2. Core Domain Boundaries & Invariants

- **Confirmed Core Entities (S0-03) & Sprint 1 Vertical Slicing:**
  - **Active in Sprint 1:** `Merchant` (tenant root & profit settings), `Product` (SKU, `UnitCost`, `LeadTimeDays`, `SafetyStock`), `Order` & `OrderItem` (captures `UnitCostSnapshot` at order time), `InventoryMovement` (append-only ledger).
  - **Deferred to Sprint 2 (Vertical Slicing):** `PurchaseOrder` (`Draft` → `PendingApproval` → `Approved` → `Received`), JWT authentication, HMAC webhook verification, and Redis idempotency keys.
- **Critical Domain Invariants:**
  - `Domain` has zero dependencies on EF Core, ASP.NET Core, HTTP, or infrastructure packages.
  - All tenant-owned entities (`Product`, `Order`, `InventoryMovement`, and later `PurchaseOrder`) carry `MerchantId` for strict multi-tenant isolation; `SkuCode` is unique per `(MerchantId, SkuCode)`.
  - `OrderItem` stores an immutable `UnitCostSnapshot` copied from `Product.UnitCost` when the order is ingested so later product cost updates never mutate historical order margins.
  - Inventory movements are append-only (`Restock`, `OrderSale`, `ReturnRestock`, `ManualAdjustment`); current stock is `SUM(QuantityDelta)` and is never overwritten directly or allowed to drop below zero (`409 Conflict` / `400 Bad Request`).
  - Order ingestion (`POST /api/merchants/{merchantId:guid}/orders` in Sprint 1 MVP; JWT `ITenantProvider` in Sprint 2) persists `Order`, `OrderItems`, and `OrderSale` movements atomically within a single explicit database transaction.
- **Sprint 1 Accepted Technical Design Decisions (Stage 3):**
  - **SQL Server Precision & Nullability:** All money and percentage columns use `decimal(18,4)`; `Order.NetMarginPercentage` is nullable (`decimal(18,4)?`) and stored as `null` when `NetRevenue <= 0` to prevent divide-by-zero; enums (`OrderStatus`, `InventoryMovementType`) are stored as `string(32)`.
  - **Concurrency & Change Tracking:** `Product` uses `byte[] RowVersion` (`IsRowVersion()`) combined with an integer `StockVersion` counter (`StockVersion++` on every movement/sale inside an explicit DB transaction, querying `Product` before or alongside `SUM(QuantityDelta)`). Using `StockVersion++` instead of a timestamp ensures EF Core Change Tracker always sends `UPDATE Products ... WHERE RowVersion = @orig` even on same-millisecond requests or frozen `FakeTimeProvider` tests.
  - **Input Normalization, Time & Errors:** `SkuCode` is normalized (`Trim().ToUpperInvariant()`); deterministic timestamps use `TimeProvider`; all validation/conflict errors return RFC 7807 `ProblemDetails` (`400`, `404`, `409`); foreign keys use `DeleteBehavior.Restrict` to avoid SQL Server multiple cascade paths.

## 3. Data Model & Flows (Mermaid Diagrams)

- **Sprint-Evolving Schema & UML:** See [SCHEMA.md](./SCHEMA.md) (updated per sprint at Stage 3).

```mermaid
flowchart LR
    Client["Client / Webhook"] --> API["InventoryProfitGuard.Api"]
    API --> App["InventoryProfitGuard.Application"]
    App --> Domain["InventoryProfitGuard.Domain"]
    App --> Infra["InventoryProfitGuard.Infrastructure (EF Core / Workers / Redis in S2)"]
```

## 4. Security, Multi-Tenancy & Migration Policy

- **Auth & RBAC:** JWT + Policy-based authorization *(deferred to Sprint 2 `US-04`; Sprint 1 routes scope by `{merchantId:guid}`)*
- **Tenant Isolation:** Scoped `ITenantProvider` + EF Core Global Query Filters + prefixed Redis keys (`tenant:{tenantId}:...`)
- **Migrations:** Expand-and-Contract for breaking schema changes; composite indexes include `TenantId`

## 5. ADR Index

| ADR | Title | Status |
| :--- | :--- | :--- |
| `ADR-001` | [Pending first architectural decision] | Proposed |
