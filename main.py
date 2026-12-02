from housebot.acquisition.olx_api_client import OlxApiClient

def main():
    client = OlxApiClient()
    total_offers = 0

    try:
        for page_number, page in enumerate(client.iter_pages("apartments"), start=1 ):

            offers = page["data"]
            offers_count = len(offers)

            total_offers += offers_count

            print("==============================")
            print("Page:", page_number)
            print("Offers:", offers_count)
            print("Total offers:", total_offers)

            if page_number == 3:
                break
    finally:
        client.close()


if __name__ == "__main__":
    main()