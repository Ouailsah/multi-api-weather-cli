
from unittest.mock import Mock, patch
from main import get_coordinates, get_weather, main
import requests
import pytest

@pytest.fixture(autouse=True)
def mock_sleep():
    with patch("main.time.sleep") as m:
        yield m

@patch("main.requests.get")
def test_get_coordinates_success(mock_get):

    mock_get.return_value.json.return_value = {
        "results": [
            {
                "name": "Algiers",
                "latitude": 36.75,
                "longitude": 3.04
            }
        ]
    }

    result = get_coordinates("Algiers")

    assert result == ("Algiers", 36.75, 3.04)
    mock_get.assert_called_once()

@patch("main.requests.get")
def test_weather(mock_get):
    mock_get.return_value.json.return_value = {
        "current_weather": {
            "temperature": 22.5,
            "windspeed": 10.2
        }
    }
    result = get_weather(36.75, 3.04)
    assert result == {"temperature": 22.5, "windspeed": 10.2}

@patch("main.requests.get")
def test_get_coordinates_time_out(mock_get):
    mock_get.side_effect = requests.exceptions.Timeout
    with pytest.raises(ValueError):
        get_coordinates("Algiers")

@patch("main.requests.get")
def test_get_coordinates_http_error(mock_get):
    mock_get.return_value.raise_for_status.side_effect = requests.exceptions.HTTPError
    with pytest.raises(ValueError):
        get_coordinates("Algiers")

@patch("main.requests.get")
def test_get_coordinates_city_not_found(mock_get):
    mock_get.return_value.json.return_value = {"results": []}
    with pytest.raises(ValueError):
        get_coordinates("NonExistentCity")

@patch("main.requests.get")
def test_get_weather_time_out(mock_get):
    mock_get.side_effect = requests.exceptions.Timeout
    with pytest.raises(ValueError):
        get_weather(36.75, 3.04)

@patch("main.requests.get")
def test_get_weather_http_error(mock_get):
    mock_get.return_value.raise_for_status.side_effect = requests.exceptions.HTTPError
    with pytest.raises(ValueError):
        get_weather(36.75, 3.04)


@patch("main.requests.get")
def test_get_weather_invalid_json_gives_clear_error(mock_get):
    mock_get.return_value.json.side_effect = ValueError("bad json")
    with pytest.raises(ValueError, match="not valid JSON"):
        get_weather(36.75, 3.04)


@patch("main.requests.get")
def test_get_weather_missing_key(mock_get):
    mock_get.return_value.json.return_value = {}
    with pytest.raises(ValueError, match="current_weather"):
        get_weather(36.75, 3.04)

@patch("main.requests.get")
def test_get_weather_retries_after_timeout(mock_get):
    good_response = Mock()
    good_response.json.return_value = {"current_weather": {"temperature": 22.5}}
    mock_get.side_effect = [requests.exceptions.Timeout, good_response]

    result = get_weather(36.75, 3.04)

    assert result == {"temperature": 22.5}
    assert mock_get.call_count == 2
    
@patch("main.requests.get")
def test_get_weather_gives_up_after_three_failures(mock_get, mock_sleep):
    mock_get.side_effect = requests.exceptions.Timeout

    with pytest.raises(ValueError, match="Weather request failed"):
        get_weather(36.75, 3.04)

    assert mock_get.call_count == 3
    assert mock_sleep.call_count == 2

@patch("main.requests.get")
def test_get_coordinates_retries_after_timeout(mock_get):
    good_response = Mock()
    good_response.json.return_value = {
        "results": [
            {
                "name": "Algiers",
                "latitude": 36.75,
                "longitude": 3.04
            }
        ]
    }
    mock_get.side_effect = [requests.exceptions.Timeout, good_response]

    result = get_coordinates("Algiers")

    assert result == ("Algiers", 36.75, 3.04)
    assert mock_get.call_count == 2

@patch("main.requests.get")
def test_get_coordinates_gives_up_after_three_failures(mock_get, mock_sleep):
    mock_get.side_effect = requests.exceptions.Timeout

    with pytest.raises(ValueError, match="Geocoding request failed"):
        get_coordinates("Algiers")

    assert mock_get.call_count == 3
    assert mock_sleep.call_count == 2

@patch("main.requests.get")
def test_get_coordinates_invalid_json_gives_clear_error(mock_get):
    mock_get.return_value.json.side_effect = ValueError("bad json")
    with pytest.raises(ValueError, match="not valid JSON"):
        get_coordinates("Algiers")

@patch("main.requests.get")
def test_get_coordinates_missing_key(mock_get):
    mock_get.return_value.json.return_value = {"results": [{}]}
    with pytest.raises(ValueError, match="missing required fields"):
        get_coordinates("Algiers")

@patch("main.get_weather")
@patch("main.get_coordinates")
def test_main_prints_weather(mock_coords, mock_weather, monkeypatch, capsys):
    mock_coords.return_value = ("Algiers", 36.75, 3.04)
    mock_weather.return_value = {"temperature": 22.5, "windspeed": 10.2}
    monkeypatch.setattr("sys.argv", ["main.py", "Algiers"])

    main()

    assert capsys.readouterr().out.strip() == "Algiers: 22.5°C, wind 10.2 km/h"


@patch("main.get_coordinates")
def test_main_exits_with_message_on_error(mock_coords, monkeypatch):
    mock_coords.side_effect = ValueError("City 'Xyz' not found.")
    monkeypatch.setattr("sys.argv", ["main.py", "Xyz"])

    with pytest.raises(SystemExit) as exc:
        main()

    assert "not found" in str(exc.value)