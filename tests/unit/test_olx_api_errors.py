import json
import pytest
import requests

from unittest.mock import Mock
from housebot.acquisition.olx_api_client import OlxApiClient

TEST_URL = "https://www.olx.pl/api/v1/offers"

@pytest.fixture
def client():
    api_client = OlxApiClient()
    yield api_client
    api_client.close()

@pytest.fixture
def mock_sleep(monkeypatch):
    sleep_mock = Mock()

    monkeypatch.setattr("housebot.acquisition.olx_api_client.sleep", sleep_mock)
    return sleep_mock

def create_response(status_code=200, payload=None):
    response = requests.Response()

    response.status_code = status_code
    response.url = TEST_URL
    response.encoding = "utf-8"

    if payload is None:
        payload = {
            "data": [{"id": 123456}],
            "metadata": {},
            "links": {
                "self": {"href": TEST_URL}
            }
        }

    response._content = json.dumps(payload).encode("utf-8")
    return response

def test_retry_after_timeout(client, mock_sleep):

    client.session.get = Mock(
        side_effect=[
            requests.exceptions.Timeout("Timeout"),
            create_response()
        ]
    )

    page = client.fetch_page(TEST_URL)

    assert len(page["data"]) == 1
    assert client.session.get.call_count == 2

    mock_sleep.assert_called_once_with(1)

def test_retry_after_server_error(client, mock_sleep):

    client.session.get = Mock(
        side_effect=[
            create_response(503),
            create_response()
        ]
    )

    page = client.fetch_page(TEST_URL)

    assert len(page["data"]) == 1
    assert client.session.get.call_count == 2

def test_retry_limit_exceeded(client, mock_sleep):

    client.session.get = Mock(
        return_value=create_response(503)
    )

    with pytest.raises(requests.exceptions.HTTPError):
        client.fetch_page(TEST_URL)

    assert client.session.get.call_count == 3
    assert mock_sleep.call_count == 2

    delays = [
        call.args[0]
        for call in mock_sleep.call_args_list
    ]

    assert delays == [1, 2]

@pytest.mark.parametrize("status_code", [403, 404, 429])
def test_non_retryable_http_error(
    client, mock_sleep, status_code
):

    client.session.get = Mock(
        return_value=create_response(status_code)
    )

    with pytest.raises(requests.exceptions.HTTPError):
        client.fetch_page(TEST_URL)

    assert client.session.get.call_count == 1

    mock_sleep.assert_not_called()

def test_retry_after_header(client, mock_sleep):

    response = create_response(503)
    response.headers["Retry-After"] = "60"

    client.session.get = Mock(return_value=response)

    with pytest.raises(requests.exceptions.HTTPError):
        client.fetch_page(TEST_URL)

    assert client.session.get.call_count == 1

    mock_sleep.assert_not_called()

def test_invalid_json(client, mock_sleep):

    response = create_response()
    response._content = b"Invalid JSON"

    client.session.get = Mock(return_value=response)

    with pytest.raises(requests.exceptions.JSONDecodeError):
        client.fetch_page(TEST_URL)

    mock_sleep.assert_not_called()

def test_missing_data_field(client):

    response = create_response(
        payload={
            "links": {
                "self": {"href": TEST_URL}
            }
        }
    )

    client.session.get = Mock(return_value=response)

    with pytest.raises(ValueError):
        client.fetch_page(TEST_URL)

def test_missing_offer_id(client):

    response = create_response(
        payload={
            "data": [{"title": "Test apartment"}],
            "links": {
                "self": {"href": TEST_URL}
            }
        }
    )

    client.session.get = Mock(return_value=response)

    with pytest.raises(ValueError):
        client.fetch_page(TEST_URL)

def test_invalid_next_link(client):

    response = create_response(
        payload={
            "data": [],
            "links": {
                "self": {"href": TEST_URL},
                "next": {"href": ""}
            }
        }
    )

    client.session.get = Mock(return_value=response)

    with pytest.raises(ValueError):
        client.fetch_page(TEST_URL)

def test_pagination_termination(client):

    client.session.get = Mock(
        return_value=create_response()
    )

    pages = list(client.iter_pages("apartments"))

    assert len(pages) == 1
    assert client.session.get.call_count == 1

def test_pagination_loop_detection(client):

    initial_url = client.build_initial_url("apartments")

    response = create_response(
        payload={
            "data": [{"id": 123456}],
            "links": {
                "self": {"href": initial_url},
                "next": {"href": initial_url}
            }
        }
    )

    client.session.get = Mock(return_value=response)

    with pytest.raises(
        RuntimeError,
        match="Pagination loop detected"
    ):
        list(client.iter_pages("apartments"))

    assert client.session.get.call_count == 1