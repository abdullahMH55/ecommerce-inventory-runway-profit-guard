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
| `SKU` | Unique Stock Keeping Unit sold by a merchant, carrying a fixed Unit Cost (COGS), supplier lead time, and safety stock threshold. |
| `COGS` | Cost of Goods Sold per unit at the time of sale (historical orders preserve the unit cost recorded when sold). |
| `InventoryMovement` | Immutable append-only stock ledger entry with 4 fixed types: `Restock` (+), `OrderSale` (-), `ReturnRestock` (+), and `ManualAdjustment` (+/-). Stock is never overwritten directly. |
| `MarginFloor` | Merchant-configured order-level minimum acceptable net profit threshold (percentage or fixed amount). |
| `DaysOfCover` | Estimated remaining days of stock based on current inventory and rolling sales velocity (calculated from `OrderSale` movements only). |
| `DraftPurchaseOrder` | System-generated reorder proposal (`PendingApproval`) created when `DaysOfCover` drops below supplier lead time + safety stock. |

## 3. Core Business Rules

- **BR-01 (Order-Level Profit-Guard & Exact Formulas):** Margin evaluation runs on the **entire order** using these exact MVP formulas:
  - `ItemsRevenue = SUM(Item.UnitSellingPrice * Item.Quantity)`
  - `NetRevenue = ItemsRevenue - DiscountAmount`
  - `TotalCOGS = SUM(Product.UnitCost * Item.Quantity)` (stored on `OrderItem` as `UnitCostSnapshot`)
  - `GatewayFeeAmount = NetRevenue * ((Order.GatewayFeePercentage ?? Merchant.DefaultGatewayFeePercentage) / 100)`
  - `NetProfit = NetRevenue - TotalCOGS - ShippingCost - GatewayFeeAmount`
  - `NetMarginPercentage = (NetProfit / NetRevenue) * 100`
  - **Decision Rule:** If `NetRevenue <= 0` (e.g., 100% discount) or `NetMarginPercentage < Merchant.MinimumNetMarginPercentage`, the order is `FlaggedForReview`; otherwise `Approved`. In both `Approved` and `FlaggedForReview`, `OrderSale` movements are recorded immediately to reserve stock. Orders exceeding available stock are rejected (`409 Conflict`). Per-SKU minimum margin overrides are deferred post-MVP.
- **BR-02 (Single Currency & Default Gateway Fee):** Each merchant operates in **one fixed currency** for the MVP (no multi-currency conversion). Merchants can also configure a default gateway fee percentage in their settings used when an incoming order webhook omits the fee.
- **BR-03 (Immutable Cost Snapshot):** Merchants configure and can update SKU unit cost (`COGS`), while completed/historical orders retain the unit cost from the time of purchase.
- **BR-04 (Append-Only Inventory Ledger & Velocity Separation):** Stock changes are strictly categorized into 4 types—`Restock`, `OrderSale`, `ReturnRestock`, and `ManualAdjustment`—never free text. Only `OrderSale` counts toward Sales Velocity; `ManualAdjustment` affects current stock balance without skewing velocity.
- **BR-05 (Runway & Reorder Trigger):** When a SKU's `DaysOfCover` drops below `SupplierLeadTime + SafetyStockDays`, the system creates a `DraftPurchaseOrder` for merchant approval.

## 4. Non-Functional Requirements (NFRs)

- **Security & Multi-Tenancy:** Strict tenant isolation per merchant; authenticated APIs and HMAC-verified incoming store webhooks.
- **Reliability & Consistency:** Idempotent webhook processing (duplicate retries must never double-deduct stock) and concurrency-safe stock updates.
- **Performance & Scale:** Synchronous margin check on incoming orders; background forecasting job for 30-day rolling velocity.

## 5. Clarified Edge Cases Log

| Date | Story | Question Asked by Developer | `[PO]` Decision |
| :--- | :--- | :--- | :--- |
| 2026-12-01 | S0 | What product and order costs are tracked, and who sets them? | Merchant sets SKU fixed Unit Cost (COGS); order brings post-discount sale price, actual shipping cost, and gateway fee (with merchant default % fallback). Single currency per merchant in MVP. |
| 2026-12-01 | S0 | What types of inventory movements should be recorded? | Fixed 4 enum types (no free text): `Restock` (+), `OrderSale` (-, counts for velocity), `ReturnRestock` (+), and `ManualAdjustment` (+/-, excluded from velocity). |
| 2026-12-01 | S0 | Is minimum profit floor enforced per product or per order? | **Order-level only** for MVP (% or fixed amount) so loss-leader items pass if total order margin passes. Per-product minimum margin deferred to post-MVP Backlog. |
| 2026-12-04 | US-03 | Does `UnitCost` mean purchase cost or profit, and what is the exact `NetProfit` / `NetMarginPercentage` formula? | `UnitCost` is purchase/manufacturing cost (COGS, e.g., `50`, not gross profit `20`). `NetRevenue = ItemsRevenue - DiscountAmount`; `GatewayFeeAmount = NetRevenue * (FeePct / 100)`; `NetProfit = NetRevenue - TotalCOGS - ShippingCost - GatewayFeeAmount`; `NetMarginPercentage = (NetProfit / NetRevenue) * 100`. |
| 2026-12-04 | US-03 | What happens to inventory if an order is `FlaggedForReview`, or if requested quantity exceeds stock, or `NetRevenue <= 0`? | `FlaggedForReview` orders still record `OrderSale` movements immediately to reserve stock; insufficient stock rejects the entire order (`409 Conflict`); `NetRevenue <= 0` (100% discount) is flagged immediately as `FlaggedForReview` without dividing by zero. |
