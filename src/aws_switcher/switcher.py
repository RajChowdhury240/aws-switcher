import click

from aws_switcher.profiles import Profile
from aws_switcher.state import set_current_profile
from aws_switcher.validate import validate_credentials


def switch_to_profile(profile: Profile, skip_validation: bool = False) -> bool:
    """Switch to the given profile. Returns True on success.

    Messages go to stderr so stdout stays clean for eval.
    """
    set_current_profile(profile.name)

    if skip_validation:
        click.echo("Switched to profile: {}".format(profile.name), err=True)
        click.echo("(credential validation skipped)", err=True)
        return True

    click.echo(
        "Switching to profile: {} ...".format(profile.name), err=True, nl=False
    )
    result = validate_credentials(profile.name)

    if result.success:
        click.echo(" OK", err=True)
        identity = result.identity
        click.echo("  Account:  {}".format(identity.account), err=True)
        click.echo("  ARN:      {}".format(identity.arn), err=True)
        if profile.region:
            click.echo("  Region:   {}".format(profile.region), err=True)
        return True
    else:
        click.echo(" FAILED", err=True)
        click.echo("  Error: {}".format(result.error), err=True)
        click.echo(
            "  Profile was set anyway. Credentials may need refresh.", err=True
        )
        return False
