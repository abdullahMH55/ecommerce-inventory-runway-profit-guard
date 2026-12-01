# Product Requirements - InventoryProfitGuard

> **Owner:** `[PO]` (Product Owner)
> **Rule:** This file is the single source of truth for business logic, domain terminology, and clarified edge cases. `[Tech Lead]` reads this as read-only and never changes business scope without `[PO]` sign-off.

## 1. Business Vision & Problem Statement

- **Target Users:** E-Commerce merchants (Shopify / WooCommerce stores) operating across multiple tenants on a B2B SaaS platform.
- **Core Pain Point:**
  1. **Negative Margin Orders:** Merchants unknowingly lose money on orders when discounts, shipping costs, payment gateway fees, and COGS exceed revenue.
  2. **Unexpected Stockouts:** Merchants lack visibility into SKU runway (`Days of Cover`) and reorder from suppliers too late.
- **Success Metrics:** Prevent fulfillment of below-margin orders automatically and generate timely Draft Purchase Orders before SKU stockouts occur.

## 2. Domain Glossary

| Term | Business Meaning |
| :--- | :--- |
| `SKU` | Unique Stock Keeping Unit sold by a merchant, carrying a Unit Cost (COGS), supplier lead time, and safety stock threshold. |
| `COGS` | Cost of Goods Sold per unit at the time of sale (historical orders preserve the unit cost recorded when sold). |
| `InventoryMovement` | Immutable append-only stock ledger entry (`Restock`, `OrderSale`, `ReturnOrCancellation`, `ManualAdjustment`). Stock is never overwritten directly. |
| `MarginFloor` | Merchant-configured minimum acceptable net profit threshold (with optional per-SKU override). |
| `DaysOfCover` | Estimated remaining days of stock based on current inventory and rolling sales velocity. |
| `DraftPurchaseOrder` | System-generated reorder proposal (`PendingApproval`) created when `DaysOfCover` drops below supplier lead time + safety stock. |

## 3. Core Business Rules

- **BR-01 (Order-Level Profit-Guard):** Margin evaluation runs on the **entire order** (`OrderRevenue - (Sum(LineItem COGS) + ShippingCost + GatewayFee + Discounts)`), not per individual line item. Low-margin loss-leader items pass if the overall order meets the merchant's `MarginFloor`; otherwise, the order is `Flagged / Held`.
- **BR-02 (Immutable Cost Snapshot):** Merchants configure and can update SKU unit cost (`COGS`), while completed/historical orders retain the unit cost from the time of purchase.
- **BR-03 (Append-Only Inventory Ledger):** All stock changes are recorded as categorized `InventoryMovement` entries (`Restock`, `OrderSale`, `ReturnOrCancellation`, `ManualAdjustment`) rather than mutating a static quantity field.
- **BR-04 (Runway & Reorder Trigger):** When a SKU's `DaysOfCover` drops below `SupplierLeadTime + SafetyStockDays`, the system creates a `DraftPurchaseOrder` for merchant approval.

## 4. Non-Functional Requirements (NFRs)

- **Security & Multi-Tenancy:** Strict tenant isolation per merchant; authenticated APIs and HMAC-verified incoming store webhooks.
- **Reliability & Consistency:** Idempotent webhook processing (duplicate retries must never double-deduct stock) and concurrency-safe stock updates.
- **Performance & Scale:** Synchronous margin check on incoming orders; background forecasting job for 30-day rolling velocity.

## 5. Clarified Edge Cases Log

| Date | Story | Question Asked by Developer | `[PO]` Decision |
| :--- | :--- | :--- | :--- |
| 2026-12-01 | S0 | What product and order costs are tracked, and who sets them? | Merchant inputs SKU Unit Cost (COGS); historical orders keep the cost at time of sale. Order-level costs include Shipping Cost, Payment Gateway Fee, and Discounts. |
| 2026-12-01 | S0 | What types of inventory movements should be recorded? | Append-only categorized movements: `Restock / Purchase Receipt`, `OrderSale`, `Return / Cancellation`, and `ManualAdjustment`. |
| 2026-12-01 | S0 | Is minimum profit floor enforced per product or per order? | Evaluated at the **order level** overall (merchants set a store-wide default floor with optional SKU override, but loss-leader items pass if total order margin passes). |
| 2026-12-01 | S0 | Should `Flagged / Held` orders reserve/deduct stock temporarily or wait for approval? | `[Pending Developer Input]` |
