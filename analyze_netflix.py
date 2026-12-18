import pandas as pd
import numpy as np
import json
import warnings
warnings.filterwarnings("ignore")

# ── 1. LOAD ───────────────────────────────────────────────────────────────────
df = pd.read_csv(r"c:\IBM\netflix_titles.csv")

# ── 2. BASIC SHAPE ────────────────────────────────────────────────────────────
total_titles   = len(df)
total_movies   = int((df["type"] == "Movie").sum())
total_tvshows  = int((df["type"] == "TV Show").sum())

# ── 3. MISSING VALUES ─────────────────────────────────────────────────────────
missing = df.isnull().sum()
missing_pct = (missing / total_titles * 100).round(2)
missing_summary = {col: {"count": int(missing[col]), "pct": float(missing_pct[col])}
                   for col in df.columns if missing[col] > 0}

# ── 4. CLEAN ──────────────────────────────────────────────────────────────────
df["date_added"] = df["date_added"].str.strip()
df["date_added"] = pd.to_datetime(df["date_added"], format="%B %d, %Y", errors="coerce")
df["year_added"] = df["date_added"].dt.year
df["month_added"] = df["date_added"].dt.month_name()

df["director"].fillna("Unknown", inplace=True)
df["cast"].fillna("Unknown", inplace=True)
df["country"].fillna("Unknown", inplace=True)
df["rating"].fillna("Not Rated", inplace=True)

# ── 5. CONTENT TYPE SPLIT ─────────────────────────────────────────────────────
type_split = df["type"].value_counts().to_dict()

# ── 6. TOP COUNTRIES ──────────────────────────────────────────────────────────
country_series = (
    df["country"]
    .str.split(",")
    .explode()
    .str.strip()
    .replace("Unknown", np.nan)
    .dropna()
)
top_countries = country_series.value_counts().head(10).to_dict()

# ── 7. CONTENT ADDED PER YEAR ─────────────────────────────────────────────────
yearly = (
    df[df["year_added"].notna()]
    .groupby(["year_added", "type"])
    .size()
    .unstack(fill_value=0)
    .astype(int)
)
yearly_labels  = [int(y) for y in yearly.index.tolist()]
yearly_movies  = yearly.get("Movie",  pd.Series(dtype=int)).tolist()
yearly_tvshows = yearly.get("TV Show", pd.Series(dtype=int)).tolist()

# ── 8. RATING DISTRIBUTION ────────────────────────────────────────────────────
rating_counts = df["rating"].value_counts().head(10).to_dict()

# ── 9. TOP GENRES ─────────────────────────────────────────────────────────────
genre_series = (
    df["listed_in"]
    .str.split(",")
    .explode()
    .str.strip()
)
top_genres = genre_series.value_counts().head(10).to_dict()

# ── 10. MOVIE DURATION DISTRIBUTION ──────────────────────────────────────────
movies_df = df[df["type"] == "Movie"].copy()
movies_df["minutes"] = (
    movies_df["duration"]
    .str.extract(r"(\d+)")
    .astype(float)
)
movies_df = movies_df[movies_df["minutes"].notna()]

bins   = [0, 30, 60, 90, 120, 150, 180, 300]
labels = ["<30 min", "30-60", "61-90", "91-120", "121-150", "151-180", ">180 min"]
movies_df["dur_bucket"] = pd.cut(movies_df["minutes"], bins=bins, labels=labels)
dur_dist = movies_df["dur_bucket"].value_counts().sort_index().to_dict()
dur_dist = {str(k): int(v) for k, v in dur_dist.items()}

# ── 11. TV SHOW SEASONS DISTRIBUTION ─────────────────────────────────────────
tvshow_df = df[df["type"] == "TV Show"].copy()
tvshow_df["seasons"] = (
    tvshow_df["duration"]
    .str.extract(r"(\d+)")
    .astype(float)
)
tvshow_df = tvshow_df[tvshow_df["seasons"].notna()]
seasons_dist = tvshow_df["seasons"].value_counts().sort_index().head(10).to_dict()
seasons_dist = {str(int(k))+" Season" + ("s" if k > 1 else ""): int(v)
                for k, v in seasons_dist.items()}

# ── 12. RELEASE YEAR DISTRIBUTION ────────────────────────────────────────────
release_dist = (
    df[df["release_year"] >= 2000]
    .groupby(["release_year", "type"])
    .size()
    .unstack(fill_value=0)
    .astype(int)
)
release_labels  = [int(y) for y in release_dist.index.tolist()]
release_movies  = release_dist.get("Movie",  pd.Series(dtype=int)).tolist()
release_tvshows = release_dist.get("TV Show", pd.Series(dtype=int)).tolist()

# ── 13. TOP DIRECTORS ─────────────────────────────────────────────────────────
top_directors = (
    df[df["director"] != "Unknown"]["director"]
    .str.split(",").explode().str.strip()
    .value_counts().head(10).to_dict()
)

# ── 14. MONTH CONTENT ADDED ───────────────────────────────────────────────────
month_order = ["January","February","March","April","May","June",
               "July","August","September","October","November","December"]
month_counts_raw = df["month_added"].value_counts()
month_counts = {m: int(month_counts_raw.get(m, 0)) for m in month_order}

# ── 15. DESCRIPTIVE STATS (movies) ───────────────────────────────────────────
dur_stats = {
    "mean":   round(float(movies_df["minutes"].mean()), 1),
    "median": round(float(movies_df["minutes"].median()), 1),
    "std":    round(float(movies_df["minutes"].std()), 1),
    "min":    int(movies_df["minutes"].min()),
    "max":    int(movies_df["minutes"].max()),
}

# ── 16. BUNDLE ALL RESULTS ───────────────────────────────────────────────────
results = {
    "summary": {
        "total_titles":  total_titles,
        "total_movies":  total_movies,
        "total_tvshows": total_tvshows,
        "year_range":    [int(df["release_year"].min()), int(df["release_year"].max())],
        "countries":     int(country_series.nunique()),
    },
    "missing_summary": missing_summary,
    "type_split":      type_split,
    "top_countries":   top_countries,
    "yearly":          {"labels": yearly_labels,
                        "movies": yearly_movies,
                        "tvshows": yearly_tvshows},
    "rating_counts":   rating_counts,
    "top_genres":      top_genres,
    "dur_dist":        dur_dist,
    "dur_stats":       dur_stats,
    "seasons_dist":    seasons_dist,
    "release":         {"labels": release_labels,
                        "movies": release_movies,
                        "tvshows": release_tvshows},
    "top_directors":   top_directors,
    "month_counts":    month_counts,
}

out_path = r"c:\IBM\netflix_analysis.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("Analysis complete. Results saved to:", out_path)
print(f"  Total titles   : {total_titles}")
print(f"  Movies         : {total_movies}")
print(f"  TV Shows       : {total_tvshows}")
print(f"  Missing fields : {list(missing_summary.keys())}")
print(f"  Avg movie dur  : {dur_stats['mean']} min")
