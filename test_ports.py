import urllib.request
import time

def check(url):
    print(f"Polling {url}...")
    for i in range(15):
        try:
            res = urllib.request.urlopen(url)
            if res.status == 200:
                print(f"{url} is UP!")
                return True
        except Exception as e:
            pass
        time.sleep(1)
    print(f"{url} DID NOT START!")
    return False

check("http://127.0.0.1:8000")
check("http://127.0.0.1:8501")
