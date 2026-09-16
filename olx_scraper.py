class OlxScrapper:
    CARD_SELECTOR = '[data-cy="l-card"]'

    def __init__(self, page):
        self.page = page
    
    def open_page(self, url):
        response = self.page.goto(url)

        print("Status: ", response.status if response else None)
        print("URL: ", self.page.url)

    def get_cards(self):
        return self.page.locator(self.CARD_SELECTOR)