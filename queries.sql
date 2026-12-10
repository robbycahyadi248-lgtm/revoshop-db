
SELECT product_id, name, price, stock FROM products
WHERE price > 1000000
ORDER BY price ASC;

SELECT name, stock FROM products
WHERE stock < 30
ORDER BY stock ASC;

SELECT order_id, user_id, order_date, status FROM orders
WHERE status = 'completed'
ORDER BY order_date DESC;
LIMIT 5;

SELECT u.user_id, u.name, oi.order_id FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN users u  ON u.user_id  = o.user_id
WHERE oi.quantity > 1
ORDER BY oi.order_id ASC
LIMIT 6;

SELECT u.name AS customer,
       o.order_id,
       o.status,
       SUM(oi.quantity * oi.unit_price) AS total
FROM orders o
JOIN users u        ON u.user_id  = o.user_id
JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY u.name, o.order_id, o.status
ORDER BY o.order_id;

