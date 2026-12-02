# Database model ownership

Each service stores only its own models in its own PostgreSQL database. Cross-service references are scalar IDs because Django foreign keys cannot cross database boundaries.

| Service | Database | Models |
| --- | --- | --- |
| Catalog | `catalog_db` | `Category`, `Product` |
| Inventory | `inventory_db` | `Stock`, `StockReservation` |
| Order | `order_db` | `Order`, `OrderItem`, `OrderSaga`, `OutboxEvent`, `InboxMessage` |
| Payment | `payment_db` | `PaymentAttempt`, `Refund`, `PaymentOutboxEvent`, `PaymentInboxMessage` |

## Order Service

`Order` owns the order lifecycle, customer identifier, shipping-address snapshot, and integer paise totals. `OrderItem` stores product name, SKU, price, and line-total snapshots so later Catalog changes do not rewrite order history; `product_id` is a scalar Catalog identifier. Order items protect their parent order from deletion.

`OrderSaga` records orchestration state without executing workflow logic. `OutboxEvent` records order-domain events for a separate publisher, while `InboxMessage` deduplicates incoming event IDs.

## Payment Service

`PaymentAttempt` owns payment lifecycle state, integer paise amount, request fingerprint, idempotency key, provider reference, and the explicit `UNKNOWN` outcome for uncertain provider results. `Refund` belongs to a local payment attempt and requires a positive amount; `order_id` remains a scalar Order Service identifier.

`PaymentOutboxEvent` records reliable payment events for a separate publisher. `PaymentInboxMessage` prevents duplicate processing of incoming event IDs. Neither outbox nor inbox models publish or consume messages themselves.

## Money and reliability

All monetary values are integer paise, never floating-point values. Database constraints protect non-negative amounts, positive quantities, unique event IDs, and idempotency keys. Outbox records are created in the same application transaction as the state change, then published by a separate worker. Inbox uniqueness makes repeated delivery safe. Model methods do not perform Saga work, network calls, or RabbitMQ operations.
