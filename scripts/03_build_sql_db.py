import sqlite3
import pandas as pd

DATA = "/home/claude/project/data"
DB = "/home/claude/project/outputs/retail.db"

customers = pd.read_csv(f"{DATA}/customers_clean.csv")
products = pd.read_csv(f"{DATA}/products_clean.csv")
orders = pd.read_csv(f"{DATA}/orders_clean.csv")

conn = sqlite3.connect(DB)
customers.to_sql("customers", conn, if_exists="replace", index=False)
products.to_sql("products", conn, if_exists="replace", index=False)
orders.to_sql("orders", conn, if_exists="replace", index=False)

conn.execute("CREATE INDEX idx_orders_cust ON orders(Customer_ID)")
conn.execute("CREATE INDEX idx_orders_prod ON orders(Product_ID)")
conn.execute("CREATE INDEX idx_orders_date ON orders(Order_Date)")
conn.commit()
print("Tables:", conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())
print("Row counts:")
for t in ["customers","products","orders"]:
    print(" ", t, conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
conn.close()
