import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "http://sp-users:8080"
PROBE_ID = "00000000-0000-0000-0000-000000000000"


def request(path, payload=None):
    options = {}
    if payload is not None:
        options = {
            "data": json.dumps(payload).encode(),
            "headers": {"Content-Type": "application/json"},
            "method": "POST",
        }
    with urlopen(Request(BASE_URL + path, **options), timeout=40) as response:
        return response.status, json.load(response)


deadline = time.monotonic() + 90
while True:
    try:
        request(f"/users/{PROBE_ID}")
    except HTTPError as error:
        if error.code == 404:
            print("Ktor puede consultar usuarios en MongoDB.")
            break
        if error.code < 500 or time.monotonic() >= deadline:
            raise
    except (URLError, TimeoutError):
        if time.monotonic() >= deadline:
            raise
    else:
        raise RuntimeError("Se esperaba HTTP 404 para el usuario de prueba inexistente.")
    time.sleep(2)

payload = {
    "userName": "jenkins-ci",
    "name": "Jenkins CI",
    "avatarUrl": "https://example.com/avatar.png",
    "profileUrl": "https://example.com/jenkins-ci",
    "email": "jenkins@example.com",
}
status, created = request("/users", payload)
if status != 201 or not created.get("id"):
    raise RuntimeError(f"POST /users debe devolver HTTP 201 y un id; devolvió {status}.")
print("POST /users → HTTP 201. Usuario guardado.")

status, found = request(f"/users/{created['id']}")
if status != 200 or found.get("id") != created["id"] or any(
    found.get(field) != value for field, value in payload.items()
):
    raise RuntimeError("GET /users/{id} no devolvió el usuario guardado.")
print("GET /users/{id} → HTTP 200. Usuario recuperado desde MongoDB.")
