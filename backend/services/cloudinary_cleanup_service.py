from datetime import datetime, timedelta, timezone

import cloudinary
import cloudinary.api
import cloudinary.uploader
from dotenv import load_dotenv

load_dotenv()


def cleanup_old_assets(days: int = 15):
    """
    Deletes all Cloudinary images and videos older than `days`.

    Returns:
        {
            "deleted_images": int,
            "deleted_videos": int
        }
    """

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    deleted_images = 0
    deleted_videos = 0

    # ----------------------------
    # Delete Images
    # ----------------------------

    next_cursor = None

    while True:
        response = cloudinary.api.resources(
            resource_type="image",
            type="upload",
            max_results=500,
            next_cursor=next_cursor,
        )

        for asset in response["resources"]:

            created = datetime.fromisoformat(
                asset["created_at"].replace("Z", "+00:00")
            )

            if created < cutoff:
                cloudinary.uploader.destroy(
                    asset["public_id"],
                    resource_type="image",
                )
                deleted_images += 1

        next_cursor = response.get("next_cursor")

        if not next_cursor:
            break

    # ----------------------------
    # Delete Videos
    # ----------------------------

    next_cursor = None

    while True:
        response = cloudinary.api.resources(
            resource_type="video",
            type="upload",
            max_results=500,
            next_cursor=next_cursor,
        )

        for asset in response["resources"]:

            created = datetime.fromisoformat(
                asset["created_at"].replace("Z", "+00:00")
            )

            if created < cutoff:
                cloudinary.uploader.destroy(
                    asset["public_id"],
                    resource_type="video",
                )
                deleted_videos += 1

        next_cursor = response.get("next_cursor")

        if not next_cursor:
            break

    return {
        "deleted_images": deleted_images,
        "deleted_videos": deleted_videos,
    }