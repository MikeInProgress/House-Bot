from collections import Counter
from itertools import islice
import json
from pathlib import Path

from housebot.acquisition.olx_api_client import OlxApiClient
from housebot.config.olx_config import CATEGORIES


def analyze_category(client, category: str, max_pages: int = 2):

    unique_offers = {}

    for page in islice(client.iter_pages(category), max_pages):

        for ad in page["data"]:
            unique_offers[ad["id"]] = ad

    save_raw_offers(category, unique_offers)
    parameter_counts = Counter()
    category_counts = Counter()

    for ad in unique_offers.values():

        params = ad.get("params") or []

        unique_keys = {
            param["key"]
            for param in params
        }

        parameter_counts.update(unique_keys)

        category_data = ad.get("category") or {}

        category_counts[category_data.get("id")] += 1

    total_offers = len(unique_offers)

    print("\n" + "=" * 50)
    print("Category:", category)
    print("Unique offers:", total_offers)
    print("Unique parameters:", len(parameter_counts))

    print("\nPARAMETERS:")

    for key, count in parameter_counts.most_common():

        coverage = count / total_offers * 100

        print(
            f"{key:25} "
            f"{count:4}/{total_offers} "
            f"({coverage:.1f}%)"
        )

    print("\nCATEGORY IDs:", dict(category_counts))

def save_raw_offers(category: str, offers: dict) -> None:

    output_dir = Path("debug/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{category}.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            list(offers.values()),
            file,
            ensure_ascii=False,
            indent=2
        )

    print(f"Raw offers saved: {output_file}")

def main():

    client = OlxApiClient()

    try:
        for category in CATEGORIES:

            analyze_category(
                client,
                category,
                max_pages=15
            )

    finally:
        client.close()


if __name__ == "__main__":
    main()