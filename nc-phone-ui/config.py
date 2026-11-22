"""
NC OS Phone UI Configuration & Design Tokens
Dark Obsidian Minimalism & Hardware Target Specifications
"""

# Window Dimension (Targeting 9:19.5 mobile aspect ratio)
WINDOW_WIDTH = 480
WINDOW_HEIGHT = 1040

# Colors: Dark Obsidian Minimalism (with Windows Defender Dark & Gemini Accents)
COLOR_BG = "#0B0E14"          # Deep obsidian background
COLOR_CARD = "#131822"        # Elevated card surface
COLOR_CARD_HOVER = "#1A2230"  # Subtle card hover state
COLOR_BORDER = "#1E293B"      # Minimalist hairline border
COLOR_BORDER_FOCUS = "#38BDF8"# Active glow border

# Typography & Text Colors
COLOR_TEXT_PRIMARY = "#F8FAFC"   # Pure crisp white for primary headers
COLOR_TEXT_SECONDARY = "#94A3B8" # Muted slate for metadata
COLOR_TEXT_MUTED = "#64748B"     # Darker slate for disabled states

# Security Status Colors (Shield & Alerts)
COLOR_SAFE = "#10B981"      # Emerald green (NORMAL)
COLOR_WARN = "#F59E0B"      # Amber yellow (YELLOW - Suspicious probe)
COLOR_LOCKDOWN = "#EF4444"  # Crimson red (RED - Dynamic Lockdown)

# Gemini AI Accents
COLOR_AI_ACCENT = "#38BDF8"     # Electric cyan
COLOR_AI_BUBBLE = "#1E2738"     # AI response bubble
COLOR_USER_BUBBLE = "#0369A1"   # User prompt bubble

# Hardware Profiles (Raspberry Pi 5 8GB)
TOTAL_RAM_MB = 8192
OFFLINE_MODEL_RAM_MB = {
    "TinyLlama-1.1B": 1400,
    "Phi-3-Mini-3.8B": 3800,
    "Mistral-7B-Instruct": 5800,
}

# IPC Socket Configuration
DEFAULT_UDS_PATH = "/tmp/vectorguard.sock"
DEFAULT_TCP_PORT = 9099
