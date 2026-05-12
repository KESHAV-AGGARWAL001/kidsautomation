import os
import time
import json
import requests
from PIL import Image
from io import BytesIO
import config
from utils import load_script


def _generate_image_wanx(prompt, output_path):
    full_prompt = config.IMAGE_STYLE_PREFIX + prompt

    headers = {
        "Authorization": f"Bearer {config.DASHSCOPE_API_KEY}",
        "Content-Type": "application/json",
        "X-DashScope-Async": "enable",
    }
    payload = {
        "model": config.WANX_MODEL,
        "input": {"prompt": full_prompt},
        "parameters": {
            "size": config.IMAGE_SIZE,
            "n": config.IMAGE_COUNT,
        },
    }

    response = requests.post(config.WANX_API_URL, headers=headers, json=payload)
    response.raise_for_status()
    result = response.json()

    task_id = result["output"]["task_id"]
    status_url = f"https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}"
    status_headers = {"Authorization": f"Bearer {config.DASHSCOPE_API_KEY}"}

    for _ in range(60):
        time.sleep(3)
        status_resp = requests.get(status_url, headers=status_headers)
        status_resp.raise_for_status()
        status_data = status_resp.json()
        task_status = status_data["output"]["task_status"]

        if task_status == "SUCCEEDED":
            image_url = status_data["output"]["results"][0]["url"]
            _download_and_process_image(image_url, output_path)
            return True
        elif task_status == "FAILED":
            error_msg = status_data["output"].get("message", "Unknown error")
            raise RuntimeError(f"Image generation failed: {error_msg}")

    raise TimeoutError("Image generation timed out after 3 minutes")


def _download_and_process_image(url, output_path):
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()

    img = Image.open(BytesIO(resp.content))
    img = img.convert("RGB")
    img = img.resize((config.VIDEO_WIDTH, config.VIDEO_HEIGHT), Image.LANCZOS)
    img.save(output_path, "PNG", quality=95)


def run(output_folder):
    script = load_script(output_folder)
    scenes = script["scenes"]
    assets_folder = os.path.join(output_folder, "assets")
    os.makedirs(assets_folder, exist_ok=True)

    for scene in scenes:
        idx = scene["scene_number"]
        image_path = os.path.join(assets_folder, f"scene_{idx:02d}.png")

        if os.path.exists(image_path):
            print(f"  Scene {idx} image already exists, skipping...")
            continue

        print(f"  Generating image for scene {idx}/{len(scenes)}...")
        max_retries = 3
        for attempt in range(max_retries):
            try:
                _generate_image_wanx(scene["image_prompt"], image_path)
                print(f"  Scene {idx} image saved.")
                break
            except Exception as e:
                print(f"  Attempt {attempt+1}/{max_retries} failed: {e}")
                if attempt == max_retries - 1:
                    print(f"  WARNING: Could not generate image for scene {idx}. Creating placeholder.")
                    _create_placeholder(scene, image_path)
                time.sleep(2)

    print(f"  All {len(scenes)} scene images generated.")


def _create_placeholder(scene, output_path):
    from PIL import ImageDraw, ImageFont
    img = Image.new("RGB", (config.VIDEO_WIDTH, config.VIDEO_HEIGHT), color=(30, 144, 255))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 48)
    except (IOError, OSError):
        font = ImageFont.load_default()

    text = f"Scene {scene['scene_number']}"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (config.VIDEO_WIDTH - text_width) // 2
    y = (config.VIDEO_HEIGHT - text_height) // 2
    draw.text((x, y), text, fill="white", font=font)
    img.save(output_path, "PNG")


if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "output/test"
    run(folder)
