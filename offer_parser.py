from urllib.parse import urljoin
from offer import Offer

class OfferParser:
    BASE_URL = "https://www.olx.pl"

    def parse_card(self, card):
        raw_text = card.inner_text()

        lines = [
            line.strip()
            for line in card.inner_text().splitlines()
            if line.strip()
            ]

        title = lines[0] if lines else None

        price = next(
            (
                line
                for line in lines
                if "zł" in line and "zł/m²" not in line
            ),
            None
        )

        area = self._extract_area(lines)

        location = self._extract_location(lines)

        url = self._extract_url(card)

        return Offer(
            title=title,
            price=price,
            location=location,
            area=area,
            rooms=None,
            transaction_type=None,
            market_type=None,
            url=url,
        )

    def _extract_area(self, lines):
        area_line = next(
            (line for line in lines if "m²" in line),
            None
        )
        
        if not area_line:
            return None
        
        return area_line.split(" - ", 1)[0]
    
    def _extract_location(self, lines):
        location_line = next(
            (
                line
                for line in lines
                if " - " in line and "m²" not in line
            ), 
            None
        ) 
        if not location_line:
            return None
        
        return location_line.split(" - ", 1)[0]
    
    def _extract_url(self, card):
        #link = card.locator('a[href*="/d/oferta/"]').first

        #if link.count() == 0:
        #    print("-> No offer URL found")
        #    return None
        
        #href = link.get_attribute("href")

        #if not href:
        #    return None
        
        #clean_href = href.split("?", 1)[0]
        
        #return urljoin(self.BASE_URL, clean_href)
        links = card.locator("a[href]")
        print("  -> Links found in card:", links.count())

        for i in range(links.count()):
            href = links.nth(i).get_attribute("href", timeout=1000)
            print(f"     Link {i + 1}: {href}")
            #Parser with https://www.otodom.pl/pl/oferta -> otoDom
            if href and "/d/oferta/" in href:
                clean_href = href.split("?", 1)[0]
                print("  -> Selected offer URL:", clean_href)

                return urljoin(self.BASE_URL, clean_href)

        print("  -> No matching offer URL found")
        return None