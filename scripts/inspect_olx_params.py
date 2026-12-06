import json

from pathlib import Path
from collections import Counter, defaultdict


RAW_DATA_DIR = Path("debug/raw")

INSPECTED_PARAMS = {
    "price",
    "price_per_m",
    "m",
    "area",
    "rooms",
    "floor_select",
    "market",
    "builttype",
    "type",
    "furniture",
    "winda",
    "rent",
    "pets",
    "parking",
    "kraj",
    "rodzajtransakcji",
    "rodzaj_nieruchomosci",
    "lazienki",
    "contactlanguage",
    "surroundings",
    "amenit_re",
}


def inspect_category(file_path: Path) -> None:

    with file_path.open("r", encoding="utf-8") as file:
        offers = json.load(file)

    grouped_offers = defaultdict(list)

    for ad in offers:

        category = ad.get("category") or {}
        category_id = category.get("id")

        grouped_offers[category_id].append(ad)

    print("\n" + "=" * 70)
    print("SOURCE:", file_path.name)

    for category_id, ads in grouped_offers.items():

        parameter_counts = Counter()
        parameter_examples = defaultdict(list)

        for ad in ads:

            params = ad.get("params") or []

            parameter_counts.update({
                param["key"]
                for param in params
            })

            for param in params:

                key = param["key"]

                if key not in INSPECTED_PARAMS:
                    continue

                example = {
                    "name": param.get("name"),
                    "type": param.get("type"),
                    "value": param.get("value")
                }

                examples = parameter_examples[key]

                if len(examples) < 3 and example not in examples:
                    examples.append(example)

        print("\nCATEGORY ID:", category_id)
        print("OFFERS:", len(ads))

        for key, count in parameter_counts.most_common():

            coverage = count / len(ads) * 100

            print(f"\nPARAMETER: {key}")
            print(f"Coverage: {coverage:.1f}%")

            for example in parameter_examples[key]:

                print(json.dumps(
                    example,
                    ensure_ascii=False
                ))


def main():

    files = sorted(RAW_DATA_DIR.glob("*.json"))

    if not files:
        raise SystemExit("No raw data files found.")

    for file_path in files:
        inspect_category(file_path)


if __name__ == "__main__":
    main()