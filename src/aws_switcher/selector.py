from typing import List, Optional

from simple_term_menu import TerminalMenu

from aws_switcher.profiles import Profile


def select_profile(
    profiles: List[Profile], current_profile: Optional[str] = None
) -> Optional[Profile]:
    """Present an interactive TUI for profile selection.

    Returns the selected Profile, or None if the user cancelled.
    """
    if not profiles:
        return None

    entries = []
    for p in profiles:
        marker = " * " if p.name == current_profile else "   "
        meta = []
        if p.region:
            meta.append(p.region)
        if p.sso_configured:
            meta.append("SSO")
        if p.role_arn:
            meta.append("role")
        suffix = "  ({})".format(", ".join(meta)) if meta else ""
        entries.append("{}{}{}".format(marker, p.name, suffix))

    cursor_index = 0
    if current_profile:
        for i, p in enumerate(profiles):
            if p.name == current_profile:
                cursor_index = i
                break

    menu = TerminalMenu(
        entries,
        title="  AWS Profile Switcher\n  Type to search, arrows to navigate, Enter to select, Esc to cancel\n",
        cursor_index=cursor_index,
        search_key=None,
        search_highlight_style=("fg_yellow", "bold"),
        menu_cursor_style=("fg_cyan", "bold"),
        menu_highlight_style=("standout",),
        show_search_hint=True,
        clear_screen=False,
    )

    index = menu.show()
    if index is None:
        return None
    return profiles[index]
