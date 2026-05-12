import os
import json
import textwrap
from utils import save_text


def _format_srt_time(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def _split_narration_into_chunks(narration, max_chars=60):
    words = narration.split()
    chunks = []
    current_chunk = []
    current_len = 0

    for word in words:
        if current_len + len(word) + 1 > max_chars and current_chunk:
            chunks.append(" ".join(current_chunk))
            current_chunk = [word]
            current_len = len(word)
        else:
            current_chunk.append(word)
            current_len += len(word) + 1

    if current_chunk:
        chunks.append(" ".join(current_chunk))
    return chunks


def run(output_folder):
    timing_path = os.path.join(output_folder, "timing.json")
    script_path = os.path.join(output_folder, "script.json")

    with open(timing_path, "r", encoding="utf-8") as f:
        timing_map = json.load(f)

    with open(script_path, "r", encoding="utf-8") as f:
        script = json.load(f)

    srt_entries = []
    entry_num = 1

    for timing, scene in zip(timing_map, script["scenes"]):
        narration = scene["narration"]
        scene_start = timing["start"]
        scene_duration = timing["duration"]

        chunks = _split_narration_into_chunks(narration, max_chars=55)
        chunk_duration = scene_duration / len(chunks) if chunks else scene_duration

        for i, chunk in enumerate(chunks):
            chunk_start = scene_start + (i * chunk_duration)
            chunk_end = chunk_start + chunk_duration

            wrapped = textwrap.fill(chunk, width=42)
            srt_entries.append(
                f"{entry_num}\n"
                f"{_format_srt_time(chunk_start)} --> {_format_srt_time(chunk_end)}\n"
                f"{wrapped}\n"
            )
            entry_num += 1

    srt_content = "\n".join(srt_entries)
    srt_path = os.path.join(output_folder, "assets", "subtitles.srt")
    save_text(srt_content, srt_path)

    print(f"  Subtitles generated: {entry_num - 1} entries")
    return srt_path


if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "output/test"
    run(folder)
