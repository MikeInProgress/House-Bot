from urllib.parse import urlparse, parse_qs

#Otwieranie stron
#Wyszukiwanie ogłoszeń
#Paginacja


class OlxScrapper:
    CARD_SELECTOR = '[data-cy="l-card"]'

    def __init__(self, page):
        self.page = page


    def build_page_url(self, base_url, page_number):
        return f"{base_url}?page={page_number}"
    
    def open_page(self, url):
        response = self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=15000
        )

        self.page.wait_for_selector(
            self.CARD_SELECTOR,
            timeout=10000
        )

        print("Status: ", response.status if response else None)
        print("URL: ", self.page.url)

        return response

    def get_cards(self):
        return self.page.locator(self.CARD_SELECTOR)
    
    def get_last_page_number(self):
        pagination_links = self.page.locator('a[href*="page="]') #mechanizm dzielenia duzej liczby danych na mniejsze fragmenty.

        page_number = []

        for i in range(pagination_links.count()):
            href = pagination_links.nth(i).get_attribute("href")

            if not href:
                continue

            parsed_url = urlparse(href)
            query_params = parse_qs(parsed_url.query)

            page_value = query_params.get("page", [""])[0]

            if page_value.isdigit():
                page_number.append(int(page_value))
            
        return max(page_number, default=1)