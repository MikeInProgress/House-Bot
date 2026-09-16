from playwright.sync_api import sync_playwright
from offer import Offer
from olx_scraper import OlxScrapper
from offer_parser import OfferParser

def main():
    url = "https://www.olx.pl/nieruchomosci/mieszkania/" # TODO(m.szymanowski) Remove it to CLI ? or files

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        scraper = OlxScrapper(page)
        parser = OfferParser()
        
        scraper.open_page(url)

        cards = scraper.get_cards()

        print("Offer cards: ", cards.count())

        '''for i in range(cards.count()):
            card = cards.nth(i)
            offer = parser.parse_card(card)
            print("=============")
            print("Offer number: ", i+1)
            print(card.inner_text())'''
        
        for i in range(cards.count()):
            print("Parsing offer:", i + 1)

            card = cards.nth(i)
            offer = parser.parse_card(card)

            if not offer.url:
                print("Skipping offer without URL: ", i + 1)

            print("Parsed offer:", i + 1)
            print("=============")
            print("Title:", offer.title)
            print("Price:", offer.price)
            print("Location:", offer.location)
            print("Area:", offer.area)
            print("URL:", offer.url)

        input("Press Enter to close...")
        browser.close()



if __name__ == "__main__":
    main()