import pandas as pd
import numpy as np
import json
from scipy import stats

df = pd.read_csv(r"c:\IBM\netflix_titles.csv", dtype=str)

# Basic cleaning
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].str.strip()
df['release_year'] = pd.to_numeric(df['release_year'], errors='coerce')

# Fix bad ratings
df.loc[df['rating'].isin(['74 min','84 min','66 min']), 'rating'] = np.nan
df['rating'] = df['rating'].replace('UR','NR').fillna('Not Rated')

# Parse date
df['date_added'] = pd.to_datetime(df['date_added'], format='%B %d, %Y', errors='coerce')
df['year_added']  = df['date_added'].dt.year
df['month_added'] = df['date_added'].dt.month

# Extract numeric duration
df['minutes'] = np.where(df['type']=='Movie',
    df['duration'].str.extract(r'(\d+)')[0].astype(float), np.nan)
df['seasons'] = np.where(df['type']=='TV Show',
    df['duration'].str.extract(r'(\d+)')[0].astype(float), np.nan)

out = {}

# ══════════════════════════════════════════════════════════════════════════════
# 1. TYPE vs RATING  (heatmap counts)
# ══════════════════════════════════════════════════════════════════════════════
rating_order = ['TV-Y','TV-Y7','TV-Y7-FV','TV-G','G','PG','PG-13','TV-PG','TV-14','TV-MA','R','NR','Not Rated','NC-17']
ct = pd.crosstab(df['type'], df['rating'])
# keep only valid ratings
valid = [r for r in rating_order if r in ct.columns]
ct = ct[valid]
out['type_vs_rating'] = {
    'rows': ct.index.tolist(),
    'cols': valid,
    'data': ct.values.tolist()
}

# ══════════════════════════════════════════════════════════════════════════════
# 2. TYPE vs YEAR_ADDED  (line chart: movies and shows added per year)
# ══════════════════════════════════════════════════════════════════════════════
ya = df[df['year_added'].notna()].groupby(['year_added','type']).size().unstack(fill_value=0)
out['type_vs_year_added'] = {
    'years': [int(x) for x in ya.index],
    'movies': ya.get('Movie', pd.Series(dtype=int)).tolist(),
    'tvshows': ya.get('TV Show', pd.Series(dtype=int)).tolist()
}

