import argparse

from collections import Counter
from itertools import islice
from requests.exceptions import RequestException

from housebot.acquisition.olx_api_client import OlxApiClient
from housebot.parsing.olx_offer_parser import OlxOfferParser
from housebot.validation.offer_validator import OfferValidator
from housebot.config.olx_config import CATEGORIES


def main(category: str, max_pages: int | None = None):

    client = OlxApiClient()
    parser = OlxOfferParser()
    validator = OfferValidator()

    total_pages = 0
    total_offers = 0

    unique_offers = {}
    accepted_offers = []

    parsed_count = 0
    parsing_failed = 0

    valid_count = 0
    warning_count = 0
    invalid_count = 0

    property_types = Counter()
    transaction_types = Counter()
    validation_counts = Counter()

    run_completed = False

    try:

        # DATA ACQUISITION

        pages = client.iter_pages(category)

        if max_pages is not None:
            pages = islice(pages, max_pages)

        for page_number, page in enumerate(pages, start=1):

            offers = page["data"]

            total_pages = page_number
            total_offers += len(offers)

            for ad in offers:
                unique_offers[ad["id"]] = ad

            print("=" * 50)
            print("Page:", page_number)
            print("Offers:", len(offers))
            print("Total records:", total_offers)
            print("Unique offers:", len(unique_offers))

        # DATA PROCESSING

        for ad in unique_offers.values():

            try:

                offer = parser.parse(ad, category)

            except (ValueError, TypeError, AttributeError) as error:

                parsing_failed += 1

                print(
                    f"[PARSING ERROR] Offer {ad['id']}: {error}"
                )

                continue

            parsed_count += 1

            property_types[offer.property_type] += 1
            transaction_types[offer.transaction_type] += 1

            # BUSINESS VALIDATION

            issues = validator.validate(offer)

            for issue in issues:

                validation_counts[
                    (issue.severity, issue.field, issue.code)
                ] += 1

            if any(issue.severity == "error" for issue in issues):

                invalid_count += 1
                continue

            if issues:
                warning_count += 1
            else:
                valid_count += 1

            accepted_offers.append(offer)

        run_completed = True

    except (RequestException, ValueError, RuntimeError) as error:

        print(f"\n[ERROR] Pipeline failed: {error}")

        raise SystemExit(1) from error

    finally:

        client.close()

        print("\n" + "=" * 60)
        print("HOUSE-BOT — FINAL SUMMARY")
        print("=" * 60)

        print("Category:", category)
        print("Page limit:", max_pages)
        print("Total pages:", total_pages)
        print("Total records:", total_offers)
        print("Unique offers:", len(unique_offers))
        print("Duplicates:", total_offers - len(unique_offers))

        print("\nDATA PROCESSING")

        print("Parsed offers:", parsed_count)
        print("Parsing failures:", parsing_failed)

        print("\nVALIDATION")

        print("Valid offers:", valid_count)
        print("Offers with warnings:", warning_count)
        print("Invalid offers:", invalid_count)
        print("Accepted offers:", len(accepted_offers))

        print("\nPROPERTY TYPES")
        print(dict(property_types))

        print("\nTRANSACTION TYPES")
        print(dict(transaction_types))

        print("\nVALIDATION ISSUES")
        print(dict(validation_counts))

        print("\nRun completed:", run_completed)

    if parsing_failed or invalid_count:
        raise SystemExit(1)


if __name__ == "__main__":

    arguments = argparse.ArgumentParser(
        description="House-Bot property acquisition and processing"
    )

    arguments.add_argument(
        "--category",
        choices=CATEGORIES.keys(),
        default="apartments"
    )

    arguments.add_argument(
        "--max-pages",
        type=int,
        default=None
    )

    args = arguments.parse_args()

    if args.max_pages is not None and args.max_pages < 1:
        arguments.error("--max-pages must be greater than zero")

    main(args.category, args.max_pages)