import os
import json
import subprocess
import config


def _build_scene_clip(image_path, audio_path, output_clip, duration):
    zoom = config.KEN_BURNS_ZOOM
    fps = config.VIDEO_FPS
    w = config.VIDEO_WIDTH
    h = config.VIDEO_HEIGHT
    total_frames = int(duration * fps)

    filter_complex = (
        f"[0:v]scale={int(w*zoom)}:{int(h*zoom)},"
        f"zoompan=z='min(zoom+0.0002,{zoom})':"
        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={total_frames}:s={w}x{h}:fps={fps},"
        f"format=yuv420p[v]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", image_path,
        "-i", audio_path,
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "1:a",
        "-c:v", config.VIDEO_CODEC, "-crf", str(config.VIDEO_CRF),
        "-c:a", "aac", "-b:a", config.AUDIO_BITRATE,
        "-shortest", "-pix_fmt", "yuv420p",
        output_clip,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return _build_scene_clip_simple(image_path, audio_path, output_clip, duration)
    return output_clip


def _build_scene_clip_simple(image_path, audio_path, output_clip, duration):
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", image_path,
        "-i", audio_path,
        "-c:v", config.VIDEO_CODEC, "-crf", str(config.VIDEO_CRF),
        "-c:a", "aac", "-b:a", config.AUDIO_BITRATE,
        "-vf", f"scale={config.VIDEO_WIDTH}:{config.VIDEO_HEIGHT},format=yuv420p",
        "-shortest", "-pix_fmt", "yuv420p",
        output_clip,
    ]
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    return output_clip


def _concat_clips(clip_files, output_path):
    list_file = output_path + ".concat.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        for clip in clip_files:
            escaped = clip.replace("'", "'\\''")
            f.write(f"file '{escaped}'\n")

    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", list_file,
        "-c", "copy",
        output_path,
    ]
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    os.remove(list_file)


def _add_background_music(video_path, output_path):
    music_dir = os.path.join(config.ASSETS_DIR, "music")
    music_files = [f for f in os.listdir(music_dir) if f.endswith((".mp3", ".wav", ".m4a"))] if os.path.isdir(music_dir) else []

    if not music_files:
        print("  No background music found in assets/music/. Skipping music layer.")
        if video_path != output_path:
            import shutil
            shutil.copy2(video_path, output_path)
        return

    music_path = os.path.join(music_dir, music_files[0])
    vol = config.BG_MUSIC_VOLUME
    fade_in = config.BG_MUSIC_FADE_IN
    fade_out = config.BG_MUSIC_FADE_OUT

    probe_cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", video_path,
    ]
    probe_result = subprocess.run(probe_cmd, capture_output=True, text=True)
    video_duration = float(json.loads(probe_result.stdout)["format"]["duration"])
    fade_out_start = max(0, video_duration - fade_out)

    filter_complex = (
        f"[1:a]aloop=loop=-1:size=2e+09,atrim=0:{video_duration},"
        f"volume={vol},"
        f"afade=t=in:st=0:d={fade_in},"
        f"afade=t=out:st={fade_out_start}:d={fade_out}[music];"
        f"[0:a][music]amix=inputs=2:duration=first:dropout_transition=2[aout]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", music_path,
        "-filter_complex", filter_complex,
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", config.AUDIO_BITRATE,
        "-shortest",
        output_path,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  Warning: Music mixing failed, using video without music.")
        import shutil
        shutil.copy2(video_path, output_path)


def _burn_subtitles(video_path, srt_path, output_path):
    srt_escaped = srt_path.replace("\\", "/").replace(":", "\\:")
    margin = config.SUBTITLE_MARGIN_BOTTOM
    fontsize = config.SUBTITLE_FONTSIZE
    outline = config.SUBTITLE_OUTLINE_WIDTH

    subtitle_filter = (
        f"subtitles='{srt_escaped}':"
        f"force_style='FontSize={fontsize},"
        f"PrimaryColour=&H00FFFFFF,"
        f"OutlineColour=&H00000000,"
        f"Outline={outline},"
        f"MarginV={margin},"
        f"Alignment=2'"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vf", subtitle_filter,
        "-c:v", config.VIDEO_CODEC, "-crf", str(config.VIDEO_CRF),
        "-c:a", "copy",
        "-pix_fmt", "yuv420p",
        output_path,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  Warning: Subtitle burn failed. Outputting video without subtitles.")
        print(f"  ffmpeg stderr: {result.stderr[-500:]}")
        import shutil
        shutil.copy2(video_path, output_path)


def run(output_folder):
    assets_folder = os.path.join(output_folder, "assets")
    timing_path = os.path.join(output_folder, "timing.json")

    with open(timing_path, "r", encoding="utf-8") as f:
        timing_map = json.load(f)

    temp_dir = os.path.join(assets_folder, "temp_clips")
    os.makedirs(temp_dir, exist_ok=True)

    clip_files = []
    for t in timing_map:
        idx = t["scene_number"]
        image_path = os.path.join(assets_folder, f"scene_{idx:02d}.png")
        audio_path = os.path.join(assets_folder, f"scene_{idx:02d}.mp3")
        clip_path = os.path.join(temp_dir, f"clip_{idx:02d}.mp4")

        print(f"  Building clip for scene {idx}/{len(timing_map)}...")
        _build_scene_clip(image_path, audio_path, clip_path, t["duration"])
        clip_files.append(clip_path)

    raw_video = os.path.join(temp_dir, "raw_concat.mp4")
    print("  Concatenating all scene clips...")
    _concat_clips(clip_files, raw_video)

    with_music = os.path.join(temp_dir, "with_music.mp4")
    print("  Adding background music...")
    _add_background_music(raw_video, with_music)

    srt_path = os.path.join(assets_folder, "subtitles.srt")
    final_video = os.path.join(output_folder, "final_video.mp4")
    if os.path.exists(srt_path):
        print("  Burning subtitles...")
        _burn_subtitles(with_music, srt_path, final_video)
    else:
        import shutil
        shutil.copy2(with_music, final_video)

    import shutil
    shutil.rmtree(temp_dir, ignore_errors=True)

    probe_cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", final_video,
    ]
    probe = subprocess.run(probe_cmd, capture_output=True, text=True)
    duration = float(json.loads(probe.stdout)["format"]["duration"])
    mins = int(duration // 60)
    secs = int(duration % 60)

    print(f"  Final video: {mins}m {secs}s (1080p)")
    return final_video


if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "output/test"
    run(folder)
