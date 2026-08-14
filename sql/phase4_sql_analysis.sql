-- =====================================================================
-- PHASE 4 — SQL ANALYSIS
-- Retail Business Intelligence Platform
-- Tables: customers(Customer_ID, Name, Age, Gender, City, State, Country, Segment)
--         products(Product_ID, Product_Name, Category, Sub_Category, Cost,
--                   Selling_Price, Price_Below_Cost_Flag)
--         orders(Order_ID, Customer_ID, Product_ID, Order_Date, Quantity,
--                Discount, Sales, Profit, Shipping_Cost, Region)
-- Dialect: SQLite (also valid, with trivial edits, on MySQL/PostgreSQL)
-- =====================================================================

-- ---------------------------------------------------------------
-- SECTION A: REVENUE & CUSTOMER QUERIES
-- ---------------------------------------------------------------

-- Q1. Top 10 customers by total revenue
SELECT c.Customer_ID, c.Name, c.City, ROUND(SUM(o.Sales),2) AS Total_Sales
FROM orders o
JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY c.Customer_ID, c.Name, c.City
ORDER BY Total_Sales DESC
LIMIT 10;

-- Q2. Top 10 customers by total profit contributed
SELECT c.Customer_ID, c.Name, ROUND(SUM(o.Profit),2) AS Total_Profit
FROM orders o
JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY c.Customer_ID, c.Name
ORDER BY Total_Profit DESC
LIMIT 10;

-- Q3. Customers who have placed more than 20 orders (loyal customers)
SELECT Customer_ID, COUNT(*) AS Order_Count
FROM orders
GROUP BY Customer_ID
HAVING COUNT(*) > 20
ORDER BY Order_Count DESC;

-- Q4. One-time buyers (exactly 1 order)
SELECT COUNT(*) AS One_Time_Buyers
FROM (
  SELECT Customer_ID FROM orders GROUP BY Customer_ID HAVING COUNT(*) = 1
);

-- Q5. Average order value (AOV) per customer segment
SELECT c.Segment, ROUND(AVG(o.Sales),2) AS Avg_Order_Value, COUNT(*) AS Orders
FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY c.Segment
ORDER BY Avg_Order_Value DESC;

-- Q6. Customer lifetime value (CLV) approximation = total profit per customer
SELECT c.Customer_ID, c.Name, ROUND(SUM(o.Sales),2) AS Lifetime_Sales,
       ROUND(SUM(o.Profit),2) AS Lifetime_Profit, COUNT(*) AS Orders
FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY c.Customer_ID, c.Name
ORDER BY Lifetime_Profit DESC
LIMIT 20;

-- Q7. Customers by gender - revenue comparison
SELECT c.Gender, ROUND(SUM(o.Sales),2) AS Total_Sales, COUNT(DISTINCT c.Customer_ID) AS Customers
FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY c.Gender;

-- Q8. Age-group wise spending pattern
SELECT
  CASE
    WHEN c.Age < 25 THEN '18-24'
    WHEN c.Age < 35 THEN '25-34'
    WHEN c.Age < 45 THEN '35-44'
    WHEN c.Age < 55 THEN '45-54'
    ELSE '55+'
  END AS Age_Group,
  ROUND(SUM(o.Sales),2) AS Total_Sales,
  COUNT(*) AS Orders
FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY Age_Group
ORDER BY Total_Sales DESC;

-- ---------------------------------------------------------------
-- SECTION B: PRODUCT & CATEGORY QUERIES
-- ---------------------------------------------------------------

-- Q9. Highest selling products by quantity
SELECT p.Product_Name, SUM(o.Quantity) AS Total_Qty
FROM orders o JOIN products p ON p.Product_ID = o.Product_ID
GROUP BY p.Product_Name
ORDER BY Total_Qty DESC
LIMIT 10;

-- Q10. Highest profit category
SELECT p.Category, ROUND(SUM(o.Profit),2) AS Total_Profit
FROM orders o JOIN products p ON p.Product_ID = o.Product_ID
GROUP BY p.Category
ORDER BY Total_Profit DESC;

-- Q11. Loss-making products (negative total profit)
SELECT p.Product_Name, ROUND(SUM(o.Profit),2) AS Total_Profit
FROM orders o JOIN products p ON p.Product_ID = o.Product_ID
GROUP BY p.Product_Name
HAVING SUM(o.Profit) < 0
ORDER BY Total_Profit ASC;

-- Q12. Sub-category performance ranked by revenue
SELECT p.Sub_Category, ROUND(SUM(o.Sales),2) AS Sales, ROUND(SUM(o.Profit),2) AS Profit
FROM orders o JOIN products p ON p.Product_ID = o.Product_ID
GROUP BY p.Sub_Category
ORDER BY Sales DESC;

