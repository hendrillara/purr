#!/bin/bash
set -e

INSTALL_DIR="$HOME/.local/bin"
CONFIG_DIR="$HOME/.config/whatsapp-purr"
PLIST_DIR="$HOME/Library/LaunchAgents"
PLIST_NAME="com.user.whatsapp-purr.plist"
SCRIPT_NAME="whatsapp-purr.py"
SOUNDS_DIR="/System/Library/Sounds"

# ── Colors ──────────────────────────────────────────────
BOLD="\033[1m"
DIM="\033[2m"
CYAN="\033[36m"
GREEN="\033[32m"
RESET="\033[0m"

echo ""
echo -e "${BOLD}🐱 WhatsApp Purr — Installer${RESET}"
echo -e "${DIM}Custom notification sounds for WhatsApp Desktop on macOS${RESET}"
echo ""

# ── Check dependencies ──────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo "Error: python3 is required. Install it via Xcode Command Line Tools:"
    echo "  xcode-select --install"
    exit 1
fi

if [[ "$(uname)" != "Darwin" ]]; then
    echo "Error: this tool only works on macOS."
    exit 1
fi

# ── Pick a sound ────────────────────────────────────────
echo -e "${BOLD}Available macOS system sounds:${RESET}"
echo ""

sounds=()
i=1
for f in "$SOUNDS_DIR"/*.aiff; do
    name=$(basename "$f" .aiff)
    sounds+=("$f")
    printf "  ${CYAN}%2d${RESET}) %s\n" "$i" "$name"
    i=$((i + 1))
done
printf "  ${CYAN}%2d${RESET}) Custom path\n" "$i"

echo ""
read -rp "Pick a sound [1-$i] (default: Purr): " choice

SOUND="$SOUNDS_DIR/Purr.aiff"

if [[ -n "$choice" ]]; then
    if [[ "$choice" -eq "$i" ]]; then
        read -rp "Enter the full path to your sound file: " custom_path
        if [[ ! -f "$custom_path" ]]; then
            echo "Error: file not found: $custom_path"
            exit 1
        fi
        SOUND="$custom_path"
    elif [[ "$choice" -ge 1 && "$choice" -lt "$i" ]]; then
        SOUND="${sounds[$((choice - 1))]}"
    else
        echo "Invalid choice."
        exit 1
    fi
fi

SOUND_NAME=$(basename "$SOUND" .aiff)
echo ""
echo -e "Selected: ${GREEN}$SOUND_NAME${RESET}"

# ── Preview ─────────────────────────────────────────────
read -rp "Play a preview? [Y/n]: " preview
if [[ "$preview" != "n" && "$preview" != "N" ]]; then
    afplay "$SOUND"
fi

# ── Cooldown ────────────────────────────────────────────
echo ""
read -rp "Cooldown between sounds in seconds (default: 0): " cooldown
COOLDOWN="${cooldown:-0}"

# ── Poll interval ───────────────────────────────────────
read -rp "Poll interval in seconds (default: 2): " poll
POLL="${poll:-2}"

# ── Auto-start on login ────────────────────────────────
echo ""
read -rp "Start automatically on login? [Y/n]: " autostart
AUTOSTART=true
if [[ "$autostart" == "n" || "$autostart" == "N" ]]; then
    AUTOSTART=false
fi

# ── Auto-restart on crash ──────────────────────────────
read -rp "Auto-restart if it crashes? [Y/n]: " autorestart
KEEPALIVE=true
if [[ "$autorestart" == "n" || "$autorestart" == "N" ]]; then
    KEEPALIVE=false
fi

# ── Install script ──────────────────────────────────────
echo ""
echo -e "${BOLD}Installing...${RESET}"

mkdir -p "$INSTALL_DIR"
cp "$(dirname "$0")/$SCRIPT_NAME" "$INSTALL_DIR/$SCRIPT_NAME"
chmod +x "$INSTALL_DIR/$SCRIPT_NAME"
echo "  Copied $SCRIPT_NAME → $INSTALL_DIR/"

# ── Create config file ─────────────────────────────────
mkdir -p "$CONFIG_DIR"
cat > "$CONFIG_DIR/config.json" <<CONFIG
{
  "sound": "${SOUND}",
  "cooldown": ${COOLDOWN},
  "poll": ${POLL},
  "enabled": true
}
CONFIG
echo "  Created config → $CONFIG_DIR/config.json"

# ── Unload existing agent ──────────────────────────────
launchctl unload "$PLIST_DIR/$PLIST_NAME" 2>/dev/null || true

# ── Create LaunchAgent ──────────────────────────────────
mkdir -p "$PLIST_DIR"
cat > "$PLIST_DIR/$PLIST_NAME" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.user.whatsapp-purr</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>${INSTALL_DIR}/${SCRIPT_NAME}</string>
    </array>
    <key>RunAtLoad</key>
    <${AUTOSTART}/>
    <key>KeepAlive</key>
    <${KEEPALIVE}/>
    <key>StandardOutPath</key>
    <string>/tmp/whatsapp-purr.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/whatsapp-purr.log</string>
</dict>
</plist>
PLIST
echo "  Created LaunchAgent → $PLIST_DIR/$PLIST_NAME"

# ── Start ───────────────────────────────────────────────
launchctl load "$PLIST_DIR/$PLIST_NAME"
echo "  Started WhatsApp Purr"

echo ""
echo -e "${GREEN}${BOLD}Done!${RESET} WhatsApp Purr is running."
echo ""
echo -e "${DIM}Important: Mute WhatsApp's built-in notification sound to avoid double alerts:${RESET}"
echo -e "${DIM}  System Settings → Notifications → WhatsApp → turn OFF \"Play sound\"${RESET}"
echo ""
echo -e "${DIM}Settings:${RESET}"
echo "  Config:  nano $CONFIG_DIR/config.json  (changes apply live — no restart needed)"
echo ""
echo -e "${DIM}Commands:${RESET}"
echo "  Stop:    launchctl unload ~/Library/LaunchAgents/$PLIST_NAME"
echo "  Start:   launchctl load ~/Library/LaunchAgents/$PLIST_NAME"
echo "  Sounds:  python3 $INSTALL_DIR/$SCRIPT_NAME --list-sounds"
echo "  Logs:    cat /tmp/whatsapp-purr.log"
echo "  Remove:  bash $(dirname "$0")/uninstall.sh"
echo ""
