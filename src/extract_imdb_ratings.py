import pandas as pd
import os
import gc

def extract_imdb_ratings():
    print("Loading Netflix titles...")
    netflix_df = pd.read_csv("data/raw/netflix_titles.csv")
    
    # Clean up Netflix titles for better matching (lowercase, strip whitespace)
    netflix_df['clean_title'] = netflix_df['title'].astype(str).str.lower().str.strip()
    netflix_titles_set = set(netflix_df['clean_title'].unique())
    print(f"Found {len(netflix_titles_set)} unique Netflix titles.")
    
    # Load IMDb ratings (it's small, ~28MB)
    print("Loading IMDb ratings...")
    ratings_df = pd.read_csv("title.ratings.tsv", sep='\t', usecols=['tconst', 'averageRating', 'numVotes'])
    
    print("Processing IMDb title basics in chunks to find matches...")
    # title.basics.tsv is ~1GB, process in chunks
    chunk_size = 500_000
    matched_titles = []
    
    cols_to_use = ['tconst', 'titleType', 'primaryTitle', 'originalTitle', 'startYear']
    
    for i, chunk in enumerate(pd.read_csv("title.basics.tsv", sep='\t', usecols=cols_to_use, chunksize=chunk_size, dtype=str, na_values='\\N')):
        # Filter out obvious non-matches (we only want movies, tvSeries, tvMiniSeries, etc or just check all)
        # To be safe and maximize matches, let's just match on title string
        chunk['clean_primary'] = chunk['primaryTitle'].astype(str).str.lower().str.strip()
        chunk['clean_original'] = chunk['originalTitle'].astype(str).str.lower().str.strip()
        
        # Keep rows where either primary or original title is in our Netflix set
        mask = (chunk['clean_primary'].isin(netflix_titles_set)) | (chunk['clean_original'].isin(netflix_titles_set))
        matched_chunk = chunk[mask].copy()
        
        if not matched_chunk.empty:
            matched_titles.append(matched_chunk)
            
        if i % 5 == 0:
            print(f"Processed {i * chunk_size} rows...")
            
        del chunk
        gc.collect()
        
    print("Finished processing chunks. Concatenating results...")
    if not matched_titles:
        print("No matches found!")
        return
        
    all_matches = pd.concat(matched_titles, ignore_index=True)
    print(f"Found {len(all_matches)} potential IMDb matches for our Netflix catalog.")
    
    print("Merging with ratings...")
    imdb_data = pd.merge(all_matches, ratings_df, on='tconst', how='inner')
    
    # Since there can be multiple IMDb entries for the same title (e.g. remakes),
    # we sort by numVotes descending and take the most popular one for each primaryTitle.
    # A better approach would match on startYear too, but this gives a solid baseline.
    imdb_data['numVotes'] = pd.to_numeric(imdb_data['numVotes'], errors='coerce').fillna(0)
    imdb_data = imdb_data.sort_values('numVotes', ascending=False)
    
    # Create the final lookup dataframe
    # We map back to the 'clean_title' so we can join with Netflix df later.
    # If primaryTitle matched, use that. Else use originalTitle.
    
    # To keep it simple, we'll just create a mapping from clean_primary and clean_original to rating
    primary_lookup = imdb_data[['clean_primary', 'averageRating', 'numVotes']].rename(columns={'clean_primary': 'clean_title'})
    original_lookup = imdb_data[['clean_original', 'averageRating', 'numVotes']].rename(columns={'clean_original': 'clean_title'})
    
    combined_lookup = pd.concat([primary_lookup, original_lookup])
    combined_lookup = combined_lookup[combined_lookup['clean_title'].isin(netflix_titles_set)]
    combined_lookup = combined_lookup.sort_values('numVotes', ascending=False).drop_duplicates(subset=['clean_title'])
    
    print(f"Final resolved ratings count: {len(combined_lookup)}")
    
    # Save the extracted ratings so ETL can pick them up
    os.makedirs("data/processed", exist_ok=True)
    combined_lookup.to_csv("data/processed/imdb_extracted_ratings.csv", index=False)
    print("Saved to data/processed/imdb_extracted_ratings.csv")

if __name__ == "__main__":
    extract_imdb_ratings()
