"""
Phase 0 — Synthetic Dataset Generation
Generates a realistic Indian retail dataset: Customers, Products, Orders
with intentional data-quality issues so Phase 1 (Data Cleaning) has real work to do.
"""
import numpy as np
import pandas as pd
from faker import Faker
import random

np.random.seed(42)
random.seed(42)
fake = Faker("en_IN")
Faker.seed(42)

# ------------------------------------------------------------------
# 1. CUSTOMERS
# ------------------------------------------------------------------
N_CUSTOMERS = 4000

cities_states = [
    ("Mumbai", "Maharashtra"), ("Pune", "Maharashtra"), ("Nagpur", "Maharashtra"),
    ("Delhi", "Delhi"), ("Bengaluru", "Karnataka"), ("Mysuru", "Karnataka"),
    ("Hubli", "Karnataka"), ("Chennai", "Tamil Nadu"), ("Coimbatore", "Tamil Nadu"),
    ("Hyderabad", "Telangana"), ("Kolkata", "West Bengal"), ("Ahmedabad", "Gujarat"),
    ("Surat", "Gujarat"), ("Jaipur", "Rajasthan"), ("Lucknow", "Uttar Pradesh"),
    ("Kanpur", "Uttar Pradesh"), ("Nashik", "Maharashtra"), ("Indore", "Madhya Pradesh"),
    ("Bhopal", "Madhya Pradesh"), ("Patna", "Bihar"), ("Vadodara", "Gujarat"),
    ("Ludhiana", "Punjab"), ("Agra", "Uttar Pradesh"), ("Nagercoil", "Tamil Nadu"),
    ("Kochi", "Kerala"), ("Thiruvananthapuram", "Kerala"), ("Chandigarh", "Chandigarh"),
    ("Guwahati", "Assam"), ("Bhubaneswar", "Odisha"), ("Visakhapatnam", "Andhra Pradesh"),
]

segments = ["Consumer", "Corporate", "Home Office", "Small Business"]
segment_weights = [0.55, 0.2, 0.15, 0.1]

customers = []
for i in range(1, N_CUSTOMERS + 1):
    city, state = random.choice(cities_states)
    gender = random.choice(["Male", "Female"])
    name = fake.name_male() if gender == "Male" else fake.name_female()
    age = int(np.clip(np.random.normal(37, 12), 18, 75))
    customers.append({
        "Customer_ID": f"CUST-{i:05d}",
        "Name": name,
        "Age": age,
        "Gender": gender,
        "City": city,
        "State": state,
        "Country": "India",
        "Segment": np.random.choice(segments, p=segment_weights),
    })

customers_df = pd.DataFrame(customers)

