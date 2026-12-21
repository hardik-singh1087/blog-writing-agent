import base64
import os
import requests


def generate_image_bytes(prompt: str, steps: int = 4) -> bytes:
    """Generate an image via Cloudflare Workers AI (FLUX.1 [schnell])."""
    account_id = os.environ["CLOUDFLARE_ACCOUNT_ID"]
    token = os.environ["CLOUDFLARE_API_TOKEN"]

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/{account_id}"
        "/ai/run/@cf/black-forest-labs/flux-1-schnell"
    )
    resp = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        # Cloudflare caps prompt length at 2048 chars and steps at 8
        json={"prompt": prompt[:2048], "steps": steps},
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json()

    if not data.get("success", False):
        raise RuntimeError(f"Cloudflare Workers AI error: {data.get('errors')}")

    return base64.b64decode(data["result"]["image"])
