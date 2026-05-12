import asyncio
import os
import json
import edge_tts
import config
from utils import load_script, save_json, get_audio_duration


async def _generate_scene_audio(text, output_path, voice, rate, volume):
    communicate = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
    await communicate.save(output_path)


async def _generate_all_scenes(scenes, assets_folder):
    scene_audio_files = []
    for scene in scenes:
        idx = scene["scene_number"]
        audio_path = os.path.join(assets_folder, f"scene_{idx:02d}.mp3")
        print(f"  Generating voice for scene {idx}/{len(scenes)}...")
        await _generate_scene_audio(
            scene["narration"],
            audio_path,
            config.TTS_VOICE,
            config.TTS_RATE,
            config.TTS_VOLUME,
        )
        scene_audio_files.append(audio_path)
    return scene_audio_files


def _merge_audio_files(audio_files, output_path):
    list_file = output_path + ".filelist.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        for af in audio_files:
            escaped = af.replace("'", "'\\''")
            f.write(f"file '{escaped}'\n")

    import subprocess
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", list_file, "-c", "copy", output_path,
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    os.remove(list_file)


def run(output_folder):
    script = load_script(output_folder)
    scenes = script["scenes"]
    assets_folder = os.path.join(output_folder, "assets")
    os.makedirs(assets_folder, exist_ok=True)

    scene_audio_files = asyncio.run(_generate_all_scenes(scenes, assets_folder))

    voiceover_path = os.path.join(assets_folder, "voiceover.mp3")
    print("  Merging scene audio into voiceover.mp3...")
    _merge_audio_files(scene_audio_files, voiceover_path)

    timing_map = []
    current_time = 0.0
    for i, audio_file in enumerate(scene_audio_files):
        duration = get_audio_duration(audio_file)
        timing_map.append({
            "scene_number": i + 1,
            "start": round(current_time, 3),
            "end": round(current_time + duration, 3),
            "duration": round(duration, 3),
            "audio_file": os.path.basename(audio_file),
        })
        current_time += duration

    timing_path = os.path.join(output_folder, "timing.json")
    save_json(timing_map, timing_path)

    total_duration = round(current_time, 2)
    print(f"  Voiceover complete: {total_duration}s total ({len(scenes)} scenes)")
    return timing_map


if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "output/test"
    timing = run(folder)
    print(json.dumps(timing, indent=2))
