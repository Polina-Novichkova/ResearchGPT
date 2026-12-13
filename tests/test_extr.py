import json
import pytest
import requests

from agents import extraction_agent as extraction


def test_clean_text():
    text = "Первый абзац\nПервый абзац\n\nВторой абзац"

    result = extraction.clean_text(text)

    assert result == "Первый абзац\n\nВторой абзац"


def test_extract_main_text(monkeypatch):
    expected = {
        "title": "Тестовая статья",
        "text": "Текст статьи"
    }

    def fake_extract(html, **kwargs):
        return json.dumps(expected)

    monkeypatch.setattr(extraction.trafilatura, "extract", fake_extract)

    result = extraction.extract_main_text("<html></html>")

    assert result == expected


def test_get_page_html_success(monkeypatch):
    class FakeResponse:
        text = "<html>Тестовая страница</html>"
        headers = {"Content-Type": "text/html"}

        def raise_for_status(self):
            pass

    monkeypatch.setattr(extraction, "check_robots", lambda url: True)
    monkeypatch.setattr(
        extraction.requests,
        "get",
        lambda url, timeout: FakeResponse()
    )

    result = extraction.get_page_html("https://example.com")

    assert result == "<html>Тестовая страница</html>"


def test_get_page_html_robots_denied(monkeypatch):
    monkeypatch.setattr(extraction, "check_robots", lambda url: False)

    result = extraction.get_page_html("https://example.com")

    assert result is None


def test_get_page_html_non_html(monkeypatch):
    class FakeResponse:
        text = "Это PDF"
        headers = {"Content-Type": "application/pdf"}

        def raise_for_status(self):
            pass

    monkeypatch.setattr(extraction, "check_robots", lambda url: True)
    monkeypatch.setattr(
        extraction.requests,
        "get",
        lambda url, timeout: FakeResponse()
    )

    result = extraction.get_page_html("https://example.com/file.pdf")

    assert result is None


@pytest.mark.parametrize(
    "error",
    [
        requests.exceptions.Timeout,
        requests.exceptions.ConnectionError,
        requests.exceptions.HTTPError
    ]
)
def test_get_page_html_request_errors(monkeypatch, error):
    monkeypatch.setattr(extraction, "check_robots", lambda url: True)

    def fake_get(url, timeout):
        raise error("Ошибка тестового запроса")

    monkeypatch.setattr(extraction.requests, "get", fake_get)

    result = extraction.get_page_html("https://example.com")

    assert result is None


def test_extract_from_url_success(monkeypatch):
    extracted_data = {
        "title": "Тестовая статья",
        "text": "А" * 150,
        "date": "2026-01-01",
        "hostname": "example.com",
        "author": "Автор"
    }

    monkeypatch.setattr(
        extraction,
        "get_page_html",
        lambda url: "<html></html>"
    )
    monkeypatch.setattr(
        extraction,
        "extract_main_text",
        lambda html: extracted_data
    )

    result = extraction.extract_from_url("https://example.com/article")

    assert result is not None
    assert result["title"] == "Тестовая статья"
    assert result["source"] == "example.com"
    assert result["author"] == "Автор"
    assert len(result["content"]) >= 100


def test_extract_from_url_short_content(monkeypatch):
    monkeypatch.setattr(
        extraction,
        "get_page_html",
        lambda url: "<html></html>"
    )
    monkeypatch.setattr(
        extraction,
        "extract_main_text",
        lambda html: {"text": "Слишком короткий текст"}
    )

    result = extraction.extract_from_url("https://example.com")

    assert result is None


def test_run_extraction_agent(monkeypatch):
    def fake_extract(url):
        if url == "https://example.com/good":
            return {"url": url, "content": "Текст"}
        return None

    monkeypatch.setattr(extraction, "extract_from_url", fake_extract)

    search_results = [
        {"url": "https://example.com/good"},
        {"url": "https://example.com/bad"},
        {"title": "Результат без URL"}
    ]

    result = extraction.run_extraction_agent(search_results)

    assert len(result) == 1
    assert result[0]["url"] == "https://example.com/good"

def test_extract_main_text_invalid_json(monkeypatch):
    def fake_extract(html, **kwargs):
        return "{invalid json"

    monkeypatch.setattr(
        extraction.trafilatura,
        "extract",
        fake_extract
    )

    result = extraction.extract_main_text("<html></html>")

    assert result is None


def test_run_extraction_agent_skips_invalid_results(monkeypatch):
    monkeypatch.setattr(
        extraction,
        "extract_from_url",
        lambda url: {"url": url, "content": "Текст"}
    )

    search_results = [
        None,
        "invalid result",
        {"url": "https://example.com/article"}
    ]

    result = extraction.run_extraction_agent(search_results)

    assert len(result) == 1
    assert result[0]["url"] == "https://example.com/article"
    

def test_run_extraction_agent_respects_limit(monkeypatch):
    captured_urls = []

    def fake_extract(url):
        captured_urls.append(url)
        return {"url": url, "content": "Текст"}

    monkeypatch.setattr(
        extraction,
        "extract_from_url",
        fake_extract
    )

    search_results = [
        {"url": f"https://example.com/{i}"}
        for i in range(8)
    ]

    result = extraction.run_extraction_agent(search_results)

    assert len(captured_urls) == 5
    assert len(result) == 5


def test_run_extraction_agent_skips_invalid_urls(monkeypatch):
    captured_urls = []

    def fake_extract(url):
        captured_urls.append(url)
        return {"url": url, "content": "Текст"}

    monkeypatch.setattr(
        extraction,
        "extract_from_url",
        fake_extract
    )

    search_results = [
        {"url": None},
        {"url": 123},
        {"url": ""},
        {"url": "   "},
        {"url": "https://example.com/article"}
    ]

    result = extraction.run_extraction_agent(search_results)

    assert captured_urls == ["https://example.com/article"]
    assert len(result) == 1


def test_extract_main_text_invalid_structure(monkeypatch):
    monkeypatch.setattr(
        extraction.trafilatura,
        "extract",
        lambda html, **kwargs: "[]"
    )

    result = extraction.extract_main_text("<html></html>")

    assert result is None


def test_extract_from_url_invalid_content_type(monkeypatch):
    monkeypatch.setattr(
        extraction,
        "get_page_html",
        lambda url: "<html></html>"
    )
    monkeypatch.setattr(
        extraction,
        "extract_main_text",
        lambda html: {"text": 123}
    )

    result = extraction.extract_from_url("https://example.com")

    assert result is None

