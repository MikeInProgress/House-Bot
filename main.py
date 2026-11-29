from playwright.sync_api import sync_playwright
from offer import Offer
from olx_scraper import OlxScrapper
from offer_parser import OfferParser
from playwright.sync_api import TimeoutError as PlayWrightTimeoutError
def main():
    url = "https://www.olx.pl/nieruchomosci/mieszkania/" # TODO(m.szymanowski) Remove it to CLI ? or files


    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        scraper = OlxScrapper(page)
        parser = OfferParser()
        
        seen_urls = set()

        #Open first page to detect pagination
        scraper.open_page(url)

        last_page = scraper.get_last_page_number()

        print("Detected last page:", last_page)

        for page_number in range(1, last_page + 1):
            page_url = scraper.build_page_url(url,page_number)
            print(f"Opening page: {page_number}/{last_page}")
            print("URL: ", page_url)

            try:
                scraper.open_page(page_url)
            except PlayWrightTimeoutError:
                print(f"Timeout on page {page_number}. Skipping ...") #implement better version
                continue

            cards = scraper.get_cards()
            cards_count = cards.count()

            print("Offer cards:", cards_count)

            new_offers_count = 0

            for i in range(cards_count):
                card = cards.nth(i)
                offer = parser.parse_card(card)

                if not offer.url:
                    continue
                if offer.url in seen_urls:
                    continue

                seen_urls.add(offer.url)
                new_offers_count += 1

                print("---------------")
                print("Title:", offer.title)
                print("Price:", offer.price)
                print("Location:", offer.location)
                print("Area:", offer.area)
                print("URL:", offer.url)
            
            print("New unique offers on page:", new_offers_count)
        

        print("==============================")
        print("Finished.")
        print("Total unique offers:", len(seen_urls))

        """
        for page_number in range(1, max_pages+1):
            page_url = scraper.build_page_url(url, page_number)

            print("=======")
            print("Opening page: ", page_number)
            print("Url: ", url)

            scraper.open_page(url)
            cards = scraper.get_cards()

            print("Offer cards: ", cards.count())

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
            """
        

        input("Press Enter to close...")
        browser.close()



if __name__ == "__main__":
    main()