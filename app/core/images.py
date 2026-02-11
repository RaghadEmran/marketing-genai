import base64
import json
import urllib.request
import urllib.error

from app.config import (
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
    OPENROUTER_SITE_URL,
    OPENROUTER_APP_NAME,
)

# جرّبي مودلات صورة مختلفة (أول واحد يشتغل نستخدمه)
IMAGE_MODEL_CANDIDATES = [
    "google/gemini-2.5-flash-image",          # Nano Banana (عادةً متاح)
    "google/gemini-3-pro-image-preview",      # Nano Banana Pro (بديل)
    "google/gemini-2.5-flash-image-preview",  # Preview (قد لا يكون عليه endpoints)
]


def _data_url_to_bytes(data_url: str) -> bytes:
    if not isinstance(data_url, str) or not data_url.startswith("data:"):
        raise ValueError("Unexpected image url format (expected data URL).")
    if "base64," not in data_url:
        raise ValueError("Invalid data URL for image (missing base64,).")
    b64part = data_url.split("base64,", 1)[1]
    return base64.b64decode(b64part)


def _post_openrouter(payload: dict) -> dict:
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is missing in .env")

    url = OPENROUTER_BASE_URL.rstrip("/") + "/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    if OPENROUTER_SITE_URL:
        headers["HTTP-Referer"] = OPENROUTER_SITE_URL
    if OPENROUTER_APP_NAME:
        headers["X-Title"] = OPENROUTER_APP_NAME

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")

    with urllib.request.urlopen(req, timeout=180) as resp:
        raw = resp.read().decode("utf-8", errors="replace")

    return json.loads(raw)


def generate_image(prompt: str, aspect_ratio: str = "4:5", image_size: str = "1K") -> bytes:
    """
    OpenRouter image generation via:
    POST /chat/completions with modalities=["image"]
    """
    last_err = None

    for model_id in IMAGE_MODEL_CANDIDATES:
        payload = {
            "model": model_id,
            "messages": [{"role": "user", "content": prompt}],
            "modalities": ["image"],
            "image_config": {
                "aspect_ratio": aspect_ratio,
                "image_size": image_size,
            },
        }

        try:
            j = _post_openrouter(payload)

            msg = j["choices"][0]["message"]
            images = msg.get("images") or []
            image_url = images[0]["image_url"]["url"]
            return _data_url_to_bytes(image_url)

        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            last_err = f"HTTPError {e.code}: {body[:300]}"
            # إذا المشكلة "No endpoints found" جرّبي المودل التالي
            if "No endpoints found" in body:
                continue
            raise RuntimeError(f"OpenRouter {last_err}")

        except Exception as e:
            last_err = str(e)
            # إذا كان رد OpenRouter يقول "No endpoints found" (داخل JSON)
            if "No endpoints found" in last_err:
                continue

    raise RuntimeError(
        "No available image endpoints found for all candidate models on OpenRouter.\n"
        f"Last error: {last_err}"
    )
