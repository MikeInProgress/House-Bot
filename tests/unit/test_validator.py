from dataclasses import replace
from decimal import Decimal

import pytest

from housebot.models.offer import Offer
from housebot.validation.offer_validator import OfferValidator


@pytest.fixture
def valid_offer():

    return Offer(
        id=123,
        source="olx",
        source_category_id=14,
        search_category="apartments",
        title="Test apartment",
        url="https://example.com/offer/123",
        property_type="apartment",
        transaction_type="sale",
        price=Decimal("400000"),
        previous_price=None,
        price_per_m2=Decimal("8000"),
        currency="PLN",
        negotiable=False,
        area_m2=Decimal("50"),
        plot_area_m2=None,
        country="poland",
        region="Wielkopolskie",
        city="Poznań",
        created_at=None,
        refreshed_at=None,
    )


def test_valid_offer(valid_offer):

    issues = OfferValidator().validate(valid_offer)

    assert issues == []


@pytest.mark.parametrize(
    "price",
    [
        Decimal("-100"),
        Decimal("0"),
        Decimal("NaN"),
    ]
)
def test_invalid_price(valid_offer, price):

    offer = replace(valid_offer, price=price)

    issues = OfferValidator().validate(offer)

    assert any(
        issue.field == "price"
        and issue.severity == "error"
        for issue in issues
    )


def test_missing_price(valid_offer):

    offer = replace(valid_offer, price=None)

    issues = OfferValidator().validate(offer)

    assert any(
        issue.field == "price"
        and issue.severity == "warning"
        for issue in issues
    )


def test_unknown_property_type(valid_offer):

    offer = replace(valid_offer, property_type=None)

    issues = OfferValidator().validate(offer)

    assert any(
        issue.field == "property_type"
        and issue.severity == "warning"
        for issue in issues
    )


def test_invalid_area(valid_offer):

    offer = replace(
        valid_offer,
        area_m2=Decimal("-50")
    )

    issues = OfferValidator().validate(offer)

    assert any(
        issue.field == "area_m2"
        and issue.severity == "error"
        for issue in issues
    )

def test_exchange_without_price(valid_offer):

    offer = replace(
        valid_offer,
        transaction_type="exchange",
        price=None
    )

    issues = OfferValidator().validate(offer)

    assert issues == []