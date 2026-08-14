import sqlite3
import pandas as pd
import re

DB = "/home/claude/project/outputs/retail.db"
SQL_FILE = "/home/claude/project/sql/phase4_sql_analysis.sql"
OUT = "/home/claude/project/outputs/phase4_sql_results.txt"

conn = sqlite3.connect(DB)

with open(SQL_FILE) as f:
    content = f.read()

# split into statements, keeping the preceding comment (query title) with each
blocks = re.split(r'\n(?=-- Q\d+\.)', content)
results = []
for block in blocks:
    m = re.match(r'-- (Q\d+\..*)', block.strip())
    if not m:
        continue
    title = m.group(1).strip()
    sql = "\n".join(line for line in block.split("\n") if not line.strip().startswith("--"))
    sql = sql.strip().rstrip(";")
    if not sql:
        continue
    try:
        df = pd.read_sql_query(sql, conn)
        results.append((title, df))
    except Exception as e:
        results.append((title, f"ERROR: {e}"))

with open(OUT, "w") as f:
    f.write("PHASE 4 — SQL ANALYSIS RESULTS\n")
    f.write("="*70 + "\n\n")
    for title, df in results:
        f.write(title + "\n" + "-"*len(title) + "\n")
        if isinstance(df, pd.DataFrame):
            f.write(df.head(15).to_string(index=False))
        else:
            f.write(str(df))
        f.write("\n\n")

print(f"Executed {len(results)} queries. Results saved to {OUT}")
conn.close()
