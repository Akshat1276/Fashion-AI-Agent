import json
import os
import time

import requests

from dotenv import load_dotenv

load_dotenv()

INSTAGRAM_ACCESS_TOKEN = os.getenv("INSTAGRAM_ACCESS_TOKEN")
INSTAGRAM_ACCOUNT_ID = os.getenv("INSTAGRAM_ACCOUNT_ID")


class InstagramService:
    """
    Handles Instagram Graph API operations.
    """

    GRAPH_API_VERSION = "v23.0"

    def __init__(self):
        self.access_token = INSTAGRAM_ACCESS_TOKEN
        self.account_id = INSTAGRAM_ACCOUNT_ID

    def upload_media(self, image_url: str) -> str:
        """
        Creates a media container.

        Returns:
            Creation ID.
        """

        endpoint = (
            f"https://graph.facebook.com/"
            f"{self.GRAPH_API_VERSION}/"
            f"{self.account_id}/media"
        )

        payload = {
            "image_url": image_url,
            "access_token": self.access_token,
        }

        response = requests.post(endpoint, data=payload)
        if not response.ok:
            print(response.status_code)
            print(response.text)
            response.raise_for_status()

        return response.json()["id"]

    def publish_media(self, creation_id: str):
        """
        Publishes a media container.
        """

        endpoint = (
            f"https://graph.facebook.com/"
            f"{self.GRAPH_API_VERSION}/"
            f"{self.account_id}/media_publish"
        )

        payload = {
            "creation_id": creation_id,
            "access_token": self.access_token,
        }

        response = requests.post(endpoint, data=payload)
        response.raise_for_status()

        return response.json()

    def post_image(self, image_url: str):
        """
        Complete workflow.

        Upload image
            ↓
        Publish image
        """

        creation_id = self.upload_media(image_url)

        return self.publish_media(creation_id)

    def _poll_container(
        self,
        container_id: str,
        max_attempts: int = 15,
        interval: int = 2,
    ) -> str:
        """
        Polls a media container's status_code until FINISHED.
        Raises RuntimeError on ERROR or timeout.
        Returns the final status.
        """
        for _ in range(max_attempts):
            url = (
                f"https://graph.facebook.com/"
                f"{self.GRAPH_API_VERSION}/{container_id}"
            )
            params = {
                "fields": "status_code",
                "access_token": self.access_token,
            }
            r = requests.get(url, params=params)
            if r.ok:
                status = r.json().get("status_code")
                if status == "FINISHED":
                    return status
                elif status == "ERROR":
                    raise RuntimeError(
                        f"Instagram container {container_id} failed."
                    )
            time.sleep(interval)

        raise RuntimeError(
            f"Instagram container {container_id} timed out "
            f"after {max_attempts * interval}s."
        )

    def post_reel(
        self,
        video_url: str,
        caption: str = "",
    ) -> dict:
        """
        Publishes a video as an Instagram Reel.

        1. Create a media container with media_type="REELS" and video_url.
        2. Poll the container's status_code until FINISHED (video processing
           takes longer than images — uses longer timeout/backoff).
        3. Publish the container via media_publish.
        """
        # Step 1: Create Reel container
        endpoint = (
            f"https://graph.facebook.com/"
            f"{self.GRAPH_API_VERSION}/"
            f"{self.account_id}/media"
        )
        payload = {
            "media_type": "REELS",
            "video_url": video_url,
            "access_token": self.access_token,
        }
        if caption:
            payload["caption"] = caption

        response = requests.post(endpoint, data=payload)
        if not response.ok:
            raise RuntimeError(
                f"Failed to create Reel container: "
                f"{response.status_code} {response.text}"
            )
        container_id = response.json()["id"]

        # Step 2: Poll until FINISHED (longer timeout for video)
        self._poll_container(
            container_id,
            max_attempts=36,  # 36 * 5s = 3 minutes
            interval=5,
        )

        # Step 3: Publish
        return self.publish_media(container_id)

    def post_carousel(
        self,
        image_urls: list[str],
        caption: str = "",
    ) -> dict:
        """
        Publishes multiple images as an Instagram Carousel.

        1. Create child containers (is_carousel_item).
        2. Poll each child until FINISHED.
        3. Create parent carousel container.
        4. Publish.
        """
        # Step 1: Create child containers
        container_ids = []
        for url in image_urls:
            endpoint = (
                f"https://graph.facebook.com/"
                f"{self.GRAPH_API_VERSION}/"
                f"{self.account_id}/media"
            )
            payload = {
                "image_url": url,
                "is_carousel_item": "true",
                "access_token": self.access_token,
            }
            response = requests.post(endpoint, data=payload)
            if not response.ok:
                raise RuntimeError(
                    f"Failed to create carousel item for {url}: "
                    f"{response.status_code} {response.text}"
                )
            container_ids.append(response.json()["id"])

        # Step 2: Poll each child container
        for cid in container_ids:
            self._poll_container(
                cid,
                max_attempts=15,
                interval=2,
            )

        # Step 3: Create parent carousel container
        carousel_endpoint = (
            f"https://graph.facebook.com/"
            f"{self.GRAPH_API_VERSION}/"
            f"{self.account_id}/media"
        )
        carousel_payload = {
            "media_type": "CAROUSEL",
            "children": json.dumps(container_ids),
            "access_token": self.access_token,
        }
        if caption:
            carousel_payload["caption"] = caption

        response = requests.post(
            carousel_endpoint, data=carousel_payload
        )
        if not response.ok:
            raise RuntimeError(
                f"Failed to create carousel container: "
                f"{response.status_code} {response.text}"
            )
        carousel_container_id = response.json()["id"]

        # Step 4: Publish
        return self.publish_media(carousel_container_id)