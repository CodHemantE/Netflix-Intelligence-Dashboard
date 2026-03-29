@echo off
echo Starting Netflix Intelligence Dashboard Pipeline...

if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)

echo 1. Generating/Fetching Data
python src\fetch_data.py

echo 2. Running ETL
python src\etl.py

echo 3. Extracting Features
python src\features.py

echo 4. Training Models
python src\models.py

echo 5. Starting API Server in background...
start "FastAPI Server" cmd /c "call venv\Scripts\activate && uvicorn api.main:app --reload --host 127.0.0.1 --port 8000"

echo Waiting 5 seconds for API to start...
timeout /t 5 /nobreak > nul

echo 6. Starting Streamlit Dashboard...
streamlit run dashboard\app.py

echo Pipeline complete!
pause
