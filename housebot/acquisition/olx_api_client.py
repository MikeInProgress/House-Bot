import requests
from urllib.parse import urlencode
from housebot.config.olx_config import (API_BASE_URL, REQUEST_TIMEOUT, CATEGORIES, DEFAULT_PARAMS)
from collections.abc import Iterator


class OlxApiClient:

    def __init__(self):
        self.base_url = API_BASE_URL
        self.timeout = REQUEST_TIMEOUT
        self.session = requests.Session()

    def build_initial_url(self, category: str) -> str:
        if category not in CATEGORIES:
            raise ValueError(f"Unknown category: {category}")
        
        params = DEFAULT_PARAMS.copy()

        params["category_id"] = CATEGORIES[category]

        return f"{self.base_url}?{urlencode(params)}"

    def fetch_page(self, url: str) -> dict:
        response = self.session.get(url, timeout=self.timeout)

        response.raise_for_status()
        return response.json()
    
    def get_next_url(self, response: dict) -> str | None:
        links = response["links"]

        next_link = links.get("next")

        if next_link is None:
            return None
        
        return next_link["href"]

    def iter_pages(self, category: str) -> Iterator[dict]:
        url = self.build_initial_url(category)

        visited_urls = set()

        while url is not None:
            if url in visited_urls:
                raise RuntimeError(f"Pagination loop detected: {url}")
        
            visited_urls.add(url)

            page = self.fetch_page(url)

            yield page

            url = self.get_next_url(page)

    def close(self) -> None:
        self.session.close()