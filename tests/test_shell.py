import pytest

from aws_switcher.shell import get_init_script


def test_bash_script_contains_wrapper():
    script = get_init_script("bash")
    assert "aws-switcher()" in script
    assert "PROMPT_COMMAND" in script
    assert "command aws-switcher" in script
    assert "eval" in script


def test_zsh_script_contains_wrapper():
    script = get_init_script("zsh")
    assert "aws-switcher()" in script
    assert "precmd_functions" in script
    assert "command aws-switcher" in script
    assert "eval" in script


def test_zsh_has_ps1_segment():
    script = get_init_script("zsh")
    assert "__aws_switcher_ps1_segment" in script
    assert "AWS_PROFILE" in script


def test_invalid_shell():
    with pytest.raises(ValueError, match="Unsupported shell"):
        get_init_script("fish")
