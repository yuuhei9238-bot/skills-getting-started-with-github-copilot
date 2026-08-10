from uuid import uuid4

from fastapi.testclient import TestClient

from src.app import app

client = TestClient(app)


def test_signup_updates_activity_participants() -> None:
    activity_name = "Chess Club"
    email = f"{uuid4()}@mergington.edu"

    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    assert response.status_code == 200

    activities = client.get("/activities").json()
    assert email in activities[activity_name]["participants"]
