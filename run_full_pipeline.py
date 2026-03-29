import sys, os, traceback

# Ensure correct working directory
BASE = r'c:\Users\Acer\OneDrive\Desktop\netflix intelligence dashboards'
os.chdir(BASE)
sys.path.insert(0, BASE)

LOG_FILE = os.path.join(BASE, 'pipeline_log.txt')
log = open(LOG_FILE, 'w', encoding='utf-8')

def lp(msg):
    print(msg, flush=True)
    log.write(msg + '\n')
    log.flush()

try:
    # Step 1: ETL
    lp("=== Step 1: ETL ===")
    raw_path = os.path.join('data', 'raw', 'netflix_titles.csv')
    cleaned_path = os.path.join('data', 'processed', 'netflix_cleaned.csv')
    
    if not os.path.exists(raw_path):
        lp(f"ERROR: Raw data not found at {raw_path}")
        sys.exit(1)
    
    import pandas as pd
    lp(f"Reading {raw_path}...")
    df = pd.read_csv(raw_path)
    lp(f"  Loaded {len(df)} rows")
    
    df['director'] = df['director'].fillna('Unknown')
    df['cast'] = df['cast'].fillna('Unknown')
    df['country'] = df['country'].fillna('Unknown')
    df['date_added'] = df.groupby('release_year')['date_added'].transform(lambda x: x.ffill().bfill())
    df['rating'] = df['rating'].fillna(df['rating'].mode()[0])
    df['duration'] = df['duration'].fillna(df['duration'].mode()[0])
    df['date_added'] = df['date_added'].fillna('January 1, 2020')
    df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
    
    # Load and merge extracted real IMDb ratings
    try:
        imdb_path = os.path.join('data', 'processed', 'imdb_extracted_ratings.csv')
        if os.path.exists(imdb_path):
            lp(f"Merging real IMDb ratings from {imdb_path}...")
            imdb_df = pd.read_csv(imdb_path)
            
            df['clean_title'] = df['title'].astype(str).str.lower().str.strip()
            df = pd.merge(df, imdb_df[['clean_title', 'averageRating']], on='clean_title', how='left')
            
            import numpy as np
            np.random.seed(42)
            synthetic_ratings = np.round(np.clip(np.random.normal(6.5, 1.2, len(df)), 1.0, 9.9), 1)
            df['imdb_rating'] = df['averageRating'].fillna(pd.Series(synthetic_ratings))
            df = df.drop(columns=['clean_title', 'averageRating'])
            lp(f"  Merged real IMDb ratings successfully!")
        else:
            lp(f"Warning: {imdb_path} not found. Using synthetic ratings.")
            import numpy as np
            np.random.seed(42)
            df['imdb_rating'] = np.round(np.clip(np.random.normal(6.5, 1.2, len(df)), 1.0, 9.9), 1)
    except Exception as e:
        lp(f"Error merging IMDb ratings: {e}")
        import numpy as np
        np.random.seed(42)
        df['imdb_rating'] = np.round(np.clip(np.random.normal(6.5, 1.2, len(df)), 1.0, 9.9), 1)
    
    for col in ['title', 'director', 'cast', 'country', 'listed_in']:
        df[col] = df[col].astype(str).str.lower()
    
    os.makedirs(os.path.join('data', 'processed'), exist_ok=True)
    df.to_csv(cleaned_path, index=False)
    lp(f"  Cleaned data saved to {cleaned_path}")

    # Step 2: Features
    lp("=== Step 2: Features ===")
    from sklearn.feature_extraction.text import TfidfVectorizer
    import scipy.sparse
    import numpy as np
    import random
    
    df['combined_features'] = df['listed_in'].astype(str) + " " + df['description'].astype(str) + " " + df['director'].astype(str) + " " + df['cast'].astype(str)
    df['combined_features'] = df['combined_features'].fillna('')
    
    tfidf = TfidfVectorizer(stop_words='english', max_features=5000)
    tfidf_matrix = tfidf.fit_transform(df['combined_features'])
    
    tfidf_path = os.path.join('data', 'processed', 'tfidf_matrix.npz')
    scipy.sparse.save_npz(tfidf_path, tfidf_matrix)
    lp(f"  TF-IDF matrix saved ({tfidf_matrix.shape})")
    
    # Generate user interactions
    show_ids = df['show_id'].tolist()
    ratings_data = []
    for user_id in range(1, 501):
        watched_shows = random.sample(show_ids, k=min(20, len(show_ids)))
        for show in watched_shows:
            rating = max(1, min(5, int(np.random.normal(3.5, 1.0))))
            ratings_data.append({'user_id': user_id, 'show_id': show, 'rating': rating})
    
    ratings_df = pd.DataFrame(ratings_data)
    ratings_path = os.path.join('data', 'processed', 'user_ratings.csv')
    ratings_df.to_csv(ratings_path, index=False)
    lp(f"  User ratings saved ({len(ratings_df)} interactions)")

    # Step 3: Models
    lp("=== Step 3: KMeans Clustering ===")
    from sklearn.cluster import KMeans
    from sklearn.metrics.pairwise import cosine_similarity
    import pickle
    
    kmeans = KMeans(n_clusters=15, random_state=42, n_init=10)
    kmeans.fit(tfidf_matrix)
    df['cluster_id'] = kmeans.labels_
    df.to_csv(cleaned_path, index=False)
    
    os.makedirs('models', exist_ok=True)
    with open(os.path.join('models', 'kmeans_model.pkl'), 'wb') as f:
        pickle.dump(kmeans, f)
    lp("  KMeans model saved")
    
    lp("=== Step 4: Collaborative Filtering ===")
    ratings = pd.read_csv(ratings_path)
    user_item_matrix = ratings.pivot(index='user_id', columns='show_id', values='rating').fillna(0)
    user_similarity = cosine_similarity(user_item_matrix)
    user_similarity_df = pd.DataFrame(user_similarity, index=user_item_matrix.index, columns=user_item_matrix.index)
    
    with open(os.path.join('models', 'cf_structures.pkl'), 'wb') as f:
        pickle.dump({'user_item_matrix': user_item_matrix, 'user_similarity_df': user_similarity_df}, f)
    lp("  CF structures saved")
    
    lp("\n=== ALL PIPELINE STEPS COMPLETED SUCCESSFULLY! ===")

except Exception as e:
    lp(f"\nERROR: {e}")
    traceback.print_exc(file=log)
    traceback.print_exc()
finally:
    log.close()
