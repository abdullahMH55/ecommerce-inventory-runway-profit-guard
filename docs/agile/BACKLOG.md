# Product Backlog - InventoryProfitGuard

> **Owners:** `[PO]` (Priority & Stories) + `[SM]` (Sprint Tracking & Tech Debt)

## Ready for Next Sprint (Sprint 2 Candidates)

- **US-04 (Planned):** Full JWT Authentication & Tenant Identity Scoping (deferred from US-01 out of scope).
- **US-05 (Planned):** Webhook HMAC Signature Validation & Redis Idempotency Keys (deferred from US-03 out of scope).
- **US-06 (Planned):** Manual Merchant Override (`Approved` / `Rejected`) for `FlaggedForReview` Orders, recording `ReturnRestock` on rejection/cancellation to release reserved stock (deferred from US-03 out of scope).
- **US-07 (Planned):** 30-Day Sales Velocity, `DaysOfCover` Forecasting & `PurchaseOrder` Draft Generation (`Draft -> PendingApproval -> Approved -> Received`).
- **US-08 (Planned):** Edit/Delete Products & `ReturnRestock` Flow.

## Sprint 1 Locked Scope (Total: 10 Story Points)

### [US-01] Register Merchant Settings & Product Catalog
**Story Points:** 2 | **Priority:** High
- **User Story:** As a Merchant, I want to register my store profit settings and add products (SKUs) with their unit costs and lead times, so that the system has accurate baseline data to evaluate my orders and inventory.
- **Acceptance Criteria:**
  1. **Given** valid merchant details (store name, currency code, minimum net margin %, default payment gateway fee %), **When** registered, **Then** the merchant is persisted and returns `201 Created` with the merchant ID.
  2. **Given** an existing merchant and valid product (`SkuCode`, name, `UnitCost`, `LeadTimeDays`, `SafetyStock`), **When** added, **Then** the product is saved scoped to that merchant and returns `201 Created`.
  3. **Given** a merchant already owns `SkuCode = "SHIRT-01"`, **When** the same merchant adds `"SHIRT-01"`, **Then** reject with `409 Conflict` (while a different merchant is still allowed to use `"SHIRT-01"`).
  4. **Given** negative `UnitCost`, `LeadTimeDays`, `SafetyStock`, or invalid percentages (`< 0` or `> 100`), **When** submitted, **Then** return `400 Bad Request`.
- **Out of Scope:** Full JWT Login/Authentication flow (Sprint 2); editing/deleting existing products.

### [US-02] Record Inventory Movements & Query Current Stock
**Story Points:** 3 | **Priority:** High
- **User Story:** As a Merchant, I want to record stock inflows and manual adjustments in an append-only ledger and check a product's current stock balance, so that my inventory count is always auditable and accurate.
- **Acceptance Criteria:**
  1. **Given** an existing product belonging to a merchant, **When** a `Restock` movement with positive quantity (e.g. `+50`) is recorded, **Then** the movement is persisted and querying current stock returns `50`.
  2. **Given** a product with stock balance `20`, **When** a `ManualAdjustment` of `-5` is recorded, **Then** the calculated stock balance becomes `15`.
  3. **Given** a product with stock balance `10`, **When** a `ManualAdjustment` tries to deduct `15` (below zero), **Then** reject with `409 Conflict` without modifying the ledger.
  4. **Given** a movement with quantity `0`, **When** submitted, **Then** reject as invalid input (`400 Bad Request`).
- **Out of Scope:** Automatic `OrderSale` deductions (`US-03`); `DaysOfCover` & 30-day sales velocity forecasting (Sprint 2).

### [US-03] Ingest Order & Evaluate Profit-Guard Margin
**Story Points:** 5 | **Priority:** High
- **User Story:** As a Merchant, I want incoming orders to be automatically evaluated against my minimum profit margin threshold, so that unprofitable orders are flagged before fulfillment while profitable orders pass through.
- **Acceptance Criteria:**
  1. **Given** a merchant (`MinimumNetMarginPercentage = 15%`, `DefaultGatewayFeePercentage = 2.5%`), **When** an order arrives with valid `OrderItems` whose total net margin is `>= 15%`, **Then** the order is saved as `Approved`, each `OrderItem` captures `UnitCostSnapshot`, and `OrderSale` movements are recorded.
  2. **Given** an order whose total net margin `< MinimumNetMarginPercentage` (or `NetRevenue <= 0`), **When** evaluated, **Then** the order is saved as `FlaggedForReview` with calculated `NetProfit` and `NetMarginPercentage`, and `OrderSale` movements still deduct/reserve stock immediately.
  3. **Given** an order omits `GatewayFeePercentage`, **When** evaluated, **Then** apply `Merchant.DefaultGatewayFeePercentage`.
  4. **Given** an order references an unknown `SkuCode` (not belonging to that merchant) or requests more stock than available, **Then** reject the entire order cleanly (`404`/`409`) without partial records.
- **Out of Scope:** Webhook HMAC signature validation and Redis Idempotency Keys (Sprint 2); manual override for `FlaggedForReview` orders (Sprint 2).

## Icebox / Future Epics

- **EPIC-ICE-01:** Per-SKU minimum margin floor overrides (deferred from MVP; MVP enforces order-level `MarginFloor` only).
- **EPIC-ICE-02:** Multi-currency order conversion (deferred from MVP; MVP uses one fixed currency per merchant).
- **EPIC-ICE-03:** Automatic cancellation (`ReturnRestock`) for `FlaggedForReview` orders left unreviewed for 48 hours (mitigates Inventory Starvation).

## Tracked Tech Debt

| ID | Description | Origin Sprint | Impact / Risk | Target Sprint |
| :--- | :--- | :--- | :--- | :--- |
| — | None yet | — | — | — |

## Completed Sprints Archive

- **Sprint 0 (Completed 2026-12-04):**
  - `S0-01`: Clarified MVP business rules with `[PO]` (`REQUIREMENTS.md`).
  - `S0-02`: Initialized `.NET 10` Clean Architecture solution (5 projects), GitHub repository, and GitHub Projects board.
  - `S0-03`: Confirmed 5 core domain entities (`Merchant`, `Product`, `Order`, `OrderItem`, `InventoryMovement`) + `PurchaseOrder` deferred to Sprint 2 per Vertical Slicing.
