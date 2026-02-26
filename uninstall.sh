#!/bin/bash
set -e

PLIST="$HOME/Library/LaunchAgents/com.user.whatsapp-purr.plist"
SCRIPT="$HOME/.local/bin/whatsapp-purr.py"

echo ""
echo "🐱 WhatsApp Purr — Uninstaller"
echo ""

launchctl unload "$PLIST" 2>/dev/null && echo "  Stopped LaunchAgent" || echo "  LaunchAgent was not running"
rm -f "$PLIST" && echo "  Removed $PLIST"
rm -f "$SCRIPT" && echo "  Removed $SCRIPT"
rm -rf "$HOME/.config/whatsapp-purr" && echo "  Removed config directory"
rm -f /tmp/whatsapp-purr.log

echo ""
echo "Done. WhatsApp Purr has been removed."
echo "You can re-enable WhatsApp's built-in notification sound in:"
echo "  System Settings → Notifications → WhatsApp → turn ON \"Play sound\""
echo ""
