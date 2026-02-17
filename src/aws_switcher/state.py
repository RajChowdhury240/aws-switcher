import os
import tempfile
from pathlib import Path
from typing import Optional


def _state_dir() -> Path:
    return Path(
        os.environ.get("AWS_SWITCHER_STATE_DIR", os.path.expanduser("~/.aws-switcher"))
    )


def _state_file() -> Path:
    return _state_dir() / "current"


def get_current_profile() -> Optional[str]:
    """Read the currently selected profile from state file."""
    try:
        text = _state_file().read_text().strip()
        return text if text else None
    except FileNotFoundError:
        return None


def set_current_profile(profile_name: str) -> None:
    """Persist the selected profile name to state file (atomic write)."""
    state_dir = _state_dir()
    state_dir.mkdir(parents=True, exist_ok=True)

    fd, tmp_path = tempfile.mkstemp(dir=str(state_dir), prefix=".current-")
    try:
        os.write(fd, (profile_name + "\n").encode())
        os.close(fd)
        fd = -1
        target = str(_state_file())
        os.replace(tmp_path, target)
        os.chmod(target, 0o600)
    except Exception:
        if fd >= 0:
            os.close(fd)
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def clear_current_profile() -> None:
    """Remove the state file (unset profile)."""
    try:
        _state_file().unlink()
    except FileNotFoundError:
        pass
