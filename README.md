# Kids Educational Video Pipeline

Automated pipeline that generates complete YouTube-ready educational videos for kids from a single topic.

**Input:** A topic (e.g., "Why do volcanoes erupt")

**Output:** Complete video package ready for manual YouTube upload:
- `final_video.mp4` — 1080p video with voiceover, images, subtitles, and background music
- `metadata.txt` — SEO-optimized title, description, 30 tags, upload timing (IST)
- `thumbnail_prompt.txt` — Ready-to-paste prompt for Kling/Jimeng

## Tech Stack

| Component | Tool | Cost |
|---|---|---|
| Script + Metadata | Qwen (DashScope API) | Free tier |
| Voiceover | Edge TTS (American English) | Free |
| Scene Images | DashScope Wanx (Alibaba) | Free tier |
| Video Assembly | ffmpeg | Free |
| Subtitles | Python SRT generation | Free |

---

## Setup (One-Time)

### Step 1: Install Python 3.10+

Download from https://www.python.org/downloads/ if not already installed.

Verify:
```bash
python --version
```

### Step 2: Install ffmpeg

**Windows:**
```bash
winget install ffmpeg
```

**Mac:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt install ffmpeg
```

Verify:
```bash
ffmpeg -version
```

### Step 3: Clone the Repository

```bash
git clone https://github.com/KESHAV-AGGARWAL001/kidsautomation.git
cd kidsautomation
```

### Step 4: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs: `edge-tts`, `Pillow`, `requests`, `openai`

### Step 5: Get DashScope API Key (Free)

1. Go to https://dashscope.console.aliyun.com/
2. Sign up for a free account
3. Navigate to **API Keys** section
4. Create a new API key
5. Copy the key

### Step 6: Set Your API Key

**Option A — Edit config.py (simple):**

Open `config.py` and replace `YOUR_API_KEY_HERE` with your key:
```python
DASHSCOPE_API_KEY = "sk-your-actual-key-here"
```

**Option B — Environment variable (recommended):**

Windows:
```bash
set DASHSCOPE_API_KEY=sk-your-actual-key-here
```

Mac/Linux:
```bash
export DASHSCOPE_API_KEY=sk-your-actual-key-here
```

### Step 7: Add Background Music (Optional but Recommended)

Download any royalty-free soft/educational music track (MP3) and place it in:
```
assets/music/background.mp3
```

Free sources:
- https://pixabay.com/music/search/kids/
- https://www.chosic.com/free-music/kids/

### Step 8: Run Setup Check

```bash
python setup_check.py
```

This verifies everything is configured correctly. Fix any `[FAIL]` items before proceeding.

---

## Usage

### Generate a Single Video

```bash
python pipeline.py "Why do volcanoes erupt"
```

### Generate with Custom Scene Count

```bash
python pipeline.py "How do airplanes fly" --scenes 8
```

Scenes range: 8-12 (default: 10). More scenes = longer video.

### Batch Generate Multiple Videos

```bash
python pipeline.py --batch topics.txt
```

Edit `topics.txt` to add your own topics (one per line, lines starting with `#` are ignored).

---

## Pipeline Steps

When you run the pipeline, it executes these steps automatically:

```
Step 1/6: Script Generation (Qwen API)
         → Generates 8-12 scene script with narration + image prompts

Step 2/6: Voiceover (Edge TTS)
         → American English narrator voice (en-US-AnaNeural)

Step 3/6: Scene Images (DashScope Wanx)
         → Cartoon-style educational illustrations for each scene

Step 4/6: Subtitles
         → SRT file synced to voiceover timing

Step 5/6: Video Assembly (ffmpeg)
         → Combines images + voiceover + subtitles + background music
         → Applies Ken Burns effect (slow zoom/pan) on images

Step 6/6: Metadata (Qwen API)
         → SEO title, description, 30 tags, thumbnail prompt, upload timing
```

---

## Output Structure

Each video is saved in its own folder under `output/`:

```
output/2026-05-12_why_do_volcanoes_erupt/
├── final_video.mp4          ← Upload this to YouTube
├── metadata.txt             ← Copy-paste title, description, tags
├── thumbnail_prompt.txt     ← Paste into Kling/Jimeng for thumbnail
├── script.json              ← Full script (for reference/re-edits)
├── timing.json              ← Audio timing map
└── assets/
    ├── voiceover.mp3        ← Full narration audio
    ├── scene_01.mp3         ← Individual scene audio
    ├── scene_01.png         ← Individual scene image
    ├── scene_02.mp3
    ├── scene_02.png
    ├── ...
    └── subtitles.srt        ← Subtitle file
```

