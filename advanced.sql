USE kodes_retail;

-- FIRST TRIGGER: Update inventory level
DELIMITER //

CREATE TRIGGER trg_update_inventory
AFTER INSERT ON InvoiceProduct
FOR EACH ROW
UPDATE Product
SET inventoryLevel = inventoryLevel - NEW.quantity
WHERE stockCode = NEW.StockCode//

DELIMITER ;

-- FIRST TRIGGER CHECK
SELECT * FROM product WHERE StockCode = '20620';

INSERT INTO invoiceproduct (invoiceId, StockCode, quantity, soldPrice)
VALUES ('489545', '20620',5, 10.00);

INSERT INTO invoiceproduct (invoiceId, StockCode, quantity, soldPrice)
VALUES ('489545', '20620',-5, 10.00);

SELECT * FROM product WHERE StockCode = '20620';

-- SECOND TRIGGER: Get Customer Invoice History
DELIMITER //

CREATE PROCEDURE GetCustomerInvoiceHistory(
    IN p_CustomerId INT
)
BEGIN
    SELECT
        i.InvoiceId,
        i.InvoiceDate,
        i.status,
        SUM(ip.quantity * ip.soldPrice) AS totalValue
    FROM Invoice i
    JOIN InvoiceProduct ip
        ON i.InvoiceId = ip.InvoiceId
    WHERE i.CustomerId = p_CustomerId
    GROUP BY
        i.InvoiceId,
        i.InvoiceDate,
        i.status
    ORDER BY i.InvoiceDate DESC;
END //

DELIMITER ;

-- testing second trigger
CALL GetCustomerInvoiceHistory(12346);