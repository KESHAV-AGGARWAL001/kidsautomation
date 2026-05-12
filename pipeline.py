#!/usr/bin/env python3
"""
Kids Educational Video Pipeline
================================
Generate complete YouTube-ready educational videos from a single topic.

Usage:
    python pipeline.py "Why do volcanoes erupt"
    python pipeline.py --batch topics.txt
"""

import argparse
import os
import sys
import time

import config
from utils import create_output_folder, print_step

import step1_script
import step2_voice
import step3_images
import step4_subtitles
import step5_video
import step6_metadata


def generate_video(topic, num_scenes=10):
    print(f"\n{'='*60}")
    print(f"  KIDS EDU VIDEO PIPELINE")
    print(f"  Topic: {topic}")
    print(f"{'='*60}")

    start_time = time.time()
    output_folder = create_output_folder(topic)
    total_steps = 6

    # Step 1: Generate Script
    print_step(1, total_steps, "Generating educational script...")
    script = step1_script.run(topic, output_folder, num_scenes)

    # Step 2: Generate Voiceover
    print_step(2, total_steps, "Generating voiceover (American English)...")
    timing_map = step2_voice.run(output_folder)

    # Step 3: Generate Scene Images
    print_step(3, total_steps, "Generating scene images (DashScope Wanx)...")
    step3_images.run(output_folder)

    # Step 4: Generate Subtitles
    print_step(4, total_steps, "Generating subtitles...")
    step4_subtitles.run(output_folder)

    # Step 5: Assemble Video
    print_step(5, total_steps, "Assembling final video (ffmpeg)...")
    final_video = step5_video.run(output_folder)

    # Step 6: Generate Metadata
    print_step(6, total_steps, "Generating SEO metadata + upload timing...")
    metadata = step6_metadata.run(output_folder)

    elapsed = time.time() - start_time
    mins = int(elapsed // 60)
    secs = int(elapsed % 60)

    print(f"\n{'='*60}")
    print(f"  VIDEO READY!")
    print(f"{'='*60}")
    print(f"")
    print(f"  Output: {output_folder}")
    print(f"  Video:  final_video.mp4")
    print(f"  Title:  {metadata.get('title', 'N/A')}")
    print(f"  Tags:   {len(metadata.get('tags', []))} keywords")
    print(f"  Time:   {mins}m {secs}s")
    print(f"")
    print(f"  Next steps:")
    print(f"  1. Watch final_video.mp4 and review quality")
    print(f"  2. Open metadata.txt for title, description, tags")
    print(f"  3. Use thumbnail_prompt.txt in Kling/Jimeng for thumbnail")
    print(f"  4. Upload to YouTube at the recommended IST time")
    print(f"{'='*60}\n")

    return output_folder


def batch_generate(topics_file):
    if not os.path.exists(topics_file):
        print(f"Error: Topics file not found: {topics_file}")
        sys.exit(1)

    with open(topics_file, "r", encoding="utf-8") as f:
        topics = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    print(f"\nBatch mode: {len(topics)} topics found")
    print(f"{'='*60}")

    results = []
    for i, topic in enumerate(topics, 1):
        print(f"\n[Batch {i}/{len(topics)}] Processing: {topic}")
        try:
            folder = generate_video(topic)
            results.append((topic, folder, "SUCCESS"))
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append((topic, None, f"FAILED: {e}"))

    print(f"\n{'='*60}")
    print(f"  BATCH COMPLETE")
    print(f"{'='*60}")
    for topic, folder, status in results:
        icon = "OK" if status == "SUCCESS" else "FAIL"
        print(f"  [{icon}] {topic}")
        if folder:
            print(f"        -> {folder}")
    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Generate educational kids' YouTube videos from topics",
    )
    parser.add_argument(
        "topic",
        nargs="?",
        help="Video topic (e.g., 'Why do volcanoes erupt')",
    )
    parser.add_argument(
        "--batch",
        metavar="FILE",
        help="Path to a text file with one topic per line",
    )
    parser.add_argument(
        "--scenes",
        type=int,
        default=10,
        help=f"Number of scenes ({config.SCENES_MIN}-{config.SCENES_MAX}, default: 10)",
    )

    args = parser.parse_args()

    if config.DASHSCOPE_API_KEY == "YOUR_API_KEY_HERE":
        print("ERROR: DashScope API key not set!")
        print("Get your free key at: https://dashscope.console.aliyun.com/")
        print("Then set it in config.py or as environment variable:")
        print('  set DASHSCOPE_API_KEY=your_key_here')
        sys.exit(1)

    if args.batch:
        batch_generate(args.batch)
    elif args.topic:
        generate_video(args.topic, args.scenes)
    else:
        parser.print_help()
        print("\nExamples:")
        print('  python pipeline.py "Why is the sky blue"')
        print('  python pipeline.py "How do airplanes fly" --scenes 8')
        print('  python pipeline.py --batch topics.txt')


if __name__ == "__main__":
    main()
