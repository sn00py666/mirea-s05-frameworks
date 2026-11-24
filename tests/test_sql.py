from contextlib import closing
from pathlib import Path

from db.database import DB_PATH, connect
from db.import_json import import_json


def test_reimport_is_repeatable(tmp_path):
    path = tmp_path / "import.sqlite"
    first = import_json(Path("data"), path)
    assert import_json(Path("data"), path) == first
    with closing(connect(path)) as db:
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        assert db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == (
            first[0])


def test_stats_and_available_specialists(client):
    response = client.get("/stats/")
    with closing(connect(DB_PATH)) as db:
        count = db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    assert response.context["total"] == count
    response = client.get("/specialists/?category=network&available=1")
    assert response.context["specialists"]
    for row in response.context["specialists"]:
        assert row["active"] < row["max_active"]
        assert "Сеть" in row["categories"]
