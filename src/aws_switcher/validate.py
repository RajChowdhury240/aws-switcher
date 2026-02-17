from dataclasses import dataclass
from typing import Optional

import boto3
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError, ProfileNotFound


@dataclass
class CallerIdentity:
    account: str
    arn: str
    user_id: str


@dataclass
class ValidationResult:
    success: bool
    identity: Optional[CallerIdentity] = None
    error: Optional[str] = None


def validate_credentials(profile_name: str) -> ValidationResult:
    """Validate AWS credentials by calling STS GetCallerIdentity."""
    try:
        session = boto3.Session(profile_name=profile_name)
        sts = session.client("sts")
        response = sts.get_caller_identity()
        return ValidationResult(
            success=True,
            identity=CallerIdentity(
                account=response["Account"],
                arn=response["Arn"],
                user_id=response["UserId"],
            ),
        )
    except ProfileNotFound:
        return ValidationResult(
            success=False, error="Profile '{}' not found".format(profile_name)
        )
    except NoCredentialsError:
        return ValidationResult(
            success=False,
            error="No credentials configured for profile '{}'".format(profile_name),
        )
    except ClientError as e:
        code = e.response["Error"]["Code"]
        msg = e.response["Error"]["Message"]
        return ValidationResult(
            success=False, error="AWS error ({}): {}".format(code, msg)
        )
    except BotoCoreError as e:
        return ValidationResult(
            success=False, error="AWS SDK error: {}".format(e)
        )
    except Exception as e:
        return ValidationResult(
            success=False, error="Unexpected error: {}".format(e)
        )
