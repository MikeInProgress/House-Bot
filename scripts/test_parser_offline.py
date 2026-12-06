import json

from pathlib import Path
from collections import Counter
from dataclasses import asdict
from pprint import pprint
from housebot.validation.offer_validator import OfferValidator

from housebot.parsing.olx_offer_parser import OlxOfferParser


RAW_DATA_DIR = Path("debug/raw")


def main():

    parser = OlxOfferParser()
    validator = OfferValidator()

    validation_counts = Counter()

    valid_offers = 0
    warning_offers = 0
    invalid_offers = 0

    total_parsed = 0
    total_failed = 0

    property_types = Counter()
    transaction_types = Counter()

    files = sorted(RAW_DATA_DIR.glob("*.json"))

    if not files:
        raise SystemExit("No raw data files found.")

    for file_path in files:

        search_category = file_path.stem

        with file_path.open("r", encoding="utf-8") as file:
            raw_offers = json.load(file)

        parsed_offers = []
        failed = 0

        for ad in raw_offers:

            try:

                offer = parser.parse(ad, search_category)

            except (ValueError, TypeError, AttributeError) as error:

                failed += 1

                print(
                    f"[ERROR] Offer {ad.get('id')}: {error}"
                )

                continue

            if offer.property_type is None or offer.transaction_type is None:

                print("\n[UNKNOWN CLASSIFICATION]")
                print("Offer ID:", offer.id)
                print("Category ID:", offer.source_category_id)
                print("Property type:", offer.property_type)
                print("Transaction type:", offer.transaction_type)

                for param in ad.get("params") or []:

                    if param["key"] in {
                        "rodzaj_nieruchomosci",
                        "rodzajtransakcji"
                    }:
                        pprint(param)

            issues = validator.validate(offer)

            for issue in issues:

                validation_counts[
                    (issue.severity, issue.field, issue.code)
                ] += 1

            if any(issue.severity == "error" for issue in issues):

                invalid_offers += 1

            elif issues:

                warning_offers += 1

            else:

                valid_offers += 1


            parsed_offers.append(offer)

            property_types[offer.property_type] += 1
            transaction_types[offer.transaction_type] += 1

        total_parsed += len(parsed_offers)
        total_failed += failed

        print("\n" + "=" * 60)

        print("Category:", search_category)
        print("Raw offers:", len(raw_offers))
        print("Parsed offers:", len(parsed_offers))
        print("Failed offers:", failed)

        if parsed_offers:

            print("\nEXAMPLE DOMAIN OBJECT:")

            pprint(asdict(parsed_offers[0]))

    print("\n" + "=" * 60)
    print("FINAL SUMMARY")
    print("Parsed offers:", total_parsed)
    print("Failed offers:", total_failed)

    print("\nPROPERTY TYPES:")
    pprint(dict(property_types))

    print("\nTRANSACTION TYPES:")
    pprint(dict(transaction_types))


    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")

    print("Valid offers:", valid_offers)
    print("Offers with warnings:", warning_offers)
    print("Invalid offers:", invalid_offers)

    print("\nVALIDATION ISSUES:")

    for (severity, field, code), count in (
        validation_counts.most_common()
    ):

        print(
            f"{severity:10} "
            f"{field:25} "
            f"{code:25} "
            f"{count}"
        )
        
    if total_failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()