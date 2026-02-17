import os
import shlex
import sys

import click

from aws_switcher import __version__
from aws_switcher.profiles import discover_profiles
from aws_switcher.selector import select_profile
from aws_switcher.state import clear_current_profile, get_current_profile
from aws_switcher.switcher import switch_to_profile
from aws_switcher.validate import validate_credentials


def _print_export_hint() -> None:
    if "_AWS_SWITCHER_SHELL_WRAPPER" not in os.environ:
        click.echo(
            "\nHint: Run 'eval $(aws-switcher export)' to apply to current shell,\n"
            "or set up shell integration: aws-switcher init bash|zsh",
            err=True,
        )


@click.group(invoke_without_command=True)
@click.version_option(version=__version__, prog_name="aws-switcher")
@click.option("--no-validate", is_flag=True, help="Skip credential validation after switching")
@click.pass_context
def main(ctx: click.Context, no_validate: bool) -> None:
    """AWS Profile Switcher - interactively switch between AWS CLI profiles."""
    ctx.ensure_object(dict)
    ctx.obj["no_validate"] = no_validate
    if ctx.invoked_subcommand is None:
        _interactive_select(no_validate)


@main.command("use")
@click.argument("profile_name")
@click.option("--no-validate", is_flag=True, help="Skip credential validation")
def use_profile(profile_name: str, no_validate: bool) -> None:
    """Switch to a specific profile by name."""
    profiles = discover_profiles()
    profile_names = {p.name for p in profiles}

    if profile_name not in profile_names:
        click.echo("Error: Profile '{}' not found.".format(profile_name), err=True)
        click.echo(
            "Available: {}".format(", ".join(sorted(profile_names))), err=True
        )
        sys.exit(1)

    profile = next(p for p in profiles if p.name == profile_name)
    success = switch_to_profile(profile, skip_validation=no_validate)
    _print_export_hint()
    sys.exit(0 if success else 1)


@main.command("list")
def list_profiles() -> None:
    """List all available AWS profiles."""
    profiles = discover_profiles()
    current = get_current_profile()

    if not profiles:
        click.echo("No AWS profiles found.", err=True)
        click.echo(
            "Configure profiles in ~/.aws/credentials or ~/.aws/config", err=True
        )
        sys.exit(1)

    for p in profiles:
        marker = "*" if p.name == current else " "
        meta_parts = []
        if p.region:
            meta_parts.append(p.region)
        if p.sso_configured:
            meta_parts.append("SSO")
        if p.role_arn:
            meta_parts.append("role")
        meta = "  ({})".format(", ".join(meta_parts)) if meta_parts else ""
        click.echo("  {} {}{}".format(marker, p.name, meta))


@main.command("status")
def show_status() -> None:
    """Show current profile, account ID, and region."""
    current = get_current_profile()
    if not current:
        click.echo("No profile currently selected.", err=True)
        sys.exit(1)

    click.echo("Profile: {}".format(current))

    profiles = discover_profiles()
    profile = next((p for p in profiles if p.name == current), None)
    if profile and profile.region:
        click.echo("Region:  {}".format(profile.region))

    result = validate_credentials(current)
    if result.success:
        click.echo("Account: {}".format(result.identity.account))
        click.echo("ARN:     {}".format(result.identity.arn))
        click.echo("Status:  Valid")
    else:
        click.echo("Status:  INVALID - {}".format(result.error))


@main.command("export")
def export_env() -> None:
    """Print shell export commands for the current profile.

    Usage: eval $(aws-switcher export)
    """
    current = get_current_profile()
    if current:
        click.echo("export AWS_PROFILE={}".format(shlex.quote(current)))
    else:
        click.echo("unset AWS_PROFILE")


@main.command("unset")
def unset_profile() -> None:
    """Clear the current profile selection."""
    clear_current_profile()
    click.echo("Profile cleared.", err=True)
    _print_export_hint()


@main.command("init")
@click.argument("shell", type=click.Choice(["bash", "zsh"]))
def init_shell(shell: str) -> None:
    """Print shell init script for bash or zsh integration.

    Add to your shell rc file:

      eval "$(aws-switcher init bash)"   # for bash

      eval "$(aws-switcher init zsh)"    # for zsh
    """
    from aws_switcher.shell import get_init_script

    click.echo(get_init_script(shell))


def _interactive_select(no_validate: bool) -> None:
    """Run the interactive profile selector."""
    profiles = discover_profiles()
    if not profiles:
        click.echo("No AWS profiles found.", err=True)
        click.echo(
            "Configure profiles in ~/.aws/credentials or ~/.aws/config", err=True
        )
        sys.exit(1)

    current = get_current_profile()
    selected = select_profile(profiles, current_profile=current)

    if selected is None:
        click.echo("No profile selected.", err=True)
        sys.exit(0)

    success = switch_to_profile(selected, skip_validation=no_validate)
    _print_export_hint()
    sys.exit(0 if success else 1)
