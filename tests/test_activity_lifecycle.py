from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    test_activities = {
        "Chess Club": {"participants": []},
        "Art Club": {"participants": []},
    }
    with patch.dict(activities, test_activities, clear=True), TestClient(app) as client:
        yield client


def test_removing_participant_only_affects_selected_activity(client):
    params = {"email": "student@example.com"}
    for activity in ("Chess%20Club", "Art%20Club"):
        assert client.post(f"/activities/{activity}/signup", params=params).status_code == 200

    assert client.delete("/activities/Chess%20Club/signup", params=params).status_code == 200

    listing = client.get("/activities").json()
    assert listing["Chess Club"]["participants"] == []
    assert listing["Art Club"]["participants"] == ["student@example.com"]


def test_reregistration_after_removal_and_repeated_removal(client):
    url = "/activities/Chess%20Club/signup"
    params = {"email": "student@example.com"}
    assert client.post(url, params=params).status_code == 200
    assert client.delete(url, params=params).status_code == 200

    repeated_removal = client.delete(url, params=params)
    assert repeated_removal.status_code == 404
    assert repeated_removal.json()["detail"] == "Student not signed up for this activity"
    assert client.get("/activities").json()["Chess Club"]["participants"] == []

    assert client.post(url, params=params).status_code == 200
    assert client.get("/activities").json()["Chess Club"]["participants"] == ["student@example.com"]
