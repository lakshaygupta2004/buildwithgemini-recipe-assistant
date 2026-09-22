# Copyright 2026 Google LLC
import base64
import re
import time
from google import genai
from google.cloud import storage
from google.adk.tools import ToolContext
from google.genai import types

PROJECT_ID = "qwiklabs-gcp-02-38edf2234fc1"
BUCKET_NAME = "recipe-assistant-media-qwiklabs-gcp-02-38edf2234fc1"


def generate_recipe_video(
    dish_name: str,
    description: str = "",
    tool_context: ToolContext = None,
) -> str:
    """Generate a short culinary video clip for a recipe or dish.

    Args:
        dish_name: The name of the dish or recipe (e.g., 'Sizzling Garlic Butter Shrimp', 'Steaming Hot Ramen').
        description: Optional extra motion or culinary details (e.g., 'Steam rising from pan, sauce bubbling').
        tool_context: Injected context for saving artifacts into the session.

    Returns:
        The public HTTPS URL of the generated video stored in Cloud Storage.
    """
    prompt = (
        f"A cinematic culinary video of {dish_name}. "
        f"{description}. Appetizing food presentation, cooking motion."
    ).strip()

    # 1. Generate video using Google's Omni model (gemini-omni-flash-preview) in global region
    client = genai.Client(vertexai=True, project=PROJECT_ID, location="global")
    response = client.interactions.create(
        model="gemini-omni-flash-preview",
        input=prompt,
        response_modalities=["text", "video"],
    )

    video_bytes = None
    mime_type = "video/mp4"

    if hasattr(response, "steps") and response.steps:
        for step in response.steps:
            if hasattr(step, "content") and step.content:
                for part in step.content:
                    if hasattr(part, "data") and part.data:
                        d = part.data
                        if isinstance(d, str):
                            video_bytes = base64.b64decode(d)
                        elif isinstance(d, bytes):
                            video_bytes = d
                        if hasattr(part, "mime_type") and part.mime_type:
                            mime_type = part.mime_type
                        break

    if not video_bytes:
        return f"Failed to generate video for {dish_name}."

    # Create a safe filename
    slug = re.sub(r"[^a-zA-Z0-9_]+", "_", dish_name.lower()).strip("_")
    timestamp = int(time.time())
    ext = "mp4" if "mp4" in mime_type else "webm"
    filename = f"{slug}_{timestamp}.{ext}"

    # 2. (1) Save video artifact in Playground's Artifacts panel if tool_context is available
    if tool_context is not None:
        try:
            artifact_part = types.Part.from_bytes(data=video_bytes, mime_type=mime_type)
            tool_context.save_artifact(filename=filename, artifact=artifact_part)
        except Exception as e:
            print(f"Warning: save_artifact error: {e}")

    # 3. (2) Upload video bytes directly to public GCS bucket
    storage_client = storage.Client(project=PROJECT_ID)
    bucket = storage_client.bucket(BUCKET_NAME)
    object_name = f"recipe_videos/{filename}"
    blob = bucket.blob(object_name)

    blob.upload_from_string(video_bytes, content_type=mime_type)
    public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{object_name}"

    return (
        f"Generated cooking video for '{dish_name}':\n"
        f"Public URL: {public_url}"
    )
