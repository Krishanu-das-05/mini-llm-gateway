from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def post(body, key="key1"):
    return client.post("/tools/run", json=body, headers={"X-API-Key": key})

def test_tool_runs():
    response = post({"name": "order_status", "args": {"order_id": "A12"}})
    assert response.json() == {"ok": True, "result": "in transit"}

def test_bad_arguments_return_error():
    response = post({"name": "order_status", "args": {}})
    assert response.json()["ok"] is False

def test_wrong_key_is_rejected():
    response = post({"name": "order_status", "args": {"order_id": "A12"}}, key="nope")
    assert response.status_code == 401