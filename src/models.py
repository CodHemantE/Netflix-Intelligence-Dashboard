import pandas as pd
import numpy as np
import os
import scipy.sparse
import pickle
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity

def train_clustering(tfidf_path, df_path, model_path):
    print("Training KMeans Clustering model on content features...")
    tfidf_matrix = scipy.sparse.load_npz(tfidf_path)
    df = pd.read_csv(df_path)
    
    kmeans = KMeans(n_clusters=15, random_state=42, n_init=10)
    kmeans.fit(tfidf_matrix)
    
    # Assign clusters to dataframe
    df['cluster_id'] = kmeans.labels_
    df.to_csv(df_path, index=False)
    
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    with open(model_path, 'wb') as f:
        pickle.dump(kmeans, f)
    
    print(f"KMeans model saved to {model_path}")
    return kmeans

def train_collaborative_filtering(ratings_path, cf_matrix_path):
    print("Preparing User-Item matrix for Collaborative Filtering...")
    ratings = pd.read_csv(ratings_path)
    
    # Create User-Item Matrix
    user_item_matrix = ratings.pivot(index='user_id', columns='show_id', values='rating').fillna(0)
    
    # Calculate User Similarity Matrix
    user_similarity = cosine_similarity(user_item_matrix)
    user_similarity_df = pd.DataFrame(user_similarity, index=user_item_matrix.index, columns=user_item_matrix.index)
    
    os.makedirs(os.path.dirname(cf_matrix_path), exist_ok=True)
    # Save the necessary structures
    with open(cf_matrix_path, 'wb') as f:
        pickle.dump({'user_item_matrix': user_item_matrix, 'user_similarity_df': user_similarity_df}, f)
        
    print(f"CF structures saved to {cf_matrix_path}")

def get_cf_recommendations(user_id, model_dict, top_n=5):
    user_item_matrix = model_dict['user_item_matrix']
    user_similarity_df = model_dict['user_similarity_df']
    
    if user_id not in user_item_matrix.index:
        return []
        
    # Get similar users (excluding self)
    similar_users = user_similarity_df[user_id].drop(user_id).sort_values(ascending=False).head(10).index
    
    # Shows watched by target user
    watched_shows = user_item_matrix.columns[user_item_matrix.loc[user_id] > 0].tolist()
    
    # Sum ratings for unseen shows weighted by user similarity
    scores = {}
    for sim_user in similar_users:
        sim_score = user_similarity_df.loc[user_id, sim_user]
        if sim_score <= 0:
            continue
        sim_user_ratings = user_item_matrix.loc[sim_user]
        for show_id, rating in sim_user_ratings.items():
            if rating > 0 and show_id not in watched_shows:
                if show_id not in scores:
                    scores[show_id] = 0
                scores[show_id] += rating * sim_score
                
    # Sort recommended shows
    recommended_shows = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_n]
    return [show for show, score in recommended_shows]

if __name__ == '__main__':
    tfidf = os.path.join('data', 'processed', 'tfidf_matrix.npz')
    cleaned = os.path.join('data', 'processed', 'netflix_cleaned.csv')
    ratings = os.path.join('data', 'processed', 'user_ratings.csv')
    
    kmeans_out = os.path.join('models', 'kmeans_model.pkl')
    cf_out = os.path.join('models', 'cf_structures.pkl')
    
    if os.path.exists(tfidf) and os.path.exists(cleaned):
        train_clustering(tfidf, cleaned, kmeans_out)
    else:
        print("Required processed files not found. Run previous pipeline scripts.")
        
    if os.path.exists(ratings):
        train_collaborative_filtering(ratings, cf_out)
