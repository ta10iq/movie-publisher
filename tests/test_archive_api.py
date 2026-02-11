import pytest

import app as webapp


@pytest.fixture
def client(tmp_path, monkeypatch):
    archive_path = tmp_path / "archive.json"
    monkeypatch.setenv("ARCHIVE_FILE", str(archive_path))

    sample_movies = [
        {
            "id": 101,
            "title": "Test Movie",
            "poster_path": "/poster.jpg",
            "vote_average": 8.2,
            "overview": "test",
        }
    ]

    monkeypatch.setattr(webapp, "get_movies", lambda: sample_movies)
    monkeypatch.setattr(webapp, "publish_movie", lambda movie: None)

    webapp.app.config["TESTING"] = True
    with webapp.app.test_client() as test_client:
        yield test_client


def test_publish_creates_archive_entry(client):
    response = client.post("/api/publish", json={"movie_id": 101})
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["archived"]["movie_id"] == 101

    archive_response = client.get("/api/archive")
    assert archive_response.status_code == 200
    archive_data = archive_response.get_json()
    assert len(archive_data) == 1
    assert archive_data[0]["title"] == "Test Movie"


def test_archive_delete_and_clear(client):
    client.post("/api/publish", json={"movie_id": 101})

    delete_response = client.delete("/api/archive/101")
    assert delete_response.status_code == 200
    assert delete_response.get_json()["success"] is True

    not_found_response = client.delete("/api/archive/101")
    assert not_found_response.status_code == 404

    client.post("/api/publish", json={"movie_id": 101})
    clear_response = client.post("/api/archive/clear")
    assert clear_response.status_code == 200

    archive_response = client.get("/api/archive")
    assert archive_response.get_json() == []
