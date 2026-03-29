# 🎬 Netflix Intelligence

A full-stack, AI-powered intelligence dashboard and recommendation engine for Netflix content. This project explores over 8,800 titles, providing deep analytics, AI-generated content clusters, and personalized collaborative-filtering recommendations.

## Features

- **🔍 Intelligent Search**: Fast, fuzzy substring search across the entire Netflix database.
- **🎭 Genre Browsing**: Explore titles broken down by genre, displaying visual insights and distributions.
- **🎯 Mood Picks**: Get curated AI recommendations based on your current mood (e.g., Feel-Good, Thrilling, Mind-Bending).
- **📊 Content Clusters**: Visualizes KMeans clusters generated from TF-IDF features based on titles, genres, descriptions, directors, and casts.
- **🎬 Personalized Recommendations**: A Collaborative Filtering (CF) engine that serves custom title recommendations for specific user IDs.
- **📈 Deep Analytics**: Interactive Plotly visualizations exploring content type splits, release year trends, and rating distributions.

## Tech Stack

- **Backend / API**: FastAPI (Python)
- **Frontend / UI**: Streamlit (with fully custom dark-mode minimal CSS injection)
- **Data Engineering**: Pandas, Scikit-learn, SciPy
- **Caching**: Redis (with in-memory fallback)

## Project Structure

```text
netflix-intelligence/
├── api/
│   └── main.py              # Main FastAPI application serving models & analytics
├── dashboard/
│   └── app.py               # Front-end Streamlit application
├── data/                    
│   ├── raw/                 # Original scraped/fetched Kaggle data
│   └── processed/           # Cleaned data (TF-IDF matrices, user ratings, CSVs)
├── models/                  # Pickled ML models (KMeans, CF matrices)
├── src/                     
│   ├── etl.py               # Data cleaning and missing value handling
│   ├── extract_imdb_ratings.py # IMDb integration/data gathering
│   ├── features.py          # TF-IDF vectorization and synthetic user interaction generation
│   ├── fetch_data.py        # Kagglehub dataset download script
│   └── models.py            # Training routines for Clustering and CF
├── requirements.txt         # Project dependencies
├── run_full_pipeline.py     # End-to-end data pipeline executor
└── start_all.py             # Script to launch both FastAPI and Streamlit concurrently
```

## How to Run Locally

### 1. Install Dependencies
Make sure you are in a virtual environment, then install the required Python packages:
```bash
pip install -r requirements.txt
```

### 2. Generate Data and Train Models
If you have not fetched the data and trained the models yet, run the full automated data pipeline. This step fetches the Netflix dataset, cleans the data, engineers NLP features, and trains the AI recommendation engine:
```bash
python run_full_pipeline.py
```

### 3. Start the Applications
You can launch both the FastAPI backend and the Streamlit frontend simultaneously using the startup script:
```bash
python start_all.py
```

- **Dashboard UI**: [http://127.0.0.1:8501](http://127.0.0.1:8501)
- **FastAPI Endpoints**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) (Swagger UI)

## Data Pipeline Details
The data pipeline (`run_full_pipeline.py`) performs the following deterministic jobs:
1. Downloads the latest Netflix Movies and TV Shows dataset (`shivamb/netflix-shows`) from Kaggle.
2. Cleans missing values and generates synthetic, realistic fallback arrays via `etl.py`.
3. Merges external (or synthetic) IMDb rating data to augment quality insights.
4. Generates a Sparse TF-IDF matrix using Stop Words removal mapped against combined title features.
5. Builds a `user_ratings.csv` matrix generating 500 fake users and their historical ratings.
6. Trains a 15-node KMeans cluster algorithm.
7. Saves all resulting models (`kmeans_model.pkl`, `cf_structures.pkl`) and cleaned datasets.
