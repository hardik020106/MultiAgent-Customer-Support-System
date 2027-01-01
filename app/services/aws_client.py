import boto3    # boto3 is the AWS SDK for Python, which allows Python developers to write software that makes use of Amazon services like S3 and EC2.
from app.config import settings

def bedrock_runtime_client():
    kwargs = {"region_name": settings.aws_region}
    if settings.aws_access_key_id and settings.aws_secret_access_key:
        kwargs["aws_access_key_id"] = settings.aws_access_key_id
        kwargs["aws_secret_access_key"] = settings.aws_secret_access_key
        if settings.aws_session_token:
            kwargs["aws_session_token"] = settings.aws_session_token
    elif settings.aws_access_key_id or settings.aws_secret_access_key:
        raise ValueError("Both AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY must be provided together.")
    return boto3.client("bedrock-runtime", **kwargs)