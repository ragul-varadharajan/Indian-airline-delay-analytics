"""Load raw CSVs into SQLite, run the SQL cleaning, export clean tables."""
import sqlite3, pathlib, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
db = sqlite3.connect(root / "data" / "aviation.db")
for table, f in [("raw_report_card", "report-card.csv"), ("raw_airlines", "airlines.csv")]:
    pd.read_csv(root / "data" / "raw" / f, dtype=str).to_sql(table, db, index=False, if_exists="replace")
db.executescript((root / "sql" / "01_clean.sql").read_text())
for t in ["airline_month", "airport_month", "delay_reason"]:
    d = pd.read_sql(f"SELECT * FROM {t} ORDER BY 1,2", db)
    d.to_csv(root / "data" / "clean" / f"{t}.csv", index=False)
    print(t, d.shape, "duplicates:", d.duplicated(d.columns[:3 if t=='airport_month' else 2].tolist()).sum())
for q in (root / "sql" / "02_analysis.sql").read_text().split(";"):
    if q.strip():
        print(pd.read_sql(q, db).to_string(index=False), "\n")
