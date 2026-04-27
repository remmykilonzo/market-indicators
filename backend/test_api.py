import requests
import time

BASE_URL = "http://127.0.0.1:8000"

print("Waiting for server to start...")
for _ in range(5):
    try:
        if requests.get(f"{BASE_URL}/health").status_code == 200:
            print("Server is up!")
            break
    except:
        time.sleep(1)
else:
    print("Server failed to start.")
    exit(1)

print("\n1. Testing /etl/fred")
try:
    res = requests.post(f"{BASE_URL}/etl/fred")
    print(res.json())
except Exception as e:
    print("Failed:", e)

print("\n2. Testing /aggregate")
try:
    res = requests.post(f"{BASE_URL}/aggregate")
    print(res.json())
except Exception as e:
    print("Failed:", e)

print("\n3. Testing /metrics/latest")
try:
    res = requests.get(f"{BASE_URL}/metrics/latest")
    print(res.json())
except Exception as e:
    print("Failed:", e)
