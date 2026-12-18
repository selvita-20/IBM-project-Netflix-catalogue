import pandas as pd
import numpy as np
import json

df = pd.read_csv(r"c:\IBM\netflix_titles.csv", dtype=str)

# Apply basic cleaning first
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].str.strip()
df['release_year'] = pd.to_numeric(df['release_year'], errors='coerce')

out = {}

# ── 1. release_year (numerical) ───────────────────────────────────────────────
ry = df['release_year'].dropna()
# histogram bins: 1925-2022 by decade groups
bins = list(range(1920, 2025, 5))
counts, edges = np.histogram(ry, bins=bins)
ry_hist = {
    'labels': [f"{int(edges[i])}" for i in range(len(edges)-1)],
    'values': counts.tolist()
}
# boxplot stats
def boxplot_stats(s):
    s = s.dropna()
    q1  = float(np.percentile(s, 25))
    med = float(np.percentile(s, 50))
    q3  = float(np.percentile(s, 75))
    iqr = q3 - q1
    lo  = float(s[s >= q1 - 1.5*iqr].min())
    hi  = float(s[s <= q3 + 1.5*iqr].max())
    outliers = s[(s < lo) | (s > hi)].tolist()
    return {'min':lo,'q1':q1,'median':med,'q3':q3,'max':hi,
            'outlier_count':len(outliers),'mean':float(s.mean())}

out['release_year'] = {
    'hist': ry_hist,
    'box': boxplot_stats(ry),
    'type': 'numerical',
    'description': 'Year the content was originally released'
}

# ── 2. Movie duration (minutes) ───────────────────────────────────────────────
movies = df[df['type']=='Movie'].copy()
movies['minutes'] = movies['duration'].str.extract(r'(\d+)').astype(float)
mins = movies['minutes'].dropna()
bins2 = list(range(0, 330, 15))
counts2, edges2 = np.histogram(mins, bins=bins2)
out['movie_duration'] = {
    'hist': {
        'labels': [f"{int(edges2[i])}" for i in range(len(edges2)-1)],
        'values': counts2.tolist()
    },
    'box': boxplot_stats(mins),
    'type': 'numerical',
    'description': 'Movie runtime in minutes'
}

# ── 3. TV Show seasons ────────────────────────────────────────────────────────
tvs = df[df['type']=='TV Show'].copy()
tvs['seasons'] = tvs['duration'].str.extract(r'(\d+)').astype(float)
seas = tvs['seasons'].dropna()
bins3 = list(range(0, int(seas.max())+2, 1))
counts3, edges3 = np.histogram(seas, bins=bins3)
out['tv_seasons'] = {
    'hist': {
        'labels': [str(int(edges3[i])) for i in range(len(edges3)-1)],
        'values': counts3.tolist()
    },
    'box': boxplot_stats(seas),
    'type': 'numerical',
    'description': 'Number of seasons for TV Shows'
}

# ── 4. type (categorical) ─────────────────────────────────────────────────────
type_vc = df['type'].value_counts()
out['type'] = {
    'labels': type_vc.index.tolist(),
    'values': type_vc.values.tolist(),
    'type': 'categorical',
    'unique': int(df['type'].nunique()),
    'description': 'Content type: Movie or TV Show'
}

# ── 5. rating (categorical) ───────────────────────────────────────────────────
rat_vc = df['rating'].fillna('Not Rated').replace('UR','NR').value_counts()
out['rating'] = {
    'labels': rat_vc.index.tolist(),
    'values': rat_vc.values.tolist(),
    'type': 'categorical',
    'unique': int(df['rating'].nunique()),
    'description': 'Content maturity rating'
}

# ── 6. country (top 15) ───────────────────────────────────────────────────────
country_exp = df['country'].dropna().str.split(',').explode().str.strip()
country_vc = country_exp.value_counts().head(15)
out['country'] = {
    'labels': country_vc.index.tolist(),
    'values': country_vc.values.tolist(),
    'type': 'categorical',
    'unique': int(country_exp.nunique()),
    'description': 'Country of production (multi-valued)'
}

# ── 7. listed_in / genre (top 15) ─────────────────────────────────────────────
genre_exp = df['listed_in'].dropna().str.split(',').explode().str.strip()
genre_vc = genre_exp.value_counts().head(15)
out['genre'] = {
    'labels': genre_vc.index.tolist(),
    'values': genre_vc.values.tolist(),
    'type': 'categorical',
    'unique': int(genre_exp.nunique()),
    'description': 'Genre tags (multi-valued)'
}

# ── 8. date_added — month distribution ───────────────────────────────────────
dates = pd.to_datetime(df['date_added'], format='%B %d, %Y', errors='coerce')
month_vc = dates.dt.month.value_counts().sort_index()
month_names = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
out['month_added'] = {
    'labels': month_names,
    'values': [int(month_vc.get(i, 0)) for i in range(1,13)],
    'type': 'categorical',
    'description': 'Month titles were added to Netflix'
}

# ── 9. year_added ─────────────────────────────────────────────────────────────
year_added = dates.dt.year.dropna()
ya_vc = year_added.value_counts().sort_index()
out['year_added'] = {
    'labels': [int(x) for x in ya_vc.index.tolist()],
    'values': [int(x) for x in ya_vc.values.tolist()],
    'type': 'numerical',
    'box': boxplot_stats(year_added),
    'description': 'Year titles were added to Netflix'
}

# ── 10. director (top 15, excluding unknown/null) ─────────────────────────────
dir_exp = df['director'].dropna()
dir_exp = dir_exp[dir_exp.str.strip() != '']
dir_vc = dir_exp.str.split(',').explode().str.strip()
dir_vc = dir_vc[dir_vc != ''].value_counts().head(15)
out['director'] = {
    'labels': dir_vc.index.tolist(),
    'values': dir_vc.values.tolist(),
    'type': 'categorical',
    'unique': int(dir_exp.nunique()),
    'missing': int(df['director'].isna().sum()),
    'description': 'Director name (top 15 by frequency)'
}

with open(r"c:\IBM\distribution_data.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)

print("Done. Keys:", list(out.keys()))
print("release_year box:", out['release_year']['box'])
print("movie_duration box:", out['movie_duration']['box'])
print("tv_seasons box:", out['tv_seasons']['box'])
print("year_added box:", out['year_added']['box'])
print("Genres unique:", out['genre']['unique'])
print("Countries unique:", out['country']['unique'])
