from uuid import uuid4

from fastapi.testclient import TestClient

from src.app import app

client = TestClient(app)


def test_get_activities_returns_catalog() -> None:
    """Arrange the API lookup, Act through GET /activities, Assert the response is a catalog."""
    # Arrange
    expected_activity = "Chess Club"

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)
    assert expected_activity in payload
    assert "participants" in payload[expected_activity]


def test_root_redirects_to_static_html() -> None:
    """Arrange the root path request, Act with GET /, Assert the redirect contract."""
    # Arrange
    path = "/"

    # Act
    response = client.get(path, follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_signup_adds_a_student_to_the_activity() -> None:
    """Arrange a unique email and the activity target, Act through the signup endpoint, Assert the server state reflects the payload."""
    # Arrange
    activity_name = "Chess Club"
    email = f"{uuid4()}@mergington.edu"

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 200
    message = response.json()["message"]
    assert email in message
    assert email in client.get("/activities").json()[activity_name]["participants"]


def test_signup_returns_404_for_unknown_activity() -> None:
    """Arrange an invalid activity name, Act through signup, Assert the API raises a 404."""
    # Arrange
    activity_name = "Definitely Not Real"
    email = f"{uuid4()}@mergington.edu"

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_returns_400_for_duplicate_email() -> None:
    """Arrange a known participant in Chess Club, Act with the same email, Assert the duplicate rule blocks the request."""
    # Arrange
    activity_name = "Chess Club"
    email = "michael@mergington.edu"

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"
