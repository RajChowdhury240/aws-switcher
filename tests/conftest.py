import pytest


@pytest.fixture
def fake_aws_dir(tmp_path):
    """Create a fake ~/.aws directory with sample profiles."""
    aws_dir = tmp_path / ".aws"
    aws_dir.mkdir()

    credentials = aws_dir / "credentials"
    credentials.write_text(
        "[default]\n"
        "aws_access_key_id = AKIAIOSFODNN7EXAMPLE\n"
        "aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY\n\n"
        "[staging]\n"
        "aws_access_key_id = AKIAI44QH8DHBEXAMPLE\n"
        "aws_secret_access_key = je7MtGbClwBF/2Zp9Utk/h3yCo8nvbEXAMPLEKEY\n"
    )

    config = aws_dir / "config"
    config.write_text(
        "[default]\nregion = us-east-1\noutput = json\n\n"
        "[profile staging]\nregion = eu-west-1\noutput = yaml\n\n"
        "[profile sso-prod]\nregion = us-west-2\n"
        "sso_start_url = https://mycompany.awsapps.com/start\n"
        "sso_account_id = 123456789012\nsso_role_name = AdminRole\n\n"
        "[profile role-dev]\nrole_arn = arn:aws:iam::111111111111:role/Dev\n"
        "source_profile = default\nregion = ap-southeast-1\n"
    )

    return aws_dir


@pytest.fixture
def fake_state_dir(tmp_path):
    """Create a fake ~/.aws-switcher directory."""
    state_dir = tmp_path / ".aws-switcher"
    state_dir.mkdir()
    return state_dir


@pytest.fixture(autouse=True)
def isolate_env(fake_aws_dir, fake_state_dir, monkeypatch):
    """Isolate all tests from real AWS files and state."""
    monkeypatch.setenv(
        "AWS_SHARED_CREDENTIALS_FILE", str(fake_aws_dir / "credentials")
    )
    monkeypatch.setenv("AWS_CONFIG_FILE", str(fake_aws_dir / "config"))
    monkeypatch.setenv("AWS_SWITCHER_STATE_DIR", str(fake_state_dir))
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    monkeypatch.delenv("AWS_ACCESS_KEY_ID", raising=False)
    monkeypatch.delenv("AWS_SECRET_ACCESS_KEY", raising=False)
