
from agents import search_agent
from services import search_service


def test_run_search_agent(monkeypatch):
    captured_queries = []

    def fake_search(queries):
        captured_queries.extend(queries)
        return [{"url": "https://example.com"}]

    monkeypatch.setattr(
        search_agent,
        "search_multiple_queries",
        fake_search
    )

    result = search_agent.run_search_agent(
        "Искусственный интеллект",
        ["ИИ в образовании", "Риски ИИ"]
    )

    assert captured_queries == [
        "Искусственный интеллект",
        "ИИ в образовании",
        "Риски ИИ"
    ]
    assert len(result) == 1


def test_remove_duplicates():
    results = [
        {"url": "https://example.com/article"},
        {"url": "https://www.example.com/article/"},
        {"url": "https://another.com/article"},
        {"url": ""},
        {"title": "No URL"}
    ]

    result = search_service.remove_duplicates(results)

    assert len(result) == 2
    assert result[0]["url"] == "https://example.com/article"
    assert result[1]["url"] == "https://another.com/article"


def test_search_multiple_queries_respects_limit(monkeypatch):
    captured_queries = []

    def fake_search(query, max_res=5):
        captured_queries.append(query)
        return {
            "results": [{"url": f"https://example.com/{query}"}]
        }

    monkeypatch.setattr(
        search_service,
        "search_web",
        fake_search
    )

    result = search_service.search_multiple_queries(
        ["query1", "query2", "query3"],
        max_queries=2
    )

    assert len(captured_queries) == 2
    assert len(result) == 2


def test_search_multiple_queries_skips_failed_requests(monkeypatch):
    def fake_search(query, max_res=5):
        if query == "query1":
            return None

        return {
            "results": [
                {"url": "https://example.com/article"}
            ]
        }

    monkeypatch.setattr(
        search_service,
        "search_web",
        fake_search
    )

    result = search_service.search_multiple_queries(
        ["query1", "query2"]
    )

    assert len(result) == 1


def test_search_multiple_queries_removes_duplicates(monkeypatch):
    def fake_search(query, max_res=5):
        return {
            "results": [
                {"url": "https://example.com/article"},
                {"url": "https://other.com/article"}
            ]
        }

    monkeypatch.setattr(
        search_service,
        "search_web",
        fake_search
    )

    result = search_service.search_multiple_queries(
        ["query1", "query2"]
    )

    assert len(result) == 2

def test_search_multiple_queries_skips_empty_response(monkeypatch):
    def fake_search(query, max_res=3):
        return {}

    monkeypatch.setattr(
        search_service,
        "search_web",
        fake_search
    )

    result = search_service.search_multiple_queries(["query1"])

    assert result == []


def test_search_multiple_queries_skips_response_without_results(monkeypatch):
    def fake_search(query, max_res=3):
        return {"query": query}

    monkeypatch.setattr(
        search_service,
        "search_web",
        fake_search
    )

    result = search_service.search_multiple_queries(["query1"])

    assert result == []


def test_search_multiple_queries_keeps_valid_responses(monkeypatch):
    def fake_search(query, max_res=3):
        if query == "query1":
            return {}

        return {
            "results": [
                {"url": "https://example.com/article"}
            ]
        }

    monkeypatch.setattr(
        search_service,
        "search_web",
        fake_search
    )

    result = search_service.search_multiple_queries(
        ["query1", "query2"]
    )

    assert len(result) == 1
    assert result[0]["url"] == "https://example.com/article"

def test_remove_duplicates_skips_invalid_results():
    results = [
        None,
        "invalid result",
        123,
        {"url": "https://example.com/article"},
        {"url": ""}
    ]

    result = search_service.remove_duplicates(results)

    assert len(result) == 1
    assert result[0]["url"] == "https://example.com/article"

def test_search_web_retries_after_error(monkeypatch):
    attempts = []

    class FakeClient:
        def search(self, **kwargs):
            attempts.append(kwargs)

            if len(attempts) == 1:
                raise Exception("Temporary error")

            return {"results": [{"url": "https://example.com"}]}

    monkeypatch.setattr(
        search_service,
        "get_search_client",
        lambda: FakeClient()
    )
    monkeypatch.setattr(
        search_service.time,
        "sleep",
        lambda seconds: None
    )

    result = search_service.search_web("test query")

    assert len(attempts) == 2
    assert result["results"][0]["url"] == "https://example.com"
    
def test_search_web_returns_none_after_retries(monkeypatch):
    attempts = []

    class FakeClient:
        def search(self, **kwargs):
            attempts.append(kwargs)
            raise Exception("API error")

    monkeypatch.setattr(
        search_service,
        "get_search_client",
        lambda: FakeClient()
    )
    monkeypatch.setattr(
        search_service.time,
        "sleep",
        lambda seconds: None
    )

    result = search_service.search_web("test query")

    assert result is None
    assert len(attempts) == 2

def test_search_multiple_queries_uses_all_queries_by_default(monkeypatch):
    captured_queries = []

    def fake_search(query, max_res=3):
        captured_queries.append(query)
        return {
            "results": [
                {"url": f"https://example.com/{query}"}
            ]
        }

    monkeypatch.setattr(
        search_service,
        "search_web",
        fake_search
    )

    queries = [
        "topic",
        "question1",
        "question2",
        "question3",
        "question4",
        "question5"
    ]

    result = search_service.search_multiple_queries(queries)

    assert len(captured_queries) == 6
    assert set(captured_queries) == set(queries)
    assert len(result) == 6


def test_search_multiple_queries_interleaves_results(monkeypatch):
    def fake_search(query, max_res=3):
        return {
            "results": [
                {"url": f"https://example.com/{query}/{i}"}
                for i in range(3)
            ]
        }

    monkeypatch.setattr(
        search_service,
        "search_web",
        fake_search
    )

    result = search_service.search_multiple_queries(
        ["query1", "query2", "query3"]
    )

    assert [item["url"] for item in result] == [
        "https://example.com/query1/0",
        "https://example.com/query2/0",
        "https://example.com/query3/0",
        "https://example.com/query1/1",
        "https://example.com/query2/1",
        "https://example.com/query3/1",
        "https://example.com/query1/2",
        "https://example.com/query2/2",
        "https://example.com/query3/2"
    ]
