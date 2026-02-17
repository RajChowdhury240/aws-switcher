from aws_switcher.profiles import discover_profiles


def test_discover_profiles_finds_all():
    profiles = discover_profiles()
    names = [p.name for p in profiles]
    assert "default" in names
    assert "staging" in names
    assert "sso-prod" in names
    assert "role-dev" in names


def test_default_is_first():
    profiles = discover_profiles()
    assert profiles[0].name == "default"


def test_credentials_source():
    profiles = discover_profiles()
    by_name = {p.name: p for p in profiles}
    assert by_name["default"].source == "both"
    assert by_name["staging"].source == "both"
    assert by_name["sso-prod"].source == "config"


def test_region_parsed():
    profiles = discover_profiles()
    by_name = {p.name: p for p in profiles}
    assert by_name["default"].region == "us-east-1"
    assert by_name["staging"].region == "eu-west-1"
    assert by_name["sso-prod"].region == "us-west-2"


def test_sso_detected():
    profiles = discover_profiles()
    by_name = {p.name: p for p in profiles}
    assert by_name["sso-prod"].sso_configured is True
    assert by_name["default"].sso_configured is False


def test_role_arn_detected():
    profiles = discover_profiles()
    by_name = {p.name: p for p in profiles}
    assert by_name["role-dev"].role_arn == "arn:aws:iam::111111111111:role/Dev"
    assert by_name["default"].role_arn is None


def test_missing_credentials_file(monkeypatch, tmp_path):
    monkeypatch.setenv(
        "AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "nonexistent")
    )
    profiles = discover_profiles()
    # Should still find config-only profiles
    names = [p.name for p in profiles]
    assert "sso-prod" in names


def test_missing_both_files(monkeypatch, tmp_path):
    monkeypatch.setenv(
        "AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "nonexistent1")
    )
    monkeypatch.setenv("AWS_CONFIG_FILE", str(tmp_path / "nonexistent2"))
    profiles = discover_profiles()
    assert profiles == []


def test_has_credentials_flag():
    profiles = discover_profiles()
    by_name = {p.name: p for p in profiles}
    assert by_name["default"].has_credentials is True
    assert by_name["staging"].has_credentials is True
    assert by_name["sso-prod"].has_credentials is False
