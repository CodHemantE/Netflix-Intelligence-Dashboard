import subprocess
import time
import urllib.request
import sys

def check(url):
    for i in range(30):
        try:
            res = urllib.request.urlopen(url)
            if res.status == 200:
                print(f"{url} is UP!")
                return True
        except:
            pass
        time.sleep(1)
    print(f"{url} DID NOT START!")
    return False

print("Starting FastAPI...")
p1 = subprocess.Popen(["venv\\Scripts\\python.exe", "-m", "uvicorn", "api.main:app", "--host", "127.0.0.1", "--port", "8000"])

print("Starting Streamlit...")
p2 = subprocess.Popen(["venv\\Scripts\\streamlit.exe", "run", "dashboard\\app.py", "--server.port", "8501", "--server.headless", "true"])

print("Waiting for servers...")
if check("http://127.0.0.1:8000") and check("http://127.0.0.1:8501"):
    print("ALL SERVERS UP")
    try:
        p1.wait()
        p2.wait()
    except KeyboardInterrupt:
        p1.terminate()
        p2.terminate()
else:
    print("Failed to start")
    p1.terminate()
    p2.terminate()
    sys.exit(1)
