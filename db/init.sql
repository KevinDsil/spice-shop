CREATE TABLE products(id SERIAL PRIMARY KEY, name TEXT NOT NULL,
  price INT NOT NULL, stock INT NOT NULL CHECK (stock >= 0));  -- price in fils
INSERT INTO products(name,price,stock) VALUES
 ('Saffron, 2 g',3500,25),('Green cardamom, 100 g',2200,40),('Za’atar, 200 g',1800,30),
 ('Medjool dates, 500 g',4200,15),('Dried limes, 150 g',1400,50),('Sumac, 100 g',1200,35);
