import json
import os
from datetime import datetime
from openai import OpenAI
import config
from utils import load_script, save_text

METADATA_PROMPT = """You are a YouTube SEO expert specializing in kids' educational content targeting US audiences.

Given the following educational video script for kids, generate optimized YouTube metadata.

Script topic: {topic}
Script content:
{script_summary}

Generate the following in VALID JSON format only, no markdown:
{{
  "title": "SEO-optimized title under 60 chars, include topic + 'for Kids' or similar. Use | separator. Example: 'Why Do Volcanoes Erupt? | Fun Science for Kids'",
  "description": "300-500 word description in American English. Include: engaging intro, what kids will learn (bullet points), subscribe CTA, relevant hashtags at the end. Make it keyword-rich but natural.",
  "tags": ["list of 30 relevant YouTube tags, mix of broad and specific"],
  "thumbnail_prompt": "A detailed image generation prompt for creating an eye-catching YouTube thumbnail. Must be: bright colors, large expressive cartoon character, simple bold background, kid-friendly, conveys the topic at a glance. NO text in the image (text will be added manually).",
  "category": "Education"
}}"""


def generate_metadata(script):
    client = OpenAI(
        api_key=config.DASHSCOPE_API_KEY,
        base_url=config.DASHSCOPE_BASE_URL,
    )

    topic = script.get("title_topic", "Educational Topic")
    narrations = [s["narration"] for s in script["scenes"][:3]]
    script_summary = "\n".join(narrations)

    prompt = METADATA_PROMPT.format(topic=topic, script_summary=script_summary)

    response = client.chat.completions.create(
        model=config.QWEN_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=2000,
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()

    return json.loads(raw)


def _get_upload_recommendation():
    now = datetime.now()
    day_name = now.strftime("%A")
    schedule = config.UPLOAD_SCHEDULE.get(day_name, config.UPLOAD_SCHEDULE["Tuesday"])
    best_days = config.BEST_UPLOAD_DAYS

    next_best = None
    for offset in range(7):
        from datetime import timedelta
        check_date = now + timedelta(days=offset)
        if check_date.strftime("%A") in best_days:
            next_best = check_date
            break

    if next_best:
        next_day_name = next_best.strftime("%A")
        next_schedule = config.UPLOAD_SCHEDULE[next_day_name]
        return {
            "recommended_day": next_day_name,
            "recommended_date": next_best.strftime("%Y-%m-%d"),
            "upload_time_ist": next_schedule["ist"],
            "upload_time_est": next_schedule["est"],
            "note": next_schedule["note"],
        }

    return {
        "recommended_day": day_name,
        "recommended_date": now.strftime("%Y-%m-%d"),
        "upload_time_ist": schedule["ist"],
        "upload_time_est": schedule["est"],
        "note": schedule["note"],
    }


def _format_metadata_text(metadata, upload_info):
    tags_str = ", ".join(metadata.get("tags", []))

    text = f"""{'='*60}
YOUTUBE UPLOAD METADATA
{'='*60}

TITLE:
{metadata.get('title', 'N/A')}

{'='*60}
DESCRIPTION (copy-paste this):
{'='*60}
{metadata.get('description', 'N/A')}

{'='*60}
TAGS / KEYWORDS (copy-paste this):
{'='*60}
{tags_str}

{'='*60}
THUMBNAIL PROMPT (paste into Kling/Jimeng):
{'='*60}
{metadata.get('thumbnail_prompt', 'N/A')}

{'='*60}
UPLOAD TIMING:
{'='*60}
Recommended Day:  {upload_info['recommended_day']} ({upload_info['recommended_date']})
Upload Time (IST): {upload_info['upload_time_ist']}
Upload Time (EST): {upload_info['upload_time_est']}
Note: {upload_info['note']}

Tip: Schedule the video to go PUBLIC at {upload_info['upload_time_ist']} IST.
This catches the US morning audience when kids are watching before/after school.

{'='*60}
SETTINGS:
{'='*60}
Category: {metadata.get('category', 'Education')}
Made for Kids: YES (select this in YouTube Studio)
Language: English (United States)
"""
    return text


def run(output_folder):
    script = load_script(output_folder)

    print("  Generating SEO metadata...")
    max_retries = 3
    metadata = None
    for attempt in range(max_retries):
        try:
            metadata = generate_metadata(script)
            break
        except (json.JSONDecodeError, Exception) as e:
            print(f"  Attempt {attempt+1}/{max_retries} failed: {e}")
            if attempt == max_retries - 1:
                metadata = {
                    "title": f"{script.get('title_topic', 'Educational Video')} | Fun Learning for Kids",
                    "description": "An educational video for kids! Subscribe for more fun learning content.",
                    "tags": ["kids learning", "educational videos", "fun science for kids"],
                    "thumbnail_prompt": "Bright colorful cartoon character looking amazed, educational theme, kid-friendly",
                    "category": "Education",
                }

    upload_info = _get_upload_recommendation()
    formatted = _format_metadata_text(metadata, upload_info)

    metadata_path = os.path.join(output_folder, "metadata.txt")
    save_text(formatted, metadata_path)

    thumb_prompt_path = os.path.join(output_folder, "thumbnail_prompt.txt")
    save_text(metadata.get("thumbnail_prompt", ""), thumb_prompt_path)

    print(f"  Title: {metadata.get('title', 'N/A')}")
    print(f"  Tags: {len(metadata.get('tags', []))} keywords")
    print(f"  Upload: {upload_info['recommended_day']} at {upload_info['upload_time_ist']} IST")

    return metadata


if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "output/test"
    run(folder)
