from aws_switcher.state import (
    clear_current_profile,
    get_current_profile,
    set_current_profile,
)


def test_get_returns_none_when_no_state():
    assert get_current_profile() is None


def test_set_and_get_roundtrip():
    set_current_profile("my-profile")
    assert get_current_profile() == "my-profile"


def test_set_overwrites():
    set_current_profile("first")
    set_current_profile("second")
    assert get_current_profile() == "second"


def test_clear():
    set_current_profile("my-profile")
    clear_current_profile()
    assert get_current_profile() is None


def test_clear_when_no_state():
    # Should not raise
    clear_current_profile()


def test_creates_directory(monkeypatch, tmp_path):
    new_dir = tmp_path / "new-state-dir"
    monkeypatch.setenv("AWS_SWITCHER_STATE_DIR", str(new_dir))
    set_current_profile("test")
    assert get_current_profile() == "test"
    assert new_dir.exists()
