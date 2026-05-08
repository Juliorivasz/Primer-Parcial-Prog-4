from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Crear categoria
cat = client.post('/api/v1/categorias/', json={'nombre': 'Pizzas', 'descripcion': 'Clasicas'}).json()
print('CAT:', cat.get('id'), cat.get('nombre'))

# Crear producto atomico: base + categorias + ingredientes en una sola peticion
payload = {
    'nombre': 'Pizza Margherita',
    'descripcion': 'Clasica italiana',
    'precio_base': 12.50,
    'stock_cantidad': 20,
    'disponible': True,
    'categorias': [{'categoria_id': cat['id'], 'es_principal': True}],
    'ingredientes': [
        {'ingrediente_id': 1, 'es_removible': False},
        {'ingrediente_id': 2, 'es_removible': True}
    ]
}
r = client.post('/api/v1/productos/', json=payload)
print('CREATE STATUS:', r.status_code)
data = r.json()
prod_id = data.get('id')
print('PRODUCTO ID:', prod_id, '| NOMBRE:', data.get('nombre'))

# Verificar relaciones con GET detalle
det = client.get(f'/api/v1/productos/{prod_id}').json()
print('CATEGORIAS:', det.get('categorias'))
print('INGREDIENTES:', det.get('ingredientes'))

# Test rollback: intentar con categoria inexistente (debe fallar y no crear el producto)
print('\n--- Test rollback ---')
bad_payload = {
    'nombre': 'Producto Rollback Test',
    'precio_base': 5.0,
    'stock_cantidad': 0,
    'disponible': True,
    'categorias': [{'categoria_id': 9999, 'es_principal': True}],
}
rb = client.post('/api/v1/productos/', json=bad_payload)
print('ROLLBACK STATUS (esperado 500):', rb.status_code)
# Verificar que el producto NO fue creado
prods = client.get('/api/v1/productos/').json()
nombres = [p['nombre'] for p in prods]
print('Producto rollback en BD?', 'Producto Rollback Test' in nombres)