-- Q13. Products with profit margin below 10% (using window function for ranking)
SELECT Product_Name, Category, Margin_Pct FROM (
  SELECT p.Product_Name, p.Category,
         ROUND((p.Selling_Price - p.Cost) / p.Selling_Price * 100, 2) AS Margin_Pct
  FROM products p
) sub
WHERE Margin_Pct < 10
ORDER BY Margin_Pct ASC;

-- Q14. Rank products within each category by total revenue (window function)
SELECT * FROM (
  SELECT p.Category, p.Product_Name, ROUND(SUM(o.Sales),2) AS Sales,
         RANK() OVER (PARTITION BY p.Category ORDER BY SUM(o.Sales) DESC) AS Rank_In_Category
  FROM orders o JOIN products p ON p.Product_ID = o.Product_ID
  GROUP BY p.Category, p.Product_Name
) ranked
WHERE Rank_In_Category <= 3
ORDER BY Category, Rank_In_Category;

-- Q15. Average discount given per category
SELECT p.Category, ROUND(AVG(o.Discount)*100,2) AS Avg_Discount_Pct
FROM orders o JOIN products p ON p.Product_ID = o.Product_ID
GROUP BY p.Category
ORDER BY Avg_Discount_Pct DESC;

-- Q16. Products never discounted vs heavily discounted (>20%) revenue comparison
SELECT
  CASE WHEN Discount = 0 THEN 'No Discount'
       WHEN Discount <= 0.1 THEN 'Low (<=10%)'
       WHEN Discount <= 0.2 THEN 'Medium (<=20%)'
       ELSE 'High (>20%)'
  END AS Discount_Band,
  ROUND(SUM(Sales),2) AS Sales, ROUND(SUM(Profit),2) AS Profit, COUNT(*) AS Orders
FROM orders
GROUP BY Discount_Band
ORDER BY Sales DESC;

-- ---------------------------------------------------------------
-- SECTION C: TIME-BASED QUERIES
-- ---------------------------------------------------------------

-- Q17. Monthly sales trend
SELECT strftime('%Y-%m', Order_Date) AS Month, ROUND(SUM(Sales),2) AS Sales
FROM orders
GROUP BY Month
ORDER BY Month;

-- Q18. Revenue by year
SELECT strftime('%Y', Order_Date) AS Year, ROUND(SUM(Sales),2) AS Sales, ROUND(SUM(Profit),2) AS Profit
FROM orders
GROUP BY Year
ORDER BY Year;

-- Q19. Quarter-over-quarter revenue growth (window function LAG)
SELECT Year, Quarter, Sales,
       ROUND(100.0*(Sales - LAG(Sales) OVER (ORDER BY Year, Quarter)) /
             NULLIF(LAG(Sales) OVER (ORDER BY Year, Quarter),0), 2) AS QoQ_Growth_Pct
FROM (
  SELECT strftime('%Y', Order_Date) AS Year,
         ((CAST(strftime('%m', Order_Date) AS INTEGER)-1)/3)+1 AS Quarter,
         ROUND(SUM(Sales),2) AS Sales
  FROM orders
  GROUP BY Year, Quarter
) q
ORDER BY Year, Quarter;

-- Q20. Best performing month across all years (seasonality)
SELECT strftime('%m', Order_Date) AS Month_Num, ROUND(SUM(Sales),2) AS Sales
FROM orders
GROUP BY Month_Num
ORDER BY Sales DESC;

-- Q21. Day-of-week sales pattern
SELECT CASE strftime('%w', Order_Date)
         WHEN '0' THEN 'Sunday' WHEN '1' THEN 'Monday' WHEN '2' THEN 'Tuesday'
         WHEN '3' THEN 'Wednesday' WHEN '4' THEN 'Thursday' WHEN '5' THEN 'Friday'
         ELSE 'Saturday' END AS Weekday,
       ROUND(SUM(Sales),2) AS Sales, COUNT(*) AS Orders
FROM orders
GROUP BY Weekday
ORDER BY Sales DESC;

-- Q22. Year-to-date running total of sales (window function)
SELECT Order_Date, Daily_Sales,
       SUM(Daily_Sales) OVER (ORDER BY Order_Date) AS Running_Total
FROM (
  SELECT Order_Date, SUM(Sales) AS Daily_Sales
  FROM orders GROUP BY Order_Date
) d
ORDER BY Order_Date
LIMIT 30;

-- ---------------------------------------------------------------
-- SECTION D: REGIONAL / GEOGRAPHIC QUERIES
-- ---------------------------------------------------------------

-- Q23. Top city by revenue
SELECT c.City, ROUND(SUM(o.Sales),2) AS Sales
FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY c.City
ORDER BY Sales DESC
LIMIT 1;

-- Q24. Top 5 states by revenue
SELECT c.State, ROUND(SUM(o.Sales),2) AS Sales
FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY c.State
ORDER BY Sales DESC
LIMIT 5;

-- Q25. Region-wise profit margin
SELECT o.Region, ROUND(SUM(o.Profit)/SUM(o.Sales)*100,2) AS Profit_Margin_Pct,
       ROUND(SUM(o.Sales),2) AS Sales
