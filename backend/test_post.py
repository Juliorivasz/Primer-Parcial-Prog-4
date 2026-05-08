import urllib.request
import urllib.error
import json

data = json.dumps({"nombre": "Queso", "es_alergeno": True}).encode("utf-8")
req = urllib.request.Request("http://localhost:8000/api/v1/ingredientes/", data=data, headers={"Content-Type": "application/json"})

try:
    response = urllib.request.urlopen(req)
    print(response.status)
    print(response.read().decode())
except urllib.error.HTTPError as e:
    print(e.code)
    print(e.read().decode())
