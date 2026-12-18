import pandas as pd
import json

df = pd.read_csv(r"c:\IBM\netflix_titles.csv", dtype=str).fillna('')
# export ALL rows as JSON array — we'll embed top 20 visible + rest in JS
rows = df.values.tolist()
with open(r"c:\IBM\netflix_rows.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False)
print(f"Exported {len(rows)} rows")
print("First row sample:", rows[0][:4])
