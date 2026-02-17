from unittest.mock import patch

from aws_switcher.profiles import Profile
from aws_switcher.selector import select_profile


def _make_profiles():
    return [
        Profile(name="default", region="us-east-1", source="both"),
        Profile(name="staging", region="eu-west-1", source="both"),
        Profile(name="sso-prod", region="us-west-2", sso_configured=True, source="config"),
    ]


@patch("aws_switcher.selector.TerminalMenu")
def test_select_returns_profile(mock_menu_cls):
    mock_menu_cls.return_value.show.return_value = 1
    profiles = _make_profiles()

    result = select_profile(profiles, current_profile="default")
    assert result.name == "staging"


@patch("aws_switcher.selector.TerminalMenu")
def test_select_cancelled(mock_menu_cls):
    mock_menu_cls.return_value.show.return_value = None
    profiles = _make_profiles()

    result = select_profile(profiles)
    assert result is None


def test_select_empty_list():
    result = select_profile([], current_profile=None)
    assert result is None


@patch("aws_switcher.selector.TerminalMenu")
def test_entries_contain_metadata(mock_menu_cls):
    mock_menu_cls.return_value.show.return_value = 0
    profiles = _make_profiles()

    select_profile(profiles, current_profile="default")

    # Check the entries passed to TerminalMenu
    entries = mock_menu_cls.call_args[0][0]
    assert " * default" in entries[0]
    assert "us-east-1" in entries[0]
    assert "   staging" in entries[1]
    assert "SSO" in entries[2]
