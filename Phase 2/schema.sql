USE kodes_retail;

-- Create table Countries
CREATE TABLE Countries (
    countryId INT AUTO_INCREMENT PRIMARY KEY,
    countryName VARCHAR(50) NOT NULL UNIQUE
);

-- Create table Customer
CREATE TABLE Customer (
    CustomerId VARCHAR(10) PRIMARY KEY,
    countryId INT NOT NULL,
    customerName VARCHAR(50),
    email VARCHAR(100),

    CONSTRAINT fk_customer_country
        FOREIGN KEY (countryId)
        REFERENCES Countries(countryId)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- Create table Product
CREATE TABLE Product (
    stockCode VARCHAR(20) PRIMARY KEY,
    productName VARCHAR(150) NOT NULL,
    currentPrice DECIMAL(10,2) NOT NULL,
    inventoryLevel INT NOT NULL DEFAULT 0,

    CONSTRAINT chk_product_price
        CHECK (currentPrice >= 0),

    CONSTRAINT chk_inventory_level
        CHECK (inventoryLevel >= 0)
);

-- Create table Invoice
CREATE TABLE Invoice (
    InvoiceId VARCHAR(10) PRIMARY KEY,
    CustomerId VARCHAR(10) NOT NULL,
    InvoiceDate DATETIME NOT NULL,
    status VARCHAR(15) NOT NULL,

    CONSTRAINT fk_invoice_customer
        FOREIGN KEY (CustomerId)
        REFERENCES Customer(CustomerId)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT chk_invoice_status
        CHECK (
            status IN (
                'Transaction',
                'Cancellation'
            )
        )
);

-- Create table Invoice Product
CREATE TABLE InvoiceProduct (
    InvoiceId VARCHAR(10) NOT NULL,
    StockCode VARCHAR(20) NOT NULL,
    quantity INT NOT NULL,
    soldPrice DECIMAL(10,2) NOT NULL,

    CONSTRAINT fk_invoiceproduct_invoice
        FOREIGN KEY (InvoiceId)
        REFERENCES Invoice(InvoiceId)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT fk_invoiceproduct_product
        FOREIGN KEY (StockCode)
        REFERENCES Product(stockCode)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- Create table Data Preparation for CSV Import
CREATE TABLE DataPrep (
    Invoice VARCHAR(10),
    StockCode VARCHAR(20),
    Description VARCHAR(150),
    Quantity INT,
    InvoiceDate DATETIME,
    Price DECIMAL(10,2),
    CustomerID INT,
    Country VARCHAR(50)
);