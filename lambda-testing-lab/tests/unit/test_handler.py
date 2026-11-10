import pytest
from src.app import lambda_handler


def test_calculate_area():
    event = {"length": 6, "width": 7}

    result = lambda_handler(event, None)

    assert result == {"area": 42}


def test_missing_width():
    event = {"length": 6}

    with pytest.raises(KeyError):
        lambda_handler(event, None)
