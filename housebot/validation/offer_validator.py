from dataclasses import dataclass
from decimal import Decimal

from housebot.models.offer import Offer


@dataclass(frozen=True)
class ValidationIssue:
    severity: str
    field: str
    code: str


class OfferValidator:

    def validate(self, offer: Offer) -> list[ValidationIssue]:

        issues = []

        if type(offer.id) is not int or offer.id <= 0:

            issues.append(
                ValidationIssue(
                    "error", "id", "invalid_id"
                )
            )

        numeric_fields = {
            "price": offer.price,
            "previous_price": offer.previous_price,
            "price_per_m2": offer.price_per_m2,
            "area_m2": offer.area_m2,
            "plot_area_m2": offer.plot_area_m2,
        }

        for field, value in numeric_fields.items():

            if value is None:
                continue

            if (
                not isinstance(value, Decimal)
                or not value.is_finite()
                or value <= 0
            ):

                issues.append(
                    ValidationIssue(
                        "error", field, "invalid_numeric_value"
                    )
                )

        required_information = {
            "area_m2": offer.area_m2,
            "property_type": offer.property_type,
            "transaction_type": offer.transaction_type,
            "country": offer.country,
            "title": offer.title,
            "url": offer.url,
        }

        if offer.transaction_type in {"sale", "rent"}:
            required_information["price"] = offer.price

        for field, value in required_information.items():

            if value is None or value == "":

                issues.append(
                    ValidationIssue(
                        "warning", field, "missing_value"
                    )
                )

        if offer.price is not None and not offer.currency:

            issues.append(
                ValidationIssue(
                    "warning", "currency", "missing_currency"
                )
            )

        if offer.country == "poland" and not offer.city:

            issues.append(
                ValidationIssue(
                    "warning", "city", "missing_city"
                )
            )

        return issues