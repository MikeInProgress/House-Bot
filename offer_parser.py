from urllib.parse import urljoin
from offer import Offer
import re

#Tytuł, cena, lokalizacja, powierzchnia, url


class OfferParser:
    BASE_URL = "https://www.olx.pl"

    def parse_card(self, card):
        raw_text = card.inner_text()

        lines = [
            line.strip()
            for line in raw_text.splitlines()
            if line.strip()
            ]

        title = lines[0] if lines else None

        price = self._extract_price(lines)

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

    def _extract_area(self, lines) -> float | None:
        for line in lines:
            #Pomijamy cene za m2
            if "zł/m2" in line:
                continue
            match = re.search(r"(\d+(?:[.,]\d+)?)\s*m²", line)

            if match:
                area_text = match.group(1)

                try:
                    area = float(area_text.replace(",", "."))
                    return area if area > 0 else None
                except ValueError:
                    return None
        return None
    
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
    
    def _extract_price(self, lines) -> int | None:
        
        for line in lines:
            if "zł/m²" in line or "zł/m²" in line:
                continue
            if "zł" not in line:
                continue

            match = re.search(r"(\d[\d\s]*(?:[.,]\d{1,2})?)\s*zł\b", line)

            if not match:
                continue

            price_text = match.group(1)

            #Usuway spacje z liczby
            price_text = re.sub(r"\s+","", price_text)

            #akceptujemy ceny wyrazone w pelnych złotych
            if not price_text.isdigit():
                continue
            return int(price_text)


        return None