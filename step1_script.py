import json
import os
from openai import OpenAI
import config
from utils import save_json

SYSTEM_PROMPT = f"""You are an expert educational content writer for children aged {config.TARGET_AGE}.
You write scripts for animated educational YouTube videos targeting American kids.

RULES:
- Write ONLY in {config.LANGUAGE}. Use American vocabulary (mom not mummy, color not colour, math not maths).
- Use simple, fun, engaging language appropriate for ages {config.TARGET_AGE}.
- Make learning exciting — use analogies kids understand, ask rhetorical questions, add "wow" moments.
- Every script must have a strong hook in the first scene to grab attention.
- The last scene should recap what was learned and encourage curiosity.
- Each scene's image_prompt must describe a vivid, colorful, cartoon-style illustration. NO text in images. NO scary imagery.
- Generate exactly between {config.SCENES_MIN} and {config.SCENES_MAX} scenes.
- Each scene's narration should be 2-4 sentences (15-30 seconds when spoken).

OUTPUT FORMAT: Return ONLY valid JSON, no markdown, no explanation. Follow this exact structure:
{{
  "title_topic": "Short Topic Title",
  "target_age": "{config.TARGET_AGE}",
  "scenes": [
    {{
      "scene_number": 1,
      "narration": "The narration text for this scene...",
      "image_prompt": "Detailed cartoon illustration description for image generation..."
    }}
  ],
  "total_scenes": 8
}}"""

USER_PROMPT_TEMPLATE = """Create an educational video script about: {topic}

The video should be fun, engaging, and teach kids something amazing about this topic.
Include interesting facts that will make kids go "Wow!"
Make sure the hook (scene 1) is super attention-grabbing.
Generate {scenes} scenes."""


def generate_script(topic, num_scenes=10):
    client = OpenAI(
        api_key=config.DASHSCOPE_API_KEY,
        base_url=config.DASHSCOPE_BASE_URL,
    )

    num_scenes = max(config.SCENES_MIN, min(config.SCENES_MAX, num_scenes))
    user_prompt = USER_PROMPT_TEMPLATE.format(topic=topic, scenes=num_scenes)

    print(f"  Generating script for: '{topic}' ({num_scenes} scenes)...")

    response = client.chat.completions.create(
        model=config.QWEN_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.8,
        max_tokens=4000,
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()

    script = json.loads(raw)
    _validate_script(script)
    return script


def _validate_script(script):
    assert "scenes" in script, "Script missing 'scenes' key"
    assert len(script["scenes"]) >= config.SCENES_MIN, (
        f"Too few scenes: {len(script['scenes'])}"
    )
    for i, scene in enumerate(script["scenes"]):
        assert "narration" in scene, f"Scene {i+1} missing narration"
        assert "image_prompt" in scene, f"Scene {i+1} missing image_prompt"
        assert len(scene["narration"]) > 10, f"Scene {i+1} narration too short"


def run(topic, output_folder, num_scenes=10):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            script = generate_script(topic, num_scenes)
            script_path = os.path.join(output_folder, "script.json")
            save_json(script, script_path)
            print(f"  Script saved: {len(script['scenes'])} scenes generated")
            return script
        except (json.JSONDecodeError, AssertionError) as e:
            print(f"  Attempt {attempt+1}/{max_retries} failed: {e}")
            if attempt == max_retries - 1:
                raise RuntimeError(f"Script generation failed after {max_retries} attempts: {e}")
    return None


if __name__ == "__main__":
    import sys
    topic = sys.argv[1] if len(sys.argv) > 1 else "Why is the sky blue"
    from utils import create_output_folder
    folder = create_output_folder(topic)
    script = run(topic, folder)
    print(json.dumps(script, indent=2))
