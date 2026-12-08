# Database Schema & Domain UML - InventoryProfitGuard

> **Maintained By:** Developer + `[Tech Lead]`
> **Rule:** Updated per sprint (`Stage 3: Design`) to reflect **only active entities/tables** in the current and completed sprints. Never add future sprint tables here early.

---

## Current Scope: Sprint 1 (`US-01`, `US-02`, `US-03`)

**Active Tables (5):** `Merchants`, `Products`, `Orders`, `OrderItems`, `InventoryMovements`  
**Deferred to Sprint 2:** `PurchaseOrders` (`US-07`), auth/idempotency tables or Redis keys (`US-04`, `US-05`)

---

## 1. Database Schema (ERD)

```mermaid
erDiagram
    Merchants {
        guid Id PK
        string StoreName "nvarchar(200)"
        string CurrencyCode "char(3), single currency in MVP"
        decimal MinimumNetMarginPercentage "decimal(18,4) 0..100"
        decimal DefaultGatewayFeePercentage "decimal(18,4) 0..100"
        datetimeoffset CreatedAtUtc
    }

    Products {
        guid Id PK
        guid MerchantId FK "UQ with SkuCode"
        string SkuCode UK "nvarchar(64) normalized uppercase"
        string Name "nvarchar(200)"
        decimal UnitCost "decimal(18,4) >= 0 (COGS)"
        int LeadTimeDays ">= 0"
        int SafetyStock ">= 0"
        long StockVersion ">= 0; incremented on every movement to force RowVersion check"
        bytes RowVersion "SQL rowversion optimistic concurrency"
        datetimeoffset CreatedAtUtc
    }

    Orders {
        guid Id PK
        guid MerchantId FK "IX with CreatedAtUtc"
        string Status "nvarchar(32): Approved | FlaggedForReview"
        decimal ItemsRevenue "decimal(18,4)"
        decimal DiscountAmount "decimal(18,4) >= 0"
        decimal NetRevenue "decimal(18,4)"
        decimal TotalCogs "decimal(18,4)"
        decimal ShippingCost "decimal(18,4) >= 0"
        decimal GatewayFeePercentage "decimal(18,4) nullable input"
        decimal AppliedGatewayFeePercentage "decimal(18,4)"
        decimal GatewayFeeAmount "decimal(18,4)"
        decimal NetProfit "decimal(18,4)"
        decimal NetMarginPercentage "decimal(18,4) nullable when NetRevenue <= 0"
        datetimeoffset CreatedAtUtc
    }

    OrderItems {
        guid Id PK
        guid OrderId FK
        guid ProductId FK
        int Quantity "> 0"
        decimal UnitSellingPrice "decimal(18,4) >= 0"
        decimal UnitCostSnapshot "decimal(18,4) frozen COGS at order time"
    }

    InventoryMovements {
        guid Id PK
        guid MerchantId FK "IX(MerchantId, ProductId, CreatedAtUtc)"
        guid ProductId FK
        guid OrderId FK "nullable; set for OrderSale"
        string MovementType "nvarchar(32): Restock | OrderSale | ReturnRestock | ManualAdjustment"
        int QuantityDelta "+ inflow / - outflow, != 0"
        datetimeoffset CreatedAtUtc
    }

    Merchants ||--o{ Products : "owns (Restrict)"
    Merchants ||--o{ Orders : "owns (Restrict)"
    Merchants ||--o{ InventoryMovements : "owns (Restrict)"
    Products ||--o{ InventoryMovements : "ledger entries (SUM QuantityDelta)"
    Products ||--o{ OrderItems : "referenced by (Restrict)"
    Orders ||--|{ OrderItems : "contains (Composition)"
    Orders |o--o{ InventoryMovements : "records OrderSale (optional FK)"
```

---

## 2. Rich Domain Model (UML Class Diagram)

