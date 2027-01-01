from unittest.mock import MagicMock, patch

import llm
import pytest
from google.genai.errors import APIError


def make_api_error(code):
    return APIError(
        code=code,
        response_json={"error": {"message": "Test API error"}}
    )


@patch("llm.client.models.generate_content")
def test_generate_response_success(mock_generate):
    mock_generate.return_value = MagicMock()

    response = llm.generate_response(contents="Hello")

    assert response is not None
    assert mock_generate.call_count == 1


@patch("llm.time.sleep")
@patch("llm.client.models.generate_content")
def test_generate_response_retries_on_503(mock_generate, mock_sleep):
    mock_generate.side_effect = [
        make_api_error(503),
        MagicMock()
    ]

    response = llm.generate_response(contents="Hello")

    assert response is not None
    assert mock_generate.call_count == 2
    mock_sleep.assert_called_once_with(2)


@patch("llm.time.sleep")
@patch("llm.client.models.generate_content")
def test_generate_response_fails_after_retry(mock_generate, mock_sleep):
    error = make_api_error(503)
    mock_generate.side_effect = [error, error]

    with pytest.raises(APIError):
        llm.generate_response(contents="Hello")

    assert mock_generate.call_count == 2
    mock_sleep.assert_called_once_with(2)


@patch("llm.time.sleep")
@patch("llm.client.models.generate_content")
def test_generate_response_does_not_retry_on_400(
    mock_generate,
    mock_sleep
):
    mock_generate.side_effect = make_api_error(400)

    with pytest.raises(APIError):
        llm.generate_response(contents="Hello")

    assert mock_generate.call_count == 1
    mock_sleep.assert_not_called()