# ---- inject dirtiness ----
dirty_idx = customers_df.sample(frac=0.03, random_state=1).index
customers_df.loc[dirty_idx[: len(dirty_idx)//3], "Age"] = np.nan
customers_df.loc[dirty_idx[len(dirty_idx)//3: 2*len(dirty_idx)//3], "City"] = \
    customers_df.loc[dirty_idx[len(dirty_idx)//3: 2*len(dirty_idx)//3], "City"].str.upper()
customers_df.loc[dirty_idx[2*len(dirty_idx)//3:], "Age"] = -5  # invalid negative age
# duplicate a few customers
dupes = customers_df.sample(n=25, random_state=2)
customers_df = pd.concat([customers_df, dupes], ignore_index=True)

customers_df.to_csv("/home/claude/project/data/customers_raw.csv", index=False)

# ------------------------------------------------------------------
# 2. PRODUCTS
# ------------------------------------------------------------------
catalog = {
    "Electronics": {
        "Mobiles": ["Galaxy Smartphone", "Pixel Phone", "OnePlus Nord", "Redmi Note", "iPhone Style"],
        "Laptops": ["UltraBook 14", "Gaming Laptop X", "Chromebook Lite", "Business Notebook"],
        "Accessories": ["Wireless Mouse", "Bluetooth Earbuds", "USB-C Hub", "Power Bank 20000mAh", "Laptop Sleeve"],
        "Audio": ["Soundbar 2.1", "Wireless Headphones", "Portable Speaker", "Smart Home Speaker"],
    },
    "Furniture": {
        "Chairs": ["Ergonomic Office Chair", "Study Chair", "Recliner", "Bar Stool"],
        "Tables": ["Study Table", "Dining Table 4-Seater", "Coffee Table", "Foldable Desk"],
        "Storage": ["Bookshelf", "Wardrobe 3-Door", "Shoe Rack", "Storage Cabinet"],
        "Bedding": ["Queen Mattress", "Bed Frame", "Pillow Set"],
    },
    "Clothing": {
        "Men": ["Cotton T-Shirt", "Formal Shirt", "Denim Jeans", "Casual Jacket"],
        "Women": ["Kurti", "Saree", "Leggings", "Ethnic Dress"],
        "Kids": ["Kids T-Shirt", "School Uniform", "Kids Shoes"],
        "Footwear": ["Running Shoes", "Formal Shoes", "Sandals", "Sneakers"],
    },
    "Home & Kitchen": {
        "Cookware": ["Non-Stick Pan Set", "Pressure Cooker", "Induction Cooktop", "Mixer Grinder"],
        "Appliances": ["Microwave Oven", "Refrigerator 250L", "Washing Machine", "Air Fryer", "Water Purifier"],
        "Decor": ["Wall Clock", "Table Lamp", "Photo Frame Set", "Curtain Set"],
        "Cleaning": ["Vacuum Cleaner", "Mop Set", "Laundry Basket"],
    },
    "Office Supplies": {
        "Stationery": ["Notebook Pack", "Pen Set", "Sticky Notes", "File Organizer"],
        "Printers": ["Inkjet Printer", "Laser Printer", "Printer Ink Cartridge"],
        "Storage": ["File Cabinet", "Desk Organizer"],
    },
    "Sports & Fitness": {
        "Fitness": ["Yoga Mat", "Dumbbell Set", "Resistance Bands", "Treadmill"],
        "Outdoor": ["Cricket Kit", "Badminton Racket Set", "Football", "Cycling Helmet"],
    },
}

products = []
pid = 1
for category, subcats in catalog.items():
    for subcat, items in subcats.items():
        for item in items:
            for variant in range(1, random.randint(3, 6)):  # multiple SKUs per item
                base_cost = {
                    "Electronics": (1500, 45000),
                    "Furniture": (1200, 30000),
                    "Clothing": (200, 3000),
                    "Home & Kitchen": (400, 20000),
                    "Office Supplies": (50, 8000),
                    "Sports & Fitness": (300, 15000),
                }[category]
                cost = round(np.random.uniform(*base_cost), 2)
                margin = np.random.uniform(0.12, 0.55)
                price = round(cost * (1 + margin), 2)
                products.append({
                    "Product_ID": f"PROD-{pid:05d}",
                    "Product_Name": f"{item} {'v'+str(variant) if variant>1 else ''}".strip(),
                    "Category": category,
                    "Sub_Category": subcat,
                    "Cost": cost,
                    "Selling_Price": price,
                })
                pid += 1

products_df = pd.DataFrame(products)
# inject a few negative / zero cost errors and blank names
dirty_p = products_df.sample(frac=0.02, random_state=3).index
products_df.loc[dirty_p[:len(dirty_p)//2], "Cost"] = 0
products_df.loc[dirty_p[len(dirty_p)//2:], "Product_Name"] = products_df.loc[dirty_p[len(dirty_p)//2:], "Product_Name"] + "   "

products_df.to_csv("/home/claude/project/data/products_raw.csv", index=False)

# ------------------------------------------------------------------
# 3. ORDERS
# ------------------------------------------------------------------
N_ORDERS = 72000
start_date = pd.Timestamp("2022-01-01")
end_date = pd.Timestamp("2024-12-31")
date_range_days = (end_date - start_date).days

# seasonality: boost Oct-Dec (festive season in India) and July (mid-year sale)
def sample_date():
    day_offset = int(np.random.beta(2, 2) * date_range_days)
    d = start_date + pd.Timedelta(days=day_offset)
    if random.random() < 0.35:
        # bias toward festive months
        month = np.random.choice([10, 11, 12], p=[0.3, 0.35, 0.35])
        year = np.random.choice([2022, 2023, 2024])
        day = random.randint(1, 28)
        d = pd.Timestamp(year=int(year), month=int(month), day=day)
    return d

regions_map = {
    "Maharashtra": "West", "Gujarat": "West", "Rajasthan": "West",
    "Delhi": "North", "Punjab": "North", "Uttar Pradesh": "North", "Chandigarh": "North",
    "Karnataka": "South", "Tamil Nadu": "South", "Telangana": "South", "Kerala": "South", "Andhra Pradesh": "South",
    "West Bengal": "East", "Bihar": "East", "Odisha": "East", "Assam": "East",
    "Madhya Pradesh": "Central",
}

clean_customers = customers_df.drop_duplicates(subset="Customer_ID").reset_index(drop=True)
clean_customers = clean_customers[clean_customers["Age"].fillna(30) > 0]  # only valid rows sampled from
cust_ids = clean_customers["Customer_ID"].values
cust_state_map = clean_customers.set_index("Customer_ID")["State"].to_dict()

# customer purchase propensity (power law -> some customers buy a lot, most buy little)
propensity = np.random.pareto(2.0, size=len(cust_ids)) + 0.1
propensity = propensity / propensity.sum()

prod_ids = products_df["Product_ID"].values
prod_price_map = products_df.set_index("Product_ID")["Selling_Price"].to_dict()
prod_cost_map = products_df.set_index("Product_ID")["Cost"].to_dict()
prod_pop = np.random.pareto(1.5, size=len(prod_ids)) + 0.1
prod_pop = prod_pop / prod_pop.sum()

orders = []
order_counter = 1
for _ in range(N_ORDERS):
    cust = np.random.choice(cust_ids, p=propensity)
    prod = np.random.choice(prod_ids, p=prod_pop)
    order_date = sample_date()
    qty = np.random.choice([1, 2, 3, 4, 5], p=[0.55, 0.22, 0.12, 0.07, 0.04])
    discount = np.random.choice([0, 0.05, 0.1, 0.15, 0.2, 0.3], p=[0.35, 0.2, 0.2, 0.12, 0.08, 0.05])
    price = prod_price_map[prod]
    cost = prod_cost_map[prod]
    sales = round(price * qty * (1 - discount), 2)
    total_cost = round(cost * qty, 2)
    shipping_cost = round(np.random.uniform(20, 400), 2)
    profit = round(sales - total_cost - shipping_cost, 2)
    state = cust_state_map.get(cust, random.choice(list(regions_map.keys())))
    region = regions_map.get(state, "Central")

    orders.append({
        "Order_ID": f"ORD-{order_counter:06d}",
        "Customer_ID": cust,
        "Product_ID": prod,
        "Order_Date": order_date.strftime("%Y-%m-%d") if random.random() > 0.02 else order_date.strftime("%d/%m/%Y"),
        "Quantity": qty,
        "Discount": discount,
        "Sales": sales,
        "Profit": profit,
        "Shipping_Cost": shipping_cost,
        "Region": region,
    })
    order_counter += 1

orders_df = pd.DataFrame(orders)

# inject dirtiness: duplicates, missing values, outliers, negative profits already possible naturally
dupe_orders = orders_df.sample(n=150, random_state=4)
orders_df = pd.concat([orders_df, dupe_orders], ignore_index=True)

miss_idx = orders_df.sample(frac=0.01, random_state=5).index
orders_df.loc[miss_idx, "Shipping_Cost"] = np.nan

outlier_idx = orders_df.sample(n=40, random_state=6).index
orders_df.loc[outlier_idx, "Sales"] = orders_df.loc[outlier_idx, "Sales"] * 50  # extreme outliers

orders_df.to_csv("/home/claude/project/data/orders_raw.csv", index=False)

print("Customers:", customers_df.shape)
print("Products:", products_df.shape)
print("Orders:", orders_df.shape)
