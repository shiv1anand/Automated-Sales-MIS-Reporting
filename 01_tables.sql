CREATE TABLE cities(city_id int PRIMARY KEY, city text NOT NULL);
CREATE TABLE categories(category_id int PRIMARY KEY, category text NOT NULL);
CREATE TABLE customers(customer_id int PRIMARY KEY, city_id int REFERENCES cities, channel text);
CREATE TABLE products(product_id int PRIMARY KEY, category_id int REFERENCES categories, product_name text, unit_price int);
CREATE TABLE orders(order_id int PRIMARY KEY, order_date date, customer_id int REFERENCES customers, product_id int REFERENCES products, qty int, discount int, amount int, status text);
CREATE TABLE payments(payment_id int PRIMARY KEY, order_id int UNIQUE REFERENCES orders, method text, paid int, refunded int);
