#!/usr/bin/env python3
"""Pre-flight check: verify all dependencies are ready before running the pipeline."""

import sys
import os
import subprocess
import shutil


def check_python():
    v = sys.version_info
    ok = v.major == 3 and v.minor >= 10
    version_str = f"{v.major}.{v.minor}.{v.micro}"
    return ok, f"Python {version_str}", "Need Python 3.10+" if not ok else ""


def check_ffmpeg():
    path = shutil.which("ffmpeg")
    if not path:
        return False, "ffmpeg NOT FOUND", "Install: winget install ffmpeg"
    result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
    version_line = result.stdout.split("\n")[0] if result.stdout else "unknown"
    return True, version_line.strip(), ""


def check_ffprobe():
    path = shutil.which("ffprobe")
    if not path:
        return False, "ffprobe NOT FOUND", "Should be installed with ffmpeg"
    return True, "ffprobe found", ""


def check_pip_packages():
    required = ["edge_tts", "PIL", "requests", "openai"]
    import_names = {"PIL": "Pillow"}
    missing = []
    found = []
    for pkg in required:
        try:
            __import__(pkg)
            found.append(pkg)
        except ImportError:
            missing.append(import_names.get(pkg, pkg))

    if missing:
        return False, f"Missing: {', '.join(missing)}", f"Run: pip install {' '.join(missing)}"
    return True, f"All packages installed ({len(found)})", ""


def check_api_key():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import config
    key = config.DASHSCOPE_API_KEY
    if not key or key == "YOUR_API_KEY_HERE":
        return False, "API key not set", "Set DASHSCOPE_API_KEY in config.py or environment"
    masked = key[:8] + "..." + key[-4:]
    return True, f"Key configured ({masked})", ""


def check_assets():
    base = os.path.dirname(os.path.abspath(__file__))
    music_dir = os.path.join(base, "assets", "music")
    has_music = os.path.isdir(music_dir) and any(
        f.endswith((".mp3", ".wav", ".m4a")) for f in os.listdir(music_dir)
    ) if os.path.isdir(music_dir) else False

    if has_music:
        files = [f for f in os.listdir(music_dir) if f.endswith((".mp3", ".wav", ".m4a"))]
        return True, f"Background music: {files[0]}", ""
    return False, "No background music", "Add an .mp3 file to assets/music/ (royalty-free, soft educational style)"


def check_output_dir():
    base = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base, "output")
    os.makedirs(output_dir, exist_ok=True)
    return True, f"Output dir ready: {output_dir}", ""


def main():
    print("\n" + "=" * 60)
    print("  KIDS EDU PIPELINE — SETUP CHECK")
    print("=" * 60 + "\n")

    checks = [
        ("Python", check_python),
        ("ffmpeg", check_ffmpeg),
        ("ffprobe", check_ffprobe),
        ("Packages", check_pip_packages),
        ("API Key", check_api_key),
        ("Assets", check_assets),
        ("Output Dir", check_output_dir),
    ]

    all_ok = True
    warnings = []
    errors = []

    for name, check_fn in checks:
        try:
            ok, detail, fix = check_fn()
            icon = "[OK]  " if ok else "[FAIL]"
            print(f"  {icon} {name}: {detail}")
            if not ok:
                if name == "Assets":
                    warnings.append(f"  {name}: {fix}")
                else:
                    errors.append(f"  {name}: {fix}")
                    all_ok = False
        except Exception as e:
            print(f"  [FAIL] {name}: Error — {e}")
            all_ok = False
            errors.append(f"  {name}: {e}")

    print()
    if warnings:
        print("WARNINGS (optional, pipeline will still work):")
        for w in warnings:
            print(f"  - {w}")
        print()

    if errors:
        print("ERRORS (must fix before running):")
        for e in errors:
            print(f"  - {e}")
        print()

    if all_ok:
        print("All checks passed! You're ready to go.")
        print()
        print("Run your first video:")
        print('  python pipeline.py "Why is the sky blue"')
    else:
        print("Fix the errors above, then run setup_check.py again.")

    print("=" * 60 + "\n")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
