CREATE VIEW sales_data AS
SELECT o.order_id, o.order_date, o.customer_id, c.channel, ct.city,
       o.product_id, p.product_name, cat.category, p.unit_price,
       o.qty, o.discount, o.amount, o.status,
       pay.payment_id, pay.method, pay.paid, pay.refunded
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN cities ct ON c.city_id = ct.city_id
JOIN products p ON o.product_id = p.product_id
JOIN categories cat ON p.category_id = cat.category_id
LEFT JOIN payments pay ON o.order_id = pay.order_id;
