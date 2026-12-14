import pytest

from brickexplorer import BrickExplorer


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code

    def json(self):
        return self.payload

    def raise_for_status(self):
        pass


def use_fake(monkeypatch, *responses):
    """Replace real requests with the given fake responses, in order."""
    queue = list(responses)
    monkeypatch.setattr("requests.Session.get", lambda *args, **kwargs: queue.pop(0))
    return BrickExplorer(api_key="fake")


def test_missing_key(monkeypatch):
    monkeypatch.delenv("CTB_API_KEY", raising=False)
    with pytest.raises(ValueError):
        BrickExplorer()


def test_pagination(monkeypatch):
    first = FakeResponse({"data": [{"id": "1-1"}], "hasMore": True, "nextCursor": "a"})
    second = FakeResponse({"data": [{"id": "2-1"}], "hasMore": False})
    bricks = use_fake(monkeypatch, first, second)
    df = bricks.search_sets(max_pages=5)
    assert list(df["id"]) == ["1-1", "2-1"]


def test_invalid_key(monkeypatch):
    bricks = use_fake(monkeypatch, FakeResponse({}, 401))
    with pytest.raises(RuntimeError, match="401"):
        bricks.list_themes()


def test_rate_limit_retries(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda seconds: None)
    ok = FakeResponse({"data": [{"id": "city"}]})
    bricks = use_fake(monkeypatch, FakeResponse({}, 429), ok)
    assert len(bricks.list_themes()) == 1


def test_collection_marks_missing_sets(monkeypatch):
    found = FakeResponse({"data": [{"id": "75192-1", "name": "Falcon"}]})
    bricks = use_fake(monkeypatch, found)
    df = bricks.get_collection([75192, "99999"])
    assert list(df["found"]) == [True, False]


def test_bad_set_number():
    with pytest.raises(ValueError):
        BrickExplorer(api_key="fake").get_set_minifigures("12 34")


def test_compare_themes(monkeypatch):
    sets = FakeResponse({"data": [{"id": "1-1", "pieceCount": 100},
                                  {"id": "2-1", "pieceCount": None}]})
    bricks = use_fake(monkeypatch, sets)
    row = bricks.compare_themes(["City"]).iloc[0]
    assert row["number_of_sets"] == 2
    assert row["average_pieces"] == 100