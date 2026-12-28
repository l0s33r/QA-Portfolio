-- Shop QA SQL collection (MySQL 8 / MariaDB; portable subset exercised in SQLite).
-- See Expected_Results.json for independent fixture expectations.

-- 1.1. Active catalog: only products marked active.
SELECT id, sku, name, price, stock_qty
FROM products
WHERE is_active = 1
ORDER BY name;

-- 1.2. Negative-price invariant: no rows expected.
SELECT id, name, price
FROM products
WHERE price < 0;

-- 1.3. Active products with zero stock: fixture SKU-003.
SELECT id, sku, name, stock_qty, is_active
FROM products
WHERE stock_qty = 0 AND is_active = 1;

-- 2.1. Join customer and payment state; retain orders without payments.
SELECT
    o.id            AS order_id,
    c.full_name     AS customer,
    c.email,
    o.status        AS order_status,
    p.status        AS payment_status,
    p.amount        AS paid_amount,
    o.total_amount  AS order_amount
FROM orders o
JOIN customers c ON c.id = o.customer_id
LEFT JOIN payments p ON p.order_id = o.id
ORDER BY o.id;

-- 2.2. Join orders, order lines, products and categories.
SELECT
    o.id            AS order_id,
    o.status,
    pr.sku,
    pr.name         AS product_name,
    oi.qty,
    oi.unit_price,
    oi.qty * oi.unit_price AS line_total,
    cat.name        AS category
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN products pr    ON pr.id = oi.product_id
JOIN categories cat ON cat.id = pr.category_id
ORDER BY o.id, pr.name;

-- 2.3. Orders requiring payment but missing a payment record: fixture order 10.
SELECT o.id, o.status, o.total_amount, o.created_at
FROM orders o
LEFT JOIN payments p ON p.order_id = o.id
WHERE p.id IS NULL
  AND o.status NOT IN ('new', 'cancelled')
ORDER BY o.id;

-- 3.1. Revenue by category; HAVING applies after aggregation.
SELECT
    cat.name                          AS category,
    COUNT(DISTINCT o.id)              AS orders_count,
    SUM(oi.qty)                       AS units_sold,
    ROUND(SUM(oi.qty * oi.unit_price), 2) AS revenue
FROM order_items oi
JOIN orders o    ON o.id = oi.order_id
JOIN products pr ON pr.id = oi.product_id
JOIN categories cat ON cat.id = pr.category_id
WHERE o.status IN ('paid', 'shipped')
GROUP BY cat.id, cat.name
HAVING SUM(oi.qty * oi.unit_price) > 50
ORDER BY revenue DESC;

-- 3.2. Products with average rating below three: fixture products 3 and 4.
SELECT
    pr.name,
    ROUND(AVG(r.rating), 2) AS avg_rating,
    COUNT(r.id)             AS reviews_count
FROM reviews r
JOIN products pr ON pr.id = r.product_id
GROUP BY pr.id, pr.name
HAVING AVG(r.rating) < 3
ORDER BY avg_rating;

-- 3.3. Payment sum differs from recorded order amount.
SELECT
    o.id,
    o.total_amount,
    SUM(p.amount) AS paid_sum
FROM orders o
JOIN payments p ON p.order_id = o.id
GROUP BY o.id, o.total_amount
HAVING ABS(SUM(p.amount) - o.total_amount) > 0.01;

-- 4.1. Products never sold.
SELECT id, sku, name, stock_qty
FROM products
WHERE id NOT IN (SELECT DISTINCT product_id FROM order_items)
ORDER BY name;

-- 4.2. Customers with cancelled orders.
SELECT id, full_name, email
FROM customers
WHERE id IN (
    SELECT customer_id FROM orders WHERE status = 'cancelled'
);

-- 4.3. Share of total order amount for each paid order.
SELECT
    o.id,
    o.total_amount,
    ROUND(
        100.0 * o.total_amount / (SELECT SUM(total_amount) FROM orders),
        2
    ) AS share_pct
FROM orders o
WHERE o.status = 'paid'
ORDER BY share_pct DESC;

-- 4.4. Orders with no items: fixture draft order 8; clarify whether drafts may be empty.
SELECT o.id, o.status, o.total_amount
FROM orders o
WHERE NOT EXISTS (
    SELECT 1 FROM order_items oi WHERE oi.order_id = o.id
);

-- 5.1. Latest order by customer using ROW_NUMBER.
SELECT *
FROM (
    SELECT
        o.id,
        c.full_name,
        o.status,
        o.total_amount,
        o.created_at,
        ROW_NUMBER() OVER (
            PARTITION BY o.customer_id ORDER BY o.created_at DESC
        ) AS rn
    FROM orders o
    JOIN customers c ON c.id = o.customer_id
) t
WHERE t.rn = 1
ORDER BY t.full_name;

