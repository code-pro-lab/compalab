from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def post(path, headers=None, **kwargs):
    return client.post(path, params=kwargs, headers=headers)

def get(path, headers=None, **kwargs):
    return client.get(path, params=kwargs, headers=headers)

# Login admin
r = post("/auth/login", username="admin_rrhh", password="Admin1234!")
assert r.status_code == 200, f"Login admin falló: {r.status_code}"
token_admin = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token_admin}"}

# Crear compañero
r = post("/companeros/", headers=headers, nombre="Test", cargo="Test", edad=30,
         caracter="test", tono="test", reglas="test", modelo="test")
assert r.status_code == 201, f"Crear compañero falló: {r.status_code}"

# Usuario común no puede crear
r = post("/auth/login", username="ana", password="Usuario1234!")
token_ana = r.json()["access_token"]
headers_ana = {"Authorization": f"Bearer {token_ana}"}
r = post("/companeros/", headers=headers_ana, nombre="Falso", cargo="Fake", edad=30,
         caracter="x", tono="x", reglas="x", modelo="fake")
assert r.status_code == 403, f"Usuario común debería obtener 403: {r.status_code}"

print("Tests de autenticación y compañeros: OK")
