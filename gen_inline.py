import pandas as pd
import json

df = pd.read_csv(r"c:\IBM\netflix_titles.csv", dtype=str).fillna('')
rows = df.values.tolist()
# Output first 20 rows as a JS variable assignment
snippet = "var INLINE_ROWS = " + json.dumps(rows[:20], ensure_ascii=False) + ";"
with open(r"c:\IBM\inline_rows.js", "w", encoding="utf-8") as f:
    f.write(snippet)
print("Done. First row:", rows[0][:3])