# ══════════════════════════════════════════════════════════════════════════════
# 3. RELEASE_YEAR vs DURATION (scatter sample — 500 movies)
# ══════════════════════════════════════════════════════════════════════════════
sc = df[df['type']=='Movie'][['release_year','minutes']].dropna()
sc = sc[(sc['minutes']>0) & (sc['release_year']>=1980)]
# bin by decade + compute mean duration
sc['decade'] = (sc['release_year'] // 5) * 5
decade_avg = sc.groupby('decade')['minutes'].agg(['mean','count']).reset_index()
decade_avg.columns = ['decade','mean_min','count']
out['year_vs_duration'] = {
    'decades': decade_avg['decade'].tolist(),
    'mean_min': [round(x,1) for x in decade_avg['mean_min'].tolist()],
    'counts': decade_avg['count'].tolist()
}
# Pearson r
r, p = stats.pearsonr(sc['release_year'], sc['minutes'])
out['year_duration_corr'] = {'r': round(r,4), 'p': round(p,6)}

# ══════════════════════════════════════════════════════════════════════════════
# 4. RATING vs DURATION (box per rating — movies only)
# ══════════════════════════════════════════════════════════════════════════════
rating_dur = df[df['type']=='Movie'][['rating','minutes']].dropna()
top_ratings = rating_dur['rating'].value_counts().head(8).index.tolist()
rating_dur = rating_dur[rating_dur['rating'].isin(top_ratings)]
def bpstats(s):
    s = s.dropna()
    q1 = float(np.percentile(s,25)); q3 = float(np.percentile(s,75))
    iqr = q3 - q1
    lo = float(s[s>=q1-1.5*iqr].min()); hi = float(s[s<=q3+1.5*iqr].max())
    return [round(lo,1), round(q1,1), round(float(np.median(s)),1), round(q3,1), round(hi,1)]
bp_data = []
bp_labels = []
for r in top_ratings:
    bp_labels.append(r)
    bp_data.append(bpstats(rating_dur[rating_dur['rating']==r]['minutes']))
out['rating_vs_duration'] = {'labels': bp_labels, 'data': bp_data}

# ══════════════════════════════════════════════════════════════════════════════
# 5. COUNTRY vs TYPE  (stacked bar — top 10 countries)
# ══════════════════════════════════════════════════════════════════════════════
df_exp = df.copy()
df_exp['country_1'] = df_exp['country'].str.split(',').str[0].str.strip()
top10_countries = df_exp['country_1'].value_counts().head(10).index.tolist()
ct2 = df_exp[df_exp['country_1'].isin(top10_countries)].groupby(['country_1','type']).size().unstack(fill_value=0)
ct2 = ct2.loc[[c for c in top10_countries if c in ct2.index]]
out['country_vs_type'] = {
    'countries': ct2.index.tolist(),
    'movies':  ct2.get('Movie',  pd.Series(dtype=int, index=ct2.index)).tolist(),
    'tvshows': ct2.get('TV Show', pd.Series(dtype=int, index=ct2.index)).tolist()
}

# ══════════════════════════════════════════════════════════════════════════════
# 6. RATING vs TYPE  (grouped bar)
# ══════════════════════════════════════════════════════════════════════════════
rt = df.groupby(['rating','type']).size().unstack(fill_value=0)
top_r = df['rating'].value_counts().head(10).index
rt = rt.loc[[r for r in top_r if r in rt.index]]
out['rating_vs_type'] = {
    'ratings': rt.index.tolist(),
    'movies':  rt.get('Movie',  pd.Series(dtype=int, index=rt.index)).tolist(),
    'tvshows': rt.get('TV Show', pd.Series(dtype=int, index=rt.index)).tolist()
}

# ══════════════════════════════════════════════════════════════════════════════
# 7. RELEASE_YEAR vs YEAR_ADDED  (avg gap: year added - release year)
# ══════════════════════════════════════════════════════════════════════════════
df['gap'] = df['year_added'] - df['release_year']
gap_by_year = df[df['year_added'].notna() & df['release_year'].notna()]
gap_avg = gap_by_year.groupby('year_added')['gap'].median().reset_index()
out['release_vs_added_gap'] = {
    'years': [int(x) for x in gap_avg['year_added'].tolist()],
    'median_gap': [round(float(x),1) for x in gap_avg['gap'].tolist()]
}

# ══════════════════════════════════════════════════════════════════════════════
# 8. GENRE vs TYPE  (top 10 genres, split movie/tv)
# ══════════════════════════════════════════════════════════════════════════════
genre_exp = df[['listed_in','type']].copy()
genre_exp = genre_exp.assign(genre=genre_exp['listed_in'].str.split(',')).explode('genre')
genre_exp['genre'] = genre_exp['genre'].str.strip()
top_genres = genre_exp['genre'].value_counts().head(10).index.tolist()
gct = genre_exp[genre_exp['genre'].isin(top_genres)].groupby(['genre','type']).size().unstack(fill_value=0)
gct = gct.loc[[g for g in top_genres if g in gct.index]]
out['genre_vs_type'] = {
    'genres': gct.index.tolist(),
    'movies':  gct.get('Movie',  pd.Series(dtype=int, index=gct.index)).tolist(),
    'tvshows': gct.get('TV Show', pd.Series(dtype=int, index=gct.index)).tolist()
}

# ══════════════════════════════════════════════════════════════════════════════
# 9. MONTH_ADDED vs TYPE
# ══════════════════════════════════════════════════════════════════════════════
month_type = df[df['month_added'].notna()].groupby(['month_added','type']).size().unstack(fill_value=0)
month_names = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
out['month_vs_type'] = {
    'months': month_names,
    'movies':  [int(month_type.get('Movie', pd.Series(dtype=int)).get(i,0)) for i in range(1,13)],
    'tvshows': [int(month_type.get('TV Show', pd.Series(dtype=int)).get(i,0)) for i in range(1,13)]
}

# ══════════════════════════════════════════════════════════════════════════════
# 10. Numerical Correlation matrix  (release_year, minutes, seasons, year_added)
# ══════════════════════════════════════════════════════════════════════════════
num_df = df[['release_year','year_added','minutes','seasons']].copy()
corr = num_df.corr(method='pearson').round(3)
labels = ['release_year','year_added','duration(min)','seasons']
corr.index = labels; corr.columns = labels
out['num_corr_matrix'] = {
    'labels': labels,
    'matrix': corr.values.tolist()
}

with open(r"c:\IBM\correlation_data.json","w",encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)

print("Done. Keys:", list(out.keys()))
print("Year-Duration r =", out['year_duration_corr'])
print("Corr matrix:\n", corr)
print("Country vs Type:\n", out['country_vs_type'])
print("Genre vs Type (movies):", out['genre_vs_type']['movies'][:5])
