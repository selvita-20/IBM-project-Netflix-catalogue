import pandas as pd
import numpy as np
import json, re

df = pd.read_csv(r"c:\IBM\netflix_titles.csv")

report = {}

# ── 1. SHAPE ─────────────────────────────────────────────────────────────────
report["shape"] = {"rows": len(df), "cols": len(df.columns)}

# ── 2. MISSING VALUES ─────────────────────────────────────────────────────────
missing = df.isnull().sum()
report["missing_before"] = {col: int(missing[col]) for col in df.columns}

# ── 3. DUPLICATE ROWS ─────────────────────────────────────────────────────────
dupes_full = int(df.duplicated().sum())
dupes_show_id = int(df["show_id"].duplicated().sum())
dupes_title_type = int(df.duplicated(subset=["title","type"]).sum())
report["duplicates"] = {
    "full_rows": dupes_full,
    "show_id": dupes_show_id,
    "title_type": dupes_title_type
}

# ── 4. WHITESPACE / LEADING-TRAILING SPACES ───────────────────────────────────
ws_issues = {}
for col in ["title","director","cast","country","rating","duration","listed_in"]:
    series = df[col].dropna()
    n = int((series != series.str.strip()).sum())
    if n > 0:
        ws_issues[col] = n
report["whitespace_issues"] = ws_issues

# ── 5. MIXED-CASE INCONSISTENCIES ─────────────────────────────────────────────
# Check 'type' column — should be only 'Movie' / 'TV Show'
type_vals = df["type"].value_counts().to_dict()
report["type_values"] = {str(k): int(v) for k, v in type_vals.items()}

# Check 'rating' column — look for non-standard entries
rating_vals = df["rating"].value_counts(dropna=False).to_dict()
report["rating_values"] = {str(k): int(v) for k, v in rating_vals.items()}

# ── 6. INVALID RELEASE YEARS ──────────────────────────────────────────────────
invalid_years = df[(df["release_year"] < 1900) | (df["release_year"] > 2022)]
report["invalid_years"] = {
    "count": len(invalid_years),
    "sample": invalid_years[["show_id","title","release_year"]].head(5).to_dict("records")
}

# ── 7. BAD DATE_ADDED FORMAT ──────────────────────────────────────────────────
dates_parsed = pd.to_datetime(df["date_added"].str.strip(), format="%B %d, %Y", errors="coerce")
bad_dates = int(dates_parsed.isna().sum() - df["date_added"].isna().sum())
report["bad_date_format"] = bad_dates

# ── 8. DURATION ANOMALIES ─────────────────────────────────────────────────────
movies = df[df["type"]=="Movie"]["duration"].dropna()
tv     = df[df["type"]=="TV Show"]["duration"].dropna()
# Movies should contain 'min', TV Shows should contain 'Season'
bad_movie_dur  = int((~movies.str.contains("min", na=False)).sum())
bad_tv_dur     = int((~tv.str.contains("Season", na=False)).sum())
# Zero-minute movies
zero_min = df[df["type"]=="Movie"]["duration"].str.extract(r"(\d+)").astype(float)
zero_dur = int((zero_min[0] == 0).sum()) if not zero_min.empty else 0
report["duration_anomalies"] = {
    "movies_missing_min": bad_movie_dur,
    "tv_missing_season": bad_tv_dur,
    "zero_min_movies": zero_dur
}

# ── 9. RATING ANOMALIES ───────────────────────────────────────────────────────
valid_ratings = {"G","PG","PG-13","R","NC-17","TV-Y","TV-Y7","TV-Y7-FV",
                 "TV-G","TV-PG","TV-14","TV-MA","NR","UR","Not Rated"}
bad_ratings = df[~df["rating"].isin(valid_ratings) & df["rating"].notna()]
report["bad_ratings"] = {
    "count": len(bad_ratings),
    "values": bad_ratings["rating"].value_counts().to_dict()
}

# ── 10. SHOW_ID FORMAT ────────────────────────────────────────────────────────
# Should be s + integer
bad_id = df[~df["show_id"].str.match(r"^s\d+$", na=False)]
report["bad_show_id"] = int(len(bad_id))

