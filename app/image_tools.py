# Copyright 2026 Google LLC
import time
import re
from google import genai
from google.genai import types
from google.cloud import storage
from google.adk.tools import ToolContext

PROJECT_ID = "qwiklabs-gcp-02-38edf2234fc1"
BUCKET_NAME = "recipe-assistant-media-qwiklabs-gcp-02-38edf2234fc1"


def generate_recipe_photo(
    dish_name: str,
    description: str = "",
    tool_context: ToolContext = None,
) -> str:
    """Generate a studio-quality presentation photo for a recipe or dish.

    Args:
        dish_name: The name of the dish or recipe (e.g., 'Garlic Rosemary Roasted Chicken', 'Lemon Mint Tea').
        description: Optional extra visual details or plating style.
        tool_context: Injected context for saving artifacts into the session.

    Returns:
        The public HTTPS URL of the generated image stored in Cloud Storage.
    """
    prompt = (
        f"A professional studio food photograph of {dish_name}. "
        f"{description}. Beautifully plated on fine tableware with fresh herbs garnish, "
        f"warm ambient restaurant lighting, shallow depth of field, 8k resolution food photography."
    ).strip()

    # 1. Generate image using gemini-3.1-flash-lite-image in global region
    client = genai.Client(vertexai=True, project=PROJECT_ID, location="global")
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-image",
        contents=prompt,
        config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
    )

    image_bytes = None
    mime_type = "image/jpeg"

    if response.candidates and response.candidates[0].content and response.candidates[0].content.parts:
        for part in response.candidates[0].content.parts:
            if part.inline_data:
                image_bytes = part.inline_data.data
                if part.inline_data.mime_type:
                    mime_type = part.inline_data.mime_type
                break

    if not image_bytes:
        return f"Failed to generate photo for {dish_name}."

    # Create a safe filename
    slug = re.sub(r"[^a-zA-Z0-9_]+", "_", dish_name.lower()).strip("_")
    timestamp = int(time.time())
    filename = f"{slug}_{timestamp}.jpg"

    # 2. (1) Save image artifact in Playground's Artifacts panel if tool_context available
    if tool_context is not None:
        try:
            artifact_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
            tool_context.save_artifact(filename=filename, artifact=artifact_part)
        except Exception as e:
            print(f"Warning: save_artifact error: {e}")

    # 3. (2) Upload image bytes directly to public GCS bucket
    storage_client = storage.Client(project=PROJECT_ID)
    bucket = storage_client.bucket(BUCKET_NAME)
    object_name = f"recipe_photos/{filename}"
    blob = bucket.blob(object_name)

    blob.upload_from_string(image_bytes, content_type=mime_type)
    public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{object_name}"

    return (
        f"Generated presentation photo for '{dish_name}':\n"
        f"Public URL: {public_url}"
    )