```mermaid
classDiagram
    class Merchant {
        +Guid Id
        +string StoreName
        +string CurrencyCode
        +decimal MinimumNetMarginPercentage
        +decimal DefaultGatewayFeePercentage
        +DateTimeOffset CreatedAtUtc
        +Create(storeName, currencyCode, minMarginPct, defaultFeePct, now) Merchant$
    }

    class Product {
        +Guid Id
        +Guid MerchantId
        +string SkuCode
        +string Name
        +decimal UnitCost
        +int LeadTimeDays
        +int SafetyStock
        +long StockVersion
        +bytes RowVersion
        +DateTimeOffset CreatedAtUtc
        +Create(merchantId, skuCode, name, unitCost, leadTimeDays, safetyStock, now) Product$
        +IncrementStockVersion() void
    }

    class Order {
        -List~OrderItem~ _items
        +Guid Id
        +Guid MerchantId
        +OrderStatus Status
        +decimal ItemsRevenue
        +decimal DiscountAmount
        +decimal NetRevenue
        +decimal TotalCogs
        +decimal ShippingCost
        +Nullable~decimal~ GatewayFeePercentage
        +decimal AppliedGatewayFeePercentage
        +decimal GatewayFeeAmount
        +decimal NetProfit
        +Nullable~decimal~ NetMarginPercentage
        +DateTimeOffset CreatedAtUtc
        +IReadOnlyCollection~OrderItem~ Items
        +Create(merchant, lineInputs, discountAmount, shippingCost, gatewayFeePct, now) Order$
    }

    class OrderItem {
        +Guid Id
        +Guid OrderId
        +Guid ProductId
        +int Quantity
        +decimal UnitSellingPrice
        +decimal UnitCostSnapshot
        ~Create(orderId, productId, quantity, unitSellingPrice, unitCostSnapshot) OrderItem$
    }

    class InventoryMovement {
        +Guid Id
        +Guid MerchantId
        +Guid ProductId
        +Nullable~Guid~ OrderId
        +InventoryMovementType MovementType
        +int QuantityDelta
        +DateTimeOffset CreatedAtUtc
        +CreateRestock(merchantId, productId, quantity, now) InventoryMovement$
        +CreateManualAdjustment(merchantId, productId, quantityDelta, now) InventoryMovement$
        +CreateOrderSale(merchantId, productId, orderId, quantity, now) InventoryMovement$
    }

    Merchant "1" --> "0..*" Product
    Merchant "1" --> "0..*" Order
    Merchant "1" --> "0..*" InventoryMovement
    Product "1" --> "0..*" InventoryMovement
    Product "1" --> "0..*" OrderItem
    Order "1" *-- "1..*" OrderItem
    Order "0..1" --> "0..*" InventoryMovement : OrderId
```

---

## 3. Indexes, Constraints & Concurrency Summary

| Table | Key Indexes & Constraints | Purpose |
| :--- | :--- | :--- |
| `Products` | `UNIQUE (MerchantId, SkuCode)` | Isolates SKU uniqueness per tenant (`409 Conflict` for same merchant; allowed across merchants). |
| `Products` | `RowVersion` (`IsRowVersion()`) + `StockVersion` | Optimistic concurrency lock when appending `InventoryMovements` inside an explicit transaction (`StockVersion++` guarantees EF Core marks `Product` modified even under fixed `FakeTimeProvider` / same-tick concurrency). |
| `InventoryMovements` | `INDEX (MerchantId, ProductId, CreatedAtUtc)` | Fast `SUM(QuantityDelta)` per product and future 30-day sales velocity queries. |
| `Orders` | `INDEX (MerchantId, CreatedAtUtc)` | Fast tenant-scoped order queries sorted by time. |
| All FKs | `DeleteBehavior.Restrict` | Prevents SQL Server multiple cascade paths and protects ledger/order audit history. |

> **Note on `CurrentStock`:** `Products` intentionally has **no** `CurrentStock` column in Sprint 1; stock is derived via `SUM(InventoryMovements.QuantityDelta)`.

---

## 4. Schema Evolution Log

| Sprint | Changes Applied | Related Stories |
| :--- | :--- | :--- |
| **Sprint 1** | Initialized 5 core tables (`Merchants`, `Products`, `Orders`, `OrderItems`, `InventoryMovements`). | `US-01`, `US-02`, `US-03` |
| **Sprint 2 (Planned)** | Will add `PurchaseOrders` (and/or lines) and `ReturnRestock` flow (`US-06`, `US-07`). | Pending |
