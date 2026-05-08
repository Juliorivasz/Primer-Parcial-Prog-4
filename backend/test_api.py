from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

response = client.post("/api/v1/ingredientes/", json={"nombre": "Queso", "es_alergeno": True})
print(response.status_code)
print(response.json() if response.status_code == 200 else response.text)

response_get = client.get("/api/v1/ingredientes/")
print(response_get.status_code)
print(response_get.json() if response_get.status_code == 200 else response_get.text)
