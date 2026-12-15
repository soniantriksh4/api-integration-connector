from unittest.mock import patch

import pytest

from integration_connector.client import IntegrationError, RestConnector


class FakeResponse:
    def __init__(self, payload: bytes):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self):
        return self.payload


def test_get_returns_json():
    connector = RestConnector("https://example.com")
    response = FakeResponse(b'[{"id": 1}]')
    with patch("urllib.request.urlopen", return_value=response):
        assert connector.get("users") == [{"id": 1}]


def test_get_rejects_non_retryable_http_error():
    import urllib.error

    connector = RestConnector("https://example.com")
    error = urllib.error.HTTPError(
        "https://example.com/users",
        404,
        "Not Found",
        {},
        None,
    )
    with (
        patch("urllib.request.urlopen", side_effect=error),
        pytest.raises(IntegrationError, match="HTTP 404"),
    ):
        connector.get("users")


def test_get_paginated_stops_at_limit():
    connector = RestConnector("https://example.com")
    with patch.object(
        connector,
        "get",
        side_effect=[
            [{"id": 1}, {"id": 2}],
            [{"id": 3}],
        ],
    ):
        assert [item["id"] for item in connector.get_paginated("users", limit=3, page_size=2)] == [1, 2, 3]
