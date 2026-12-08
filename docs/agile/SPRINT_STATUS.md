# Project: InventoryProfitGuard

- **Tech Stack:** ASP.NET Core (.NET 10 LTS), EF Core, SQL Server, xUnit (Redis & full Docker/Testcontainers deferred to Sprint 2 per YAGNI)
- **Architecture:** Clean Architecture (Modular Monolith)
- **Seniority Mode:** Junior (`Junior` | `Mid` | `Senior`)
- **Current Sprint:** Sprint 1 (Goal: Enable merchant registration, catalog setup, opening stock ledger, and automatic Profit-Guard order evaluation)
- **Current Iteration Stage:** Stage 4: Implementation & PR
- **Last Updated:** 2026-12-08

## Active Sprint Backlog

- [ ] **US-01:** Register Merchant Settings & Product Catalog (`2 pts` | `High` | `In Progress` | Branch: `feature/us-01-merchant-product-catalog`)
- [ ] **US-02:** Record Inventory Movements & Query Current Stock (`3 pts` | `High` | `Stage 3: Design Accepted`)
- [ ] **US-03:** Ingest Order & Evaluate Profit-Guard Margin (`5 pts` | `High` | `Stage 3: Design Accepted`)

## Open QA Bugs & Production Incidents

- None

## Key Architectural Decisions (ADRs)

- None yet (store numbered ADRs in `docs/agile/adrs/`)

## Active Blockers & Tech Debt Watchlist

- None

## Next Session Focus

- Implement **US-01** on `feature/us-01-merchant-product-catalog` via TDD (`Merchant` & `Product` rich domain entities + `Domain.UnitTests`, `Application` use cases, `Infrastructure` EF Core config/initial migration, `Api` endpoints + `ProblemDetails`) and submit PR #1 for `[Tech Lead]` review.