FROM orders o
GROUP BY o.Region
ORDER BY Profit_Margin_Pct DESC;

-- Q26. Worst performing 10 cities (with at least 20 orders, to exclude noise)
SELECT c.City, ROUND(SUM(o.Sales),2) AS Sales, COUNT(*) AS Orders
FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY c.City
HAVING COUNT(*) >= 20
ORDER BY Sales ASC
LIMIT 10;

-- Q27. Segment performance by region (CTE)
WITH seg_region AS (
  SELECT o.Region, c.Segment, SUM(o.Sales) AS Sales
  FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
  GROUP BY o.Region, c.Segment
)
SELECT * FROM seg_region ORDER BY Region, Sales DESC;

-- ---------------------------------------------------------------
-- SECTION E: ADVANCED / CTE / SUBQUERY ANALYSIS
-- ---------------------------------------------------------------

-- Q28. Customers whose spending is above the overall average order value (subquery)
SELECT c.Customer_ID, c.Name, ROUND(AVG(o.Sales),2) AS Avg_Order_Value
FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
GROUP BY c.Customer_ID, c.Name
HAVING AVG(o.Sales) > (SELECT AVG(Sales) FROM orders)
ORDER BY Avg_Order_Value DESC
LIMIT 15;

-- Q29. Monthly new-customer acquisition count (CTE, first purchase date)
WITH first_purchase AS (
  SELECT Customer_ID, MIN(Order_Date) AS First_Order
  FROM orders
  GROUP BY Customer_ID
)
SELECT strftime('%Y-%m', First_Order) AS Cohort_Month, COUNT(*) AS New_Customers
FROM first_purchase
GROUP BY Cohort_Month
ORDER BY Cohort_Month;

-- Q30. RFM base query - Recency, Frequency, Monetary per customer (CTE)
WITH rfm AS (
  SELECT Customer_ID,
         JULIANDAY((SELECT MAX(Order_Date) FROM orders)) - JULIANDAY(MAX(Order_Date)) AS Recency_Days,
         COUNT(*) AS Frequency,
         SUM(Sales) AS Monetary
  FROM orders
  GROUP BY Customer_ID
)
SELECT * FROM rfm ORDER BY Monetary DESC LIMIT 15;

-- Q31. ABC classification base data - cumulative revenue % per product (window function)
WITH prod_rev AS (
  SELECT p.Product_Name, SUM(o.Sales) AS Sales
  FROM orders o JOIN products p ON p.Product_ID = o.Product_ID
  GROUP BY p.Product_Name
),
ranked AS (
  SELECT *,
         SUM(Sales) OVER (ORDER BY Sales DESC) AS Running_Sales,
         SUM(Sales) OVER () AS Total_Sales
  FROM prod_rev
)
SELECT Product_Name, Sales,
       ROUND(100.0*Running_Sales/Total_Sales,2) AS Cumulative_Pct
FROM ranked
ORDER BY Sales DESC
LIMIT 20;

-- Q32. Products frequently bought by top-spending customers (basket-style subquery)
SELECT p.Product_Name, COUNT(*) AS Purchases
FROM orders o
JOIN products p ON p.Product_ID = o.Product_ID
WHERE o.Customer_ID IN (
  SELECT Customer_ID FROM orders GROUP BY Customer_ID ORDER BY SUM(Sales) DESC LIMIT 100
)
GROUP BY p.Product_Name
ORDER BY Purchases DESC
LIMIT 10;

-- Q33. Shipping cost as % of sales, by region (efficiency check)
SELECT Region, ROUND(SUM(Shipping_Cost)/SUM(Sales)*100,2) AS Shipping_Pct_Of_Sales
FROM orders
GROUP BY Region
ORDER BY Shipping_Pct_Of_Sales DESC;

-- Q34. Repeat purchase rate by segment (HAVING + CTE)
WITH cust_orders AS (
  SELECT c.Segment, o.Customer_ID, COUNT(*) AS Orders
  FROM orders o JOIN customers c ON c.Customer_ID = o.Customer_ID
  GROUP BY c.Segment, o.Customer_ID
)
SELECT Segment,
       ROUND(100.0*SUM(CASE WHEN Orders > 1 THEN 1 ELSE 0 END)/COUNT(*),2) AS Repeat_Rate_Pct
FROM cust_orders
GROUP BY Segment
ORDER BY Repeat_Rate_Pct DESC;

-- Q35. Overall KPI summary in a single query
SELECT
  ROUND(SUM(Sales),2) AS Total_Revenue,
  COUNT(DISTINCT Order_ID) AS Total_Orders,
  ROUND(AVG(Sales),2) AS Avg_Order_Value,
  ROUND(SUM(Profit),2) AS Total_Profit,
  ROUND(SUM(Profit)/SUM(Sales)*100,2) AS Profit_Margin_Pct,
  ROUND(AVG(Discount)*100,2) AS Avg_Discount_Pct
FROM orders;
