
import json
import uuid
from datetime import datetime, timezone
import boto3
import os
import tempfile
import logging
from urllib.parse import unquote_plus
from PIL import Image, UnidentifiedImageError

s3 = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")
ses = boto3.client("ses", region_name="ap-south-1")

table = dynamodb.Table("CloudCompressImages")

SENDER_EMAIL = "kruthikamaddukuri22@gmail.com"
RECIPIENT_EMAIL = "kruthikamaddukuri22@gmail.com"

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])

        if not key.startswith("uploads/") or key.endswith("/"):
            logger.info(f"Skipping unrelated object: {key}")
            continue

        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = os.path.join(temp_dir, "original")
            output_path = os.path.join(temp_dir, "compressed.jpg")

            s3.download_file(bucket, key, input_path)

            try:
                with Image.open(input_path) as image:
                    image.load()

                    if image.mode not in ("RGB", "L"):
                        image = image.convert("RGB")

                    image.save(
                        output_path,
                        format="JPEG",
                        quality=60,
                        optimize=True
                    )

            except (UnidentifiedImageError, OSError) as error:
                logger.warning(f"Invalid image {key}: {error}")
                continue

            filename = os.path.basename(key).rsplit(".", 1)[0]
            output_key = f"compressed/{filename}.jpg"

            s3.upload_file(
                output_path,
                bucket,
                output_key,
                ExtraArgs={"ContentType": "image/jpeg"}
            )

            original_size = os.path.getsize(input_path)
            compressed_size = os.path.getsize(output_path)

            table.put_item(
                Item={
                    "image_id": str(uuid.uuid4()),
                    "original_filename": os.path.basename(key),
                    "original_s3_path": f"s3://{bucket}/{key}",
                    "compressed_s3_path": f"s3://{bucket}/{output_key}",
                    "original_size": original_size,
                    "compressed_size": compressed_size,
                    "status": "COMPLETED",
                    "processed_at": datetime.now(timezone.utc).isoformat()
                }
            )

            download_url = s3.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": bucket,
                    "Key": output_key
                },
                ExpiresIn=3600
            )

            try:
                ses.send_email(
                    Source=SENDER_EMAIL,
                    Destination={
                        "ToAddresses": [RECIPIENT_EMAIL]
                    },
                    Message={
                        "Subject": {
                            "Data": "Your CloudCompress Image is Ready!"
                        },
                        "Body": {
                            "Text": {
                                "Data": (
                                    f"Hello!\n\n"
                                    f"Your image {filename} has been compressed successfully.\n\n"
                                    f"Original size: {original_size} bytes\n"
                                    f"Compressed size: {compressed_size} bytes\n\n"
                                    f"Download your compressed image here:\n"
                                    f"{download_url}\n\n"
                                    f"This secure download link expires in 1 hour.\n\n"
                                    f"Thank you for using CloudCompress!"
                                )
                            }
                        }
                    }
                )
                logger.info("Email sent successfully.")

            except Exception as error:
                logger.exception(f"Email sending failed: {error}")

            logger.info(f"Successfully compressed {key} to {output_key}")

    return {
        "statusCode": 200,
        "body": json.dumps("Image compression completed")
    }
