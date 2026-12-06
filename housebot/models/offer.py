from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any


@dataclass
class Offer:

    # Identification
    id: int
    source: str
    source_category_id: int | None
    search_category: str

    title: str | None
    url: str | None

    # Classification
    property_type: str | None
    transaction_type: str | None

    # Financial information
    price: Decimal | None
    previous_price: Decimal | None
    price_per_m2: Decimal | None
    currency: str | None
    negotiable: bool | None

    # Dimensions
    area_m2: Decimal | None
    plot_area_m2: Decimal | None

    # Location
    country: str | None
    region: str | None
    city: str | None

    # Timestamps
    created_at: str | None
    refreshed_at: str | None

    # Property-specific attributes
    attributes: dict[str, Any] = field(default_factory=dict)