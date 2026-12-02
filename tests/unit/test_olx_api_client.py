import pytest
from urllib.parse import urlparse, parse_qs
from housebot.acquisition.olx_api_client import OlxApiClient
from housebot.config.olx_config import DEFAULT_PARAMS


def test_build_apartments_url():

    client = OlxApiClient()

    try:
        url = client.build_initial_url("apartments")

        parsed_url = urlparse(url)
        params = parse_qs(parsed_url.query)

        assert params["category_id"] == ["1307"]
        assert params["offset"] == ["0"]
        assert params["limit"] == ["40"]

    finally:
        client.close()

def test_build_houses_url():

    client = OlxApiClient()

    try:
        url = client.build_initial_url("houses")

        params = parse_qs(urlparse(url).query)

        assert params["category_id"] == ["1309"]

    finally:
        client.close()

def test_unknown_category():

    client = OlxApiClient()

    try:
        with pytest.raises(ValueError):
            client.build_initial_url("unknown_category")

    finally:
        client.close()

def test_default_params_not_modified():

    client = OlxApiClient()

    original_params = DEFAULT_PARAMS.copy()

    try:
        client.build_initial_url("apartments")
        client.build_initial_url("houses")

        assert DEFAULT_PARAMS == original_params

    finally:
        client.close()