---

## How to Upload to YouTube

1. **Watch** `final_video.mp4` end-to-end — check for any issues
2. **Open** `metadata.txt` in the output folder
3. **Go to** YouTube Studio → Upload Video
4. **Upload** `final_video.mp4`
5. **Copy-paste** from `metadata.txt`:
   - Title
   - Description
   - Tags (paste into tags field)
6. **Set** category to **Education**
7. **Set** "Made for Kids" to **Yes**
8. **Create thumbnail:**
   - Open `thumbnail_prompt.txt`
   - Paste the prompt into Kling AI or Jimeng
   - Download the generated thumbnail
   - Add bold text overlay using Canva (free)
   - Upload as custom thumbnail
9. **Schedule** the video to go public at the recommended IST time shown in `metadata.txt`

---

## Upload Timing (IST → US Peak)

The pipeline recommends optimal upload times for US audience:

| Day | Upload Time (IST) | US Time (EST) | Rating |
|---|---|---|---|
| Monday | 3:30 PM | 5:00 AM | Good |
| **Tuesday** | **3:30 PM** | **5:00 AM** | **Best** |
| Wednesday | 3:30 PM | 5:00 AM | Good |
| **Thursday** | **3:30 PM** | **5:00 AM** | **Best** |
| Friday | 3:30 PM | 5:00 AM | Good |
| **Saturday** | **4:30 PM** | **6:00 AM** | **Best Weekend** |
| Sunday | 4:30 PM | 6:00 AM | Good |

Schedule videos to go PUBLIC at these times to catch US kids before/after school.

---

## Configuration

All settings are in `config.py`:

| Setting | Default | Description |
|---|---|---|
| `QWEN_MODEL` | `qwen-turbo` | LLM for scripts/metadata |
| `WANX_MODEL` | `wanx2.1-t2i-turbo` | Image generation model |
| `TTS_VOICE` | `en-US-AnaNeural` | American child-friendly voice |
| `TTS_RATE` | `-5%` | Slightly slower for kids |
| `VIDEO_WIDTH` | `1920` | Video width (1080p) |
| `VIDEO_HEIGHT` | `1080` | Video height (1080p) |
| `KEN_BURNS_ZOOM` | `1.08` | Zoom effect intensity |
| `BG_MUSIC_VOLUME` | `0.12` | Background music volume (12%) |
| `SCENES_MIN` | `8` | Minimum scenes per video |
| `SCENES_MAX` | `12` | Maximum scenes per video |

### Alternative TTS Voices

Change `TTS_VOICE` in `config.py` to try different voices:

| Voice | Description |
|---|---|
| `en-US-AnaNeural` | Child-like female (default, recommended) |
| `en-US-JennyNeural` | Adult female narrator |
| `en-US-GuyNeural` | Adult male narrator |
| `en-US-AriaNeural` | Young female, expressive |

---

## Troubleshooting

### "API key not set"
Set your DashScope API key in `config.py` or as environment variable. See Step 5-6 above.

### "ffmpeg not found"
Install ffmpeg and make sure it's in your system PATH. Run `ffmpeg -version` to verify.

### Image generation fails
- DashScope Wanx free tier has rate limits. The pipeline auto-retries 3 times with delays.
- If all retries fail, a placeholder image is created so the pipeline continues.
- You can manually replace placeholder images in `assets/` and re-run `step5_video.py`.

### Subtitle burn fails
- This usually happens due to special characters in the SRT file path on Windows.
- The pipeline falls back to outputting the video without burned subtitles.
- The SRT file is still saved in `assets/subtitles.srt` — you can add subtitles manually in CapCut.

### Video has no background music
Add an MP3 file to `assets/music/`. The pipeline picks the first audio file it finds in that folder.

---

## Content Strategy

**Recommended posting schedule:**
- 3 long-form videos per week (8-15 min)
- 4 YouTube Shorts per week (cut highlights from long videos manually)
- Total: ~7 pieces of content per week

**Best sub-niches for educational kids content:**
- Space & Solar System
- Animals & Nature
- How Things Work / Science
- Fun Facts

**Revenue target:** $500-1000/month with US-targeted educational content (CPM $5-12)
