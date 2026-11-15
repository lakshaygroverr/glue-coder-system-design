# A separate program that orders from our kitchen 7 times in a row, with the (fake) key.
#   python3 customer.py
import requests

for i in range(1, 8):
    r = requests.get("http://127.0.0.1:8000/v1/menu", headers={"X-API-Key": "demo-key-123"})
    print(i, r.status_code, r.json())
