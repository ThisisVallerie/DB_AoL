USE kodes_retail;

-- Move CSV data into mySQL Uploads folder

-- Data Import Snippet
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 26.7/Uploads/final_retail_data.csv'
INTO TABLE dataprep
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(
    Invoice,
    StockCode,
    Description,
    Quantity,
    InvoiceDate,
    Price,
    CustomerID,
    Country
);

-- Check data rows
SELECT COUNT(*) AS total_rows
FROM dataprep;

-- Output should be around 1061235

-- Inserting Countries table
INSERT INTO Countries (countryName)
SELECT DISTINCT dp.Country
FROM DataPrep dp
WHERE dp.Country IS NOT NULL
  AND dp.Country <> ''
  AND NOT EXISTS (
      SELECT 1
      FROM Countries c
      WHERE c.countryName = dp.Country
  );

-- Inserting Customer table
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 26.7/Uploads/customer_data.csv'
INTO TABLE Customer
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(
    CustomerId,
    countryId,
    customerName,
    email
);

-- Inserting Product table
INSERT INTO Product (
    stockCode,
    productName,
    currentPrice,
    inventoryLevel
)
SELECT
    StockCode,
    Description,
    Price,
    0
FROM (
    SELECT
        StockCode,
        Description,
        Price,
        InvoiceDate,
        ROW_NUMBER() OVER (
            PARTITION BY StockCode
            ORDER BY InvoiceDate DESC
        ) AS rn
    FROM DataPrep
    WHERE StockCode IS NOT NULL
      AND StockCode <> ''
      AND Description IS NOT NULL
      AND Description <> ''
      AND Price > 0
) latest_product
WHERE rn = 1;

-- Inserting Invoice table
INSERT INTO Invoice (
    InvoiceId,
    CustomerId,
    InvoiceDate,
    status
)
SELECT
    Invoice,
    CustomerID,
    MIN(InvoiceDate),
    CASE
        WHEN Invoice LIKE 'C%' THEN 'Cancellation'
        ELSE 'Transaction'
    END
FROM DataPrep
GROUP BY
    Invoice,
    CustomerID;

-- Inserting InvoiceProduct table
INSERT INTO InvoiceProduct (
    InvoiceId,
    StockCode,
    quantity,
    soldPrice
)
SELECT
    Invoice,
    StockCode,
    Quantity,
    Price
FROM DataPrep;