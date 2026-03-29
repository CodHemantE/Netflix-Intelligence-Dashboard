import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
import random
import os
import scipy.sparse

def create_content_features(input_path, output_tfidf_path):
    print(f"Creating content features from {input_path}")
    df = pd.read_csv(input_path)
    
    # Combine text columns for content-based features
    df['combined_features'] = df['listed_in'].astype(str) + " " + df['description'].astype(str) + " " + df['director'].astype(str) + " " + df['cast'].astype(str)
    df['combined_features'] = df['combined_features'].fillna('')
    
    # Initialize TF-IDF Vectorizer
    tfidf = TfidfVectorizer(stop_words='english', max_features=5000)
    tfidf_matrix = tfidf.fit_transform(df['combined_features'])
    
    # Save the TF-IDF matrix (for clustering and content similarity later if needed)
    os.makedirs(os.path.dirname(output_tfidf_path), exist_ok=True)
    scipy.sparse.save_npz(output_tfidf_path, tfidf_matrix)
    print(f"TF-IDF matrix saved to {output_tfidf_path}")
    return df

def generate_user_interactions(df, output_ratings_path, num_users=500, interactions_per_user=20):
    print(f"Generating synthetic user interactions for {num_users} users...")
    show_ids = df['show_id'].tolist()
    ratings_data = []

    for user_id in range(1, num_users + 1):
        # Each user watches/rates a random subset of shows
        watched_shows = random.sample(show_ids, k=min(interactions_per_user, len(show_ids)))
        for show in watched_shows:
            # rating normally distributed around 3.5
            rating = max(1, min(5, int(np.random.normal(3.5, 1.0))))
            ratings_data.append({
                'user_id': user_id,
                'show_id': show,
                'rating': rating
            })
            
    ratings_df = pd.DataFrame(ratings_data)
    os.makedirs(os.path.dirname(output_ratings_path), exist_ok=True)
    ratings_df.to_csv(output_ratings_path, index=False)
    print(f"User ratings saved to {output_ratings_path}")

if __name__ == '__main__':
    cleaned_path = os.path.join('data', 'processed', 'netflix_cleaned.csv')
    tfidf_path = os.path.join('data', 'processed', 'tfidf_matrix.npz')
    ratings_path = os.path.join('data', 'processed', 'user_ratings.csv')
    
    if os.path.exists(cleaned_path):
        df = create_content_features(cleaned_path, tfidf_path)
        generate_user_interactions(df, ratings_path)
    else:
        print(f"File {cleaned_path} not found. Run etl.py first.")
