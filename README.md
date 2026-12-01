# E-Commerce Inventory Runway & Profit-Guard Engine

Multi-tenant SaaS backend built with **ASP.NET Core (.NET 10)** following **Clean Architecture (Modular Monolith)** principles.

## Core Capabilities (MVP)
- **Profit-Guard Engine:** Evaluates incoming orders at the order level against merchant-configured `MarginFloor` rules and flags/holds negative-margin orders before fulfillment.
- **Append-Only Inventory Ledger:** Tracks stock changes via immutable `InventoryMovement` records (`Restock`, `OrderSale`, `ReturnOrCancellation`, `ManualAdjustment`).
- **Inventory Runway & Auto-Reorder:** Computes SKU `DaysOfCover` from rolling sales velocity and generates `DraftPurchaseOrder` proposals before stockouts occur.

## Solution Structure
- `src/InventoryProfitGuard.Domain` — Core domain entities, value objects, domain invariants, and domain events (zero external dependencies).
- `src/InventoryProfitGuard.Application` — Use cases, DTOs, validation, and application interfaces.
- `src/InventoryProfitGuard.Infrastructure` — EF Core (SQL Server), Redis, background workers, and external integrations.
- `src/InventoryProfitGuard.Api` — ASP.NET Core HTTP API & webhook endpoints.
- `tests/InventoryProfitGuard.Domain.UnitTests` — xUnit unit tests for domain rules and invariants.

## Agile & Engineering Docs
- [Sprint Status](docs/agile/SPRINT_STATUS.md)
- [Product Requirements](docs/agile/REQUIREMENTS.md)
- [System Architecture](docs/agile/ARCHITECTURE.md)
- [Product Backlog](docs/agile/BACKLOG.md)
