from unittest.mock import patch

import pytest
from click.testing import CliRunner

from aws_switcher.cli import main
from aws_switcher.state import set_current_profile
from aws_switcher.validate import CallerIdentity, ValidationResult


@pytest.fixture
def runner():
    return CliRunner()


def _get_output(result):
    """Get all output (stdout + stderr if available)."""
    out = result.output or ""
    if hasattr(result, "stderr") and result.stderr:
        out += result.stderr
    return out


def test_list_shows_profiles(runner):
    result = runner.invoke(main, ["list"])
    assert result.exit_code == 0
    assert "default" in result.output
    assert "staging" in result.output
    assert "sso-prod" in result.output


def test_list_marks_current(runner):
    set_current_profile("staging")
    result = runner.invoke(main, ["list"])
    assert result.exit_code == 0
    for line in result.output.splitlines():
        if "staging" in line:
            assert "*" in line
        elif "default" in line:
            assert line.strip().startswith("default")


def test_list_shows_metadata(runner):
    result = runner.invoke(main, ["list"])
    assert "us-east-1" in result.output
    assert "SSO" in result.output


@patch("aws_switcher.switcher.validate_credentials")
def test_use_valid_profile(mock_switch_validate, runner):
    mock_result = ValidationResult(
        success=True,
        identity=CallerIdentity(
            account="123456789012",
            arn="arn:aws:iam::123456789012:user/test",
            user_id="AIDA",
        ),
    )
    mock_switch_validate.return_value = mock_result

    result = runner.invoke(main, ["use", "staging"])
    assert result.exit_code == 0


def test_use_invalid_profile(runner):
    result = runner.invoke(main, ["use", "nonexistent"])
    assert result.exit_code == 1
    out = _get_output(result)
    assert "not found" in out


def test_use_no_validate(runner):
    result = runner.invoke(main, ["use", "staging", "--no-validate"])
    assert result.exit_code == 0


@patch("aws_switcher.cli.validate_credentials")
def test_status(mock_validate, runner):
    set_current_profile("default")
    mock_validate.return_value = ValidationResult(
        success=True,
        identity=CallerIdentity(
            account="123456789012",
            arn="arn:aws:iam::123456789012:user/test",
            user_id="AIDA",
        ),
    )
    result = runner.invoke(main, ["status"])
    assert result.exit_code == 0
    assert "default" in result.output
    assert "123456789012" in result.output
    assert "Valid" in result.output


def test_status_no_profile(runner):
    result = runner.invoke(main, ["status"])
    assert result.exit_code == 1
    out = _get_output(result)
    assert "No profile" in out


def test_export(runner):
    set_current_profile("staging")
    result = runner.invoke(main, ["export"])
    assert result.exit_code == 0
    assert "export AWS_PROFILE=" in result.output
    assert "staging" in result.output


def test_export_no_profile(runner):
    result = runner.invoke(main, ["export"])
    assert result.exit_code == 0
    assert "unset AWS_PROFILE" in result.output


def test_unset(runner):
    set_current_profile("staging")
    result = runner.invoke(main, ["unset"])
    assert result.exit_code == 0


def test_init_bash(runner):
    result = runner.invoke(main, ["init", "bash"])
    assert result.exit_code == 0
    assert "aws-switcher()" in result.output
    assert "PROMPT_COMMAND" in result.output


def test_init_zsh(runner):
    result = runner.invoke(main, ["init", "zsh"])
    assert result.exit_code == 0
    assert "aws-switcher()" in result.output
    assert "precmd_functions" in result.output


def test_version(runner):
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output
