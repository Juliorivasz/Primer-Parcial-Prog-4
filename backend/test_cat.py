from fastapi.testclient import TestClient
from main import app
import traceback

client = TestClient(app, raise_server_exceptions=True)

try:
    r = client.post('/api/v1/categorias/', json={'nombre': 'Pizzas', 'descripcion': 'Clasicas'})
    print('STATUS:', r.status_code)
    print('BODY:', r.json())
except Exception:
    traceback.print_exc()
