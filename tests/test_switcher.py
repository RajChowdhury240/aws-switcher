from unittest.mock import patch

from aws_switcher.profiles import Profile
from aws_switcher.state import get_current_profile
from aws_switcher.switcher import switch_to_profile
from aws_switcher.validate import CallerIdentity, ValidationResult


@patch("aws_switcher.switcher.validate_credentials")
def test_switch_success(mock_validate):
    mock_validate.return_value = ValidationResult(
        success=True,
        identity=CallerIdentity(
            account="123456789012",
            arn="arn:aws:iam::123456789012:user/test",
            user_id="AIDA",
        ),
    )
    profile = Profile(name="staging", region="eu-west-1")
    result = switch_to_profile(profile)

    assert result is True
    assert get_current_profile() == "staging"


@patch("aws_switcher.switcher.validate_credentials")
def test_switch_validation_fails(mock_validate):
    mock_validate.return_value = ValidationResult(
        success=False, error="Token expired"
    )
    profile = Profile(name="expired")
    result = switch_to_profile(profile)

    assert result is False
    # Profile is still set even when validation fails
    assert get_current_profile() == "expired"


def test_switch_skip_validation():
    profile = Profile(name="nocheck")
    result = switch_to_profile(profile, skip_validation=True)

    assert result is True
    assert get_current_profile() == "nocheck"
