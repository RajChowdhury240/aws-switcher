import configparser
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class Profile:
    name: str
    region: Optional[str] = None
    output: Optional[str] = None
    source: str = ""  # "credentials", "config", or "both"
    has_credentials: bool = False
    sso_configured: bool = False
    role_arn: Optional[str] = None


def _credentials_path() -> Path:
    return Path(
        os.environ.get(
            "AWS_SHARED_CREDENTIALS_FILE", os.path.expanduser("~/.aws/credentials")
        )
    )


def _config_path() -> Path:
    return Path(
        os.environ.get("AWS_CONFIG_FILE", os.path.expanduser("~/.aws/config"))
    )


def discover_profiles() -> List[Profile]:
    """Discover all AWS profiles from credentials and config files.

    Returns a deduplicated list sorted alphabetically with 'default' first.
    """
    profiles: Dict[str, Profile] = {}

    # Parse credentials file
    creds_path = _credentials_path()
    if creds_path.is_file():
        parser = configparser.ConfigParser()
        try:
            parser.read(str(creds_path))
        except configparser.Error:
            pass
        else:
            for section in parser.sections():
                name = section
                if name not in profiles:
                    profiles[name] = Profile(name=name)
                profiles[name].has_credentials = True
                profiles[name].source = "credentials"

    # Parse config file
    config_path = _config_path()
    if config_path.is_file():
        parser = configparser.ConfigParser()
        try:
            parser.read(str(config_path))
        except configparser.Error:
            pass
        else:
            for section in parser.sections():
                # Config uses "profile xyz" prefix for non-default profiles
                if section.startswith("profile "):
                    name = section[8:]  # len("profile ") == 8
                else:
                    name = section

                if name not in profiles:
                    profiles[name] = Profile(name=name)

                cfg = dict(parser.items(section))
                profiles[name].region = cfg.get("region")
                profiles[name].output = cfg.get("output")
                profiles[name].sso_configured = "sso_start_url" in cfg
                profiles[name].role_arn = cfg.get("role_arn")

                if profiles[name].source == "credentials":
                    profiles[name].source = "both"
                elif profiles[name].source == "":
                    profiles[name].source = "config"

    # Sort: default first, then alphabetical
    return sorted(profiles.values(), key=lambda p: (p.name != "default", p.name))
