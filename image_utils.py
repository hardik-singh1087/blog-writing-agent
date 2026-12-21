from urllib.parse import quote
import requests


def generate_image_bytes(prompt: str) -> bytes:
    """Generate an image via Pollinations.ai free classic endpoint (no API key required)."""
    encoded = quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=768&height=432"
    resp = requests.get(url, timeout=90)
    resp.raise_for_status()
    return resp.content
