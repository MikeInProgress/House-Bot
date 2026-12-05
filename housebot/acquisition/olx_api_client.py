import requests
from urllib.parse import urlencode
from housebot.config.olx_config import (API_BASE_URL, REQUEST_TIMEOUT, CATEGORIES, DEFAULT_PARAMS)
from collections.abc import Iterator
from time import sleep
from housebot.config.olx_config import (MAX_ATTEMPTS, RETRY_DELAY, RETRYABLE_STATUS_CODES)

class OlxApiClient:

    def __init__(self):
        self.base_url = API_BASE_URL
        self.timeout = REQUEST_TIMEOUT
        self.session = requests.Session()

    def _validate_page(self, page: dict) -> None:

        if not isinstance(page, dict):
            raise ValueError("Invalid API response type")

        if not isinstance(page.get("data"), list):
            raise ValueError("Missing or invalid data field")

        if not isinstance(page.get("links"), dict):
            raise ValueError("Missing or invalid links field")

        for ad in page["data"]:
            if not isinstance(ad, dict):
                raise ValueError("Invalid offer structure")

            if type(ad.get("id")) is not int:
                raise ValueError("Missing or invalid offer ID")

        links = page["links"]

        for name in ("self", "next"):

            if name == "next" and links.get(name) is None:
                continue

            link = links.get(name)

            if (
                not isinstance(link, dict)
                or not isinstance(link.get("href"), str)
                or not link["href"].strip()
            ):
                raise ValueError(f"Invalid pagination link: {name}")

    def build_initial_url(self, category: str) -> str:
        if category not in CATEGORIES:
            raise ValueError(f"Unknown category: {category}")
        
        params = DEFAULT_PARAMS.copy()

        params["category_id"] = CATEGORIES[category]

        return f"{self.base_url}?{urlencode(params)}"

    def fetch_page(self, url: str) -> dict:

        attempt = 1

        while True:
            try:
                response = self.session.get(url, timeout=self.timeout)
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as error:
                if attempt >= MAX_ATTEMPTS:
                    raise
                reason = str(error)
            else:
                if (response.status_code not in RETRYABLE_STATUS_CODES or attempt >= MAX_ATTEMPTS or response.headers.get("Retry-After")):
                    response.raise_for_status()
                    page = response.json()
                    self._validate_page(page)

                    return page
                reason = f'HTTP {response.status_code}'
            delay = RETRY_DELAY * (2 ** (attempt - 1))

            print(
                f"[RETRY] Attempt {attempt}/{MAX_ATTEMPTS} failed. "
                f"Reason: {reason}. "
                f"Retrying in {delay}s."
            )

            sleep(delay)

            attempt += 1

    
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