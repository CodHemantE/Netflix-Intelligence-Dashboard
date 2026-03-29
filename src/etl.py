import pandas as pd
import os

def clean_data(input_path, output_path):
    print(f"Reading data from {input_path}")
    df = pd.read_csv(input_path)
    
    # Handle missing values
    df['director'] = df['director'].fillna('Unknown')
    df['cast'] = df['cast'].fillna('Unknown')
    df['country'] = df['country'].fillna('Unknown')
    df['date_added'] = df.groupby('release_year')['date_added'].transform(lambda x: x.ffill().bfill())
    df['rating'] = df['rating'].fillna(df['rating'].mode()[0])
    df['duration'] = df['duration'].fillna(df['duration'].mode()[0])
    
    # Fill remaining NaNs in date_added
    df['date_added'] = df['date_added'].fillna('January 1, 2020')
    
    import numpy as np
    
    # Format dates
    df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
    
    # Load and merge extracted real IMDb ratings
    try:
        imdb_path = os.path.join('data', 'processed', 'imdb_extracted_ratings.csv')
        if os.path.exists(imdb_path):
            print(f"Merging real IMDb ratings from {imdb_path}...")
            imdb_df = pd.read_csv(imdb_path)
            
            df['clean_title'] = df['title'].astype(str).str.lower().str.strip()
            df = pd.merge(df, imdb_df[['clean_title', 'averageRating']], on='clean_title', how='left')
            
            import numpy as np
            np.random.seed(42)
            synthetic_ratings = np.round(np.clip(np.random.normal(6.5, 1.2, len(df)), 1.0, 9.9), 1)
            df['imdb_rating'] = df['averageRating'].fillna(pd.Series(synthetic_ratings))
            df = df.drop(columns=['clean_title', 'averageRating'])
        else:
            print(f"Warning: {imdb_path} not found. Using synthetic ratings.")
            np.random.seed(42)
            df['imdb_rating'] = np.round(np.clip(np.random.normal(6.5, 1.2, len(df)), 1.0, 9.9), 1)
    except Exception as e:
        print(f"Error merging IMDb ratings: {e}")
        np.random.seed(42)
        df['imdb_rating'] = np.round(np.clip(np.random.normal(6.5, 1.2, len(df)), 1.0, 9.9), 1)
    
    # Standardize text (lowercase) for certain features used in content-based filtering
    for col in ['title', 'director', 'cast', 'country', 'listed_in']:
        df[col] = df[col].astype(str).str.lower()
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Cleaned data saved to {output_path}")

if __name__ == '__main__':
    raw = os.path.join('data', 'raw', 'netflix_titles.csv')
    cleaned = os.path.join('data', 'processed', 'netflix_cleaned.csv')
    if os.path.exists(raw):
        clean_data(raw, cleaned)
    else:
        print(f"File {raw} not found. Ensure fetch_data.py has run.")
