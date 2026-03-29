"""Run the full pipeline: fetch data -> ETL -> features -> models"""
import subprocess
import sys
import os

PYTHON = os.path.join('venv', 'Scripts', 'python.exe')
CWD = os.path.dirname(os.path.abspath(__file__))

steps = [
    ('Fetching data', [PYTHON, 'src/fetch_data.py']),
    ('Running ETL', [PYTHON, 'src/etl.py']),
    ('Extracting features', [PYTHON, 'src/features.py']),
    ('Training models', [PYTHON, 'src/models.py']),
]

for name, cmd in steps:
    print(f"\n{'='*50}")
    print(f"  {name}")
    print(f"{'='*50}")
    result = subprocess.run(cmd, cwd=CWD, capture_output=False)
    if result.returncode != 0:
        print(f"FAILED at step: {name} (exit code {result.returncode})")
        sys.exit(1)
    print(f"  {name} - DONE")

print("\n\nAll pipeline steps completed successfully!")
