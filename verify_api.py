import http.client
import json

def request(method, path, body=None):
    conn = http.client.HTTPConnection("localhost", 5000, timeout=5)
    headers = {"Content-Type": "application/json"}
    data = json.dumps(body) if body is not None else None
    conn.request(method, path, body=data, headers=headers)
    resp = conn.getresponse()
    raw = resp.read()
    try:
        payload = json.loads(raw.decode())
    except Exception:
        payload = raw.decode()
    return resp.status, payload

status, payload = request("POST", "/users", {"name": "Alice", "password": "secret", "address": "Wonderland"})
print("POST /users:", status, json.dumps(payload))
user_id = payload.get("id")

status, payload = request("GET", "/users")
print("GET /users:", status, json.dumps(payload))

status, payload = request("GET", f"/users/{user_id}")
print(f"GET /users/{user_id}:", status, json.dumps(payload))

status, payload = request("PUT", f"/users/{user_id}", {"name": "Alice Updated", "password": "newsecret", "address": "New Wonderland"})
print(f"PUT /users/{user_id}:", status, json.dumps(payload))

status, payload = request("DELETE", f"/users/{user_id}")
print(f"DELETE /users/{user_id}:", status, json.dumps(payload))

status, payload = request("GET", "/users")
print("GET /users:", status, json.dumps(payload))
