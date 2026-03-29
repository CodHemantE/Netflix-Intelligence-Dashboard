from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pickle
import pandas as pd
import numpy as np
import os
import redis
import json
import sys
from typing import Optional, List

# Ensure src can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.models import get_cf_recommendations

app = FastAPI(title="Netflix Recommendations API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup Cache
try:
    cache = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    cache.ping()
    CACHE_ENABLED = True
    print("Redis cache connected successfully.")
except BaseException:
    print("Redis not available. Using in-memory fallback cache.")
    cache = {}
    CACHE_ENABLED = False

kmeans_model = None
cf_structures = None
df_cleaned = None

# Mood to genre mapping
MOOD_MAP = {
    "feel-good": ["comedies", "children & family movies", "tv comedies", "family movies"],
    "thrilling": ["thrillers", "crime tv shows", "tv thrillers", "horror movies", "tv action & adventure", "action & adventure"],
    "romantic": ["romantic movies", "romantic tv shows", "romantic comedies"],
    "mind-bending": ["sci-fi & fantasy", "documentaries", "docuseries", "science & nature tv"],
    "international": ["international movies", "international tv shows", "british tv shows", "korean tv shows", "spanish-language tv shows"],
    "emotional": ["dramas", "tv dramas", "independent movies", "classic movies"],
}

def _clean_display(val):
    """Replace 'unknown' fill values with 'Not Available' for display."""
    if isinstance(val, str) and val.strip().lower() == "unknown":
        return "Not Available"
    return val

def _clean_record(record: dict) -> dict:
    """Clean a single record dict for display."""
    for key in ["director", "cast", "country"]:
        if key in record:
            record[key] = _clean_display(record[key])
    # Title case the title
    if "title" in record and isinstance(record["title"], str):
        record["title"] = record["title"].title()
    if "listed_in" in record and isinstance(record["listed_in"], str):
        record["listed_in"] = record["listed_in"].title()
    return record

def _clean_records(records: list) -> list:
    return [_clean_record(r) for r in records]


@app.on_event("startup")
def load_models():
    global kmeans_model, cf_structures, df_cleaned

    kmeans_path = os.path.join('models', 'kmeans_model.pkl')
    cf_path = os.path.join('models', 'cf_structures.pkl')
    df_path = os.path.join('data', 'processed', 'netflix_cleaned.csv')

    if os.path.exists(kmeans_path):
        with open(kmeans_path, 'rb') as f:
            kmeans_model = pickle.load(f)

    if os.path.exists(cf_path):
        with open(cf_path, 'rb') as f:
            cf_structures = pickle.load(f)

    if os.path.exists(df_path):
        df_cleaned = pd.read_csv(df_path)


@app.get("/")
def read_root():
    return {"status": "Netflix Dashboard API is running"}


@app.get("/search")
def search_shows(q: str = Query(..., min_length=1), limit: int = 20):
    """Search shows by title (fuzzy substring match)."""
    if df_cleaned is None:
        raise HTTPException(status_code=500, detail="Data not loaded")

    query = q.lower().strip()
    mask = df_cleaned['title'].astype(str).str.contains(query, case=False, na=False)
    results = df_cleaned[mask].head(limit)
    return {
        "query": q,
        "count": len(results),
        "results": _clean_records(results.to_dict('records'))
    }


@app.get("/show/{show_id}")
def get_show(show_id: str):
    """Get full details for a single show."""
    if df_cleaned is None:
        raise HTTPException(status_code=500, detail="Data not loaded")

    show = df_cleaned[df_cleaned['show_id'] == show_id]
    if show.empty:
        raise HTTPException(status_code=404, detail="Show not found")
    return _clean_record(show.iloc[0].to_dict())


@app.get("/genres")
def get_genres():
    """Return list of all unique genres with counts."""
    if df_cleaned is None:
        raise HTTPException(status_code=500, detail="Data not loaded")

    all_genres = {}
    for genres_str in df_cleaned['listed_in'].dropna():
        for g in str(genres_str).split(', '):
            g = g.strip()
            if g:
                all_genres[g] = all_genres.get(g, 0) + 1

    sorted_genres = sorted(all_genres.items(), key=lambda x: x[1], reverse=True)
    return {"genres": [{"name": g.title(), "key": g, "count": c} for g, c in sorted_genres]}


@app.get("/genres/{genre}")
def get_genre_shows(genre: str, limit: int = 50):
    """Filter shows by genre."""
    if df_cleaned is None:
        raise HTTPException(status_code=500, detail="Data not loaded")

    genre_lower = genre.lower().strip()
    mask = df_cleaned['listed_in'].astype(str).str.contains(genre_lower, case=False, na=False)
    results = df_cleaned[mask].head(limit)
    return {
        "genre": genre.title(),
        "count": len(results),
        "results": _clean_records(results.to_dict('records'))
    }


@app.get("/moods/{mood}")
def get_mood_shows(mood: str, limit: int = 30):
    """Get shows matching a mood category."""
    mood_key = mood.lower().strip()
    if mood_key not in MOOD_MAP:
        raise HTTPException(status_code=404, detail=f"Unknown mood. Available: {list(MOOD_MAP.keys())}")

    if df_cleaned is None:
        raise HTTPException(status_code=500, detail="Data not loaded")

    genre_keywords = MOOD_MAP[mood_key]
    mask = df_cleaned['listed_in'].astype(str).apply(
        lambda x: any(kw in x.lower() for kw in genre_keywords)
    )
    results = df_cleaned[mask].sample(n=min(limit, mask.sum()), random_state=None) if mask.sum() > 0 else df_cleaned[mask]
    return {
        "mood": mood_key,
        "matching_genres": [g.title() for g in genre_keywords],
        "count": len(results),
        "results": _clean_records(results.to_dict('records'))
    }


@app.get("/moods")
def list_moods():
    """List all available mood categories."""
    mood_info = []
    emojis = {
        "feel-good": "😂", "thrilling": "😱", "romantic": "💕",
        "mind-bending": "🧠", "international": "🌍", "emotional": "😢"
    }
    for mood, genres in MOOD_MAP.items():
        mood_info.append({
            "key": mood,
            "label": mood.replace("-", " ").title(),
            "emoji": emojis.get(mood, "🎬"),
            "genres": [g.title() for g in genres]
        })
    return {"moods": mood_info}


@app.get("/cluster/stats")
def get_cluster_stats():
    """Return cluster distribution for visualization."""
    if df_cleaned is None or 'cluster_id' not in df_cleaned.columns:
        raise HTTPException(status_code=500, detail="Cluster data not available")

    stats = df_cleaned.groupby('cluster_id').agg(
        count=('show_id', 'count'),
        top_genres=('listed_in', lambda x: ', '.join(
            pd.Series([g.strip() for genres in x.dropna() for g in str(genres).split(',')]).value_counts().head(3).index.tolist()
        ))
    ).reset_index()

    return {
        "total_clusters": len(stats),
        "clusters": stats.to_dict('records')
    }


@app.get("/cluster/{cluster_id}")
def get_cluster(cluster_id: int, limit: int = 30):
    if df_cleaned is None or 'cluster_id' not in df_cleaned.columns:
        raise HTTPException(status_code=500, detail="Clusters data not available")

    cluster_items = df_cleaned[df_cleaned['cluster_id'] == cluster_id].head(limit)
    return {
        "cluster_id": int(cluster_id),
        "count": len(cluster_items),
        "items": _clean_records(cluster_items.to_dict('records'))
    }


@app.get("/recommendations/{user_id}")
def get_recommendations(user_id: int):
    cache_key = f"rec_user_{user_id}"
    if CACHE_ENABLED:
        try:
            cached = cache.get(cache_key)
            if cached:
                return json.loads(cached)
        except:
            pass
    else:
        if cache_key in cache:
            return cache[cache_key]

    if cf_structures is None:
        raise HTTPException(status_code=500, detail="Recommendation model not loaded")

    recs = get_cf_recommendations(user_id, cf_structures, top_n=10)

    if df_cleaned is not None and len(recs) > 0:
        recommended_details = _clean_records(df_cleaned[df_cleaned['show_id'].isin(recs)].to_dict('records'))
    else:
        recommended_details = [{"show_id": s_id, "title": f"Unknown {s_id}"} for s_id in recs]

    response = {
        "user_id": user_id,
        "recommendation_count": len(recs),
        "recommendations": recommended_details
    }

    if CACHE_ENABLED:
        try:
            cache.setex(cache_key, 300, json.dumps(response))
        except:
            pass
    else:
        cache[cache_key] = response

    return response


@app.get("/analytics")
def get_analytics():
    """Return analytics data for dashboard charts."""
    if df_cleaned is None:
        raise HTTPException(status_code=500, detail="Data not loaded")

    # Content type distribution
    type_dist = df_cleaned['type'].value_counts().to_dict()

    # Top genres
    all_genres = {}
    for genres_str in df_cleaned['listed_in'].dropna():
        for g in str(genres_str).split(', '):
            g = g.strip().title()
            if g:
                all_genres[g] = all_genres.get(g, 0) + 1
    top_genres = dict(sorted(all_genres.items(), key=lambda x: x[1], reverse=True)[:15])

    # Year trends
    year_counts = df_cleaned['release_year'].value_counts().sort_index().tail(20).to_dict()

    # Rating distribution
    rating_dist = df_cleaned['rating'].value_counts().to_dict()

    # Country distribution
    country_counts = {}
    for c in df_cleaned['country'].dropna():
        for country in str(c).split(', '):
            country = country.strip().title()
            if country and country.lower() != "unknown":
                country_counts[country] = country_counts.get(country, 0) + 1
    top_countries = dict(sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:10])

    return {
        "total_titles": len(df_cleaned),
        "type_distribution": type_dist,
        "top_genres": top_genres,
        "year_trends": year_counts,
        "rating_distribution": rating_dist,
        "top_countries": top_countries,
    }
