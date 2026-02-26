# 🐱 WhatsApp Purr

Custom notification sounds for WhatsApp Desktop on macOS.

Replace WhatsApp's default notification sound with any macOS system sound (or your own audio file) — without modifying WhatsApp itself.

## How it works

WhatsApp Desktop's app bundle is integrity-checked and code-signed, so you can't simply swap out the sound file. WhatsApp Purr takes a different approach:

1. You mute WhatsApp's built-in notification sound at the macOS level
2. A lightweight background process polls macOS's unified log every 2 seconds
3. When a new WhatsApp notification is detected (each message gets a unique ID), it plays your chosen sound via `afplay`

The tool matches `Adding notification request` entries from WhatsApp's process in the macOS log store — one entry per actual message, not per conversation. This means you get a sound for every individual message, not just when a new chat thread appears.

**Resource usage:** Near-zero. A single Python process polling every 2 seconds. No daemons, no Electron, no browser extensions.

## Install

```bash
git clone https://github.com/hendrilmuinarczyki/whatsapp-purr.git
cd whatsapp-purr
bash install.sh
```

The installer will walk you through:
- Picking a notification sound (any macOS system sound or a custom file)
- Setting the cooldown between sounds
- Setting the poll interval
- Enabling/disabling auto-start on login
- Enabling/disabling auto-restart on crash

## After installing

**Important:** Mute WhatsApp's built-in notification sound to avoid hearing both:

1. Open **System Settings → Notifications → WhatsApp**
2. Turn **OFF** "Play sound for notifications"
3. Keep banners and badges **ON**

## Customization

### Change the sound

Re-run the installer, or edit the LaunchAgent directly:

```bash
# See all available macOS sounds
python3 ~/.local/bin/whatsapp-purr.py --list-sounds

# Edit the LaunchAgent to change the sound
nano ~/Library/LaunchAgents/com.user.whatsapp-purr.plist
# Change the --sound argument, then reload:
launchctl unload ~/Library/LaunchAgents/com.user.whatsapp-purr.plist
launchctl load ~/Library/LaunchAgents/com.user.whatsapp-purr.plist
```

You can use any audio file that `afplay` supports: `.aiff`, `.mp3`, `.wav`, `.m4a`, etc.

### Cooldown

The `--cooldown` flag sets the minimum seconds between sounds. Set to `0` for no cooldown (every message plays a sound), or higher to batch rapid-fire messages into one alert:

```
--cooldown 0      # every message (default)
--cooldown 0.5    # max 2 sounds per second
--cooldown 5      # one sound per 5 seconds
```

### Poll interval

The `--poll` flag sets how often the log store is checked (in seconds). Lower = faster response but slightly more CPU. Default is `2`:

```
--poll 1    # check every second (faster, slightly more CPU)
--poll 2    # check every 2 seconds (default)
--poll 5    # check every 5 seconds (lighter, more delay)
```

### Auto-start on login

Controlled by `RunAtLoad` in the LaunchAgent plist. The installer asks you during setup. To change later:

```bash
# Disable auto-start: edit the plist and set RunAtLoad to false
nano ~/Library/LaunchAgents/com.user.whatsapp-purr.plist
```

### Auto-restart on crash

Controlled by `KeepAlive` in the LaunchAgent plist. When enabled, macOS will automatically restart the process if it exits unexpectedly.

## Commands

```bash
# Stop
launchctl unload ~/Library/LaunchAgents/com.user.whatsapp-purr.plist

# Start
launchctl load ~/Library/LaunchAgents/com.user.whatsapp-purr.plist

# Check status
launchctl list | grep whatsapp-purr

# View logs
cat /tmp/whatsapp-purr.log

# Run manually (for testing)
python3 ~/.local/bin/whatsapp-purr.py --sound /System/Library/Sounds/Glass.aiff
```

## Uninstall

```bash
bash uninstall.sh
```

Then re-enable WhatsApp's notification sound in **System Settings → Notifications → WhatsApp**.

## Requirements

- macOS (tested on macOS 26 Tahoe, should work on Ventura+)
- Python 3 (included with Xcode Command Line Tools)
- WhatsApp Desktop (App Store or direct download — both work)

## Available macOS sounds

| Sound | Vibe |
|-------|------|
| Basso | Deep error tone |
| Blow | Soft breath |
| Bottle | Bubbly pop |
| Frog | Ribbit |
| Funk | Alert-like |
| Glass | Classic chime |
| Hero | Uplifting, pleasant |
| Morse | Dot-dash |
| Ping | Clean, short |
| Pop | Quick snap |
| Purr | Gentle rumble (default) |
| Sosumi | Classic Mac |
| Submarine | Deep sonar |
| Tink | Subtle tap |

## License

MIT
