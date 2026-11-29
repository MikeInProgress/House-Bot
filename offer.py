from dataclasses import dataclass
#model danych

@dataclass
class Offer:
    title: str | None
    price: int | None
    location: str | None
    area: float | None
    rooms: str | None
    transaction_type: str | None
    market_type: str | None
    url: str | None
