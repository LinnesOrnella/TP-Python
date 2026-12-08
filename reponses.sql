

-- Question 1 : vendeurs de Paris ou de Rome
SELECT salesman_id, name, city, commission
FROM salesman
WHERE city IN ('Paris', 'Rome');

-- Question 2 : commandes entre 500 et 4000 (bornes incluses),
-- sauf les montants 948.50 et 1983.43
SELECT ord_no, purch_amt, ord_date, customer_id, salesman_id
FROM orders
WHERE purch_amt BETWEEN 500 AND 4000
  AND purch_amt NOT IN (948.50, 1983.43);

-- Question 3 : vendeurs qui ne vivent pas dans la ville de leur client
-- et dont la commission dépasse 12 %
INSERT INTO salesman (salesman_id, name, city, commission) VALUES
(5017, 'OJ Simpsons', 'Florida', 0.15);

SELECT c.cust_name AS client, c.city AS ville_client,
       s.name AS vendeur, s.city AS ville_vendeur, s.commission
FROM customer c
JOIN salesman s ON c.salesman_id = s.salesman_id
WHERE c.city <> s.city
  AND s.commission > 0.12;

-- Question 4 : détails des commandes
SELECT o.ord_no, o.ord_date, o.purch_amt,
       c.cust_name AS client, c.grade,
       s.name AS vendeur, s.commission
FROM orders o
JOIN customer c ON o.customer_id = c.customer_id
JOIN salesman s ON o.salesman_id = s.salesman_id;

-- Question 5 : jointure des trois tables, colonnes communes affichées une seule fois

SELECT *
FROM orders
NATURAL JOIN customer
NATURAL JOIN salesman;

-- Question 6 : clients et leurs commandes, triés par date de commande

SELECT c.cust_name, c.city, o.ord_no, o.ord_date, o.purch_amt
FROM customer c
LEFT JOIN orders o ON c.customer_id = o.customer_id
ORDER BY o.ord_date;
