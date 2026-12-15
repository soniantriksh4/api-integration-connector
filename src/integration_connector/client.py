import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterable, Mapping
from typing import Any

LOGGER = logging.getLogger("integration_connector")


class IntegrationError(RuntimeError):
    """Raised when an API operation cannot be completed."""


class RestConnector:
    def __init__(
        self,
        base_url: str,
        token: str | None = None,
        timeout: float = 10.0,
        max_retries: int = 3,
        backoff_seconds: float = 0.5,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_seconds = backoff_seconds

    def get(self, path: str, params: Mapping[str, Any] | None = None) -> Any:
        url = f"{self.base_url}/{path.lstrip('/')}"
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"

        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            request = urllib.request.Request(url, headers=headers)
            try:
                LOGGER.info(
                    json.dumps(
                        {"event": "api_request", "method": "GET", "url": url, "attempt": attempt + 1}
                    )
                )
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    payload = response.read()
                    if not payload:
                        return None
                    return json.loads(payload.decode("utf-8"))
            except urllib.error.HTTPError as exc:
                last_error = exc
                if exc.code not in {429, 500, 502, 503, 504} or attempt >= self.max_retries:
                    raise IntegrationError(
                        f"API request failed with HTTP {exc.code}: {exc.reason}"
                    ) from exc
            except urllib.error.URLError as exc:
                last_error = exc
                if attempt >= self.max_retries:
                    raise IntegrationError(f"API request failed: {exc.reason}") from exc

            retry_after = getattr(last_error, "headers", {}).get("Retry-After")
            try:
                delay = float(retry_after) if retry_after else self.backoff_seconds * (2**attempt)
            except (TypeError, ValueError):
                delay = self.backoff_seconds * (2**attempt)
            LOGGER.warning(
                json.dumps(
                    {"event": "api_retry", "url": url, "attempt": attempt + 1, "delay_seconds": delay}
                )
            )
            time.sleep(delay)

        raise IntegrationError("API request exhausted retries")

    def get_paginated(
        self,
        path: str,
        limit: int = 100,
        page_size: int = 100,
        page_param: str = "_page",
        limit_param: str = "_limit",
    ) -> Iterable[Any]:
        page = 1
        yielded = 0
        while yielded < limit:
            remaining = limit - yielded
            current_page_size = min(page_size, remaining)
            payload = self.get(
                path,
                params={page_param: page, limit_param: current_page_size},
            )
            if not payload:
                break
            if not isinstance(payload, list):
                raise IntegrationError("Paginated response must be a JSON array")

            for item in payload:
                yield item
                yielded += 1
                if yielded >= limit:
                    break
            if len(payload) < current_page_size:
                break
            page += 1
