from unittest.mock import MagicMock, patch

from botocore.exceptions import ClientError, NoCredentialsError, ProfileNotFound

from aws_switcher.validate import validate_credentials


@patch("aws_switcher.validate.boto3.Session")
def test_successful_validation(mock_session_cls):
    mock_sts = MagicMock()
    mock_sts.get_caller_identity.return_value = {
        "Account": "123456789012",
        "Arn": "arn:aws:iam::123456789012:user/test",
        "UserId": "AIDAEXAMPLE",
    }
    mock_session_cls.return_value.client.return_value = mock_sts

    result = validate_credentials("default")
    assert result.success is True
    assert result.identity.account == "123456789012"
    assert result.identity.arn == "arn:aws:iam::123456789012:user/test"


@patch("aws_switcher.validate.boto3.Session")
def test_profile_not_found(mock_session_cls):
    mock_session_cls.side_effect = ProfileNotFound(profile="nope")

    result = validate_credentials("nope")
    assert result.success is False
    assert "not found" in result.error


@patch("aws_switcher.validate.boto3.Session")
def test_no_credentials(mock_session_cls):
    mock_session = MagicMock()
    mock_sts = MagicMock()
    mock_sts.get_caller_identity.side_effect = NoCredentialsError()
    mock_session.client.return_value = mock_sts
    mock_session_cls.return_value = mock_session

    result = validate_credentials("empty")
    assert result.success is False
    assert "No credentials" in result.error


@patch("aws_switcher.validate.boto3.Session")
def test_client_error(mock_session_cls):
    mock_session = MagicMock()
    mock_sts = MagicMock()
    mock_sts.get_caller_identity.side_effect = ClientError(
        {"Error": {"Code": "ExpiredToken", "Message": "Token expired"}},
        "GetCallerIdentity",
    )
    mock_session.client.return_value = mock_sts
    mock_session_cls.return_value = mock_session

    result = validate_credentials("expired")
    assert result.success is False
    assert "ExpiredToken" in result.error
