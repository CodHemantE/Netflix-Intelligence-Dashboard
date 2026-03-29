import pandas as pd
import os
import random
from datetime import datetime
import shutil

def download_kaggle_data(dest_path):
    print("Attempting to download Kaggle dataset using kagglehub...")
    try:
        import kagglehub
        path = kagglehub.dataset_download("shivamb/netflix-shows")
        print("Path to dataset files:", path)
        
        source_file = os.path.join(path, "netflix_titles.csv")
        if os.path.exists(source_file):
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            shutil.copy(source_file, dest_path)
            print(f"Successfully moved dataset to {dest_path}")
            return True
        else:
            print("netflix_titles.csv not found in downloaded dataset.")
            return False
    except Exception as e:
        print(f"Failed to download Kaggle dataset dynamically: {e}")
        return False

def generate_synthetic_netflix_data(path):
    print(f"Generating synthetic dataset at {path}...")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    genres = ['Comedy', 'Action & Adventure', 'Dramas', 'Documentaries', 'Horror Movies', 'Sci-Fi & Fantasy', 'Thrillers', 'Anime Series', 'International TV Shows']
    countries = ['United States', 'India', 'United Kingdom', 'Japan', 'South Korea']
    directors = ['Steven Spielberg', 'Christopher Nolan', 'Martin Scorsese', 'Quentin Tarantino', 'Unknown']
    types = ['Movie', 'TV Show']
    
    data = []
    for i in range(1, 2001):
        show_type = random.choice(types)
        g1, g2 = random.sample(genres, 2)
        data.append({
            'show_id': f's{i}',
            'type': show_type,
            'title': f'Title {i}',
            'director': random.choice(directors),
            'cast': f'Actor {random.randint(1, 100)}, Actor {random.randint(1, 100)}',
            'country': random.choice(countries),
            'date_added': datetime(random.randint(2015, 2023), random.randint(1, 12), random.randint(1, 28)).strftime('%B %d, %Y'),
            'release_year': random.randint(1990, 2023),
            'rating': random.choice(['TV-MA', 'TV-14', 'R', 'PG-13']),
            'duration': f'{random.randint(60, 180)} min' if show_type == 'Movie' else f'{random.randint(1, 5)} Seasons',
            'listed_in': f'{g1}, {g2}',
            'description': f'This is a description for title {i} which is a {g1.lower()} story.'
        })
        
    df = pd.DataFrame(data)
    df.to_csv(path, index=False)
    print("Dataset generated successfully!")

if __name__ == '__main__':
    raw_path = os.path.join('data', 'raw', 'netflix_titles.csv')
    if not os.path.exists(raw_path):
        success = download_kaggle_data(raw_path)
        if not success:
            generate_synthetic_netflix_data(raw_path)
    else:
        print(f"Found existing dataset at {raw_path}")