-- 5.2. Revenue ranks and tie behavior using RANK and DENSE_RANK.
SELECT
    pr.name,
    SUM(oi.qty * oi.unit_price) AS revenue,
    RANK()       OVER (ORDER BY SUM(oi.qty * oi.unit_price) DESC) AS rank_with_gaps,
    DENSE_RANK() OVER (ORDER BY SUM(oi.qty * oi.unit_price) DESC) AS dense_rank
FROM order_items oi
JOIN products pr ON pr.id = oi.product_id
GROUP BY pr.id, pr.name;

-- 5.3. Running revenue sum for paid/shipped orders.
SELECT
    DATE(created_at) AS order_date,
    total_amount,
    SUM(total_amount) OVER (
        ORDER BY created_at
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total
FROM orders
WHERE status IN ('paid', 'shipped')
ORDER BY created_at;

-- 6.1. Repeat-customer order count, average value and latest order.
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*)               AS orders_count,
        AVG(total_amount)      AS avg_amount,
        MAX(created_at)        AS last_order_at
    FROM orders
    GROUP BY customer_id
)
SELECT
    c.full_name,
    c.email,
    co.orders_count,
    ROUND(co.avg_amount, 2) AS avg_amount,
    co.last_order_at
FROM customer_orders co
JOIN customers c ON c.id = co.customer_id
WHERE co.orders_count >= 2
ORDER BY co.orders_count DESC, co.avg_amount DESC;

-- 6.2. Combine multiple anomaly rules without hard-coded order IDs.
WITH anomalies AS (
    SELECT o.id, 'Order total mismatch' AS issue
    FROM orders o
    JOIN (
        SELECT order_id, SUM(qty * unit_price) AS items_sum
        FROM order_items GROUP BY order_id
    ) s ON s.order_id = o.id
    WHERE ABS(s.items_sum - o.total_amount) > 0.01

    UNION ALL

    SELECT o.id, 'Cancelled but paid'
    FROM orders o
    JOIN payments p ON p.order_id = o.id
    WHERE o.status = 'cancelled' AND p.status = 'success'

    UNION ALL

    SELECT o.id, 'Paid without payment'
    FROM orders o
    LEFT JOIN payments p ON p.order_id = o.id
    WHERE p.id IS NULL AND o.status IN ('paid', 'shipped')
)
SELECT a.id AS order_id, a.issue, o.status, o.total_amount
FROM anomalies a
JOIN orders o ON o.id = a.id
ORDER BY a.id;

-- 7.1. Detect order total mismatch: fixture order 4 (100.00 vs 15.99).
SELECT
    o.id,
    o.total_amount,
    SUM(oi.qty * oi.unit_price) AS items_sum,
    o.total_amount - SUM(oi.qty * oi.unit_price) AS diff
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id, o.total_amount
HAVING ABS(diff) > 0.01;

-- 7.2. Detect cancelled orders with successful payment: fixture order 5.
SELECT
    o.id,
    o.status       AS order_status,
    p.status       AS payment_status,
    p.amount
FROM orders o
JOIN payments p ON p.order_id = o.id
WHERE o.status = 'cancelled'
  AND p.status = 'success';

-- 7.3. Compare historical line price with current catalog; difference may be valid.
SELECT
    oi.order_id,
    pr.name,
    oi.unit_price AS price_in_order,
    pr.price      AS current_price
FROM order_items oi
JOIN products pr ON pr.id = oi.product_id
WHERE oi.unit_price <> pr.price;

-- 7.4. Detect duplicate customer reviews on a product.
SELECT
    product_id,
    customer_id,
    COUNT(*) AS review_count
FROM reviews
GROUP BY product_id, customer_id
HAVING COUNT(*) > 1;

-- 7.5. Find missing contact values; phone is optional, so treat as diagnostic.
SELECT id, email, full_name, phone
FROM customers
WHERE phone IS NULL OR email IS NULL OR full_name IS NULL;

-- 7.6. Check for orders belonging to blocked customers.
SELECT o.id, c.full_name, c.is_blocked, o.status
FROM orders o
JOIN customers c ON c.id = o.customer_id
WHERE c.is_blocked = 1;

-- 7.7. Demonstrate invalid date interval check on inline test data; not a real booking table.
SELECT
    id,
    checkin_date,
    checkout_date
FROM (
    SELECT 1 AS id, DATE('2018-01-01') AS checkin_date,
           DATE('2019-01-01') AS checkout_date
) AS demo_booking
WHERE checkout_date <= checkin_date;

-- 8.3. Aggregate order status counts and amounts.
SELECT
    status,
    COUNT(*)        AS orders_count,
    SUM(total_amount) AS total_sum,
    MIN(created_at) AS first_order,
    MAX(created_at) AS last_order
FROM orders
GROUP BY status
ORDER BY orders_count DESC;

-- Query-plan exploration (run on a dedicated MySQL database, not part of the SQLite oracle):
-- EXPLAIN SELECT * FROM orders WHERE customer_id = 1;
-- SHOW INDEX FROM orders;