# ══════════════════════════════════════════════════════════════════════════════
# APPLY CLEANING
# ══════════════════════════════════════════════════════════════════════════════
df_clean = df.copy()

# C1. Strip whitespace from string columns
str_cols = df_clean.select_dtypes("object").columns
for col in str_cols:
    df_clean[col] = df_clean[col].str.strip()
c1_fixed = sum(ws_issues.values()) if ws_issues else 0

# C2. Fix known bad ratings — 'UR' → 'NR', duration-leaked ratings
# Some rows have duration value in rating column (data entry error)
leaked = df_clean[df_clean["rating"].isin(["74 min","84 min","66 min","UR"])].copy()
# 'UR' (Unrated) → standardise to 'NR'
df_clean.loc[df_clean["rating"]=="UR","rating"] = "NR"
c2_ur = int((df["rating"]=="UR").sum())
# Duration-in-rating: move value to duration, set rating to NaN
dur_in_rating_mask = df_clean["rating"].str.contains(r"^\d+ min$", na=False)
c2_dur = int(dur_in_rating_mask.sum())
if c2_dur > 0:
    df_clean.loc[dur_in_rating_mask, "duration"] = df_clean.loc[dur_in_rating_mask, "rating"]
    df_clean.loc[dur_in_rating_mask, "rating"] = np.nan

# C3. Fill missing values
df_clean["director"].fillna("Unknown", inplace=True)
df_clean["cast"].fillna("Unknown", inplace=True)
df_clean["country"].fillna("Unknown", inplace=True)
df_clean["rating"].fillna("Not Rated", inplace=True)
c3_filled = int(missing["director"]) + int(missing["cast"]) + int(missing["country"]) + int(missing["rating"])

# C4. Standardise date_added
df_clean["date_added"] = pd.to_datetime(df_clean["date_added"], format="%B %d, %Y", errors="coerce")
df_clean["date_added"] = df_clean["date_added"].dt.strftime("%Y-%m-%d")

# ── POST-CLEAN MISSING ────────────────────────────────────────────────────────
missing_after = df_clean.isnull().sum()
report["missing_after"] = {col: int(missing_after[col]) for col in df_clean.columns}

# ── CLEANING SUMMARY ─────────────────────────────────────────────────────────
report["cleaning_summary"] = [
    {"id":"C1","action":"Strip whitespace","col":"All string columns",
     "fixed": c1_fixed,"before":f"{c1_fixed} cells had leading/trailing spaces","after":"All string values trimmed"},
    {"id":"C2a","action":"Standardise UR → NR","col":"rating",
     "fixed":c2_ur,"before":f"{c2_ur} rows used 'UR' (Unrated)","after":"Reclassified to 'NR' (Not Rated)"},
    {"id":"C2b","action":"Fix duration-in-rating","col":"rating / duration",
     "fixed":c2_dur,"before":f"{c2_dur} rows had duration value mis-entered in rating column","after":"Duration moved to correct column, rating set to null"},
    {"id":"C3","action":"Fill missing values","col":"director, cast, country, rating",
     "fixed":c3_filled,"before":f"{c3_filled} null values across 4 columns","after":"Filled with 'Unknown' / 'Not Rated'"},
    {"id":"C4","action":"Standardise date format","col":"date_added",
     "fixed": int(df_clean["date_added"].notna().sum()),
     "before":"Free-text format: 'September 25, 2021'","after":"ISO format: '2021-09-25'"},
]

out_path = r"c:\IBM\cleaning_report.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, default=str)

print("=== DATA CLEANING REPORT ===")
print(f"Shape: {report['shape']}")
print(f"Duplicates (full rows): {dupes_full}")
print(f"Duplicates (show_id): {dupes_show_id}")
print(f"Duplicates (title+type): {dupes_title_type}")
print(f"Whitespace issues: {ws_issues}")
print(f"Bad dates: {bad_dates}")
print(f"Duration anomalies: {report['duration_anomalies']}")
print(f"Bad ratings: {report['bad_ratings']}")
print(f"Bad show_id: {report['bad_show_id']}")
print(f"UR ratings fixed: {c2_ur}")
print(f"Duration-in-rating fixed: {c2_dur}")
print(f"Missing filled: {c3_filled}")
print(f"\nReport saved to: {out_path}")
