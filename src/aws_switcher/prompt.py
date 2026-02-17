from aws_switcher.state import get_current_profile


def get_prompt_segment(fmt: str = "plain") -> str:
    """Return a prompt-ready string showing the current AWS profile.

    Formats: plain, bash, zsh
    """
    profile = get_current_profile()
    if not profile:
        return ""

    segment = "[aws:{}]".format(profile)

    if fmt == "bash":
        return "\\[\\033[33m\\]{}\\[\\033[0m\\] ".format(segment)
    elif fmt == "zsh":
        return "%F{{yellow}}{}%f ".format(segment)
    else:
        return "{} ".format(segment)
