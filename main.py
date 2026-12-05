from housebot.acquisition.olx_api_client import OlxApiClient
from requests.exceptions import RequestException

def main():
    client = OlxApiClient()

    total_pages = 0
    total_offers = 0
    unique_offers = {}
    pagination_completed = False

    try:
        for page_number, page in enumerate(
            client.iter_pages("apartments"), start=1
        ):
            offers = page["data"]

            total_pages = page_number
            total_offers += len(offers)

            for ad in offers:
                unique_offers[ad["id"]] = ad

            print("==============================")
            print("Page:", page_number)
            print("Offers:", len(offers))
            print("Total records:", total_offers)
            print("Unique offers:", len(unique_offers))

        pagination_completed = True

    except (RequestException, ValueError, RuntimeError) as error:

        print(f"\n[ERROR] Data acquisition failed: {error}")

        raise SystemExit(1) from error

    finally:
        client.close()

        print("\n========== FINAL SUMMARY ==========")
        print("Total pages:", total_pages)
        print("Total records:", total_offers)
        print("Unique offers:", len(unique_offers))
        print("Duplicates:", total_offers - len(unique_offers))
        print("Pagination completed:", pagination_completed)

if __name__ == "__main__":
    main()