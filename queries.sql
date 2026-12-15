USE kodes_retail;

-- QUERY 1: Price Adjustment
SELECT * FROM product;
UPDATE Product
SET currentPrice = currentPrice * 1.08
WHERE currentPrice < 5.00;

SELECT * FROM product;

-- QUERY 2: Order Cancellation
-- cancellation after import are noted by status not by 'C' prefix
SELECT * FROM invoice WHERE InvoiceId = '536365';

UPDATE Invoice
SET status = 'Cancellation'
WHERE InvoiceId = '536365';

SELECT * FROM invoice WHERE InvoiceId = '536365';

-- QUERY 3: Regional Sales Report
SELECT
    c.countryName,
    SUM(ip.quantity * ip.soldPrice) AS totalRevenue,
    COUNT(DISTINCT i.InvoiceId) AS totalInvoices
FROM Countries c
JOIN Customer cu
    ON c.countryId = cu.countryId
JOIN Invoice i
    ON cu.CustomerId = i.CustomerId
JOIN InvoiceProduct ip
    ON i.InvoiceId = ip.InvoiceId
WHERE i.status = 'Transaction'
GROUP BY c.countryName
ORDER BY totalRevenue DESC;

-- QUERY 4: High Spender Identification
SELECT
    cu.CustomerId,
    cu.customerName,
    cu.email,
    SUM(ip.quantity * ip.soldPrice) AS totalSpend
FROM Customer cu
JOIN Invoice i
    ON cu.CustomerId = i.CustomerId
JOIN InvoiceProduct ip
    ON i.InvoiceId = ip.InvoiceId
WHERE i.status = 'Transaction'
  AND cu.CustomerId <> 26096 
-- because dummy represents formally anonymous customer
GROUP BY
    cu.CustomerId,
    cu.customerName,
    cu.email
HAVING
    -- take average of totals
    SUM(ip.quantity * ip.soldPrice) >
    (
        -- keep only customers whose total spend is above the average of others
        SELECT AVG(customerTotal)

        FROM (
            -- total spending per customer
            SELECT
                i2.CustomerId,
                SUM(ip2.quantity * ip2.soldPrice) AS customerTotal
            FROM Invoice i2
            JOIN InvoiceProduct ip2
                ON i2.InvoiceId = ip2.InvoiceId
            WHERE i2.status = 'Transaction'
            AND i2.CustomerId <> 26096
            GROUP BY i2.CustomerId
        ) AS customer_spending
    )
ORDER BY totalSpend DESC;

-- QUERY 5: Cross Selling Products
SELECT
    p.stockCode,
    p.productName,
    COUNT(DISTINCT c.countryName) AS countryCount
FROM Product p
JOIN InvoiceProduct ip
    ON p.stockCode = ip.StockCode
JOIN Invoice i
    ON ip.InvoiceId = i.InvoiceId
JOIN Customer cu
    ON i.CustomerId = cu.CustomerId
JOIN Countries c
    ON cu.countryId = c.countryId
WHERE i.status = 'Transaction'
GROUP BY
    p.stockCode,
    p.productName
HAVING
    SUM(IF(c.countryName = 'Germany', 1, 0)) = 0
AND COUNT(
    DISTINCT CASE
        WHEN c.countryName <> 'Germany'
        THEN c.countryName
    END
) >= 2
ORDER BY countryCount DESC;