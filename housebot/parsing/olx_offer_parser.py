from decimal import Decimal, InvalidOperation

from housebot.models.offer import Offer

from housebot.config.olx_mapping import (
    CATEGORY_MAPPING,
    PROPERTY_TYPE_MAPPING,
    TRANSACTION_MAPPING,
    ROOMS_MAPPING,
    BOOLEAN_MAPPING,
)


class OlxOfferParser:

    @staticmethod
    def _decimal(value) -> Decimal | None:

        if value is None or value == "":
            return None

        try:
            result = Decimal(str(value))
        except (InvalidOperation, ValueError) as error:
            raise ValueError(
                f"Invalid decimal value: {value}"
            ) from error

        if not result.is_finite():
            raise ValueError("Non-finite decimal value")

        return result

    @staticmethod
    def _boolean(value) -> bool | None:

        if isinstance(value, bool):
            return value

        if isinstance(value, str):
            return BOOLEAN_MAPPING.get(
                value.strip().lower()
            )

        return None

    @staticmethod
    def _get_params(ad: dict) -> dict:

        params = ad.get("params")

        if params is None:
            return {}

        if not isinstance(params, list):
            raise ValueError("Invalid params structure")

        result = {}

        for param in params:

            if not isinstance(param, dict):
                raise ValueError("Invalid parameter")

            key = param.get("key")

            if not isinstance(key, str):
                raise ValueError("Invalid parameter key")

            value = param.get("value")

            if value is not None and not isinstance(value, dict):
                raise ValueError(
                    f"Invalid parameter value: {key}"
                )

            result[key] = value or {}

        return result

    @staticmethod
    def _get_value(params: dict, key: str):

        return params.get(key, {}).get("key")

    def _get_classification(
        self,
        category_id: int | None,
        params: dict
    ) -> tuple[str | None, str | None]:

        if category_id == 4514:

            property_key = self._get_value(
                params, "rodzaj_nieruchomosci"
            )

            transaction_key = self._get_value(
                params, "rodzajtransakcji"
            )

            return (
                PROPERTY_TYPE_MAPPING.get(property_key),
                TRANSACTION_MAPPING.get(transaction_key)
            )

        return CATEGORY_MAPPING.get(
            category_id, (None, None)
        )

    def _get_attributes(
        self,
        params: dict,
        category_id: int | None
    ) -> dict:

        attributes = {}

        common_mapping = {
            "builttype": "building_type",
            "market": "market_type",
            "type": "plot_type",
            "parking": "parking",
            "contactlanguage": "contact_languages",
            "surroundings": "surroundings",
            "amenit_re": "amenities",
        }

        for source_key, target_key in common_mapping.items():

            value = self._get_value(params, source_key)

            if value is not None:
                attributes[target_key] = value

        boolean_mapping = {
            "furniture": "furnished",
            "winda": "elevator",
            "pets": "pets_allowed",
        }

        for source_key, target_key in boolean_mapping.items():

            if source_key in params:

                attributes[target_key] = self._boolean(
                    self._get_value(params, source_key)
                )

        if "rooms" in params:

            rooms = self._get_value(params, "rooms")

            attributes["rooms_min"] = ROOMS_MAPPING.get(rooms)
            attributes["rooms_code"] = rooms

        if "rent" in params:

            attributes["additional_rent"] = self._decimal(
                self._get_value(params, "rent")
            )

        if "floor_select" in params:

            floor = params["floor_select"]

            if category_id in {18, 20, 22}:

                attributes["storeys_code"] = floor.get("key")
                attributes["storeys_label"] = floor.get("label")

            else:

                attributes["floor_code"] = floor.get("key")
                attributes["floor_label"] = floor.get("label")

        if "lazienki" in params:

            bathrooms = self._get_value(
                params, "lazienki"
            )

            attributes["bathrooms_code"] = bathrooms

            if bathrooms == "4 i więcej":
                attributes["bathrooms_min"] = 4

            elif isinstance(bathrooms, str) and bathrooms.isdecimal():
                attributes["bathrooms_min"] = int(bathrooms)

        return attributes

    def parse(self, ad: dict, search_category: str) -> Offer:

        if type(ad.get("id")) is not int:
            raise ValueError("Missing or invalid offer ID")

        params = self._get_params(ad)

        category = ad.get("category") or {}
        category_id = category.get("id")

        property_type, transaction_type = (
            self._get_classification(category_id, params)
        )

        price_data = params.get("price", {})

        location = ad.get("location") or {}

        city = (location.get("city") or {}).get("name")
        region = (location.get("region") or {}).get("name")

        if category_id == 4514:

            country = self._get_value(params, "kraj")

            # Foreign property location is not yet verified.
            city = None
            region = None

        else:
            country = "poland"

        area = self._decimal(
            self._get_value(params, "m")
        )

        plot_area = self._decimal(
            self._get_value(params, "area")
        )

        if property_type == "plot":
            plot_area = area

        return Offer(

            id=ad["id"],
            source="olx",
            source_category_id=category_id,
            search_category=search_category,

            title=ad.get("title"),
            url=ad.get("url"),

            property_type=property_type,
            transaction_type=transaction_type,

            price=self._decimal(
                price_data.get("value")
            ),

            previous_price=self._decimal(
                price_data.get("previous_value")
            ),

            price_per_m2=self._decimal(
                self._get_value(params, "price_per_m")
            ),

            currency=price_data.get("currency"),

            negotiable=self._boolean(
                price_data.get("negotiable")
            ),

            area_m2=area,
            plot_area_m2=plot_area,

            country=country,
            region=region,
            city=city,

            created_at=ad.get("created_time"),
            refreshed_at=ad.get("last_refresh_time"),

            attributes=self._get_attributes(
                params, category_id
            )
        )