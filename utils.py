import os
import re
import json
import subprocess


def sanitize_filename(text, max_length=50):
    clean = re.sub(r'[^\w\s-]', '', text.lower())
    clean = re.sub(r'[\s]+', '_', clean.strip())
    return clean[:max_length]


def create_output_folder(topic):
    from datetime import datetime
    date_str = datetime.now().strftime("%Y-%m-%d")
    folder_name = f"{date_str}_{sanitize_filename(topic)}"
    folder_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "output", folder_name
    )
    assets_path = os.path.join(folder_path, "assets")
    os.makedirs(assets_path, exist_ok=True)
    return folder_path


def load_script(output_folder):
    script_path = os.path.join(output_folder, "script.json")
    with open(script_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_text(text, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(text)


def get_audio_duration(filepath):
    cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", filepath
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    info = json.loads(result.stdout)
    return float(info["format"]["duration"])


def print_step(step_num, total, message):
    bar_len = 30
    filled = int(bar_len * step_num / total)
    bar = "=" * filled + "-" * (bar_len - filled)
    print(f"\n[{bar}] Step {step_num}/{total}: {message}")
