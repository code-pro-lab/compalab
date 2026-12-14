from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def post(path, headers=None, **kwargs):
    return client.post(path, params=kwargs, headers=headers)

def get(path, headers=None, **kwargs):
    return client.get(path, params=kwargs, headers=headers)

# Login ana
r = post("/auth/login", username="ana", password="Usuario1234!")
token_ana = r.json()["access_token"]
headers_ana = {"Authorization": f"Bearer {token_ana}"}

# Login luis
r = post("/auth/login", username="luis", password="Usuario1234!")
token_luis = r.json()["access_token"]
headers_luis = {"Authorization": f"Bearer {token_luis}"}

# Ana crea conversación
r = post("/conversaciones/", headers=headers_ana, companero_id=1, titulo="Chat de Ana")
ana_conv_id = r.json()["id"]

# Luis crea conversación
r = post("/conversaciones/", headers=headers_luis, companero_id=1, titulo="Chat de Luis")
luis_conv_id = r.json()["id"]

# Ana no puede ver conversación de Luis
r = get(f"/conversaciones/{luis_conv_id}", headers=headers_ana)
assert r.status_code == 403, f"Ana debería obtener 403 viendo chat de Luis: {r.status_code}"

print("Tests de aislamiento de conversaciones: OK")
