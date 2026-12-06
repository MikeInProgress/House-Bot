from decimal import Decimal

import pytest

from housebot.parsing.olx_offer_parser import OlxOfferParser


@pytest.fixture
def parser():
    return OlxOfferParser()


def create_offer(category_id, params):

    return {
        "id": 123456,
        "title": "Test property",
        "url": "https://example.com/property/123456",
        "category": {
            "id": category_id
        },
        "params": params,
        "location": {
            "city": {"name": "Poznań"},
            "region": {"name": "Wielkopolskie"}
        }
    }


def create_param(key, value, label=None):

    return {
        "key": key,
        "value": {
            "key": value,
            "label": label
        }
    }


def create_price(value, previous_value=None):

    return {
        "key": "price",
        "value": {
            "value": value,
            "previous_value": previous_value,
            "currency": "PLN",
            "negotiable": True
        }
    }


@pytest.mark.parametrize(
    "category_id,search_category,property_type,transaction_type",
    [
        (14, "apartments", "apartment", "sale"),
        (15, "apartments", "apartment", "rent"),
        (16, "apartments", "apartment", "exchange"),

        (18, "houses", "house", "sale"),
        (20, "houses", "house", "rent"),
        (22, "houses", "house", "exchange"),

        (24, "plot", "plot", "sale"),
        (25, "plot", "plot", "rent"),
        (1311, "plot", "plot", "exchange"),
    ]
)
def test_category_classification(
    parser,
    category_id,
    search_category,
    property_type,
    transaction_type
):

    ad = create_offer(category_id, [])

    offer = parser.parse(ad, search_category)

    assert offer.property_type == property_type
    assert offer.transaction_type == transaction_type


def test_apartment_parsing(parser):

    ad = create_offer(
        15,
        [
            create_price(2500),
            create_param("m", "45.35"),
            create_param("rooms", "two"),
            create_param("furniture", "yes"),
            create_param("winda", "Nie"),
            create_param("floor_select", "floor_2", "2"),
            create_param("rent", "400"),
        ]
    )

    offer = parser.parse(ad, "apartments")

    assert offer.price == Decimal("2500")
    assert offer.area_m2 == Decimal("45.35")
    assert offer.currency == "PLN"

    assert offer.attributes["rooms_min"] == 2
    assert offer.attributes["furnished"] is True
    assert offer.attributes["elevator"] is False
    assert offer.attributes["floor_code"] == "floor_2"

    assert offer.attributes["additional_rent"] == Decimal("400")


def test_house_area_mapping(parser):

    ad = create_offer(
        18,
        [
            create_param("m", "100"),
            create_param("area", "1500"),
            create_param(
                "floor_select",
                "floor_2",
                "Dwupiętrowy i więcej"
            ),
        ]
    )

    offer = parser.parse(ad, "houses")

    assert offer.area_m2 == Decimal("100")
    assert offer.plot_area_m2 == Decimal("1500")

    assert offer.attributes["storeys_code"] == "floor_2"
    assert offer.attributes["storeys_label"] == "Dwupiętrowy i więcej"

    assert "floor_code" not in offer.attributes


def test_plot_area_mapping(parser):

    ad = create_offer(
        24,
        [
            create_param("m", "1000"),
            create_param("type", "dzialki-budowlane"),
        ]
    )

    offer = parser.parse(ad, "plot")

    assert offer.property_type == "plot"
    assert offer.plot_area_m2 == Decimal("1000")

    assert offer.attributes["plot_type"] == "dzialki-budowlane"


def test_foreign_plot_classification(parser):

    ad = create_offer(
        4514,
        [
            create_param("rodzaj_nieruchomosci", "plot"),
            create_param("rodzajtransakcji", "sale"),
            create_param("kraj", "spain"),
            create_param("m", "500"),
        ]
    )

    offer = parser.parse(ad, "real-estate-abroad")

    assert offer.property_type == "plot"
    assert offer.transaction_type == "sale"
    assert offer.country == "spain"

    assert offer.plot_area_m2 == Decimal("500")
    assert offer.city is None
    assert offer.region is None


def test_exchange_without_price(parser):

    ad = create_offer(
        22,
        [
            create_param("m", "150"),
        ]
    )

    offer = parser.parse(ad, "houses")

    assert offer.transaction_type == "exchange"
    assert offer.price is None


def test_previous_price(parser):

    ad = create_offer(
        14,
        [
            create_price(400000, previous_value=450000),
        ]
    )

    offer = parser.parse(ad, "apartments")

    assert offer.price == Decimal("400000")
    assert offer.previous_price == Decimal("450000")


def test_multiple_values(parser):

    ad = create_offer(
        15,
        [
            create_param(
                "parking",
                ["w garażu", "parking strzeżony"]
            ),
        ]
    )

    offer = parser.parse(ad, "apartments")

    assert offer.attributes["parking"] == [
        "w garażu",
        "parking strzeżony"
    ]


def test_unknown_category(parser):

    ad = create_offer(999999, [])

    offer = parser.parse(ad, "unknown")

    assert offer.property_type is None
    assert offer.transaction_type is None


def test_invalid_decimal(parser):

    ad = create_offer(
        14,
        [
            create_param("m", "invalid"),
        ]
    )

    with pytest.raises(ValueError):
        parser.parse(ad, "apartments")


def test_missing_offer_id(parser):

    ad = create_offer(14, [])

    del ad["id"]

    with pytest.raises(ValueError):
        parser.parse(ad, "apartments")