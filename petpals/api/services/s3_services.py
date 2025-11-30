import base64
import boto3
# from django.http import HttpResponse

from petpals.api.serializers.file_serializers import *

import uuid

import os
from dotenv import load_dotenv

load_dotenv()


def get_s3_client():

    return boto3.client(
        "s3",
        endpoint_url=os.getenv("S3_ENDPOINT"),
        aws_access_key_id=os.getenv("S3_ACCESS_KEY"),
        aws_secret_access_key=os.getenv("S3_SECRET_KEY"),
        region_name=os.getenv("S3_REGION"),
    )


def upload_to_s3(file):
    s3 = get_s3_client()

    uuid_text = uuid.uuid4()
    file_key = f"{uuid_text}_{file.name}"

    s3.upload_fileobj(file, os.getenv("S3_BUCKET"), file_key)

    expiration_time = 60 * 60 * 24
    url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": os.getenv("S3_BUCKET"), "Key": file_key},
        ExpiresIn=expiration_time,
    )

    return url, uuid_text


def get_from_s3(file):
    s3 = get_s3_client()

    file_key = f"{file.uuid_text}_{file.name}"

    expiration_time = 60 * 60 * 24
    url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": os.getenv("S3_BUCKET"), "Key": file_key},
        ExpiresIn=expiration_time,
    )

    return url


def get_object_from_s3(uuid_text, name):
    s3 = get_s3_client()

    file_key = f"{uuid_text}_{name}"

    s3_object = s3.get_object(Bucket=os.getenv("S3_BUCKET"), Key=file_key)
    
    file_data = s3_object['Body'].read()
    encoded = base64.b64encode(file_data).decode('utf-8')
    return encoded


def delete_from_s3(file):
    s3 = get_s3_client()

    file_key = f"{file.uuid_text}_{file.name}"

    s3.delete_object(Bucket=os.getenv("S3_BUCKET"), Key=file_key)

    return
