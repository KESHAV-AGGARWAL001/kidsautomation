import os

# ============================================================
# DashScope API Configuration (Qwen + Wanx — same API key)
# ============================================================
# Get your free API key at: https://dashscope.console.aliyun.com/
# Set it here OR as environment variable DASHSCOPE_API_KEY
DASHSCOPE_API_KEY = os.environ.get("DASHSCOPE_API_KEY", "YOUR_API_KEY_HERE")
DASHSCOPE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

# Qwen model for script + metadata generation
QWEN_MODEL = "qwen-turbo"

# Wanx model for image generation
WANX_MODEL = "wanx2.1-t2i-turbo"
WANX_API_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis"

# ============================================================
# Edge TTS Voice Configuration
# ============================================================
TTS_VOICE = "en-US-AnaNeural"  # American child-friendly narrator
TTS_RATE = "-5%"  # Slightly slower for kids
TTS_VOLUME = "+0%"

# ============================================================
# Video Configuration
# ============================================================
VIDEO_WIDTH = 1920
VIDEO_HEIGHT = 1080
VIDEO_FPS = 30
VIDEO_CODEC = "libx264"
VIDEO_CRF = 20  # Quality: lower = better, 18-23 is good range
AUDIO_BITRATE = "192k"

# Ken Burns effect settings
KEN_BURNS_ZOOM = 1.08  # Zoom factor (1.08 = 8% zoom over scene duration)

# ============================================================
# Subtitle Configuration
# ============================================================
SUBTITLE_FONTSIZE = 28
SUBTITLE_FONTCOLOR = "white"
SUBTITLE_OUTLINE_COLOR = "black"
SUBTITLE_OUTLINE_WIDTH = 3
SUBTITLE_POSITION = "bottom"  # bottom or center
SUBTITLE_MARGIN_BOTTOM = 60

# ============================================================
# Background Music
# ============================================================
BG_MUSIC_VOLUME = 0.12  # 12% volume relative to voiceover
BG_MUSIC_FADE_IN = 2  # seconds
BG_MUSIC_FADE_OUT = 3  # seconds

# ============================================================
# Image Generation Style
# ============================================================
IMAGE_STYLE_PREFIX = (
    "Colorful cartoon illustration for children, educational style, "
    "bright vibrant colors, cute friendly characters, clean simple background, "
    "kid-friendly, no text, no watermark, high quality digital art: "
)
IMAGE_SIZE = "1024*1024"  # Wanx supported sizes
IMAGE_COUNT = 1

# ============================================================
# Content Configuration
# ============================================================
TARGET_AGE = "4-10"
SCENES_MIN = 8
SCENES_MAX = 12
LANGUAGE = "American English"

# ============================================================
# Upload Timing (US Peak Times → IST)
# ============================================================
UPLOAD_SCHEDULE = {
    "Monday":    {"ist": "3:30 PM", "est": "5:00 AM", "note": "Good day"},
    "Tuesday":   {"ist": "3:30 PM", "est": "5:00 AM", "note": "Best day"},
    "Wednesday": {"ist": "3:30 PM", "est": "5:00 AM", "note": "Good day"},
    "Thursday":  {"ist": "3:30 PM", "est": "5:00 AM", "note": "Best day"},
    "Friday":    {"ist": "3:30 PM", "est": "5:00 AM", "note": "Good day"},
    "Saturday":  {"ist": "4:30 PM", "est": "6:00 AM", "note": "Best weekend day"},
    "Sunday":    {"ist": "4:30 PM", "est": "6:00 AM", "note": "Good weekend day"},
}
BEST_UPLOAD_DAYS = ["Tuesday", "Thursday", "Saturday"]

# ============================================================
# Output Configuration
# ============================================================
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
